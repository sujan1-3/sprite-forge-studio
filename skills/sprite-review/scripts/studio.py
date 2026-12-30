"""Build a portable Sprite Forge Studio review page or editable project."""
from __future__ import annotations

import argparse
import base64
import io
import json
import re
from pathlib import Path

from PIL import Image

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "index.html"
MARKER = '<script id="embedded" type="application/json"></script>'


def natural_key(path):
    return [int(s) if s.isdigit() else s.casefold() for s in re.split(r"(\d+)", path.name)]


def encode(image):
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build(paths, grid=None, fps=8, playback="loop", title=None, columns=None):
    if not 1 <= fps <= 60:
        raise ValueError("FPS must be between 1 and 60")
    if grid and len(paths) != 1:
        raise ValueError("Use --grid with one sheet")
    cols, rows = grid or (1, 1)
    count = len(paths) * cols * rows
    if min(cols, rows) < 1 or not 1 <= count <= 256:
        raise ValueError("Expected 1 to 256 frames")
    if columns is None:
        columns = cols if grid else min(8, count)
    if not 1 <= columns <= 256:
        raise ValueError("Expected 1 to 256 output columns")

    frames = []
    size = None
    for path in sorted(paths, key=natural_key):
        with Image.open(path) as src:
            w, h = src.width // cols, src.height // rows
            if src.width % cols or src.height % rows:
                raise ValueError("Grid must divide the image evenly")
            if size and size != (w, h):
                raise ValueError("Frame dimensions must match")
            if max(w, h) > 4096 or count * w * h > 8388608:
                raise ValueError("Use up to 4096 px per side and 8 megapixels total")
            if getattr(src, "is_animated", False):
                raise ValueError("Provide a static sheet or a sequence of still images")
            size = w, h
            rgba = src.convert("RGBA")
            for y in range(0, src.height, h):
                for x in range(0, src.width, w):
                    frames.append(encode(rgba.crop((x, y, x + w, y + h))))
    return dict(studio=1, title=title or paths[0].stem, columns=columns, fps=fps,
                loop=["loop", "ping-pong", "reverse"].index(playback), flip=False, frames=frames)


def render(project, html):
    data = json.dumps(project, separators=(",", ":"))
    if not html:
        return data
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count(MARKER) != 1:
        raise ValueError("Studio template is missing its project slot")
    # Keep even user-controlled titles inside the JSON script element.
    return template.replace(MARKER, MARKER.replace("</script>", data.replace("<", r"\u003c") + "</script>"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path, help="Sheet, frame files or a PNG directory")
    parser.add_argument("--grid", nargs=2, type=int, metavar=("COLS", "ROWS"))
    parser.add_argument("--columns", type=int, help="Override the exported layout")
    parser.add_argument("--clips", help="Comma-separated names for output rows, e.g. idle,run,jump")
    parser.add_argument("--fps", type=int, default=8)
    parser.add_argument("--playback", choices=["loop", "ping-pong", "reverse"], default="loop")
    parser.add_argument("--title")
    parser.add_argument("-o", "--output", required=True, type=Path, help="New .html or .json file")
    args = parser.parse_args()
    paths = args.inputs
    if len(paths) == 1 and paths[0].is_dir():
        paths = sorted(p for p in paths[0].iterdir() if p.suffix.lower() == ".png" and p.is_file())
    dest = args.output
    if dest.suffix.lower() not in {".html", ".json"}:
        parser.error("Choose an .html or .json destination")
    try:
        project = build(paths, args.grid, args.fps, args.playback, args.title, args.columns)
        if args.clips:
            names = [name.strip() for name in args.clips.split(",")]
            rows = (len(project["frames"]) + project["columns"] - 1) // project["columns"]
            if len(names) != rows or len(set(names)) != rows:
                raise ValueError(f"Provide {rows} distinct clip names, one per output row")
            reserved = {"default", "constructor", "toString", "valueOf", "hasOwnProperty",
                        "toLocaleString", "isPrototypeOf", "propertyIsEnumerable"}
            if any(n in reserved or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,39}", n) for n in names):
                raise ValueError("Invalid or reserved clip name")
            project["clips"] = ",".join(names)
        payload = render(project, dest.suffix.lower() == ".html")
        dest.parent.mkdir(exist_ok=True, parents=True)
        with dest.open("x", encoding="utf-8") as file:
            file.write(payload)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))
    print(f"Saved {len(project['frames'])} frames to {dest}")


if __name__ == "__main__":
    main()
