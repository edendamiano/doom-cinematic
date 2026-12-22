import Foundation

@main
struct SessionTests {
    static func main() {
        var gate = SessionGate()
        typealias Decision = SessionGate.Decision
        func update(_ hosts: Set<pid_t>, _ running: Bool, _ time: TimeInterval) -> Decision {
            gate.update(hosts: hosts, running: running, now: time)
        }
        precondition(update([], false, 0) == .idle)
        guard case .launch(let first) = update([20], false, 1) else { fatalError("missing launch") }
        precondition(update([20], false, 1.1) == .idle)
        precondition(gate.finished(first, success: true, now: 1.2) == .checkAfter(0.4, first))
        precondition(update([20], false, 1.22) == .idle, "LaunchServices not visible yet")
        precondition(update([20], true, 1.3) == .idle)
        precondition(gate.update(hosts: [20], running: false, paused: true, now: 5) == .idle, "manual pause")
        precondition(gate.update(hosts: [20], running: false, paused: true, now: 3600) == .idle, "pause at wake")
        precondition(update([], false, 3700) == .idle)
        guard case .launch(let second) = update([21], false, 3701) else { fatalError("relaunch") }
        precondition(first != second)
        precondition(update([21, 22], true, 3702) == .idle)
        precondition(update([22], true, 3703) == .idle, "one remaining client")
        precondition(gate.finished(second, success: false, now: 3703.1) == .idle)
        precondition(update([23], true, 3704) == .idle)
        precondition(update([23], false, 3704.2) == .checkAfter(0.2,gate.generation))
        guard case .launch(let third) = update([23], false, 3704.41) else { fatalError("closing old helper") }
        precondition(update([], false, 3704.5) == .idle)
        precondition(gate.finished(third, success: false, now: 3704.6) == .idle, "stale completion")
        var time: TimeInterval = 4000
        for i in 1...4 {
            guard case .launch(let token) = update([31], false, time) else { fatalError("retry missing") }
            let decision = gate.finished(token, success: false, now: time)
            if i == 4 {
                precondition(decision == .idle)
                precondition(update([31], false, time+1000) == .idle)
            } else {
                guard case .checkAfter(let delay, let epoch) = decision else { fatalError("no delay") }
                precondition(epoch == token && delay > 0)
                precondition(update([31], false, time+delay/2) == .idle)
                time += delay
            }
        }
        var cold = SessionGate()
        precondition(cold.update(hosts: [10], running: true, now: 0) == .idle)
        precondition(cold.update(hosts: [10], running: false, paused: true, now: 0.25) == .idle)
        precondition(cold.update(hosts: [10], running: false, paused: true, now: 10) == .idle)
        var shortLived = SessionGate()
        guard case .launch(let fresh) = shortLived.update(hosts: [42], running: false, now: 0)
        else { fatalError("initial launch") }
        precondition(shortLived.finished(fresh, success: true, now: 0.1) == .checkAfter(0.4, fresh))
        precondition(shortLived.update(hosts: [42], running: false, now: 0.2) == .idle)
        precondition(shortLived.update(hosts: [42], running: false, now: 0.5) == .checkAfter(0.2, fresh))
        guard case .launch(let next) = shortLived.update(hosts: [42], running: false, now: 0.71)
        else { fatalError("no retry after an early exit") }
        precondition(next != fresh)
        precondition(shortLived.finished(fresh, success: true, now: 0.74) == .idle)
        precondition(shortLived.update(hosts: [42], running: true, now: 0.8) == .idle)
        precondition(shortLived.update(hosts: [42], running: false, now: 2) == .checkAfter(1.0,next))
        precondition(shortLived.update(hosts: [42], running: false, now: 2.95) == .idle)
        guard case .launch = shortLived.update(hosts: [42], running: false, now: 3) else { fatalError("missing recovery") }
        precondition(shortLived.update(hosts: [42], running: true, now: 3.3) == .idle)
        precondition(shortLived.update(hosts: [42], running: false, now: 5) == .idle)
        precondition(shortLived.update(hosts: [42], running: false, now: 8) == .idle)
        var late = SessionGate()
        guard case .launch(let old) = late.update(hosts: [9], running: false, now: 0) else { fatalError() }
        precondition(late.update(hosts: [9], running: true, now: 0.1) == .idle)
        precondition(late.update(hosts: [9], running: false, now: 0.2) == .checkAfter(0.2,old))
        guard case .launch(let replacement) = late.update(hosts: [9], running: false, now: 0.41) else { fatalError() }
        precondition(old != replacement)
        precondition(late.finished(old, success: true, now: 0.42) == .idle)
        precondition(late.finished(replacement, success: false, now: 0.45) == .checkAfter(1.25, replacement))
        var flicker = SessionGate()
        precondition(flicker.update(hosts: [70], running: true, now: 0) == .idle)
        precondition(flicker.update(hosts: [70], running: false, now: 12) == .checkAfter(1,1))
        precondition(flicker.update(hosts: [70], running: true, now: 12.02) == .idle)
        precondition(flicker.update(hosts: [70], running: true, now: 13) == .idle)
        precondition(flicker.update(hosts: [70], running: false, now: 32) == .checkAfter(1,1))
        precondition(flicker.update(hosts: [], running: false, now: 32.002) == .idle)
        precondition(flicker.update(hosts: [], running: false, now: 33) == .idle)
        // Replay noisy login notifications and rapid process turnover.
        var count = 0
        for id in 1...10_000 {
            let t = Double(id)*10
            for k in 0..<6 {
                if case .launch(let token) = cold.update(hosts: [Int32(id+40)], running: k>1, now: t+Double(k)*0.1) {
                    count += 1
                    _ = cold.finished(token, success: true, now: t+0.04)
                }
            }
            _ = cold.update(hosts: [], running: false, now: t+2)
        }
        precondition(count == 10_000)
        print("PASS · 10000 client sessions, starts, pause, wake, overlap, old completions and bounded retries")
    }
}
