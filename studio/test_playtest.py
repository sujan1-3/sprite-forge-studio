"""Drive the embedded game and finish the downloaded game with keyboard input."""
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent


def check(browser, folder):
    page = browser.new_page(viewport={"width": 1280, "height": 960})
    page.set_default_timeout(10000)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto((ROOT / "index.html").as_uri())
    page.locator("#tryGame").click()
    frame = page.frame_locator("#game")
    expect(frame.locator("#world")).to_have_attribute("data-pose", "idle")
    frame.locator("#jump").click()
    expect(frame.locator("#world")).to_have_attribute("data-pose", "jump")
    if "--capture" in sys.argv:
        page.screenshot(path=str(ROOT / "playtest.png"))
    with page.expect_download() as dl:
        page.locator("#saveGame").click()
    target = folder / "star-trail.html"
    dl.value.save_as(target)
    page.locator("#closeGame").click()
    expect(page.locator("#playtest")).not_to_be_visible()
    # Step time deterministically. Movement still comes exclusively from key events.
    page.add_init_script("window.requestAnimationFrame=fn=>{window.step=fn};window.now=0")
    page.goto(target.as_uri())
    page.wait_for_function("!!window.step", polling=50)

    def advance(n):
        return page.evaluate("""n=>{
            for(let i=0;i<n;i++)step(now+=1000/60);
            let {x,y,pose}=document.getElementById('world').dataset;
            return [+x,+y,pose]
        }""", n)

    def move(steps, jump):
        page.keyboard.down("ArrowRight")
        if jump:
            page.keyboard.press("Space")
        advance(steps)
        page.keyboard.up("ArrowRight")
        return advance(65)

    assert advance(1) == [16, 161, "idle"]
    for score, (steps, height) in enumerate([(13, 161), (21, 127), (37, 96), (39, 125), (26, 82)], 1):
        position = move(steps, score > 1)
        assert position[1] == height, (score, position)
        assert page.locator("#score").inner_text() == f"{score} / 5", (score, position)
    expect(page.locator("#finish")).to_be_visible()
    page.keyboard.press("r")
    assert advance(1) == [16, 161, "idle"]
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        for engine in (["chromium", "firefox", "webkit"] if "--all" in sys.argv else ["chromium"]):
            browser = getattr(pw, engine).launch()
            try:
                check(browser, Path(tmp))
                print(engine, "playtest passed")
            finally:
                browser.close()
