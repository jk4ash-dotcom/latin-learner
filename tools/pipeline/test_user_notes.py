import gzip
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import user_notes

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "app" / "src" / "main" / "assets" / "data"
EXODUS_STUB_POLICY = b"Exodus forms without a reviewed gloss are marked pending review."

LEFTOVER_WORDS = re.compile(
    r"stub|whitaker|dictline|unshippable|never|covers|high-freq|mirror|verse-context|align with|"
    r"curated:|\bw:|wave\s*\d|v0\.1|override|\bscriba\b|reviewer|sole primary|keep etym|over bare|unless surface|default surface",
    re.I,
)
LEFTOVER_SHAPES = (
    re.compile(r"\(\s*[,)/]"),
    re.compile(r"[,/]\s*\)"),
    re.compile(r"^\s*[/,)]"),
    re.compile(r"\s/\s?\d"),
    re.compile(r"\d+\.\d+"),
    re.compile(r"\bgen\.?\s?\d", re.I),
    re.compile(r"(?<!\.)\.\.(?!\.)"),
    re.compile(r"\s[,;]"),
    re.compile(r"\b(?:N|V|ADJ)\b"),
    re.compile(r"(?<!out )\b(?:do|to|of)\.$"),
)


def leftovers(note: str) -> list[str]:
    found = [m.group(0) for m in LEFTOVER_WORDS.finditer(note)]
    found += [p.pattern for p in LEFTOVER_SHAPES if p.search(note)]
    if note.count("(") != note.count(")"):
        found.append("unbalanced parentheses")
    return found


def shipped_book(osis: str) -> dict:
    return json.loads(gzip.decompress((ASSETS / "books" / f"{osis}.json.gz").read_bytes()))


def shipped_glosses() -> dict:
    return json.loads(gzip.decompress((ASSETS / "glosses.json.gz").read_bytes()))


class UserNotesTest(unittest.TestCase):
    def note(self, raw: str, gloss_id: str = "curated:x") -> str:
        return user_notes.user_note(gloss_id, raw)

    def test_only_the_developer_clause_is_dropped(self):
        self.assertEqual("Noun aqua.", self.note("Noun aqua — NEVER aquor fetch/bring water. Unshippable if fetch."))
        self.assertEqual("Perfect pl. of dīcō.", self.note("Perfect pl. of dīcō — Fill stub."))
        self.assertEqual("esse 3sg future.", self.note("esse 3sg future — fill stub."))
        self.assertEqual("omnis — all.", self.note("Gen.2.1 omnis — all. Prefer all over all-men."))

    def test_parenthesised_disclaimers_are_dropped(self):
        self.assertEqual("Genitive of Deus.", self.note("Genitive of Deus (not Whitaker deut/misuse)."))
        self.assertEqual("Genitive of Deus (see below).", self.note("Genitive of Deus (see below)."))

    def test_abbreviations_do_not_split_a_sentence(self):
        self.assertEqual(
            "terra gen./dat./nom.pl. (incl. terræ).",
            self.note("terra gen./dat./nom.pl. (incl. terræ) — NEVER terreō. Unshippable if frighten."),
        )
        self.assertEqual("Acc. of Bala/Bilhah.", self.note("Acc. of Bala/Bilhah — NEVER bal-/bleat. Unshippable if bleat."))
        self.assertEqual("terra dat./abl. pl.", self.note("terra dat./abl. pl. Covers terrisque (Gen.10.20)."))

    def test_whole_reference_lists_are_removed(self):
        self.assertEqual("comedi — perfect 1sg of comedō.", self.note("Gen.3.12/3.13 comedi — perfect 1sg of comedō. NEVER meal N."))
        self.assertEqual("replete — repleō imperative fill.", self.note("Gen.1.22/28 replete — repleō imperative fill. Prefer fill over fill-again."))
        self.assertEqual("Relative quae/quæ.", self.note("Relative quae/quæ (Gen1–3+). NEVER where ADV."))
        self.assertEqual("Genesis Adamæ — place-name Admah.", self.note("Genesis Adamæ — place-name Admah (Gen.14.2/14.8). NEVER adamō/lust."))
        self.assertEqual("Genesis Adæ genitive of Adam.", self.note("Genesis Adæ genitive of Adam (e.g. Gen.2.20, 3.17, 3.21)."))
        self.assertEqual("Relative quā (de qua…).", self.note("Relative quā (Gen.3.23 de qua…)."))

    def test_every_marker_is_matched_without_regard_to_case(self):
        for marker in (
            "NEVER x", "never x", "Not Whitaker miss", "NOT x", "Unshippable if x", "fill stub", "Fill Stub", "Prefer x",
            "prefer x", "Kill x", "Mirror Ada pattern", "Default surface curated:facies stays face", "Verse-context: x",
            "Align with suo", "Keep etym. sense", "over bare belonging-to", "Not Dan place unless surface Dan",
            "Covers nomenque", "DICTLINE x", "Wave 7", "v0.1.11", "SHIP_BLOCK", "curated:adae", "w:adar",
        ):
            with self.subTest(marker=marker):
                self.assertEqual("dicit — dīcō perfect.", self.note(f"dicit — dīcō perfect. {marker}."))
                self.assertEqual("dicit — dīcō perfect.", self.note(f"dicit — dīcō perfect — {marker}."))
                self.assertEqual("dicit — dīcō perfect.", self.note(f"dicit — dīcō perfect; {marker}."))

    def test_filler_and_parts_of_speech(self):
        self.assertEqual("deus, nom. pl.: gods.", self.note("Gen.3.5 dii — deus nom. pl. Biblical.", "curated:dii"))
        self.assertEqual("deditque — dō perfect + -que.", self.note("High-freq deditque — dō perfect + -que. Fill stub."))
        self.assertEqual("Noun nomen — name (noun).", self.note("Noun nomen — name N. Covers nomenque."))
        self.assertEqual("optimum — best (adjective).", self.note("optimum — best ADJ. NEVER well ADV."))
        self.assertEqual("abscondit — perfect of abscondō hid (verb).", self.note("abscondit — perfect of abscondō hid (V). NEVER hidden-adj."))

    def test_each_marker_word_is_enough_on_its_own(self):
        head = "dicit — dīcō perfect"
        for marker in ("Keep etym sense", "Default surface x", "POS-preferred (V) first", "Whitaker miss", "sole primary here", "unless surface Dan"):
            with self.subTest(marker=marker):
                self.assertEqual(f"{head}.", self.note(f"{head} — {marker}."))
        for marker in ("Keep etym sense", "Default surface x"):
            with self.subTest(marker=marker, joined=True):
                self.assertEqual(f"{head}.", self.note(f"{head} {marker}."))

    def test_a_real_not_survives_in_the_ne_note(self):
        note = user_notes.user_note("curated:ne", "Gen.2.17+ ne — lest / do not (ne comedas).")
        self.assertIn("do not", note)
        self.assertEqual("ne — lest / do not (ne comedas).", note)

    def test_notes_with_nothing_left_fall_back(self):
        self.assertEqual(user_notes.CURATED_NOTE, self.note("NEVER x. Unshippable if x."))
        self.assertEqual(user_notes.GENERIC_NOTE, self.note("NEVER x.", "w:amo"))
        self.assertEqual(user_notes.GENERIC_NOTE, self.note("POS-preferred (V) over first DICTLINE stem.", "w:amo"))
        self.assertEqual(user_notes.CURATED_NOTE, self.note("Curated for Biblical Latin; Gloss ≠ verse translation. Prefer over naive DICTLINE stem."))

    def test_the_fallback_starts_below_three_letters(self):
        self.assertEqual("est.", self.note("est — NEVER x."))
        self.assertEqual(user_notes.CURATED_NOTE, self.note("ad — NEVER x."))

    def test_clean_notes_pass_through(self):
        for note in (
            "Genitive of Deus.", "Gloss ≠ verse translation.", "(satum = seah); Gloss ≠ verse translation.",
            "Probable sense.", "Adæ — dative of Adam.", "Ada (Adah), wife of Esau.",
            "Ada (Adah), wife of Lamech. At 4:23 Adæ is dative: 'to his wives Ada and Sella'.",
        ):
            self.assertEqual(note, self.note(note))

    def test_scriba_replacement_text(self):
        expected = {
            "curated:facies": "Noun faciēs, face.",
            "curated:facies_make": "Here faciēs is the future of faciō: 'you will make / do'. Elsewhere faciēs means 'face'.",
            "curated:faciem": "faciēs, acc. sg.",
            "curated:os_bone": "os, ossis: bone. (Elsewhere ōs, ōris: mouth.)",
            "curated:domus": "Noun domus, house.",
            "curated:domi": "domus, locative: at home.",
            "curated:dii": "deus, nom. pl.: gods.",
            "curated:da": "dō, 2 sg. imperative.",
            "curated:virago": "Vulgate wordplay: virago from vir (de viro sumpta est).",
            "curated:his": "hic, dat./abl. pl. (not English 'his').",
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
        }
        glosses = shipped_glosses()
        for gid, text in expected.items():
            with self.subTest(gid=gid):
                self.assertEqual(text, user_notes.user_note(gid, "Gen.1.1 x — NEVER y."))
                self.assertEqual(text, glosses[gid]["note"])


class LeftoverGuardTest(unittest.TestCase):
    BAD = (
        "esse 3sg future — fill stub.", "Fill Stub.", "not Whitaker miss", "Noun aqua — NEVER aquor.", "/3.13 me — accusative of ego.",
        "Relative quae/quæ ().", "Admah (, 40.7)", "terra gen./dat./nom.pl. (incl.", "Covers nomenque.", "High-freq deditque",
        "Elsewhere Adæ/Adae → Adam (gen.) curated:adae.", "Ada (Gen.4.23)", "Perfect pl..", "name N.", "best ADJ.", "hid (V).",
        "x w:adam", "Wave 7", "v0.1.11", "Corrected per review v0.1.19", "Pending Scriba", "Probable (reviewer confidence: probable)",
        "Mirror Ada pattern", "ne — lest / do.", "ūnus dat. to.", "kind of.", "dō ( , x)", "dō (/14.8)", "dō ,", "see Gen 3.17", "Align with suo",
    )
    GOOD = (
        "Noun aqua.", "terra gen./dat./nom.pl. (incl. terræ).", "Probable sense.", "Gloss ≠ verse translation.",
        "Ada (Adah), wife of Lamech. At 4:23 Adæ is dative: 'to his wives Ada and Sella'.", "hic, dat./abl. pl. (not English 'his').",
    )

    def test_guard_flags_every_known_leftover(self):
        for note in self.BAD:
            with self.subTest(note=note):
                self.assertTrue(leftovers(note))

    def test_guard_accepts_clean_notes(self):
        for note in self.GOOD:
            with self.subTest(note=note):
                self.assertEqual([], leftovers(note))

    def test_no_shipped_gloss_note_carries_developer_text_or_a_fragment(self):
        bad = [
            (g["id"], g["note"]) for g in shipped_glosses().values()
            if g.get("note") and leftovers(g["note"])
        ]
        self.assertEqual([], bad[:5])

    def test_the_guard_does_not_share_the_filters_patterns(self):
        self.assertFalse(hasattr(user_notes, "DEV_MARKER"))
        self.assertNotEqual(user_notes.DEV_SEGMENT.pattern, LEFTOVER_WORDS.pattern)

    def test_no_shipped_asset_names_the_reviewer(self):
        for path in sorted(ASSETS.rglob("*")):
            if not path.is_file():
                continue
            raw = path.read_bytes()
            text = gzip.decompress(raw) if path.suffix == ".gz" else raw
            if path.name == "Exo.json.gz":
                self.assertEqual(1, text.count(EXODUS_STUB_POLICY), str(path))
                text = text.replace(EXODUS_STUB_POLICY, b"")
            if path.name.endswith((".json", ".json.gz")):
                data = json.loads(text)
                if path.name == "catalog.json":
                    data["navOrder"] = data["navOrder"].replace(", James, ", ", Jacobus, ")
                    data["scope"] = data["scope"].replace(", James, ", ", Jacobus, ")
                    for book in data["books"]:
                        if book.get("osis") == "Jas" and book.get("title") == "James":
                            book["title"] = "Jacobus"
                if path.name == "Jas.json.gz" and data.get("meta", {}).get("title") == "James":
                    data["meta"]["title"] = "Jacobus"
                if path.name == "Jas.json.gz" and data.get("meta", {}).get("scope") == "James (Clementine Vulgate)":
                    data["meta"]["scope"] = "Jacobus (Clementine Vulgate)"
                if path.name in ("Matt.json.gz", "Mark.json.gz", "Luke.json.gz", "John.json.gz", "Acts.json.gz", "Rom.json.gz", "1Cor.json.gz", "2Cor.json.gz", "Gal.json.gz", "Jas.json.gz", "Jude.json.gz", "Rev.json.gz"):
                    for verse in data["verses"]:
                        verse["english"]["text"] = re.sub(r"\bJames\b", "Jacobus", verse["english"]["text"])
                if isinstance(data, dict) and "verses" in data:
                    for verse in data["verses"]:
                        verse.pop("latin", None)
                        for word in verse["words"]:
                            if path.name == "2Kgs.json.gz" and (verse["chapter"], verse["verse"]) == (25, 19) and word.get("la") == "Sopher" and word.get("phonetic") == "sofer":
                                word.pop("phonetic", None)
                            word.pop("la", None)
                            word.pop("lemmaId", None)
                text = json.dumps(data, ensure_ascii=False).encode()
            if path.name == "glosses.json.gz":
                glosses = json.loads(text)
                for (gid, field), value in user_notes.AGENT_EXEMPT_FIELDS.items():
                    if field == "primary" and glosses.get(gid, {}).get("primary") == value:
                        glosses[gid]["senses"] = [sense for sense in glosses[gid].get("senses", []) if sense != value]
                for g in glosses.values():
                    if g.get("source") in user_notes.JAMES_BOOK_SOURCES:
                        del g["source"]
                for (gid, field), value in user_notes.AGENT_EXEMPT_FIELDS.items():
                    if field != "id" and glosses.get(gid, {}).get(field) == value:
                        del glosses[gid][field]
                for (gid, field), value in user_notes.AGENT_EXEMPT_FIELDS.items():
                    if field == "id" and glosses.get(gid, {}).get("id") == value:
                        entry = glosses.pop(gid)
                        del entry["id"]
                        glosses["curated:exempt_latin_lemma"] = entry
                text = json.dumps(glosses, ensure_ascii=False).encode()
            self.assertIsNone(re.search(user_notes.AGENT_NAMES.pattern.encode(), text, re.I), str(path))

    def test_the_agent_exemption_is_the_scribe_definition_only(self):
        self.assertEqual({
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
        }, user_notes.AGENT_EXEMPT_FIELDS)
        scribe = shipped_glosses()["curated:scribe_2sam"]
        self.assertEqual([], user_notes.agent_text_in(scribe))
        self.assertEqual(["scriba; noun"], user_notes.agent_text_in({**scribe, "definition": "scriba; noun"}))
        self.assertEqual(["scriba; noun m. nom. sg."], user_notes.agent_text_in({**scribe, "id": "curated:scribe_2sam_x"}))
        self.assertEqual(["scriba"], user_notes.agent_text_in({**scribe, "note": "scriba"}))
        scribe4 = shipped_glosses()["curated:scriba_4kgs"]
        self.assertEqual([], user_notes.agent_text_in(scribe4))
        self.assertEqual(["scriba"], user_notes.agent_text_in({**scribe4, "note": "scriba"}))

    def test_no_shipped_gloss_names_an_agent_or_carries_process_wording_in_any_field(self):
        self.assertEqual({}, {gid: user_notes.agent_text_in(g) for gid, g in shipped_glosses().items() if user_notes.agent_text_in(g)})

    def test_the_name_guard_covers_every_agent_and_the_source_field(self):
        for name in ("Sofer", "Scriba", "Mahomes", "Andy", "Critic", "Argus", "Grammateus", "Producer", "Profiler", "Sleuth",
                     "Terrain", "Scenery", "Narrative", "Designer", "Systems", "eggbot", "Balance and QA", "James", "Kelly"):
            self.assertEqual([f"x {name} y"], user_notes.agent_text_in({"primary": "p", "senses": [], "source": f"x {name} y"}), name)
            if name != "Terrain":
                self.assertEqual([name.lower()], user_notes.agent_text_in({"primary": "p", "senses": [], "note": name.lower()}), name)
        for phrase in ("pending review", "pending-review", "pending_review", "pending  review", "pending\treview", "pending\u00a0review", "Pending-James", "pending_james"):
            self.assertEqual([phrase], user_notes.agent_text_in({"primary": "p", "senses": [], "note": phrase}), phrase)
        self.assertEqual([], user_notes.agent_text_in({"primary": "pendingreview", "senses": [], "note": "Jamesson"}))
        self.assertEqual([], user_notes.agent_text_in({"primary": "dexterous/handy", "senses": ["handy"], "definition": "sweep away"}))
        self.assertEqual(["(flag 3)"], user_notes.agent_text_in({"primary": "p", "senses": [], "note": "(flag 3)"}))
        self.assertEqual([], user_notes.agent_text_in({"primary": "terrain", "senses": ["terrain"], "definition": "systematic"}))
        for field in ("primary", "definition", "note", "source"):
            self.assertEqual(["Do not force."], user_notes.agent_text_in({"senses": [], field: "Do not force."}), field)
        self.assertEqual(["(flag 3)"], user_notes.agent_text_in({"primary": "p", "senses": ["(flag 3)"]}))


class ScribaRound6NoteTest(unittest.TestCase):
    def test_no_shipped_gloss_text_ends_on_a_dangling_function_word(self):
        dangling = re.compile(r"(?<!out )\b(?:do|to|of)\.$")
        bad = [
            (g["id"], field, text)
            for g in shipped_glosses().values()
            for field, text in [("note", g.get("note")), ("primary", g["primary"]), ("definition", g.get("definition")),
                                *(("sense", s) for s in g["senses"])]
            if text and dangling.search(text)
        ]
        self.assertEqual([], bad)

    def test_the_dangling_check_flags_a_truncated_primary_definition_and_sense(self):
        dangling = re.compile(r"(?<!out )\b(?:do|to|of)\.$")
        for text in ("lest / do.", "ūnus dat. to.", "kind of."):
            self.assertIsNotNone(dangling.search(text), text)
        for text in ("to bow down to", "from / out of.", "I shall do"):
            self.assertIsNone(dangling.search(text), text)

    def test_no_gloss_text_says_it_was_corrected_per_review(self):
        for g in shipped_glosses().values():
            for text in [g["primary"], g.get("definition") or "", g.get("note") or "", *g["senses"]]:
                self.assertNotIn("Corrected per review", text, g["id"])

    def test_scriba_reviewed_glosses_carry_the_plain_note(self):
        self.assertEqual("Gloss ≠ verse translation.", shipped_glosses()["curated:tenebo"]["note"])

    def test_peccatum_primary_is_plain_sin(self):
        self.assertEqual("sin", shipped_glosses()["curated:peccatum"]["primary"])

    def test_the_ne_note_keeps_its_not(self):
        self.assertIn("do not", shipped_glosses()["curated:ne"]["note"])

    def test_no_curated_gloss_text_carries_a_part_of_speech_tag(self):
        tag = re.compile(r"\((?:V|N|ADJ|noun|verb|adj|adjective)\)", re.I)
        for g in shipped_glosses().values():
            for text in [g["primary"], g.get("definition") or "", *g["senses"]]:
                self.assertIsNone(tag.search(text), g["id"])

    def test_scriba_round_six_definitions(self):
        glosses = shipped_glosses()
        self.assertEqual("hid; has hidden; concealed", glosses["curated:abscondit"]["definition"])
        self.assertEqual("conception; conceptions; pregnancy", glosses["curated:conceptus"]["definition"])
        self.assertEqual("adornment; array; ornament; host", glosses["curated:ornatus"]["definition"])


class ScribaRound5NoteTest(unittest.TestCase):
    def test_adae_is_dative_and_ada_has_two_wives(self):
        glosses = shipped_glosses()
        adae = glosses["curated:adae"]
        self.assertEqual(("to/for Adam (dat.)", "Adam; dat. sg.", "Adæ — dative of Adam."), (adae["primary"], adae["definition"], adae["note"]))
        self.assertEqual("Ada (Lamech's wife)", glosses["curated:ada"]["primary"])
        esau = glosses["curated:ada_esau"]
        self.assertEqual(("Ada (Adah, Esau's wife)", "Ada (Adah), wife of Esau."), (esau["primary"], esau["note"]))
        self.assertNotIn("Lamech", esau["definition"])
        self.assertEqual("Ada (Adah), wife of Lamech", glosses["curated:ada"]["definition"])

    def test_ada_tokens_point_at_the_right_wife(self):
        gen = json.loads(gzip.decompress((ASSETS / "books" / "Gen.json.gz").read_bytes()))
        by_verse = {v["id"]: v["words"] for v in gen["verses"]}
        ada = {
            vid: {w["glossId"] for w in words if w["la"].lower().startswith(("ada", "adæ", "adae"))}
            for vid, words in by_verse.items()
        }
        for vid in ("Gen.36.2", "Gen.36.4", "Gen.36.10", "Gen.36.12", "Gen.36.16"):
            self.assertIn("curated:ada_esau", ada[vid], vid)
        for vid in ("Gen.4.19", "Gen.4.20", "Gen.4.23"):
            self.assertIn("curated:ada", ada[vid], vid)
        for vid in ("Gen.2.20", "Gen.3.17", "Gen.3.21"):
            self.assertIn("curated:adae", ada[vid], vid)

    def test_lost_grammar_lines_are_back(self):
        glosses = shipped_glosses()
        for gid, text in {
            "curated:tibi": "Dative of tu.", "curated:ero": "esse 1sg future.", "curated:mecum": "mēcum = cum + mē.",
            "curated:balam": "Acc. of Bala/Bilhah.", "curated:sarae": "Gen./dat. of Sara (Saræ).", "curated:saram": "Acc. of Sara.",
            "curated:dixerunt": "Perfect pl. of dīcō.", "curated:sex": "Cardinal numeral sex.",
        }.items():
            with self.subTest(gid=gid):
                self.assertEqual(text, glosses[gid]["note"])

    def test_probable_entries_say_probable_sense(self):
        glosses = shipped_glosses()
        probable = [g for g in glosses.values() if g.get("note", "").startswith("Probable")]
        genesis_ids = {w["glossId"] for v in shipped_book("Gen")["verses"] for w in v["words"]}
        self.assertEqual(11, len([g for g in probable if g["id"] in genesis_ids]))
        self.assertEqual(35, len(probable))
        self.assertEqual({"Probable sense."}, {g["note"] for g in probable})


class AgentNameScopeTest(unittest.TestCase):
    def test_the_guard_reads_normalized_ids_definition_note_source_primary_and_senses(self):
        gloss = {"id": "curated:scribe_2sam", "primary": "scribe", "senses": ["scribe"], "definition": "scriba; noun m. nom. sg.", "note": "Gloss ≠ verse translation.", "source": "curated Biblical Latin (2 Kings); reviewed"}
        self.assertEqual([], user_notes.agent_text_in(gloss))
        self.assertEqual(["curated scriba 2sam", "scriba; noun m. nom. sg."], user_notes.agent_text_in({**gloss, "id": "curated:scriba_2sam"}))
        self.assertEqual(["curated andy x"], user_notes.agent_text_in({"id": "curated:andy_x", "primary": "p", "senses": []}))
        for field, value in (("definition", "scriba; noun"), ("note", "Scriba's reading."), ("source", "Sofer check"), ("primary", "scriba"), ("senses", ["Andy's sense"])):
            with self.subTest(field=field):
                self.assertTrue(user_notes.agent_text_in({**gloss, field: value}))
        self.assertEqual(["Do not force."], user_notes.agent_text_in({**gloss, "definition": "Do not force."}))


if __name__ == "__main__":
    unittest.main()
