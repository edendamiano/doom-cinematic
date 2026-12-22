import AppKit

/// The test uses two throwaway accessory bundles. It never launches, quits or
/// changes the real client, helper, LaunchAgents or login preferences.
@main @MainActor
struct SessionDriver {
    struct Failure: Error, CustomStringConvertible {
        let description: String
        init(_ reason: String) { description = reason }
    }

    static func main() {
        do { try run() }
        catch { fputs("FAIL \(error)\n", stderr); exit(1) }
    }

    static func run() throws {
        #if !DOOM_SESSION_FIXTURE
        throw Failure("This test must use isolated bundle IDs")
        #else
        let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true).standardizedFileURL.resolvingSymlinksInPath()
        let count = Int(CommandLine.arguments[2]) ?? 3
        let host = root.appendingPathComponent("Fixture.app")
        let app = root.appendingPathComponent("Actions.app")
        let launcher = app.appendingPathComponent("Contents/Helpers/DoomSessionTest")
        let live = ClientIdentity.client, worker = ClientIdentity.actions
        guard Bundle(url: host)?.bundleIdentifier == live, Bundle(url: app)?.bundleIdentifier == worker,
              ClientIdentity.clients.isEmpty, ClientIdentity.instances(worker).isEmpty else {
            throw Failure("a fixture is still running or not isolated")
        }
        func owned(_ id: String) -> [NSRunningApplication] {
            let url = id == live ? host : app
            return ClientIdentity.instances(id).filter { $0.bundleURL?.standardizedFileURL.resolvingSymlinksInPath().path == url.path }
        }
        func now() -> Double { ProcessInfo.processInfo.systemUptime }
        func pump(_ seconds: Double) {
            let end = now()+seconds
            while now()<end {
                let d = Date().addingTimeInterval(min(0.025,max(0,end-now())))
                _ = RunLoop.main.run(mode: .default, before: d)
            }
        }
        @discardableResult func wait(_ label: String, timeout: Double = 6, _ until: () -> Bool) throws -> Int {
            let start = now()
            repeat {
                if until() { return Int((now()-start)*1000) }
                pump(0.025)
            } while now()-start < timeout
            throw Failure("\(label), own host \(owned(live).count), actions \(owned(worker).count)")
        }
        func open(_ url: URL) throws {
            let conf = NSWorkspace.OpenConfiguration()
            conf.activates = false
            conf.addsToRecentItems = false
            conf.promptsUserIfNeeded = false
            var done = false
            var problem: Error?
            NSWorkspace.shared.openApplication(at: url, configuration: conf) { _, error in
                problem = error
                done = true
            }
            try wait("LaunchServices completion") { done }
            if let problem { throw problem }
        }
        func stop(_ id: String) throws {
            for p in owned(id) { _ = p.terminate() }
            try wait("stop \(id)") { owned(id).isEmpty }
        }
        var follower: Process?
        func startFollower(lateHost: Bool = false) throws {
            let job = Process()
            job.executableURL = launcher
            var flags = lateHost ? ["--late-host"] : []
            if ProcessInfo.processInfo.environment["DOOM_SESSION_TRACE"] == "1" { flags.append("--trace") }
            job.arguments = flags
            try job.run()
            follower = job
            pump(0.18)
            if !job.isRunning { throw Failure("observer exited \(job.terminationStatus)") }
        }
        func stopFollower() {
            if let f = follower, f.isRunning { f.terminate(); f.waitUntilExit() }
            follower = nil
        }
        defer {
            stopFollower()
            try? stop(live)
            try? stop(worker)
        }
        func assertOne() throws {
            if owned(worker).count != 1 { throw Failure("expected exactly one worker") }
        }
        try startFollower()
        pump(0.4)
        if !owned(worker).isEmpty { throw Failure("no client and active input") }
        try open(app)
        pump(0.55)
        try wait("manually launched worker should quit when client is absent") { owned(worker).isEmpty }
        try open(host)
        let first = try wait("launch after client appeared") { owned(worker).count == 1 }
        pump(1.15)
        try assertOne()
        let original = owned(worker)[0].processIdentifier
        var roster = ClientRoster()
        roster.observe(owned(live))
        let hostPIDs = roster.ids
        guard hostPIDs.count == 1 else { throw Failure("fixture client not confirmed") }
        roster.observe([])
        if roster.ids != hostPIDs { throw Failure("a transient empty lookup removed a live client") }
        // Simulated login with both apps already present must not toggle the worker off.
        stopFollower()
        try startFollower()
        pump(0.33)
        guard owned(worker).first?.processIdentifier == original else { throw Failure("agent restart toggled worker") }
        try open(app)
        pump(0.25)
        guard owned(worker).first?.processIdentifier == original else { throw Failure("reopen stopped shortcuts") }
        SessionPause.pause(roster.sessionKeys)
        try stop(worker)
        if !SessionPause.applies(to: roster.sessionKeys) { throw Failure("manual pause not shared") }
        try open(host)
        pump(1.28)
        if !owned(worker).isEmpty { throw Failure("manual pause did not stick") }
        stopFollower()
        try startFollower()
        pump(1.29)
        if !owned(worker).isEmpty { throw Failure("observer restart undid manual pause") }
        try open(app)
        try wait("manual resume") { owned(worker).count==1 }
        pump(1.15)
        try stop(worker)
        let recovered = try wait("unplanned worker loss") { owned(worker).count==1 }
        pump(1.12)
        try assertOne()
        try stop(worker)
        pump(1.35)
        if !owned(worker).isEmpty { throw Failure("repeated restarts after second loss") }
        print("PASS · retained host, pause across observer restart, manual resume, single recovery (\(recovered)ms)")
        fflush(stdout)
        try stop(live)
        pump(0.12)
        roster.observe([])
        if !roster.ids.isEmpty { throw Failure("client remained in roster after exit") }
        stopFollower()
        try open(host)
        try startFollower()
        try wait("client already open at login") { owned(worker).count==1 }
        pump(1.15)
        roster.observe(owned(live))
        SessionPause.pause(roster.sessionKeys)
        try stop(worker)
        try stop(live)
        pump(0.32)
        try open(host)
        try wait("new client must not inherit a previous pause") { owned(worker).count == 1 }
        pump(0.20)
        try assertOne()
        print("PASS · absent client, manual pause, observer restart, early client launch (\(first)ms)")
        fflush(stdout)
        pump(0.3)
        try stop(live)
        try wait("last client exit") { owned(worker).isEmpty }
        stopFollower()
        try open(host)
        pump(0.25)
        try startFollower(lateHost: true)
        try wait("late client visibility after notification") { owned(worker).count == 1 }
        pump(0.15)
        try assertOne()
        try stop(live)
        try wait("exit after late client launch") { owned(worker).isEmpty }
        print("PASS · client lookup deliberately empty for the first 160 ms")
        fflush(stdout)
        var starts = [Int](), exits = [Int]()
        for i in 0..<count {
            let start = now()
            try open(host)
            try wait("iteration \(i) start") { owned(worker).count==1 }
            starts.append(Int((now()-start)*1000))
            pump(0.17)
            try assertOne()
            let end = now()
            try stop(live)
            try wait("iteration \(i) exit") { owned(worker).isEmpty }
            exits.append(Int((now()-end)*1000))
            if follower?.isRunning != true { throw Failure("observer not running") }
        }
        try open(host)
        try wait("begin rapid relaunch") { owned(worker).count == 1 }
        for _ in 0..<4 {
            try stop(live)
            try open(host)
            pump(0.42)
            try wait("rapid relaunch lost worker") { owned(worker).count == 1 }
        }
        try stop(live)
        try wait("no stranded helper after repeated relaunch") { owned(worker).isEmpty }
        pump(1.18)
        if !owned(worker).isEmpty || follower?.isRunning != true {
            throw Failure("late restart or observer loss after the last exit")
        }
        func median(_ times: [Int]) -> Int { times.isEmpty ? 0 : times.sorted()[times.count/2] }
        print("PASS · \(count) live cycles plus 4 rapid relaunches; median startup \(median(starts))ms and exit \(median(exits))ms")
        #endif
    }
}
