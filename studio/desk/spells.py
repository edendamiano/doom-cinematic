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
from pacing import working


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
        gesture.create(kind, int(index) / gesture.steps[kind], sleeves=mantle)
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
    buffer = bytearray(b'DOOMRIG3')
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
