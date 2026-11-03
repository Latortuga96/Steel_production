"""Check notes against their canonical source and optional previous slide bodies."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--previous-source", type=Path)
args = parser.parse_args()
source = json.loads((HERE / "speaker_notes.json").read_text(encoding="utf-8"))
qmd = (HERE / "slides.qmd").read_text(encoding="utf-8")
blocks = re.split(r"(?m)^## ", qmd)[1:]
notes = (HERE / "presenter_notes.md").read_text(encoding="utf-8")
oral = (HERE / "ORAL_SCRIPT.md").read_text(encoding="utf-8")
assert len(blocks) == 58
assert len(source["main"]) == 17 and len(source["appendix"]) == 41
assert notes == (HERE / "notes_presentateur.md").read_text(encoding="utf-8")
assert len(re.findall(r"(?m)^## \d+\. ", notes)) == 58
assert len(re.findall(r"(?m)^## \d+\. ", oral)) == 17
seen, elapsed = set(), 0
for index, block in enumerate(blocks, 1):
    embedded = block.split("::: {.notes}\n", 1)[1].rsplit("\n:::", 1)[0]
    assert embedded in notes, index
    assert not re.search(r"\bevidence\b", embedded, flags=re.I), index
    if index <= 17:
        entry = source["main"][index-1]
        assert entry["slide"] == index
        for key in ("say", "point_to", "if_asked"):
            assert entry[key] in embedded, (index, key)
        assert entry["say"] in oral and entry["point_to"] in oral
        if entry["transition"]:
            assert entry["transition"] in embedded and entry["transition"] in oral
        end = elapsed + entry["seconds"]
        stamp = f"{elapsed//60}:{elapsed%60:02d}–{end//60}:{end%60:02d}"
        assert stamp in embedded and stamp in oral, index
        elapsed = end
    else:
        anchor = re.search(r"#([\w-]+)", block.splitlines()[0]).group(1)
        seen.add(anchor)
        assert source["appendix"][anchor]["answer"] in embedded, anchor
assert seen == set(source["appendix"])
assert elapsed == 1135
changed = None
if args.previous_source:
    previous = re.split(r"(?m)^## ", args.previous_source.read_text(encoding="utf-8"))[1:]
    assert len(previous) == len(blocks)
    changed = [i for i, (old, new) in enumerate(zip(previous, blocks), 1)
               if old.split("::: {.notes}", 1)[0].strip() != new.split("::: {.notes}", 1)[0].strip()]
    assert changed == [13, 14], changed

generated = [HERE / name for name in ("slides.qmd", "presenter_notes.md", "notes_presentateur.md", "ORAL_SCRIPT.md", "review/speaker_notes_audit.json")]
before = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in generated}
subprocess.run([sys.executable, str(HERE / "scripts/assemble_final_deck.py")], check=True)
after = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in generated}
assert before == after, "Regeneration changed a generated artifact"
print(json.dumps({"status": "passed", "notes_checked": 58, "main_speeches": 17, "appendix_answers": 41, "suggested_seconds": elapsed, "timing_measured": False, "deterministic_regeneration": True, "visible_slide_bodies_changed": changed}, indent=2))
