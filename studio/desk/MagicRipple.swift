import AppKit
import QuartzCore

extension PetCue {
    var duration: TimeInterval {
        switch self {
        case .palm: 0.83
        case .crown: 1.24
        case .lightning: 0.93
        case .seal: 1.16
        case .landing: 0.64
        case .eclipse: 1.95
        case .timer: 1.05
        case .selection: 0.222
        }
    }

    var color: CGColor {
        switch self {
        case .palm: CGColor(red: 0.41, green: 0.94, blue: 0.70, alpha: 1)
        case .crown: CGColor(red: 1, green: 0.83, blue: 0.48, alpha: 1)
        case .lightning: CGColor(red: 0.42, green: 0.79, blue: 1, alpha: 1)
        case .seal, .landing: CGColor(red: 0.27, green: 0.99, blue: 0.69, alpha: 1)
        case .eclipse: CGColor(red: 1.0, green: 0.64, blue: 0.28, alpha: 1)
        case .timer: CGColor(red: 1, green: 0.77, blue: 0.37, alpha: 1)
        case .selection: CGColor(red: 0.41, green: 0.97, blue: 0.91, alpha: 1)
        }
    }
}

/// Short decorations over the official pet. The panel passes all input through.
@MainActor
final class MagicRipple {
    private final class Overlay: NSPanel {
        override var canBecomeKey: Bool { false }
        override var canBecomeMain: Bool { false }
    }

    private var panel: Overlay?
    private var dismiss: DispatchWorkItem?
    let glint = CGColor(red: 0.99, green: 0.98, blue: 0.87, alpha: 1)

    func show(_ effect: PetCue, at frame: CGRect, pointer: CGPoint? = nil, completion: Bool = false) {
        hide()
        guard frame.minX.isFinite, frame.minY.isFinite,
              frame.width.isFinite, frame.height.isFinite,
              frame.width > 24, frame.height > 24, frame.width < 640, frame.height < 640,
              let screen = NSScreen.screens.max(by: {
                  overlapArea(frame, $0.frame) < overlapArea(frame, $1.frame)
              }),
              overlapArea(frame, screen.frame) > 0
        else { return }

        let scale = min(frame.width / 200, frame.height / 217)
        let result = frame.insetBy(dx: -14 * scale, dy: -14 * scale).intersection(screen.frame)
        let local = frame.offsetBy(dx: -result.minX, dy: -result.minY)
        let overlay = panel ?? makePanel()
        overlay.setFrame(result, display: false)

        let view = NSView(frame: CGRect(origin: .zero, size: result.size))
        view.wantsLayer = true
        view.layer?.contentsScale = screen.backingScaleFactor
        view.layer?.masksToBounds = true
        overlay.contentView = view
        guard let art = view.layer else { return }

        let reduce = NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
        let duration = reduce ? min(effect.duration, 0.32) : completion ? 3.1 : pointer != nil ? 0.96 : effect.duration
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        if let pointer {
            let palm=CGPoint(x:local.minX+142*scale,y:local.maxY-91*scale)
            let tip=CGPoint(x:pointer.x-result.minX,y:pointer.y-result.minY+9*scale)
            let tint=effect.color
            if !reduce {
                let path=CGMutablePath()
                path.move(to:palm)
                path.addCurve(to:tip,control1:offset(palm,21*scale,30*scale),control2:offset(tip,-14*scale,18*scale))
                trace(art,along:path,color:tint,width:1.0*scale,duration:duration,moving:true)
                sparkle(art,at:palm,along:path,size:3.0*scale,color:glint,duration:duration*0.74)
                for j in 0..<4 {
                    let a=CGFloat(j)*1.5707963+0.4
                    sparkle(art,at:offset(tip,9*scale*cos(a),8*scale*sin(a)),along:nil,size:1.9*scale,color:tint,duration:0.45,delay:0.48)
                }
            }
            glow(art,at:palm,rx:13*scale,ry:14*scale,color:tint,duration:duration)
        } else if completion {
            let pearl=CGColor(red:0.93,green:0.99,blue:1,alpha:1)
            crown(art,local,scale,pearl,duration,reduce)
            if !reduce {
                let center=CGPoint(x:local.midX,y:local.midY)
                for side:CGFloat in [-1,1] {
                    let arc=CGMutablePath()
                    arc.move(to:offset(center,side*35*scale,-91*scale))
                    arc.addCurve(to:offset(center,side*16*scale,99*scale),
                         control1:offset(center,side*119*scale,-48*scale),
                         control2:offset(center,side*110*scale,84*scale))
                    trace(art,along:arc,color:pearl,width:1.25*scale,duration:duration*0.93,moving:true)
                    for j in 0..<7 {
                        let t=CGFloat(j)/6
                        let p=offset(center,side*scale*(73+18*sin(t*3.14)),scale*(-68+t*140))
                        let w=CGMutablePath()
                        w.move(to:p);w.addLine(to:offset(p,side*7*scale,26*scale))
                        sparkle(art,at:p,along:w,size:3*scale,color:j%2==0 ? glint:pearl,duration:1.3,delay:0.1+Double(j)*0.15)
                    }
                }
            }
        } else {
        switch effect {
        case .palm: pet(art, local, scale, effect.color, duration, reduce)
        case .crown: crown(art, local, scale, effect.color, duration, reduce)
        case .lightning: lightning(art, local, scale, effect.color, duration, reduce)
        case .seal, .landing:
            seal(art, local, scale, effect.color, duration, reduce, landing: effect == .landing)
        case .eclipse: eclipse(art, local, scale, effect.color, duration, reduce)
        case .timer: timer(art, local, scale, effect.color, duration, reduce)
        case .selection: selection(art, local, scale, effect.color, duration, reduce)
        }
        }
        // Soft onset for a touch that may still become a double or triple.
        // The confirmed timer and the short selection brackets need no ramp.
        if !reduce && [.palm, .crown, .lightning, .seal].contains(effect) {
            art.add(keyframes("opacity", [0.08, 0.34, 1.0], [0, 0.43, 1], 0.155), forKey: "approach")
        }
        CATransaction.commit()

        overlay.displayIfNeeded()
        overlay.orderFrontRegardless()
        CATransaction.flush()
        let task = DispatchWorkItem { [weak self] in self?.hide() }
        dismiss = task
        DispatchQueue.main.asyncAfter(deadline: .now() + duration, execute: task)
    }

    func hide() {
        dismiss?.cancel()
        dismiss = nil
        guard let panel else { return }
        panel.orderOut(nil)
        panel.contentView?.layer?.removeAllAnimations()
        panel.contentView?.layer?.sublayers?.forEach { $0.removeFromSuperlayer() }
    }

    private func overlapArea(_ a: CGRect, _ b: CGRect) -> CGFloat {
        let region = a.intersection(b)
        return region.isNull ? 0 : region.width * region.height
    }

    private func makePanel() -> Overlay {
        let view = Overlay(contentRect: .zero, styleMask: [.borderless, .nonactivatingPanel],
                           backing: .buffered, defer: true)
        view.isOpaque = false
        view.animationBehavior = .none
        view.backgroundColor = .clear
        view.hasShadow = false
        view.hidesOnDeactivate = false
        view.isMovable = false
        view.ignoresMouseEvents = true
        view.level = .statusBar
        view.collectionBehavior = [.moveToActiveSpace, .stationary, .ignoresCycle, .fullScreenAuxiliary]
        view.isReleasedWhenClosed = false
        panel = view
        return view
    }

    private func pet(_ art: CALayer, _ rect: CGRect, _ s: CGFloat, _ color: CGColor,
                     _ duration: TimeInterval, _ reduce: Bool) {
        let palm = CGPoint(x: rect.minX + 0.709 * rect.width, y: rect.minY + 0.580 * rect.height)
        if reduce {
            sparkle(art, at: palm, along: nil, size: 3 * s, color: color, duration: duration)
            return
        }

        let orb = offset(palm, 17*s, -3*s)
        glow(art, at: offset(orb, 0, 9*s), rx: 25*s, ry: 25*s, color: color, duration: duration)
        vortex(art, orb, s, color, duration)
        let curl = CGMutablePath()
        curl.move(to: palm)
        curl.addCurve(to: offset(orb, 4 * s, 18 * s),
                      control1: offset(palm, 7 * s, -16 * s),
                      control2: offset(orb, 17 * s, 5 * s))
        curl.addQuadCurve(to: offset(orb, 2 * s, 39 * s), control: offset(orb, -9 * s, 26 * s))
        trace(art, along: curl, color: color, width: 1.65 * s, duration: duration, moving: true)

        for i in 0 ..< 6 {
            let angle = CGFloat(i) * 2.39996
            let from = offset(palm, 4 * s * cos(angle), 3 * s * sin(angle))
            let to = offset(orb, s * (6 + (11 + CGFloat(i)) * cos(angle)),
                            s * (16 + 13 * sin(angle)))
            let course = CGMutablePath()
            course.move(to: from)
            course.addQuadCurve(to: to, control: offset(from, 8 * s, 9 * s))
            let delay = 0.026 * Double(i)
            sparkle(art, at: from, along: course, size: (1.6 + CGFloat(i % 3) * 0.65) * s,
                    color: i.isMultiple(of: 3) ? glint : color, duration: duration - delay, delay: delay)
        }
    }

    private func timer(_ art: CALayer, _ rect: CGRect, _ s: CGFloat, _ color: CGColor,
                       _ duration: TimeInterval, _ reduce: Bool) {
        let center = CGPoint(x: rect.midX, y: rect.midY)
        let palm = CGPoint(x: rect.minX + 0.708 * rect.width, y: rect.minY + 0.613 * rect.height)
        if !reduce {
            glyphs(art, rect, s * 0.896, duration, palm, color)
            let bloom = CAKeyframeAnimation(keyPath: "transform.scale")
            bloom.values = [0.968, 1.009, 1.0, 1.008]
            bloom.keyTimes = [0, 0.3, 0.51, 1]
            bloom.duration = duration
            art.add(bloom, forKey: "bloom")
        }
        let rx = 0.405 * rect.width, ry = 0.438 * rect.height
        func point(_ angle: CGFloat, inset: CGFloat = 0) -> CGPoint {
            offset(center, (rx - inset) * cos(angle), (ry - inset) * sin(angle))
        }
        let circle: CGFloat = 2 * .pi
        let ticks = CGMutablePath()
        for i in 0 ..< 12 {
            let theta = CGFloat(i) * circle / 12
            ticks.move(to: point(theta, inset: 3.6 * s))
            ticks.addLine(to: point(theta, inset: (i.isMultiple(of: 3) ? 9.5 : 6.8) * s))
        }
        trace(art, along: ticks, color: color, width: 1.35 * s, duration: duration, moving: false)

        for i in 0 ..< 4 {
            let start = 0.21 + CGFloat(i) * circle / 4
            let curved = CGMutablePath()
            curved.move(to: point(start))
            for j in 1 ... 24 { curved.addLine(to: point(start + 1.30 * CGFloat(j) / 24)) }
            trace(art, along: curved, color: color, width: 1.7 * s,
                  duration: duration, moving: !reduce)
            let dot = point(start + 1.30)
            sparkle(art, at: dot, along: nil, size: 2.4 * s, color: glint, duration: duration)
        }

        if !reduce {
            for i in 0 ..< 7 {
                let start = CGFloat(i) * circle / 7
                let comet = CGMutablePath()
                let first = point(start, inset: -2 * s)
                comet.move(to: first)
                for j in 1 ... 30 {
                    comet.addLine(to: point(start + 1.66 * CGFloat(j) / 30, inset: -2 * s))
                }
                let delay = 0.021 * Double(i % 4)
                sparkle(art, at: first, along: comet, size: (1.7 + CGFloat(i % 3) * 0.63) * s,
                        color: i.isMultiple(of: 2) ? glint : color, duration: duration - delay, delay: delay)
            }
        }
    }

    private func glyphs(_ art: CALayer, _ rect: CGRect, _ s: CGFloat, _ duration: TimeInterval,
                        _ palm: CGPoint, _ color: CGColor) {
        let middle = CGPoint(x: rect.midX, y: rect.midY)
        let green = CGColor(red: 0.42, green: 0.99, blue: 0.81, alpha: 1)
        func ringPoint(_ angle: CGFloat, _ r: CGFloat, _ tangent: CGFloat = 0) -> CGPoint {
            offset(middle, s * (r * cos(angle) - tangent * sin(angle)),
                   s * (r * 1.165 * sin(angle) + tangent * cos(angle)))
        }
        // Twelve individually cut stones, with minute ticks between them.
        let etch = CGMutablePath(), mark = CGMutablePath(), facets = CGMutablePath()
        for i in 0..<60 {
            let a = CGFloat(i) * .pi / 30
            if i.isMultiple(of: 5) {
                let peak: CGFloat = i.isMultiple(of: 30) ? 108 : 103
                mark.addLines(between: [ringPoint(a, 88), ringPoint(a, 98, -4.1),
                    ringPoint(a, peak), ringPoint(a, 98, 4.1), ringPoint(a, 88)])
                facets.move(to: ringPoint(a, 94))
                facets.addLine(to: ringPoint(a, peak-2))
            } else {
                etch.move(to: ringPoint(a, 95))
                etch.addLine(to: ringPoint(a, i % 5 == 2 || i % 5 == 3 ? 99 : 97))
            }
        }
        trace(art, along: etch, color: glint, width: 0.55*s, duration: duration, moving: false)
        trace(art, along: mark, color: color, width: 0.92*s, duration: duration, moving: false)
        trace(art, along: facets, color: green, width: 1.2*s, duration: duration, moving: false)
        for i in 0..<12 {
            let phi = CGFloat(i) * .pi / 6
            let arc = CGMutablePath()
            arc.move(to: ringPoint(phi + 0.03, 85))
            for j in 1...15 {
                arc.addLine(to: ringPoint(phi + 0.03 + 0.46 * CGFloat(j) / 15, 85))
            }
            arc.addLine(to: ringPoint(phi + 0.465, 81))
            trace(art, along: arc, color: green, width: 0.78*s, duration: duration, moving: true)
            if i % 3 == 0 {
                sparkle(art, at: ringPoint(phi, 100), along: nil, size: 4.2*s,
                        color: glint, duration: duration, delay: 0.03)
            }
        }
        // An hourglass forms above the gauntlet. Sweep only around the edges,
        // so the centre of the mask stays clear through the full animation.
        let glass = CGMutablePath()
        for k: CGFloat in [-1,1] {
            glass.move(to: offset(palm,-6*s,8*k*s))
            glass.addLine(to: offset(palm,6*s,8*k*s))
            glass.move(to: offset(palm,-5*s,7*k*s))
            glass.addQuadCurve(to: palm, control: offset(palm,-5*s,3*k*s))
            glass.addQuadCurve(to: offset(palm,5*s,7*k*s), control: offset(palm,5*s,3*k*s))
        }
        trace(art, along: glass, color: glint, width: 1.25*s, duration: duration, moving: false)
        sparkle(art, at: palm, along: nil, size: 3*s, color: color, duration: duration)
        for sign: CGFloat in [-1,1] {
            let bolt = CGMutablePath()
            bolt.move(to: offset(palm, 9*s,0))
            for j in 1...15 {
                let t = CGFloat(j)/15
                let wobble = sin(t*31)*sin(t * .pi)*4*s
                bolt.addLine(to: CGPoint(x: palm.x + 9*s + 37*s*t + wobble,
                                         y: palm.y + (middle.y-palm.y)*t + sign*17*s*sin(t * .pi)))
            }
            trace(art, along: bolt, color: green, width: 0.85*s, duration: duration*0.7, moving: true)
        }
    }

    private func vortex(_ art: CALayer, _ base: CGPoint, _ s: CGFloat, _ color: CGColor,
                        _ duration: TimeInterval) {
        let center = offset(base, 0, 9*s)
        // Three elliptical bands tumble in opposite directions.
        for k in 0..<3 {
            let phi = CGFloat(k) * .pi / 3 + 0.17
            let orbit = CGMutablePath()
            for j in 0...44 {
                let theta = CGFloat(j) * 2 * .pi / 44 + CGFloat(k)
                let x = cos(theta)*19*s, y = sin(theta)*7.3*s
                let p = offset(center, x*cos(phi) - y*sin(phi), x*sin(phi) + y*cos(phi))
                if j == 0 { orbit.move(to: p) } else { orbit.addLine(to: p) }
            }
            let tint = k == 0 ? CGColor(red: 1, green: 0.83, blue: 0.38, alpha: 1) : color
            trace(art, along: orbit, color: tint, width: 0.83*s, duration: duration, moving: true)
            sparkle(art, at: center, along: orbit, size: 2.25*s, color: glint,
                    duration: duration*0.9, delay: Double(k)*0.025)
        }
        let star = CGMutablePath()
        for k in 0..<4 {
            let theta = CGFloat(k) * .pi / 4
            let r = k % 2 == 0 ? 10*s : 5*s
            star.move(to: offset(center, r*cos(theta), r*sin(theta)))
            star.addLine(to: offset(center, -r*cos(theta), -r*sin(theta)))
        }
        trace(art, along: star, color: glint, width: 0.95*s, duration: duration*0.74, moving: false)
    }


    private func selection(_ art: CALayer, _ rect: CGRect, _ s: CGFloat, _ color: CGColor,
                           _ duration: TimeInterval, _ reduce: Bool) {
        let border = rect.insetBy(dx: 6 * s, dy: 6 * s)
        for (x, sx) in [(border.minX, CGFloat(1)), (border.maxX, -1)] {
            for (y, sy) in [(border.minY, CGFloat(1)), (border.maxY, -1)] {
                let corner = CGPoint(x: x, y: y)
                let brackets = CGMutablePath()
                brackets.move(to: offset(corner, sx * 14 * s, 0))
                brackets.addLine(to: corner)
                brackets.addLine(to: offset(corner, 0, sy * 14 * s))
                trace(art, along: brackets, color: color, width: 1.65 * s,
                      duration: duration, moving: !reduce)
                sparkle(art, at: corner, along: nil, size: 2.25 * s,
                        color: glint, duration: duration)
            }
        }
    }

    func offset(_ point: CGPoint, _ dx: CGFloat, _ dy: CGFloat) -> CGPoint {
        CGPoint(x: point.x + dx, y: point.y + dy)
    }

    func trace(_ art: CALayer, along path: CGPath, color: CGColor, width: CGFloat,
               duration: TimeInterval, moving: Bool, delay: TimeInterval = 0) {
        for wide in [true, false] {
            let line = CAShapeLayer()
            line.contentsScale = art.contentsScale
            line.frame = art.bounds
            line.path = path
            line.lineJoin = .round
            line.lineCap = .round
            line.fillColor = nil
            line.strokeColor = color
            if wide {
                line.shadowPath = path.copy(strokingWithWidth: width * 3.6, lineCap: .round, lineJoin: .round, miterLimit: 1)
                line.shadowColor = color
                line.shadowOpacity = 0.65
                line.shadowRadius = width * 1.85
                line.shadowOffset = .zero
            }
            line.lineWidth = wide ? width * 2.4 : width
            art.addSublayer(line)
            var curves: [CAAnimation] = []
            if moving {
                curves.append(keyframes("strokeEnd", [0, 0.82, 1, 1], [0, 0.34, 0.63, 1], duration))
                curves.append(keyframes("strokeStart", [0, 0, 0.16, 0.96], [0, 0.34, 0.68, 1], duration))
            }
            let strength: Float = wide ? 0.20 : 0.93
            curves.append(keyframes("opacity", [0, strength, strength * 0.85, 0],
                                    [0, 0.20, 0.46, 1], duration))
            play(curves, on: line, duration: duration, delay: delay)
        }
    }

    func sparkle(_ art: CALayer, at point: CGPoint, along course: CGPath?,
                         size: CGFloat, color: CGColor, duration: TimeInterval, delay: TimeInterval = 0) {
        let gem = CAShapeLayer()
        gem.position = point
        gem.contentsScale = art.contentsScale
        gem.bounds = CGRect(x: -size, y: -size, width: size * 2, height: size * 2)
        let diamond = CGMutablePath()
        diamond.addLines(between: [CGPoint(x: 0, y: size), CGPoint(x: size * 0.52, y: 0),
                                   CGPoint(x: 0, y: -size), CGPoint(x: -size * 0.52, y: 0)])
        diamond.closeSubpath()
        gem.path = diamond
        gem.fillColor = color
        gem.shadowColor = color
        gem.shadowOffset = .zero
        gem.shadowRadius = size * 1.9
        gem.shadowOpacity = 0.76
        gem.shadowPath = diamond
        art.addSublayer(gem)

        var curves: [CAAnimation] = [
            keyframes("opacity", [0, 1, 0.73, 0], [0, 0.21, 0.52, 1], duration)
        ]
        if let course {
            let drift = CAKeyframeAnimation(keyPath: "position")
            drift.path = course
            drift.calculationMode = .paced
            drift.duration = duration
            curves.append(drift)
        }
        play(curves, on: gem, duration: duration, delay: delay)
    }

    func keyframes<T>(_ value: String, _ frames: [T], _ times: [NSNumber],
                              _ duration: TimeInterval) -> CAKeyframeAnimation {
        let curve = CAKeyframeAnimation(keyPath: value)
        curve.values = frames.map { $0 as Any }
        curve.keyTimes = times
        curve.duration = duration
        return curve
    }

    func play(_ curves: [CAAnimation], on layer: CALayer, duration: TimeInterval,
                      delay: TimeInterval = 0) {
        layer.opacity = 0
        let animation = CAAnimationGroup()
        animation.animations = curves
        animation.duration = duration
        animation.beginTime = layer.convertTime(CACurrentMediaTime(), from: nil) + delay
        layer.add(animation, forKey: "ripple")
    }
}
