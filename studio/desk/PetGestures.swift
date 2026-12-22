import Foundation

/// Only the application delegate touches real windows, Clock or the
/// screenshot utility. Tests can run this exact input path without posting
/// mouse events or performing either system action.
@MainActor protocol PetGestureOutput: AnyObject {
    func targetWindow(_ window: Int) -> PetTarget?
    func show(_ cue: PetCue, on target: PetTarget)
    func hideEffect()
    func perform(_ action: ClickSequence.Action, on target: PetTarget)
}

@MainActor final class PetGestures {
    private weak var output: PetGestureOutput?
    private var sequence = ClickSequence()
    private var target: PetTarget?
    private var press: CGPoint?
    private var beganAt: TimeInterval?
    static let holdDuration: TimeInterval = 0.82
    private var dragged = false
    private var pending: DispatchWorkItem?
    private var revision: UInt64 = 0
    private(set) var selecting = false
    var starting: Bool { tracking && sequence.starting }
    var tracking: Bool { press != nil }
    var inProgress: Bool { target != nil || pending != nil || selecting }

    init(output: PetGestureOutput) { self.output = output }

    func cancel() {
        invalidate()
        clearTouches()
        selecting = false
        output?.hideEffect()
    }

    private func clearTouches() {
        sequence.cancel()
        press = nil
        beganAt = nil
        target = nil
        dragged = false
    }

    private func invalidate() {
        revision &+= 1
        pending?.cancel()
        pending = nil
    }

    private func after(_ seconds: TimeInterval, _ next: @escaping @MainActor (PetGestures) -> Void) {
        invalidate()
        let version = revision
        let task = DispatchWorkItem { [weak self] in
            guard let self, self.revision == version else { return }
            self.pending = nil
            next(self)
        }
        pending = task
        DispatchQueue.main.asyncAfter(deadline: .now() + seconds, execute: task)
    }

    /// A foreign click cancels any outstanding sequence without asking for
    /// that click's position. Only a confirmed pet window reaches point().
    func begin(window: Int, point: () -> CGPoint?, time: TimeInterval, interval: TimeInterval) {
        guard !selecting else { return }
        guard let hit = output?.targetWindow(window), let p = point(), hit.contains(p) else {
            if inProgress { cancel() }
            return
        }
        invalidate()
        if target != hit { clearTouches() }
        output?.hideEffect()
        target = hit
        press = p
        beganAt = time
        dragged = false
        sequence.begin(at: p, time: time, interval: interval)
    }

    func move(to p: CGPoint) {
        guard !dragged, let press else { return }
        if hypot(p.x - press.x, p.y - press.y) >= ClickSequence.dragDistance {
            dragged = true
            sequence.cancel()
            invalidate()
        }
    }

    func end(window: Int, at point: CGPoint, time: TimeInterval) {
        guard let target, let start = press, let beganAt else { return }
        press = nil
        self.beganAt = nil
        guard window == Int(target.window), let current = output?.targetWindow(window),
              current.process == target.process else { cancel(); return }
        if dragged || hypot(point.x - start.x, point.y - start.y) >= ClickSequence.dragDistance {
            clearTouches()
            if current.contains(point) { output?.show(.landing, on: current) }
            return
        }
        guard current == target, let cue = current.response(at: point) else { cancel(); return }
        // A deliberate stationary hold has its own one-shot response. It
        // never completes a double or triple, even at a slow system setting.
        if time.isFinite && time - beganAt >= Self.holdDuration {
            clearTouches()
            output?.show(.eclipse, on: current)
            return
        }
        if sequence.end(at: point, time: time) == .selection {
            clearTouches()
            selecting = true
            output?.show(.selection, on: current)
            after(PetCue.selection.duration + 0.035) { session in
                session.selecting = false
                session.output?.hideEffect()
                guard session.output?.targetWindow(window) == current else { return }
                session.output?.perform(.selection, on: current)
            }
        } else if sequence.waiting {
            // The first visual response can start on release. Only committing
            // the double-click needs to wait for a possible third press.
            if sequence.firstRelease { output?.show(cue, on: current) }
            after(sequence.remainingDelay) { session in
                let action = session.sequence.resolve()
                session.clearTouches()
                guard action == .timer, session.output?.targetWindow(window) == current else { return }
                session.output?.show(.timer, on: current)
                // Give Core Animation a frame before a cold Clock launch.
                session.after(0.055) { ready in
                    guard ready.output?.targetWindow(window) == current else { return }
                    ready.output?.perform(.timer, on: current)
                }
            }
        } else {
            clearTouches()
        }
    }
}
