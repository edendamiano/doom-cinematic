import AppKit

/// The Xcode product name and the on-disk name can change independently.
/// Match the official bundle, never the title of a window or a user's document.
enum ClientIdentity {
    #if DOOM_SESSION_FIXTURE
    static let client = "studio.doomcinematic.testing.client"
    static let actions = "studio.doomcinematic.testing.actions"
    #else
    static let client = "com.openai.codex"
    static let actions = "studio.doomcinematic.actions"
    #endif
    static let service = "studio.doomcinematic.follow"

    static func instances(_ identifier: String) -> [NSRunningApplication] {
        NSRunningApplication.runningApplications(withBundleIdentifier: identifier)
            .filter { !$0.isTerminated && $0.processIdentifier > 0 }
    }
    static var clients: Set<pid_t> {
        Set(instances(client).map(\.processIdentifier))
    }
}

/// Keep a confirmed host alive across a transient empty Launch Services
/// lookup. The original running-application handle tracks termination and
/// distinguishes a PID reused after a relaunch.
@MainActor struct ClientRoster {
    private var known: [pid_t:NSRunningApplication] = [:]

    mutating func observe(_ applications: [NSRunningApplication]) {
        known = known.filter { !$0.value.isTerminated }
        for app in applications where app.bundleIdentifier == ClientIdentity.client &&
            !app.isTerminated && known[app.processIdentifier] == nil {
            known[app.processIdentifier] = app
        }
    }

    var ids: Set<pid_t> { Set(known.keys) }
    var sessionKeys: Set<String> {
        Set(known.values.map { app in
            let start = app.launchDate?.timeIntervalSinceReferenceDate ?? 0
            return "\(app.processIdentifier)/\(Int64((start*1000).rounded()))"
        })
    }
}

/// A user pause belongs to a specific client launch. Both processes
/// consult the same temporary marker. Preferences can still be cached
/// in the other process by the time a fast quit notification arrives.
@MainActor enum SessionPause {
    private static let file = FileManager.default.temporaryDirectory
        .appendingPathComponent(ClientIdentity.actions + ".paused")
    private static let header = "DoomPause-v1"

    private static func paused() -> Set<String>? {
        guard let meta = try? file.resourceValues(forKeys: [.fileSizeKey, .isRegularFileKey, .isSymbolicLinkKey]),
              meta.isRegularFile == true, meta.isSymbolicLink != true, (meta.fileSize ?? Int.max) <= 2048,
              let content = try? String(contentsOf: file, encoding: .utf8) else { return nil }
        let parts = content.components(separatedBy: "\n")
        guard parts.first == header else { return nil }
        return Set(parts.dropFirst())
    }

    static func applies(to identities: Set<String>) -> Bool {
        guard !identities.isEmpty, let records = paused() else { return false }
        return !identities.isDisjoint(with: records)
    }

    static func pause(_ identities: Set<String>) {
        guard !identities.isEmpty else { return }
        let value = ([header] + identities.sorted()).joined(separator: "\n")
        try? value.write(to: file, atomically: true, encoding: .utf8)
    }

    static func resume() {
        if paused() != nil { try? FileManager.default.removeItem(at: file) }
    }
}

/// A single subscription also covers accessory applications, for which the
/// normal didLaunchApplication notification is not guaranteed. No polling.
@MainActor final class WorkspacePresence {
    private var observation: NSKeyValueObservation?
    private var tokens: [NSObjectProtocol] = []
    private var callback: (() -> Void)?
    private var queued = false
    private var settle: DispatchWorkItem?
    private var roster = ClientRoster()
    // A later query may produce a different wrapper for the same process.
    // Keep the exact observed object alive until its token is invalidated.
    private var exits: [pid_t:(application: NSRunningApplication, token: NSKeyValueObservation)] = [:]

    func snapshot() -> ClientRoster {
        let hosts = ClientIdentity.instances(ClientIdentity.client)
        roster.observe(hosts)
        let ids = roster.ids
        for pid in Array(exits.keys) where !ids.contains(pid) {
            exits[pid]?.token.invalidate()
            exits.removeValue(forKey: pid)
        }
        for host in hosts where exits[host.processIdentifier] == nil {
            let token = host.observe(\.isTerminated, options: []) { [weak self] _, _ in
                DispatchQueue.main.async { self?.signalChange() }
            }
            exits[host.processIdentifier] = (host, token)
        }
        return roster
    }

    func start(_ callback: @escaping () -> Void) {
        stop()
        self.callback = callback
        let workspace = NSWorkspace.shared
        observation = workspace.observe(\.runningApplications, options: []) { [weak self] _, _ in
            DispatchQueue.main.async { self?.signalChange() }
        }
        for name in [NSWorkspace.didLaunchApplicationNotification, NSWorkspace.didTerminateApplicationNotification] {
            let token = workspace.notificationCenter.addObserver(forName: name, object: nil, queue: .main) {
                [weak self] note in
                let app = note.userInfo?[NSWorkspace.applicationUserInfoKey] as? NSRunningApplication
                guard app?.bundleIdentifier == ClientIdentity.client || app?.bundleIdentifier == ClientIdentity.actions else { return }
                DispatchQueue.main.async { self?.signalChange() }
            }
            tokens.append(token)
        }
        for name in [NSWorkspace.didWakeNotification, NSWorkspace.sessionDidBecomeActiveNotification] {
            let token = workspace.notificationCenter.addObserver(forName: name, object: nil, queue: .main) {
                [weak self] _ in DispatchQueue.main.async { self?.signalChange() }
            }
            tokens.append(token)
        }
        // Subscribe before the first snapshot so the client's login launch
        // cannot fall into a gap between the snapshot and registration.
        callback()
        confirmSnapshot()
    }

    private func signalChange() {
        guard !queued, callback != nil else { return }
        queued = true
        DispatchQueue.main.async { [weak self] in
            self?.queued = false
            self?.callback?()
            self?.confirmSnapshot()
        }
    }

    // LaunchServices can publish a runningApplications change slightly
    // before the new bundle is queryable by identifier. Confirm once at
    // the trailing edge of a burst. Never poll an idle login session.
    private func confirmSnapshot() {
        guard callback != nil else { return }
        settle?.cancel()
        let next = DispatchWorkItem { [weak self] in
            self?.settle = nil
            self?.callback?()
        }
        settle = next
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.28, execute: next)
    }

    func stop() {
        settle?.cancel()
        settle = nil
        observation?.invalidate()
        observation = nil
        tokens.forEach { NSWorkspace.shared.notificationCenter.removeObserver($0) }
        tokens.removeAll()
        exits.values.forEach { $0.token.invalidate() }
        exits.removeAll()
        roster = ClientRoster()
        callback = nil
    }
}
