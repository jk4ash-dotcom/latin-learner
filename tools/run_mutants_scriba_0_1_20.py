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
GENERATED = ['app/src/main/assets/data', 'app/src/test/resources/data', 'reports/pack_genesis_0.1.0.json',
             'reports/pack_genesis_0.1.20.json']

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
    ('G03 probable not marked', SCR, 'PROBABLE_NOTE if probable else NOTE', 'NOTE'),
    ('G04 proper names not applied', SCR, 'for keys, primary in NAMES:', 'for keys, primary in []:'),
    ('G05 Gen.4.13 major gets the elder gloss', SCR, '("Gen.4.13", "major"): "major_greater",', '("Gen.4.13", "major"): "major_greater_elder",'),
    ('G06 generum override leaks to 30.36', SCR, '("Gen.19.12", "generum"): "generum_son_in_law",',
     '("Gen.19.12", "generum"): "generum_son_in_law", ("Gen.30.36", "generum"): "generum_son_in_law",'),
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
    ('J01 catalog version not pinned', PIPE, 'PACK_VERSION = "0.1.20-poc"', 'PACK_VERSION = "0.1.21-poc"'),
    ('J02 catalog glosses total off by one', PIPE, '"glosses": len(gloss_ids),', '"glosses": len(gloss_ids) + 1,', 'jvm'),
    ('J03 phonetic-pending copy names the reviewer', 'app/src/main/java/com/latinpoc/learner/data/GlossDisplay.kt', '" · pending review"', '" · pending Scriba"'),
    ('J04 stub copy names the reviewer', 'app/src/main/java/com/latinpoc/learner/data/GlossDisplay.kt', '"Stub — pending review (Whitaker miss)."', '"Stub — pending Scriba (Whitaker miss)."'),
    ('J05 About phonetics copy names the reviewer', ABOUT_SCREEN, 'Pronunciations are reviewed for accuracy.', 'Scriba accuracy-gates vocalizations.'),
    ('J06 stub primary names the reviewer', PIPE, '"primary": "[pending review — Whitaker miss]",', '"primary": "[pending Scriba — Whitaker miss]",'),
    ('K01 final stubs not applied', SCR, 'for key, row in round4_final_stubs().items():', 'for key, row in {}.items():', 'jvm'),
    ('K02 duxit 26:34 loses its own gloss', SCR, '    ("Gen.26.34", "duxit"): "duxit_took_wives",\n', '', 'jvm'),
    ('K03 gloss notes not sanitized', PIPE, 'user_notes.sanitize(gloss_ids)\n    gloss_ids = dict(sorted', 'gloss_ids = dict(sorted', 'jvm'),
    ('K04 developer markers left in notes', 'tools/pipeline/user_notes.py', 'NEVER|NOT|Unshippable|Fill stub|Prefer|', 'NOT|'),
    ('K05 reviewer named in pack meta', PIPE, '"note": "Documented POC scheme: ecclesiastical', '"note": "Scriba accuracy-gate required. Documented POC scheme: ecclesiastical', 'jvm'),
    ('K06 review version back in notes', SCR, 'NOTE = "Corrected per review; Gloss', 'NOTE = "Corrected per review v0.1.19; Gloss', 'jvm'),
    ('K07 ensureGlosses ignores the injected dispatcher', 'app/src/main/java/com/latinpoc/learner/data/PackRepository.kt', 'suspend fun ensureGlosses(): Map<String, Gloss> = withContext(io) {', 'suspend fun ensureGlosses(): Map<String, Gloss> = withContext(Dispatchers.IO) {'),
    ('K08 ensureBook ignores the injected dispatcher', 'app/src/main/java/com/latinpoc/learner/data/PackRepository.kt', 'suspend fun ensureBook(book: String): Pack = withContext(io) {', 'suspend fun ensureBook(book: String): Pack = withContext(Dispatchers.IO) {'),
    ('K09 pending suffix dropped from the verse sheet', 'app/src/main/java/com/latinpoc/learner/data/GlossDisplay.kt', '" · pending review"', '""'),
    ('K10 sample glosses ordered by hash', PIPE, 'for gid in sorted(sample_gloss_ids) if gid in gloss_map}', 'for gid in sample_gloss_ids if gid in gloss_map}'),
    ('J07 null-message error never reaches the UI', 'app/src/main/java/com/latinpoc/learner/navigation/NavGraph.kt', '.onFailure { err = LoadUiCopy.errorDetail(it) }', '.onFailure { }'),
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

def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)

def terminate(signum, frame):
    raise SystemExit(128 + signum)

def run_mutants(only, bk):
    for name, rel, a, b, *flags in MUTANTS:
        if only and name.split()[0] not in only:
            continue
        path = os.path.join(ROOT, rel)
        orig = open(path).read()
        if a not in orig:
            print(f'{name}: PATTERN NOT FOUND', flush=True); continue
        open(path, 'w').write(orig.replace(a, b, 1))
        killers = []
        try:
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
    bk = backup()
    try:
        run_mutants(sys.argv[1:], bk)
    finally:
        shutil.rmtree(bk, ignore_errors=True)
