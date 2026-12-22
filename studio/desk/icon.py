"""Make a macOS icon from a transparent portrait from this project."""
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SIZE = 1024


def srgb_channel(low, high, fraction):
    return round(low + (high - low) * min(1.0, max(0.0, fraction)))


def render_icon(portrait):
    # Render at 1024 first. Pillow writes the lower macOS icon sizes as well.
    tile = Image.new("RGBA", (SIZE, SIZE))
    edge = Image.new("L", (SIZE, SIZE), 0)
    mask = ImageDraw.Draw(edge)
    mask.rounded_rectangle((67, 67, 957, 957), radius=196, fill=255)
    underlay = Image.new("RGBA", tile.size, (0, 0, 0, 0))
    shadow = Image.new("RGBA", tile.size, (0, 3, 3, 0))
    shadow.putalpha(edge.filter(ImageFilter.GaussianBlur(19)).point(lambda value: value // 2))
    underlay.alpha_composite(shadow, (0, 15))

    glow = Image.new("RGB", tile.size)
    pixels = glow.load()
    for y in range(SIZE):
        for x in range(SIZE):
            distance = ((x - 523) / 460) ** 2 + ((y - 418) / 440) ** 2
            strength = (1 - min(1.0, distance)) ** 1.6
            pixels[x, y] = tuple(
                srgb_channel(a, b, strength) for a, b in zip((4, 13, 17), (29, 81, 63))
            )
    glow.putalpha(edge)
    tile.alpha_composite(glow)
    draw = ImageDraw.Draw(tile)
    draw.rounded_rectangle((73, 73, 951, 951), radius=193, outline=(71, 112, 93, 255), width=3)
    draw.arc((217, 156, 807, 746), start=202, end=334, fill=(120, 174, 143, 232), width=3)
    draw.arc((188, 127, 836, 775), start=199, end=335, fill=(50, 96, 79, 232), width=3)

    with Image.open(portrait) as source:
        actor = source.convert("RGBA")
        margin = max(4, actor.width // 90)
        bounds = actor.getchannel("A").point(lambda value: 255 if value > 20 else 0).getbbox()
        if bounds is None:
            raise ValueError("Expected a transparent portrait with a visible figure")
        x0, y0, x1, y1 = bounds
        # Use the head and upper torso in the icon so the mask remains legible.
        lower = y0 + round((y1 - y0) * 0.63)
        actor = actor.crop((x0 - margin, y0 - margin, x1 + margin, lower))
        factor = min(828 / actor.width, 838 / actor.height)
        actor = actor.resize(
            (round(actor.width * factor), round(actor.height * factor)), Image.Resampling.LANCZOS
        )
        taper = Image.new("L", (1, actor.height), 255)
        taper.putdata(
            [round(255 * max(0.0, min(1.0, (actor.height - i - 1) / 134)) ** 1.4)
             for i in range(actor.height)]
        )
        actor.putalpha(ImageChops.multiply(actor.getchannel("A"), taper.resize(actor.size)))
        tile.alpha_composite(actor, ((SIZE - actor.width) // 2, 149))
    # Clip any part of the portrait beyond the rounded corners.
    tile.putalpha(edge)
    underlay.alpha_composite(tile)
    return underlay


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python icon.py /path/to/breath-00.png /path/to/Doom.icns")
    source, output = map(Path, sys.argv[1:])
    render_icon(source).save(output, format="ICNS")
