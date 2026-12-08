"""Scriba review v0.1.19 gloss overrides for build_genesis_pack.py.

Round 1: section 1d HIGH fixes and the 89 Gen 1-3 stubs. Round 2: amends A2-A6/A8, the 29 names,
the 554 Wave B keys (next_batch) and the 366 single-token keys (waveC).
"""
from __future__ import annotations

import json
from pathlib import Path

SOURCE = "curated Biblical Latin (Genesis POC); reviewed"
NOTE = "Gloss ≠ verse translation."
NAME_DEFINITION = "proper name"
PROBABLE_NOTE = "Probable sense."
SATA_NOTE = "(satum = seah); Gloss ≠ verse translation."
DATA = Path(__file__).parent / "data"
STUB_PROPOSALS = DATA / "scriba_gen1_3_stub_proposals_v0119.json"
NEXT_BATCH = DATA / "scriba_round2_next_batch_v0119.json"
WAVE_C = DATA / "scriba_round2_waveC_v0119.json"
FINAL_STUBS = DATA / "scriba_round4_final_stubs_v0119.json"
EXODUS_WAVE1 = DATA / "scriba_exodus_wave1_proposals.json"
EXODUS_WAVE1_ROWS = 757
EXODUS_FORM_FIX_MARK = "Genesis gloss also wrong"

# (surface keys, primary). Surface keys are lemma_key() folds: lower-case, ae/oe expanded.
WORDS: list[tuple[tuple[str, ...], str]] = [
    (("filia", "filiam", "filiae", "filias", "filiarum"), "daughter(s)"),
    (("puella", "puellam"), "girl / maiden"),
    (("concubina", "concubinarum"), "concubine"),
    (("arca", "arcam", "arcae"), "ark (chest)"),
    (("anni",), "of the year / years"),
    (("quos",), "whom / which (m. acc. pl.)"),
    (("quas",), "which (f. acc. pl.)"),
    (("quorum", "quarum"), "of whom / of which"),
    (("isti",), "these / those"),
    (("isto",), "that (abl.)"),
    (("hac",), "this (f. abl.)"),
    (("hi",), "these"),
    (("id",), "it / that"),
    (("nomine",), "by name / named"),
    (("dux",), "chief / leader"),
    (("ducum",), "of chiefs"),
    (("gratiam",), "favor / grace"),
    (("primogenitus",), "first-born"),
    (("domina", "dominam", "dominae"), "mistress"),
    (("minimus", "minimum", "minimo"), "youngest / least"),
    (("aves",), "birds"),
    (("benedic",), "bless"),
    (("benedicet",), "will bless"),
    (("benedicetur", "benedicentur"), "will be blessed"),
    (("pone",), "put!"),
    (("ponet",), "will put"),
    (("tria", "trium"), "three"),
    (("similae",), "of fine flour"),
    (("lac",), "milk"),
    (("pariet",), "(she) will bear"),
    (("sol", "solem", "solis"), "sun"),
    (("solus",), "alone"),
    (("solet",), "is accustomed"),
    (("solent",), "are accustomed"),
    (("vult",), "wants"),
    (("vultis",), "you want"),
    (("poenam",), "punishment"),
    (("reliquit",), "left (behind)"),
    (("dolo",), "deceit"),
    (("nosti", "nostis"), "you know"),
    (("novi",), "I know"),
    (("novimus",), "we know"),
    (("inaures",), "earrings"),
    (("spicae",), "ears of grain"),
    (("manipulos", "manipulum"), "sheaves"),
    (("pessima", "pessimi", "pessimo", "pessimam"), "very wicked / worst"),
    (("annulum", "annulus"), "ring"),
    (("tribuum",), "of the tribes"),
    (("coctione",), "cooked dish"),
    (("germanus",), "brother"),
    (("pullis", "pullos"), "foals"),
    (("pullum",), "colt"),
    (("indiget",), "needs"),
    (("talari",), "ankle-length"),
    (("pertinax",), "stubborn"),
    (("viros",), "men"),
    (("tollens",), "taking"),
    (("utero", "uterus"), "womb"),
    (("utere",), "use!"),
    (("utrem", "utre"), "skin-bottle"),
    (("vivere",), "to live"),
    (("nubibus",), "clouds"),
    (("unius",), "of one"),
    (("auribus",), "ears"),
    (("secum",), "with himself"),
    (("tenues",), "thin"),
    (("poterit",), "will be able"),
    (("poterimus",), "we will be able / can we"),
    (("valle", "vallem", "convalle"), "valley"),
    (("haeres",), "heir"),
    (("scire",), "to know"),
    (("agis",), "you do"),
    (("ambo", "ambae", "ambos"), "both"),
    (("armillas", "armillam"), "bracelet(s)"),
    (("vice", "vicibus"), "time(s) / turn"),
    (("dans",), "giving"),
    (("canos",), "grey hairs"),
    (("alios",), "others"),
    (("aliam",), "another"),
    (("arcum", "arcu"), "bow"),
    (("lateres",), "bricks"),
    (("capere",), "to take"),
    (("ponti",), "Pontus (Vulgate place-name)"),
    (("justitiam",), "righteousness"),
    (("pace",), "peace"),
    (("mares",), "males"),
    (("pastorum",), "of shepherds"),
    (("cithara",), "lyre"),
    (("mandi",), "to be eaten"),
    (("nox",), "night"),
    (("insulae",), "islands"),
    (("tenebo",), "I will keep to"),
    (("tenebam",), "I was holding"),
    (("sinum",), "bosom"),
    (("libet",), "it pleases"),
    (("libera",), "free"),
    (("egeris",), "(if) you do"),
    (("demus",), "let us give"),
    (("ducens",), "leading"),
    (("dicit",), "says"),
    (("dicitur",), "is said"),
    (("veneris",), "you come"),
    (("totus", "totis", "toto"), "whole"),
    (("plantam",), "sole / heel"),
    (("putet",), "(lest) he think"),
    (("sede",), "seat"),
    (("sedisse",), "to have sat"),
    (("vini",), "of wine"),
    (("serviant",), "let them serve"),
    (("adorent",), "let them bow down"),
    (("jugum",), "yoke"),
    (("velle", "vellet"), "to wish"),
    (("tangens",), "touching"),
    (("caulas",), "folds"),
    (("genu", "genua"), "knee(s)"),
    (("volo",), "I want"),
    (("viribus",), "strength"),
    (("colorum",), "of colours"),
    (("feminas", "feminarum"), "women / females"),
    (("nequeo",), "I cannot"),
    (("numerari",), "to be counted"),
    (("vadum",), "ford"),
    (("amaretur",), "was loved"),
    (("lunam",), "moon"),
    (("ferrent",), "they brought"),
    (("descendens", "descendentes"), "descending"),
    (("agens",), "doing"),
    (("aedibus",), "house"),
    (("quadam",), "a certain"),
    (("referte",), "bring back"),
    (("suspendi",), "I put (on)"),
    (("suspendit",), "hanged"),
    (("stipula",), "stalk / stubble"),
    (("oris",), "of the mouth"),
    (("collo",), "neck"),
    (("torquem",), "collar / necklace"),
    (("currum", "currus"), "chariot"),
    (("laborum",), "of labours"),
    (("emendum", "emendi"), "buying"),
    (("emit",), "bought"),
    (("emistis",), "you bought"),
    (("ememus",), "we will buy"),
    (("cognoscens",), "recognising"),
    (("probentur",), "be tested"),
    (("ligetur",), "be bound"),
    (("recipere",), "to receive back"),
    (("cibis",), "food"),
    (("ibimus",), "we will go"),
    (("tenet",), "holds"),
    (("accedentes",), "approaching"),
    (("deponentes",), "putting down"),
    (("agere",), "to do"),
    (("agam",), "I shall do"),
    (("audemus",), "we dare"),
    (("arari",), "to be ploughed"),
    (("meti",), "to be reaped"),
    (("aula",), "court / hall"),
    (("addens",), "adding"),
    (("legem",), "law"),
    (("catulus",), "whelp"),
    (("lupus",), "wolf"),
    (("collegit",), "gathered"),
    (("praesentiarum",), "(at) present"),
    (("miserunt",), "sent"),
    (("generos",), "sons-in-law"),
    (("manere",), "to stay"),
    (("fores", "foribus"), "door(s)"),
    (("operam",), "effort"),
    (("opes",), "wealth"),
    (("ferus", "fera"), "wild (beast)"),
    (("pistorum",), "of bakers"),
    (("audiens", "audientibus"), "hearing"),
    (("advenerat",), "had come"),
    (("maritum",), "husband"),
    (("accipite",), "take!"),
    (("ferte",), "bring!"),
    (("tenetur",), "is held"),
    (("coccinum",), "scarlet (thread)"),
    (("salvetur",), "be preserved"),
    (("salvemus",), "let us preserve"),
    (("cave",), "beware!"),
    (("educ", "educam"), "bring out"),
]

SATA = (("sata",), "measures", "satum, dry measure")

PHONETIC_DISPLAY_OVERRIDES: dict[str, str] = {
    "scit": "sheet",
    "scito": "shee-to",
    "scitis": "shee-tis",
    "pascit": "pa-sheet",
}

PASCIT_GLOSS = (("pascit",), "feeds (shepherds)")

NAMES: list[tuple[tuple[str, ...], str]] = [
    (("abram", "abrae"), "Abram (proper name)"),
    (("cham",), "Ham"),
    (("heth",), "Heth"),
    (("dan",), "Dan"),
    (("gad",), "Gad"),
    (("levi",), "Levi"),
    (("core",), "Core (Korah)"),
    (("dina", "dinam", "dinae"), "Dinah"),
    (("ur",), "Ur"),
    (("cades",), "Cades (Kadesh)"),
    (("ammon",), "Ammon"),
    (("ammonitarum",), "Ammonites"),
]

# sense id -> primary; (verse id, surface key) -> sense id.
VERSE_SENSES: dict[str, str] = {
    "hic_this": "this (one)",
    "hic_here": "here",
    "tribus_three": "three",
    "tribus_tribe": "tribe(s)",
    "vis_want": "you want",
    "major_greater": "greater",
    "major_greater_elder": "greater / elder",
    "generum_son_in_law": "son-in-law",
    "valet_worth": "is worth",
    "valet_well": "is well",
    "valet_able": "is able (has power)",
    "duxit_took": "took (a wife)",
    "duxit_took_wives": "took (as wives)",
    "duxit_led": "led (him into his house)",
    "direxerunt_drew": "drew up (battle line)",
    "direxerunt_directed": "directed (eyes)",
    "recesserunt_withdrew": "withdrew (revolted)",
    "recesserunt_departed": "departed",
}

VERSE_OVERRIDES: dict[tuple[str, str], str] = {
    **{(f"Gen.{r}", "hic"): "hic_this" for r in ("5.1", "15.4", "16.12", "31.51", "35.20", "36.38", "48.18")},
    **{(f"Gen.{r}", "hic"): "hic_here" for r in ("16.13", "19.12", "22.5", "28.17", "31.37", "40.15")},
    **{(f"Gen.{r}", "tribus"): "tribus_three" for r in ("11.13", "11.15", "42.17")},
    **{(f"Gen.{r}", "tribus"): "tribus_tribe" for r in ("27.29", "28.14", "49.16")},
    **{(f"Gen.{r}", "vis"): "vis_want" for r in ("22.7", "24.58", "38.17", "38.18", "43.4", "43.5")},
    ("Gen.4.13", "major"): "major_greater",
    **{(f"Gen.{r}", "major"): "major_greater_elder" for r in ("19.31", "25.23", "48.14", "48.19", "49.3")},
    ("Gen.19.12", "generum"): "generum_son_in_law",
    ("Gen.30.36", "generum"): "generum_son_in_law",
    ("Gen.23.15", "valet"): "valet_worth",
    ("Gen.29.6", "valet"): "valet_well",
    ("Gen.31.29", "valet"): "valet_able",
    **{(f"Gen.{r}", "duxit"): "duxit_took" for r in ("25.1", "25.20", "28.9", "29.28")},
    ("Gen.26.34", "duxit"): "duxit_took_wives",
    ("Gen.29.13", "duxit"): "duxit_led",
    ("Gen.14.8", "direxerunt"): "direxerunt_drew",
    ("Gen.18.16", "direxerunt"): "direxerunt_directed",
    ("Gen.14.4", "recesserunt"): "recesserunt_withdrew",
    ("Gen.37.17", "recesserunt"): "recesserunt_departed",
}

KEY_SENSES: dict[str, str] = {k: "major_greater_elder" for k in ("major", "majore", "majorem", "majoris", "majores")}

PER_VERSE_KEYS = frozenset(k for _, k in VERSE_OVERRIDES) & {"valet", "duxit", "direxerunt", "recesserunt"}


def _senses(primary: str) -> list[str]:
    return primary.split(" / ")


def _gloss(gid: str, primary: str, definition: str | None, note: str) -> dict:
    senses = _senses(primary)
    return {
        "id": gid,
        "primary": primary,
        "senses": senses,
        "source": SOURCE,
        "definition": definition if definition is not None else "; ".join(senses),
        "note": note,
    }


def _rows(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def _stub_proposals() -> dict[str, dict]:
    rows = _rows(STUB_PROPOSALS)
    assert len(rows) == 89, len(rows)
    return {r["glossKey"].removeprefix("stub:"): r for r in rows}


def round2_left_out() -> list[dict]:
    rows = [r for r in _rows(NEXT_BATCH) if r["section"] == "andy_left_out"]
    assert len(rows) == 33, len(rows)
    return rows


def round2_wave_b() -> dict[str, dict]:
    rows = [r for r in _rows(NEXT_BATCH) if r["section"] == "waveB_queue"]
    assert len(rows) == 554, len(rows)
    return {r["glossKey"].removeprefix("stub:"): r for r in rows}


def round2_wave_c() -> dict[str, dict]:
    rows = _rows(WAVE_C)
    assert len(rows) == 366, len(rows)
    return {r["glossKey"].removeprefix("stub:"): r for r in rows}


def round4_final_stubs() -> dict[str, dict]:
    rows = _rows(FINAL_STUBS)
    assert len(rows) == 1232, len(rows)
    return {r["glossKey"].removeprefix("stub:"): r for r in rows}


def _row_gloss(key: str, row: dict) -> dict:
    detail = row["lemma"] + (f"; {row['parse']}" if row["parse"] else "")
    note = PROBABLE_NOTE if row["confidence"] == "probable" else NOTE
    return _gloss(f"curated:{key}", row["proposedPrimary"], detail, note)


def exodus_wave1(form_key) -> tuple[dict[tuple[str, str], dict], frozenset[str]]:
    """Wave-1 rows by (form, "chapter.verse"), plus the forms whose Genesis gloss is wrong."""
    rows = _rows(EXODUS_WAVE1)
    assert len(rows) == EXODUS_WAVE1_ROWS, len(rows)
    by_ref: dict[tuple[str, str], dict] = {}
    wrong: set[str] = set()
    for row in rows:
        key = form_key(row["surface"].split("|")[0])
        for ref in row["allRefs"].split():
            assert (key, ref) not in by_ref, (key, ref)
            by_ref[(key, ref)] = row
        if EXODUS_FORM_FIX_MARK in row["note"]:
            wrong.add(key)
    return by_ref, frozenset(wrong)


def exodus_row_gloss(row: dict, gloss_id: str) -> dict:
    gloss = _row_gloss(gloss_id.split(":", 1)[1], row)
    gloss["id"] = gloss_id
    return gloss


def _build_table() -> tuple[dict[str, dict], dict[str, dict], dict[str, str]]:
    key_glosses: dict[str, dict] = {}
    sense_glosses: dict[str, dict] = {}
    categories: dict[str, str] = {}

    def add_key(key: str, gloss: dict, category: str) -> None:
        assert key not in key_glosses, f"duplicate Scriba override for {key}"
        key_glosses[key] = gloss
        categories[key] = category

    for keys, primary in WORDS:
        for k in keys:
            add_key(k, _gloss(f"curated:{k}", primary, None, NOTE), "wordA")
    keys, primary, detail = SATA
    for k in keys:
        add_key(k, _gloss(f"curated:{k}", primary, f"{primary}; {detail}", SATA_NOTE), "round2A")
    for keys, primary in NAMES:
        for k in keys:
            add_key(k, _gloss(f"curated:{k}", primary, NAME_DEFINITION, NOTE), "name")
    for k, row in _stub_proposals().items():
        probable = row["confidence"] == "probable"
        add_key(k, _row_gloss(k, row), "probable" if probable else "stubB")

    for keys, primary in (PASCIT_GLOSS,):
        for k in keys:
            add_key(k, _gloss(f"curated:{k}", primary, "pasco, pres. 3 sg.", NOTE), "round2A")
    for row in round2_left_out():
        key = lemma_key_of(row)
        if row["glossKey"] in ("curated:generum", "w:major"):
            continue
        definition = NAME_DEFINITION if "proper name" in row["proposedPrimary"] else None
        gloss = _gloss(f"curated:{key}", row["proposedPrimary"], definition, NOTE)
        if definition is None:
            gloss["definition"] = f"{row['proposedPrimary']}; {row['parse']}" if row["parse"] else gloss["definition"]
        add_key(key, gloss, "round2A")
    for key, row in round2_wave_b().items():
        if key in PER_VERSE_KEYS:
            continue
        probable = row["confidence"] == "probable"
        add_key(key, _row_gloss(key, row), "probable" if probable else "round2B")
    for key, row in round2_wave_c().items():
        probable = row["confidence"] == "probable"
        add_key(key, _row_gloss(key, row), "probable" if probable else "round2C")

    for key, row in round4_final_stubs().items():
        probable = row["confidence"] == "probable"
        add_key(key, _row_gloss(key, row), "probable" if probable else "round4")

    for sid, primary in VERSE_SENSES.items():
        sense_glosses[sid] = _gloss(f"curated:{sid}", primary, None, NOTE)
    return key_glosses, sense_glosses, categories


def lemma_key_of(row: dict) -> str:
    return row["surface"].lower()


KEY_GLOSSES, SENSE_GLOSSES, CATEGORIES = _build_table()


def resolve(vid: str, key: str) -> dict | None:
    sense = VERSE_OVERRIDES.get((vid, key)) or KEY_SENSES.get(key)
    if sense is not None:
        return SENSE_GLOSSES[sense]
    return KEY_GLOSSES.get(key)


def phonetic_override(surface: str) -> str | None:
    return PHONETIC_DISPLAY_OVERRIDES.get(surface.lower())
