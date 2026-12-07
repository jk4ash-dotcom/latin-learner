#!/usr/bin/env python3
"""Scriba v0.1.19 batch mutants. Each is applied alone; for pipeline mutants the pack is regenerated,
then the Python tests and the JVM tests run. Sources, assets and reports are restored afterwards.
Usage: JAVA_HOME=... ANDROID_HOME=... tools/run_mutants_scriba_0_1_20.py [ID ...]"""
import os, re, shutil, subprocess, sys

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
]

def backup():
    d = '/tmp/scriba_mut_backup'
    shutil.rmtree(d, ignore_errors=True)
    for rel in GENERATED:
        src = os.path.join(ROOT, rel); dst = os.path.join(d, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copytree(src, dst) if os.path.isdir(src) else shutil.copy2(src, dst)
    return d

def restore(d):
    for rel in GENERATED:
        src = os.path.join(d, rel); dst = os.path.join(ROOT, rel)
        if os.path.isdir(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst) if os.path.isdir(src) else shutil.copy2(src, dst)

def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)

only = sys.argv[1:]
bk = backup()
for name, rel, a, b in MUTANTS:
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
            r = run(['python3', 'tools/pipeline/build_genesis_pack.py'])
            if r.returncode != 0:
                killers.append('pipeline crashed')
            r = run(['python3', '-m', 'unittest', 'tools/pipeline/test_scriba_v0119.py'])
            if r.returncode != 0:
                killers += ['py:' + m for m in sorted(set(re.findall(r'^(?:FAIL|ERROR): (\w+)', r.stderr, re.M)))]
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
