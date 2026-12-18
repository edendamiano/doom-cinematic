# Doom · Cinematic

The desktop companion is a transparent 1536 × 3536 animated WebP. The Blender source renders 576 × 624 poses at three times the 192 × 208 native cell size. The gallery uses these larger frames. The included short film has a separate camera, lighting pass and original score.

## Build the pet

Use a clean working directory with CPython 3.13. The default renderer is CPU Cycles. From the folder containing this guide run

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python full.py
python package.py --pet-only
python verify.py release/Doom.zip --atlas
```

For a quick study run `python produce.py study 2 12 breath:0 legion:28 ascend:19 throne:24`. The renderer skips completed PNGs. When changing the geometry, move the affected renders and matching Blender scenes out of the output directory before the next run. The full build uses `beauty/`. The 12 editable Blender files in the scene bundle are posed stills, with self-contained geometry, materials, lights and cameras. The procedural animation lives in the scripts.

## Timing and layout

- The fixed v3 layout has 77 occupied cells, including eight movement headings, 16 gaze headings and the neutral pose in column 6 of row 0. Indices start at zero.
- The first frame is a complete atlas. Later frames replace only the top left 768 × 208 strip. The four visible idle columns share a single time sample so switching columns cannot restart the choreography. Idle has seven separated performances over about 155 seconds. Other cells remain available throughout playback.
- The native hover row holds one green pose throughout the repeated client sequence. Its four rendered cells are deliberately identical. The other reaction rows oscillate around a held gesture. The client owns pointer dispatch, repeat counts, pause rules and the return to idle.
- A reader that decodes only the first WebP frame can still use the native event rows. It will show the resting green pose between events. For deterministic playback of full actions, use the gallery.
- The gallery decodes a sliding window of poses, skips no frames on slow decode, and suspends its stage clock while the film dialog is open. The native-size view draws the same WebP bytes as the install package. The controls simulate the v3 timing table.

## Render the film and gallery

The original short uses 480 frames, a 24 fps timeline, 960 × 408 plates, 1200 × 510 portraits and a 1440 × 612 finishing pass. Install a C++17 compiler for the atmospheric pass and Node 24 for scene packaging. On macOS run

```sh
python cinema.py takes edit 7 0-479
clang++ -O3 -ffast-math -std=c++17 -dynamiclib storm.cpp -o storm.dylib
python expose.py grade 0-479
python score.py
python master.py
python master.py --web
DOOM_WEB_MOVIE=web-film.mp4 DOOM_INDEX=index.html python package.py
python audit_scenes.py
```

To reuse a finished movie, skip the film render and supply an existing MP4 as `DOOM_WEB_MOVIE`. The standalone HTML embeds this movie. The optional index expects a sibling `release/Doom.mp4`. Set `DOOM_OUTPUT` to redirect the package directory. The scene packer removes Blender’s saved file-browser home field, checks for machine-specific paths and compresses the scenes. The audit opens all twelve without executing embedded scripts.

## Source map

- `sculpt.py`, `detail.py` and `atelier.py` build the articulated figure, etched mask, brocade, lighting and regalia.
- `gesture.py`, `sorcery.py` and `landing.py` animate poses, magic, garment materials and the coronation.
- `relic.py`, `relicfx.py`, `shades.py` and `ascendant.py` model artifacts, lightning, sentinels, wraiths and the crown.
- `pacing.py` defines the motion curves and cell map. `atlas.py` encodes synchronized idle updates. `verify.py` checks the container and optionally decodes every frame.
- `theater.html`, `player.js` and `viewer.py` form the offline gallery. `package.py` builds the archives, animated preview and viewer.
- `cinema.py`, `second_act.py`, `courtroom.py`, `storm.cpp`, `expose.py`, `score.py` and `master.py` generate the independent short.
