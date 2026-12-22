import AppKit
import QuartzCore

@main @MainActor
struct ViewportTests {
    static func main() {
        let ripple = MagicRipple()
        let screen = CGRect(x: -1440, y: -70, width: 1440, height: 900)
        let widths: [CGFloat] = [80, 96, 105, 112, 120, 144, 176, 200, 223, 224]
        for width in widths {
            let height = ceil(width * 13 / 12)
            let pet = CGRect(x: -800.33, y: 390.77, width: width, height: height)
            let expectedScale = min(width / 200, height / 217)
            for backing: CGFloat in [1, 2] {
                for fringe: CGFloat in [14, 22, 32, 44] {
                    let viewport = MagicRipple.viewport(over: pet, screen: screen, backingScale: backing, fringe: fringe)!
                    let ideal = pet.insetBy(dx: -fringe * expectedScale, dy: -fringe * expectedScale)
                    precondition(viewport.scale == expectedScale)
                    precondition(viewport.region.contains(ideal), "Panel rounds outwards")
                    for value in [viewport.region.minX, viewport.region.maxX, viewport.region.minY, viewport.region.maxY] {
                        precondition(value * backing == (value * backing).rounded(), "Panel is aligned to backing pixels")
                    }
                    let local = pet.offsetBy(dx: -viewport.region.minX, dy: -viewport.region.minY)
                    let palm = ripple.spritePoint(local, x: 142, fromTop: 91)
                    precondition(abs(palm.x + viewport.region.minX - (pet.minX + width * 0.71)) < 1e-6)
                    precondition(abs(palm.y + viewport.region.minY - (pet.maxY - height * 91 / 217)) < 1e-6)
                    if fringe == 32 {
                        let upperHoverSpark = pet.maxY + (9 + 8 + 1.9 + 3 * 1.9 * 1.9) * expectedScale
                        precondition(viewport.region.maxY >= upperHoverSpark)
                    }
                    if fringe == 44 {
                        let shieldTop = pet.midY + 0.12 * height / 2 + (113 * 1.041 + 2 + 3 * 5.8) * expectedScale
                        precondition(viewport.region.maxY >= shieldTop)
                    }
                }
                for (cornerX, cornerY) in [(screen.minX, screen.minY), (screen.maxX-width, screen.minY),
                                           (screen.minX, screen.maxY-height), (screen.maxX-width, screen.maxY-height)] {
                    let edgePet = CGRect(x: cornerX, y: cornerY, width: width, height: height)
                    let viewport = MagicRipple.viewport(over: edgePet, screen: screen, backingScale: backing, fringe: 44)!
                    precondition(screen.contains(viewport.region) && viewport.region.contains(edgePet))
                    let local = edgePet.offsetBy(dx: -viewport.region.minX, dy: -viewport.region.minY)
                    let origin = ripple.spritePoint(local, x: 100, fromTop: 217)
                    precondition(abs(origin.x + viewport.region.minX - edgePet.midX) < 1e-6)
                    precondition(abs(origin.y + viewport.region.minY - edgePet.minY) < 1e-6)
                }
            }
            // Exercise the runtime path constructors without creating windows.
            let world = CALayer()
            world.contentsScale = 2
            world.bounds = CGRect(x: 0, y: 0, width: width+88*expectedScale, height: height+88*expectedScale)
            let sprite = CGRect(x: 44*expectedScale, y: 44*expectedScale, width: width, height: height)
            ripple.crown(world, sprite, expectedScale, PetCue.crown.color, 1.24, false)
            ripple.lightning(world, sprite, expectedScale, PetCue.lightning.color, 0.93, false)
            ripple.seal(world, sprite, expectedScale, PetCue.seal.color, 1.16, false, landing: false)
            ripple.eclipse(world, sprite, expectedScale, PetCue.eclipse.color, 1.95, false)
            let shapes = (world.sublayers ?? []).compactMap { $0 as? CAShapeLayer }
            precondition(!shapes.isEmpty && shapes.allSatisfy { $0.contentsScale == 2 })
            for shape in shapes {
                guard let path = shape.path else { continue }
                precondition(path.boundingBoxOfPath.width.isFinite && path.boundingBoxOfPath.height.isFinite)
            }
        }
        print("PASS: 80–224 point sprites at 1x/2x, all screen corners, edge padding, anchors, and cue layer geometry.")
    }
}
