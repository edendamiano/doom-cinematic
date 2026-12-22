"""Build the articulated working costume for the native breathing pose."""
import io
import random
import struct
import sys
import tempfile
import time
from pathlib import Path
from math import sin, cos, pi, exp

STUDIO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDIO))
from pacing import SPELLS

# The two guards have prescribed velocities as well as positions. A track is
# sampled on [0,1), so the next opening supplies the missing endpoint exactly.
FRAMES = 40
# Each hand key is (lateral reach, forward reach, height, outward angle,
# forward pitch, supination, finger closure). Coordinates are chest-local.
# Closed off-hand, elbow squared-out and weight on the back foot.
# The extended hand gives an order. Keep the other fist on the belt, sternum
# or flank until it has a reason to move.
FLANK = (1.74, .54,3.66, 16,136,41, .96)
HIP   = (1.26,1.00,3.93,-25,119,38, .94)
GUARD = ( .72,1.22,4.30,-56, 83,40, .97)
MAIL  = ( .49,1.30,5.09,-64, 47,55, .99)
GRIP  = (1.52,1.32,5.44,  8, 36,45, .98)
LOCK  = (2.27,1.11,4.28, 48, 75,38, .92)
CHARGE= (1.74,1.10,6.13, 17,  6,48, .83)
REIGN = (2.69,1.08,5.06, 63, 28,73, .15)
HOLD  = (2.10,1.79,5.44, 20, 13,11, .09)
PRESS = (1.85,1.69,4.35, 16, 88, 5, .13)
DRIVE = (1.56,2.15,5.25, 24, 72,13, .08)
LIFT  = (2.32,1.15,6.21, 39,  8,47, .15)
SUMMIT= (1.59, .89,6.77, 10,  3,48, .18)
CROWN = (2.24,1.33,5.11, 51, 60,157,.23)
CLASP = (1.44,1.28,4.38, 21, 74,133,.54)
READ  = (1.23,1.54,4.62,-38, 48,76, .27)
SLASH = (2.67,1.13,4.52, 64, 69, 7, .22)
TRAP  = ( .84,1.61,5.08,-49, 36,26, .21)
GUARDS = (
    ((1.95,1.16,4.48,28,84,36,.57), (1.24,1.09,4.14,-39,99,55,.86), (-12, 1, 1.8)),
    ((1.50,.95,3.91,-14,119,42,.93), (1.84,1.23,4.76,24,60,53,.52), ( 3,-2,-1.8)),
)
VELOCITY = (
    ((-.8,.5,-1,-19,23,-34,.45),(-.7,1,1.8,-11,-35,10,-.1),(-17,-4,5)),
    ((-.5,.3,.6,-12,-21,13,.15),(-.4,-.5,-1.7,-16,27,11,.52),(-14,6,-4)),
)
# Settle into a readable silhouette before release. The shoulder leads.
# Hand lag is in fractions of the shot. The torso keys are yaw, pitch, bank.
TRACKS = {
    # Open the book with a sweep of the right forearm. Read, then silence it.
    'grimoire': (3360,(.18,.38,.58,.79), .018,
        (HIP,GUARD,MAIL,GUARD), (MAIL,TRAP,HOLD,PRESS),
        ((-21,3,4),(-11,8,2),(11,3,-4),(6,6,-2))),
    # A tightly wound fist becomes a single irrevocable command.
    'edict': (2860,(.18,.36,.52,.74), -.012,
        (GUARD,HIP,LOCK,FLANK), (GRIP,CHARGE,DRIVE,(2.07,1.85,5.17,47,64,14,.04)),
        ((-24,0,5),(-29,-6,6),(14,9,-6),(11,5,-4))),
    # Catch high, brace at the sternum, cleave down across the field.
    'tempest': (3100,(.19,.40,.54,.73), .022,
        (GUARD,MAIL,TRAP,REIGN), (GRIP,SUMMIT,LIFT,SLASH),
        ((-16,1,2),(-26,-7,6),(-15,-5,5),(18,10,-5))),
    # The crown rises slowly, with the left fist held at the hip.
    'relic': (3260,(.20,.43,.65,.83), .026,
        (HIP,FLANK,LOCK,HIP), (GUARD,CLASP,CROWN,(2.35,1.04,5.75,48,50,139,.35)),
        ((-22,3,4),(-7,0,1),(14,-5,-6),(7,-4,-4))),
    # Eclipse at arm's length. Close the fist around it.
    'eclipse': (3490,(.18,.38,.62,.77), -.027,
        (SLASH,LOCK,FLANK,HIP), (CLASP,REIGN,LIFT,CHARGE),
        ((-11,-2,1),(11,-3,-3),(24,-8,-6),(9,-4,-3))),
    # Ground the charge, then drive it forward.
    'bolt': (2820,(.19,.33,.57,.73), -.005,
        (HIP,FLANK,GUARD,LOCK), (CHARGE,SUMMIT,MAIL,DRIVE),
        ((-26,-5,4),(-29,-8,7),(-10,1,2),(17,9,-5))),
    # Force the walls apart. Spread wide, elbows level with the shoulders.
    'aegis': (3200,(.22,.40,.62,.80), .022,
        (MAIL,HOLD,REIGN,SLASH), (GUARD,DRIVE,REIGN,HOLD),
        ((-21,6,3),(-8,1,1),(0,-7,-1),(9,-3,-5))),
    # Pin the folio with the left gauntlet, draw the seal into the chest.
    'grimoire2': (3140,(.22,.41,.63,.79), -.009,
        (GRIP,HOLD,PRESS,TRAP), (HIP,CLASP,READ,MAIL),
        ((12,1,-4),(22,6,-6),(5,7,-2),(-17,2,4))),
    # A lateral sentence, passing from left to right in one cut.
    'edict2': (3030,(.16,.37,.58,.77), .027,
        (FLANK,MAIL,GUARD,HIP), (TRAP,DRIVE,REIGN,SLASH),
        ((-21,3,4),(-12,7,2),(21,1,-7),(12,4,-5))),
    # Arrest the blade with the left fist before splitting the sky.
    'tempest2': (3270,(.18,.37,.55,.72), -.017,
        (GRIP,CHARGE,LIFT,PRESS), (HIP,LOCK,GUARD,SUMMIT),
        ((19,-2,-4),(24,-4,-6),(7,-7,-4),(-25,-6,6))),
    # Present the crown. Crush it in the palm.
    'relic2': (3170,(.22,.44,.61,.80), -.013,
        (GUARD,MAIL,GRIP,LOCK), (CLASP,CROWN,(2.5,1.12,5.31,57,57,145,.31),GRIP),
        ((-11,5,1),(16,0,-4),(22,-5,-6),(-19,6,2))),
    # Raise the sky with both gauntlets. Hammer it down.
    'eclipse2': (3420,(.22,.43,.61,.79), .024,
        (LOCK,REIGN,LIFT,PRESS), (PRESS,REIGN,LIFT,LOCK),
        ((16,4,-5),(4,-5,-1),(-4,-9,1),(-16,10,5))),
    # Pull the bolt through the bracer and hurl it to the flank.
    'bolt2': (2890,(.17,.38,.59,.73), .015,
        (FLANK,HIP,MAIL,GUARD), (SLASH,TRAP,CHARGE,REIGN),
        ((12,6,-5),(-15,3,3),(-25,-6,6),(19,4,-6))),
    # Raise a wall on one side, then crush through with the other shoulder.
    'aegis2': (3050,(.18,.41,.58,.76), -.023,
        (GUARD,TRAP,DRIVE,REIGN), (GRIP,HOLD,LOCK,FLANK),
        ((-18,-2,4),(21,4,-5),(-22,10,6),(-26,3,7))),
}
# The gaze leads the gesture. Tilt up under the arch of the hood, then lock
# onto the target on impact. All tracks return to the same pair of guards.
GAZE = {
    'grimoire': ((-9,10),(-5,18),(11,11),(8,3)),
    'edict': ((18,-6),(22,-11),(4,5),(3,3)),
    'tempest': ((12,-6),(29,-15),(22,-11),(-13,8)),
    'relic': ((6,10),(11,13),(24,1),(18,-6)),
    'eclipse': ((11,-5),(20,-11),(29,-14),(10,-2)),
    'bolt': ((24,-8),(21,-16),(-8,10),(3,1)),
    'aegis': ((-14,8),(-7,1),(0,-10),(4,-3)),
    'grimoire2': ((-8,11),(-12,16),(-10,8),(-20,3)),
    'edict2': ((-12,0),(7,-4),(28,-6),(14,2)),
    'tempest2': ((-15,-3),(-28,-12),(-19,-14),(19,-13)),
    'relic2': ((9,9),(23,1),(24,-3),(5,11)),
    'eclipse2': ((18,0),(9,-10),(0,-17),(-9,11)),
    'bolt2': ((14,8),(-9,4),(19,-13),(26,0)),
    'aegis2': ((17,0),(11,2),(-17,4),(-21,-7)),
}
assert tuple(TRACKS) == SPELLS + tuple(k+'2' for k in SPELLS)


# The decisive movement happens between different key pairs per shot.
# Linger on the wind-up, accelerate through contact, absorb the recoil.
# Each clip retains its full duration without duplicating a held pose.
ACCENTS = {
    'grimoire': (.48,.15), 'grimoire2': (.51,.17),
    'edict': (.433,.28), 'edict2': (.473,.25),
    'tempest': (.633,.28), 'tempest2': (.636,.27),
    'relic': (.531,.13), 'relic2': (.714,.24),
    'eclipse': (.495,.18), 'eclipse2': (.695,.30),
    'bolt': (.645,.28), 'bolt2': (.659,.27),
    'aegis': (.303,.21), 'aegis2': (.494,.26),
}


def working():
    for key, (ms, *_) in TRACKS.items():
        hit, force = ACCENTS[key]
        def weight(u):
            def peak(center, width):
                return exp(-((u-center)/width)**2)
            return 1+force*(.63*peak(hit-.136,.081)-peak(hit,.073)+.36*peak(hit+.127,.069))
        weights = [weight((i+.5)/FRAMES) for i in range(FRAMES)]
        step = ms/sum(weights)
        cursor = 0.
        for i, w in enumerate(weights):
            next_time = cursor + step*w
            yield f'{key}-{i:02}', round(next_time) - round(cursor)
            cursor = next_time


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
        # Keep the waist pinned. Torque the shoulder line and let the neck
        # counter-rotate, with a smaller response in the weight of the hood.
        chest = (s.T(0,0,3.94) @ s.Z(yaw) @ s.X(pitch) @ s.Y(bank)
                 @ s.T(0,0,-3.94+.045*beat))
        a,b = self.start, 1-self.start
        looks = ((-7,2), (7,1))
        times = (0., *(u-.068 for u in TRACKS[self.key][1]), 1.)
        turn,nod = spline(self.u,times,(looks[a],*GAZE[self.key],looks[b]),(-9,2),(-9,2))
        neck = s.T(.012*bank,-.14-.009*pitch,6.82-.009*pitch+.025*beat)
        visor = neck @ s.Z(turn) @ s.X(nod) @ s.Y(.39*bank)
        hood = neck @ s.Z(.62*turn) @ s.X(.46*nod) @ s.Y(.36*bank) @ s.M.Scale(1.096,4)
        # The deep hood has an opaque lining across the entire host mask.
        # Cover the full region in the same render. Never crossfade two faces.
        s.section = 'Hood lining'
        # The shoulder return flares behind the moving rim. Its silhouette
        # encloses both extremes of the host's gaze, including the temple folds.
        s.loft(s.T(0,.52,6.82),s.fold,
               [(-1.38,1.42,.34),(-.65,1.26,.42),(-.33,1.26,.47),
                (-.11,1.17,.49),(.20,1.045,.45),(.48,.975,.38),
                (.70,.822,.31),(.87,.637,.24),(.975,.39,.15),
                (1.028,.194,.074),(1.042,.055,.038)],64)
        s.head(visor,chest@s.T(0,-.12,6.78),cowl=hood)
        return chest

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
        style = ('point' if kind=='edict' else 'two' if kind=='bolt' else 'cast')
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
    """One continuous cape from clasps to floor, with a travelling wave.

    The native figure still breathes behind this layer. Keep the side panels
    outside its full silhouette, even when the trailing corner is lifting.
    """
    s.section = 'Casting mantle'
    for side in (-1, 1):
        rows = []
        for j in range(65):
            v = j / 64
            # A fitted shoulder, a straight fall past the elbow, then a flare.
            spread = 1 - (1 - min(1, 5.1*v))**2
            wave = sin(6.2*v - t + .83*side)
            reach = 1.73 + .64*spread + .28*v + .36*v**3 + .074*side
            reach += v*(.28*power + .09*wave) + .15*v*v*sin(t-2*v)*side
            row = []
            for i in range(49):
                u = i / 48
                x = .19 + (reach-.19)*u
                fold = 7*pi*u + v*(.88*sin(4*v+t) + .64*side*beat)
                y = .88 + (.76+.48*power)*v*v - .48*u**2
                y += (.095+.16*v)*cos(fold) + .033*sin(15*pi*u+2*t)*v
                # Wind lifts the outer tips, not the fabric over the host.
                # Keep hem depth in world coordinates as the cape opens.
                corner = max(0., min(1., (x-2.49)*1.54))
                lift = corner**2*(.33+.35*power+.145*wave)
                # Let the inner hem rise behind each ankle. The original
                # lower garment can move between the boots without a notch.
                ankle = max(0., min(1., (1.92-x)/.84))
                hem = .155+.25*ankle*ankle*(3-2*ankle)+lift
                hem += (.070*sin(fold+.32)+.017*sin(3*fold))*(1-.68*ankle)
                z = (1-v)*(6.15-.28*u**3) + v*hem
                row.append((x*side, y, z))
            rows.append(row)
        s.grid(s.I, s.cloak, rows, False, False, True, rev=side<0)
        # Both seams are attached to the same mesh right through the corner.
        edge = [r[-1] for r in rows] + rows[-1][-2::-1]
        s.tube(s.I, s.fold, edge, .025)
        s.tube(s.I, s.trim, [(x-.043*side,y-.034,z) for x,y,z in edge[:65]], .009)
        s.tube(s.I, s.trim, [(x,y-.034,z+.046) for x,y,z in rows[-1]], .009)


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
    """Leave the original belt and boots visible inside one continuous cape."""
    from PIL import Image
    import numpy as np
    from radiance import expose
    if plate.size != (384, 416) or plate.mode != 'RGBA':
        raise ValueError("Expected an RGBA render in the native 2x stage")
    frame = expose(plate)
    # At the inner turn of the hem the native fabric reaches y=379.
    # Back the last few antialiased pixels with cloth from the same fold.
    # Taper inward at the ankle, away from the free-moving outer tips.
    for left, right in ((115, 139), (243, 267)):
        lining = frame.crop((left, 367, right, 374))
        lining.putalpha(Image.fromarray(np.broadcast_to(
            np.array([255]*5 + [190, 64], dtype='uint8')[:, None], (7, right-left))))
        hem = frame.crop((left, 375, right, 382))
        frame.paste(Image.alpha_composite(lining, hem), (left, 375))
    y, x = np.ogrid[:416, :384]
    def ramp(t):
        u = np.clip(t, 0., 1.)
        return u*u*(3.-2.*u)
    a = np.asarray(frame.getchannel('A'), dtype=float)
    # A transparent light ribbon can leave a single undersampled pixel in
    # opaque cloth. Repair enclosed pinholes only, never an edge or tear.
    for left, right in ((86, 135), (248, 310)):
        panel = a[245:380, left:right]
        sealed = ((panel[2:, 1:-1] == 255) & (panel[:-2, 1:-1] == 255)
                  & (panel[1:-1, 2:] == 255) & (panel[1:-1, :-2] == 255))
        panel[1:-1, 1:-1][sealed] = 255
    # One continuous upper costume through the neck. The host owns the belt and feet.
    # Recess the middle around the native belt and greaves. Keep both
    # outer panels intact all the way down to their own rendered hem.
    # The boots sit a pixel left of the belt centre on this 2x grid.
    leg = ramp((y-219)/71)
    dx = abs(x-(192-leg))
    opening = 1-ramp((dx-24-30*leg)/(6-3*leg))
    belt = 1-ramp((y-197)/10)*opening
    spark = ramp((np.asarray(frame.convert('RGB')).max(axis=2).astype(float)-54)/65)
    # Give the host exclusive ownership of boot materials while letting
    # a narrow arc of light travel in front of them.
    light = spark*(1-ramp((y-363)/31))*(1-.32*ramp((y-280)/12))
    a *= np.maximum(belt, light)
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
            if a[51:103,163:221].min()<255:
                raise ValueError(f'{name}: unsealed visor')
            if a[155:245,98:134].min()<255 or a[145:222,238:300].min()<255:
                raise ValueError(f'{name}: unsealed sleeve')
            if a[245:380,86:135].min()<255 or a[245:380,248:310].min()<255:
                raise ValueError(f'{name}: exposed native cape')
        buffer.extend(struct.pack('<II', ms, len(data)))
        buffer.extend(data)
    output.write_bytes(buffer)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        render(Path(folder), [name for name, _ in working()])
        compile_pass(Path(folder), Path(__file__).with_name('Spells.bin'))
