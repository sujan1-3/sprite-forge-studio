# Studio handbook

[Launch Studio](https://sujan1-3.github.io/sprite-forge-studio/) · [Download Studio](https://github.com/sujan1-3/sprite-forge-studio/releases/latest/download/sprite-forge-studio.html) · [Project overview](../README.md)

## From a sheet to a game

1. **Import** a single still image and enter its column and row counts. Grid cells are equal and read left to right, then top to bottom. Apply grid always starts from the original sheet. Undo restores the prior edit.
2. For a sequence, select multiple same-size images in one import. Names sort numerically, so frame2 comes before frame10. Each file supplies one frame. Convert animated inputs to individual stills first.
3. Pause and use the timeline or arrow keys to inspect a pose. **Onion skin** shows the prior timeline image. Zoom, onion skin and the background affect only the preview. **Mirror** applies to exported images too.
4. Use **Pick color** or a swatch to set the source. Choose a replacement and **Swap**, or **Erase** all exact RGB matches. Alpha survives a swap. The palette shows up to 16 sampled colors. Paint and erase tools change one pixel per click on the current frame.
5. **Trim** removes only the padding shared across frames. **Align feet** centers each frame's visible rectangle and moves its bottom to the canvas baseline. Use it for grounded poses. Shadows, particles and intentional jumps also affect the bounds. **Drop blanks** changes frame numbering, so check row breaks afterward.
6. Set output columns independently of the original grid. Enable **Export each row as a clip** and enter names such as `idle, run, jump`. Each name starts with a letter and can contain letters, digits, underscores and hyphens (40 characters maximum). Unnamed rows receive numbered names. The full timeline stays available as `default`. Each clip follows the chosen playback mode independently.
7. Choose **Project JSON → Save file** before closing or opening other work. The file includes pixels, timing, playback mode, mirror and layout, including clip names. Undo history, the unsliced original, preview options and output scale stay in this tab. Loading another project replaces the current edit.

## Playtest and export a tiny game

**Playtest** puts your current sprite in Star Trail. Collect five stars on the ledges with A/D or the arrow keys and Space. Touch buttons support movement and jumping together. Restart with R. The timer starts on the first move and stops at the last star.

Name rows `idle`, `run` (or `walk`) and `jump` for state-specific motion. Any missing state uses the full timeline. A single sequence works as well. Characters are fitted into 32 game pixels and face right by default. Mirror a left-facing source before testing. The game uses a fixed collision area, so trim large transparent borders first.

**Save game** downloads a separate offline HTML file with the game and current frames embedded. Share that file to let someone play without the editing controls.

## What the ZIP contains

| File | Use |
| --- | --- |
| `sprites/sheet.png` | Uniform cells at 1×, 2×, 4× or 8× nearest-neighbor scale |
| `sprites/atlas.json` | Frame rectangles, durations in milliseconds, animation order and fps |
| `sprites/default.tres` | Godot 4 SpriteFrames resource with atlas regions |
| `sprites/phaser.mjs` | Phaser 3 scene helpers |
| `frames/001.png` onward | Individual frames in timeline order |
| `preview.png`, `preview.gif` | Full animation in playback order with no preview background |

**Godot 4** — Copy the extracted `sprites` folder to the project root, so the image is at `res://sprites/sheet.png`. Wait for import. Add an AnimatedSprite2D and assign `default.tres` to Sprite Frames. Pick a clip and press play. If moving the folder, update the texture path in the resource.

**Phaser 3** — Put `sprites/` at the web root. Import the generated module in your scene. Serve the game over HTTP so Phaser can load the atlas.

```js
import * as sprite from "./sprites/phaser.mjs";

class Demo extends Phaser.Scene {
  preload() { sprite.preload(this, "fox"); }
  create() {
    sprite.create(this, 160, 120, "fox", "default");
    // For a named row, use its name instead of "default".
  }
}
```

**Formats and limits** — For transparency and accurate timing prefer APNG. GIF uses binary transparency, centisecond timing and up to 255 opaque colors. Larger palettes use a 216-color cube. Some viewers slow down fast GIFs. Input is capped at 64 MB, 256 frames, 4096 px per cell side and 8,388,608 pixels total. Export is capped at 8192 px per side and 16,777,216 pixels. For large sheets use the CLI to pre-slice or reduce export scale. Browser memory limits vary.

## Agent handoff

With Python 3.10+ and Pillow, run from the repository root. The tool creates a new file and refuses to overwrite an existing one.

```sh
python tools/studio.py out/walk.png --grid 6 2 --columns 6 --clips idle,walk --fps 12 --title Walker -o review.html
python tools/studio.py out/frames --playback reverse -o walk.studio.json
python tools/studio.py --help
```

Example instruction for an art agent

> After generating equal-sized PNG frames in outputs/run, run python tools/studio.py outputs/run --fps 12 -o outputs/run-review.html. Return the portable page alongside the original assets.

## Development

No build step is needed. Keep the HTML self-contained. From the repository root run the following commands in a virtual environment.

```sh
python -m pip install "Pillow>=10.1" playwright
python -m playwright install chromium firefox webkit
python studio/test_editor.py --all
python studio/test_playtest.py --all
python studio/showcase.py
python tools/check_links.py
```

The browser tests exercise desktop and phone widths, project round-tripping, palette and frame edits, GIF and APNG decoding, atlas coordinates, named rows, embedded titles and zero external HTTP requests. The playtest checks each landing and restart. The showcase script regenerates the README tour and sample exports under `.tmp/release`. Use `python studio/test_playtest.py --capture` for the playtest screenshot.

After editing `studio/index.html`, copy it to `skills/sprite-review/assets/index.html` so installed skills stay self-contained. The packaging tests compare these files.

To test in the engines, install Godot 4.4.1 and run the following with the path to your Godot executable. The tests create a disposable project under `.tmp/studio-qa/game`.

```sh
python studio/test_editor.py --engines
npm install --no-save --prefix .tmp/studio-qa phaser@3.90.0
python studio/check_engines.py --godot /path/to/godot
```
