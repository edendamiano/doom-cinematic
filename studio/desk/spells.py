"""Build the articulated working costume for the native breathing pose."""
import io
import random
import struct
import sys
import tempfile
import time
from pathlib import Path
from math import sin, cos, pi

STUDIO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDIO))
from pacing import SPELLS

# The two guards have prescribed velocities as well as positions. A track is
# sampled on [0,1), so the next opening supplies the missing endpoint exactly.
FRAMES = 40
# Each hand key is (lateral reach, forward reach, height, outward angle,
# forward pitch, supination, finger closure). Coordinates are chest-local.
LOW   = (1.91, 1.12, 4.09, 24, 96, 118, .55)
READY = (1.25, 1.64, 4.84,-24, 42,  70, .21)
GUARDS = (
    ((1.68,1.44,5.00, 10,42, 53,.22), (1.67,1.27,4.17,17,83,113,.49), (-11, 2, 1.6)),
    ((1.39,1.38,4.27,-14,74,123,.48), (1.93,1.41,4.97,35,36, 64,.17), ( -5,-2,-1.6)),
)
VELOCITY = (
    ((-2, .6, 1.5,-49,-41, 77,-.4),(-1, 1, 2.8,-58,-53, -8, .3),(-18,-6, 4)),
    (( 1,  1, 2.3, 48,-44,-78,-.4),(-2,.8,-1.6,-53, 52, 65, .4),( 22, 5,-3)),
)
# Poses shared across tracks. The active and counterbalancing arms have
# different keys, accents and phase offsets, including through the FX peak.
CUP   = (1.52,1.60,4.18, 13,69,165,.14)
TUCK  = ( .80,1.39,4.51,-42,68,110,.64)
PULL  = ( .64,1.58,5.08,-61,37, 74,.38)
OPEN  = (2.54,1.21,5.00, 55,24, 14,.04)
FAN   = (2.37,1.01,5.69, 46,10, 18,.11)
HIGH  = (1.65,1.33,5.97,  7, 6,115,.05)
REACH = (2.48,1.03,4.25, 52,65, 97,.12)
CLOSE = (1.56,1.26,5.40,  7,33,118,.87)
THRUST= (1.74,2.08,5.28, 32,65, 32,.01)
ARC   = (2.04,1.56,5.38, 38,23, 68,.03)
TRACE = (1.07,1.76,5.29,-38,14,119,.12)
DOWN  = (1.33,1.62,4.28, -8,93, 81,.12)
BIND  = ( .87,1.65,4.31,-57,52,157,.08)
TURN  = (2.26,1.19,4.75, 45,53,155,.09)
# Duration (ms), key times, hand lag, left & right tracks, torso (yaw,
# pitch, bank). The second performance of each spell tells a different beat.
TRACKS = {
    # Catch the book, sign the leaf, pull the script away.
    'grimoire': (3120,(.19,.39,.60,.81), .036,
        (LOW,CUP,BIND,TURN), (TUCK,TRACE,ARC,READY),
        ((-16,3,3),(-4,7,-1),(6,3,-3),(-8,1,1))),
    # Wind up, point, recoil through the shoulder.
    'edict': (2460,(.20,.34,.54,.76), -.048,
        (PULL,READY,REACH,LOW), (CUP,HIGH,THRUST,ARC),
        ((-19,-2,4),(-14,-4,1),(7,7,-4),(2,1,-2))),
    # Catch the blade between both hands, direct the discharge outwards.
    'tempest': (2740,(.18,.42,.56,.74), .026,
        (BIND,READY,TRACE,FAN), (READY,HIGH,ARC,REACH),
        ((-11,3,-2),(1,-5,-4),(-5,-2,0),(-21,7,4))),
    # Weigh the crown in the palm, inspect it, then tip it away.
    'relic': (2890,(.21,.42,.66,.82), .040,
        (ARC,TUCK,TRACE,CUP), (LOW,CUP,(1.78,1.58,5.27,19,51,165,.08),TURN),
        ((-18,3,4),(-6,6,1),(7,1,-3),(1,-3,-2))),
    # Raise the sun with an expanding spiral, press down with the other arm.
    'eclipse': (3260,(.21,.40,.61,.79), -.035,
        (READY,OPEN,REACH,PULL), (BIND,TURN,FAN,HIGH),
        ((-16,4,2),(-1,-1,-2),(4,-6,-4),(-9,-3,-1))),
    # Bring lightning down to the bracer and snap it back up.
    'bolt': (2380,(.18,.35,.55,.77), -.033,
        (TUCK,PULL,LOW,TURN), (ARC,HIGH,READY,THRUST),
        ((-21,-2,2),(-10,-6,-4),(6,6,-1),(-3,3,2))),
    # Unfold the two shields in a rising diagonal.
    'aegis': (2800,(.19,.40,.56,.77), .052,
        (TUCK,FAN,OPEN,CUP), (READY,THRUST,OPEN,ARC),
        ((-4,5,-1),(-18,-2,4),(-7,-4,1),(5,2,-3))),
    # Draw a line across the opposing page, seal the book with both hands.
    'grimoire2': (2820,(.18,.37,.57,.79), -.043,
        (CUP,TURN,TRACE,BIND), (ARC,READY,TURN,DOWN),
        ((1,-3,-2),(6,5,-4),(-14,6,3),(-17,3,1))),
    # A sideways decree with a cross-body parry.
    'edict2': (2690,(.16,.34,.58,.76), .034,
        (LOW,FAN,PULL,CLOSE), (TRACE,READY,OPEN,DOWN),
        ((-18,2,0),(-22,-3,4),(4,5,-3),(1,3,-2))),
    # Wind the current around the left wrist, split the arc from high to low.
    'tempest2': (2950,(.17,.36,.53,.75), -.021,
        (TURN,HIGH,PULL,REACH), (TUCK,TURN,TRACE,FAN),
        ((3,3,-2),(-18,-4,4),(-15,3,2),(5,-3,-4))),
    # Extend the offering, then take it back to the heart.
    'relic2': (2650,(.18,.40,.60,.79), -.036,
        (PULL,OPEN,CLOSE,LOW), (BIND,TURN,(2.36,1.20,5.14,43,67,159,.02),BIND),
        ((-20,4,3),(-9,-4,1),(4,1,-4),(-11,6,1))),
    # Both arms lift the eclipse before the left cuts across the chest.
    'eclipse2': (3070,(.17,.38,.59,.81), .028,
        (REACH,FAN,HIGH,TUCK), (READY,HIGH,THRUST,TURN),
        ((2,3,-2),(-9,-4,1),(-15,-6,4),(3,6,-2))),
    # A low, outward sweep rather than an overhead strike.
    'bolt2': (2510,(.19,.38,.58,.80), .041,
        (BIND,REACH,ARC,PULL), (CLOSE,TRACE,FAN,REACH),
        ((-11,3,-2),(3,2,-4),(-5,-3,1),(-21,5,4))),
    # Brace the right shield first and drive the left past it.
    'aegis2': (2970,(.18,.40,.61,.80), -.053,
        (TURN,READY,THRUST,OPEN), (TUCK,FAN,REACH,PULL),
        ((-18,2,3),(5,-3,-4),(-16,6,2),(-20,0,4))),
}
assert tuple(TRACKS) == SPELLS + tuple(k+'2' for k in SPELLS)


def working():
    for key, (ms, *_) in TRACKS.items():
        for i in range(FRAMES):
            yield f'{key}-{i:02}', round((i+1)*ms/FRAMES) - round(i*ms/FRAMES)


def spline(u, times, keys, vin, vout):
    """Non-uniform cubic Hermite with a little tension around the accents."""
    i = next(i for i in range(len(times)-1) if u <= times[i+1])
    h = times[i+1] - times[i]
    t = (u-times[i])/h
    def slope(k):
        if k == 0: return vin
        if k == len(times)-1: return vout
        d = .85/(times[k+1]-times[k-1])
        return tuple(d*(b-a) for a,b in zip(keys[k-1],keys[k+1]))
    return tuple(a+(b-a)*t*t*(3-2*t)+h*t*(1-t)*((1-t)*m-t*n)
                 for a,b,m,n in zip(keys[i],keys[i+1],slope(i),slope(i+1)))


class Performance:
    def __init__(self, key, u):
        self.u = u
        self.key = key
        self.start = int(key.endswith('2'))

    def sample(self, part):
        _, accents, lag, *keys = TRACKS[self.key]
        # Precede a reach with a turn of the rib cage, not a simultaneous pivot.
        dt = (-lag,lag,-.038)[part]
        ts = (0., *(a+dt for a in accents), 1.)
        a,b = self.start, 1-self.start
        poses = (GUARDS[a][part], *keys[part], GUARDS[b][part])
        return spline(self.u, ts, poses, VELOCITY[a][part], VELOCITY[b][part])

    def torso(self, s, t, power, beat):
        mantle(s,t,power,beat)
        yaw,pitch,bank = self.sample(2)
        return (s.T(0,0,4.9) @ s.Z(yaw) @ s.X(pitch) @ s.Y(bank)
                @ s.T(0,0,-4.9+.042*beat))

    def hand(self, s, side):
        x,y,z,tilt,pitch,turn,curl = self.sample(int(side>0))
        shoulder = s.V((side*1.135,0,5.551))
        reach = s.V((side*x,-y,z))-shoulder
        # A soft stop before elbow lock keeps the couter from flipping at full extension.
        if reach.length > 2.08:
            d = reach.length-2.08
            reach.length = 2.08 + d/(1.+d/.2)
        rot = s.Y(tilt*side) @ s.X(pitch) @ s.Z(turn*side)
        kind = self.key.rstrip('2')
        style = ('point' if kind=='edict' else 'two' if kind in ('bolt','grimoire') else 'cast')
        if side < 0: style = 'cast'
        weight = min(1., self.u*5, (1-self.u)*5)
        return shoulder+reach, rot, style, (weight, max(0.,min(1.,curl)))

    def bridge(self, s, hands, t, rgb):
        # Keep a small passing ember on the leading hand through the cut.
        k = max(0.,1.-min(self.u,1-self.u)*5)
        if k < .02: return
        side = 1 if self.start == int(self.u < .5) else -1
        p = s.pt(hands[side], (0,-.24,.34))
        s.flare(p,.28*k,rgb,.74*k,.86)
        s.halo(p,.35*k,rgb,.48*k)
        s.lamp('Ember',p,5*k,rgb,.28)


def mantle(s, t, power, beat):
    """Pleated upper cape. Its solid inner folds close over both resting hands."""
    s.section = 'Casting mantle'
    for side in (-1, 1):
        rows = []
        for j in range(41):
            v = j / 40
            spread = 1 - (1 - min(1, 4.7*v))**2
            reach = 1.79 + .70*spread + .12*side + .14*v
            reach += v*(.29*power + .085*sin(7*v - t + side))
            row = []
            for i in range(45):
                u = i / 44
                x = .24 + (reach-.24)*u
                fold = 7*pi*u + v*(.7*sin(4*v+t) + .6*side*beat)
                y = .88 + .68*v*v - .49*u**2 + (.11+.13*v)*cos(fold)
                y += .044*sin(15*pi*u + 2*t*v)
                z = 6.15 - .28*u**3 - 4.69*v + v*v*(.15*sin(fold)+.24*u)
                row.append((x*side, y, z))
            rows.append(row)
        s.grid(s.I, s.cloak, rows, False, False, True, rev=side<0)
        edge = [r[-1] for r in rows]
        s.tube(s.I, s.fold, edge, .035)
        s.tube(s.I, s.trim, [(x-.052*side,y-.046,z) for x,y,z in edge], .010)


def render(directory, jobs):
    import gesture
    import sculpt as scene
    import bpy
    directory.mkdir(parents=True, exist_ok=True)
    for name in jobs:
        kind, index = name.split('-')
        dest = directory / (name + '.png')
        start = time.monotonic()
        random.seed(781)
        scene.reset(2, 6)
        u = int(index)/FRAMES
        gesture.create(kind.rstrip('2'), u, sleeves=Performance(kind, u))
        scene.bake()
        stage = scene.scene
        stage.render.image_settings.compression = 18
        stage.cycles.max_bounces = 3
        stage.render.filepath = str(dest.resolve())
        bpy.ops.render.render(write_still=True)
        print(name, round(time.monotonic()-start, 2), flush=True)


def frame_for(plate):
    """Join at the native cowl and belt, never at a moving elbow or wrist."""
    from PIL import Image
    import numpy as np
    from radiance import expose
    if plate.size != (384, 416) or plate.mode != 'RGBA':
        raise ValueError("Expected an RGBA render in the native 2x stage")
    frame = expose(plate)
    y, x = np.ogrid[:416, :384]
    def ramp(t):
        u = np.clip(t, 0., 1.)
        return u*u*(3.-2.*u)
    a = np.asarray(frame.getchannel('A'), dtype=float)
    # Preserve the native mask and hood. Leave the tops of both clasps intact.
    dx = abs(x-192)
    neckline = 120 - 10*ramp((dx-18)/11) - 4*ramp((dx-33)/12)
    hood = 54 - 23*ramp((80-y)/48) - 31*ramp((38-y)/21)
    cowl = np.maximum(ramp((dx-hood)/8), ramp((y-neckline+6)/6))
    # The hands and their counterposes share the same sampled radiance pass.
    # At centre, keep the belt/legs of the host; the flanks open into pleats.
    inner = 1-ramp((dx-24-38*ramp((y-219)/70))/10)
    belt = 1-ramp((y-197)/10)*inner
    # Edge of the short over-cape. Its pointed drape follows the width
    # of the cloth and blends into the lower native mantle in shadow.
    seam = 313 - 44*ramp((dx-82)/65) + 4*np.sin(.14*x)
    hem = 1-ramp((y-seam)/2.25)
    # Keep light and fragments visible outside the cloth and below the hem.
    spark = ramp((np.asarray(frame.convert('RGB')).max(axis=2).astype(float)-54)/65)
    trim = np.maximum(belt*hem, spark*(1-ramp((y-363)/31)))
    # Give the host exclusive ownership of boot materials while letting
    # a narrow arc of light travel in front of them.
    trim *= 1 - .32*ramp((y-280)/12)*(1-ramp((dx-63)/6))
    a *= cowl * trim
    frame.putalpha(Image.fromarray(np.rint(a).astype('uint8')))
    return frame


def compile_pass(directory, output):
    from PIL import Image
    import numpy as np
    buffer = bytearray(struct.pack('<8sII', b'DOOMRIG4', len(TRACKS), FRAMES))
    for name, ms in working():
        with Image.open(directory / (name + '.png')) as plate:
            layer = frame_for(plate)
        stream = io.BytesIO()
        layer.save(stream, 'WEBP', quality=94, method=4, alpha_quality=100)
        data = stream.getvalue()
        with Image.open(io.BytesIO(data)) as decoded:
            a = np.asarray(decoded.getchannel('A'))
            if a[45:103,162:222].any():
                raise ValueError(f'{name}: overlaps native mask')
            if a[155:245,98:134].min()<255 or a[145:222,238:300].min()<255:
                raise ValueError(f'{name}: unsealed sleeve')
        buffer.extend(struct.pack('<II', ms, len(data)))
        buffer.extend(data)
    output.write_bytes(buffer)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        render(Path(folder), [name for name, _ in working()])
        compile_pass(Path(folder), Path(__file__).with_name('Spells.bin'))
