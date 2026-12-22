import Foundation

/// The same login can contain several independent client sessions. Starting
/// the helper more than once would turn it off via its manual reopen gesture.
struct SessionGate {
    enum Decision: Equatable {
        case idle
        case launch(UInt64)
        case checkAfter(TimeInterval, UInt64)
    }
    private(set) var generation: UInt64 = 0
    private(set) var hosts: Set<pid_t> = []
    private var delivered = false
    private var pending = false
    private var attempts = 0
    private var didRecover = false
    private var recovering = false
    private var graceUntil: TimeInterval = 0
    private var retryAfter: TimeInterval = 0
    private static let backoff: [TimeInterval] = [0.3, 1.25, 4]
    // The worker ignores reopen for its first second. A disappearance in
    // this smaller interval is a failed startup, never a manual pause.
    private static let startupWindow = 0.8

    mutating func update(hosts live: Set<pid_t>, running: Bool, paused: Bool = false, now: TimeInterval) -> Decision {
        if live != hosts {
            if live.isEmpty || live.isDisjoint(with: hosts) {
                generation &+= 1
                pending = false
                delivered = false
                attempts = 0
                didRecover = false
                recovering = false
                retryAfter = 0
                // A helper visible at a new launch can be in the middle of
                // exiting the previous client session. Allow one hand-off.
                // A freshly started listener has no old hand-off in flight.
                // A user can stop a pre-existing helper immediately after login.
                graceUntil = running && generation > 1 ? now + 1 : 0
            }
            hosts = live
        }
        guard !hosts.isEmpty else { return .idle }
        if running {
            if pending { graceUntil = now + Self.startupWindow }
            delivered = true
            pending = false
            recovering = false
            retryAfter = 0
            return .idle
        }
        if paused {
            // Honor the user's explicit stop across noisy workspace events,
            // wake and even a restart of the session observer itself.
            if pending || !delivered { generation &+= 1 }
            pending = false
            delivered = true
            recovering = false
            graceUntil = 0
            retryAfter = 0
            return .idle
        }
        if delivered {
            guard now >= retryAfter else { return .idle }
            if now >= graceUntil {
                // A running worker vanished without a manual pause. Let
                // Launch Services settle, then allow just one repair during
                // this client session. Never spin on repeated exits.
                guard !didRecover else { return .idle }
                recovering = true
                delivered = false
                retryAfter = now + 1.0
                return .checkAfter(1.0, generation)
            }
            // A client that exits just after launch can disappear a few
            // milliseconds after its worker in a snapshot. Do not open an
            // app on that transient observation. A real hand-off survives
            // the short check and a normal shutdown cancels it.
            delivered = false
            graceUntil = 0
            retryAfter = now + 0.20
            return .checkAfter(0.20, generation)
        }
        guard !pending, attempts <= Self.backoff.count, now >= retryAfter else { return .idle }
        if recovering { didRecover = true; recovering = false }
        // A process can appear and exit before LaunchServices sends its
        // completion. Never let the old completion settle a later attempt.
        if attempts > 0 { generation &+= 1 }
        attempts += 1
        pending = true
        return .launch(generation)
    }

    mutating func finished(_ ticket: UInt64, success: Bool, now: TimeInterval) -> Decision {
        guard generation == ticket, pending, !hosts.isEmpty else { return .idle }
        pending = false
        if success {
            delivered = true
            // LaunchServices can report success before the worker becomes
            // visible. Give it time to attach, then verify the launch once.
            retryAfter = now + 0.22
            graceUntil = now + Self.startupWindow
            return .checkAfter(0.40, ticket)
        }
        guard attempts > 0 && attempts <= Self.backoff.count else { return .idle }
        let delay = Self.backoff[attempts - 1]
        retryAfter = now + delay
        return .checkAfter(delay, ticket)
    }
}
