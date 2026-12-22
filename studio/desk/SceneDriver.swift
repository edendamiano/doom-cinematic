import AppKit
import QuartzCore
import SQLite3

// Only the latest top-level turn, never a tool's own short-lived child turn.
// This query never selects a message, title, item payload or file name.
struct WorkPhase: Equatable, Sendable {
    let started: Int64
    let active: Bool
    var finished = false
    static let quiet = WorkPhase(started: 0, active: false)
    func celebrates(_ previous: WorkPhase) -> Bool {
        finished && previous.active && previous.started == started
    }
    static func read(_ path: String, now: Int64) -> WorkPhase {
        var db: OpaquePointer?
        defer { sqlite3_close(db) }
        guard sqlite3_open_v2(path, &db, SQLITE_OPEN_READONLY | SQLITE_OPEN_NOMUTEX, nil) == SQLITE_OK else { return .quiet }
        let sql = """
        SELECT started_at, status='inProgress' AND completed_at IS NULL, status='completed' AND completed_at IS NOT NULL
        FROM thread_turns WHERE root_turn_id=turn_id
        ORDER BY rowid DESC LIMIT 1
        """
        var stmt: OpaquePointer?
        guard sqlite3_prepare_v2(db,sql,-1,&stmt,nil)==SQLITE_OK else { return .quiet }
        defer { sqlite3_finalize(stmt) }
        guard sqlite3_step(stmt)==SQLITE_ROW else { return .quiet }
        let start = sqlite3_column_int64(stmt,0)
        guard start>0, start<=now+5, now-start<86400 else { return .quiet }
        return WorkPhase(started:start,active:sqlite3_column_int(stmt,1)==1,finished:sqlite3_column_int(stmt,2)==1)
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

struct SpellStrip {
    let frames: [(Double,Data)]
    let length: Double
    init?(_ data: Data) {
        // Reject legacy strips that included a second animated torso.
        let signature = Data("DOOMFX02".utf8)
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
    func index(_ now:Double)->Int {
        let tick=now.truncatingRemainder(dividingBy:length)
        return frames.lastIndex(where: { $0.0 <= tick }) ?? 0
    }
}

// The native client is the only renderer of the figure. The strip is spell geometry only.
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
                self?.clear()
                self?.dismissTouches?()
                self?.dwell = CaptureDwell()
                self?.input = HoverGate()
                self?.target = nil
                self?.probeTime = 0
            }
        })
        for name in [NSWorkspace.willSleepNotification,NSWorkspace.screensDidSleepNotification,NSWorkspace.sessionDidResignActiveNotification,
                     NSWorkspace.didWakeNotification,NSWorkspace.screensDidWakeNotification,NSWorkspace.sessionDidBecomeActiveNotification] {
            let sleep=[NSWorkspace.willSleepNotification,NSWorkspace.screensDidSleepNotification,NSWorkspace.sessionDidResignActiveNotification].contains(name)
            tokens.append(center.addObserver(forName:name,object:nil,queue:.main){ [weak self] _ in
                MainActor.assumeIsolated {
                    self?.suspended=sleep
                    self?.dwell=CaptureDwell()
                    self?.clear()
                    self?.probeTime=0
                }
            })
        }
        clock=Timer.scheduledTimer(withTimeInterval:0.0625,repeats:true) { [weak self] _ in
            MainActor.assumeIsolated { self?.tick() }
        }
        clock?.tolerance=0.009
        signal=Timer.scheduledTimer(withTimeInterval:1.0,repeats:true) { [weak self] _ in
            MainActor.assumeIsolated { self?.poll() }
        }
        signal?.tolerance=0.14
        poll()
    }
    private func poll() {
        guard !suspended,!queryBusy,clock != nil else{return}
        queryBusy=true
        let path=FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".codex/thread_history_1.sqlite").path
        DispatchQueue.global(qos:.utility).async { [weak self] in
            let result=WorkPhase.read(path,now:Int64(Date().timeIntervalSince1970))
            DispatchQueue.main.async { [weak self] in
                guard let self else{return}
                self.queryBusy=false
                if self.phase != result {
                    let mark = result.celebrates(self.phase)
                    self.clear()
                    self.phase=result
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
        if lastIndex >= 0 {
            panel?.orderOut(nil)
            panel?.contentView?.layer?.contents=nil
            lastIndex = -1
        }
        response.hide()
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
        // A slider change also invalidates a pending click or Option hold.
        // Drop the old panel before any new frame is drawn, including while muted.
        if let prior = target, !prior.matchesCurrentSize {
            clear()
            sizeChanged?()
            target = nil
            dwell = CaptureDwell()
            input = HoverGate()
            probeTime = 0
            mutedUntil = 0
        }
        guard t>=mutedUntil, busy?()==false else {
            dwell.interrupt(released: !(target?.appKitFrame.contains(NSEvent.mouseLocation) == true && NSEvent.modifierFlags.contains(.option)))
            return
        }
        nextInput=t+(phase.active ? 0.0:0.11)
        if t>=probeTime {
            let current=find()
            if current != target {
                if target != nil { dismissTouches?() }
                dwell=CaptureDwell();clear();target=current;input=HoverGate()
            }
            probeTime=t+(current==nil ? 1.25 : (phase.active ? 0.19:0.56))
        }
        guard let target else{return}
        let frame=target.appKitFrame
        let mouse=NSEvent.mouseLocation
        let part=frame.contains(mouse) ? target.response(at:CGPoint(x:mouse.x,y:target.frame.minY+frame.maxY-mouse.y)) : nil
        let held = part != nil && NSEvent.pressedMouseButtons == 0 &&
            NSEvent.modifierFlags.intersection([.command,.control,.shift,.option]) == .option
        let beginHold = held && dwell.ready
        if dwell.sample(held,now:t), PetTarget.lookup(Int(target.window)) == target,
           NSWindow.windowNumber(at:mouse,belowWindowWithWindowNumber:0) == Int(target.window) {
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
            if NSEvent.pressedMouseButtons==0 {response.show(cue,at:frame,pointer:mouse)}
        }
        if part != nil { if lastIndex>=0 {clear()};return }
        if lastIndex<0 && phase.active {response.hide()}
        guard phase.active, Date().timeIntervalSince1970-Double(phase.started)>2.55,
              !NSWorkspace.shared.accessibilityDisplayShouldReduceMotion else {
            if lastIndex>=0 {clear()}
            return
        }
        guard let strip else{return}
        let index=strip.index(max(0,Date().timeIntervalSince1970-Double(phase.started)-2.55))
        guard index != lastIndex else{return}
        if panel == nil {
            let p=PassThrough(contentRect:frame,styleMask:[.borderless,.nonactivatingPanel],backing:.buffered,defer:true)
            p.isOpaque=false;p.backgroundColor = .clear;p.hasShadow=false
            p.ignoresMouseEvents=true;p.hidesOnDeactivate=false;p.isMovable=false
            p.animationBehavior = .none;p.level = .floating
            p.collectionBehavior=[.moveToActiveSpace,.stationary,.ignoresCycle,.fullScreenAuxiliary]
            p.contentView?.wantsLayer=true
            panel=p
        }
        guard let panel, let layer=panel.contentView?.layer,
              let source=CGImageSourceCreateWithData(strip.frames[index].1 as CFData,nil),
              let image=CGImageSourceCreateImageAtIndex(source,0,nil) else{clear();return}
        CATransaction.begin();CATransaction.setDisableActions(true)
        if lastIndex<0 {panel.setFrame(frame,display:false)}
        layer.contents=image
        layer.contentsGravity = .resize
        CATransaction.commit()
        if lastIndex<0 {panel.order(.above,relativeTo:Int(target.window))}
        lastIndex=index
    }
}
