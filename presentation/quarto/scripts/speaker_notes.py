"""Generate embedded notes and the rehearsal script from one reviewed source."""

import json
import re


def clock(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


def apply_speaker_notes(pages, here):
    source = json.loads((here / "speaker_notes.json").read_text(encoding="utf-8"))
    assert len(source["main"]) == 17
    assert len(pages) == 58
    updated, notes, oral, schedule = [], [], [], []
    elapsed = 0
    used = set()
    for index, page in enumerate(pages, 1):
        heading = page.splitlines()[0]
        title = re.sub(r"\s*\{[^}]*\}\s*$", "", heading[3:]).strip()
        title = title or ("Opening" if index == 1 else "Discussion")
        if index <= 17:
            entry = source["main"][index - 1]
            assert entry["slide"] == index and entry["seconds"] > 0
            for field in ("say", "point_to", "if_asked"):
                assert entry[field].strip(), (index, field)
            end = elapsed + entry["seconds"]
            timing = f"{clock(elapsed)}–{clock(end)} ({entry['seconds']} s)"
            body = f"**Suggested time: {timing}.**\n\n**Say**\n\n{entry['say']}\n\n**Point to**\n\n{entry['point_to']}\n\n**If asked — outside the main schedule**\n\n{entry['if_asked']}"
            if entry["transition"]:
                body += f"\n\n**Transition**\n\n{entry['transition']}"
            oral.append(f"## {index}. {title}\n\n*{timing}. Visual cue: {entry['point_to']}*\n\n{entry['say']}" + (f"\n\n{entry['transition']}" if entry["transition"] else ""))
            words = len(re.findall(r"\S+", entry["say"] + " " + entry["transition"]))
            schedule.append({"slide": index, "title": title, "seconds": entry["seconds"], "words": words, "words_per_minute": round(words * 60 / entry["seconds"], 1)})
            elapsed = end
        else:
            anchor = re.search(r"#([\w-]+)", heading).group(1)
            assert anchor not in used
            used.add(anchor)
            answer = source["appendix"][anchor]["answer"]
            assert answer.strip()
            body = f"**Answer — for questions only**\n\n{answer}"
        assert page.count("::: {.notes}") == 1
        prefix = page.split("::: {.notes}", 1)[0]
        updated.append(prefix + "::: {.notes}\n" + body + "\n:::\n")
        notes.append(f"## {index}. {title}\n\n{body}")
    assert used == set(source["appendix"])
    intro = f"Suggested main-talk allocation: **{clock(elapsed)}** for 17 slides. This is a rehearsal plan, not a measured delivery time. It includes pointing and pauses; optional answers and appendix discussion are outside this allocation. Edit `speaker_notes.json`, then run `scripts/assemble_final_deck.py` to regenerate all note files.\n\n"
    markdown = "# Presenter notes\n\n" + intro + "\n\n".join(notes) + "\n"
    for name in ("presenter_notes.md", "notes_presentateur.md"):
        (here / name).write_text(markdown, encoding="utf-8")
    short = "\n\n".join(f"### {item['question']}\n\n{item['answer']}" for item in source["short_answers"])
    (here / "ORAL_SCRIPT.md").write_text("# Rehearsal script\n\n" + intro + "Technical follow-ups: [Defense guide](DEFENSE_GUIDE.md). Full slide-by-slide backups: [Presenter notes](presenter_notes.md).\n\n" + "\n\n".join(oral) + "\n\n## Short answers\n\n" + short + "\n", encoding="utf-8")
    (here / "review/speaker_notes_audit.json").write_text(json.dumps({"main_slides": 17, "appendix_answers": len(used), "suggested_seconds": elapsed, "timing_measured": False, "schedule": schedule}, indent=2) + "\n", encoding="utf-8")
    return updated
