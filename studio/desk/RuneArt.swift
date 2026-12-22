import AppKit
import QuartzCore

/// Vectors live only for the duration of a gesture. Coordinates here are
/// relative to the sprite, including when it touches the edge of a display.
extension MagicRipple {
    func glow(_ art: CALayer, at point: CGPoint, rx: CGFloat, ry: CGFloat, color: CGColor,
              duration: TimeInterval, delay: TimeInterval = 0) {
        let halo = CAGradientLayer()
        halo.type = .radial
        halo.contentsScale = art.contentsScale
        halo.bounds = CGRect(x: 0, y: 0, width: 2*rx, height: 2*ry)
        halo.position = point
        halo.startPoint = CGPoint(x: 0.5, y: 0.5)
        halo.endPoint = CGPoint(x: 1, y: 1)
        halo.locations = [0, 0.17, 0.48, 1]
        halo.colors = [glint.copy(alpha: 0.78)!, color.copy(alpha: 0.56)!,
                       color.copy(alpha: 0.19)!, color.copy(alpha: 0)!]
        art.addSublayer(halo)
        play([keyframes("opacity", [0, 0.95, 0.55, 0], [0, 0.24, 0.52, 1], duration),
              keyframes("transform.scale", [0.42, 1.05, 1.21], [0, 0.38, 1], duration)],
             on: halo, duration: duration, delay: delay)
    }

    func crown(_ art: CALayer, _ rect: CGRect, _ s: CGFloat, _ color: CGColor,
               _ duration: TimeInterval, _ reduce: Bool) {
        // Two threads rise from the cloak clasps. The jewel appears only
        // when they meet above the hood. Leave the eyes and mask uncovered.
        let cap = CGPoint(x: rect.midX, y: rect.maxY-12*s)
        func p(_ x: CGFloat, _ y: CGFloat) -> CGPoint { offset(cap, x*s, y*s) }
        let emerald = PetCue.palm.color
        if reduce {
            sparkle(art, at: p(0,-1), along: nil, size: 4*s, color: color, duration: duration)
            return
        }
        glow(art, at: p(0, -2), rx: 24*s, ry: 13*s, color: color, duration: duration*0.76, delay: 0.21)
        for side: CGFloat in [-1,1] {
            let ribbon = CGMutablePath()
            ribbon.move(to: p(24*side,-58))
            ribbon.addCurve(to: p(0,-9), control1: p(64*side,-39), control2: p(36*side,-15))
            trace(art, along: ribbon, color: emerald, width: 1.22*s, duration: duration*0.80, moving: true)
            sparkle(art, at: cap, along: ribbon, size: 2.9*s, color: glint, duration: duration*0.48)

            let diadem = CGMutablePath()
            diadem.move(to: p(43*side,-32))
            diadem.addQuadCurve(to: p(0,-8), control: p(24*side,-10))
            trace(art, along: diadem, color: color, width: 1.23*s, duration: duration-0.09, moving: true, delay: 0.09)
            let spires = CGMutablePath()
            for i in 0...4 {
                let u = CGFloat(i)/4
                let x = 10 + 31*u
                let base = -7.5 - 22.5*pow(x/42,1.65)
                let height: CGFloat = [9,19,10,16,7][i]
                let tip = p(side*(x+height*(0.15+0.55*u)),base+height)
                spires.move(to: p(side*(x-2.6),base+1))
                spires.addQuadCurve(to: tip, control: p(side*(x+1),base+height*0.55))
                spires.addQuadCurve(to: p(side*(x+3.2),base-1), control: p(side*(x+3.5),base+height*0.4))
                if i == 1 || i == 3 {
                    sparkle(art, at: tip, along: nil, size: 2.5*s, color: glint, duration: duration-0.26, delay: 0.25)
                }
            }
            trace(art, along: spires, color: color, width: 0.91*s, duration: duration-0.16, moving: false, delay: 0.16)
            let filigree = CGMutablePath()
            for i in 0...5 {
                let u = CGFloat(i)/5
                let x = (8 + u*28)*side, y = -12 - 16*u*u - 2.6*u
                filigree.move(to: p(x,y))
                filigree.addLine(to: p(x+1.25*side,y+(i % 2 == 0 ? 3.2 : 1.6)))
            }
            filigree.move(to: p(0,-12))
            filigree.addQuadCurve(to: p(36*side,-33), control: p(24*side,-16))
            trace(art, along: filigree, color: glint, width: 0.72*s, duration: duration-0.20, moving: false, delay: 0.20)
            for i in 0..<4 {
                let x = CGFloat(20+i*7)*side
                let point = p(x, -24-CGFloat(i*6))
                let mist = CGMutablePath()
                mist.move(to: point)
                mist.addQuadCurve(to: p(x+5*side, -6-CGFloat(i*4)), control: p(x+12*side, -16-CGFloat(i*3)))
                let wait = 0.1 + Double(i)*0.07
                sparkle(art, at: point, along: mist, size: (i % 2 == 0 ? 2.1 : 1.4)*s,
                        color: i % 2 == 0 ? color : emerald, duration: duration-wait, delay: wait)
            }
        }
        let crystal = CGMutablePath()
        crystal.addLines(between: [p(0,11),p(6,-2),p(0,-12),p(-6,-2),p(0,11)])
        crystal.move(to: p(-12,-1))
        crystal.addLine(to: p(12,-1))
        trace(art, along: crystal, color: color, width: 1.1*s, duration: duration-0.29, moving: false, delay: 0.29)
        sparkle(art, at: p(0,-1), along: nil, size: 6.1*s, color: emerald, duration: duration-0.32, delay: 0.32)
    }

    func lightning(_ art: CALayer, _ rect: CGRect, _ s: CGFloat, _ color: CGColor,
                   _ duration: TimeInterval, _ reduce: Bool) {
        let hand = CGPoint(x: rect.minX + 62*s, y: rect.maxY - 117*s)
        if reduce {
            sparkle(art, at: hand, along: nil, size: 4*s, color: color, duration: duration)
            return
        }
        let white = CGColor(red: 0.85, green: 0.98, blue: 1, alpha: 1)
        let violet = CGColor(red: 0.59, green: 0.49, blue: 1, alpha: 1)
        func p(_ x: CGFloat, _ y: CGFloat) -> CGPoint { offset(hand, x*s, y*s) }
        // The fork endpoints coincide with the conductor, so even the
        // smallest branches still read as one bolt at desktop size.
        let nodes = [p(-30,99), p(-30,86), p(-37,78), p(-34,64), p(-39,59),
                     p(-33,50), p(-33,44), p(-23,36), p(-22,27), p(-14,22),
                     p(-16,17), p(-5,7), hand]
        let arc = discharge(nodes, turbulence: 0.235, phase: 1)
        glow(art, at: p(-31,48), rx: 24*s, ry: 51*s, color: violet, duration: duration*0.77)
        trace(art, along: arc, color: color, width: 2.05*s, duration: duration*0.78, moving: true)
        trace(art, along: arc, color: white, width: 0.92*s, duration: duration*0.69, moving: true, delay: 0.028)
        let echo = discharge(nodes, turbulence: 0.43, phase: 73)
        trace(art, along: echo, color: violet, width: 0.73*s, duration: duration*0.71, moving: true, delay: 0.12)
        let twigs = [
            [nodes[2],p(-25,73),p(-17,61),p(-13,61),p(-8,53)],
            [nodes[4],p(-45,54),p(-47,42),p(-55,37),p(-58,27)],
            [nodes[6],p(-23,46),p(-12,42),p(-7,35)],
            [nodes[8],p(-32,19),p(-31,13),p(-42,2),p(-44,-6)],
            [nodes[1],p(-41,88),p(-46,82),p(-51,71)],
            [nodes[10],p(-19,9),p(-17,-2),p(-29,-10)],
            [p(-17,61),p(-21,54),p(-21,48)],
            [p(-47,42),p(-44,33),p(-47,29)],
            [p(-32,19),p(-43,19),p(-50,15)]
        ]
        for (i, branch) in twigs.enumerated() {
            let fork = discharge(branch, turbulence: 0.245, phase: CGFloat(17*i+4))
            let delay = 0.055 + 0.0016*Double(99-(branch[0].y-hand.y)/s)
            trace(art, along: fork, color: i % 2 == 0 ? white : color, width: (i<4 ? 0.71 : 0.45)*s,
                  duration: duration*0.64, moving: true, delay: delay)
        }
        // Ground the charge in the gauntlet, then fan out metal sparks.
        glow(art, at: hand, rx: 26*s, ry: 20*s, color: color, duration: duration-0.14, delay: 0.14)
        let flare = CGMutablePath()
        for i in 0..<4 {
            let a = CGFloat(i) * .pi / 4
            let r: CGFloat = [22, 4, 8, 4][i]
            flare.move(to: p(-r*cos(a),-r*sin(a)))
            flare.addLine(to: p(r*cos(a),r*sin(a)))
        }
        trace(art, along: flare, color: white, width: 0.85*s, duration: duration*0.54, moving: false, delay: 0.18)
        for i in 0..<12 {
            let angle = CGFloat(i)*2.39996
            let dx = cos(angle)*CGFloat(19+(i*5)%18), dy = sin(angle)*CGFloat(10+(i*3)%13)
            let ember = CGMutablePath()
            ember.move(to: hand)
            ember.addQuadCurve(to: p(dx,dy-18), control: p(dx*0.84,dy+12))
            let wait = 0.18+Double(i%4)*0.038
            sparkle(art, at: hand, along: ember, size: (1.1+CGFloat(i%4)*0.42)*s,
                    color: i%3 == 0 ? white : color, duration: duration-wait, delay: wait)
        }
    }

    // Small, deterministic perpendicular displacements preserve the
    // branch junctions. Geometry is built once per cast, never per frame.
    private func discharge(_ anchors: [CGPoint], turbulence: CGFloat, phase: CGFloat) -> CGPath {
        let result = CGMutablePath()
        result.move(to: anchors[0])
        func split(_ a: CGPoint, _ b: CGPoint, _ depth: Int, _ seed: CGFloat) {
            guard depth > 0 else { result.addLine(to: b); return }
            let dx = b.x-a.x, dy = b.y-a.y
            let f = 0.5 + 0.108*sin(seed*7.37)
            let t = turbulence*(0.7*sin(seed*3.73)+0.38*cos(seed*9.23))
            let joint = CGPoint(x: a.x+f*dx-t*dy, y: a.y+f*dy+t*dx)
            split(a, joint, depth-1, seed*2.17+0.3)
            split(joint, b, depth-1, seed*2.81+1.24)
        }
        for i in 1..<anchors.count { split(anchors[i-1], anchors[i], 3, CGFloat(i)*11.83+phase) }
        return result
    }

    func seal(_ art: CALayer, _ rect: CGRect, _ s: CGFloat, _ color: CGColor,
              _ duration: TimeInterval, _ reduce: Bool, landing: Bool) {
        let ground = CGPoint(x: rect.midX, y: rect.minY+14*s)
        let gold = PetCue.crown.color
        if reduce {
            for sign: CGFloat in [-1,1] {
                sparkle(art, at: offset(ground,sign*20*s,-2*s), along: nil, size: 2.6*s, color: color, duration: duration)
            }
            return
        }
        let disk = CALayer()
        disk.bounds = CGRect(x: 0, y: 0, width: 190*s, height: 58*s)
        disk.contentsScale = art.contentsScale
        disk.position = ground
        art.addSublayer(disk)
        let center = CGPoint(x: disk.bounds.midX, y: disk.bounds.midY)
        func p(_ a: CGFloat, _ radius: CGFloat) -> CGPoint {
            offset(center, radius*s*cos(a), radius*0.205*s*sin(a))
        }
        let expansion = keyframes("transform.scale", [0.44, 0.95, 1.015, 1.06],
                                  [0, 0.29, 0.58, 1], duration)
        disk.add(expansion, forKey: "expand")
        glow(disk, at: center, rx: 76*s, ry: 15*s, color: color, duration: duration)
        if !landing {
            let engraving = CGMutablePath()
            for i in 0..<48 {
                let angle = .pi*CGFloat(i)/24
                if i.isMultiple(of: 6) { continue }
                engraving.move(to: p(angle, 76))
                engraving.addLine(to: p(angle, i.isMultiple(of: 3) ? 84 : 80))
            }
            trace(disk, along: engraving, color: glint, width: 0.66*s, duration: duration-0.17, moving: false, delay: 0.17)
            for side: CGFloat in [0,1] {
                let curve = CGMutablePath()
                for j in 0...36 {
                    let a = (side+CGFloat(j)/36) * .pi
                    if j == 0 { curve.move(to: p(a,40)) } else { curve.addLine(to: p(a,40)) }
                }
                trace(disk, along: curve, color: color, width: 0.86*s, duration: duration-0.13, moving: true, delay: 0.13)
            }
        }
        let count = landing ? 4 : 8
        let step = CGFloat.pi*2/CGFloat(count)
        for i in 0..<count {
            let alpha = CGFloat(i)*step
            let segment = CGMutablePath()
            let r: CGFloat = landing ? 63 : 72
            for j in 0...22 {
                let a = alpha+step*(0.028+0.94*CGFloat(j)/22)
                let here = p(a, r)
                if j == 0 { segment.move(to: here) } else { segment.addLine(to: here) }
            }
            trace(disk, along: segment, color: color, width: (landing ? 1.14 : 0.96)*s,
                  duration: duration, moving: true)
            if !landing {
                let inlay = CGMutablePath()
                inlay.addLines(between: [p(alpha,82), p(alpha-0.074,67), p(alpha,52), p(alpha+0.074,67), p(alpha,82)])
                inlay.move(to: p(alpha+0.05,60))
                inlay.addLine(to: p(alpha+step/2,48))
                inlay.addLine(to: p(alpha+step-0.05,60))
                trace(disk, along: inlay, color: gold, width: 0.75*s,
                      duration: duration-0.105, moving: false, delay: 0.105)
                sparkle(disk, at: p(alpha,71), along: nil, size: 2.0*s, color: glint, duration: duration-0.13, delay: 0.13)
            }
        }
        for j in 0..<(landing ? 8 : 16) {
            let sign: CGFloat = j.isMultiple(of: 2) ? -1 : 1
            let x = sign*CGFloat(33+(j*13)%45)
            let y = CGFloat((j*7)%17)-8
            let start = offset(ground,x*s,y*s)
            let end = offset(start,sign*CGFloat(6-j%13)*s,(landing ? 14 : 25+CGFloat(j%7)*4)*s)
            let path = CGMutablePath()
            path.move(to: start)
            path.addQuadCurve(to: end, control: offset(start,sign*10*s,11*s))
            let wait = 0.035 + Double(j%6)*0.024
            sparkle(art, at: start, along: path, size: (1.23+CGFloat(j%3)*0.53)*s, color: j%4 == 0 ? gold : color,
                    duration: duration-wait, delay: wait)
        }
    }
}

extension MagicRipple {
    /// A stationary hold releases a small eclipse over the raised hand.
    /// Place the far half of the orbital disk behind the dark limb, then
    /// the near half and falling fragments in front. Everything collapses
    /// back to the gauntlet at the end of the same, non-repeating timeline.
    func eclipse(_ art: CALayer, _ rect: CGRect, _ s: CGFloat, _ color: CGColor,
                 _ duration: TimeInterval, _ reduce: Bool) {
        let palm = CGPoint(x: rect.minX+142*s, y: rect.maxY-98*s)
        let zenith = offset(palm, 11*s, 33*s)
        let jade = PetCue.palm.color
        if reduce {
            let ring = CGPath(ellipseIn: CGRect(x: zenith.x-9*s, y: zenith.y-9*s, width: 18*s, height: 18*s),
                              transform: nil)
            trace(art, along: ring, color: color, width: 1.5*s, duration: duration, moving: false)
            sparkle(art, at: offset(zenith,7*s,6*s), along: nil, size: 3.4*s, color: glint, duration: duration)
            return
        }
        let sky = CALayer()
        sky.contentsScale = art.contentsScale
        sky.bounds = CGRect(x: 0, y: 0, width: 116*s, height: 116*s)
        sky.position = zenith
        art.addSublayer(sky)
        let origin = CGPoint(x: sky.bounds.midX, y: sky.bounds.midY)
        func p(_ x: CGFloat, _ y: CGFloat) -> CGPoint { offset(origin, x*s, y*s) }
        let rise: [NSValue] = [palm, offset(zenith,-3*s,-6*s), zenith,
                               offset(zenith,0,2*s), zenith, palm].map { NSValue(point: $0) }
        play([keyframes("position", rise, [0,0.18,0.35,0.57,0.8,1], duration),
              keyframes("transform.scale", [0.04,0.62,1.04,1,1.02,0.9,0.02], [0,0.16,0.31,0.48,0.70,0.84,1], duration),
              keyframes("opacity", [0,0.96,1,1,0], [0,0.12,0.33,0.88,1], duration)],
             on: sky, duration: duration)
        glow(sky, at: origin, rx: 42*s, ry: 44*s, color: color, duration: duration*0.97)
        for side: CGFloat in [-1,1] {
            let thread = CGMutablePath()
            thread.move(to: palm)
            thread.addCurve(to: zenith, control1: offset(palm,side*16*s,14*s),
                            control2: offset(zenith,side*26*s,-16*s))
            trace(art, along: thread, color: jade, width: 1.17*s, duration: 0.86, moving: true)
            sparkle(art, at: palm, along: thread, size: 2.7*s, color: glint, duration: 0.58)
        }

        let tilt: CGFloat = 0.235
        func orbit(_ angle: CGFloat, _ r: CGFloat) -> CGPoint {
            let x = r*cos(angle), y = r*0.215*sin(angle)
            return p(x*cos(tilt)-y*sin(tilt), x*sin(tilt)+y*cos(tilt))
        }
        func disk(front: Bool) {
            let start: CGFloat = front ? .pi : 0
            for i in 0..<4 {
                let r: CGFloat = [24.0, 27.6, 31.3, 38.0][i]
                let path = CGMutablePath()
                path.move(to: orbit(start,r))
                for j in 1...54 {
                    let a = start + CGFloat(j) * .pi / 54
                    let taper = i == 3 ? 1.8*sin(a*5)*sin(a) : 0
                    path.addLine(to: orbit(a,r+taper))
                }
                let tint = [color,glint,color,jade][i]
                let stroke: CGFloat = [1.38,0.87,0.69,0.48][i]
                let delay = Double(i)*0.045
                trace(sky, along: path, color: tint, width: stroke*s, duration: duration-delay,
                      moving: i>=2, delay: delay)
            }
        }
        disk(front: false)
        let limb = CAGradientLayer()
        limb.type = .radial
        limb.contentsScale = art.contentsScale
        limb.bounds = CGRect(x: 0, y: 0, width: 34*s, height: 34*s)
        limb.position = origin
        limb.startPoint = CGPoint(x: 0.5,y: 0.5)
        limb.endPoint = CGPoint(x: 1,y: 1)
        limb.colors = [CGColor(red:0.01,green:0.02,blue:0.03,alpha:1),
                       CGColor(red:0.03,green:0.08,blue:0.08,alpha:1),
                       CGColor(red:0.25,green:0.074,blue:0.046,alpha:1),color]
        limb.locations = [0,0.78,0.93,1]
        limb.cornerRadius = 17*s
        limb.borderWidth = 0.96*s
        limb.borderColor = glint
        limb.shadowColor = color
        limb.shadowOffset = .zero
        limb.shadowRadius = 6*s
        limb.shadowOpacity = 0.95
        sky.addSublayer(limb)
        for j in 0..<5 {
            let start = CGFloat(j)*1.216
            let corona = CGMutablePath()
            for k in 0...24 {
                let a = start + CGFloat(k)*0.054
                let r = 18 + (1.4 + sin(a*19) + sin(a*45)*0.5) * pow(sin(CGFloat(k)*CGFloat.pi/24),2)
                let v = p(cos(a)*r,sin(a)*r)
                if k == 0 { corona.move(to:v) } else { corona.addLine(to:v) }
            }
            trace(sky, along: corona, color: j==0 ? glint : color, width: 0.92*s,
                  duration: duration-0.24, moving: true, delay: 0.05*Double(j))
        }
        disk(front: true)

        // The debris loses radius and accelerates. A tilted, narrowing
        // elliptical projection lets each shard fall behind the horizon.
        for i in 0..<13 {
            let start = CGFloat(i)*2.39996
            let flight = CGMutablePath()
            for k in 0...44 {
                let t = CGFloat(k)/44
                let a = start + t*1.02 + 3.9*t*t
                let r = (44 + CGFloat(i%3)*3)*(1-t) + 17*t
                let x = cos(a)*r*0.84
                let y = sin(a)*r*(0.79-0.48*t)
                let here = p(y>10 ? max(-28,x) : x,y)
                if k == 0 { flight.move(to:here) } else { flight.addLine(to:here) }
            }
            let shard = CAShapeLayer()
            shard.contentsScale = art.contentsScale
            let q = (1.4+CGFloat(i%4)*0.48)*s
            let stone = CGMutablePath()
            stone.addLines(between:[CGPoint(x:-q,y:-0.24*q),CGPoint(x:-0.65*q,y:0.86*q),CGPoint(x:0.53*q,y:q),
                                    CGPoint(x:q,y:-0.45*q),CGPoint(x:0.08*q,y:-q)])
            stone.closeSubpath()
            shard.path = stone
            shard.bounds = CGRect(x:-q,y:-q,width:2*q,height:2*q)
            shard.fillColor = CGColor(red:0.09,green:0.15,blue:0.15,alpha:1)
            shard.strokeColor = i.isMultiple(of: 3) ? jade : color
            shard.lineWidth = 0.55*s
            sky.addSublayer(shard)
            let wait = 0.06 + Double(i%6)*0.095
            let span = 0.94 + Double(i%5)*0.115
            let drift = CAKeyframeAnimation(keyPath:"position")
            drift.path = flight
            drift.calculationMode = .paced
            drift.duration = span
            drift.timingFunction = CAMediaTimingFunction(name:.easeIn)
            play([drift, keyframes("transform.rotation.z", [0.0, 3.0, 8.3], [0,0.61,1], span),
                  keyframes("transform.scale", [0.55,1.0,0.83,0.15], [0,0.24,0.66,1], span),
                  keyframes("opacity", [0,1.0,0.89,0], [0,0.16,0.81,1], span)],
                 on: shard, duration: span, delay: wait)
        }
        glow(sky, at:p(11,13),rx:20*s,ry:12*s,color:color,duration:0.86,delay:0.48)
        sparkle(sky, at: p(11,13), along: nil, size: 5*s, color: glint, duration: 1.02, delay: 0.44)
        glow(art, at:palm,rx:18*s,ry:14*s,color:jade,duration:0.40,delay:1.55)
        sparkle(art,at:palm,along:nil,size:4*s,color:glint,duration:0.39,delay:1.56)
    }
}
