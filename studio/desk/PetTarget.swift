import AppKit

/// Only the two desktop preferences that define the native Doom hit area.
/// Read the client's saved values without rewriting its configuration.
struct PetSizing {
    static let range = 80...224
    private let file: URL
    private var stamp: Stamp?
    private var cachedWidth: Int?

    private struct Stamp: Equatable {
        let modified: Date
        let inode: UInt64
        let length: UInt64
    }

    init(file: URL = FileManager.default.homeDirectoryForCurrentUser
        .appendingPathComponent(".codex/config.toml")) {
        self.file = file
    }

    static func width(in text: String) -> Int? {
        var desktop = false
        var doom = false
        var width = 112
        for raw in text.split(whereSeparator: \.isNewline) {
            let line = raw.prefix(while: { $0 != "#" }).trimmingCharacters(in: .whitespaces)
            if line.hasPrefix("[") {
                desktop = line == "[desktop]"
                continue
            }
            guard desktop, let eq = line.firstIndex(of: "=") else { continue }
            let key = line[..<eq].trimmingCharacters(in: .whitespaces)
            let value = line[line.index(after: eq)...].trimmingCharacters(in: .whitespaces)
            switch key {
            case "selected-avatar-id":
                doom = value == "\"custom:doom-cinematic\"" || value == "'custom:doom-cinematic'"
            case "avatar-overlay-mascot-width-px":
                guard let pixels = Int(value), range.contains(pixels) else { return nil }
                width = pixels
            default: continue
            }
        }
        return doom ? width : nil
    }

    /// Atomic file replacement can preserve the modification date and length.
    /// Check the file identity too. A missing or partial setting disables hits.
    mutating func currentWidth() -> Int? {
        guard let info = try? FileManager.default.attributesOfItem(atPath: file.path),
              let modified = info[.modificationDate] as? Date,
              let inode = (info[.systemFileNumber] as? NSNumber)?.uint64Value,
              let length = (info[.size] as? NSNumber)?.uint64Value,
              length <= 1024 * 1024 else { stamp = nil; return nil }
        let current = Stamp(modified: modified, inode: inode, length: length)
        if stamp != current {
            guard let text = try? String(contentsOf: file, encoding: .utf8) else {
                stamp = nil
                return nil
            }
            cachedWidth = Self.width(in: text)
            stamp = current
        }
        return cachedWidth
    }
}

/// Purely visual cues. System actions are decided only by ClickSequence.
enum PetCue: String, CaseIterable {
    case crown, lightning, palm, seal, landing, eclipse, timer, selection
}

/// Window and image bounds in Quartz points, with the origin at the top left.
/// The supplied client uses a large transparent utility window to host the pet.
/// Never treat the entire utility window as clickable.
struct PetTarget: Equatable {
    let window: CGWindowID
    let process: pid_t
    let frame: CGRect
    @MainActor private static var sizing = PetSizing()
    @MainActor var matchesCurrentSize: Bool {
        Self.sizing.currentWidth() == Int(frame.width)
    }

    static func match(id: CGWindowID, pid: pid_t, bundle: String?, layer: Int,
                      bounds: CGRect, onscreen: Bool, width: Int) -> PetTarget? {
        guard id != 0, pid > 0, bundle == "com.openai.codex", layer == 3, onscreen,
              bounds.width == 1138, bounds.height == 1427,
              bounds.minX.isFinite, bounds.minY.isFinite, PetSizing.range.contains(width) else { return nil }
        // The transparent host stays fixed. Its pet is top-aligned and the
        // half-width is rounded up, including when the slider is odd.
        let frame = CGRect(x: bounds.minX + CGFloat(736 - (width + 1) / 2),
                           y: bounds.minY + 670, width: CGFloat(width),
                           height: CGFloat((width * 13 + 11) / 12))
        return PetTarget(window: id, process: pid, frame: frame)
    }

    @MainActor
    static func lookup(_ number: Int) -> PetTarget? {
        guard let id = CGWindowID(exactly: number), id > 0,
              let list = CGWindowListCopyWindowInfo([.optionIncludingWindow, .excludeDesktopElements], id)
                as? [[String: Any]], list.count == 1,
              let item = list.first, item[kCGWindowNumber as String] as? CGWindowID == id,
              let layer = item[kCGWindowLayer as String] as? Int, layer == 3,
              let pid = item[kCGWindowOwnerPID as String] as? pid_t,
              let bounds = item[kCGWindowBounds as String] as? [String: Double],
              let x = bounds["X"], let y = bounds["Y"],
              let width = bounds["Width"], let height = bounds["Height"],
              width == 1138, height == 1427,
              let pixels = sizing.currentWidth() else { return nil }
        return match(id: id, pid: pid, bundle: NSRunningApplication(processIdentifier: pid)?.bundleIdentifier,
                     layer: layer, bounds: CGRect(x: x, y: y, width: width, height: height),
                     onscreen: item[kCGWindowIsOnscreen as String] as? Bool == true, width: pixels)
    }

    // Bounds at several heights in a 200 × 217 point sprite. The right
    // edge includes the raised book. Exclude glow, detached particles and
    // assistants behind the character. Leave a small allowance for motion.
    private static let profile: [(y: CGFloat, left: CGFloat, right: CGFloat)] = [
        (12, 89, 111), (23, 80, 120), (42, 71, 131), (51, 67, 137),
        (62, 56, 168), (82, 52, 171), (96, 48, 159), (112, 48, 155),
        (130, 53, 151), (163, 48, 157), (183, 45, 163), (192, 51, 160),
        (197, 58, 158), (201, 65, 133), (209, 68, 130)
    ]

    func response(at p: CGPoint) -> PetCue? {
        guard frame.contains(p), p.x.isFinite, p.y.isFinite else { return nil }
        let x = (p.x-frame.minX) * 200 / frame.width, y = (p.y-frame.minY) * 217 / frame.height
        for i in 1..<Self.profile.count {
            let a = Self.profile[i-1], b = Self.profile[i]
            guard y >= a.y, y <= b.y else { continue }
            let t = (y-a.y)/(b.y-a.y)
            guard x >= a.left + (b.left-a.left)*t, x <= a.right + (b.right-a.right)*t else { return nil }
            if y <= 55 { return .crown }
            if y >= 134 { return .seal }
            if x < 81 { return .lightning }
            return .palm
        }
        return nil
    }

    func contains(_ p: CGPoint) -> Bool { response(at: p) != nil }

    var appKitFrame: CGRect {
        let top = NSScreen.screens.first?.frame.maxY ?? 0
        return CGRect(x: frame.minX, y: top - frame.maxY, width: frame.width, height: frame.height)
    }
}
