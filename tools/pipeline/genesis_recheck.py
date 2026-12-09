"""Scriba's Genesis gloss recheck (de2aac9): automatic-gloss fixes and sense splits, applied by form and by token."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).parent / "data"
FIXES = DATA / "genesis_auto_gloss_fixes.json"
CONFIRMED = DATA / "genesis_auto_gloss_confirmed.json"
SOURCE = "curated Biblical Latin (Genesis POC); reviewed"
NOTE = "Corrected per review; Gloss ≠ verse translation."
PROBABLE_NOTE = "Probable sense."


def rows() -> list[dict]:
    return json.loads(FIXES.read_text(encoding="utf-8"))


def confirmed() -> list[dict]:
    return json.loads(CONFIRMED.read_text(encoding="utf-8"))


def form_of(row: dict) -> str:
    return row["surface"].split("|")[0].lower()


def occurrence_refs(verses: list[dict]) -> dict[tuple[str, int], str]:
    """(verse id, word index) -> Scriba ref: 'c.v', or 'c.v#n' for the nth occurrence of that form in the verse."""
    refs = {}
    for verse in verses:
        counts = Counter(w["lemmaId"] for w in verse["words"])
        seen: Counter = Counter()
        base = f"{verse['chapter']}.{verse['verse']}"
        for i, word in enumerate(verse["words"]):
            key = word["lemmaId"]
            seen[key] += 1
            refs[(verse["id"], i)] = base if counts[key] == 1 else f"{base}#{seen[key]}"
    return refs


def gloss_entry(row: dict) -> dict:
    primary = row["proposedPrimary"]
    senses = primary.split(" / ")
    detail = row["lemma"] + (f"; {row['parse']}" if row["parse"] else "")
    return {
        "id": row["glossKey"],
        "primary": primary,
        "senses": senses,
        "source": SOURCE,
        "definition": detail,
        "note": PROBABLE_NOTE if row["confidence"] == "probable" else NOTE,
    }


def plan(fix_rows: list[dict]) -> tuple[dict[str, str], dict[tuple[str, str], str], dict[str, dict]]:
    """Form fixes apply to every Genesis token of the form; split rows apply to the Genesis refs they list."""
    form_fix: dict[str, str] = {}
    token_fix: dict[tuple[str, str], str] = {}
    entries: dict[str, dict] = {}
    for row in fix_rows:
        assert row["glossKey"] not in entries or entries[row["glossKey"]] == gloss_entry(row), row["glossKey"]
        entries[row["glossKey"]] = gloss_entry(row)
        if row["section"] == "gen_sense_split":
            for ref in row["allRefs"].split():
                if not ref.startswith("Exo."):
                    key = (form_of(row), ref)
                    assert token_fix.get(key, row["glossKey"]) == row["glossKey"], f"two senses for {key}"
                    token_fix[key] = row["glossKey"]
        else:
            form_fix[row["glossKey"].split(":", 1)[1]] = row["glossKey"]
    return form_fix, token_fix, entries


def expected_gloss(form_fix, token_fix, key: str, ref: str) -> str | None:
    return token_fix.get((key, ref)) or form_fix.get(key)


def apply(verses: list[dict], gloss_ids: dict[str, dict]) -> None:
    form_fix, token_fix, entries = plan(rows())

    refs = occurrence_refs(verses)
    used = set()
    replaced = set()
    for verse in verses:
        for i, word in enumerate(verse["words"]):
            key = word["lemmaId"]
            gid = expected_gloss(form_fix, token_fix, key, refs[(verse["id"], i)])
            if gid:
                replaced.add(word["glossId"])
                word["glossId"] = gid
                used.add(gid)
    still_used = {w["glossId"] for v in verses for w in v["words"]}
    for gid in replaced - still_used:
        del gloss_ids[gid]
    for gid in sorted(used):
        entry = entries[gid]
        existing = gloss_ids.get(gid)
        if existing is None:
            gloss_ids[gid] = entry
        elif existing["primary"] != entry["primary"]:
            existing.update(entry)
