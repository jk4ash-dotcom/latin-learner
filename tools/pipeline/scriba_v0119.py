"""Scriba review v0.1.19 gloss overrides (section 1d HIGH, section 2 Gen 1-3 stubs) for build_genesis_pack.py."""
from __future__ import annotations

import json
from pathlib import Path

SOURCE = "curated Biblical Latin (Genesis POC); Scriba review v0.1.19"
NOTE = "Corrected per Scriba review v0.1.19; Gloss ≠ verse translation."
NAME_DEFINITION = "proper name"
PROBABLE_NOTE = "Probable (Scriba confidence: probable); Gloss ≠ verse translation."
STUB_PROPOSALS = Path(__file__).parent / "data" / "scriba_gen1_3_stub_proposals_v0119.json"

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
    (("pullis", "pullos", "pullum"), "foals / colt"),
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
    (("poterit", "poterimus"), "will be able"),
    (("valle", "vallem", "convalle"), "valley"),
    (("haeres",), "heir"),
    (("scire",), "to know"),
    (("agis",), "you do"),
    (("ambo", "ambae", "ambos"), "both"),
    (("armillas", "armillam"), "bracelet(s)"),
    (("vice", "vicibus"), "time(s) / turn"),
    (("dans",), "giving"),
    (("canos",), "grey hairs"),
    (("alios", "aliam"), "others / another"),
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
    (("tenebo", "tenebam"), "hold"),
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
    (("putet",), "he think"),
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
    (("suspendi", "suspendit"), "hung (put on) / hanged"),
    (("stipula",), "stalk / stubble"),
    (("oris",), "of the mouth"),
    (("collo",), "neck"),
    (("torquem",), "collar / necklace"),
    (("currum", "currus"), "chariot"),
    (("laborum",), "of labours"),
    (("emendum", "emendi"), "buying"),
    (("emit", "emistis", "ememus"), "bought / we will buy"),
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

PROBABLE_WORDS: list[tuple[tuple[str, ...], str, str]] = [
    (("sata",), "measures", "satum, dry measure"),
]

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

# (verse id, surface key) -> sense id; sense id -> primary.
VERSE_SENSES: dict[str, str] = {
    "hic_this": "this (one)",
    "hic_here": "here",
    "tribus_three": "three",
    "tribus_tribe": "tribe(s)",
    "vis_want": "you want",
    "major_greater": "greater",
    "major_greater_elder": "greater / elder",
    "generum_son_in_law": "son-in-law",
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
}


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


def _stub_proposals() -> dict[str, dict]:
    rows = json.loads(STUB_PROPOSALS.read_text(encoding="utf-8"))
    assert len(rows) == 89, len(rows)
    return {r["glossKey"].removeprefix("stub:"): r for r in rows}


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
    for keys, primary, detail in PROBABLE_WORDS:
        for k in keys:
            add_key(k, _gloss(f"curated:{k}", primary, f"{primary}; {detail}", PROBABLE_NOTE), "probable")
    for keys, primary in NAMES:
        for k in keys:
            add_key(k, _gloss(f"curated:{k}", primary, NAME_DEFINITION, NOTE), "name")
    for k, row in _stub_proposals().items():
        detail = row["lemma"] + (f"; {row['parse']}" if row["parse"] else "")
        probable = row["confidence"] == "probable"
        add_key(
            k,
            _gloss(f"curated:{k}", row["proposedPrimary"], detail, PROBABLE_NOTE if probable else NOTE),
            "probable" if probable else "stubB",
        )
    for sid, primary in VERSE_SENSES.items():
        sense_glosses[sid] = _gloss(f"curated:{sid}", primary, None, NOTE)
    return key_glosses, sense_glosses, categories


KEY_GLOSSES, SENSE_GLOSSES, CATEGORIES = _build_table()


def resolve(vid: str, key: str) -> dict | None:
    sense = VERSE_OVERRIDES.get((vid, key))
    if sense is not None:
        return SENSE_GLOSSES[sense]
    return KEY_GLOSSES.get(key)
