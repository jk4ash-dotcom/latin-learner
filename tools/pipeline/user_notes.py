"""Turns developer-written gloss notes into learner-facing text; the app shows `note` to users."""
from __future__ import annotations

import re

CURATED_NOTE = "Curated for Biblical Latin; Gloss ≠ verse translation."
GENERIC_NOTE = "Gloss ≠ verse translation."
SOFER_SOURCE = "curated Biblical Latin (Exodus); Hebrew check by Sofer"

SPLIT_BEFORE = r"never|not|unshippable|fill stub|prefer|kill|mirror|covers|align with|keep etym|default surface"
DEV_SEGMENT = re.compile(
    rf"(?i)\b(?:{SPLIT_BEFORE}|dictline|pos-preferred|ship_block|wave ?\d+|v0\.1\.\d+|whitaker|sole primary|"
    r"verse-context|stays?|over bare|unless surface|etym)\b|curated:|\bw:\w"
)
INLINE_FILLER = re.compile(r"(?i)\b(?:high-freq|biblical)\s+")
ABBREVIATIONS = re.compile(r"(?i)\b(acc|dat|abl|gen|nom|voc|pl|sg|pres|fut|perf|imperf|subj|ptc|ppl|part|incl|etc|inf|impv|sing|adj|f|m|n|etym)\.")
REF = r"\d+(?:\.\d+)*(?:[–-]\d+)?\+?"
VERSE_REF = re.compile(rf"(?:\bGen\.?\s?{REF}(?:/{REF})*|(?<![\w.])/?\s?\d+\.\d+(?:[–-]\d+)?\+?|(?<![\w])/\s?\d+(?![\w.]))")
EMPTY_PAREN = re.compile(r"\s*\((?:[\s,/]|e\.g\.|etc\.)*\)")
SEPARATOR = re.compile(rf"(\s+—\s+|;\s+|(?<=\.)\s+|\s+(?=(?i:{SPLIT_BEFORE})\b))")
DOT = "\x00"
POS_WORDS = {"N": "noun", "V": "verb", "ADJ": "adjective"}
POS_TAG = re.compile(r"(\()?\b(N|V|ADJ)\b(\))?")


def _protect(text: str) -> str:
    return ABBREVIATIONS.sub(lambda m: m.group(0)[:-1] + DOT, text)


def _drop_dev_parens(text: str) -> str:
    return re.sub(r"\s*\([^()]*\)", lambda m: "" if DEV_SEGMENT.search(m.group(0)) else m.group(0), text)


def clean_clauses(note: str) -> str:
    text = VERSE_REF.sub("", note)
    text = INLINE_FILLER.sub("", text)
    text = _protect(text)
    text = EMPTY_PAREN.sub("", text)
    text = _drop_dev_parens(text)
    parts = SEPARATOR.split(text)
    out = ""
    for i in range(0, len(parts), 2):
        clause = parts[i].strip().strip("—;,/ ").rstrip(".")
        if not clause or clause.lower() == "biblical" or DEV_SEGMENT.search(clause):
            continue
        separator = parts[i - 1] if i else ""
        out += (" — " if "—" in separator else "; " if ";" in separator else ". ") * bool(out) + clause
    out = re.sub(r"\s+", " ", out).replace(DOT, ".").strip()
    out = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", out))
    out = POS_TAG.sub(lambda m: f"({POS_WORDS[m.group(2)]})", out)
    return out + "." if out and not out.endswith((".", "!", "?")) else out


def user_note(gloss_id: str, note: str | None) -> str | None:
    if not note:
        return note
    if gloss_id in NOTE_OVERRIDES:
        return NOTE_OVERRIDES[gloss_id]
    if note.startswith("POS-preferred"):
        return GENERIC_NOTE
    if note.startswith("Curated for Biblical Latin; Gloss"):
        return CURATED_NOTE
    text = clean_clauses(note)
    if len(re.sub(r"[^A-Za-zĀ-ſ]", "", text)) < 3:
        return CURATED_NOTE if gloss_id.startswith("curated:") else GENERIC_NOTE
    return text


def sanitize(glosses: dict[str, dict]) -> None:
    for gid, gloss in glosses.items():
        if gloss.get("note") and gloss.get("source") != SOFER_SOURCE:
            gloss["note"] = user_note(gid, gloss["note"])


NOTE_OVERRIDES: dict[str, str] = {
    "curated:facies": "Noun faciēs, face.",
    "curated:facies_make": "Here faciēs is the future of faciō: 'you will make / do'. Elsewhere faciēs means 'face'.",
    "curated:faciem": "faciēs, acc. sg.",
    "curated:os_bone": "os, ossis: bone. (Elsewhere ōs, ōris: mouth.)",
    "curated:domus": "Noun domus, house.",
    "curated:domi": "domus, locative: at home.",
    "curated:dii": "deus, nom. pl.: gods.",
    "curated:da": "dō, 2 sg. imperative.",
    "curated:virago": "Vulgate wordplay: virago from vir (de viro sumpta est).",
    "curated:deus": "Noun Deus.",
    "curated:ne": "ne — lest / do not (ne comedas).",
    "curated:meis": "meus-family, dat./abl. pl. (ossibus meis).",
    "curated:adam": "Adam — proper name.",
    "curated:anima": "Noun anima — living soul.",
    "curated:genus": "Noun genus — kind/race/stock (juxta genus suum: after its kind).",
    "curated:suo": "Possessive suus, m./n. dat./abl.",
    "curated:uni": "ūnus, dat. sg.: one.",
    "curated:pro_inplace": "pro (+ abl.) — in place of (pro ea).",
    "curated:cui": "Relative/interrogative quī, dat. sg.",
    "curated:nomen": "Noun nomen — name.",
    "curated:peccatum": "Noun peccatum — sin.",
    "curated:quare": "quare — why.",
    "curated:his": "hic, dat./abl. pl. (not English 'his').",
}
