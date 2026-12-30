"""Offline browser integration tests. Run with python studio/test_editor.py."""
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent


def exercise(browser, directory):
    page = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    errors = []
    requests = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda req: requests.append(req.url) if req.url.startswith("http") else None)
    page.goto((ROOT / "index.html").as_uri())
    page.set_default_timeout(5000)
    element = lambda name: page.locator("#" + name)
    click = lambda name: element(name).click()

    def export(button, filename):
        with page.expect_download() as event:
            click(button)
        dest = directory / filename
        event.value.save_as(dest)
        return dest

    expect(element("counter")).to_have_text("1 / 8")
    if "--capture" in sys.argv:
        page.screenshot(path=str(ROOT / "preview.png"), full_page=True)
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    click("next")
    expect(element("counter")).to_have_text("2 / 8")
    page.set_viewport_size({"width": 1280, "height": 900})
    click("dup")
    click("left")
    click("del")
    click("undo")
    expect(element("frames").locator("button")).to_have_count(9)
    click("redo")
    expect(element("frames").locator("button")).to_have_count(8)
    click("sample")
    element("cols").fill("7")
    click("slice")
    expect(element("msg")).to_contain_text("evenly")
    element("cols").fill("8")
    click("slice")
    element("loop").select_option(index=1)
    element("flip").check()
    element("onion").check()
    element("scale").select_option("2")
    element("layout").fill("4")
    element("layout").blur()
    element("clips").check()
    element("names").fill("idle, run")
    element("format").select_option(index=3)
    project = export("save", "test.json")
    click("sample")
    element("files").set_input_files(project)
    expect(element("flip")).to_be_checked()
    expect(element("layout")).to_have_value("4")
    with ZipFile(export("pack", "demo.zip")) as pack:
        assert pack.testzip() is None
        if "--engines" in sys.argv:
            pack.extractall(ROOT.parent / ".tmp" / "studio-qa" / "game")
        gif = Image.open(io.BytesIO(pack.read("preview.gif")))
        assert gif.n_frames == 14
        atlas = json.loads(pack.read("sprites/atlas.json"))
        sheet = Image.open(io.BytesIO(pack.read("sprites/sheet.png"))).convert("RGBA")
        anim = Image.open(io.BytesIO(pack.read("preview.png")))
        assert anim.n_frames == 14 and sheet.size == (384, 192)
        assert pack.read("sprites/default.tres").count(b"SubResource(") == 26
        assert atlas["animations"]["run"] == [f"frame_{i}" for i in [4, 5, 6, 7, 6, 5]]
        for frame, key in enumerate(atlas["animations"]["default"]):
            anim.seek(frame)
            gif.seek(frame)
            region = atlas["frames"][key]["frame"]
            x, y = region["x"], region["y"]
            crop = sheet.crop((x, y, x + 96, y + 96))
            assert crop.tobytes() == anim.convert("RGBA").tobytes()
            assert crop.tobytes() == gif.convert("RGBA").tobytes()
            assert abs(anim.info["duration"] - 125) < 1
        assert anim.getpixel((0, 0))[3] == 0

    src = directory / "tiny.png"
    img = Image.new("RGBA", (12, 4))
    img.putpixel((0, 0), (255, 0, 0, 255))
    img.putpixel((5, 2), (255, 0, 0, 255))
    img.save(src)
    element("files").set_input_files(src)
    expect(element("name")).to_have_text("tiny")
    element("cols").fill("3")
    click("slice")
    click("clean")
    expect(element("counter")).to_have_text("1 / 2")
    click("align")
    click("trim")
    expect(element("dims")).to_contain_text("1 × 1")
    click("swap")
    expect(element("msg")).to_contain_text("2 pixels")
    click("key")
    expect(element("report")).to_contain_text("2 blank")
    element("tool").select_option(index=1)
    click("screen")
    expect(element("report")).to_contain_text("1 blank")
    element("format").select_option(index=2)
    assert Image.open(export("save", "pixel.png")).getpixel((0, 0)) == (255, 153, 103, 255)
    # Exercise GIF palette fallback and LZW dictionary resets.
    noisy = directory / "noise.png"
    import random
    Image.frombytes("RGB", (160, 120), random.Random(27).randbytes(160 * 120 * 3)).save(noisy)
    element("files").set_input_files(noisy)
    expect(element("name")).to_have_text("noise")
    element("scale").select_option("1")
    element("format").select_option(index=4)
    result = Image.open(export("save", "noise.gif")).convert("RGB")
    assert result.tobytes() == Image.open(noisy).point(lambda n: round(n / 51) * 51).tobytes()
    review = directory / "review.html"
    title = "</script><script>throw Error(1)</script>"
    subprocess.run([sys.executable, str(ROOT.parent / "tools" / "studio.py"), str(src),
                    "--grid", "3", "1", "--title", title, "-o", str(review)], check=True)
    page.goto(review.as_uri())
    expect(element("name")).to_have_text(title)
    expect(element("counter")).to_have_text("1 / 3")
    assert not errors and not requests, (errors, requests)


if __name__ == "__main__":
    with sync_playwright() as p, tempfile.TemporaryDirectory() as folder:
        for engine in (["chromium", "firefox", "webkit"] if "--all" in sys.argv else ["chromium"]):
            browser = getattr(p, engine).launch()
            try:
                work = Path(folder) / engine
                work.mkdir()
                exercise(browser, work)
                print(engine, "passed")
            finally:
                browser.close()
