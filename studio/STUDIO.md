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

For a quick study run `python produce.py study 2 12 breath:0 legion:28 ascend:19 throne:24`. The renderer skips completed PNGs. The packaging step processes the raw renders in `beauty/` into a cached glow pass in `lit/`. When changing the geometry, move the affected renders and matching Blender scenes out of the output directory before the next run. The full build uses `beauty/`. The 15 editable Blender files in the scene bundle are posed stills, with self-contained geometry, materials, lights and cameras. The procedural animation lives in the scripts.

Run `python gesture.py study-flight 2 12 move01:0,1,2,3` to render the four frames of rightward flight into a separate directory.

## Timing and layout

- The fixed v3 layout has 77 occupied cells. Flight uses four poses per direction in rows 1, 2 and 11–16. Rows 9 and 10 contain the 16 gaze headings. The neutral pose is in column 6 of row 0. Indices start at zero.
- The client selects a flight cycle based on the drag direction. The character banks in that direction, the foot sigil rotates and light from the palms trails behind. Both gallery scales use the same four poses for each direction.
- The first frame contains a complete v3 atlas. Rows 0, 3, 4, 5, 6, 7 and 8 animate independently. They contain quiet breathing, greeting, hover, failure, input, work and review respectively. Four synchronized columns per row prevent restarts on client ticks.
- A 20.16-second WebP clock interleaves short updates with 201 work poses. Only the work row contains the seven-spell routine. The sentinels and throne never appear in that row.
- The client can switch back to the idle row before the task ends. An optional Mac pass follows the latest root turn using read-only status metadata. After the native sequence ends, the Mac layer animates the mask, hood, breastplate and arms in one render with the spells. The eyes lead the turn. The heavier cowl follows a smaller arc. An opaque lining covers the entire footprint of the original hood, including all 16 gaze directions. One continuous pleated cape covers the resting hands and both native side panels from the shoulder clasps to the ankles. Only the outer corners lift with the spell. The host retains the belt, skirt, legs and boots. The player uses a monotonic clock and suspends the pass during native interactions.
- The Mac animation has 14 clips of 40 poses. Each spell has two tracks with distinct timing and movement. The first seven clips enter guard A and leave in B. The other seven go from B to A. Cubic Hermite curves match position and tangent at both guards. Each clip omits the duplicate endpoint. The scheduler alternates directions, plays every spell once per round, and switches variants for round two. It varies each clip’s tempo by up to 6%. The compiled pass ships with the Mac app and the full source repository. The standalone Blender ZIP includes the generator. Run `python desk/spells.py` from the studio directory to rebuild `desk/Spells.bin` before compiling the app. With this file present, `python package.py` exports a two-round Mac preview. Without it, the preview follows the native atlas. See [runtime details](desk/README.md).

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

To reuse a finished movie, skip the film render and supply an existing MP4 as `DOOM_WEB_MOVIE`. The standalone HTML embeds this movie. The optional index expects a sibling `release/Doom.mp4`. The exporter writes two pose packs and the native atlas script in that same release directory. Set `DOOM_OUTPUT` to redirect the package directory. The scene packer removes Blender’s saved file-browser home field, checks for machine-specific paths and compresses the scenes. The audit opens all fifteen without executing embedded scripts.

## Optional macOS gestures for the official pet

The optional Swift app in [desk](desk/README.md) follows the official pet window. It filters left mouse events by the receiving window and calibrated body geometry. Each cue uses a brief, non-activating, click-through Core Animation panel. Four tap regions, sustained hover, a stationary hold and landing respond with different effects. Dragging uses the native flight poses, with the optional landing ring on release inside the pet region. A double-click opens the Clock timer. Hovering on the pet while holding Option alone for half a second opens the system area selector. The app never reads the captured image.

When enabled, Service Management launches the per-user DoomSession observer. It watches app lifecycle events without polling or listening to input. Only DoomActions observes gestures, and it exits with the last client process. Shift-opening the helper pauses the current client session. A temporary marker records only the host process ID and launch time to distinguish a pause from an unexpected exit. Run `bash tests/macos.sh` in the source repository for local checks. Add `--integration` in a macOS GUI session to exercise the lifecycle with two disposable apps.

## Source map

- `sculpt.py`, `detail.py` and `atelier.py` build the articulated figure, etched mask, brocade, lighting and regalia.
- `offerings.py` renders the four miniature palm objects.
- `play.js`, `play.css` and `spellfx.js` handle free casting, tap zones and procedural spell effects.
- `gesture.py`, `sorcery.py` and `landing.py` animate poses, magic, garment materials and the coronation.
- `relic.py`, `relicfx.py`, `shades.py` and `ascendant.py` model artifacts, lightning, sentinels, wraiths and the crown.
- `grimoire.py`, `tempest.py` and `eclipse.py` model the turning pages, lightning blade and black sun. `compass.py` sets the eight flight headings and builds the levitation sigil, palm trails and gaze light. `radiance.py` scatters the light from emissive surfaces before downsampling.
- `pacing.py` defines the motion curves and cell map. `atlas.py` encodes synchronized idle updates. `verify.py` checks the container and optionally decodes every frame.
- `theater.html`, `player.js` and `viewer.py` form the offline gallery. `package.py` builds the archives, animated preview and viewer.
- `cinema.py`, `second_act.py`, `courtroom.py`, `storm.cpp`, `expose.py`, `score.py` and `master.py` generate the independent short.
