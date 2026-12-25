import csv
import gzip
import hashlib
import json
import re
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack
import scriba_v0119

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
GENESIS = load("books/Gen.json.gz")
EXODUS = load("books/Exo.json.gz")
LEVITICUS = load("books/Lev.json.gz")
NUMBERS = load("books/Num.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in NUMBERS["verses"]}
DOUAY = build_genesis_pack.parse_douay(build_genesis_pack.DOUAY_NUMBERS)
DRBO_7_13 = (
    "And his offering was a silver dish weighing one hundred and thirty sicles, a silver bowl of seventy sicles "
    "according to the weight of the sanctuary, both full of flour tempered with oil for a sacrifice:"
)


DRBO = build_genesis_pack.load_drbo_douay()
LATIN_REVIEW_FIXES = {
    (2, 15): ("forty- five", "forty-five"), (4, 43): ("fulfil", "fulfill"), (5, 15): ("frank- incense", "frankincense"),
    (11, 18): ("to morrow", "tomorrow"), (14, 25): ("To morrow", "Tomorrow"), (14, 38): ("Josue .the", "Josue. the"),
    (15, 8): ("fulfil", "fulfill"), (16, 7): ("to morrow", "tomorrow"), (16, 16): ("to morrow", "tomorrow"),
    (23, 19): ("fulfil", "fulfill"), (24, 21): ("in- deed", "indeed"), (26, 41): ("forty- five", "forty-five"),
    (30, 3): ("fulfil", "fulfill"), (30, 5): ("fulfil", "fulfill"), (30, 10): ("fulfil", "fulfill"), (30, 15): ("fulfil", "fulfill"),
    (35, 20): ("thing- at", "thing at"),
}


def eng_dra_spacing_dropped(text: str) -> str:
    return re.sub(r" +(?=[.,;:?!])", "", text)


SICLES_FIXES = {
    (3, 47): 1, (7, 14): 1, (7, 19): 2, (7, 20): 1, (7, 25): 2, (7, 26): 1, (7, 31): 2, (7, 32): 1, (7, 37): 2, (7, 38): 1,
    (7, 43): 2, (7, 44): 1, (7, 49): 2, (7, 50): 1, (7, 61): 2, (7, 62): 1, (7, 67): 2, (7, 68): 1, (7, 73): 2, (7, 74): 1,
    (7, 79): 2, (7, 80): 1, (7, 85): 3, (7, 86): 2,
}
DRBO_OCR_FIXED = {
    (1, 44): "These are they who were numbered by Moses and Aaron, and the twelve princes of Israel, every one by the houses of their kindreds.",
    (3, 44): "And the Lord spoke to Moses, saying:",
    (4, 7): "They shall wrap up also the table of proposition in a cloth of violet, and shall put with it the censers and little mortars, the cups and bowls to pour out the libations: the loaves shall be always on it:",
    (4, 22): "Take the sum of the sons of Gerson also by their houses and families and kindreds.",
    (4, 23): "From thirty years old and upward, unto fifty years old. Number them all that go in and minister in the tabernacle of the covenant.",
    (5, 9): "All the firstfruits also, which the children of Israel offer, belong to the priest:",
    (6, 14): "And shall offer his oblation to the Lord: one he lamb of a year old without blemish for a holocaust, and one ewe lamb of a year old without blemish for a sin offering, and one ram without blemish for a victim of peace offering,",
    (8, 2): "Speak to Aaron, and thou shalt say to him: When thou shalt place the seven lamps, let the candlestick be set up on the south side. Give orders therefore that the lamps look over against the north, towards the table of the loaves of proposition, over against that part shall they give light, towards which the candlestick looketh.",
    (8, 21): "And they were purified, and washed their garments. And Aaron lifted them up in the sight of the Lord, and prayed for them,",
    (9, 6): "But behold some who were unclean by occasion of the soul of a man, who could not make the phase on that day, coming to Moses and Aaron,",
    (10, 10): "If at any time you shall have a banquet, and on your festival days, and on the first days of your months, you shall sound the trumpets over the holocausts, and the sacrifices of peace offerings, that they may be to you for a remembrance of your God. I am the Lord your God.",
    (10, 20): "And in the tribe of Gad, the prince was Eliasaph the son of Duel.",
    (10, 21): "Then the Caathites also marched carrying the sanctuary. So long was the tabernacle carried, till they came to the place of setting it up.",
    (11, 5): "We remember the fish that we ate in Egypt free cost: the cucumbers come into our mind, and the melons, and the leeks, and the onions, and the garlic.",
    (11, 9): "And when the dew fell in the night upon the camp, the manna also fell with it.",
    (12, 7): "But it is not so with my servant Moses who is most faithful in all my house:",
    (14, 17): "Let then the strength of the Lord be magnified, as thou hast sworn, saying:",
    (14, 23): "Shall not see the land for which I swore to their fathers, neither shall any one of them that hath detracted me behold it.",
    (14, 29): "In the wilderness shall your carcasses lie. All you that were numbered from twenty years old and upward, and have murmured against me,",
    (14, 30): "Shall not enter into the land, over which I lifted up my hand to make you dwell therein, except Caleb the son of Jephone, and Josue the son of Nun.",
    (14, 33): "Your children shall wander in the desert forty years, and shall bear your fornication, until the carcasses of their fathers be consumed in the desert,",
    (15, 6): "And for every ram there shall be a sacrifice of flour of two tenths, which shall be tempered with the third part of a hin of oil:",
    (15, 11): "Thus shalt thou do:",
    (15, 13): "Both they that are born in the land, and the strangers,",
    (15, 38): "Speak to the children of Israel, and thou shalt tell them to make to themselves fringes in the corners of their garments, putting in them ribands of blue:",
    (15, 40): "But rather being mindful of the precepts of the Lord, may do them and be holy to their God.",
    (16, 2): "Rose up against Moses, and with them two hundred and fifty others of the children of Israel, leading men of the synagogue, and who in the time of assembly were called by name.",
    (16, 14): "Thou hast brought us indeed into a land that floweth with rivers of milk and honey, and hast given us possessions of fields and vineyards; wilt thou also pull out our eyes? We will not come.",
    (16, 15): "Moses therefore being very angry, said to the Lord: Respect not their sacrifices: thou knowest that I have not taken of them so much as a young ass at any time, nor have injured any of them.",
    (19, 14): "This is the law of a man that dieth in a tent: All that go into his tent and all the vessels that are there, shall be unclean seven days.",
    (20, 11): "And when Moses had lifted up his hand, and struck the rock twice with the rod, there came forth water in great abundance, so that the people and their cattle drank,",
    (20, 22): "And when they had removed the camp from Cades, they came to mount Hor, which is in the borders of the land of Edom:",
    (21, 2): "But Israel binding himself by vow to the Lord, said: If thou wilt deliver this people into my hand, I will utterly destroy their cities.",
    (21, 5): "And speaking against God and Moses, they said: Why didst thou bring us out of Egypt, to die in the wilderness? There is no bread, nor have we any waters: our soul now loatheth this very light food.",
    (21, 8): "And the Lord said to him: Make a brazen serpent, and set it up for a sign: whosoever being struck shall look on it, shall live.",
    (22, 20): "God therefore came to Balaam in the night, and said to him: If these men be come to call thee, arise and go with them: yet so, that thou do what I shall command thee.",
    (23, 12): "He answered him: Can I speak any thing else but what the Lord commandeth?",
    (24, 18): "And he shall possess Idumea: the inheritance of Seir shall come to their enemies, but Israel shall do manfully.",
    (25, 14): "And the name of the Israelite, that was slain with the woman of Madian, was Zambri the son of Salu, a prince of the kindred and tribe of Simeon.",
    (26, 15): "The sons of Gad by their kindreds: Sephon, of him Is the family of the Sephonites: Aggi, of him is the family of the Aggites: Suni, of him is the family of the Sunites:",
    (26, 40): "The sons of Bela: Hered, and Noeman. Of Hered, is the family of the Heredites: of Noeman, the family of the Noemanites.",
    (26, 59): "Who had to wife Jochabed the daughter of Levi, who was born to him in Egypt. She bore to her husband Amram sons, Aaron and Moses, and Mary their sister.",
    (28, 6): "It is the continual holocaust which you offered in mount Sinai for a most sweet odour of a sacrifice by fire to the Lord.",
    (28, 8): "And you shall offer the other lamb in like manner in the evening according to all the rites of the morning sacrifice, and of the libations thereof, an oblation of most sweet odour to the Lord.",
    (29, 23): "The fourth day you shall offer ten calves, two rams, and fourteen lambs of a year old, without blemish:",
    (29, 35): "On the eighth day, which is most solemn, you shall do no servile work:",
    (31, 22): "Gold, and silver, and brass, and iron, and lead, and tin,",
    (32, 10): "And he swore in his anger, saying:",
    (32, 15): "For if you will not follow him, he will leave the people in the wilderness, and you shall be the cause of the destruction of all.",
    (32, 33): "Moses therefore gave to the children of Gad and of Ruben, and to the half tribe of Manasses the son of Joseph, the kingdom of Sehon king of the Amorrhites, and the kingdom of Og king of Basan, and their land and the cities thereof round about.",
    (32, 34): "And the sons of Gad built Dibon, and Ataroth, and Aroer,",
    (33, 3): "Now the children of Israel departed from Ramesses the first month, on the fifteenth day of the first month, the day after the phase, with a mighty hand, in the sight of all the Egyptians,",
    (33, 37): "And departing from Cades, they camped in mount Hor, in the uttermost borders of the land of Edom.",
    (33, 38): "And Aaron the priest went up into mount Hor at the commandment of the Lord: and there he died in the fortieth year of the coming forth of the children of Israel out of Egypt, the fifth month, the first day of the month,",
    (33, 41): "And they departed from mount Hor, and camped in Salmona.",
    (34, 9): "And the limits shall go as far as Zephrona, and the village of Enan. These shall be the borders on the north side.",
    (34, 29): "These are they whom the Lord hath commanded to divide the land of Chanaan to the children of Israel.",
    (35, 34): "And thus shall your possession be cleansed, myself abiding with you. For I am the Lord that dwell among the children of Israel.",
    (36, 11): "And Maala, and Thersa, and Hegla, and Melcha, and Noa were married to the sons of their uncle by their father,",
}

EARLIER_VERSE_BOUND = build_genesis_pack.VERSE_BOUND_SOURCES - {build_genesis_pack.NUMBERS_HEBREW_SOURCE, build_genesis_pack.DEUTERONOMY_HEBREW_SOURCE}
SIDES_THE_REAL_WORD = {(8, 4), (22, 27), (33, 55)}


def sicles(text, key):
    return re.sub(r"\bsides\b", "sicles", text) if key in SICLES_FIXES else text


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in build_genesis_pack.numbers_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"Num.{verse}", int(index))] = row
    return tokens


class NumbersPackTest(unittest.TestCase):
    def test_every_verse_carries_the_pinned_latin_and_the_resolved_douay_text(self):
        lat = build_genesis_pack.numbers_latin(build_genesis_pack.VULGATE_NUMBERS)
        self.assertEqual((1288, 36), (len(NUMBERS["verses"]), len(NUMBERS["chapters"])))
        for key, verse in VERSES.items():
            self.assertEqual(f"Num.{key[0]}.{key[1]}", verse["id"])
            self.assertEqual(lat[key], verse["latin"])
            self.assertEqual(build_genesis_pack.numbers_english(*key, DOUAY)[0], verse["english"]["text"])
            self.assertEqual(build_genesis_pack.tokenize_latin(lat[key]), [w["la"] for w in verse["words"]])
            if key[0] != 7 or not 4 <= key[1] <= 89:
                expected = DRBO_OCR_FIXED.get(key) or sicles(DOUAY[key], key)
                if key in LATIN_REVIEW_FIXES:
                    expected = expected.replace(*LATIN_REVIEW_FIXES[key])
                self.assertEqual(expected, verse["english"]["text"], key)

    def test_douay_chapter_7_follows_vulgate_numbering(self):
        for v in range(1, 4):
            self.assertEqual(DOUAY[(7, v)], VERSES[(7, v)]["english"]["text"])
        for v in range(4, 90):
            text = VERSES[(7, v)]["english"]["text"]
            if v == 13:
                self.assertEqual(DRBO_7_13, text)
                self.assertEqual("Douay-Rheims Challoner (curated PD)", VERSES[(7, v)]["english"]["source"])
            elif v == 31:
                self.assertEqual(sicles(DOUAY[(7, 6)], (7, 31)), text)
            elif v == 49:
                self.assertEqual(sicles(DOUAY[(7, 52)].replace("full of hour tempered", "full of flour tempered"), (7, 49)), text)
                self.assertIn("full of hour tempered", DOUAY[(7, 52)])
            else:
                self.assertEqual(sicles(DOUAY[(7, v + 3)], (7, v)), text, v)
        self.assertTrue(DOUAY[(7, 16)].endswith("oil for"))
        self.assertEqual("And the Lord said to Moses:", VERSES[(7, 4)]["english"]["text"])
        self.assertTrue(VERSES[(7, 89)]["english"]["text"].startswith("And when Moses entered into the tabernacle of the covenant"))
        self.assertFalse([k for k, v in VERSES.items() if "dummy" in v["english"]["text"].lower() or " hour tempered" in v["english"]["text"]])
        self.assertEqual(86, len(NUMBERS["meta"]["gaps"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("https://www.drbo.org/chapter/04007.htm", sources)
        for fixes in build_genesis_pack.NUMBERS_DOUAY_FIXES.values():
            for wrong, right, _ in fixes:
                self.assertIn(wrong, sources)
                self.assertIn(right, sources)

    def test_sides_becomes_sicles_in_exactly_the_verses_drbo_reads_sicles(self):
        self.assertEqual((24, 37), (len(SICLES_FIXES), sum(SICLES_FIXES.values())))
        pinned = {key: sum(n for wrong, right, n in fixes if (wrong, right) == ("sides", "sicles"))
                  for key, fixes in build_genesis_pack.NUMBERS_DOUAY_FIXES.items()
                  if any((wrong, right) == ("sides", "sicles") for wrong, right, _ in fixes)}
        self.assertEqual(SICLES_FIXES, pinned)
        word = lambda w, t: len(re.findall(rf"\b{w}\b", t))
        for key, n in SICLES_FIXES.items():
            shipped = VERSES[key]["english"]["text"]
            self.assertEqual(0, word("sides", shipped), key)
            self.assertGreaterEqual(word("sicles", shipped), n, key)
        left = {key for key, v in VERSES.items() if word("sides", v["english"]["text"])}
        self.assertEqual(SIDES_THE_REAL_WORD, left)
        self.assertEqual([1, 1, 1], [word("sides", VERSES[k]["english"]["text"]) for k in sorted(left)])
        raw = {key: word("sides", text) for key, text in DOUAY.items() if word("sides", text)}
        self.assertEqual((28, 42), (len(raw), sum(raw.values())))
        self.assertIn((7, 16), raw)
        self.assertEqual(0, word("sides", VERSES[(7, 13)]["english"]["text"]))
        shipped = {k if k == (3, 47) else (7, 31) if k == (7, 6) else (7, k[1] - 3): n
                   for k, n in raw.items() if k not in SIDES_THE_REAL_WORD and k != (7, 16)}
        self.assertEqual(SICLES_FIXES, shipped)
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn(f"{sum(SICLES_FIXES.values())} occurrences in {len(SICLES_FIXES)} verses", sources)
        for chapter in ("04003", "04007", "04008", "04022", "04033"):
            self.assertIn(f"https://www.drbo.org/chapter/{chapter}.htm", sources)

    def test_douay_ocr_errors_read_as_drbo_reads_one_verse_at_a_time(self):
        self.assertEqual(59, len(DRBO_OCR_FIXED))
        ocr = {key: fixes for key, fixes in build_genesis_pack.NUMBERS_DOUAY_FIXES.items() if key in DRBO_OCR_FIXED}
        self.assertEqual(set(DRBO_OCR_FIXED), set(ocr))
        self.assertEqual(60, sum(len(fixes) for fixes in ocr.values()))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        for key, final in DRBO_OCR_FIXED.items():
            self.assertEqual(final, VERSES[key]["english"]["text"], key)
            self.assertNotEqual(final, DOUAY[key], key)
            text = DOUAY[key]
            for wrong, right, expected in ocr[key]:
                self.assertEqual(1, expected)
                self.assertEqual(expected, len(re.findall(rf"(?<!\w){re.escape(wrong)}(?!\w)", text)), (key, wrong))
                text = re.sub(rf"(?<!\w){re.escape(wrong)}(?!\w)", lambda _: right, text)
                self.assertIn(f"| {key[0]}.{key[1]} | {wrong} | {right} |", sources)
            self.assertEqual(final, text, key)
        self.assertIn("man", re.findall(r"of a (\w+)", VERSES[(9, 6)]["english"]["text"]))
        self.assertIn("of a men", DOUAY[(9, 6)])
        self.assertTrue(VERSES[(11, 9)]["english"]["text"].startswith("And when the dew"))
        self.assertTrue(DOUAY[(11, 9)].startswith("and when the dew"))
        self.assertEqual({(9, 6): (("men", "man", 1),), (11, 9): (("and", "And", 1),)}, {k: ocr[k] for k in ((9, 6), (11, 9))})

    def test_line_break_and_spelling_fixes_read_as_drbo_one_verse_at_a_time(self):
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        for key, (wrong, right) in LATIN_REVIEW_FIXES.items():
            self.assertEqual(((wrong, right, 1),), build_genesis_pack.NUMBERS_DOUAY_FIXES[key])
            self.assertEqual(1, len(re.findall(rf"(?<!\w){re.escape(wrong)}(?!\w)", DOUAY[key])), key)
            self.assertEqual(0, len(re.findall(rf"(?<!\w){re.escape(wrong)}(?!\w)", VERSES[key]["english"]["text"])), key)
            self.assertEqual(DRBO[f"Num.{key[0]}.{key[1]}"], eng_dra_spacing_dropped(VERSES[key]["english"]["text"]), key)
            self.assertIn(f"| {key[0]}.{key[1]} | {wrong} | {right} |", sources)
        self.assertEqual((17, 7, 4), (len(LATIN_REVIEW_FIXES), sum(w == "fulfil" for w, _ in LATIN_REVIEW_FIXES.values()),
                                      sum(w.lower() == "to morrow" for w, _ in LATIN_REVIEW_FIXES.values())))

    def test_the_whole_numbers_douay_reads_as_drbo_apart_from_eng_dra_spacing_before_punctuation(self):
        spaced = [k for k, v in VERSES.items() if v["english"]["text"] != eng_dra_spacing_dropped(v["english"]["text"])]
        self.assertEqual(25, len(spaced))
        self.assertEqual([], [k for k, v in VERSES.items() if eng_dra_spacing_dropped(v["english"]["text"]) != DRBO[f"Num.{k[0]}.{k[1]}"]])
        self.assertEqual([], [k for k in spaced if DRBO[f"Num.{k[0]}.{k[1]}"] == VERSES[k]["english"]["text"]])

    def test_an_ocr_fix_matches_whole_words_once_and_stops_the_build_otherwise(self):
        eng = {**DOUAY, (5, 9): "an and an"}
        with mock.patch.object(build_genesis_pack, "NUMBERS_DOUAY_FIXES", {(5, 9): (("an", "All", 1),)}):
            with self.assertRaises(AssertionError):
                build_genesis_pack.numbers_english(5, 9, eng)
        eng = {**DOUAY, (5, 9): "an hand"}
        with mock.patch.object(build_genesis_pack, "NUMBERS_DOUAY_FIXES", {(5, 9): (("an", "All", 1),)}):
            self.assertEqual("All hand", build_genesis_pack.numbers_english(5, 9, eng)[0])

    def test_the_build_refuses_a_sicles_fix_whose_count_is_off(self):
        wrong = {**build_genesis_pack.NUMBERS_DOUAY_FIXES, (3, 47): (("sides", "sicles", 2),)}
        with mock.patch.object(build_genesis_pack, "NUMBERS_DOUAY_FIXES", wrong), self.assertRaises(AssertionError):
            build_genesis_pack.numbers_english(3, 47, DOUAY)
        besides = {**DOUAY, (3, 47): "and besides the sides of it"}
        with mock.patch.object(build_genesis_pack, "NUMBERS_DOUAY_FIXES", {(3, 47): (("sides", "sicles", 1),)}):
            self.assertEqual("and besides the sicles of it", build_genesis_pack.numbers_english(3, 47, besides)[0])

    def test_num_35_1_reads_campestribus(self):
        raw = build_genesis_pack.parse_vulgate(build_genesis_pack.VULGATE_NUMBERS, "NUM")
        self.assertIn("in campes tribus Moab", raw[(35, 1)])
        verse = VERSES[(35, 1)]
        self.assertIn("in campestribus Moab", verse["latin"])
        self.assertNotIn("campes ", verse["latin"])
        self.assertEqual(len(build_genesis_pack.tokenize_latin(raw[(35, 1)])) - 1, len(verse["words"]))
        token = next(w for w in verse["words"] if w["la"] == "campestribus")
        self.assertEqual("plains", GLOSSES[token["glossId"]]["primary"])
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        for wrong, right in build_genesis_pack.NUMBERS_LATIN_FIXES.values():
            self.assertIn(wrong, sources)
            self.assertIn(right, sources)

    def test_every_token_ships_scribas_final_text(self):
        tokens = words(NUMBERS)
        self.assertEqual(19410, len(tokens))
        self.assertEqual([], [w["la"] for w in tokens if w["glossId"].startswith("stub:")])
        by_ref = {(v["id"], i): w for v in NUMBERS["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        for ref, row in reviewed.items():
            w = by_ref[ref]
            gloss = GLOSSES[w["glossId"]]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual("leprous person" if ref == ("Num.5.2", 8) else row["proposedPrimary"], gloss["primary"], ref)
            if gloss["source"] in (build_genesis_pack.NUMBERS_SOURCE, build_genesis_pack.NUMBERS_HEBREW_SOURCE):
                self.assertEqual(row["note"] or scriba_v0119.NOTE, gloss["note"], ref)
                self.assertEqual(row["hebrewCheck"] == "applied", gloss["source"] == build_genesis_pack.NUMBERS_HEBREW_SOURCE, ref)
            else:
                self.assertIn(row["note"] or None, (None, gloss["note"]), ref)

    def test_no_numbers_token_reuses_a_verse_bound_hebrew_check_gloss(self):
        self.assertEqual(
            {"curated Biblical Latin (Exodus); Hebrew check", "curated Biblical Latin (Leviticus); Hebrew check", "curated Biblical Latin (Numbers); Hebrew check",
            "curated Biblical Latin (Deuteronomy); Hebrew check"},
            set(build_genesis_pack.VERSE_BOUND_SOURCES),
        )
        self.assertEqual([], [w["glossId"] for w in words(NUMBERS) if GLOSSES[w["glossId"]]["source"] in EARLIER_VERSE_BOUND])
        for gid in ("curated:affligetis", "curated:separationis", "curated:lepra_people_lepra"):
            self.assertNotIn(gid, {w["glossId"] for w in words(NUMBERS)})

    def test_an_older_id_is_reused_only_when_its_wording_and_note_match(self):
        older = {"primary": "plains", "note": "older note", "source": "curated Biblical Latin (Genesis POC); reviewed"}
        ids = {"curated:old": older}
        reuse = lambda note: build_genesis_pack.scriba_row_id("curated:new", "curated:old", "plains", note, dict(ids), set(), "_num")
        self.assertEqual("curated:old", reuse(None))
        self.assertEqual("curated:old", reuse("older note"))
        self.assertEqual("curated:new", reuse("a note of its own"))
        hebrew = {"curated:old": {**older, "source": build_genesis_pack.LEVITICUS_HEBREW_SOURCE}}
        self.assertEqual("curated:new", build_genesis_pack.scriba_row_id("curated:new", "curated:old", "plains", None, hebrew, set(), "_num"))

    def test_an_exodus_per_verse_amendment_id_is_never_reused(self):
        amendment = {"id": "curated:exo_aquae_m10a", "primary": "waters", "note": "aqua declined.", "source": "curated Biblical Latin (Genesis POC)"}
        reuse = lambda older: build_genesis_pack.scriba_row_id("curated:aquae_waters", older, "waters", None, {older: dict(amendment)}, set(), "_num")
        self.assertEqual("curated:aquae_waters", reuse("curated:exo_aquae_m10a"))
        self.assertEqual("curated:exo_aquae", reuse("curated:exo_aquae"))
        refs = [(v["id"], i) for v in NUMBERS["verses"] for i, w in enumerate(v["words"]) if w["glossId"] == "curated:aquae_waters"]
        self.assertEqual([("Num.5.19", 21), ("Num.5.22", 1), ("Num.5.27", 13), ("Num.20.11", 10), ("Num.21.5", 19), ("Num.27.14", 19)], refs)
        self.assertEqual(build_genesis_pack.NUMBERS_SOURCE, GLOSSES["curated:aquae_waters"]["source"])
        self.assertNotIn("curated:exo_aquae_m10a", {w["glossId"] for w in words(NUMBERS)})
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("curated:exo_*_mN", sources)
        self.assertIn("curated:exo_aquae_m10a", sources)

    def test_scriba_file_is_pinned_and_the_campestribus_patch_applies_once(self):
        data = json.loads(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        self.assertEqual(4879, len(data["rows"]))
        self.assertEqual({"final"}, {r["status"] for r in data["rows"]})
        self.assertEqual(19411, sum(len(r["tokenRefs"].split()) for r in data["rows"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn(hashlib.sha256(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_bytes()).hexdigest(), sources)
        self.assertIn(f"{build_genesis_pack.NUMBERS_SCRIBA_ROWS:,} rows", sources)
        rows = build_genesis_pack.numbers_rows()
        self.assertEqual((4877, 19410), (len(rows), sum(len(r["tokenRefs"].split()) for r in rows)))
        patched = {**data, "rows": rows}
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "final.json"
            edited.write_text(json.dumps(patched), encoding="utf-8")
            with mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_FINAL", edited), \
                    mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_ROWS", 4877):
                again = build_genesis_pack.numbers_rows()
        self.assertEqual(rows, again)
        report = json.loads((ROOT / "reports" / "pack_numbers.json").read_text(encoding="utf-8"))
        self.assertEqual((1288, 19410, 4879, 4877, 0), (report["verses"], report["tokens"], report["scribaRows"], report["scribaRowsApplied"], report["glossStubTokens"]))
        self.assertEqual((1397, 3480, 31222), (report["scribaRowsOnEarlierIds"], report["newGlossEntries"], sum("Deuteronomy" not in g["source"] and "Joshua" not in g["source"] and "Judges" not in g["source"] and "Ruth" not in g["source"] and "Kings" not in g["source"] and "(Job)" not in g["source"] and "(Psalms)" not in g["source"] and "(Proverbs)" not in g["source"] and "(Ecclesiastes)" not in g["source"] and "(Canticle of Canticles)" not in g["source"] and "(Wisdom)" not in g["source"] and "(Ecclesiasticus)" not in g["source"] and "(Ecclesiasticus)" not in g["source"] and "(Isaias)" not in g["source"] and "(Jeremias)" not in g["source"] and "(Lamentations)" not in g["source"] and "(Baruch)" not in g["source"] and "(Ezechiel)" not in g["source"] and "(Daniel)" not in g["source"] for g in GLOSSES.values())))

    def test_the_campestribus_patch_describes_how_the_build_applies_it(self):
        patch = json.loads(build_genesis_pack.NUMBERS_CAMPESTRIBUS_PATCH.read_text(encoding="utf-8"))
        self.assertNotIn("NOT applied", patch["status"])
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        for field in ("status", "effect", "removeTokenRefs", "reindex", "addTokenToExistingRow"):
            self.assertIn(f"\x60{field}\x60", sources)
        self.assertIn("differ from her copy", sources)
        effect = patch["effect"]
        rows = build_genesis_pack.numbers_rows()
        self.assertEqual(
            (build_genesis_pack.NUMBERS_SCRIBA_ROWS, len(rows), 19411, 19410),
            (effect["rowsBefore"], effect["rowsAfter"], effect["tokensBefore"], effect["tokensAfter"]),
        )

    def test_a_scriba_file_that_already_carries_the_patch_stops_the_build(self):
        data = json.loads(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        patched = {**data, "rows": build_genesis_pack.numbers_rows()}
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "final.json"
            edited.write_text(json.dumps(patched), encoding="utf-8")
            with mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_FINAL", edited), self.assertRaises(AssertionError):
                build_genesis_pack.numbers_rows()
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("A file that already carries the patch has 4,877 rows, so the build stops at the row-count pin", sources)

    def test_the_build_refuses_any_row_status_but_final(self):
        for status in ("draft", "pending-james"):
            data = json.loads(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))
            data["rows"][0]["status"] = status
            with tempfile.TemporaryDirectory() as tmp:
                edited = Path(tmp) / "final.json"
                edited.write_text(json.dumps(data), encoding="utf-8")
                with mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_FINAL", edited):
                    with self.subTest(status=status), self.assertRaisesRegex(ValueError, status):
                        build_genesis_pack.numbers_scriba_glosses({})

    def test_lepra_on_people_in_numbers_reads_leprosy(self):
        found = {(v["id"], w["la"]): GLOSSES[w["glossId"]]["primary"] for v in NUMBERS["verses"] for w in v["words"] if "lepr" in w["la"].lower()}
        self.assertEqual({("Num.5.2", "leprosum"): "leprous person", ("Num.12.10", "lepra"): "leprosy", ("Num.12.12", "lepra"): "leprosy"}, found)
        for gid in {w["glossId"] for w in words(NUMBERS)}:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), *g["senses"], g.get("definition")]))
            self.assertIsNone(re.search(r"(?i)\(tsara'at\)|person with leprosy|skin disease", text), gid)

    def test_num_5_2_leprosum_reads_leprous_person_on_an_id_only_numbers_uses(self):
        token = VERSES[(5, 2)]["words"][8]
        self.assertEqual("leprosum", token["la"])
        gloss = GLOSSES[token["glossId"]]
        self.assertEqual(("curated:leprosum", "leprous person", ["leprous person"]), (token["glossId"], gloss["primary"], gloss["senses"]))
        self.assertEqual(build_genesis_pack.NUMBERS_SOURCE, gloss["source"])
        self.assertEqual(["Num.5.2"], [v["id"] for v in NUMBERS["verses"] for w in v["words"] if w["glossId"] == "curated:leprosum"])
        for book in (GENESIS, EXODUS, LEVITICUS):
            self.assertNotIn("curated:leprosum", {w["glossId"] for w in words(book)})
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn('"leprous person"', sources)
        for fact in ("Dec 14, 2026, 10:32 PM ET", "NUMBERS_GLOSS_FIXES"):
            self.assertIn(fact, sources)
        decision = next(line for line in sources.splitlines() if line.startswith("- **Num 5:2 leprosum**"))
        self.assertIn("Latin review of Dec 14, 2026, 10:32 PM ET", decision)
        self.assertIn('"leprous (one)" to "leprous person"', decision)
        self.assertNotRegex(decision, r"(?i)scriba|sofer|mahomes|argus|critic|andy|james|kelly|review_64b3432")
        self.assertEqual({"curated:leprosum": ("leprous (one)", "leprous person")}, build_genesis_pack.NUMBERS_GLOSS_FIXES)

    def test_the_gloss_fix_refuses_a_row_that_no_longer_reads_as_expected(self):
        data = json.loads(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        next(r for r in data["rows"] if r["glossKey"] == "curated:leprosum")["proposedPrimary"] = "leprous"
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "final.json"
            edited.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_FINAL", edited), self.assertRaises(AssertionError):
                build_genesis_pack.numbers_scriba_glosses({})

    def test_the_hebrew_check_exclusion_covers_16_reuse_map_ids_and_4_colliding_keys(self):
        bound = {gid for gid, g in GLOSSES.items() if g["source"] in EARLIER_VERSE_BOUND}
        self.assertEqual(964, len(bound))
        with build_genesis_pack.NUMBERS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
            older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
        rows = build_genesis_pack.numbers_rows()
        count = lambda picked: (len({r["glossKey"] for r in picked}), sum(len(r["tokenRefs"].split()) for r in picked))
        by_reuse_map = [r for r in rows if older.get(r["glossKey"]) in bound]
        by_key = [r for r in rows if r["glossKey"] in bound]
        self.assertEqual((16, 404), count(by_reuse_map))
        self.assertEqual((4, 5), count(by_key))
        self.assertEqual((20, 409), count(by_reuse_map + by_key))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("16 such ids, carried by 404 Numbers tokens, and 4 more Scriba keys, carried by 5 tokens", sources)
        self.assertIn("20 ids and 409 tokens", sources)
        shipped = {w["glossId"] for w in words(NUMBERS)}
        self.assertEqual(set(), shipped & bound)
        self.assertEqual(set(), {older[r["glossKey"]] for r in by_reuse_map} & shipped)

    def test_earlier_books_keep_their_gloss_entries(self):
        for w in words(GENESIS) + words(EXODUS) + words(LEVITICUS):
            self.assertNotIn("Numbers", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_every_book_declares_its_pack_version(self):
        for book in (GENESIS, EXODUS, LEVITICUS, NUMBERS):
            self.assertEqual(build_genesis_pack.BOOK_VERSIONS[book["meta"]["book"]], book["meta"]["version"])
        self.assertEqual("0.1.24-poc", NUMBERS["meta"]["version"])
        self.assertEqual((0, 1, 24), build_genesis_pack.pack_version_key("0.1.24-poc"))
        self.assertGreater(build_genesis_pack.pack_version_key("0.1.100-poc"), build_genesis_pack.pack_version_key("0.1.24-poc"))

    def test_catalog_lists_numbers(self):
        num = CATALOG["books"][3]
        self.assertEqual(("Num", "Numbers", 3, 36, 1288), (num["osis"], num["title"], num["order"], num["chapters"], num["verses"]))
        self.assertEqual("data/books/Num.json.gz", num["assetGz"])
        self.assertEqual(("0.1.71-poc", 64, 34670, 0), (CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))


if __name__ == "__main__":
    unittest.main()
