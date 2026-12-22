import Foundation

/// A press tentatively extends a sequence. Only the release commits it.
/// The caller cancels as soon as any drag sample reaches the drag threshold.
struct ClickSequence {
    enum Action: Equatable { case pet, timer, selection }

    private struct Press {
        let point: CGPoint
        let began: TimeInterval
        let interval: TimeInterval
    }

    private struct CompletedClick {
        let point: CGPoint
        let began: TimeInterval
        let ended: TimeInterval
        let interval: TimeInterval
    }

    static let dragDistance: CGFloat = 4
    private static let clickSpacing: CGFloat = 9
    private var count = 0
    private var previous: CompletedClick?
    private var down: Press?
    var starting: Bool { down != nil && count == 0 }
    var waiting: Bool { down == nil && count > 0 }
    var firstRelease: Bool { waiting && count == 1 }

    // The next press is timed from the previous *press*, not its release.
    // Avoid waiting a second time for time already spent holding the mouse.
    // Leave a small allowance for a click already queued on the main thread.
    var remainingDelay: TimeInterval {
        guard waiting, let previous else { return 0 }
        return max(0, previous.interval - (previous.ended-previous.began)) + 0.025
    }

    mutating func begin(at point: CGPoint, time: TimeInterval, interval: TimeInterval) {
        guard point.x.isFinite, point.y.isFinite, time.isFinite, interval.isFinite, interval > 0 else {
            cancel()
            return
        }
        if down != nil { cancel() }
        if let previous, time < previous.ended || time - previous.began > interval ||
            Self.distance(point, previous.point) > Self.clickSpacing {
            cancel()
        }
        down = Press(point: point, began: time, interval: interval)
    }

    mutating func end(at point: CGPoint, time: TimeInterval) -> Action? {
        guard let press = down else { return nil }
        guard time.isFinite, time >= press.began, Self.distance(press.point, point) < Self.dragDistance else {
            cancel()
            return nil
        }
        // A held release is still a tap. It cannot finish an earlier multi-click.
        if time - press.began > press.interval { count = 0 }
        down = nil
        previous = CompletedClick(point: point, began: press.began, ended: time, interval: press.interval)
        count += 1
        if count == 3 {
            cancel()
            return .selection
        }
        return nil
    }

    mutating func resolve() -> Action? {
        guard waiting else { return nil }
        let action: Action = count == 2 ? .timer : .pet
        cancel()
        return action
    }

    mutating func cancel() { self = ClickSequence() }

    private static func distance(_ first: CGPoint, _ second: CGPoint) -> CGFloat {
        hypot(first.x - second.x, first.y - second.y)
    }
}
