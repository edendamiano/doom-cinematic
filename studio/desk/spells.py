"""Render seven independent spell effects. The native client owns the entire figure."""
import io
import random
import struct
import sys
import tempfile
import time
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDIO))
from pacing import working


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
        scene.reset(2, 5)
        gesture.create(kind, int(index) / gesture.steps[kind], effects_only=True)
        scene.bake()
        stage = scene.scene
        stage.render.image_settings.compression = 18
        stage.cycles.max_bounces = 3
        stage.render.filepath = str(dest.resolve())
        bpy.ops.render.render(write_still=True)
        print(name, round(time.monotonic()-start, 2), flush=True)


def compile_pass(directory, output):
    from PIL import Image
    import numpy as np
    from radiance import expose
    # Keep the central face opening clear and let the cloak show through
    # the wide arcs of the book and shield. Neither mask uses a figure texture.
    y, x = np.ogrid[:416, :384]
    face = np.clip((((x-192)/50)**2 + ((y-73)/49)**2 - 1) * 1.2, 0, 1)
    foot = np.clip((384-y)/24, 0, 1)
    field = np.exp(-((x-192)/86)**4-((y-191)/165)**4)
    buffer = bytearray(b'DOOMFX02')
    for name, ms in working():
        with Image.open(directory / (name + '.png')) as plate:
            if plate.size != (384, 416) or plate.mode != 'RGBA':
                raise ValueError(name)
            effect = expose(plate)
        opacity = np.array(effect.getchannel('A'), dtype=float)
        opacity *= face * foot
        if name.startswith('grimoire'):
            # The book should remain readable above the circle of runes.
            book = np.clip((70-abs(x-192))/12,0,1)*np.clip((55-abs(y-185))/12,0,1)
            opacity *= 1 - 0.87 * field * (1-book)
        elif name.startswith('aegis'):
            opacity *= 1 - 0.58 * field
        effect.putalpha(Image.fromarray(np.rint(opacity).astype('uint8')))
        stream = io.BytesIO()
        effect.save(stream, 'WEBP', quality=92, method=4, alpha_quality=100)
        data = stream.getvalue()
        buffer.extend(struct.pack('<II', ms, len(data)))
        buffer.extend(data)
    output.write_bytes(buffer)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        render(Path(folder), [name for name, _ in working()])
        compile_pass(Path(folder), Path(__file__).with_name('Spells.bin'))
