import AppKit
import SQLite3
@main struct SceneTests {
 private struct SeededRandom: RandomNumberGenerator {
    var state: UInt64
    mutating func next() -> UInt64 {
        state = state &* 6_364_136_223_846_793_005 &+ 1_442_695_040_888_963_407
        return state
    }
 }

 static func spellOrdering() {
    var openers = Set<Int>()
    var openingCycles = Set<[Int]>()
    var transitions = 0
    var similarNeighbors = 0
    var similarBoundaries = 0
    var similarTriples = 0
    var rounds = 0
    var sharedPairs = 0
    let stance = [0, 1, 2, 1, 2, 1, 2]
    func pair(_ a: Int, _ b: Int) -> Int { min(a, b) * 7 + max(a, b) }
    func pairs(_ round: [Int]) -> Set<Int> { Set(zip(round, round.dropFirst()).map { pair($0.0, $0.1) }) }
    for seed in 1...128 {
        var random = SeededRandom(state: UInt64(seed))
        var order = SpellOrder()
        var recent = [Int]()
        var startsFromB = false
        for cycle in 0..<32 {
            let sequence = (0..<14).map { _ in order.next(using: &random) }
            if cycle == 0 {
                openers.insert(sequence[0])
                openingCycles.insert(sequence)
                startsFromB = sequence[0] >= 7
            }
            precondition(Set(sequence) == Set(0..<14))
            let spells = sequence.map { $0 % 7 }
            let first = Array(spells.prefix(7))
            let second = Array(spells.suffix(7))
            precondition(Set(first).count == 7 && Set(second).count == 7 && first != second)
            rounds += 1
            sharedPairs += pairs(first).intersection(pairs(second)).count
            for (index, variant) in sequence.enumerated() {
                precondition((variant >= 7) == (index.isMultiple(of: 2) == startsFromB))
                let cast = spells[index]
                precondition(!recent.suffix(3).contains(cast))
                if let previous = recent.last {
                    transitions += 1
                    if [pair(0, 3), pair(2, 5)].contains(pair(previous, cast)) {
                        similarNeighbors += 1
                        if index.isMultiple(of: 7) { similarBoundaries += 1 }
                    }
                    if recent.count >= 2, stance[cast] != 0, stance[cast] == stance[previous],
                       stance[cast] == stance[recent[recent.count - 2]] {
                        similarTriples += 1
                    }
                }
                recent.append(cast)
            }
        }
        // A task may start between any two casts. Pick either entry pose and
        // retain the short repetition guard across the change.
        for cut in 0..<14 {
            for _ in 0..<cut { recent.append(order.next(using: &random) % 7) }
            order.startTask()
            let opener = order.next(using: &random)
            precondition(!recent.suffix(3).contains(opener % 7))
            recent.append(opener % 7)
        }
    }
    precondition(Set(openers.map { $0 % 7 }).count == 7)
    precondition(Set(openers.map { $0 / 7 }).count == 2)
    precondition(openingCycles.count >= 100)
    precondition(similarNeighbors * 50 < transitions)
    precondition(similarBoundaries * 300 < transitions)
    precondition(similarTriples * 40 < transitions)
    precondition(sharedPairs * 10 < rounds * 31)
    print("Measured", transitions, "transitions in", rounds, "cycles ·", similarNeighbors,
          "similar neighbors,", similarBoundaries, "at boundaries,", similarTriples,
          "same-stance triples,", sharedPairs, "shared pairs")
 }

 static func spellTiming(_ strip: SpellStrip) {
    var fine = SpellTimeline()
    var sparse = SpellTimeline()
    var fineRandom = SeededRandom(state: 17)
    var sparseRandom = SeededRandom(state: 17)
    var time = 0.0
    var fast = false
    var slow = false
    var seen = [Int]()
    var startsFromB = false
    for index in 0..<42 {
        let opening = fine.sample(at: time + 0.00001, in: strip, using: &fineRandom)
        if index == 0 { startsFromB = opening.segment >= 7 }
        precondition(opening.frame == 0 && (opening.segment >= 7) == (index.isMultiple(of: 2) == startsFromB))
        precondition((0.94...1.06).contains(opening.speed))
        fast = fast || opening.speed > 1
        slow = slow || opening.speed < 1
        let clip = strip.segments[opening.segment]
        let duration = clip.length / opening.speed
        precondition(abs(opening.delay - (clip.end(of: 0) / opening.speed - 0.00001)) < 0.000001)
        let middleTime = time + clip.frames[20].time / opening.speed + 0.00001
        let middle = fine.sample(at: middleTime, in: strip, using: &fineRandom)
        precondition(middle.segment == opening.segment && middle.frame == 20 && middle.speed == opening.speed)
        let closing = fine.sample(at: time + duration - 0.00001, in: strip, using: &fineRandom)
        precondition(closing.segment == opening.segment && closing.frame == 39 && closing.speed == opening.speed)
        if index.isMultiple(of: 11) {
            let resumed = sparse.sample(at: time + duration - 0.00001, in: strip, using: &sparseRandom)
            precondition(resumed.key == closing.key && resumed.speed == closing.speed)
        }
        seen.append(opening.segment % 7)
        time += duration
    }
    precondition(fast && slow)
    fine.startTask()
    let next = fine.sample(at: 0, in: strip, using: &fineRandom)
    precondition(next.frame == 0 && !seen.suffix(3).contains(next.segment % 7))
 }

 static func playbackTiming() {
    var work = WorkPlayback()
    precondition(work.elapsed(at: 10) == nil)
    work.setWorking(true, at: 100)
    precondition(work.elapsed(at: 102.46) == nil)
    precondition(abs((work.elapsed(at: 102.7) ?? -1) - 0.1) < 0.000001)

    work.pointer(inside: true, pressed: false, at: 110)
    precondition(work.elapsed(at: 112.52) == nil)
    for i in 0...400 {
        let now = 112.7 + 0.1 * Double(i)
        work.pointer(inside: true, pressed: false, at: now)
        // The timeline advances while NativeHitGate keeps the panel hidden.
        precondition(abs((work.elapsed(at: now) ?? -1) - (now - 102.6)) < 0.000001)
    }

    work.pointer(inside: true, pressed: true, at: 160)
    work.pointer(inside: false, pressed: true, at: 165)
    precondition(work.elapsed(at: 167) == nil)
    work.pointer(inside: false, pressed: false, at: 170)
    precondition(work.elapsed(at: 172.10) == nil)
    precondition(abs((work.elapsed(at: 172.4) ?? -1) - (172.4 - 102.6)) < 0.000001)

    // Reacquiring a resized pet reserves its native pose without restarting the strip.
    work.reserve(.running, at: 180)
    work.reserve(.drag, at: 180.1)
    precondition(work.elapsed(at: 182.46) == nil)
    precondition(abs((work.elapsed(at: 182.7) ?? -1) - (182.7 - 102.6)) < 0.000001)
    work.setWorking(false, at: 190)
    precondition(work.elapsed(at: 192) == nil)
    work.setWorking(true, at: 193)
    precondition(work.elapsed(at: 195.46) == nil)
    precondition(abs((work.elapsed(at: 195.7) ?? -1) - 0.1) < 0.000001)
 }

 static func hitRouting() {
    for width in 80...224 {
        let frame=CGRect(x:-140,y:200,width:CGFloat(width),height:ceil(CGFloat(width)*13/12))
        let point=CGPoint(x:frame.midX,y:frame.midY)
        var hits=NativeHitGate()
        func allow(_ x:CGFloat,_ receiver:Int,_ now:Double)->Bool {
            hits.permitsCasting(frame:frame,point:CGPoint(x:x,y:point.y),window:12,
                receiver:{precondition(frame.contains(CGPoint(x:x,y:point.y)));return receiver},now:now)
        }
        precondition(allow(frame.minX-30,0,1))
        precondition(!allow(frame.minX-3,0,2))
        precondition(!allow(frame.minX-3,0,2.3) && !hits.canInteract)
        // A covering document, or a different window of the same app.
        for i in 1...60 {
            precondition(!allow(point.x,11,3+Double(i)*0.1) && !hits.canInteract)
        }
        precondition(!allow(point.x,12,10) && hits.canInteract)
        // A stationary pointer must still reach the pet after its native
        // hover timer has expired, even if the receiver briefly changes.
        for i in 1...100 {
            precondition(!allow(point.x,12,10+Double(i)*0.5) && hits.canInteract)
        }
        precondition(!allow(point.x,0,61) && !hits.canInteract)
        precondition(!allow(point.x,12,61.05) && hits.canInteract)
        hits.reset()
        precondition(!allow(point.x,12,70) && hits.canInteract)
        precondition(!allow(frame.maxX+20,0,71))
        precondition(allow(frame.maxX+20,0,71.15) && !hits.canInteract)
    }
    var hold=CaptureDwell()
    precondition(!hold.sample(true,now:1))
    hold.interrupt(released:false)
    precondition(!hold.sample(true,now:1.6))
    precondition(hold.sample(true,now:2.15))
    hold.interrupt(released:false)
    precondition(!hold.sample(true,now:4))
 }

 static func main() throws {
    hitRouting()
    spellOrdering()
    playbackTiming()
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
    precondition(strip.segments.count == 14)
    for segment in strip.segments {
        precondition(segment.frames.count == 40 && segment.index(at: 0) == 0)
        for (index, frame) in segment.frames.enumerated() {
            precondition(segment.index(at: frame.time+0.01) == index)
            guard let source=CGImageSourceCreateWithData(frame.image as CFData,nil),
                  let image=CGImageSourceCreateImageAtIndex(source,0,nil),
                  image.width==384, image.height==416 else{fatalError("Invalid frame")}
        }
    }
    spellTiming(strip)
    precondition(SpellStrip(Data(data.prefix(data.count-1)))==nil)
    precondition(SpellStrip(Data(data.dropFirst(8))) == nil, "Rejected old torso overlay")
    precondition(SpellStrip(Data("DOOMFX01".utf8) + data.dropFirst(8)) == nil)
    precondition(SpellStrip(Data("DOOMFX02".utf8) + data.dropFirst(8)) == nil)
    precondition(SpellStrip(Data("DOOMRIG3".utf8) + data.dropFirst(8)) == nil)
    precondition(SpellStrip(data + Data([0])) == nil)
    var wrongCount = data
    wrongCount[8] = 13
    precondition(SpellStrip(wrongCount) == nil)
    var wrongFrameCount = data
    wrongFrameCount[12] = 39
    precondition(SpellStrip(wrongFrameCount) == nil)
    let url=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    let path=url.path
    precondition(WorkPhase.read(path,now:100000) == .quiet)
    precondition(!FileManager.default.fileExists(atPath:path))
    var db:OpaquePointer?
    precondition(sqlite3_open(path,&db)==SQLITE_OK)
    defer{sqlite3_close(db);try? FileManager.default.removeItem(at:url)}
    func sql(_ query:String){precondition(sqlite3_exec(db,query,nil,nil,nil)==SQLITE_OK)}
    sql("CREATE TABLE thread_turns (thread_id TEXT, turn_id TEXT,root_turn_id TEXT,status TEXT,started_at INTEGER,completed_at INTEGER)")
    sql("INSERT INTO thread_turns VALUES ('one','a','a','inProgress',99999,NULL),('one','b','a','completed',99999,100000)")
    let previous=WorkPhase.read(path,now:100000)
    precondition(previous.active)
    precondition(!WorkPhase.read(path,now:200000).active)
    for status in ["waiting","interrupted","failed","completed"] {
        sql("UPDATE thread_turns SET status='"+status+"' WHERE turn_id='a'")
        precondition(!WorkPhase.read(path,now:100000).active)
    }
    sql("UPDATE thread_turns SET completed_at=100000 WHERE turn_id='a'")
    let complete=WorkPhase.read(path,now:100001)
    precondition(complete.celebrates(previous) && !complete.celebrates(complete) && !complete.celebrates(.quiet))
    sql("INSERT INTO thread_turns VALUES ('two','c','c','inProgress',99999,NULL)")
    let next=WorkPhase.read(path,now:100001)
    precondition(next.active && next.started == previous.started && next != previous)
    precondition(!complete.celebrates(next))
    // A completed unrelated root must not end the currently active turn.
    sql("INSERT INTO thread_turns VALUES ('three','d','d','completed',100000,100000)")
    precondition(WorkPhase.read(path,now:100000)==next)
    sql("INSERT INTO thread_turns VALUES ('four','e','e','inProgress',100000,NULL)")
    let parallel=WorkPhase.read(path,now:100000,watching:next.row)
    precondition(parallel.active && parallel.row>next.row)
    sql("UPDATE thread_turns SET status='completed', completed_at=100001 WHERE turn_id='e'")
    precondition(WorkPhase.read(path,now:100001,watching:parallel.row)==next)
    sql("UPDATE thread_turns SET status='completed', completed_at=100002 WHERE turn_id='c'")
    precondition(WorkPhase.read(path,now:100002,watching:next.row).celebrates(next))
    // An abandoned active record cannot revive after a later root on its own thread.
    sql("UPDATE thread_turns SET status='inProgress', completed_at=NULL WHERE turn_id='c'")
    sql("INSERT INTO thread_turns VALUES ('two','f','f','interrupted',100003,100003)")
    precondition(!WorkPhase.read(path,now:100004).active)
    print("PASS · native mouse routing, native motion timing, 560 synchronized layers, alternating shuffled casts, and distinct turns")
 }
}
