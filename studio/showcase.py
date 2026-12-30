"""Regenerate the README from the real local editor and export the starter assets."""
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / ".tmp" / "release"
OUTPUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.goto((ROOT / "index.html").as_uri())
    page.screenshot(path=str(ROOT / "preview.png"), full_page=True)
    anim = []
    for cycle in range(3):
        if cycle == 1:
            page.locator('[aria-label="#ff8145"]').click()
            page.locator("#swap").click()
        if cycle == 2:
            page.locator("#flip").check()
            page.locator("#onion").check()
        for i in range(8):
            page.locator("#frames button").nth(i).click()
            page.evaluate("window.scrollTo(0,0)")
            capture = page.screenshot(clip={"x": 0, "y": 0, "width": 1280, "height": 850})
            anim.append(Image.open(io.BytesIO(capture)).convert("RGB"))
    anim[0].save(ROOT / "tour.gif", save_all=True, append_images=anim[1:], duration=150, loop=0)
    page.reload()
    for fmt, name in [(1, "ember-sheet.png"), (3, "ember.studio.json")]:
        page.locator("#format").select_option(index=fmt)
        with page.expect_download() as dl:
            page.locator("#save").click()
        dl.value.save_as(OUTPUT / name)
    with page.expect_download() as dl:
        page.locator("#pack").click()
    dl.value.save_as(OUTPUT / "ember-game-pack.zip")
    page.locator("#tryGame").click()
    with page.expect_download() as dl:
        page.locator("#saveGame").click()
    dl.value.save_as(OUTPUT / "star-trail.html")
    browser.close()
