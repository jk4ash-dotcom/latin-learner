#!/usr/bin/env python3
"""Scriba v0.1.19 batch mutants (rounds 1 and 2). Each is applied alone; for pipeline mutants the pack is
regenerated (unless marked stale), then the Python tests run, and the JVM tests run when Python did not kill it.
Sources, assets and reports are restored afterwards.
Usage: JAVA_HOME=... ANDROID_HOME=... tools/run_mutants_scriba_0_1_20.py [ID ...]"""
import os, re, shutil, signal, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIPE = 'tools/pipeline/build_genesis_pack.py'
SCR = 'tools/pipeline/scriba_v0119.py'
ABOUT_COPY = 'app/src/main/java/com/latinpoc/learner/ui/AboutCopy.kt'
ABOUT_SCREEN = 'app/src/main/java/com/latinpoc/learner/ui/screens/AboutScreen.kt'
GENERATED = ['app/src/main/assets/data', 'app/src/test/resources/data', 
             'reports/pack_genesis.json', 'reports/pack_exodus.json', 'reports/pack_leviticus.json',
             'reports/pack_numbers.json', 'reports/pack_deuteronomy.json', 'reports/pack_joshua.json',
             'reports/pack_judges.json', 'reports/pack_ruth.json', 'reports/pack_1kings.json', 'reports/pack_2kings.json']

MUTANTS = [
    ('Q01 ae/oe not a front vowel for c', PIPE, 'out.append("ch" if front_at(i + 1) else "k")', 'out.append("ch" if nxt in FRONT else "k")'),
    ('Q02 ae/oe not a front vowel for g', PIPE, 'out.append("j" if front_at(i + 1) else "g")', 'out.append("j" if nxt in FRONT else "g")'),
    ('Q03 sc rule removed', PIPE, 'if ch == "s" and nxt == "c" and front_at(i + 2):', 'if False:'),
    ('Q04 sc rule only before e', PIPE, 'if ch == "s" and nxt == "c" and front_at(i + 2):',
     'if ch == "s" and nxt == "c" and i + 2 < len(letters) and letters[i + 2][0] == "e":'),
    ('Q05 xc rule removed', PIPE, 'if ch == "x" and nxt == "c" and front_at(i + 2):', 'if False:'),
    ('Q06 diaeresis no longer blocks the digraph', PIPE, 'and not letters[j + 1][1]', 'and True'),
    ('G01 per-verse overrides ignored', SCR, 'sense = VERSE_OVERRIDES.get((vid, key))', 'sense = None'),
    ('G02 Gen 1-3 stub proposals not applied', SCR, 'for k, row in _stub_proposals().items():', 'for k, row in {}.items():'),
    ('G03 probable not marked', SCR, 'PROBABLE_NOTE if row["confidence"] == "probable" else NOTE', 'NOTE'),
    ('G04 proper names not applied', SCR, 'for keys, primary in NAMES:', 'for keys, primary in []:'),
    ('G05 Gen.4.13 major gets the elder gloss', SCR, '("Gen.4.13", "major"): "major_greater",', '("Gen.4.13", "major"): "major_greater_elder",'),
    ('G06 generum 30.36 override dropped', SCR, '    ("Gen.30.36", "generum"): "generum_son_in_law",\n', ''),
    ('G07 Wave A words not applied', SCR, 'for keys, primary in WORDS:', 'for keys, primary in []:'),
    ('G08 hic senses swapped', SCR, '"hic_this": "this (one)",', '"hic_this": "here",'),
    ('G09 scriba lookup not used by build', PIPE, 'scriba = scriba_v0119.resolve(vid, key)', 'scriba = None'),
    ('U01 plural never singular', ABOUT_COPY, 'if (n == 1) one else many', 'many'),
    ('U02 internal Argus note back in About', ABOUT_SCREEN, '                AboutCopy.SECURITY,', '                "No INTERNET permission. Argus: emoji2 kept on classpath.",'),
    ('U03 About totals line bypasses the helper', ABOUT_SCREEN, '"${AboutCopy.totalsLine(totals)}.",', '"${totals.books} books · ${totals.verses} verses · ${totals.glosses} gloss entries.",'),
    ('R01 display overrides not applied', PIPE, 'display_override = scriba_v0119.phonetic_override(surface)', 'display_override = None'),
    ('R02 pascit display override dropped', SCR, '    "pascit": "pa-sheet",\n', ''),
    ('R03 major aliases dropped', SCR, 'for k in ("major", "majore", "majorem", "majoris", "majores")}', 'for k in ()}'),
    ('R04 left-out names, dicturi, dicturus skipped', SCR, 'if row["glossKey"] in ("curated:generum", "w:major"):', 'if True:'),
    ('R05 generum 30.36 not retargeted', SCR, '    ("Gen.30.36", "generum"): "generum_son_in_law",\n', ''),
    ('R06 emit not split from emistis', SCR, '(("emit",), "bought"),', '(("emit",), "bought / we will buy"),'),
    ('R07 valet 29.6 gets the wrong sense', SCR, '("Gen.29.6", "valet"): "valet_well",', '("Gen.29.6", "valet"): "valet_worth",'),
    ('R08 next_batch not applied', SCR, 'for key, row in round2_wave_b().items():', 'for key, row in {}.items():'),
    ('R09 waveC not applied', SCR, 'for key, row in round2_wave_c().items():', 'for key, row in {}.items():'),
    ('R10 sata note lost', SCR, 'f"{primary}; {detail}", SATA_NOTE)', 'f"{primary}; {detail}", NOTE)'),
    ('R11 gloss ids not sorted', PIPE, 'gloss_ids = dict(sorted(gloss_ids.items()))', 'gloss_ids = dict(gloss_ids)'),
    ('R12 gzip mtime stamped', PIPE, 'compresslevel=9, fileobj=out, mtime=0', 'compresslevel=9, fileobj=out, mtime=1'),
    ('R13 generatedAt from the wall clock', PIPE, 'int(os.environ.get("SOURCE_DATE_EPOCH", DEFAULT_SOURCE_DATE_EPOCH))', 'int(__import__("time").time())'),
    ('R14 gloss edited without regenerating', SCR, '(("lac",), "milk"),', '(("lac",), "milkk"),', 'stale'),
    ('R15 phonetic edited without regenerating', PIPE, 'out.append("ch" if front_at(i + 1) else "k")', 'out.append("tch" if front_at(i + 1) else "k")', 'stale'),
    ('R16 catalog total edited without regenerating', PIPE, '"glosses": len(gloss_ids),', '"glosses": len(gloss_ids) + 1,', 'stale'),
    ('J01 catalog version not pinned', PIPE, 'PACK_VERSION = "0.1.30-poc"', 'PACK_VERSION = "0.1.29-poc"'),
    ('J02 catalog glosses total off by one', PIPE, '"glosses": len(gloss_ids),', '"glosses": len(gloss_ids) + 1,', 'jvm'),
    ('J03 phonetic-pending copy names the reviewer', 'app/src/main/java/com/latinpoc/learner/data/GlossDisplay.kt', '" · pending review"', '" · pending Scriba"'),
    ('J04 stub copy names the reviewer', 'app/src/main/java/com/latinpoc/learner/data/GlossDisplay.kt', '"Stub — pending review."', '"Stub — pending Scriba."'),
    ('J05 About phonetics copy names the reviewer', ABOUT_SCREEN, 'Pronunciations are reviewed for accuracy.', 'Scriba accuracy-gates vocalizations.'),
    ('K01 final stubs not applied', SCR, 'for key, row in round4_final_stubs().items():', 'for key, row in {}.items():', 'jvm'),
    ('K02 duxit 26:34 loses its own gloss', SCR, '    ("Gen.26.34", "duxit"): "duxit_took_wives",\n', '', 'jvm'),
    ('K03 gloss notes not sanitized', PIPE, 'user_notes.sanitize(gloss_ids, reviewed_notes)\n    gloss_ids = dict(sorted', 'gloss_ids = dict(sorted', 'jvm'),
    ('K04 case-sensitive markers again', 'tools/pipeline/user_notes.py', 'rf"(?i)\\b(?:{SPLIT_BEFORE}', 'rf"\\b(?:{SPLIT_BEFORE}', 'jvm'),
    ('N01 abbreviations split sentences', 'tools/pipeline/user_notes.py', 'text = _protect(text)', 'text = text', 'jvm'),
    ('N02 only the first ref of a list removed', 'tools/pipeline/user_notes.py', '{REF}(?:/{REF})*|', '{REF}|', 'jvm'),
    ('N03 Covers clause kept', 'tools/pipeline/user_notes.py', 'mirror|covers|align with', 'mirror|align with', 'jvm'),
    ('N04 curated replacement texts ignored', 'tools/pipeline/user_notes.py', 'if gloss_id in NOTE_OVERRIDES:', 'if False:', 'jvm'),
    ('N05 N/V/ADJ left as tags', 'tools/pipeline/user_notes.py', 'out = POS_TAG.sub(lambda m: f"({POS_WORDS[m.group(2)]})", out)', 'pass', 'jvm'),
    ('N06 fallback boundary moved', 'tools/pipeline/user_notes.py', '"", text)) < 3:', '"", text)) < 5:'),
    ('N07 notes never sanitized', 'tools/pipeline/user_notes.py', 'elif gloss.get("note"):', 'elif False:', 'jvm'),
    ('N08 verse-context clause kept', 'tools/pipeline/user_notes.py', 'verse-context|stays?|', 'stays?|', 'jvm'),
    ('N09 parenthesised disclaimers kept', 'tools/pipeline/user_notes.py', 'text = _drop_dev_parens(text)', 'text = text', 'jvm'),
    ('W01 keep etym marker dropped', 'tools/pipeline/user_notes.py', '|keep etym|', '|'),
    ('W02 default surface marker dropped', 'tools/pipeline/user_notes.py', 'default surface"', '"'),
    ('W03 pos-preferred marker dropped', 'tools/pipeline/user_notes.py', 'dictline|pos-preferred|', 'dictline|'),
    ('W04 whitaker marker dropped', 'tools/pipeline/user_notes.py', '|whitaker|', '|'),
    ('W05 sole primary marker dropped', 'tools/pipeline/user_notes.py', '|sole primary|', '|'),
    ('W06 unless surface marker dropped', 'tools/pipeline/user_notes.py', 'over bare|unless surface|etym', 'over bare|etym'),
    ('A01 ne loses its not', 'tools/pipeline/user_notes.py', '    "curated:ne": "ne — lest / do not (ne comedas).",\n', '', 'jvm'),
    ('A02 pro_inplace head lost', 'tools/pipeline/user_notes.py', '    "curated:pro_inplace": "pro (+ abl.) — in place of (pro ea).",\n', '', 'jvm'),
    ('A03 POS tag back in a definition', PIPE, '["hid", "has hidden", "concealed"]', '["hid", "has hidden", "concealed (V)"]', 'jvm'),
    ('H01 Adae back to genitive', PIPE, '"primary": "to/for Adam (dat.)",', '"primary": "Adam (gen.)",', 'jvm'),
    ('H02 Esau Ada override dropped', PIPE, '    ("Gen.36.16", "ada"): "ada_esau",\n', '', 'jvm'),
    ('H03 Ada (Lamech) definition names Esau', PIPE, '"definition": "Ada (Adah), wife of Lamech",', '"definition": "Ada (Adah), wife of Esau",', 'jvm'),
    ('L01 probable note wordy again', SCR, 'PROBABLE_NOTE = "Probable sense."', 'PROBABLE_NOTE = "Probable (reviewer confidence: probable); Gloss ≠ verse translation."', 'jvm'),
    ('M01 os_bone trap dropped', 'tools/pipeline/user_notes.py', '"curated:os_bone": "os, ossis: bone. (Elsewhere ōs, ōris: mouth.)"', '"curated:os_bone": "os, ossis: bone."', 'jvm'),
    ('M02 facies_make trap dropped', 'tools/pipeline/user_notes.py', "'you will make / do'. Elsewhere faciēs means 'face'.", "'you will make / do'.", 'jvm'),
    ('K05 reviewer named in pack meta', PIPE, '"note": "Documented POC scheme: ecclesiastical', '"note": "Scriba accuracy-gate required. Documented POC scheme: ecclesiastical', 'jvm'),
    ('K06 review version back in notes', SCR, 'NOTE = "Gloss ≠', 'NOTE = "Corrected per review; Gloss ≠', 'jvm'),
    ('K07 ensureGlosses ignores the injected dispatcher', 'app/src/main/java/com/latinpoc/learner/data/PackRepository.kt', 'suspend fun ensureGlosses(): Map<String, Gloss> = withContext(io) {', 'suspend fun ensureGlosses(): Map<String, Gloss> = withContext(Dispatchers.IO) {'),
    ('K08 ensureBook ignores the injected dispatcher', 'app/src/main/java/com/latinpoc/learner/data/PackRepository.kt', 'suspend fun ensureBook(book: String): Pack = withContext(io) {', 'suspend fun ensureBook(book: String): Pack = withContext(Dispatchers.IO) {'),
    ('K09 pending suffix dropped from the verse sheet', 'app/src/main/java/com/latinpoc/learner/data/GlossDisplay.kt', '" · pending review"', '""'),
    ('K10 sample glosses ordered by hash', PIPE, 'for gid in sorted(sample_gloss_ids) if gid in gloss_map}', 'for gid in sample_gloss_ids if gid in gloss_map}'),
    ('X03 Exodus 9.22 remap dropped', PIPE, '(9, 22): (9, 21), ', ''),
    ('X04 Exodus 28.43 remap dropped', PIPE, '    (28, 43): (28, 44),\n', ''),
    ('X05 Exodus has no title', 'app/src/main/java/com/latinpoc/learner/data/BookTitles.kt', '"Exo" to "Exodus",\n', '', 'jvm'),
    ('LV09 Leviticus has no title', 'app/src/main/java/com/latinpoc/learner/data/BookTitles.kt', '"Lev" to "Leviticus"', '', 'jvm'),
    ('X06 stub sheet blames Whitaker', 'app/src/main/java/com/latinpoc/learner/data/GlossDisplay.kt', 'stub -> "Stub — pending review."', 'stub -> "Stub — pending review (Whitaker miss)."', 'jvm'),
    ('Y01 wave-1 rows not applied', PIPE, 'row = rows.by_ref.get((key, ref))', 'row = None'),
    ('Y03 mismatched wave-1 rows overwrite the Genesis id', PIPE, 'if row["section"].endswith("reuse_mismatch") or (taken and taken["primary"] != row["proposedPrimary"]):', 'if False:'),
    ('Y04 only the first ref of a wave-1 row applied', SCR, 'for ref in row["allRefs"].split():', 'for ref in row["allRefs"].split()[:1]:'),
    ('V02 recurrence pointing at a Genesis sense ignored', PIPE, 'if (key, ref) in rows.genesis_sense:', 'if False:'),
    ('V06 Sofer change rows reuse a taken gloss id', PIPE, 'if not wanted or wanted in reserved or wanted in gloss_ids:', 'if not wanted:'),
    ('V07 reviewed Hebrew notes pass through the sanitizer', 'tools/pipeline/user_notes.py', '        if gid in reviewed:', '        if False:', 'jvm'),
    ('V09 keep rows change the primary', PIPE, 'primary = base["primary"] if keeps_gloss else row["newGloss"]', 'primary = row["newGloss"]'),
    ('V10 superseded base rows still apply', SCR, 'if r["type"] != "FITS_NONE" and r["rowId"] not in superseded', 'if r["type"] != "FITS_NONE"'),
    ('T01 token amends not applied and the amend-applied assert dropped', PIPE,
     [('    amend = amends.get((ref, index))', '    amend = None'),
      ('    assert amends_applied == {a["id"] for a in amends.values()}, amends_applied ^ {a["id"] for a in amends.values()}\n', '')], None),
    ('T04 name guard drops the later team bot names', 'tools/pipeline/user_notes.py', '|producer|profiler|sleuth|scenery|narrative|"', '|"'),
    ('T05 process wording checked only in note and source', 'tools/pipeline/user_notes.py', 'named = [t for t in learner_text if t and AGENT_NAMES.search(t)]\n    process = [t for t in learner_text if t', 'named = [t for t in learner_text if t and AGENT_NAMES.search(t)]\n    process = [t for t in (gloss.get("note"), gloss.get("source")) if t'),
    ('T06 a Hebrew-check note ships emptied', 'tools/pipeline/user_notes.py', '            gloss["note"] = reviewed[gid]\n', '            gloss["note"] = ""\n', 'jvm'),
    ('T02 name guard ignores the source field', 'tools/pipeline/user_notes.py', '("primary", "definition", "note", "source")', '("primary", "definition", "note")'),
    ('T03 learner_note drops Hebrew explanations to nothing', 'tools/pipeline/user_notes.py', '        note = pattern.sub(replacement, note)\n    return note', '        note = pattern.sub(replacement, note)\n    return ""'),
    ('V08 exaltatio gets a banner gloss', 'tools/pipeline/data/exodus_sofer_sweep_addon.json', '"newGloss": "lifting-up, exaltation"', '"newGloss": "banner"'),
    ('E01 reuse accepts a form Genesis ships with several glosses', PIPE, 'if len(shipped) == 1:', 'if len(shipped) >= 1:'),
    ('E02 reuse ignores the pipeline pick and the FINAL ids', PIPE, 'if only == candidate or only in final_ids:', 'if True:'),
    ('E03 FINAL Exodus splits ignored', PIPE, 'if split:', 'if False:'),
    ('E04 earliest-row default ignored', PIPE, 'row = rows.defaults.get(key)', 'row = None'),
    ('E05 recurrence files ignored', SCR, 'for entry in _rows(DATA / recurrence):', 'for entry in []:'),
    ('E06 only the first ref of a wave row applied', SCR, 'for ref in row["allRefs"].split():\n                add(key, ref, row)', 'for ref in row["allRefs"].split()[:1]:\n                add(key, ref, row)'),
    ('E07 occurrence labels dropped', PIPE, 'label = f"{c}.{v}" if occurrences[key] == 1 else f"{c}.{v}#{seen[key]}"', 'label = f"{c}.{v}"'),
    ('E08 Genesis glosses not read back after the FINAL fixes', PIPE, 'genesis_glosses[word["lemmaId"] or ""].add(word["glossId"])', 'pass'),
    ('E09 split-by-occurrence tolerance dropped', SCR, 'EXODUS_SPLIT_BY_OCCURRENCE = frozenset({("cum", "34.15")})', 'EXODUS_SPLIT_BY_OCCURRENCE = frozenset()'),
    ('E10 FINAL fixes bring back the review version in notes', 'tools/pipeline/genesis_recheck.py', 'NOTE = "Gloss ≠ verse translation."', 'NOTE = "Corrected per review; Gloss ≠ verse translation."', 'jvm'),
    ('E11 later wave split overwritten by the default', SCR, 'defaults = {k: rows[0] for k, (_, rows) in earliest.items() if len({r["glossKey"] for r in rows}) == 1}', 'defaults = {k: rows[0] for k, (_, rows) in earliest.items()}'),
    ('P01 peccatum primary dangles', PIPE, '"sin",\n        ["sin", "offense"', '"sin to.",\n        ["sin", "offense"'),
    ('P02 peccatum (noun) back', PIPE, '"sin",\n        ["sin", "offense"', '"sin (noun)",\n        ["sin", "offense"'),
    ('LV01 Leviticus reuses a per-verse Hebrew-check or amend gloss', PIPE, ' and gloss_ids[gid]["source"] != user_notes.HEBREW_CHECK_SOURCE and not AMEND_ID.match(gid)', ''),
    ('LV02 Leviticus reuse accepts a form Genesis and Exodus ship with several glosses', PIPE, 'if len(earlier) == 1:', 'if len(earlier) >= 1:'),
    ('LV03 Leviticus reuse ignores the pipeline pick and the FINAL ids', PIPE, 'and (only in exodus_ids or only == candidate or only in final_ids)', ''),
    ('LV04 the Exodus book version is not pinned', PIPE, '"Exo": "0.1.24-poc"', '"Exo": "0.1.23-poc"'),
    ('LV05 Scriba notes dropped', PIPE, 'return row["proposedPrimary"], row["note"] or None', 'return row["proposedPrimary"], None'),
    ('LV06 an older id is reused even when the row has its own note', PIPE, 'note in (None, known.get("note"))', 'True'),
    ('LV16 a row status other than final is accepted', PIPE, 'if unknown:', 'if False:'),
    ('LV34 a pending-james row status is accepted', PIPE, 'LEVITICUS_ROW_STATUSES = frozenset({"final"})', 'LEVITICUS_ROW_STATUSES = frozenset({"final", "pending-james"})'),
    ('LV19 a blank or edge-spaced lepra people text is accepted', PIPE, 'if not isinstance(text, str) or not text.strip() or text != text.strip():', 'if not isinstance(text, str):'),
    ('LV20 markup in the lepra people text is accepted', PIPE, 'LEPRA_MARKUP.search(text) or ', ''),
    ('LV21 an agent name in the lepra people text is accepted', PIPE, ' or user_notes.AGENT_NAMES.search(text)', ''),
    ('LV22 a URL in the lepra people text is accepted', PIPE, 'if LEPRA_URL.search(text):', 'if False:'),
    ('LV24 a control character in the lepra people text is accepted', PIPE, 'any(unicodedata.category(c) == "Cc" for c in text)', 'False'),
    ('LV25 a bidi or other format (Cf) character in the lepra people text is accepted', PIPE, 'any(unicodedata.category(c) == "Cf" for c in text)', 'False'),
    ('LV26 a Unicode space other than a plain one, or a line separator, in the lepra people text is accepted', PIPE, 'any(unicodedata.category(c) in LEPRA_LINE_BREAKS or (unicodedata.category(c) == "Zs" and c != " ") for c in text)', 'False'),
    ('LV29 a private-use or unassigned character in the lepra people text is accepted', PIPE, 'any(unicodedata.category(c) in LEPRA_UNASSIGNED for c in text)', 'False'),
    ('LV30 the banned wording is matched only with single plain spaces', PIPE, 'LEPRA_SEPARATORS.sub(" ", ', '('),
    ('LV31 apostrophes are no longer dropped before the ban check', PIPE, 'LEPRA_DROPPED = re.compile(r"[^a-z0-9\\s/_\\-\\u2010-\\u2015]")', 'LEPRA_DROPPED = re.compile(r"[^a-z0-9\\s/_\\-\\u2010-\\u2015\'\\u2019]")'),
    ('LV41 nothing is dropped before the ban check', PIPE, 'LEPRA_SEPARATORS.sub(" ", LEPRA_DROPPED.sub("", nfkc.replace("w/", "with ")))', 'LEPRA_SEPARATORS.sub(" ", nfkc.replace("w/", "with "))'),
    ('LV42 letters outside a-z survive the drop and hide the ban', PIPE, 'LEPRA_DROPPED = re.compile(r"[^a-z0-9\\s/_\\-\\u2010-\\u2015]")', 'LEPRA_DROPPED = re.compile(r"[^\\w\\s/_\\-\\u2010-\\u2015]")'),
    ('LV43 a space that NFKC adds inside a mark hides the ban', PIPE, 're.sub(r"\\s", "", unicodedata.normalize("NFKC", c))', 'unicodedata.normalize("NFKC", c)'),
    ('LV44 the old fixed apostrophe strip list is back', PIPE, [('LEPRA_DROPPED = re.compile(r"[^a-z0-9\\s/_\\-\\u2010-\\u2015]")\n', 'LEPRA_APOSTROPHES = re.compile(r"[\'\\u2018\\u2019\\u02bc\\u02bb\\u00b4`\\u2032\\u2033\\u2035\\uff07\\uff40]")\nLEPRA_APOSTROPHE_CATEGORIES = frozenset({"Lm", "Mn", "Pi", "Pf"})\n'), ('def lepra_ruled_out(text: str) -> bool:\n    nfkc = lepra_nfkc(text)\n    folded = LEPRA_SEPARATORS.sub(" ", LEPRA_DROPPED.sub("", nfkc.replace("w/", "with ")))', 'def lepra_strip_apostrophes(text: str) -> str:\n    return "".join(c for c in LEPRA_APOSTROPHES.sub("", text) if unicodedata.category(c) not in LEPRA_APOSTROPHE_CATEGORIES)\n\n\ndef lepra_ruled_out(text: str) -> bool:\n    nfkc = lepra_nfkc(text)\n    folded = LEPRA_SEPARATORS.sub(" ", lepra_strip_apostrophes(unicodedata.normalize("NFKC", lepra_strip_apostrophes(text)).casefold()).replace("w/", "with "))')], None),
    ('R181 the python -O guard is removed', PIPE, '    if not __debug__:\n        raise SystemExit("build_genesis_pack.py relies on assert checks; do not run it with python -O")\n', '', 'stale'),
    ('LV32 "skin disease" in the lepra people text is accepted', PIPE, '|skin disease")', '")'),
    ('LV33 the lepra ruling provenance is dropped from the build error', PIPE, 'ruled out by {LEPRA_RULING}', 'ruled out'),
    ('N3 the Kotlin name guard matches only ASCII spaces in the pending phrase', 'app/src/test/java/com/latinpoc/learner/ScribaRound5NotesTest.kt', '[\\p{IsWhite_Space}_-]++', '[\\s_-]++'),
    ('LV35 the banned wordings are checked before NFKC folding', PIPE, 're.sub(r"\\s", "", unicodedata.normalize("NFKC", c))', 'c'),
    ('LV36 the banned wordings are checked case-sensitively', PIPE, 'unicodedata.normalize("NFKC", c)) for c in text).casefold()', 'unicodedata.normalize("NFKC", c)) for c in text)'),
    ('LV37 "w/" is not read as "with"', PIPE, 'nfkc.replace("w/", "with ")', 'nfkc'),
    ('LV38 hyphens, slashes and underscores are not folded to spaces', PIPE, 'LEPRA_SEPARATORS = re.compile(r"[\\s/_\\-\\u2010-\\u2015]+")', 'LEPRA_SEPARATORS = re.compile(r"\\s+")'),
    ('LV39 tsara-at spellings other than tsaraat are accepted', PIPE, 'LEPRA_TSARAAT = re.compile(r"t[sz]ara+th?")', 'LEPRA_TSARAAT = re.compile(r"tsaraat")'),
    ('LV40 letters inside the parenthesis are not compacted before the tsara-at check', PIPE, 're.sub(r"[^a-z]", "", inner)', 'inner'),
    ('N5 the Kotlin name guard repeats an alternation and overflows on long runs of spaces', 'app/src/test/java/com/latinpoc/learner/ScribaRound5NotesTest.kt', '[\\p{IsWhite_Space}_-]++', '(?:(?U:\\s)|[_-])+'),
    ('LV27 a ruled-out tsara-at parenthesis or "person with leprosy" in the lepra people text is accepted', PIPE, '    if lepra_ruled_out(text):', '    if False:'),
    ('LV28 a lepra people note skips the text checks', PIPE, 'return lepra_gloss(row["proposedPrimary"]), lepra_gloss(row["note"]) if row["note"] else None', 'return lepra_gloss(row["proposedPrimary"]), row["note"] or None'),
    ('LV13 lepra people primaries skip the text checks', PIPE, 'return lepra_gloss(row["proposedPrimary"]), lepra_gloss(row["note"])', 'return row["proposedPrimary"], lepra_gloss(row["note"])'),
    ('LV14 lepra people wording edited in the Scriba file without updating the pin', 'tools/pipeline/data/leviticus_scriba_final.json', '"proposedPrimary": "leprosy"', '"proposedPrimary": "skin disease"'),
    ('T07 the pending-review guard only catches a single space or hyphen', 'tools/pipeline/user_notes.py', 'pending[\\s_-]+(?:james|review)', 'pending[- ](?:james|review)'),
    ('T08 the name guard drops James and Kelly', 'tools/pipeline/user_notes.py', 'balance and qa|james|kelly|', 'balance and qa|'),
    ('LV11 Scriba rows not applied to their tokens', PIPE, 'gid, how = scriba_id, "scriba"', 'how = "scriba"'),
    ('LV12 Hebrew-check rows not marked', PIPE, 'LEVITICUS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else LEVITICUS_SOURCE', 'LEVITICUS_SOURCE'),
    ('LV15 a Scriba key that names a Genesis/Exodus id overwrites it', PIPE, 'own = key if key not in taken else f"{key}_lev"', 'own = key'),
    ('LV07 Leviticus listed before Exodus in the catalog', PIPE, '                "osis": "Lev",\n                "title": "Leviticus",\n                "division": "Pentateuch",\n                "order": 2,', '                "osis": "Lev",\n                "title": "Leviticus",\n                "division": "Pentateuch",\n                "order": 0,'),
    ('LV08 Leviticus never reuses an earlier gloss', PIPE, 'return only, "reused"', 'return f"stub:{key}", "stub"'),
    ('NM01 Numbers reuses a verse-bound Hebrew-check gloss', PIPE, '            and known["source"] not in VERSE_BOUND_SOURCES\n', ''),
    ('NM02 a Numbers row status other than final is accepted', PIPE, 'if unknown:\n        raise ValueError(f"unknown Numbers', 'if False:\n        raise ValueError(f"unknown Numbers'),
    ('NM03 the Num 35:1 campestribus correction is dropped', PIPE, 'NUMBERS_LATIN_FIXES = {(35, 1): ("in campes tribus Moab", "in campestribus Moab")}', 'NUMBERS_LATIN_FIXES = {}'),
    ('NM04 Num 7:31 takes eng-dra 7:34 instead of 7:6', PIPE, '(7, 6) if v == 31 else (7, v + 3)', '(7, v + 3)'),
    ('NM05 the Num 7:49 flour fix is dropped', PIPE, '(("full of hour tempered", "full of flour tempered", 1), ("sides", "sicles", 2),)', '(("sides", "sicles", 2),)'),
    ('NM06 the curated Num 7:13 text is dropped', PIPE, 'NUMBERS_DOUAY_REMAP, NUMBERS_CURATED_CHALLONER)', 'NUMBERS_DOUAY_REMAP, {})'),
    ('NM07 the campestribus patch is not applied to the Scriba rows', PIPE, 'if not any(row["glossKey"] in removed for row in rows):', 'if True:'),
    ('NM08 Numbers Hebrew-check rows not marked', PIPE, 'NUMBERS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else NUMBERS_SOURCE', 'NUMBERS_SOURCE'),
    ('NM09 a Scriba key that names an earlier id overwrites it', PIPE, 'own = key if key not in taken else f"{key}{suffix}"', 'own = key'),
    ('NM10 Numbers Scriba notes dropped', PIPE, 'NUMBERS_SOURCE\n            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE)', 'NUMBERS_SOURCE\n            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, scriba_v0119.NOTE)'),
    ('NM11 the Leviticus book version is not pinned', PIPE, '"Lev": "0.1.24-poc"', '"Lev": "0.1.23-poc"'),
    ('NM12 Numbers listed before Leviticus in the catalog', PIPE, '                "title": "Numbers",\n                "division": "Pentateuch",\n                "order": 3,', '                "title": "Numbers",\n                "division": "Pentateuch",\n                "order": 2,'),
    ('NM13 Numbers has no display title', 'app/src/main/java/com/latinpoc/learner/data/BookTitles.kt', '"Num" to "Numbers"', '"Num" to "Num"'),
    ('NM14 a Numbers row reuses an older id even with its own note', PIPE, '            and note in (None, known.get("note"))\n        ):', '        ):'),
    ('NM16 the Num 3:47 sides-to-sicles fix is dropped', PIPE, '    (3, 47): (("sides", "sicles", 1),),\n', ''),
    ('NM17 the Num 7:85 sicles fix is dropped', PIPE, '    (7, 85): (("sides", "sicles", 3),),\n', ''),
    ('NM18 the Douay fix no longer checks its occurrence count', PIPE, 'assert len(whole_word.findall(text)) == expected, (c, v, wrong, text)', 'assert True'),
    ('NM19 the Douay fix also rewrites inside longer words', PIPE, 'whole_word = re.compile(rf"(?<!\\w){re.escape(wrong)}(?!\\w)")', 'whole_word = re.compile(re.escape(wrong))'),
    ('NM20 Num 5:2 leprosum keeps "leprous (one)"', PIPE, 'NUMBERS_GLOSS_FIXES = {"curated:leprosum": ("leprous (one)", "leprous person")}', 'NUMBERS_GLOSS_FIXES = {}'),
    ('NM21 the Numbers gloss fix no longer checks the row it replaces', PIPE, 'assert primary == wrong, (row["glossKey"], primary)', 'assert True'),
    ('NM22 the reuse map offers ids whose wording differs', PIPE, 'NUMBERS_KEY_REUSE.open(encoding="utf-8", newline="") as f:\n        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}', 'NUMBERS_KEY_REUSE.open(encoding="utf-8", newline="") as f:\n        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f)}'),
    ('NM23 only Exodus Hebrew-check glosses are verse-bound', PIPE, 'frozenset({user_notes.HEBREW_CHECK_SOURCE, LEVITICUS_HEBREW_SOURCE, NUMBERS_HEBREW_SOURCE,', 'frozenset({user_notes.HEBREW_CHECK_SOURCE, NUMBERS_HEBREW_SOURCE,'),
    ('NM24 a Numbers row reuses an Exodus per-verse amendment id', PIPE, '            and not AMEND_ID.match(candidate)\n            and known["primary"] == primary\n            and note in', '            and known["primary"] == primary\n            and note in'),
    ('NM25 the Numbers row-count pin before the patch is dropped', PIPE, '    assert len(rows) == NUMBERS_SCRIBA_ROWS, len(rows)\n    patch =', '    patch ='),
    ('NM26 the Num 1:44 era-to-are fix is dropped', PIPE, '    (1, 44): (("era", "are", 1),),\n', ''),
    ('NM27 the Num 9:6 men-to-man fix is dropped', PIPE, '    (9, 6): (("men", "man", 1),),\n', ''),
    ('NM28 the Num 11:9 capital-And fix is dropped', PIPE, '    (11, 9): (("and", "And", 1),),\n', ''),
    ('NM29 the Num 28:6 stray full stop fix is dropped', PIPE, '    (28, 6): (("sweet.", "sweet", 1),),\n', ''),
    ('NM30 the second Num 25:14 fix is dropped', PIPE, ', ("prince the", "prince of the", 1)', ''),
    ('NM31 the Num 33:38 stray W fix is dropped', PIPE, '    (33, 38): (("W the", "the", 1),),\n', ''),
    ('NM32 the Num 15:6 hour-to-flour fix is dropped', PIPE, '    (15, 6): (("hour", "flour", 1),),\n', ''),
    ('NM15 Numbers glosses dropped from the catalog total', PIPE, '"glossHits": gloss_hits + sum(b["tokens"] - b["glossStubTokens"] for b in later_books),', '"glossHits": gloss_hits + sum(b["tokens"] - b["glossStubTokens"] for b in later_books[:2]),'),
    ('DG01 a Genesis source-table entry is dropped', PIPE, '(18, 3): (18, 4), ', ''),
    ('DG02 a Genesis source-table entry points one verse off', PIPE, '(41, 8): (41, 10)', '(41, 8): (41, 9)'),
    ('DG03 Lev 1:2 takes its neighbour 1:3', PIPE, '    src = DOUAY_SOURCES[book].get((c, v), (c, v))\n', '    src = DOUAY_SOURCES[book].get((c, v), (c, v + 1) if (book, c, v) == ("Lev", 1, 2) else (c, v))\n'),
    ('DG04 the guard no longer needs the same verse to score highest', PIPE, ' and same == max(scores.values())', ''),
    ('DG05 the drbo pin hash is edited', PIPE, 'DRBO_DOUAY_SHA256 = "68c2342601', 'DRBO_DOUAY_SHA256 = "68c2342602'),
    ('DG06 the Gen 2:5 OCR fix is dropped', PIPE, '    (2, 5): (("spring", "sprung", 1),),\n', ''),
    ('DG07 the Gen 12:16 style fix is dropped', PIPE, '    (12, 16): (("menservants", "men servants", 1),),\n', ''),
    ('DG08 the Lev 14:36 line-break fix is dropped', PIPE, '(14, 36): (("after- wards", "afterwards", 1),),\n', ''),
    ('DG09 the same-verse threshold is lowered', PIPE, 'DOUAY_SAME_VERSE_OVERLAP = 0.9', 'DOUAY_SAME_VERSE_OVERLAP = 0.5'),
    ('DG10 the Genesis style table is not applied', PIPE, '"Gen": (GENESIS_DOUAY_FIXES, GENESIS_DOUAY_STYLE_FIXES)', '"Gen": (GENESIS_DOUAY_FIXES,)'),
    ('DG11 the Exodus style table is not applied', PIPE, '"Exo": (EXODUS_DOUAY_FIXES, EXODUS_DOUAY_STYLE_FIXES)', '"Exo": (EXODUS_DOUAY_FIXES,)'),
    ('DP01 a missing Gen/Exo/Lev verse returns a placeholder', PIPE, '        raise ValueError(f"eng-dra has no text for {book}.{c}.{v} (source {src})")', '        return "[English underlay missing — check versification]", "Douay-Rheims Challoner (eng-dra)", []'),
    ('DP02 the guard dummy check is case-sensitive', PIPE, 'DOUAY_PLACEHOLDER = re.compile(r"(?i)dummy', 'DOUAY_PLACEHOLDER = re.compile(r"dummy'),
    ('DP03 the missing-gap assert is removed', PIPE, '        assert not [g for g in pack["meta"].get("gaps", []) if g.get("resolution") == "missing"], osis\n', ''),
    ('DP04 a capitalised Dummy eng-dra verse is let through', PIPE, '    if not text or text.lower().startswith("dummy"):\n        raise ValueError(f"eng-dra has no text for {book}.{c}.{v} (source {src})")', '    if not text or text.startswith("dummy"):\n        raise ValueError(f"eng-dra has no text for {book}.{c}.{v} (source {src})")'),
    ('DP05 the Exo 9:21 drbo restore is removed', PIPE, '        (9, 21): "But he that regarded not the word of the Lord, left his servants and his cattle in the fields:",\n', ''),
    ('DP06 a missing Numbers verse returns a placeholder', PIPE, '        raise ValueError(f"eng-dra has no text for {book}.{c}.{v} (source {src_cv})")', '        return "[English underlay missing — check versification]", "Douay-Rheims Challoner (eng-dra)", gaps'),
    ('NM33 the Num 14:38 Latin-review fix is dropped', PIPE, '    (14, 38): (("Josue .the", "Josue. the", 1),),\n', ''),
    ('J07 null-message error never reaches the UI', 'app/src/main/java/com/latinpoc/learner/navigation/NavGraph.kt', '.onFailure { err = LoadUiCopy.errorDetail(it) }', '.onFailure { }'),
    ('DT01 Deut 1:5 does not take eng-dra 1:7', PIPE, '    (1, 5): (1, 7),\n', ''),
    ('DT02 Deut 1:41 does not take the displaced eng-dra 1:6', PIPE, '    (1, 41): (1, 6),\n', ''),
    ('DT03 the Deut chapter 11 shift is dropped', PIPE, '    **{(11, v): (11, v + 1) for v in range(7, 32)},\n', ''),
    ('DT04 the Deut chapter 26 shift starts one verse late', PIPE, 'for v in range(8, 20)}', 'for v in range(9, 20)}'),
    ('DT05 the stray "l " of Deut 1:41 stays', PIPE, '    (1, 41): (("l And", "And", 1),),\n', ''),
    ('DT06 the Deut 1:43 restore is dropped', PIPE, '        (1, 43): "I spoke,', '        (1, 42): "I spoke,'),
    ('DT07 the Deut 11:32 restore is dropped', PIPE, '        (11, 32): "See therefore', '        (11, 31): "See therefore'),
    ('DT08 the Deut 26:7 restore is dropped', PIPE, '        (26, 7): "And we cried', '        (26, 6): "And we cried'),
    ('DT09 the Deut 23:4 OCR fix is dropped', PIPE, '    (23, 4): (("hand", "and", 1),),\n', ''),
    ('DT10 the Deut 14:1 no-to-nor fix is dropped', PIPE, '    (14, 1): (("no,", "nor", 1),),\n', ''),
    ('DT11 the Deut style table is not applied', PIPE, '"Deut": (DEUTERONOMY_DOUAY_FIXES, DEUTERONOMY_DOUAY_STYLE_FIXES)', '"Deut": (DEUTERONOMY_DOUAY_FIXES,)'),
    ('DT12 the Deut 4:6 fulfil fix is dropped', PIPE, '    (4, 6): (("fulfil", "fulfill", 1),),\n', ''),
    ('DT13 the Deut 14:25 spacing fix is dropped', PIPE, '    (14, 25): (("choose :", "choose:", 1),),\n', ''),
    ('DT14 the Deut gloss file hash pin is edited', PIPE, 'DEUTERONOMY_SCRIBA_SHA256 = "862731a840', 'DEUTERONOMY_SCRIBA_SHA256 = "862731a841'),
    ('DT15 the Deut gloss file hash is not checked', PIPE, '    assert hashlib.sha256(raw).hexdigest() == DEUTERONOMY_SCRIBA_SHA256, DEUTERONOMY_SCRIBA_FINAL\n', ''),
    ('DT16 the Deut row-count pin is edited', PIPE, 'DEUTERONOMY_SCRIBA_ROWS = 4789', 'DEUTERONOMY_SCRIBA_ROWS = 4788'),
    ('DT17 the Deut row-status check is dropped', PIPE, '        raise ValueError(f"unknown Deuteronomy row status: {sorted(unknown)}")\n', '        pass\n'),
    ('DT18 Deut ships at the Numbers version', PIPE, '"Deut": "0.1.25-poc", "Josh"', '"Deut": "0.1.24-poc", "Josh"'),
    ('DT19 versionCode is not bumped', 'app/build.gradle.kts', 'versionCode = 31', 'versionCode = 30'),
    ('DT20 Deut lepra rows skip the lepra check', PIPE, '    for row in rows:\n        primary, note = scriba_row_text(row)\n        if row["glossKey"] in DEUTERONOMY_GLOSS_FIXES:', '    for row in rows:\n        primary, note = row["proposedPrimary"], row["note"] or None\n        if row["glossKey"] in DEUTERONOMY_GLOSS_FIXES:'),
    ('DT21 Deut Hebrew-check rows not marked', PIPE, 'DEUTERONOMY_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else DEUTERONOMY_SOURCE', 'DEUTERONOMY_SOURCE'),
    ('DT22 Numbers Hebrew-check glosses are not verse-bound', PIPE, 'LEVITICUS_HEBREW_SOURCE, NUMBERS_HEBREW_SOURCE, "curated', 'LEVITICUS_HEBREW_SOURCE, "curated'),
    ('DT23 Deut collisions take the Numbers suffix', PIPE, 'gloss_ids, scriba_keys, "_deut")', 'gloss_ids, scriba_keys, "_num")'),
    ('DT24 Deut sits at catalog order 5', PIPE, '                "order": 4,\n', '                "order": 5,\n'),
    ('DT25 Deut has no display title', 'app/src/main/java/com/latinpoc/learner/data/BookTitles.kt', '"Deut" to "Deuteronomy"', '"Deut" to "Deut"', 'jvm'),
    ('DT26 the python -O guard sits only in main()', PIPE, [('def build(out_root: Path = ROOT):\n    if not __debug__:\n        raise SystemExit("build_genesis_pack.py relies on assert checks; do not run it with python -O")\n', 'def build(out_root: Path = ROOT):\n'), ('def main() -> None:\n', 'def main() -> None:\n    if not __debug__:\n        raise SystemExit("build_genesis_pack.py relies on assert checks; do not run it with python -O")\n')], None, 'stale'),
    ('DT27 the re-exec drops -O', PIPE, '*["-O"] * sys.flags.optimize, ', '', 'stale'),
    ('DT28 Deut verse ids use the code Deu', PIPE, 'vid = f"Deut.{c}.{v}"', 'vid = f"Deu.{c}.{v}"'),
    ('DT29 the drbo extractor drops Deuteronomy', 'tools/pipeline/extract_drbo_douay.py', '("Deut", 5, 34), ', '', 'stale'),
    ('DT30 the Deut source table also lists the restored 1:43', PIPE, 'for v in (*range(6, 41), 42, 44, 45, 46)}', 'for v in (*range(6, 41), 42, 43, 44, 45, 46)}'),
    ('BK01 Joshua review file pin edited', PIPE, 'JOSHUA_SCRIBA_SHA256 = "207ffc25', 'JOSHUA_SCRIBA_SHA256 = "207ffc26'),
    ('BK02 Judges review file pin edited', PIPE, 'JUDGES_SCRIBA_SHA256 = "be6c14c3', 'JUDGES_SCRIBA_SHA256 = "be6c14c4'),
    ('BK03 Ruth review file pin edited', PIPE, 'RUTH_SCRIBA_SHA256 = "1205dbd9', 'RUTH_SCRIBA_SHA256 = "1205dbd8'),
    ('BK04 1 Kings review file pin edited', PIPE, 'FIRST_KINGS_SCRIBA_SHA256 = "4312863d', 'FIRST_KINGS_SCRIBA_SHA256 = "4312863e'),
    ('BK05 2 Kings review file pin edited', PIPE, 'SECOND_KINGS_SCRIBA_SHA256 = "dbe1e290', 'SECOND_KINGS_SCRIBA_SHA256 = "dbe1e291'),
    ('BK06 Joshua Douay fix dropped', PIPE, '    (1, 9): (("end", "and", 1),),\n', ''),
    ('BK07 Judges Douay fix dropped', PIPE, '    (1, 24): (("Shew", "shew", 1),),\n    (3, 19)', '    (3, 19)'),
    ('BK08 Ruth Douay fix dropped', PIPE, '    (2, 19): (("to day", "today", 1),),\n}', '}'),
    ('BK09 1 Kings Douay fix dropped', PIPE, '    (2, 28): (("sitar,", "altar,", 1),),\n', ''),
    ('BK10 2 Kings Douay fix dropped', PIPE, '    (3, 21): (("bad", "had", 1),),\n', ''),
    ('BK11 2 Kings style fix dropped', PIPE, '    (6, 20): (("to day,", "today,", 1),),\n', ''),
    ('BK12 2Sam 5:10 restore edited', PIPE, 'And he went on prospering and growing up', 'And he went on prospering and growing'),
    ('BK13 Judg and Ruth versions collapsed', PIPE, '"Judg": "0.1.27-poc", "Ruth": "0.1.28-poc"', '"Judg": "0.1.27-poc", "Ruth": "0.1.27-poc"'),
    ('BK14 1Sam ships at the Ruth version', PIPE, '"1Sam": "0.1.29-poc"', '"1Sam": "0.1.28-poc"'),
    ('BK15 2Sam 13:39 not joined', PIPE, '= {"2Sam": {(13, 39): (13, 38)}}', '= {"2Sam": {}}'),
    ('BK16 joined verse loses its joinedWith marker', PIPE, 'return {"joinedWith": f"{book}.{host[0]}.{host[1]}"} if host else {}', 'return {}'),
    ('BK17 guard accepts a joined verse that repeats the English', PIPE, '== ("", host), verse["id"]', '== (verse["english"]["text"], host), verse["id"]'),
    ('BK18 2Sam scribe id keeps the agent name', PIPE, 'SECOND_KINGS_IDS = {"curated:scriba_2sam": "curated:scribe_2sam"}', 'SECOND_KINGS_IDS = {}'),
    ('BK19 the scribe definition exemption applies under any id', 'tools/pipeline/user_notes.py', 'if (gloss.get("id"), field) not in AGENT_EXEMPT_FIELDS or gloss.get(field) != AGENT_EXEMPT_FIELDS[(gloss.get("id"), field)]', 'if field not in {f for _, f in AGENT_EXEMPT_FIELDS} or gloss.get(field) != AGENT_EXEMPT_FIELDS.get((gloss.get("id"), field), AGENT_EXEMPT_FIELDS[("curated:scribe_2sam", "definition")])'),
    ('BK20 name guard skips the definition', 'tools/pipeline/user_notes.py', 'for field in ("primary", "definition", "note", "source")', 'for field in ("primary", "note", "source")'),
    ('BK21 the scribe definition exemption ignores the exact text', 'tools/pipeline/user_notes.py', 'or gloss.get(field) != AGENT_EXEMPT_FIELDS[(gloss.get("id"), field)]', 'or False'),
    ('BK22 2 Kings reuse map read without newline handling', PIPE, 'with SECOND_KINGS_KEY_REUSE.open(encoding="utf-8", newline="") as f:', 'with SECOND_KINGS_KEY_REUSE.open(encoding="utf-8") as f:'),
    ('BK23 Verse screen drops the joined line', 'app/src/main/java/com/latinpoc/learner/data/DouayCopy.kt', 'english.joinedWith?.let {', '(null as String?)?.let {'),
]

def backup():
    d = tempfile.mkdtemp(prefix='scriba_mut_backup_')
    try:
        for rel in GENERATED:
            src = os.path.join(ROOT, rel); dst = os.path.join(d, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copytree(src, dst) if os.path.isdir(src) else shutil.copy2(src, dst)
    except BaseException:
        shutil.rmtree(d, ignore_errors=True)
        raise
    return d

def restore(d):
    for rel in GENERATED:
        src = os.path.join(d, rel); dst = os.path.join(ROOT, rel)
        if os.path.isdir(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst) if os.path.isdir(src) else shutil.copy2(src, dst)

CHILD = None
RUN_TMP = None
NOT_FOUND = []

def kill_child_group():
    if CHILD is not None and CHILD.poll() is None:
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(CHILD.pid, sig)
            except ProcessLookupError:
                break
            try:
                CHILD.wait(timeout=5)
                break
            except subprocess.TimeoutExpired:
                continue

def run(cmd):
    global CHILD
    env = dict(os.environ, TMPDIR=RUN_TMP) if RUN_TMP else None
    CHILD = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             start_new_session=True, env=env)
    try:
        out, err = CHILD.communicate()
    except BaseException:
        kill_child_group()
        raise
    finally:
        rc = CHILD.returncode
        CHILD = None
    return subprocess.CompletedProcess(cmd, rc, out, err)

def terminate(signum, frame):
    kill_child_group()
    raise SystemExit(128 + signum)

def run_mutants(only, bk):
    for name, rel, a, b, *flags in MUTANTS:
        if only and name.split()[0] not in only:
            continue
        path = os.path.join(ROOT, rel)
        orig = open(path).read()
        edits = a if isinstance(a, list) else [(a, b)]
        if any(x not in orig for x, _ in edits):
            print(f'{name}: PATTERN NOT FOUND', flush=True); NOT_FOUND.append(name); continue
        killers = []
        try:
            mutated = orig
            for x, y in edits:
                mutated = mutated.replace(x, y, 1)
            open(path, 'w').write(mutated)
            if rel.startswith('tools/'):
                if 'stale' not in flags:
                    r = run(['python3', 'tools/pipeline/build_genesis_pack.py'])
                    if r.returncode != 0:
                        killers.append('pipeline crashed')
                r = run(['python3', '-m', 'unittest', 'discover', '-s', 'tools/pipeline', '-p', 'test_*.py'])
                if r.returncode != 0:
                    killers += ['py:' + m for m in sorted(set(re.findall(r'^(?:FAIL|ERROR): (\w+)', r.stderr, re.M)))]
            if not killers or 'jvm' in flags:
                r = run(['./gradlew', '--offline', 'testDebugUnitTest', '--console=plain', '--continue'])
                txt = r.stdout + r.stderr
                if re.search(r'^e: ', txt, re.M):
                    killers.append('COMPILE ERROR')
                else:
                    killers += ['jvm:' + c + '.' + t for c, t in sorted(set(re.findall(r'^(\w+) > (\S+) FAILED', txt, re.M)))]
        finally:
            open(path, 'w').write(orig)
            restore(bk)
        print(f'{name}: ' + ('KILLED by ' + ', '.join(killers) if killers else 'SURVIVED'), flush=True)

if __name__ == '__main__':
    signal.signal(signal.SIGTERM, terminate)
    RUN_TMP = tempfile.mkdtemp(prefix='scriba_mut_tmp_')
    bk = None
    try:
        bk = backup()
        run_mutants(sys.argv[1:], bk)
        restore(bk)
    except BaseException:
        if bk is not None:
            try:
                restore(bk)
            except BaseException:
                print(f'restore failed; the backup is kept at {bk}', file=sys.stderr, flush=True)
                shutil.rmtree(RUN_TMP, ignore_errors=True)
                raise
            shutil.rmtree(bk, ignore_errors=True)
        shutil.rmtree(RUN_TMP, ignore_errors=True)
        raise
    shutil.rmtree(bk, ignore_errors=True)
    shutil.rmtree(RUN_TMP, ignore_errors=True)
    sys.exit(1 if NOT_FOUND else 0)
