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
EXODUS_WAVE2 = DATA / "scriba_exodus_wave2_proposals.json"
EXODUS_WAVE2_ROWS = 803
EXODUS_WAVE2_RECURRENCE = DATA / "scriba_exodus_wave2_w1_recurrence.json"
EXODUS_WAVE2_GENESIS_ERRORS = DATA / "scriba_exodus_wave2_genesis_errors.json"
EXODUS_SOFER = DATA / "scriba_exodus_sofer_rows.json"
EXODUS_SOFER_ROWS = 2
EXODUS_WAVE2_CHAPTERS = range(11, 21)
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


def exodus_rows(form_key) -> tuple[dict[tuple[str, str], dict], dict[tuple[str, str], str], dict[str, dict], frozenset[str]]:
    """Scriba rows by (form, "chapter.verse") for Exo 1-20, the references where Scriba's recurrence file
    points at a gloss Genesis already ships, the wave-1 form fixes that wave 2 says apply unchanged to
    Exo 11-20, and the forms whose Genesis gloss is wrong.

    Wave-1 rows recur in wave 2's chapters where its recurrence file says the sense is unchanged. Sofer's
    two rows replace the wave-2 rows at their references.
    """
    wave1 = _rows(EXODUS_WAVE1)
    wave2 = _rows(EXODUS_WAVE2)
    assert len(wave1) == EXODUS_WAVE1_ROWS, len(wave1)
    assert len(wave2) == EXODUS_WAVE2_ROWS, len(wave2)
    by_ref: dict[tuple[str, str], dict] = {}
    genesis_sense: dict[tuple[str, str], str] = {}
    wrong: set[str] = set()

    sofer = _rows(EXODUS_SOFER)
    assert len(sofer) == EXODUS_SOFER_ROWS, len(sofer)
    sofer_refs = {(form_key(r["surface"]), ref) for r in sofer for ref in r["allRefs"].split()}

    def add(key: str, ref: str, row: dict) -> None:
        if (key, ref) in sofer_refs and row["section"] != "exo_w2_sofer":
            return
        assert (key, ref) not in by_ref and (key, ref) not in genesis_sense, (key, ref)
        by_ref[(key, ref)] = row

    for row in wave1 + wave2 + sofer:
        key = form_key(row["surface"].split("|")[0])
        for ref in row["allRefs"].split():
            add(key, ref, row)
    wave1_by_id = {(form_key(r["surface"].split("|")[0]), r["glossKey"]): r for r in wave1}
    for entry in _rows(EXODUS_WAVE2_RECURRENCE):
        key = form_key(entry["form"])
        ids = {r["glossKey"] for r in entry["wave1Rows"]}
        for ref, verdict in entry["exo11_20"].items():
            if verdict["verdict"] != "same_sense_as_wave1":
                continue
            gloss_key = verdict["glossKey"]
            if gloss_key is None:
                assert len(ids) == 1, (key, ids)
                gloss_key = next(iter(ids))
            if (key, gloss_key) in wave1_by_id:
                add(key, ref, wave1_by_id[(key, gloss_key)])
            else:
                assert (key, ref) not in by_ref, (key, ref)
                genesis_sense[(key, ref)] = gloss_key
    form_fix: dict[str, dict] = {}
    for row in wave1:
        if EXODUS_FORM_FIX_MARK in row["note"]:
            key = form_key(row["surface"].split("|")[0])
            wrong.add(key)
            assert form_fix.setdefault(key, row)["proposedPrimary"] == row["proposedPrimary"], key
    for item in json.loads(EXODUS_WAVE2_GENESIS_ERRORS.read_text(encoding="utf-8"))["items"]:
        wrong.add(form_key(item["form"]))
    return by_ref, genesis_sense, form_fix, frozenset(wrong)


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
