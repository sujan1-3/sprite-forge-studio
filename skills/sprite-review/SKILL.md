---
name: sprite-review
description: Turn an existing sprite sheet or PNG frame sequence into a portable offline Sprite Forge Studio HTML review or editable Studio JSON. Use for reviewing motion, frame drift, and playable sprite handoffs.
---

# Sprite Review

Substitute the absolute path of this skill folder for SKILL_DIR. Use Python 3.10+ with Pillow. The editor template travels with the script.

- For equal-cell sheets, use the generation manifest, known frame size or the user's grid. Verify divisibility. If ambiguous, open the intact sheet for manual slicing.
- For sequences, supply a directory of equal-size PNGs or explicit still image paths. The tool sorts names numerically. Exclude unrelated previews and contact sheets.
- Default to a new HTML file for interactive review. Use a .studio.json filename for an editable project. The script refuses to overwrite files.

    python "SKILL_DIR/scripts/studio.py" frames --fps 12 -o walk-review.html
    python "SKILL_DIR/scripts/studio.py" sheet.png --grid 8 3 --clips idle,run,jump --fps 10 -o hero-review.html

Use --clips when each output row represents a known animation. Use --columns to set row width for loose frames. Preserve playback direction unless requested otherwise.

Verify the reported frame count against the source. When a browser is available, open the page and check the title and dimensions to distinguish imported sprites from the built-in fox. Return the output path, frame count and timing. Playtest uses idle, run or walk, and jump clips. Save game exports the standalone scene. Export ZIP includes engine assets.
