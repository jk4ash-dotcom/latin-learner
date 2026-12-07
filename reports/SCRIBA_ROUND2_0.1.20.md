# Scriba round 2 amends, applied in v0.1.20-poc

Source: `amends_for_andy.md`, `next_batch_proposals.json`, `waveC_proposals.json` (the two JSON files copied unchanged to `tools/pipeline/data/`). The pack was regenerated with `tools/pipeline/build_genesis_pack.py`. The Latin text, the English underlay and `reports/SCRIBA_OPEN_QUESTIONS.md` are unchanged.

## Glosses changed (tokens)

| Group | Tokens | Keys |
|---|---|---|
| A2 major (alias to greater / elder) | 10 | 5 surfaces |
| A3 dicturi, dicturus | 2 | 2 |
| A4 generum 30:36 | 1 | verse override |
| A5 names (Duma 25:14 by its own key) | 35 | 29 |
| A1 pascit "feeds (shepherds)" | 1 | 1 |
| A6 per-surface wording | 19 | 14 |
| A8 sata note "(satum = seah)" | note only | 1 |
| next_batch (Wave B, 2+ tokens) | 1,655 | 554 |
| waveC (single token) | 366 | 366 |
| probable (quaeque 30:40 / 31:8, dissimulante 19:16) | 3 | 2 |

- Pronunciation: 5 tokens (Scit, Scito x2, scitis, pascit) through `PHONETIC_DISPLAY_OVERRIDES`.
- Stub tokens left book-wide: 1,232 tokens, 1,232 keys.
- Per-verse notes honoured: valet (23:15, 29:6, 31:29), duxit (29:13 vs the other five), direxerunt (14:8, 18:16), recesserunt (14:4, 37:17).

## Decisions to confirm

- tenebo 13:9: the amends file says "I will keep to", the re-clear note says "I will hold". Used the amends file.
- sata: the re-clear upgraded the sense to sure, so the probable tag is dropped and the note is "(satum = seah); Gloss ≠ verse translation."
- duxit: Scriba's per-verse text "took (a wife)" is used for five refs, so the key-level "took (as wife) / led" is never shown.
- emit 47:20 also reads "bought" (override is per surface).
- pascit pronunciation and gloss applied as listed in the brief.

## Left out

- A7 (cc rule), Argus T1 (signing).

## Code items

- L-1: reproducible pack (SOURCE_DATE_EPOCH, gzip mtime 0, sorted gloss ids, PYTHONHASHSEED=0) and `test_pack_reproducible.py` (regenerate and compare). The `pipelineTests` Gradle task runs it under `check`.
- L-2: `ShippedCatalogPinTest`.
- L-3 / N1: `mkdtemp` in `tools/run_mutants_scriba_0_1_20.py`.
- N3: no timed waits in the failure-path NavGraph tests (`PackRepository.loadOn` takes the IO dispatcher).
- Neutral wording: no "Scriba" in any user-visible app or pack text.
