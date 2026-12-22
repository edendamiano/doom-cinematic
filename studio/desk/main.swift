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
    private let shield = MagicRipple()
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
        scenes.sizeChanged = { [weak self] in self?.gestures.sizeChanged() }
        scenes.dismissTouches = { [weak self] in self?.gestures.cancel() }
        scenes.requestCapture = { [weak self] target in
            guard let self, self.sameClient(target.process), !self.gestures.inProgress else{return}
            self.hideEffect()
            self.selectArea()
        }
        observer = NSEvent.addGlobalMonitorForEvents(matching: [.leftMouseDown, .leftMouseDragged, .leftMouseUp]) {
            [weak self] event in self?.receive(event)
        }
        if observer == nil { finish(); return }
        scenes.start { [weak self] in
            guard let self else {return true}
            return self.ending || self.capture != nil || self.gestures.inProgress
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
        gestures.cancel()
        // Never leave our interactive selector waiting after the app exits.
        // This is only the Process we started, never another system screenshot.
        if let capture, capture.isRunning { capture.terminate() }
        capture = nil
    }

    private func sameClient(_ pid: pid_t) -> Bool {
        !ending && presence.snapshot().ids.contains(pid)
    }

    /// A normal reopen never silently disables gestures. Shift-reopen is explicit.
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        if !ending && ProcessInfo.processInfo.systemUptime - started > 1 &&
            NSEvent.modifierFlags.intersection([.command,.control,.option,.shift]) == .shift {
            SessionPause.pause(presence.snapshot().sessionKeys)
            finish()
        }
        return false
    }

    private func receive(_ event: NSEvent) {
        guard !ending, capture == nil else { return }
        if event.type != .leftMouseDown && !gestures.tracking { return }
        guard event.modifierFlags.intersection([.control, .option, .command, .shift]).isEmpty else {
            if gestures.inProgress { gestures.cancel() }
            return
        }
        switch event.type {
        case .leftMouseDown:
            gestures.begin(window: event.windowNumber, point: { event.cgEvent?.location },
                           time: event.timestamp, interval: NSEvent.doubleClickInterval)
            if let target=gestures.pressedTarget, let point=gestures.contact {
                scenes.block(0.7)
                let frame=target.appKitFrame
                let hit=CGPoint(x:point.x,y:frame.maxY-(point.y-target.frame.minY))
                shield.showShield(at:frame,pointer:hit)
            }
        case .leftMouseDragged:
            guard let p = event.cgEvent?.location else { gestures.cancel(); return }
            gestures.move(to: p)
            if gestures.pressedTarget == nil { shield.hide() }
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
        scenes.block(max(cue == .landing ? 2.4 : 0, cue.duration+0.15))
        ripple.show(cue, at: target.appKitFrame)
    }

    func hideEffect() { shield.hide(); ripple.hide() }

    func perform(_ action: ClickSequence.Action, on target: PetTarget) {
        guard sameClient(target.process), capture == nil else { return }
        switch action {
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
