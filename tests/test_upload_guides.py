"""Owner, 2026-12-31 / 2027-01-02: no release in the night (23:00-10:00 NL time)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLISHED_AT_NIGHT = {"short-owen-paints"}                                  # went out on 31 Dec 2026 at 02:00, before the rule


def test_no_night_release():
    guides = [*ROOT.glob("exports/library/*/UPLOAD_GUIDE.md"), *ROOT.glob("data/projects/*/exports/upload_package/UPLOAD_GUIDE.md")]
    assert guides
    for g in guides:
        if any(p in str(g) for p in PUBLISHED_AT_NIGHT):
            continue
        for line in g.read_text(encoding="utf-8").splitlines():
            if re.search(r"proposed|schedule", line, re.I):
                for h in re.findall(r"\b([01]\d|2[0-3]):[0-5]\d\b", line):
                    assert 10 <= int(h) < 23, f"{g}: {line}"
