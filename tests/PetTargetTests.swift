// swiftc studio/desk/PetTarget.swift tests/PetTargetTests.swift -o /tmp/doom-targets
import AppKit

@main
struct PetTargetTests {
    static func main() throws {
        func hit(_ rect: CGRect, width: Int, bundle: String = "com.openai.codex", layer: Int = 3,
                 visible: Bool = true) -> PetTarget? {
            PetTarget.match(id: 77, pid: 100, bundle: bundle, layer: layer, bounds: rect,
                            onscreen: visible, width: width)
        }
        let samples: [(Int, Int, Int, Int)] = [(332,-623,968,47),(-535,-609,101,61),(-499,-644,137,26),(232,-180,868,490)]
        for (x,y,u,v) in samples {
            let window = CGRect(x:x,y:y,width:1138,height:1427)
            guard let t = hit(window, width: 200) else { fatalError("missing host window") }
            precondition(t.frame == CGRect(x:u,y:v,width:200,height:217))
            for (dx,dy) in [(100,42),(107,90),(144,109),(92,193)] {
                precondition(t.contains(CGPoint(x:u+dx,y:v+dy)))
            }
            for (dx,dy) in [(-1,50),(9,67),(100,0),(179,25),(107,220),(180,202),(230,78)] {
                precondition(!t.contains(CGPoint(x:u+dx,y:v+dy)))
            }
            for (dx,dy) in [(64,17),(135,24),(151,51),(39,82),(37,128),(44,199),(156,204)] {
                precondition(t.response(at: CGPoint(x:u+dx,y:v+dy)) == nil)
            }
            for (dx,dy,kind): (Int,Int,PetCue) in [
                (100,38,.crown), (74,71,.lightning), (61,118,.lightning),
                (100,90,.palm), (145,85,.palm), (163,79,.palm), (102,163,.seal), (120,202,.seal)
            ] {
                precondition(t.response(at: CGPoint(x:u+dx,y:v+dy)) == kind)
            }
            precondition(t.response(at: CGPoint(x:CGFloat.nan,y:0)) == nil)
            precondition(t.response(at: CGPoint(x:0,y:CGFloat.infinity)) == nil)
            precondition(hit(window, width: 200, layer: 0) == nil && hit(window, width: 200, layer: 25) == nil)
            precondition(hit(window, width: 200, visible: false) == nil)
            precondition(hit(window, width: 200, bundle: "org.example") == nil)
            precondition(hit(window.insetBy(dx: 0, dy: 1), width: 200) == nil)
        }

        let measured = CGRect(x: 380, y: -644, width: 1138, height: 1427)
        precondition(hit(measured, width: 105)?.frame == CGRect(x: 1063, y: 26, width: 105, height: 114),
                     "The 105-point native measurement must match")
        let body: [(CGFloat, CGFloat, PetCue)] = [
            (100, 38, .crown), (74, 71, .lightning), (61, 118, .lightning),
            (100, 90, .palm), (145, 85, .palm), (163, 79, .palm),
            (102, 163, .seal), (120, 202, .seal)
        ]
        let empty: [(CGFloat, CGFloat)] = [
            (-1, 50), (9, 67), (100, 0), (179, 25), (107, 220), (180, 202), (230, 78),
            (64, 17), (135, 24), (151, 51), (39, 82), (37, 128), (44, 199), (156, 204)
        ]
        for width in 80...224 {
            let x = measured.minX + 736 - ceil(CGFloat(width) / 2)
            let height = ceil(CGFloat(width) * 13 / 12)
            let expected = CGRect(x: x, y: 26, width: CGFloat(width), height: height)
            guard let target = hit(measured, width: width) else { fatalError("Missing width \(width)") }
            precondition(target.frame == expected, "Wrong rectangle at width \(width)")
            func scaled(_ u: CGFloat, _ v: CGFloat) -> CGPoint {
                CGPoint(x: expected.minX + u/200 * expected.width,
                        y: expected.minY + v/217 * expected.height)
            }
            for (u, v, cue) in body {
                precondition(target.response(at: scaled(u, v)) == cue,
                             "Wrong body region at width \(width), pose point \(u), \(v)")
            }
            for (u, v) in empty {
                precondition(!target.contains(scaled(u, v)),
                             "Transparent point hit at width \(width), pose point \(u), \(v)")
            }
        }
        for invalid in [Int.min, -1, 0, 79, 225, Int.max] {
            precondition(hit(measured, width: invalid) == nil, "Accepted invalid width \(invalid)")
        }

        let desktop = "[desktop]\nselected-avatar-id=\"custom:doom-cinematic\"\n"
        precondition(PetSizing.width(in: desktop) == 112, "The selected pet defaults to 112 points")
        for width in 80...224 {
            let toml = desktop + "avatar-overlay-mascot-width-px = \(width)\n"
            precondition(PetSizing.width(in: toml) == width, "Could not read valid width \(width)")
        }
        for invalid in ["-1", "0", "79", "225", "105.5", "\"105\"", "true", "999999999999999999999999999"] {
            let toml = desktop + "avatar-overlay-mascot-width-px = \(invalid)\n"
            precondition(PetSizing.width(in: toml) == nil, "Accepted invalid TOML width \(invalid)")
        }
        precondition(PetSizing.width(in: "[desktop]\navatar-overlay-mascot-width-px = 105\n") == nil)
        precondition(PetSizing.width(in: """
            [desktop]
            selected-avatar-id = "custom:another-pet"
            avatar-overlay-mascot-width-px = 105
            """) == nil)
        precondition(PetSizing.width(in: "[other]\nselected-avatar-id=\"custom:doom-cinematic\"\n") == nil)
        precondition(PetSizing.width(in: desktop + "[other]\navatar-overlay-mascot-width-px = 105\n") == 112)
        precondition(PetSizing.width(in: """
            [other]
            avatar-overlay-mascot-width-px = 80

            [desktop]
            avatar-overlay-mascot-width-px = 105 # native measurement
            selected-avatar-id = "custom:doom-cinematic"

            [details]
            avatar-overlay-mascot-width-px = 224
            """) == 105)

        let file = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: file) }
        var sizing = PetSizing(file: file)
        precondition(sizing.currentWidth() == nil)
        for n in [200, 105, 224, 80, 112, 105] {
            let settings = desktop + "avatar-overlay-mascot-width-px = \(n)\n"
            try settings.write(to: file, atomically: true, encoding: .utf8)
            precondition(sizing.currentWidth() == n && sizing.currentWidth() == n)
        }
        try "[desktop]\nselected-avatar-id='other'".write(to: file, atomically: true, encoding: .utf8)
        precondition(sizing.currentWidth() == nil)
        print("PASS · widths 80–224, native alignment, hits, TOML resize and switching pets")
    }
}
