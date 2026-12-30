"""Package local release assets after running showcase.py. No network access."""
import hashlib
import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / ".tmp" / "release"
SKILL = ROOT / "skills" / "sprite-review"
EDITOR = ROOT / "studio" / "index.html"


def package():
    files = ["ember-game-pack.zip", "ember-sheet.png", "ember.studio.json", "star-trail.html"]
    if not all((RELEASE / name).is_file() for name in files):
        raise SystemExit("Run python studio/showcase.py to export the samples first")
    if EDITOR.read_text(encoding="utf-8") != (SKILL / "assets/index.html").read_text(encoding="utf-8"):
        raise SystemExit("Sync the bundled editor before publishing")
    shutil.copyfile(EDITOR, RELEASE / "sprite-forge-studio.html")
    with ZipFile(RELEASE / "sprite-review.zip", "w", ZIP_DEFLATED) as archive:
        for name in ["SKILL.md", "agents/openai.yaml", "scripts/studio.py", "assets/index.html"]:
            archive.write(SKILL / name, "sprite-review/" + name)
        archive.write(ROOT / "LICENSE", "sprite-review/LICENSE")
    files.extend(["sprite-review.zip", "sprite-forge-studio.html"])
    with (RELEASE / "SHA256SUMS.txt").open("w", encoding="ascii", newline="\n") as sums:
        for name in sorted(files):
            digest = hashlib.sha256((RELEASE / name).read_bytes()).hexdigest()
            sums.write(f"{digest}  {name}\n")
    print(RELEASE)


if __name__ == "__main__":
    package()
