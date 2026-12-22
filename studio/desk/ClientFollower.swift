import AppKit

/// This agent lives in the current user's GUI session. Its only job is to
/// notice client sessions. It has no event monitor, window or pet renderer.
@main @MainActor final class ClientFollower {
    private let presence = WorkspacePresence()
    private var gate = SessionGate()
    private var retry: DispatchWorkItem?
    private let applicationURL: URL
    #if DOOM_SESSION_FIXTURE
    private let visibleAfter = ProcessInfo.processInfo.systemUptime + (CommandLine.arguments.contains("--late-host") ? 0.16 : 0)
    private let verbose = CommandLine.arguments.contains("--trace")
    #endif

    init?(executable: URL) {
        // .../Doom.app/Contents/Helpers/DoomSession
        let app = executable.deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
        guard app.pathExtension == "app",
              Bundle(url: app)?.bundleIdentifier == ClientIdentity.actions else { return nil }
        applicationURL = app
    }

    private func update() {
        let epoch = gate.generation
        let roster = presence.snapshot()
        #if DOOM_SESSION_FIXTURE
        let active: Set<pid_t> = ProcessInfo.processInfo.systemUptime < visibleAfter ? [] : roster.ids
        #else
        let active = roster.ids
        #endif
        let workers = ClientIdentity.instances(ClientIdentity.actions)
        let decision = gate.update(hosts: active,
                                   running: !workers.isEmpty,
                                   paused: workers.isEmpty && SessionPause.applies(to: roster.sessionKeys),
                                   now: ProcessInfo.processInfo.systemUptime)
        #if DOOM_SESSION_FIXTURE
        if verbose {
            fputs("fixture \(ProcessInfo.processInfo.systemUptime) epoch \(gate.generation) host \(active) worker \(workers.map(\.processIdentifier)) \(decision)\n", stderr)
        }
        #endif
        if gate.generation != epoch { cancelRetry() }
        handle(decision)
    }

    private func cancelRetry() {
        retry?.cancel()
        retry = nil
    }

    private func handle(_ decision: SessionGate.Decision) {
        switch decision {
        case .idle: return
        case .checkAfter(let seconds, let ticket):
            cancelRetry()
            let next = DispatchWorkItem { [weak self] in
                guard let self, self.gate.generation == ticket else { return }
                self.retry = nil
                self.update()
            }
            retry = next
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds, execute: next)
        case .launch(let ticket):
            cancelRetry()
            let options = NSWorkspace.OpenConfiguration()
            options.activates = false
            options.addsToRecentItems = false
            options.createsNewApplicationInstance = false
            options.promptsUserIfNeeded = false
            options.arguments = ["--client-launch"]
            NSWorkspace.shared.openApplication(at: applicationURL, configuration: options) { [weak self] app, error in
                let success = app != nil && error == nil && app?.isTerminated == false
                DispatchQueue.main.async {
                    guard let self else { return }
                    #if DOOM_SESSION_FIXTURE
                    if self.verbose {
                        fputs("fixture \(ProcessInfo.processInfo.systemUptime) return \(ticket) pid \(app?.processIdentifier ?? -1) success \(success) error \(String(describing: error))\n", stderr)
                    }
                    #endif
                    self.handle(self.gate.finished(ticket, success: success, now: ProcessInfo.processInfo.systemUptime))
                }
            }
        }
    }

    static func main() {
        // BundleProgram can supply a relative argv[0] or a launch label.
        // Resolve the actual executable before locating its parent bundle.
        let path = Bundle.main.executableURL ?? URL(fileURLWithPath: CommandLine.arguments[0])
        let executable = path.standardizedFileURL.resolvingSymlinksInPath()
        guard let service = ClientFollower(executable: executable) else { return }
        service.presence.start { [weak service] in service?.update() }
        withExtendedLifetime(service) { RunLoop.main.run() }
    }
}
