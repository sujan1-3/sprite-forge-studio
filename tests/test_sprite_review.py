"""Contract checks for the portable project builder and its installed copy."""
import base64
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "tools" / "studio.py"


def run(folder, *args, script=CLI, success=True):
    result = subprocess.run([sys.executable, str(script), *map(str, args)], cwd=folder,
                            text=True, capture_output=True, timeout=45)
    assert result.returncode == (0 if success else 2), result.stderr
    return result


def test_directory_order_and_overwrite_protection(tmp_path):
    for i in (10, 1, 2):
        Image.new("RGBA", (2, 2), (i, 0, 0, 255)).save(tmp_path / f"pose{i}.png")
    dest = tmp_path / "project.json"
    run(tmp_path, ".", "--playback", "reverse", "--fps", 15, "-o", dest)
    raw = dest.read_bytes()
    project = json.loads(raw)
    assert project["loop"] == 2 and project["fps"] == 15
    colors = []
    for data in project["frames"]:
        with Image.open(BytesIO(base64.b64decode(data.split(",")[1]))) as frame:
            colors.append(frame.getpixel((0, 0))[0])
    assert colors == [1, 2, 10]
    run(tmp_path, ".", "-o", dest, success=False)
    assert dest.read_bytes() == raw


def test_rejects_invalid_projects(tmp_path):
    Image.new("RGBA", (8, 8)).save(tmp_path / "sheet.png")
    dest = tmp_path / "bad.html"
    for args in (["--grid", 3, 1], ["--fps", 0], ["--grid", 2, 2, "--clips", "run,run"],
                 ["--clips", "default"], ["--columns", 257]):
        run(tmp_path, "sheet.png", *args, "-o", dest, success=False)
        assert not dest.exists()


def test_skill_works_after_isolated_install(tmp_path):
    dest = tmp_path / "skills"
    run(tmp_path, "--apply", "--dest", dest, "--skills", "sprite-review",
        script=ROOT / "tools/install_skills.py")
    image = tmp_path / "sheet.png"
    Image.new("RGBA", (32, 32), "orange").save(image)
    installed = dest / "sprite-review/scripts/studio.py"
    page = tmp_path / "preview.html"
    run(tmp_path, image, "--grid", 2, 2, "--clips", "idle,run", "-o", page, script=installed)
    html = page.read_text(encoding="utf-8")
    marker = '<script id="embedded" type="application/json">'
    project = json.loads(html.split(marker, 1)[1].split("</script>", 1)[0])
    assert len(project["frames"]) == 4
    assert project["clips"] == "idle,run"
