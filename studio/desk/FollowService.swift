import Foundation
import CoreServices
import ServiceManagement

/// Registration is explicit. Ordinary launches never change the user's
/// background-item settings, even after they switch the service off.
enum FollowService {
    // A replacement app can have the same path and bundle ID, with a new
    // local code signature. Publish the current bundle to Launch Services
    // before Service Management evaluates the signed child.
    private static func register(_ service: SMAppService) throws {
        let bundle = Bundle.main
        guard bundle.bundleIdentifier == ClientIdentity.actions, bundle.bundleURL.pathExtension == "app" else {
            throw CocoaError(.executableNotLoadable)
        }
        let result = LSRegisterURL(bundle.bundleURL as CFURL, true)
        guard result == noErr else { throw NSError(domain: NSOSStatusErrorDomain, code: Int(result)) }
        try service.register()
    }

    // Only this short-lived command uses a semaphore. The native API calls
    // the handler on a background queue once the old job is actually gone.
    private final class Removal: @unchecked Sendable {
        private let signal = DispatchSemaphore(value: 0)
        private var failure: Error?

        func wait(for service: SMAppService) throws {
            service.unregister(completionHandler: { error in
                self.failure = error
                self.signal.signal()
            })
            guard signal.wait(timeout: .now() + 10) == .success else {
                throw NSError(domain: NSPOSIXErrorDomain, code: Int(ETIMEDOUT))
            }
            if let failure { throw failure }
        }
    }

    static func handleCommand() -> Int32? {
        let arguments = CommandLine.arguments.dropFirst()
        guard let command = arguments.first, ["--enable-follow", "--disable-follow", "--status"].contains(command) else {
            return nil
        }
        let service = SMAppService.agent(plistName: ClientIdentity.service + ".plist")
        do {
            switch command {
            case "--enable-follow":
                if service.status == .notRegistered || service.status == .notFound {
                    try register(service)
                }
            case "--disable-follow":
                if service.status == .enabled || service.status == .requiresApproval {
                    try Removal().wait(for: service)
                }
            default: break
            }
        } catch {
            let detail = error as NSError
            fputs("ServiceManagement \(detail.domain) (\(detail.code)) \(detail.localizedDescription)\n", stderr)
            return 1
        }
        let status: String
        switch service.status {
        case .enabled: status = "enabled"
        case .notRegistered: status = "disabled"
        case .notFound: status = "not-found"
        case .requiresApproval: status = "needs-approval"
        @unknown default: status = "unknown"
        }
        let active = ClientIdentity.instances(ClientIdentity.actions)
            .filter { $0.processIdentifier != ProcessInfo.processInfo.processIdentifier }.count
        print("follow=\(status) client=\(ClientIdentity.clients.count) actions=\(active)")
        if command == "--enable-follow" && service.status != .enabled { return 2 }
        if command == "--disable-follow" && service.status == .enabled { return 2 }
        return 0
    }
}
