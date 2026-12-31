# Sprite Forge Studio

Turn a sprite sheet into a playable animation. Fix a wobbling walk cycle, swap an entire palette, then take the same frames into **Godot 4** or **Phaser 3**.

**[Open the editor](https://sujan1-3.github.io/sprite-forge-studio/)** · [Play Star Trail](https://sujan1-3.github.io/sprite-forge-studio/star-trail.html) · [Download offline HTML](https://github.com/sujan1-3/sprite-forge-studio/releases/latest/download/sprite-forge-studio.html) · [Sample game pack](https://github.com/sujan1-3/sprite-forge-studio/releases/latest/download/ember-game-pack.zip) · [Agent skills](./README.upstream.md#quickstart)

[![Ember floating in the editor, changing color, then mirrored with onion skin enabled](./studio/tour.gif)](https://sujan1-3.github.io/sprite-forge-studio/)

[Still screenshot](./studio/preview.png) · [Editor guide](./studio/README.md) · [Report a bug](https://github.com/sujan1-3/sprite-forge-studio/issues/new)

## Try it in a minute

1. [Open Studio](https://sujan1-3.github.io/sprite-forge-studio/) or double-click the downloaded HTML. Ember, an eight-frame fox animation, is already loaded.
2. Pick the orange swatch and press **Swap**. Watch all eight frames change at once.
3. Press **Playtest**. Run and jump to collect five stars, then **Save game** to share your version as a single HTML file.
4. Choose **Ping-pong**, set **Pixel scale** to 4× and click **Export ZIP**. Compare the GIF with the transparent APNG, or drag the exported sheet back into the editor.

The editor runs in one HTML file with no account, API key, installation or image upload. Download it once to work offline. It edits existing art. The optional [generation tools](./README.upstream.md) have their own dependencies.

## What you can do

| Task | In Studio |
| --- | --- |
| Import a character | Drop a PNG, WebP or JPEG sheet, a numbered sequence, or a Studio project. Slice a uniform grid. |
| Inspect motion | Scrub frames, overlay the previous pose, change backgrounds and play at 1–60 fps. |
| Clean up a sheet | Check blank frames and vertical drift. Trim shared padding, drop blanks or align silhouettes. |
| Edit pixel art | Paint or erase individual pixels, replace an exact color across frames, mirror, reorder, duplicate, undo and redo. |
| Make a game asset | Name each output row, e.g. `idle, run, jump`. Export a sheet, atlas, individual PNGs, Godot SpriteFrames and a Phaser loader together. |
| Share a review | Export GIF or APNG, save editable JSON, or generate an HTML editor with your animation embedded. |

## Bring your own art

Download [Ember's PNG sheet](https://github.com/sujan1-3/sprite-forge-studio/releases/latest/download/ember-sheet.png) to try an **8 × 1** grid. Or open the [editable sample](https://github.com/sujan1-3/sprite-forge-studio/releases/latest/download/ember.studio.json) with **Import**.

For a local checkout, double-click [studio/index.html](./studio/index.html). To create a self-contained review file from an agent's output, run these commands from the repository root.

```sh
python -m pip install "Pillow>=10.1"
python tools/studio.py ember-sheet.png --grid 8 1 --fps 8 -o review.html
# Alternatively, turn a directory of numbered PNGs into an editable project
python tools/studio.py frames/ --playback ping-pong -o review.studio.json
```

The generated HTML works without a server. Send it to a teammate who can change the colors, timing and layout locally. [Engine setup, limits and testing](./studio/README.md)

## Play your sprite

[![Star Trail with Ember jumping between platforms in the playtest window](./studio/playtest.png)](https://sujan1-3.github.io/sprite-forge-studio/star-trail.html)

[Play Star Trail](https://sujan1-3.github.io/sprite-forge-studio/star-trail.html) · [Download the standalone game](https://github.com/sujan1-3/sprite-forge-studio/releases/latest/download/star-trail.html)

Move with **A/D** or **←/→**, jump with **Space**, restart with **R**. Touch controls work too. Use the output clip names `idle`, `run` and `jump` to see different poses during gameplay.

## Install the sprite-review skill

From the repo root, install only [sprite-review](./skills/sprite-review/SKILL.md) for your preferred agent. The installer backs up an existing copy before replacement.

```sh
python -m pip install "Pillow>=10.1"
python tools/install_skills.py --apply --host codex --skills sprite-review
# For Claude Code, use --host claude instead.
```

Or extract the [standalone skill ZIP](https://github.com/sujan1-3/sprite-forge-studio/releases/latest/download/sprite-review.zip) into your agent's skills directory.

> Use sprite-review to turn my 8-column, 3-row hero.png into an offline review at 12 fps. Name the rows idle, run and jump.

## Where this fork starts

This is an independent fork of [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge) by 0x0funky and contributors. Studio adds the browser editor, Ember demo, portable review command, game pack exporter and integration tests. The original five skills and their documentation remain available.

- [Character sprites](./skills/generate2dsprite/SKILL.md) · [Maps](./skills/generate2dmap/SKILL.md) · [Code art](./skills/codeart2d/SKILL.md) · [Video to sprites](./skills/video2dsprite/SKILL.md) · [Media generation](./skills/generate2dmedia/SKILL.md)
- [Upstream guide and translations](./README.upstream.md) · [Third-party notices](./THIRD_PARTY_NOTICES.md) · [MIT license](./LICENSE)

## Contributing

Have a sheet that slices incorrectly? [Open an issue](https://github.com/sujan1-3/sprite-forge-studio/issues/new) with the dimensions, grid, browser and expected result. A tiny reproducible sheet you can share is especially helpful. For code changes, run the [browser tests](./studio/README.md#development) and include a before/after screenshot for visual changes.
