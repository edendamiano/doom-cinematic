"""The two gauntlets draw a filament into a blade, then shear it apart."""
from math import cos, pi, sin, tau

import sculpt as s
from relic import ramp
from sculpt import T, V, X, Y, Z, pt

ICE = (.08, .64, 1.0)
VIOLET = (.33, .062, 1.0)


def pose(side, u, _gesture, _power, _phase):
    lift = ramp(.06, .37, u)
    swing = ramp(.5, .68, u)
    if side == 1:
        bind = V((1.25 + .19 * lift, -1.45, 4.69 + .98 * lift))
        release = V((2.26, -1.19, 4.35))
        rotation = Y(42 - 119 * swing) @ X(18) @ Z(79)
        return bind.lerp(release, swing), rotation, "cast"
    bind = V((-.93 - .34 * lift, -1.55, 4.12 + .91 * lift))
    release = V((-2.61, -.86, 5.07))
    rotation = Y(-25 - 35 * swing) @ X(35 - 18 * swing) @ Z(-21)
    return bind.lerp(release, swing), rotation, "open"


def _blade_frame(origin, u):
    sweep = ramp(.49, .68, u)
    angle = 1.04 - 1.77 * sweep
    direction = V((cos(angle), -.057, sin(angle))).normalized()
    turn = direction.to_track_quat("Z", "Y").to_matrix().to_4x4()
    return T(*origin) @ turn, direction


def _crystal(frame, faces, front, glow, length, width):
    outline = [(-.36, 0), (-.91, .19), (-.62, .51), (-.43, .70),
               (0, 1), (.43, .70), (.62, .51), (.91, .19), (.36, 0)]
    rim = [(width * x, -.034, length * z) for x, z in outline]
    spine = (0, -.235 * width, length * .37)
    back = (0, .274 * width, length * .44)
    for i, p in enumerate(rim):
        q = rim[(i + 1) % len(rim)]
        surface = faces[i % len(faces)]
        s.geo(frame, surface, [p, q, spine, back], [(0, 1, 2), (1, 0, 3)])
    s.tube(frame, glow, rim, .032 * width / .45, 6, True)
    s.tube(frame, front, [(0, -.135, length * .05), spine, rim[4]],
           [.013, .031 * width / .45, .007], 7)


def draw(u, _gesture, _power, phase, hands):
    charge = ramp(.12, .4, u) * (1 - ramp(.69, .9, u))
    if charge < .026:
        return
    steel = s.skin("Tempest • fractured sapphire", (.023, .13, .25), .66, .26, 39, .4)
    crystal = s.skin("Tempest • violet faces", (.103, .067, .30), .51, .29, 13, .63)
    edge = s.skin("Tempest • icy edge", ICE, .2, .24, 0, 3.6 * charge)
    tail = s.skin("Tempest • violet current", VIOLET, .06, .3, 0, 1.82 * charge)
    white = s.skin("Tempest • lightning core", (.61, .91, 1), .1, .28, 0, 4.9 * charge)
    left = pt(hands[-1], (0, -.257, .28))
    root = pt(hands[1], (0, -.24, .38))
    left.y = min(left.y, -1.44)
    root.y = min(root.y, -1.55)

    s.section = "Tempest • twin currents"
    for palm, hue in ((left, VIOLET), (root, ICE)):
        s.halo(palm, .57 * charge, hue, .38 * charge)
        s.lamp("Tempest reflection", palm, 23 * charge, hue, .51)
    for line in range(2):
        route = []
        for i in range(37):
            f = i / 36
            belly = sin(pi * f)
            turn = f * (tau * 1.17) + phase * 3.8 + line * pi
            route.append(left.lerp(root, f) + V((
                .092 * sin(14 * f + phase) * belly,
                -.2 * sin(turn) * belly,
                (-.71 + .23 * cos(turn) + .09 * sin(f * 51)) * belly,
            )) * charge)
        s.stream(route, (.028 if not line else .017) * charge,
                 white if not line else tail, .087 * charge)

    s.section = "Tempest • faceted blade"
    frame, direction = _blade_frame(root, u)
    swell = ramp(.24, .45, u) * (1 - ramp(.652, .8, u))
    # The point leaves room for a glow around the top and right edges.
    reach = min(2.88, (3.67 - root.x) / max(.01, direction.x),
                (7.86 - root.z) / max(.01, direction.z) if direction.z > 0 else 2.88)
    length = max(.18, reach * swell)
    width = .61 * swell + .04
    if swell > .1:
        s.cyl(frame, steel, (0, 0, -.394 * swell), (0, 0, .234 * swell),
              .112 * swell, .092 * swell, 9)
        for side in (-1, 1):
            s.tube(frame, s.gold, [(0, 0, -.165), (.27 * side * swell, -.011, .05),
                                  (.58 * side * swell, 0, .286 * swell)],
                   [.068 * swell, .079 * swell, .021 * swell], 6)
            s.tube(frame, edge, [(0, -.067, -.096), (.27 * side * swell, -.079, .093),
                                (.59 * side * swell, -.027, .296 * swell)],
                   [.019 * swell, .028 * swell, .008 * swell], 6)
        _crystal(frame, (steel, crystal, edge, crystal, steel), white, edge, length, width)
        for strand in range(2):
            coil = []
            for i in range(43):
                f = i / 42
                angle = strand * pi + phase * 1.93 + f * tau * 1.27
                jitter = .06 * sin(37 * f - phase) + .043 * sin(71 * f + phase)
                radius = width * (.57 + .61 * sin(pi * f)) + jitter
                q = pt(frame, (cos(angle) * radius, sin(angle) * radius, f * length))
                q.x = min(q.x, 3.77)
                q.z = min(q.z, 8.01)
                coil.append(q)
            s.stream(coil, .024 * charge, edge if strand == 0 else tail, .077 * charge)

    s.section = "Tempest • splintered shock"
    release = ramp(.47, .614, u) * (1 - ramp(.717, .887, u))
    if release > .02:
        for arc in range(3):
            trail = []
            for i in range(41):
                f = i / 40
                angle = .1 + 1.88 * f - (2.11 + .312 * arc) * ramp(.48, .78, u)
                spread = 1.14 + .82 * release + .21 * (2 - arc) + .084 * sin(f * 45 + arc)
                q = root + V((cos(angle) * spread, .51 - .6 * sin(pi * f), sin(angle) * spread))
                q.x = 3.65 * q.x / (3.65 ** 10 + q.x ** 10) ** .1
                q.z = min(q.z, 8.05)
                trail.append(q)
            s.stream(trail, (.041 - .008 * arc) * release, (white, tail, edge)[arc],
                     .126 * release)
    for i in range(14):
        angle = 2.39996 * i + 2.6 * phase
        drift = (i * .618034) % 1
        radius = (.59 + .72 * drift) * charge + .61 * release
        center = (left if i % 4 == 0 else root).lerp(V((0, -.98, 4.51)), .14)
        q = center + V((radius * cos(angle), .24 * sin(angle * 1.74),
                        radius * sin(angle) + (drift - .38) * length))
        if abs(q.x) > 3.56 or not .42 < q.z < 7.75:
            continue
        r = (.072 + .091 * drift) * charge
        g = T(*q) @ Y(57 * phase + i * 117) @ X(18 * cos(i) + phase * 39)
        s.loft(g, crystal if i % 3 == 0 else steel,
               [(-1.27 * r, .07 * r, .07 * r), (-.17 * r, .52 * r, .37 * r),
                (.42 * r, .43 * r, .32 * r), (1.39 * r, .032 * r, .029 * r)],
               5, False)
        s.tube(g, edge, [(0, -.04 * r, -1.27 * r), (0, -.39 * r, -.17 * r),
                         (.19 * r, -.3 * r, .42 * r), (0, -.032 * r, 1.39 * r)],
               [.002, .015 * charge, .013 * charge, .003], 5)
    s.motes(root, 11, 1.11 * charge, phase, -.35)
