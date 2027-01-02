"""Finish the video drawn by stories/single_life_v11_film.py: subtitles, metadata and final QC (the steps produce() runs after rendering).

Run: python3 -B stories/single_life_finish.py FILM.mp4
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.llm import extract_json  # noqa: E402
from workflow import production_pipeline as PP  # noqa: E402

p = PP.Project("people-who-prefer-being-single")
m = PP.read_json(p.dir / "audio" / "manifest.json")
cues = PP.build_cues([PP.Word(**w) for w in m["words"]])
print("subtitle issues:", PP.validate_cues(cues, m["duration"]))
PP.write_subtitles(cues, p.dir / "subtitles")
(p.dir / "metadata").mkdir(exist_ok=True)
meta, issues = PP.write_metadata(extract_json((p.dir / "responses" / "metadata.json").read_text(encoding="utf-8")), m, PP.load_script(p.approved_script()), p.dir / "metadata")
print("metadata:", issues)
shutil.copy(p.dir / "thumbnails/ai/relief_slump_thumb_v2.png", p.dir / "thumbnails/thumbnail_MAIN.png")
shutil.copy(p.dir / "thumbnails/ai/metaphor_thumb_v2.png", p.dir / "thumbnails/thumbnail_TEST.png")
out = p.dir / "exports" / f"{p.id}_final_16x9.mp4"
out.parent.mkdir(exist_ok=True)
shutil.copy(sys.argv[1], out)
r = PP.run_final_qc(p.dir, out, "16:9", final=True)
p.checkpoint("FINAL_QC", r["result"], video=str(out))
print(r["result"])
for c in r.get("checks", []):
    print(c)
