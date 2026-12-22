import AppKit
import QuartzCore
import SQLite3

// Prefer a live root turn across threads. Newer finished threads and
// short-lived child turns must not put an older, still-running task to sleep.
// This query never selects a message, title, item payload or file name.
struct WorkPhase: Equatable, Sendable {
    let started: Int64
    let active: Bool
    var finished = false
    var row: Int64 = 0
    static let quiet = WorkPhase(started: 0, active: false)
    func celebrates(_ previous: WorkPhase) -> Bool {
        finished && previous.active && previous.row == row && previous.started == started
    }
    static func read(_ path: String, now: Int64, watching: Int64 = 0) -> WorkPhase {
        var db: OpaquePointer?
        defer { sqlite3_close(db) }
        guard sqlite3_open_v2(path, &db, SQLITE_OPEN_READONLY | SQLITE_OPEN_NOMUTEX, nil) == SQLITE_OK else { return .quiet }
        let sql = """
        SELECT t.rowid, t.started_at, t.status='inProgress' AND t.completed_at IS NULL AS active,
               t.status='completed' AND t.completed_at IS NOT NULL
        FROM thread_turns t
        WHERE t.root_turn_id=t.turn_id AND t.started_at BETWEEN ?1 AND ?2
          AND (t.status!='inProgress' OR NOT EXISTS (
              SELECT 1 FROM thread_turns newer
              WHERE newer.thread_id=t.thread_id AND newer.rowid>t.rowid
                AND newer.root_turn_id=newer.turn_id))
        ORDER BY active DESC, (t.rowid=?3 AND t.status!='inProgress') DESC, t.rowid DESC LIMIT 1
        """
        var stmt: OpaquePointer?
        sqlite3_busy_timeout(db, 40)
        guard sqlite3_prepare_v2(db,sql,-1,&stmt,nil)==SQLITE_OK else { return .quiet }
        defer { sqlite3_finalize(stmt) }
        sqlite3_bind_int64(stmt, 1, now-86399)
        sqlite3_bind_int64(stmt, 2, now+5)
        sqlite3_bind_int64(stmt, 3, watching)
        guard sqlite3_step(stmt)==SQLITE_ROW else { return .quiet }
        let start = sqlite3_column_int64(stmt,1)
        guard start>0, start<=now+5, now-start<86400 else { return .quiet }
        return WorkPhase(started: start, active: sqlite3_column_int(stmt,2) == 1,
                         finished: sqlite3_column_int(stmt,3) == 1, row: sqlite3_column_int64(stmt,0))
    }
}

struct HoverGate {
    private var inside: Double?
    private var outside: Double?
    private var fired = false
    private var next = 0.0
    mutating func sample(_ part: PetCue?, now: Double) -> PetCue? {
        guard let part else {
            if outside == nil { outside = now }
            if now-(outside ?? now)>=0.38 { fired=false; inside=nil }
            return nil
        }
        outside=nil
        if inside == nil { inside=now }
        guard !fired, now-(inside ?? now)>=0.38 else { return nil }
        fired=true
        guard now>=next else { return nil }
        next=now+2.7
        return part == .seal ? .landing : part
    }
    mutating func block() { fired=true }
}

/// The native renderer changes poses before any continuation is visible.
/// Uptime keeps the pose and spell in phase through pauses and wall-clock changes.
struct WorkPlayback {
    enum NativeMotion {
        case running, hover, drag

        var duration: TimeInterval {
            switch self {
            case .running: 2.46
            case .hover: 2.52
            case .drag: 2.10
            }
        }
    }

    private static let settlingTime: TimeInterval = 0.14
    private var origin: TimeInterval?
    private var reservedUntil: TimeInterval = 0
    private var hovering = false
    private var pressingPet = false

    mutating func setWorking(_ working: Bool, at now: TimeInterval) {
        // Database timestamps identify old turns but have one-second resolution.
        // Start the delay at the moment the state transition was observed.
        origin = working ? now + NativeMotion.running.duration + Self.settlingTime : nil
    }

    mutating func reserve(_ motion: NativeMotion, at now: TimeInterval) {
        reservedUntil = max(reservedUntil, now + motion.duration + Self.settlingTime)
    }

    mutating func hover(_ inside: Bool, at now: TimeInterval) {
        if inside && !hovering { reserve(.hover, at: now) }
        hovering = inside
    }

    mutating func pointer(inside: Bool, pressed: Bool, at now: TimeInterval) {
        hover(inside, at: now)
        if pressed && inside { pressingPet = true }
        // Sample the actual button state, even after a release outside the pet.
        if !pressed && pressingPet {
            pressingPet = false
            reserve(.drag, at: now)
        }
    }

    func elapsed(at now: TimeInterval) -> TimeInterval? {
        guard let origin, now >= max(origin, reservedUntil), !pressingPet else { return nil }
        return now - origin
    }
}

struct SpellStrip {
    let frames: [(Double,Data)]
    let length: Double
    init?(_ data: Data) {
        // Only the new sleeve, shoulder, and spell pass may follow native poses.
        let signature = Data("DOOMRIG3".utf8)
        guard data.starts(with: signature) else { return nil }
        var pos=signature.count, timeline=[(Double,Data)](), time=0.0
        while pos<data.count {
            guard pos+8<=data.count, timeline.count<300 else { return nil }
            func word(_ offset:Int) -> Int {
                Int(data.withUnsafeBytes { UInt32(littleEndian:$0.loadUnaligned(fromByteOffset:offset,as:UInt32.self)) })
            }
            let ms=word(pos), n=word(pos+4)
            pos+=8
            guard (65...180).contains(ms), n>12, n<=data.count-pos else { return nil }
            let bytes=data.subdata(in:pos..<(pos+n))
            timeline.append((time,bytes))
            time+=Double(ms)/1000
            pos+=n
        }
        guard timeline.count==201, abs(time-20.16)<0.001 else { return nil }
        frames=timeline
        length=time
    }
    // Schedule the next pose on its authored timestamp. A bare 16 Hz timer
    // would alternate a 100 ms pose between 62.5 ms and 125 ms on screen.
    func delay(after index: Int, at elapsed: Double) -> Double {
        let boundary = index+1 < frames.count ? frames[index+1].0 : length
        return max(0, boundary - elapsed.truncatingRemainder(dividingBy: length))
    }
    func index(_ now:Double)->Int {
        let tick=now.truncatingRemainder(dividingBy:length)
        return frames.lastIndex(where: { $0.0 <= tick }) ?? 0
    }
}

/// AppKit can still be routing mouseDown to the document behind a visible
/// pet while the client updates its input region. Match the actual receiver,
/// not just a process, screen coordinate, or the frontmost *visual* layer.
struct NativeHitGate {
    private var acceptedSince: TimeInterval?
    private var wasNear = false
    private var outsideSince: TimeInterval?
    private(set) var canInteract = false

    mutating func reset() { self = Self() }

    // Reserve the approach to the pet. Once its own window has the mouse,
    // leave the existing hover animation time to finish, then continue work.
    mutating func permitsCasting(frame: CGRect, point: CGPoint, window: Int,
                                 receiver: () -> Int, now: TimeInterval) -> Bool {
        let inside = frame.contains(point)
        canInteract = inside && window > 0 && receiver() == window
        if canInteract {
            if acceptedSince == nil { acceptedSince = now }
        } else {
            acceptedSince = nil
        }
        let margin = min(12, max(5, frame.width * 0.055))
        if frame.insetBy(dx: -margin, dy: -margin).contains(point) {
            outsideSince = nil
            wasNear = true
            if inside { return canInteract && now - (acceptedSince ?? now) >= 0.14 }
            // Don't suspend an entire task for a cursor parked beside the pet.
            if approachSince == nil { approachSince = now }
            return now - (approachSince ?? now) >= 0.18
        }
        approachSince = nil
        guard wasNear else { return true }
        if outsideSince == nil { outsideSince = now }
        guard now - (outsideSince ?? now) >= 0.12 else { return false }
        wasNear = false
        return true
    }
    private var approachSince: TimeInterval?
}

// Option is sampled only over the visible pet, never as a keyboard event.
struct CaptureDwell {
    private var since: Double?
    private var fired = false
    var ready:Bool { since == nil && !fired }
    mutating func interrupt(released:Bool) {
        since=nil
        if released { fired=false }
    }
    mutating func sample(_ held: Bool, now: Double) -> Bool {
        guard held else { since=nil; fired=false; return false }
        guard !fired else { return false }
        guard let since else { self.since=now; return false }
        guard now-since >= 0.5 else { return false }
        fired=true
        return true
    }
}

@MainActor final class SceneDriver {
    var requestCapture: ((PetTarget)->Void)?
    var sizeChanged: (() -> Void)?
    var dismissTouches: (() -> Void)?
    private var dwell=CaptureDwell()
    private var hits = NativeHitGate()
    private final class PassThrough: NSPanel {
        override var canBecomeKey: Bool { false }
        override var canBecomeMain: Bool { false }
    }
    private var clock: Timer?
    private var signal: Timer?
    private var panel: NSPanel?
    private var target: PetTarget?
    private var input=HoverGate()
    private let response=MagicRipple()
    private var phase=WorkPhase.quiet
    private var playback = WorkPlayback()
    private var mutedUntil=0.0
    private var lastIndex = -1
    private var probeTime = 0.0
    private var nextInput = 0.0
    private var queryBusy=false
    private var suspended=false
    private var tokens=[NSObjectProtocol]()
    private lazy var strip: SpellStrip? = {
        guard let file=Bundle.main.url(forResource:"Spells",withExtension:"bin"),
              let bytes=try? Data(contentsOf:file, options:.mappedIfSafe) else {return nil}
        return SpellStrip(bytes)
    }()
    private var now:Double { ProcessInfo.processInfo.systemUptime }
    private var busy:(()->Bool)?
    func start(_ blocked:@escaping ()->Bool) {
        busy=blocked
        let center=NSWorkspace.shared.notificationCenter
        tokens.append(center.addObserver(forName:NSWorkspace.activeSpaceDidChangeNotification,
                                         object:nil,queue:.main) { [weak self] _ in
            MainActor.assumeIsolated {
                guard let self else { return }
                self.clear()
                self.dismissTouches?()
                self.dwell = CaptureDwell()
                self.input = HoverGate()
                self.hits.reset()
                self.target = nil
                self.probeTime = 0
                self.playback.pointer(inside: false, pressed: false, at: self.now)
            }
        })
        for name in [NSWorkspace.willSleepNotification,NSWorkspace.screensDidSleepNotification,NSWorkspace.sessionDidResignActiveNotification,
                     NSWorkspace.didWakeNotification,NSWorkspace.screensDidWakeNotification,NSWorkspace.sessionDidBecomeActiveNotification] {
            let sleep=[NSWorkspace.willSleepNotification,NSWorkspace.screensDidSleepNotification,NSWorkspace.sessionDidResignActiveNotification].contains(name)
            tokens.append(center.addObserver(forName:name,object:nil,queue:.main){ [weak self] _ in
                MainActor.assumeIsolated {
                    guard let self else { return }
                    self.suspended=sleep
                    self.hits.reset()
                    self.dwell=CaptureDwell()
                    self.clear()
                    self.probeTime=0
                    self.playback.pointer(inside: false, pressed: false, at: self.now)
                }
            })
        }
        clock=Timer.scheduledTimer(withTimeInterval:0.0625,repeats:true) { [weak self] _ in
            MainActor.assumeIsolated { self?.tick() }
        }
        clock?.tolerance=0.003
        signal=Timer.scheduledTimer(withTimeInterval:0.4,repeats:true) { [weak self] _ in
            MainActor.assumeIsolated { self?.poll() }
        }
        signal?.tolerance=0.035
        poll()
    }
    private func poll() {
        guard !suspended,!queryBusy,clock != nil else{return}
        queryBusy=true
        let path=FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".codex/thread_history_1.sqlite").path
        let watched = phase.active ? phase.row : 0
        DispatchQueue.global(qos:.utility).async { [weak self] in
            let result=WorkPhase.read(path,now:Int64(Date().timeIntervalSince1970),watching:watched)
            DispatchQueue.main.async { [weak self] in
                guard let self else{return}
                self.queryBusy=false
                if self.phase != result {
                    let mark = result.celebrates(self.phase)
                    // A parallel task ended and exposed an existing live task.
                    // No new native running animation starts on this transition.
                    if self.phase.active && result.active && result.row < self.phase.row {
                        self.phase = result
                        return
                    }
                    self.clear()
                    self.phase=result
                    self.playback.setWorking(result.active, at: self.now)
                    if mark, let target=self.target, self.busy?()==false, self.now>=self.mutedUntil,
                       PetTarget.lookup(Int(target.window))==target {
                        self.response.show(.crown,at:target.appKitFrame,completion:true)
                    }
                }
            }
        }
    }
    func stop() {
        clock?.invalidate();clock=nil
        signal?.invalidate();signal=nil
        tokens.forEach{NSWorkspace.shared.notificationCenter.removeObserver($0)}
        tokens.removeAll()
        busy=nil; clear()
    }
    func block(_ seconds:Double) {
        mutedUntil=max(mutedUntil,now+seconds)
        input.block()
        clear()
    }
    private func clear() {
        clearWork()
        response.hide()
    }
    private func clearWork() {
        if lastIndex >= 0 {
            panel?.orderOut(nil)
            panel?.contentView?.layer?.contents=nil
            lastIndex = -1
        }
    }
    private func find() -> PetTarget? {
        if let target,let same=PetTarget.lookup(Int(target.window)),same.process==target.process {return same}
        let ids=ClientIdentity.clients
        guard !ids.isEmpty, let windows=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],0) as? [[String:Any]] else{return nil}
        for w in windows {
            guard let pid=w[kCGWindowOwnerPID as String] as? pid_t, ids.contains(pid),
                  w[kCGWindowLayer as String] as? Int == 3,
                  let number=w[kCGWindowNumber as String] as? Int else{continue}
            if let result=PetTarget.lookup(number){return result}
        }
        return nil
    }
    private func tick(){
        let t=now
        guard !suspended, t>=nextInput else {return}
        let mouse = NSEvent.mouseLocation
        let buttons = NSEvent.pressedMouseButtons
        playback.pointer(inside: target?.appKitFrame.contains(mouse) == true,
                         pressed: buttons & 1 != 0, at: t)
        // A slider change also invalidates a pending click or Option hold.
        // Drop the old panel before any new frame is drawn, including while muted.
        if let prior = target, !prior.matchesCurrentSize {
            clear()
            hits.reset()
            sizeChanged?()
            target = nil
            dwell = CaptureDwell()
            input = HoverGate()
            probeTime = 0
            mutedUntil = 0
            playback.hover(false, at: t)
            playback.reserve(.running, at: t)
        }
        guard t>=mutedUntil, busy?()==false else {
            clearWork()
            hits.reset()
            dwell.interrupt(released: !(target?.appKitFrame.contains(NSEvent.mouseLocation) == true && NSEvent.modifierFlags.contains(.option)))
            return
        }
        nextInput=t+(phase.active ? 0.0:0.11)
        // Reacquire a moved or rebuilt host immediately on approach. A
        // stale window id must never count as a valid hit on another view.
        let approaching = target?.appKitFrame.insetBy(dx: -12, dy: -12).contains(mouse) == true
        if t>=probeTime || approaching {
            let current=find()
            if current != target {
                if target != nil { dismissTouches?() }
                if let prior = target, let current,
                   current.window == prior.window, current.process == prior.process,
                   current.frame.size == prior.frame.size {
                    let distance = hypot(current.frame.minX - prior.frame.minX,
                                         current.frame.minY - prior.frame.minY)
                    // Layout rounding alone must not keep postponing a cast.
                    if distance >= 4 { playback.reserve(.drag, at: t) }
                } else {
                    playback.hover(false, at: t)
                    if current != nil { playback.reserve(.running, at: t) }
                }
                hits.reset()
                dwell=CaptureDwell();clear();target=current;input=HoverGate()
            }
            probeTime=t+(current==nil ? 1.25 : (phase.active ? 0.19:0.56))
        }
        guard let target else{return}
        let frame=target.appKitFrame
        let inside = frame.contains(mouse)
        playback.pointer(inside: inside, pressed: buttons & 1 != 0, at: t)
        let canCast = hits.permitsCasting(frame: frame, point: mouse, window: Int(target.window),
            receiver: { NSWindow.windowNumber(at: mouse, belowWindowWithWindowNumber: 0) }, now: t)
        if !canCast { clearWork() }
        if inside && !hits.canInteract {
            response.hide()
            // Wait for a real native hit. Do not consume an Option hold or
            // show a fake hover cue on the window underneath.
            dwell.interrupt(released: !NSEvent.modifierFlags.contains(.option))
            _ = input.sample(nil, now: t)
            nextInput = t
            return
        }
        let part=hits.canInteract ? target.response(at:CGPoint(x:mouse.x,y:target.frame.minY+frame.maxY-mouse.y)) : nil
        let held = part != nil && buttons == 0 &&
            NSEvent.modifierFlags.intersection([.command,.control,.shift,.option]) == .option
        let beginHold = held && dwell.ready
        if dwell.sample(held,now:t) {
            block(0.65)
            requestCapture?(target)
            return
        }
        if held {
            nextInput=t
            if beginHold {
                clear()
                response.show(.selection,at:frame)
            }
            return
        }
        if let cue=input.sample(part,now:t) {
            clear()
            if buttons == 0 {response.show(cue,at:frame,pointer:mouse)}
        }
        guard canCast, let elapsed = playback.elapsed(at: t),
              !NSWorkspace.shared.accessibilityDisplayShouldReduceMotion else {
            clearWork()
            return
        }
        guard let strip else{return}
        let index=strip.index(elapsed)
        let deadline = t + strip.delay(after: index, at: elapsed)
        defer {
            // Retain the input polling bound, including during slow poses.
            clock?.fireDate = Date(timeIntervalSinceNow: min(0.0625, max(0.002, deadline - now)))
        }
        guard index != lastIndex else{return}
        if panel == nil {
            let p=PassThrough(contentRect:frame,styleMask:[.borderless,.nonactivatingPanel],backing:.buffered,defer:true)
            p.isOpaque=false;p.backgroundColor = .clear;p.hasShadow=false
            p.ignoresMouseEvents=true;p.hidesOnDeactivate=false;p.isMovable=false
            p.animationBehavior = .none
            // The host can raise its floating window again without changing its
            // bounds. Peer ordering would expose the resting arms over the cast.
            // Stay exactly one level above the host, below the status/gesture UI.
            p.level = NSWindow.Level(rawValue: NSWindow.Level.floating.rawValue + 1)
            p.collectionBehavior=[.moveToActiveSpace,.stationary,.ignoresCycle,.fullScreenAuxiliary]
            p.contentView?.wantsLayer=true
            panel=p
        }
        guard let panel, let layer=panel.contentView?.layer,
              let source=CGImageSourceCreateWithData(strip.frames[index].1 as CFData,nil),
              let image=CGImageSourceCreateImageAtIndex(source,0,nil) else{clear();return}
        CATransaction.begin();CATransaction.setDisableActions(true)
        if lastIndex<0 {
            response.hide()
            panel.setFrame(frame,display:false)
        }
        layer.contents=image
        layer.contentsGravity = .resize
        CATransaction.commit()
        if lastIndex<0 {
            panel.ignoresMouseEvents = true
            panel.orderFrontRegardless()
        }
        lastIndex=index
    }
}
