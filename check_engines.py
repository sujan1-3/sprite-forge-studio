"""Check the actual ZIP created by test_editor.py --engines with Godot 4 and Phaser 3."""
import argparse
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / ".tmp" / "studio-qa"
GAME = ROOT / "game"
GDSCRIPT = """
extends SceneTree
func _initialize():
    var resource = load("res://sprites/default.tres")
    if resource == null or resource.get_frame_count("default") != 14:
        quit(1)
        return
    var texture = resource.get_frame_texture("default", 13)
    if texture.atlas == null or texture.region != Rect2(96, 0, 96, 96):
        quit(2)
        return
    if resource.get_frame_count("run") != 6 or resource.get_frame_texture("run", 0).region != Rect2(0, 96, 96, 96):
        quit(3)
        return
    print("Godot passed")
    quit(0)
"""
HTML = """
<script src="/phaser.js"></script>
<script type="module">
import {preload,create} from "./sprites/phaser.mjs";
new Phaser.Game({type:Phaser.CANVAS, width:128, height:128, audio:{noAudio:true},
  scene:{preload(){preload(this)},create(){
    const sprite=create(this,64,64);
    window.result=[sprite.width,sprite.height,sprite.anims.currentAnim.frames.length,
      sprite.anims.currentAnim.frames[13].frame.name,
      create(this,32,32,"sprite","run").anims.currentAnim.frames[0].frame.name];
  }}});
</script>
"""


def godot(binary):
    (GAME / "project.godot").write_text('config_version=5\n[application]\nconfig/name="Export QA"\n')
    (GAME / "check.gd").write_text(GDSCRIPT)
    for args in (["--editor", "--import"], ["--script", "check.gd"]):
        subprocess.run([str(binary.resolve()), "--headless", *args], cwd=GAME, timeout=90, check=True)


def phaser():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.on("pageerror", lambda err: print(err))
        base = "http://studio.test/"
        routes = {
            "phaser.js": ROOT / "node_modules/phaser/dist/phaser.min.js",
            **{f"sprites/{p.name}": p for p in (GAME / "sprites").iterdir() if p.is_file()},
        }

        def serve(route):
            name = route.request.url.removeprefix(base)
            if not name:
                route.fulfill(content_type="text/html", body=HTML)
            elif name in routes:
                mime = {".js": "text/javascript", ".mjs": "text/javascript",
                        ".png": "image/png", ".json": "application/json"}
                route.fulfill(path=routes[name], content_type=mime.get(routes[name].suffix, "text/plain"))
            else:
                route.abort()

        page.route("**/*", serve)
        page.goto(base)
        page.wait_for_function("window.result !== undefined", timeout=10000)
        assert page.evaluate("window.result") == [96, 96, 14, "frame_1", "frame_4"]
        browser.close()
        print("Phaser passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", type=Path, required=True)
    godot(parser.parse_args().godot)
    phaser()
