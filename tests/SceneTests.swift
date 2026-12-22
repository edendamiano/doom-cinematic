import AppKit
import SQLite3
@main struct SceneTests {
 static func main() throws {
    var dwell=CaptureDwell()
    precondition(!dwell.sample(true,now:0))
    precondition(!dwell.sample(true,now:0.4))
    precondition(dwell.sample(true,now:0.5))
    for i in 1...300 {precondition(!dwell.sample(true,now:Double(i)))}
    precondition(!dwell.sample(false,now:301))
    precondition(!dwell.sample(true,now:302))
    precondition(dwell.sample(true,now:302.5))
    dwell.interrupt(released:false)
    precondition(!dwell.sample(true,now:304))
    dwell.interrupt(released:true)
    precondition(!dwell.sample(true,now:305))
    dwell.interrupt(released:false)
    precondition(!dwell.sample(true,now:309))
    precondition(dwell.sample(true,now:309.5))
    var gate=HoverGate()
    precondition(gate.sample(.palm,now:0)==nil)
    precondition(gate.sample(.palm,now:0.33)==nil)
    precondition(gate.sample(.palm,now:0.4) == .palm)
    for i in 1...400 {precondition(gate.sample(.crown,now:0.4+Double(i)*0.1)==nil)}
    _=gate.sample(nil,now:41)
    _=gate.sample(nil,now:41.5)
    _=gate.sample(.crown,now:42)
    precondition(gate.sample(.crown,now:42.4) == .crown)
    var quick=HoverGate()
    _=quick.sample(.seal,now:0)
    quick.block()
    precondition(quick.sample(.seal,now:0.55)==nil)
    let data=try Data(contentsOf:URL(fileURLWithPath:CommandLine.arguments[1]))
    guard let strip=SpellStrip(data) else{fatalError("Missing work loop")}
    precondition(strip.index(0)==0 && strip.index(strip.length)==0)
    for (i,(time,bytes)) in strip.frames.enumerated(){
        precondition(strip.index(time+0.01)==i)
        guard let image=CGImageSourceCreateWithData(bytes as CFData,nil),
              CGImageSourceCreateImageAtIndex(image,0,nil)?.width==384 else{fatalError("Invalid frame")}
    }
    precondition(SpellStrip(Data(data.prefix(data.count-1)))==nil)
    precondition(SpellStrip(Data(data.dropFirst(8))) == nil, "Rejected old torso overlay")
    precondition(SpellStrip(Data("DOOMFX01".utf8) + data.dropFirst(8)) == nil)
    let url=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    let path=url.path
    precondition(WorkPhase.read(path,now:100000) == .quiet)
    precondition(!FileManager.default.fileExists(atPath:path))
    var db:OpaquePointer?
    precondition(sqlite3_open(path,&db)==SQLITE_OK)
    defer{sqlite3_close(db);try? FileManager.default.removeItem(at:url)}
    func sql(_ query:String){precondition(sqlite3_exec(db,query,nil,nil,nil)==SQLITE_OK)}
    sql("CREATE TABLE thread_turns (turn_id TEXT,root_turn_id TEXT,status TEXT,started_at INTEGER,completed_at INTEGER)")
    sql("INSERT INTO thread_turns VALUES ('a','a','inProgress',99999,NULL),('b','a','completed',99999,100000)")
    precondition(WorkPhase.read(path,now:100000).active)
    precondition(!WorkPhase.read(path,now:200000).active)
    for status in ["waiting","interrupted","failed","completed"] {
        sql("UPDATE thread_turns SET status='"+status+"' WHERE turn_id='a'")
        precondition(!WorkPhase.read(path,now:100000).active)
    }
    let previous=WorkPhase(started:99999,active:true)
    sql("UPDATE thread_turns SET completed_at=100000 WHERE turn_id='a'")
    let complete=WorkPhase.read(path,now:100001)
    precondition(complete.celebrates(previous) && !complete.celebrates(complete) && !complete.celebrates(.quiet))
    print("PASS · stable hover, drag suppression, 201 magic layers, read-only root task state, interruptions and completion")
 }
}
