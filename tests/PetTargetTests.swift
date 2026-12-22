// swiftc studio/desk/PetTarget.swift tests/PetTargetTests.swift -o /tmp/doom-targets
import AppKit

@main
struct PetTargetTests {
    static func main() {
        func hit(_ rect: CGRect, bundle: String = "com.openai.codex", layer: Int = 3, visible: Bool = true) -> PetTarget? {
            PetTarget.match(id: 77, pid: 100, bundle: bundle, layer: layer, bounds: rect, onscreen: visible)
        }
        let samples: [(Int, Int, Int, Int)] = [(332,-623,968,47),(-535,-609,101,61),(-499,-644,137,26),(232,-180,868,490)]
        for (x,y,u,v) in samples {
            let window = CGRect(x:x,y:y,width:1138,height:1427)
            guard let t = hit(window) else { fatalError("missing host window") }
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
            precondition(hit(window, layer:0) == nil && hit(window, layer:25) == nil)
            precondition(hit(window, visible:false) == nil && hit(window, bundle:"org.example") == nil)
            precondition(hit(window.insetBy(dx:0,dy:1)) == nil)
        }
        print("PASS · four client placements, four spell regions, empty edges, wrong process, hidden or changed layout")
    }
}
