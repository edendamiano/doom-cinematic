"""The Regent opens a gilt codex, lifts its pages, and seals its spell."""
from math import cos, pi, sin, tau

import sculpt as s
from relic import A, G, gem, ramp
from sculpt import M, T, V, X, Y, Z, box, pt, skin, tube


def window(u, start, reveal, fade, end):
    return ramp(start, reveal, u) * (1 - ramp(fade, end, u))


def pose(j, u, v, power, t):
    """Choreograph the supporting palm and the fingers that turn the leaf."""
    turn = window(u, .34, .50, .65, .79)
    if j < 0:
        return V((-1.51 + .18 * turn, -1.55, 3.90 + .20 * power)), Z(-62) @ X(69), 'ask'
    return (
        V((1.47 + .43 * turn, -1.65, 4.76 + .31 * sin(pi * turn))),
        Z(162 - 46 * turn) @ Y(-14 + 29 * turn) @ X(-7 + 14 * turn),
        'two',
    )


def trace_ring(g, radius, start, length, width, material):
    closed = length == tau
    tube(g, material, [
        (radius * cos(a), 0, radius * sin(a))
        for a in (start + length * i / 40 for i in range(40 if closed else 41))
    ], width, 6, closed)


def chart(center, t, strength, u):
    s.section = 'Grimoire / astronomical seal'
    g = T(*center)
    sweep = ramp(.21, .47, u)
    radiance = skin('Seal / jade enamel', (.012, .54, .20), 0, .32, 0, 3.2 * strength)
    sparks = skin('Seal / hot gold', (1, .56, .126), 0, .32, 0, 2.6 * strength)
    radius = 2.97 * (.82 + .18 * sweep)
    trace_ring(g, radius, t * .4, tau, .014 * strength, radiance)
    trace_ring(g @ T(0, -.06, 0), radius - .25, -t * .27, tau, .012 * strength, sparks)
    for index in range(6):
        a = index * tau / 6 + .28 * t
        trace_ring(g, radius + .048, a + .04, .79, .033 * strength, radiance)
        pivot = g @ Y(60 * index - 21 * t)
        tube(pivot, sparks, [(-.055, 0, radius + .10), (0, -.015, radius + .24),
                              (.055, 0, radius + .10), (0, 0, radius + .028)], .014 * strength, 5, True)
        tube(pivot, radiance, [(-.82, 0, radius - .49), (0, 0, radius - .15),
                                 (.82, 0, radius - .49)], .016 * strength, 5)
    for index in range(24):
        pivot = g @ Y(15 * index + 12 * t)
        height = .114 if index % 3 == 0 else .07
        tube(pivot, sparks if index % 3 == 0 else radiance,
             [(0, 0, radius - .105 - height / 2), (0, -.018, radius - .105 + height / 2)],
             .015 * strength, 5)
    for offset in (0, pi / 3):
        path = [(2.48 * cos(a), .09, 2.48 * sin(a))
                for a in (offset + .14 * t + tau * i / 3 for i in range(3))]
        tube(g, radiance, path, .017 * strength, 6, True)
    for side in (-1, 1):
        s.halo(center + V((side * 2.30, .02, .74)), .72, G, .22 * strength)
    s.halo(center + V((0, .11, .8)), 2.68, G, .15 * strength)


def codex(g, opening, sweep):
    s.section = 'Grimoire / embossed leather and brass'
    leather = skin('Oxidized green leather', (.012, .043, .028), .08, .51, 128)
    brass = skin('Gilt clasps', (.63, .351, .076), .76, .29, 53)
    linen = skin('Parchment backing', (.42, .24, .10), 0, .78, 97)
    edge = skin('Page edges / gilded', (.68, .422, .148), .65, .31, 48)
    paper = skin('Illuminated vellum', (.69, .49, .245), .02, .73, 74, .23)
    ink = skin('Greenletter', (.050, .152, .085), .16, .69)
    illuminated = skin('Illuminated letter', (.064, .694, .183), .04, .34, 0, 1.9 * sweep)

    box(g, leather, (0, .043, 0), (.19, .25, 1.49), .057)
    for z in (-.55, -.31, .31, .55):
        box(g, brass, (0, .021, z), (.22, .274, .052), .019)

    for side in (-1, 1):
        degree = 13 if side == 1 else 175 - 162 * opening
        board = g @ Z(-side * degree)
        box(board, leather, (side * .70, .08, 0), (1.39, .15, 1.49), .058)
        for depth in (0, .16):
            frame = [
                (side * .108, depth, -.675), (side * 1.226, depth, -.675),
                (side * 1.332, depth, -.552), (side * 1.332, depth, .552),
                (side * 1.226, depth, .675), (side * .108, depth, .675),
            ]
            tube(board, brass, frame, .022, 5, True)
        for upper in (-1, 1):
            for offset in (0, .034):
                tube(board, brass, [
                    (side * (1.123 + offset), .151, upper * .546),
                    (side * 1.20, .192, upper * (.451 + offset)),
                    (side * 1.31, .182, upper * (.502 + offset)),
                    (side * 1.275, .173, upper * .621),
                ], .022, 6, True)
        if side < 0:
            spine_seal = board @ T(side * .71, .175, 0)
            s.torus(spine_seal, brass, (0, 0, 0), .295, .295, .021, 35)
            for angle in (0, pi / 4):
                tube(spine_seal, brass, [
                    (.205 * cos(angle + pi * i / 2), .004, .205 * sin(angle + pi * i / 2))
                    for i in range(4)
                ], .021, 6, True)
            gem(spine_seal @ Z(180), .118, s.fx, brass)

        # Keep the right stack attached while the embossed cover swings away.
        thickness = .093 if side == 1 else .018 + .074 * opening
        box(board, linen, (side * .686, .006 - thickness * .5, 0), (1.22, thickness, 1.27), .020)
        for index in range(3):
            y = .002 - thickness * (index + .65) / 3.65
            tube(board, edge, [(side * .105, y, -.63), (side * 1.235, y, -.63),
                               (side * 1.283, y, -.59), (side * 1.283, y, .59),
                               (side * 1.235, y, .63), (side * .105, y, .63)], .008, 5)
        pages = board @ T(0, -thickness, 0)
        leaf(pages, side, paper, ink, illuminated, curl=.12)

    # A spring-loaded leaf lifts, flexes at the centre, then joins the left stack.
    if .004 < sweep < .996:
        leaf(g @ Z(-14 - 152 * sweep), 1, paper, ink, illuminated,
             curl=.18 + .32 * sin(pi * sweep))


def leaf(g, side, paper, ink, illuminated, curl):
    def point(x, z, emboss=0):
        return (.053 * side + side * x, -curl * sin(pi * x / 1.25) - emboss, z)

    rows = [[point(1.203 * i / 12, z) for i in range(13)] for z in (-.611, .611)]
    s.grid(g, paper, rows, False, False, True)
    for inset in (.12, .18):
        tube(g, ink, [point(inset, -.47, .011), point(1.207 - inset, -.47, .011),
                      point(1.207 - inset, .47, .011), point(inset, .47, .011)], .016, 6, True)
    for index in range(5):
        z = .30 - .155 * index
        for column in range(4):
            x = .22 + .195 * column
            step = .029 + .011 * ((index + column) % 4)
            tube(g, illuminated if index == 0 else ink,
                 [point(x, z - .044, .013), point(x, z + .046, .013),
                  point(x + .081, z + step, .013)], .012, 5)
        if index % 2:
            tube(g, ink, [point(1.02, z - .037, .013), point(.96, z - .001, .013),
                          point(1.026, z + .044, .013)], .011, 5)


def draw(u, v, power, t, hands):
    visible = window(u, .12, .31, .79, .96)
    opening = window(u, .27, .43, .71, .86)
    rise = window(u, .29, .47, .73, .915)
    if visible < .025:
        return
    center = V((.095 + .16 * (1 - visible), -2.30, 4.07 + .43 * opening + .045 * sin(t * 2)))
    transform = T(*center) @ Y(-4 + 5 * sin(t)) @ X(13 + 10 * opening) @ Z(11 * (1 - opening))
    sweep = ramp(.445, .631, u)
    codex(transform @ M.Scale(.85 * visible, 4), opening, sweep)

    if rise < .04:
        return
    chart(V((0, 1.43, 4.03)), t, rise, u)
    s.section = 'Grimoire / rising verse'
    fingertips = pt(hands[1], (0, -.12, .79))
    source = center + V((0, -.17, .55))
    # Three separate curls make the writing appear to lift out of the book.
    for j in range(3):
        path = []
        for i in range(34):
            f = i / 33
            angle = j * tau / 3 + tau * f * .83 - t
            radius = (.29 + .62 * f) * rise
            path.append(source + V((radius * cos(angle), .37 * sin(angle) + .22 * f,
                                    rise * (.95 * f + .115 * sin(3 * angle)))))
        s.stream(path, (.016 if j else .022) * rise, s.fx if j else s.gilt, .088 * rise)
        for i in (11, 21, 30):
            point = path[i]
            gem(T(*point) @ Y(i * 14 - 26 * t + 19 * j), (.036 + .02 * (i % 3)) * rise, s.gilt, s.gold)
    arc = []
    for i in range(30):
        f = i / 29
        arc.append(source.lerp(fingertips, f) + V((.09 * sin(12 * f + t), -.19, .16 * sin(pi * f))) * sin(pi * f))
    s.stream(arc, .029 * rise, s.core, .145 * rise)
    s.motes((0, .115, 4.25), 28, 2.68 * rise, .81 * t, .52, True)
    s.halo(center + V((0, .30, .075)), 1.63 * rise, G, .244 * rise)
    s.lamp('Book light', center + V((0, -.4, .31)), 39 * rise, (1, .68, .275), .79)
    s.lamp('Verse light', fingertips + V((0, -.34, .10)), 21 * rise, G, .56)
