// swiftc studio/desk/ClickSequence.swift tests/ClickSequenceTests.swift -o /tmp/doom-click-test
import Foundation

@main
struct ClickTests {
    static func main() {
        var clicks = ClickSequence()
        let center = CGPoint(x: 60, y: 50)
        let drift = CGPoint(x: 61, y: 51)
        let other = CGPoint(x: 85, y: 70)
        func begin(_ t: TimeInterval, _ point: CGPoint = CGPoint(x: 60, y: 50)) {
            clicks.begin(at: point, time: t, interval: 0.45)
        }
        func tap(_ t: TimeInterval) -> ClickSequence.Action? {
            begin(t)
            return clicks.end(at: drift, time: t + 0.04)
        }

        precondition(tap(0) == nil && clicks.resolve() == .pet)
        precondition(tap(1) == nil && tap(1.15) == nil && clicks.resolve() == .timer)
        precondition(tap(2) == nil && tap(2.12) == nil)
        begin(2.29)
        precondition(!clicks.waiting && clicks.resolve() == nil)
        precondition(clicks.end(at: center, time: 2.33) == nil && clicks.waiting)
        precondition(!clicks.firstRelease)
        precondition(tap(2.45) == nil && clicks.waiting && !clicks.firstRelease)
        precondition(clicks.resolve() == nil && !clicks.waiting)
        precondition(tap(4) == nil && tap(4.12) == nil)
        begin(4.3)
        clicks.cancel()
        precondition(clicks.end(at: center, time: 4.41) == nil && clicks.resolve() == nil)
        precondition(tap(5) == nil)
        begin(5.12)
        precondition(clicks.end(at: other, time: 5.18) == nil && clicks.resolve() == nil)
        precondition(tap(6) == nil && tap(7) == nil && clicks.resolve() == .pet)
        precondition(tap(8) == nil)
        begin(8.08, other)
        precondition(clicks.end(at: other, time: 8.14) == nil && clicks.resolve() == .pet)

        // Crossing the drag threshold cancels the queued double even if the
        // final release comes back to the same position.
        precondition(tap(9) == nil && tap(9.12) == nil && clicks.waiting)
        begin(9.25)
        clicks.cancel()
        precondition(clicks.end(at: center, time: 9.4) == nil && !clicks.waiting)

        begin(10)
        let fourPoints = CGPoint(x: center.x + 4, y: center.y)
        precondition(clicks.end(at: fourPoints, time: 10.04) == nil && clicks.resolve() == nil)
        begin(10.9)
        let justUnder = CGPoint(x: center.x + 3.9, y: center.y)
        precondition(clicks.end(at: justUnder, time: 10.94) == nil && clicks.resolve() == .pet)

        // A third press that turns into a hold starts a fresh sequence.
        precondition(tap(11.9) == nil && tap(12.04) == nil)
        begin(12.18)
        precondition(clicks.end(at: center, time: 13.18) == nil && clicks.resolve() == .pet)

        // The click interval measures the starts of the presses.
        begin(14)
        precondition(clicks.end(at: center, time: 14.41) == nil)
        precondition(tap(14.62) == nil && clicks.resolve() == .pet)

        // Reject a stale release, and accept the next fresh group normally.
        precondition(tap(16) == nil)
        begin(16.16)
        precondition(clicks.end(at: center, time: 16.10) == nil && clicks.resolve() == nil)
        precondition(tap(17) == nil && clicks.resolve() == .pet)

        // No second wait for the time spent pressing. A third down event
        // cancels the deadline immediately, even before the third release.
        precondition(tap(18) == nil && clicks.firstRelease)
        precondition(abs(clicks.remainingDelay - 0.435) < 0.00001)
        begin(18.25)
        precondition(!clicks.firstRelease && clicks.remainingDelay == 0)
        precondition(clicks.end(at: center, time: 18.45) == nil)
        precondition(!clicks.firstRelease && abs(clicks.remainingDelay-0.275)<0.00001)
        begin(18.69)
        precondition(clicks.resolve() == nil)
        precondition(clicks.end(at: center, time: 18.74) == nil && clicks.waiting)
        precondition(abs(clicks.remainingDelay - 0.425) < 0.00001)
        precondition(clicks.resolve() == nil && !clicks.waiting)

        // A quick series stays together until the timeout, including taps
        // beyond the third. It can never resolve as a second double-click.
        for interval in [0.2, 0.35, 0.55, 0.85, 1.2] {
            for sample in 0...100 {
                let hold = interval * (0.04 + 0.84 * Double(sample) / 100)
                for i in 0..<8 {
                    let t = 19 + Double(i) * interval * 0.93
                    clicks.begin(at: center, time: t, interval: interval)
                    let output = clicks.end(at: center, time: t+hold)
                    precondition(output == nil && clicks.waiting)
                    precondition(clicks.firstRelease == (i == 0))
                    precondition(abs(clicks.remainingDelay-(interval-hold+0.025)) < 0.00001)
                }
                precondition(clicks.resolve() == nil && !clicks.waiting)
            }
        }
        precondition(tap(30) == nil && tap(30.15) == nil)
        precondition(clicks.resolve() == .timer && !clicks.waiting)

        print("PASS · click, double, ignored multi-click, drag threshold, hold, timeout, separation and stale release")
    }
}
