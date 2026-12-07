"""Strips developer-only text from gloss notes before they ship; the app shows `note` to users."""
from __future__ import annotations

import re

CURATED_NOTE = "Curated for Biblical Latin; Gloss ≠ verse translation."
GENERIC_NOTE = "Gloss ≠ verse translation."

DEV_MARKER = re.compile(r"\b(?:NEVER|NOT|Unshippable|Fill stub|Prefer|DICTLINE|POS-preferred|Kill|override|SHIP_BLOCK|Wave ?\d+|v0\.1\.\d+)\b")
VERSE_REF = re.compile(r"\s*(?:Verse-context\s+)?\bGen\.?\s?\d[\d.+–-]*\+?")


def user_note(gloss_id: str, note: str | None) -> str | None:
    if not note:
        return note
    sentences = re.split(r"(?<=\.)\s+", note)
    kept = [s for s in sentences if not DEV_MARKER.search(s)]
    text = VERSE_REF.sub("", " ".join(kept))
    text = re.sub(r"\s+", " ", text).strip().strip("—").strip()
    if len(text.strip(" .—")) < 4:
        return CURATED_NOTE if gloss_id.startswith("curated:") else GENERIC_NOTE
    return text if text.endswith((".", ")", "!", "?")) else text + "."


def sanitize(glosses: dict[str, dict]) -> None:
    for gid, gloss in glosses.items():
        if gloss.get("note"):
            gloss["note"] = user_note(gid, gloss["note"])
