import AppKit

/// An opt-in test against the running desktop client. Never send input, move a
/// window, start a client, or inspect text. A mock window cannot pass this test.
@main @MainActor struct LiveSelection {
    static func fail(_ reason: String) -> Never {
        print("FAIL ·", reason)
        exit(1)
    }

    static func main() {
        let app = NSApplication.shared
        app.setActivationPolicy(.accessory)
        let workers = NSRunningApplication.runningApplications(withBundleIdentifier: "studio.doomcinematic.actions")
        guard workers.count == 1, let worker = workers.first else { fail("expected one running helper") }
        func now() -> Double { ProcessInfo.processInfo.systemUptime }
        func windows() -> [[String: Any]] {
            CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], 0) as? [[String: Any]] ?? []
        }
        let clients = NSRunningApplication.runningApplications(withBundleIdentifier: "com.openai.codex")
        let pets = windows().compactMap { w -> PetTarget? in
            guard let pid = w[kCGWindowOwnerPID as String] as? pid_t,
                  clients.contains(where: { $0.processIdentifier == pid }),
                  w[kCGWindowLayer as String] as? Int == 3,
                  let id = w[kCGWindowNumber as String] as? Int else { return nil }
            return PetTarget.lookup(id)
        }
        guard pets.count == 1, let pet = pets.first else { fail("show exactly one native Doom") }
        guard let top = NSScreen.screens.first?.frame.maxY else { fail("no display") }
        let start = now()
        var insideSince: Double?
        var outsideSince: Double?
        var press: CGPoint?
        var sawCast = false, hovered = false, dragged = false, released = false
        var hits = 0
        print("During a cast, hover over Doom's chest for 4 s, drag at least 12 pt, release and move away.")
        fflush(stdout)
        while now() - start < 60 {
            RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.026))
            guard let current = PetTarget.lookup(Int(pet.window)), current.process == pet.process,
                  current.frame.size == pet.frame.size, !worker.isTerminated else {
                fail("client, worker or size changed during the test")
            }
            let t = now()
            let layers = windows().filter { $0[kCGWindowOwnerPID as String] as? pid_t == worker.processIdentifier
                && $0[kCGWindowLayer as String] as? Int == 4 }
            guard layers.count <= 1 else { fail("simultaneous casting panels") }
            let point = NSEvent.mouseLocation
            let button = NSEvent.pressedMouseButtons & 1 != 0
            let frame = current.appKitFrame
            guard sawCast else {
                guard !layers.isEmpty && !frame.contains(point) else { continue }
                sawCast = true
                print("Native host and cast visible")
                fflush(stdout)
                continue
            }
            if let origin = press {
                if button {
                    let delta = hypot(origin.x - frame.minX, origin.y - frame.minY)
                    if delta >= 10 { dragged = true }
                } else {
                    released = dragged
                    press = nil
                }
                if !layers.isEmpty { fail("cast returned during drag") }
                continue
            }
            // Leave a small inset for the transparent corners and the client's controls.
            let chest = frame.insetBy(dx: frame.width * 0.385, dy: frame.height * 0.31)
            if chest.contains(point), current.contains(CGPoint(x: point.x, y: top - point.y)) {
                outsideSince = nil
                if insideSince == nil { insideSince = t }
                let duration = t - (insideSince ?? t)
                if duration < 0.15 { continue }
                guard layers.isEmpty else { fail("cast still covering the hovered pet") }
                guard NSWindow.windowNumber(at: point, belowWindowWithWindowNumber: 0) == Int(pet.window)
                else { fail("pointer routed behind the native pet") }
                hits += 1
                if !button, duration >= 3.1, !hovered {
                    hovered = true
                    print("Long hover reached native host")
                    fflush(stdout)
                }
                if hovered, button { press = frame.origin }
            } else {
                insideSince = nil
                if frame.insetBy(dx: -20, dy: -20).contains(point) || button { outsideSince = nil; continue }
                if outsideSince == nil { outsideSince = t }
                if released && !layers.isEmpty {
                    guard let layer = layers.first, let bounds = layer[kCGWindowBounds as String] as? [String: Double],
                          bounds["X"] == current.frame.minX, bounds["Y"] == current.frame.minY,
                          bounds["Width"] == current.frame.width, bounds["Height"] == current.frame.height
                    else { fail("resumed at an old position") }
                    print("PASS ·", hits, "native hits, long hover, actual drag and one aligned resumed cast")
                    return
                }
                if released && t - (outsideSince ?? t) > 5 { fail("cast did not resume after drag") }
            }
        }
        fail("incomplete live check: cast=\(sawCast) hover=\(hovered) drag=\(dragged) release=\(released)")
    }
}
