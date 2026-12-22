"""Four miniature artifacts that fit Doom's raised palm at 192 × 208 pixels."""

from math import cos, pi, sin, tau

import sculpt as s
from relic import gem
from sculpt import M, T, V, X, Y, Z, pt

JADE = (.04, .82, .36)
VELLUM = (.91, .67, .34)
SOLAR = (1, .32, .054)
FROST = (.15, .59, 1)


def circ(radius_x, radius_y, height, count=40):
    return [
        (radius_x * cos(tau * i / count), radius_y * sin(tau * i / count), height)
        for i in range(count)
    ]


def crown(frame, light):
    """An electrum circlet with five distinct spires and a visible interior."""
    frame = frame @ X(15) @ Z(-12)
    filigree = s.skin('Token / hammered electrum', (.58, .305, .057), .78, .30, 42, .24)
    deep_gold = s.skin('Token / honey bronze', (.30, .127, .029), .73, .41)
    verdigris = s.skin('Token / enamel inlay', (.02, .211, .104), .55, .33, 48, .13)
    s.grid(frame, deep_gold, [
        circ(.658, .366, -.31), circ(.687, .386, -.104),
        circ(.600, .317, -.104), circ(.579, .298, -.31), circ(.658, .366, -.31),
    ], True, False, True)
    for z in (-.320, -.106):
        s.tube(frame, filigree, circ(.678, .385, z), .040, 8, True)
    s.tube(frame, verdigris, circ(.687, .392, -.219), .043, 8, True)
    for j, angle in enumerate((-62, -31, 0, 31, 62)):
        # Rotate about the centre of the circlet so the spires can be seen in profile.
        spire = frame @ Z(angle) @ T(0, -.391, -.14)
        height = (.38, .45, .646, .45, .38)[j]
        width = .191 if j == 2 else .148
        s.panel(spire, filigree,
                [(-width, .012, -.074), (-width * .77, -.052, .14),
                 (-width * .43, -.022, height * .57), (0, .034, height),
                 (width * .43, -.022, height * .57), (width * .77, -.052, .14),
                 (width, .012, -.074)], .061, .017)
        s.tube(spire, deep_gold, [(0, -.046, .006), (0, -.082, .156),
                                (0, -.055, height * .57), (0, .007, height * .96)],
               (.030, .027, .017, .008), 6)
        if j != 2:
            s.ball(spire, light, (0, -.020, .132), .042, 8)
    jewel = frame @ T(0, -.492, -.029) @ Y(-8)
    gem(jewel, .235, light, s.gold)
    s.ball(jewel, s.bright, (-.056, -.091, .078), .027, 9)


def page_point(side, width, height, depth=0):
    """The paper rises toward the folded spine and curls up at the outer edge."""
    x = side * (.038 + .730 * width)
    y = -.143 - .13 * sin(pi * width) + .051 * width * width + depth
    z = height + .079 * width * width + side * .015 * sin(pi * width)
    return x, y, z


def book(frame, light):
    """Two ivory folios, a visible gilt spine and a page caught mid-turn."""
    frame = frame @ Y(-9) @ X(-14) @ Z(7)
    leather = s.skin('Token / calfskin binding', (.019, .077, .036), .16, .58, 80)
    gilt = s.skin('Token / gilded leaf edges', (.64, .354, .075), .65, .34, 45, .37)
    linen = s.skin('Token / warm page edges', (.42, .287, .127), .06, .55, 80, .19)
    paper = s.skin('Token / pale open vellum', (.83, .716, .474), .02, .67, 58, .29)
    ink = s.skin('Token / ink', (.104, .116, .063), .0, .61)
    s.box(frame, leather, (0, .010, .001), (.169, .226, .974), .044)
    s.tube(frame, gilt, [(0, -.127, -.426), (0, -.142, 0), (0, -.123, .449)], .029, 7)
    for side in (-1, 1):
        s.box(frame @ Z(4 * side), leather, (side * .432, -.020, .045),
              (.857, .135, .977), .052)
        s.box(frame, linen, (side * .397, -.115, .030), (.726, .095, .859), .041)
        s.grid(frame, paper, [
            [page_point(side, i / 12, z) for i in range(13)]
            for z in (-.408, -.319, 0, .319, .408)
        ], False, False, True, rev=side < 0)
        edge = [page_point(side, i / 10, -.421, -.005) for i in range(11)]
        edge += [page_point(side, 1, z, -.005) for z in (-.34, 0, .34, .416)]
        edge += [page_point(side, i / 10, .421, -.005) for i in range(9, -1, -1)]
        s.tube(frame, gilt, edge, .027, 6)
        for row in range(3):
            z = .171 - row * .161
            ps = [page_point(side, .21 + .118 * i, z + .014 * sin(i * 3.2 + row), -.016)
                  for i in range(6 if row != 2 else 5)]
            s.tube(frame, ink, ps, .020, 5)
        corner = pt(frame, page_point(side, .772, .302, -.016))
        s.ball(s.I, light, corner, .046, 9)
    turn = frame @ Z(42)
    s.grid(turn, paper, [
        [(.044 + .505 * i / 10, -.149 - .114 * sin(pi * i / 10), z + .164 * i / 10)
         for i in range(11)]
        for z in (.239, .326, .416)
    ], False, False, True)
    s.tube(frame, light, [(0, -.204, -.237), (.024, -.197, -.388),
                          (-.074, -.196, -.535), (-.053, -.177, -.581)],
           (.033, .042, .041, .007), 6)


def sun(frame, fire, white_hot):
    """A black solar disc with a bright turbulent edge and three fragments."""
    basalt = s.skin('Token / black basalt', (.0023, .0032, .0041), .36, .48, 48)
    coal = s.skin('Token / midnight disc', (.004, .003, .0032), .08, .59)
    s.ball(frame, coal, (0, .022, .018), (.493, .12, .493), 41)
    for index, (radius, width, material) in enumerate((
        (.495, .018, white_hot), (.527, .027, fire), (.570, .012, fire),
    )):
        arc = []
        for i in range(60):
            angle = tau * i / 60
            w = radius + (.008 + index * .009) * sin(angle * 9 + index * pi / 3)
            arc.append((w * cos(angle), -.075 - index * .036, .018 + w * sin(angle)))
        s.tube(frame, material, arc, width, 8, True)
    disc = frame @ Y(-30) @ X(67)
    for offset, stretch, material in ((-.33, .65, fire), (1.05, .74, white_hot)):
        arc = []
        for i in range(28):
            u = i / 27
            angle = offset + tau * stretch * u
            arc.append(pt(disc, (.663 * cos(angle), 0, .674 * sin(angle))))
        s.stream(arc, .024, material, .082)
    for i, angle in enumerate((.53, 2.79, 4.35)):
        x, z = cos(angle) * .674, sin(angle) * .627
        scale = (.104, .080, .061)[i]
        fragment = frame @ T(x, -.11, z) @ X(21 * i) @ Y(-39 * i)
        s.loft(fragment, basalt, [
            (-scale, .028, .032), (-.04, scale, scale * .68),
            (scale * .34, .65 * scale, .71 * scale), (scale, .023, .027),
        ], 5, False)
        s.tube(fragment, fire, [(0, -.041, -.071), (.036, -.069, .014),
                               (.060, -.047, .074)], .012, 5)


def lightning(frame, cold, white_hot):
    """A prismatic crystal held inside branching blue lightning."""
    frame = frame @ Y(14)
    colors = (
        (.122, .292, .83), (.098, .547, .964), (.443, .872, 1),
        (.173, .693, .952), (.058, .292, .690), (.080, .231, .672),
    )
    ice = [
        s.skin('Token / crystal facet ' + str(i + 1), color,
               .24, .22, 0, 1.45 if i in (1, 2, 3) else 0.62)
        for i, color in enumerate(colors)
    ]
    ring = circ(.325, .234, -.112, 6)
    tip, root = (.080, -.032, .637), (-.043, .031, -.527)
    mid = [(.914 * x + .039, .906 * y, .267) for x, y, z in ring]
    for i, corner in enumerate(ring):
        j = (i + 1) % len(ring)
        s.geo(frame, ice[i], [root, corner, ring[j], mid[i], mid[j], tip],
              [(0, 1, 2), (1, 3, 4, 2), (3, 5, 4)])
        if i in (2, 3, 4):
            s.tube(frame, cold, [root, corner, mid[i], tip],
                   (.005, .019, .016, .005), 6)
    s.tube(frame, white_hot, [(-.171, -.220, -.251), (-.146, -.244, -.084),
                              (-.085, -.223, .220), (.033, -.115, .479)],
           (.006, .018, .018, .004), 6)
    ps = [(-.57, -.143, -.371), (-.388, -.17, -.184), (-.447, -.174, -.115),
          (-.273, -.20, .087), (-.340, -.179, .155), (-.247, -.161, .307),
          (-.358, -.12, .491)]
    for flip in (-1, 1):
        arc = [pt(frame, (flip * x, y, flip * z)) for x, y, z in ps]
        s.stream(arc, .021, white_hot if flip > 0 else cold, .138)
        s.stream([arc[2], arc[2] + V((-.086 * flip, -.024, .122 * flip)),
                  arc[2] + V((-.157 * flip, .014, .153 * flip))], .021, cold, .09)
        gem(frame @ T(flip * .534, .003, flip * .291) @ Y(flip * -38), .151, cold, ice[4])


def draw(kind, hand, strength):
    """Place one artifact just above the right palm without changing the pose."""
    power = max(0, min(1, strength))
    if power == 0:
        return
    tint = {'crown': JADE, 'book': VELLUM, 'sun': SOLAR, 'storm': FROST}[kind]
    palm = pt(hand, (0, -.307, .297))
    centre = palm + V((.092, -.093, .335 + .447 * power))
    frame = T(*centre) @ M.Scale(power, 4)
    s.section = 'Omen / ' + kind
    light = s.skin('Token / emitted light', tint, .21, .31, 0, 2.15)
    white_hot = s.skin('Token / caustic', tuple(.31 + .69 * c for c in tint), .09, .25, 0, 3.1)
    if kind == 'crown':
        crown(frame, light)
    elif kind == 'book':
        book(frame, light)
    elif kind == 'sun':
        sun(frame, light, white_hot)
    else:
        lightning(frame, light, white_hot)

    # Broken arcs leave the fingertips and the object's silhouette unobscured.
    lower = centre + V((0, .077, -.51 * power))
    for i in range(2):
        trail = []
        for j in range(31):
            k = j / 30
            a = -.54 + i * pi + 2.25 * k
            trail.append(lower + V((.687 * cos(a), .313 * sin(a),
                                    -.049 + .134 * sin(a) + .057 * k)) * power)
        s.stream(trail, .024 * power, light, .072 * power)
    s.halo(centre + V((0, .146, 0)), .886 * power, tint, .217 * power)
    s.halo(palm, .285 * power, tint, .26 * power)
    s.lamp('Omen / reflected light', centre + V((0, -.33, -.16)), 9 * power, tint, .44)
