#!/usr/bin/env python3
"""Apply each v0.1.20 mutant alone, run the JVM tests, report KILLED/SURVIVED. Restores the source after each run.
Usage: JAVA_HOME=... ANDROID_HOME=... tools/run_mutants_0_1_20.py [ID ...]"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = 'app/src/main/java/com/latinpoc/learner/'
PR, NG, CL, LA, RC = (J + 'data/PackRepository.kt', J + 'navigation/NavGraph.kt', J + 'CatalogLoader.kt',
                      J + 'LatinApp.kt', J + 'RunCatchingCancellable.kt')

MUTANTS = [
    ('P01 allow absolute path', PR, 'path.startsWith("/") || ', ''),
    ('P02 allow backslash', PR, "'\\\\' in path || ", ''),
    ('P03 allow .. segment', PR, ' || path.split(\'/\').any { it == ".." }', ''),
    ('P04 safe-path check not applied', PR, '                .onEach(::requireSafeAssetPath)\n', ''),
    ('C01 size cap not enforced', PR, 'if (out.size() + n > maxBytes) throw AssetTooLargeException(maxBytes)', ''),
    ('C02 size cap off by one', PR, 'out.size() + n > maxBytes', 'out.size() + n >= maxBytes'),
    ('C03 size error loses the path', PR, 'throw AssetTooLargeException(e.maxBytes, path)', 'throw e'),
    ('C04 size error falls through to next candidate', PR, 'throw AssetTooLargeException(e.maxBytes, path)', 'last = e'),
    ('T01 books published by in-place mutation', PR,
     ['    @Volatile\n    private var books: Map<String, LoadedBook> = initialBooks',
      'books = books + (book to LoadedBook(pack, BookIndex.from(pack)))'],
     ['    private val books: MutableMap<String, LoadedBook> = HashMap(initialBooks)',
      'books[book] = LoadedBook(pack, BookIndex.from(pack))']),
    ('L1a LatinApp.loadError stubbed', LA, 'val loadError get() = catalog.loadError',
     'val loadError get() = kotlinx.coroutines.flow.MutableStateFlow<String?>(null)'),
    ('L1b NavGraph drops loadError', NG, 'LoadUiState.from(repo, loadError)', 'LoadUiState.from(repo, null)'),
    ('L1c LatinApp ignores loadRepository seam', LA, '{ loadRepository() }', '{ PackRepository.load(this@LatinApp) }'),
    ('L2 verse screen drops ensureGlosses retry', NG, '                    ready.ensureGlosses()\n', ''),
    ('M12a load() does not cache', PR, 'fromCatalog(opener, Dispatchers.IO).also { instance = it }', 'fromCatalog(opener, Dispatchers.IO)'),
    ('M12b load() skips locked re-check', PR, '                    instance ?: run {', '                    run {'),
    ('N4a helper swallows cancellation', RC, '    } catch (e: CancellationException) {\n        throw e\n', '    } catch (e: CancellationException) {\n        Result.failure(e)\n'),
    ('N4b CatalogLoader load uses plain runCatching', CL, 'runCatchingCancellable { load() }', 'runCatching { load() }'),
    ('N4c CatalogLoader warm-up uses plain runCatching', CL, 'runCatchingCancellable { repo.ensureGlosses() }', 'runCatching { repo.ensureGlosses() }'),
    ('N4d NavGraph verse effect uses plain runCatching', NG, '                runCatchingCancellable {\n                    ready.ensureBook(book)', '                runCatching {\n                    ready.ensureBook(book)'),
]

only = sys.argv[1:]
not_found = []
for name, rel, a, b in MUTANTS:
    if only and name.split()[0] not in only:
        continue
    path = os.path.join(ROOT, rel)
    orig = open(path).read()
    pairs = list(zip(a, b)) if isinstance(a, list) else [(a, b)]
    if any(x not in orig for x, _ in pairs):
        print(f'{name}: PATTERN NOT FOUND', flush=True)
        not_found.append(name)
        continue
    mutated = orig
    for x, y in pairs:
        mutated = mutated.replace(x, y, 1)
    open(path, 'w').write(mutated)
    try:
        r = subprocess.run(['./gradlew', '--offline', 'testDebugUnitTest', '--console=plain', '--continue'],
                           cwd=ROOT, capture_output=True, text=True)
    finally:
        open(path, 'w').write(orig)
    txt = r.stdout + r.stderr
    if re.search(r'^e: ', txt, re.M):
        res = 'COMPILE ERROR'
    else:
        failed = sorted(set(re.findall(r'^(\w+) > (\S+) FAILED', txt, re.M)))
        if r.returncode != 0 and failed:
            res = 'KILLED by ' + ', '.join(f'{c}.{t}' for c, t in failed)
        else:
            res = 'SURVIVED' if r.returncode == 0 else 'BUILD FAILED (no test named)'
    print(f'{name}: {res}', flush=True)
sys.exit(1 if not_found else 0)
