# Scriba round 4 (final Genesis batch), applied in v0.1.20-poc

Source: `round4/final_stub_proposals.json` (copied unchanged to `tools/pipeline/data/scriba_round4_final_stubs_v0119.json`) and the amends in `RECLEAR_9bf251c.md`. The pack was regenerated with `tools/pipeline/build_genesis_pack.py`. The Latin text, the English underlay and `reports/SCRIBA_OPEN_QUESTIONS.md` are unchanged.

## Content

- 1,232 stub tokens (1,232 keys) glossed with Scriba's text. Stub tokens left in the book: **0**, pinned by `ScribaRound4PackTest` and `test_scriba_v0119.py`.
- Probable: `accingetur` 49:19 ("shall gird himself"), tagged as Scriba tags it (1 of 1,232).
- The look-alike notes (anus, jacere, moreris, vim, corigiam, and the others in Scriba's notes) are single-token keys. Each carries the primary Scriba gave; nothing is applied from the note text.
- S1: `duxit` 26:34 is "took (as wives)". The other four "took" refs stay "took (a wife)", and 29:13 stays "led (him into his house)".
- S2: notes and sources no longer cite a review version ("Corrected per review; Gloss ≠ verse translation."). The version was dropped rather than changed to v0.1.20.

## Code

- Argus N4: developer text is stripped from gloss notes before the pack is written (`tools/pipeline/user_notes.py`). A sentence containing NEVER, NOT, Unshippable, Fill stub, Prefer, DICTLINE, POS-preferred, Kill, override, a wave or a version marker is dropped. If nothing is left, the note becomes "Curated for Biblical Latin; Gloss ≠ verse translation." (curated) or "Gloss ≠ verse translation." Python and JVM tests fail on any marker in a shipped note.
- Critic Low: the pack meta no longer names the reviewer, and the long internal policy string is replaced by a short one. Python and JVM tests scan every raw shipped asset (gunzipped) for "Scriba".
- Argus N1: `tools/run_mutants_scriba_0_1_20.py` restores edited sources and generated assets on SIGTERM and removes its backup directory on any exit.
- Nits: `LoadOnSeamTest` pins `loadOn` for load, `ensureBook` and `ensureGlosses`. `VersePendingPhoneticUiTest` checks "pending review" on the verse sheet. The hash-seed test now runs both builds with `PACK_KEEP_HASH_SEED=1`, so the seeds differ for real, and a probe test checks the seed is applied.
