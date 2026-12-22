import Foundation

@main @MainActor final class PetGesturesTests: PetGestureOutput {
    private let anchor = CGPoint(x: 100, y: 93)
    private let original = PetTarget(window: 81, process: 42, frame: CGRect(x: 0, y: 0, width: 200, height: 217))
    private var active: PetTarget?
    private lazy var gestures = PetGestures(output: self)
    private var effects: [PetCue] = []
    private var commands: [ClickSequence.Action] = []
    private var interrupted: PetCue?
    private var visible: PetCue?
    private var clock: TimeInterval = 0

    func targetWindow(_ window: Int) -> PetTarget? { window == 81 ? active : nil }
    func show(_ cue: PetCue, on target: PetTarget) {
        effects.append(cue)
        visible = cue
        if interrupted == cue {
            DispatchQueue.main.async { self.gestures.cancel() }
        }
    }
    func hideEffect() { visible = nil }
    func perform(_ action: ClickSequence.Action, on target: PetTarget) {
        precondition(target == active, "stale window")
        precondition(action == .timer, "unexpected system action")
        commands.append(action)
    }

    private func fresh() {
        gestures.cancel()
        active = original
        effects.removeAll()
        commands.removeAll()
        interrupted = nil
        clock += 2
    }

    private func tap(_ point: CGPoint? = nil) {
        let point = point ?? anchor
        clock += 0.05
        gestures.begin(window: 81, point: { point }, time: clock, interval: 0.145)
        gestures.end(window: 81, at: point, time: clock + 0.012)
    }

    private func advance(_ seconds: TimeInterval) {
        let end = ProcessInfo.processInfo.systemUptime + seconds
        while ProcessInfo.processInfo.systemUptime < end {
            _ = RunLoop.main.run(mode: .default, before: Date(timeIntervalSinceNow: 0.008))
        }
    }

    private func test() {
        fresh()
        for (x,y,kind): (Int,Int,PetCue) in [(102,30,.crown),(65,103,.lightning),(124,83,.palm),(85,155,.seal)] {
            tap(CGPoint(x:x,y:y))
            precondition(visible == kind, "first release needs instant feedback")
        }
        advance(0.3)
        precondition(commands.isEmpty && !gestures.inProgress)
        fresh()
        // A hold on the third press cancels the queued timer and may
        // release only one eclipse.
        tap(); tap()
        clock += 0.06
        gestures.begin(window: 81, point: { self.anchor }, time: clock, interval: 1.15)
        gestures.end(window: 81, at: anchor, time: clock+0.91)
        gestures.end(window: 81, at: anchor, time: clock+0.95)
        advance(0.35)
        precondition(commands.isEmpty && effects == [.palm,.eclipse] && !gestures.inProgress)
        fresh()
        gestures.begin(window: 81, point: { self.anchor }, time: clock, interval: 0.5)
        gestures.move(to: CGPoint(x: 104, y: 93))
        gestures.end(window: 81, at: anchor, time: clock+1.55)
        precondition(effects == [.landing] && commands.isEmpty && !gestures.inProgress)
        fresh()
        tap(); tap()
        precondition(commands.isEmpty)
        advance(0.34)
        precondition(effects == [.palm,.timer] && commands == [.timer] && !gestures.inProgress)
        for count in [3, 4, 8] {
            fresh()
            tap(); tap()
            advance(0.03)
            precondition(effects == [.palm] && commands.isEmpty)
            for _ in 2..<count { tap() }
            precondition(gestures.inProgress && effects == [.palm] && commands.isEmpty)
            advance(0.31)
            precondition(effects == [.palm] && commands.isEmpty && !gestures.inProgress)
        }
        tap(); tap()
        advance(0.34)
        precondition(effects == [.palm,.palm,.timer] && commands == [.timer] && !gestures.inProgress)
        fresh()
        tap(); tap()
        clock += 0.06
        gestures.begin(window: 81, point: { self.anchor }, time: clock, interval: 0.145)
        gestures.move(to: CGPoint(x: 106, y: 93))
        gestures.move(to: anchor)
        gestures.end(window: 81, at: anchor, time: clock+0.021)
        advance(0.31)
        precondition(effects == [.palm,.landing] && commands.isEmpty)
        fresh()
        tap(); tap()
        gestures.begin(window: 4, point: { fatalError("read a foreign click") }, time: clock+0.04, interval: 0.145)
        advance(0.3)
        precondition(commands.isEmpty && !gestures.inProgress)
        fresh()
        tap(); tap()
        active = nil
        advance(0.3)
        precondition(commands.isEmpty && effects == [.palm])
        fresh()
        tap(); tap()
        active = PetTarget(window: 81, process: 43, frame: original.frame)
        advance(0.4)
        precondition(commands.isEmpty && effects == [.palm] && !gestures.inProgress)
        fresh()
        tap(); tap()
        let smaller = PetTarget(window: 81, process: 42, frame: CGRect(x: 47, y: 0, width: 105, height: 114))
        active = smaller
        advance(0.4)
        precondition(commands.isEmpty && effects == [.palm] && !gestures.inProgress)
        tap(CGPoint(x: 99, y: 20))
        precondition(visible == .crown)
        fresh()
        tap(); tap()
        active = PetTarget(window: 81, process: 42, frame: original.frame.offsetBy(dx: 5,dy: 0))
        advance(0.31)
        precondition(commands.isEmpty)
        fresh()
        // Sleep or a client exit after the time ring, before Clock opens.
        interrupted = .timer
        tap(); tap()
        advance(0.31)
        precondition(effects.last == .timer && commands.isEmpty && !gestures.inProgress)
        fresh()
        for i in 0..<300 {
            tap(); tap()
            if i.isMultiple(of: 3) { tap() }
            gestures.cancel()
        }
        tap()
        advance(0.41)
        precondition(commands.isEmpty && !gestures.inProgress)
        print("PASS · four immediate cues, one-shot hold, double-click timer, ignored multi-click, foreign window privacy, drag, sleep, stale PID, move, 300 cancellations")
    }

    static func main() { PetGesturesTests().test() }
}
