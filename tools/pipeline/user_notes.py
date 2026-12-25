"""Turns developer-written gloss notes into learner-facing text; the app shows `note` to users."""
from __future__ import annotations

import re

CURATED_NOTE = "Curated for Biblical Latin; Gloss ≠ verse translation."
GENERIC_NOTE = "Gloss ≠ verse translation."
HEBREW_CHECK_SOURCE = "curated Biblical Latin (Exodus); Hebrew check"
AGENT_NAMES = re.compile(
    r"(?i)\b(?:sofer|scriba|mahomes|andy|critic|argus|grammateus|producer|profiler|sleuth|scenery|narrative|"
    r"designer|systems|eggbot|balance and qa|james|kelly|pending[\s_-]+(?:james|review))\b|(?-i:\bTerrain\b)"
)
DRAFT_OR_AGENT_WORDS = re.compile(r"(?i)\b(scriba|sofer|grammateus|sleuth|draft|todo|fixme|redraft)\b")
PROCESS_WORDING = re.compile(
    r"(?i)\bflags?\s+\d|and sweep\b|do not force|marked the line|companion row|\bwave-?\s?\d|curated:"
)
LEARNER_WORDING: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\s*Wave-\d+ stub; no change from flag \d+\."), ""),
    (re.compile(r"\s*\((?:see )?(?:Sofer )?flag \d+(?: and sweep)?\)"), ""),
    (re.compile(r"\s*\(; flag \d+\)"), ""),
    (re.compile(r";\s+flag \d+\."), "."),
    (re.compile(r"\s+flag \d+\.(?=\s|$)"), ""),
    (re.compile(r"Sofer marked the line uncertain"), "the Hebrew line is uncertain"),
    (re.compile(r"\s*Do not force\.(?=\s|$)"), ""),
    (re.compile(r"\(Sofer: uncertain\)"), "(uncertain)"),
    (re.compile(r"^Latin gloss kept: (.)"), lambda m: m.group(1).upper()),
    (re.compile(r"\( by position\)"), "(by position)"),
    (re.compile(r"\(Sofer: inferred, low\)"), "(inferred, low)"),
    (
        re.compile(
            r'No note suggested by Sofer\. Companion row so that 23:7 does not inherit the 20:13 change '
            r'\(the Hebrew there is (tahareg, harag, generic "kill")\)\.'
        ),
        r"The Hebrew here is \1.",
    ),
)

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


def learner_note(note: str) -> str:
    for pattern, replacement in LEARNER_WORDING:
        note = pattern.sub(replacement, note)
    return note


AGENT_EXEMPT_FIELDS = {
    ("curated:scribe_2sam", "definition"): "scriba; noun m. nom. sg.",
    ("curated:scribae_3kgs", "definition"): "scriba; noun m. nom. pl.",
    ("curated:scriba_4kgs", "id"): "curated:scriba_4kgs",
    ("curated:scriba_4kgs", "definition"): "scriba; noun m. nom. sg.",
    ("curated:scribam_4kgs", "definition"): "scriba; noun m. acc. sg.",
    ("curated:scribae_4kgs", "definition"): "scriba; noun m. dat. sg.",
    ("curated:scriba_1chr", "id"): "curated:scriba_1chr",
    ("curated:scriba_1chr", "definition"): "scriba; noun m. nom. sg.",
    ("curated:scribarum_1chr", "definition"): "scriba; noun m. gen. pl.",
    ("curated:scribae_gen_2chr", "definition"): "scriba; noun m. gen. sg.",
    ("curated:scribae_ezra", "definition"): "scriba; noun m. dat. sg.",
    ("curated:scribaeque_neh", "definition"): "scriba; noun m. gen. sg. + -que",
    ("curated:scribis_esth", "definition"): "scriba; noun m. abl. pl.",
    ("curated:scribae_ps", "definition"): "scriba; noun m. gen. sg.",
    ("curated:scribas_1macc", "definition"): "scriba; noun m. acc. pl.",
    ("curated:scribae_c23v14_matt", "definition"): "scriba; noun m. voc. pl.",
    ("curated:jacobus_matt", "primary"): "James",
    ("curated:jacobi_matt", "primary"): "of James",
    ("curated:jacobum_matt", "primary"): "James",
    ("curated:jacobo_mark", "primary"): "James",
    ("curated:scribae_c8v3_john", "definition"): "scriba; noun m. nom. pl.",
    ('curated:deum_c3v9_jas', 'note'): "Greek check: Greek James 3:9 in SBLGNT reads ἐν αὐτῇ εὐλογοῦμεν τὸν κύριον καὶ πατέρα ('with it we bless the Lord and Father'). Latin has 'In ipsa benedicimus Deum et Patrem' ('with it we bless God and the Father'), reflecting the reading θεόν ('God') found in many Greek manuscripts.",
    ('curated:deus_c1v12_jas', 'note'): "Greek check: Greek James 1:12 in SBLGNT reads ὃν ἐπηγγείλατο τοῖς ἀγαπῶσιν αὐτόν ('which he promised to those who love him'), with no expressed subject. Latin has 'quam repromisit Deus diligentibus se', adding 'Deus'. Latin-only wording (no Greek counterpart in this verse).",
    ('curated:deus_c2v5_jas', 'note'): "Greek check: Greek James 2:5 in SBLGNT reads ἧς ἐπηγγείλατο τοῖς ἀγαπῶσιν αὐτόν ('which he promised to those who love him'), with no expressed subject; the earlier 'Deus elegit' in the same verse does match ὁ θεός. Latin has 'quod repromisit Deus diligentibus se', adding a second 'Deus'. Latin-only wording (no Greek counterpart in this verse).",
    ('curated:diabolica_c3v15_jas', 'note'): "Greek check: Greek James 3:15 ends ἀλλὰ ἐπίγειος, ψυχική, δαιμονιώδης ('but earthly, unspiritual, demonic'). δαιμονιώδης means 'demonic, devilish'; Latin diabolica ('devilish') renders it with an adjective formed from diabolus.",
    ('curated:fidem_c2v14_jas', 'note'): 'Catholic scholarship (Ignatius Catholic Study Bible and Douay-Rheims): St. James distinguishes living faith formed by charity from dead intellectual assent without works, harmonizing with St. Paul (Gal 5:6).',
    ('curated:fides_c2v20_jas', 'note'): "Greek check: Greek James 2:20 in SBLGNT reads ἡ πίστις χωρὶς τῶν ἔργων ἀργή ἐστιν ('faith without works is idle, useless'). Latin has 'fides sine operibus mortua est' ('faith without works is dead'), reflecting the reading νεκρά ('dead') found in many Greek manuscripts; 2:17 and 2:26 have νεκρά in SBLGNT as well.",
    ('curated:jacobus_c1v1_jas', 'primary'): 'James',
    ('curated:jacobus_c1v1_jas', 'note'): 'Catholic scholarship (Ignatius Catholic Study Bible and Haydock): traditionally St. James the Less, bishop of Jerusalem and kinsman of the Lord (Gal 1:19), addressing Jewish Christians scattered among the nations.',
    ('curated:judas_c1v1_jude', 'note'): 'Catholic scholarship (Ignatius Catholic Study Bible and Douay-Rheims): St. Jude Thaddaeus, brother of St. James the Less and kinsman of the Lord, writes to defend apostolic orthodoxy against libertine false teachers.',
    ('curated:judicans_c3v17_jas', 'note'): "Greek check: Greek James 3:17 describes the wisdom from above as ἀδιάκριτος, ἀνυπόκριτος. ἀδιάκριτος can mean 'impartial, without discrimination' or 'unwavering, without doubting'; Latin 'non judicans' reflects the first sense.",
    ('curated:judicatis_c2v4_jas', 'note'): "Greek check: Greek James 2:4 reads οὐ διεκρίθητε ἐν ἑαυτοῖς. διακρίνω here means 'to make a distinction, discriminate' (it can also mean 'to doubt', as at 1:6); Latin judicatis ('you judge') expresses the judging involved in such partiality.",
    ('curated:liberare_c4v12_jas', 'note'): "Greek check: Greek James 4:12 reads ὁ δυνάμενος σῶσαι καὶ ἀπολέσαι ('who is able to save and to destroy'). σῴζω means 'to save'; Latin liberare ('to set free, deliver') gives a related sense, and the Latin puts the two verbs in the reverse order ('perdere et liberare').",
    ('curated:misericordia_c2v13_jas', 'note'): "Greek check: Greek James 2:13 reads ἡ γὰρ κρίσις ἀνέλεος τῷ μὴ ποιήσαντι ἔλεος ('for judgment is merciless to the one who has shown no mercy'). ἀνέλεος is a single adjective meaning 'merciless, without mercy'; Latin expresses it as 'sine misericordia' ('without mercy').",
    ('curated:nuntios_c2v25_jas', 'note'): "Greek check: Greek James 2:25 reads ὑποδεξαμένη τοὺς ἀγγέλους ('having received the messengers'). ἄγγελος means 'messenger' here, as in the story of Rahab; Latin nuntios ('messengers') gives that sense.",
    ('curated:salutem_c1v1_jas', 'note'): "Greek check: Greek James 1:1 ends with χαίρειν ('greetings', literally 'to rejoice'), the usual opening greeting of a Greek letter. Latin has 'salutem' ('greeting, health'), the usual opening of a Latin letter. Both are epistolary greeting formulas.",
    ('curated:salvemini_c5v16_jas', 'note'): "Greek check: Greek James 5:16 reads εὔχεσθε ὑπὲρ ἀλλήλων ὅπως ἰαθῆτε ('pray for one another, so that you may be healed'). ἰάομαι means 'to heal'; Latin 'ut salvemini' ('that you may be saved') uses salvo, which can include healing and deliverance.",
    ('curated:spiritus_c4v5_jas', 'note'): "Greek check: Greek James 4:5 reads πρὸς φθόνον ἐπιποθεῖ τὸ πνεῦμα ὃ κατῴκισεν ἐν ἡμῖν ('the spirit which he made to dwell in us longs jealously', or 'does the spirit . long enviously?'). Latin has 'Ad invidiam concupiscit spiritus qui habitat in vobis' ('the spirit that dwells in you covets unto envy'). SBLGNT has κατῴκισεν ('caused to dwell') and ἡμῖν ('us'); Latin habitat ('dwells') and vobis ('you') reflect the readings κατῴκησεν and ὑμῖν found in many Greek manuscripts. The subject and sense of the clause are disputed.",
}

JAMES_BOOK_SOURCES = frozenset({
    "curated Biblical Latin (James); reviewed",
    "curated Biblical Latin (James); Greek check",
})


def agent_text_in(gloss: dict) -> list[str]:
    gid = gloss.get("id") or ""
    learner_text = []
    if gid and ((gid, "id") not in AGENT_EXEMPT_FIELDS or gid != AGENT_EXEMPT_FIELDS[(gid, "id")]):
        learner_text.append(re.sub(r"[:_]", " ", gid))
    learner_text += [
        gloss.get(field)
        for field in ("primary", "definition", "note", "source")
        if not (field == "source" and gloss.get("source") in JAMES_BOOK_SOURCES)
        and ((gid, field) not in AGENT_EXEMPT_FIELDS or gloss.get(field) != AGENT_EXEMPT_FIELDS[(gid, field)])
    ] + [s for s in gloss.get("senses", []) if (gid, "primary") not in AGENT_EXEMPT_FIELDS or s != AGENT_EXEMPT_FIELDS[(gid, "primary")]]
    named = [t for t in learner_text if t and AGENT_NAMES.search(t)]
    process = [t for t in learner_text if t and PROCESS_WORDING.search(t)]
    return named + process


def sanitize(glosses: dict[str, dict], reviewed: dict[str, str] | None = None) -> None:
    reviewed = reviewed or {}
    for gid, gloss in glosses.items():
        if gid in reviewed:
            gloss["note"] = reviewed[gid]
        elif gloss.get("note"):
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
