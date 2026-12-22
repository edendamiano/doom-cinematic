import AppKit

/// A passive mouse observer. No character window, synthesized input, screen
/// reading or network. It runs only while a client instance is alive.
@MainActor final class CompanionActions: NSObject, NSApplicationDelegate, PetGestureOutput {
    private let presence = WorkspacePresence()
    private var ending = false
    private var observer: Any?
    private var suspendTokens: [NSObjectProtocol] = []
    private lazy var gestures = PetGestures(output: self)
    private var capture: Process?
    private var lastOutside: NSRunningApplication?
    private var enteredClient = -Double.infinity
    private var origin: NSRunningApplication?
    private var restoring = false
    private var restoreID = 0
    private func recordFront(_ app: NSRunningApplication) {
        if sameClient(app.processIdentifier) {
            enteredClient = ProcessInfo.processInfo.systemUptime
        } else if app.activationPolicy == .regular {
            if !restoring && gestures.inProgress && origin?.processIdentifier != app.processIdentifier {
                gestures.cancel()
                origin=nil
            }
            lastOutside = app
        }
    }
    private let ripple = MagicRipple()
    private let scenes = SceneDriver()
    private var started = ProcessInfo.processInfo.systemUptime

    func applicationDidFinishLaunching(_ notification: Notification) {
        let me = ProcessInfo.processInfo.processIdentifier
        let existing = ClientIdentity.instances(ClientIdentity.actions).first { other in
            other.processIdentifier != me && ((other.launchDate ?? .distantPast) < (NSRunningApplication.current.launchDate ?? .distantFuture)
                || (other.launchDate == NSRunningApplication.current.launchDate && other.processIdentifier < me))
        }
        guard existing == nil else { finish(); return }
        started = ProcessInfo.processInfo.systemUptime
        presence.start { [weak self] in
            guard let self else { return }
            if self.presence.snapshot().ids.isEmpty { self.finish() }
        }
        guard !ending else { return }
        SessionPause.resume()
        let center = NSWorkspace.shared.notificationCenter
        for name in [NSWorkspace.willSleepNotification, NSWorkspace.sessionDidResignActiveNotification,
                     NSWorkspace.screensDidSleepNotification] {
            suspendTokens.append(center.addObserver(forName: name, object: nil, queue: .main) {
                [weak self] _ in MainActor.assumeIsolated { self?.cancelInteraction() }
            })
        }
        #if !DOOM_SESSION_FIXTURE
        if let app=NSWorkspace.shared.frontmostApplication, !sameClient(app.processIdentifier) { lastOutside=app }
        suspendTokens.append(center.addObserver(forName:NSWorkspace.didActivateApplicationNotification,object:nil,queue:.main){ [weak self] note in
            guard let app=note.userInfo?[NSWorkspace.applicationUserInfoKey] as? NSRunningApplication else{return}
            MainActor.assumeIsolated { self?.recordFront(app) }
        })
        scenes.requestCapture = { [weak self] target in
            guard let self, self.sameClient(target.process), !self.gestures.inProgress, !self.restoring else{return}
            self.ripple.hide()
            self.selectArea()
        }
        observer = NSEvent.addGlobalMonitorForEvents(matching: [.leftMouseDown, .leftMouseDragged, .leftMouseUp]) {
            [weak self] event in self?.receive(event)
        }
        if observer == nil { finish(); return }
        scenes.start { [weak self] in
            guard let self else {return true}
            return self.ending || self.restoring || self.capture != nil || self.gestures.inProgress
        }
        #endif
    }

    private func finish() {
        guard !ending else { return }
        ending = true
        detach()
        NSApp.terminate(nil)
    }

    private func detach() {
        scenes.stop()
        presence.stop()
        if let observer { NSEvent.removeMonitor(observer); self.observer = nil }
        suspendTokens.forEach { NSWorkspace.shared.notificationCenter.removeObserver($0) }
        suspendTokens.removeAll()
        cancelInteraction()
    }

    private func cancelInteraction() {
        restoreID += 1
        restoring=false
        origin=nil
        lastOutside=nil
        gestures.cancel()
        // Never leave our interactive selector waiting after the app exits.
        // This is only the Process we started, never another system screenshot.
        if let capture, capture.isRunning { capture.terminate() }
        capture = nil
    }

    private func sameClient(_ pid: pid_t) -> Bool {
        !ending && presence.snapshot().ids.contains(pid)
    }

    /// Reopen the same small helper to stop it without a permanent status icon.
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        if !ending && ProcessInfo.processInfo.systemUptime - started > 1 {
            SessionPause.pause(presence.snapshot().sessionKeys)
            finish()
        }
        return false
    }

    private func receive(_ event: NSEvent) {
        guard !ending, capture == nil else { return }
        if restoring || gestures.selecting {
            if event.type == .leftMouseDown {
                restoreID += 1
                restoring=false
                gestures.cancel()
                origin=nil
            }
            return
        }
        if event.type != .leftMouseDown && !gestures.tracking { return }
        guard event.modifierFlags.intersection([.control, .option, .command, .shift]).isEmpty else {
            if gestures.inProgress { gestures.cancel() }
            return
        }
        switch event.type {
        case .leftMouseDown:
            gestures.begin(window: event.windowNumber, point: { event.cgEvent?.location },
                           time: event.timestamp, interval: NSEvent.doubleClickInterval)
            if gestures.starting {
                let front=NSWorkspace.shared.frontmostApplication
                if let front, sameClient(front.processIdentifier) {
                    origin = abs(event.timestamp-enteredClient)<0.09 ? lastOutside:nil
                } else { origin=front }
            }
            if gestures.tracking { scenes.block(0.7) }
        case .leftMouseDragged:
            guard let p = event.cgEvent?.location else { gestures.cancel(); return }
            gestures.move(to: p)
        case .leftMouseUp:
            guard let p = event.cgEvent?.location else { gestures.cancel(); return }
            gestures.end(window: event.windowNumber, at: p, time: event.timestamp)
        default: break
        }
    }

    func targetWindow(_ window: Int) -> PetTarget? {
        ending ? nil : PetTarget.lookup(window)
    }

    func show(_ cue: PetCue, on target: PetTarget) {
        guard !ending else { return }
        scenes.block(cue.duration+0.15)
        ripple.show(cue, at: target.appKitFrame)
    }

    func hideEffect() { ripple.hide() }

    func perform(_ action: ClickSequence.Action, on target: PetTarget) {
        guard sameClient(target.process), capture == nil else { return }
        switch action {
        case .selection: captureOriginal(target)
        case .timer: openTimer()
        case .pet: break
        }
    }

    private func openTimer() {
        let workspace = NSWorkspace.shared
        let clock = URL(fileURLWithPath: "/System/Applications/Clock.app", isDirectory: true)
        if let url = URL(string: "clock-timer://"),
           workspace.urlForApplication(toOpen: url)?.standardizedFileURL.path == clock.path,
           workspace.open(url) { return }
        workspace.openApplication(at: clock, configuration: .init())
    }

    private func captureOriginal(_ target:PetTarget) {
        let previous=origin
        origin=nil
        guard let previous, previous.activationPolicy == .regular, !previous.isTerminated,
              let front=NSWorkspace.shared.frontmostApplication, front.processIdentifier==target.process
        else { selectArea();return }
        guard previous.activate(options:[]) else { NSSound.beep();return }
        restoring=true
        restoreID += 1
        let id=restoreID
        var steady=0
        func waitForFront(_ step:Int) {
            guard id == restoreID, !ending else{return}
            guard sameClient(target.process), step<28, !previous.isTerminated else {restoring=false;NSSound.beep();return}
            steady = previous.isActive ? steady + 1 : 0
            if steady>=5 {
                restoring=false
                selectArea()
            } else if let current=NSWorkspace.shared.frontmostApplication,
                      current.processIdentifier != target.process && !previous.isActive {
                restoring=false
            } else {
                DispatchQueue.main.asyncAfter(deadline:.now()+0.05) {waitForFront(step+1)}
            }
        }
        waitForFront(0)
    }

    private func selectArea() {
        guard !ending, capture == nil, NSEvent.pressedMouseButtons == 0 else { return }
        let selector = Process()
        selector.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture")
        selector.arguments = ["-i", "-Jselection", "-p"]
        selector.terminationHandler = { [weak self] task in
            DispatchQueue.main.async {
                guard let self, self.capture === task else { return }
                self.capture = nil
            }
        }
        capture = selector
        do { try selector.run() }
        catch { capture = nil; NSSound.beep() }
    }

    func applicationWillTerminate(_ notification: Notification) {
        ending = true
        detach()
    }
}

if let result = FollowService.handleCommand() { exit(result) }

MainActor.assumeIsolated {
    let app = NSApplication.shared
    app.setActivationPolicy(.accessory)
    let delegate = CompanionActions()
    app.delegate = delegate
    withExtendedLifetime(delegate) { app.run() }
}
