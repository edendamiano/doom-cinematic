"""A black sun, incandescent accretion paths and basalt caught in its gravity."""

from math import cos, exp, pi, sin, tau

import sculpt as stage
from relic import ramp
from sculpt import I, T, V, X, Y, Z, pt

AMBER = (1.0, .39, .079)
TEAL = (.027, .68, .55)


def pose(side, progress, gesture, power, phase):
    release = ramp(.57, .73, progress)
    height = 5.07 + .32 * power + .26 * release if side > 0 else 4.75 + .39 * release
    reach = (1.91 + .24 * power - .21 * release) if side > 0 else 1.73 + .34 * power
    palm = V((side * reach, -1.22 - .18 * gesture, height + .05 * sin(phase)))
    orientation = Y(side * (38 + 24 * power)) @ X(28 - 14 * release) @ Z(side * 15)
    return palm, orientation, 'cast'


def corona(center, radius, phase, power, coal, fire, teal):
    """Opaque cool centre fringed by a turbulent thin annulus."""
    frame = T(*center)
    stage.ball(frame, coal, (0, -.19 * radius, 0), (radius, .234 * radius, radius), 64)
    rings = ((.996, .027, stage.core), (1.036, .038, fire), (1.098, .018, stage.gilt))
    for i, (size, thickness, material) in enumerate(rings):
        path, widths = [], []
        for j in range(108):
            a = tau * j / 108
            noise = .019 * sin(19 * a - 1.4 * phase) + .016 * sin(31 * a + 2.1 * phase)
            r = radius * (size + noise * (i + 1) / 3)
            path.append((r * cos(a), .014 * sin(8 * a + phase), r * sin(a)))
            widths.append(thickness * radius * (.74 + .26 * sin(5 * a + phase) ** 2))
        stage.tube(frame, material, path, widths, 6, True)
    stage.halo(center + V((0, .34, 0)), radius * 1.62, AMBER, .66 * power)
    for i in range(12):
        phase_offset = tau * i / 12 + .18 * phase
        flare = .06 + .31 * sin(phase + 1.37 * i) ** 4
        plume = []
        for j in range(29):
            u = j / 28
            a = phase_offset + .47 * u
            r = radius * (1.024 + flare * sin(pi * u) ** 1.75 + .06 * u)
            plume.append(pt(frame, (r * cos(a), -.065 - .14 * u, r * sin(a))))
        stage.stream(plume, radius * (.018 + .018 * flare), fire if i % 3 else stage.core, .085)
    # A tilted orbital plane runs in front of and behind the black sun as it turns.
    disc = frame @ Y(-24 + 9 * sin(phase * .6)) @ X(61)
    for i in range(4):
        path = []
        start = phase * .49 + i * pi / 2
        for j in range(50):
            f = j / 49
            a = start + 1.97 * f
            r = radius * (1.38 + .31 * f + .055 * sin(a * 3 - phase))
            path.append(pt(disc, (r * cos(a), -.125 * sin(a * 2 + phase), r * sin(a))))
        stage.stream(path, power * (.037 if i % 2 else .029), stage.core if i == 1 else fire if i == 3 else teal, .135)


def captured_stones(center, radius, progress, phase, power, rock, fire, teal):
    """Lift off with a delayed start, then spiral inward and fall away."""
    for i in range(23):
        order = i * .61803399 % 1
        lift = ramp(.13 + .18 * order, .43 + .245 * order, progress)
        strength = lift * (1 - ramp(.677 + .07 * order, .87 + .07 * order, progress))
        if strength < .04:
            continue
        side = -1 if i % 2 else 1
        angle = i * 2.399963 + phase * (1.27 + .095 * sin(i))
        r = radius * (1.17 + .6 * order)
        orbit = center + V((r * .74 * cos(angle), .68 * sin(angle), r * .64 * sin(angle)))
        source = V((side * (1.84 + .74 * order), -.21 + .57 * cos(i + phase), .23 + .57 * order))
        pos = source.lerp(orbit, strength ** 1.49)
        flare = exp(-((progress - .58) / .15) ** 2)
        pos += V((side * (.18 + .19 * order) * flare, 0, .31 * power * sin(angle * .7) ** 2))
        size = (.08 + .16 * order) * (.44 + .56 * strength)
        transform = T(*pos) @ Y(39 * phase + 95 * i) @ X(-27 * phase + 17 * i)
        layers = [(-size, .23 * size, .32 * size), (-.34 * size, .89 * size, size),
                  (.58 * size, size, .73 * size, .27 * size), (size, .23 * size, .44 * size)]
        stage.loft(transform, rock, layers, 5, False, .009)
        stage.tube(transform, fire if side > 0 else teal,
                   [(-.81 * size, -.51 * size, .14 * size), (.13 * size, -.89 * size, .35 * size),
                    (.61 * size, -.51 * size, .52 * size)], .011 * strength, 5)
        if i % 3 == 0:
            tail = pos - V((.16 * side, 0, .49)) * strength
            stage.stream([tail, tail.lerp(pos, .54) + V((-.05 * side, .03, 0)), pos],
                         .024 * strength, fire if side > 0 else teal, .082)


def gravity_wake(phase, power, fire, teal):
    """Follow the stones from the ground up in two rising streams."""
    for i, material in enumerate((teal, fire)):
        path = []
        for j in range(70):
            f = j / 69
            a = 1.57 * i + .48 * phase + 4.51 * f
            r = .46 + power * (1.82 + .87 * sin(pi * f))
            path.append(V((r * cos(a), .28 - r * .49 * sin(a),
                           .47 + 4.12 * power * f + .19 * sin(3 * a))))
        stage.stream(path, (.045 - .007 * i) * power, material, .13)
        echo = [p + V((.058 * sin(j * .29 + phase), .055, .068 + .028 * cos(j * .22)))
                for j, p in enumerate(path)]
        stage.stream(echo, .014 * power, stage.core if i else teal, 0)
        for j in range(8, 67, 9):
            mote = path[j] + V((.11 * cos(3 * j), -.096, .13 * sin(j + phase)))
            stage.ball(I, stage.gilt if i else teal, mote, .026 * power, 7)


def draw(progress, gesture, power, phase, hands):
    if power < .035:
        return
    stage.section = 'Black sun and accretion'
    coal = stage.skin('Eclipse / obsidian shadow', (.00023, .00057, .00053), .09, .85, 31)
    fire = stage.skin('Eclipse / molten copper', (1, .252, .024), .01, .26, 0, 5.71)
    teal = stage.skin('Eclipse / turquoise trails', (.011, .588, .402), 0, .3, 0, 3.41)
    rock = stage.skin('Eclipse / basalt', (.071, .106, .106), .37, .43, 28)
    center = V((2.01 + .059 * sin(phase), .13 + .42 * power, 5.07 + 1.42 * power))
    radius = 1.06 * power ** .66
    corona(center, radius, phase, power, coal, fire, teal)
    gravity_wake(phase, power, fire, teal)
    captured_stones(center, radius, progress, phase, power, rock, fire, teal)
    stage.lamp('Light from the corona', center + V((-.28, -.52, 0)), 49 * power, AMBER, .63)
    # Spirals leave each hand on different paths, pulling attention up from the palms.
    for side in (-1, 1):
        palm = pt(hands[side], (0, -.18, .38))
        aim = center + V((-.59 * radius, .12, -.61 * radius))
        if side < 0:
            aim -= V((.19 * power, .38, .15 * power))
        path = []
        for i in range(46):
            f = i / 45
            a = phase * 1.8 + side * 4.8 * f
            bend = V((side * .62 * cos(a), .56 * sin(a), -.56 * cos(phase + f * 3.7)))
            path.append(palm.lerp(aim, f) + bend * (power * sin(pi * f)))
        stage.stream(path, power * (.041 if side > 0 else .035), fire if side > 0 else teal, .139)
        stage.halo(palm, .56 * power, AMBER if side > 0 else TEAL, .54 * power)
        stage.lamp('Gravitational casting light', palm + V((0, -.31, 0)), 18 * power,
                   AMBER if side > 0 else TEAL, .37)
    stage.motes(center, 32, radius * 1.49, phase * 1.3, up=.19 * power, amber=True)
