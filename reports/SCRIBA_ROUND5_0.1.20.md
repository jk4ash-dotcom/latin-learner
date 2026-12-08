# Review round 5 (amends to a6812b6), applied in v0.1.20-poc

Sources: Scriba's `RECLEAR_a6812b6.md` (H1-H3, M1-M3, L1), the Critic's review of a6812b6 (M-1, L-1 to L-3) and Argus's Low on `reports/emulator/`. `reports/SCRIBA_OPEN_QUESTIONS.md` is unchanged.

## Content

- H1: Adæ at 2:20, 3:17 and 3:21 is "to/for Adam (dat.)", definition "Adam; dat. sg.", note "Adæ — dative of Adam." (`curated:adae`).
- H2: Ada at 36:2, 36:4, 36:10, 36:12 and 36:16 is the new key `curated:ada_esau`, "Ada (Adah, Esau's wife)". 4:19, 4:20 and 4:23 stay "Ada (Lamech's wife)", with a corrected definition and Scriba's note. The glosses total goes from 4,790 to 4,791.
- M2: the notes for facies, facies_make, faciem, os_bone, domus, domi, dii, da and virago use Scriba's text, so the Ada/Adam, os bone/mouth and faciēs face/make traps ship in plain words. `his` keeps "(not English 'his')".
- L1: the six probable entries read "Probable sense."
- Stubs left in the book: 0.

## Notes (`tools/pipeline/user_notes.py`)

The filter now works on clauses, not sentences. It removes only the developer clause and keeps the head ("Noun aqua"), does not split at abbreviations (acc., dat., pl., sg., Gen., e.g., etym.), removes whole verse-reference lists and the empty brackets they leave, matches every marker without regard to case, drops parenthesised disclaimers, drops "Covers X", "Biblical" and "High-freq" filler, and spells out N/V/ADJ. M1 is the result: the accurate lemma and name lines (tibi, ero, the meus and ille families, mecum/tecum/vobiscum, Bilhah, Sara and the rest of Appendix B) are back. M3 is the same rules plus the replacement table.

Notes that differ from 9bf251c: 3,555 of 3,557 shared keys (3,089 exact mechanical changes, 466 curated notes). 183 of those differ from a6812b6.

## Tests

- The leftover guard (`test_user_notes.py`, `ScribaRound5NotesTest`) has its own patterns and does not use the filter's. It flags stub, Whitaker, curated: ids, dangling references, empty or unbalanced brackets, "Covers", leftover tags and more, and a known-bad list proves it flags each one.
- Per-item tests cover H1, H2, the M2 texts, the restored lines and L1.

## Tooling

- `tools/emulator_smoke.sh` refuses when its serial or port is already in use, picks the first free even port from 5580 (or refuses a busy `EMU_PORT`), launches with `-read-only`, and only stops the emulator it started. Scratch files go to a temp directory, and `reports/emulator/` is replaced only by a run that reaches the end of its checks. The result file records the APK sha256 and the commit.
- `tools/run_mutants_scriba_0_1_20.py` runs each child in its own process group, kills the group on SIGTERM, uses its own temp directory, and keeps the backup if the restore fails.
- `.gitignore` lists the scratch output in `reports/emulator/` and keeps the committed evidence files.

## Round 6 (554567d verdicts: Critic PASS-with-nits, Argus CLEAR, Scriba CLEAR_WITH_AMENDS)

Content (Scriba's exact text, as `NOTE_OVERRIDES` entries in `user_notes.py`): `ne` is "ne — lest / do not (ne comedas)." (the old filter cut at "not" and left "lest / do."), meis, adam, anima, genus, suo, uni, pro_inplace, cui, nomen, peccatum, quare. The (V)/(N) tags are gone from the abscondit, conceptus and ornatus definitions. "not" stays a developer-clause marker: dropping it leaked disclaimers into 51 notes.

Tests: the leftover guard flags a note that ends on a bare "do", "to" or "of"; per-marker tests show each marker word is enough on its own; the ne note must keep "do not"; no gloss text may carry a part-of-speech tag.

Tooling: `tools/clean_release_build.sh COMMIT OUT_APK` builds the release APK from a fresh clone. The b68ffe24 APK differed from a clean build of 554567d because the worktree compiled Kotlin incrementally across source states (different register allocation and `$changed` masks in a VerseScreen lambda in classes2.dex, and a different baseline.prof) and AGP stamped `NO_VALID_GIT_FOUND` into the worktree's version-control-info file. `emulator_smoke.sh` now takes a `flock` on the port, checks that the emulator answers as its own AVD before using it, publishes evidence only from a fully passing run, and checks "heaven / sky" exactly. The mutant runner removes its temp dir even when `backup()` fails, and has mutants for the six filter words and the round-6 overrides.

Critic nits fixed: N-1, N-2, N-3, N-4, N-6, N-9. Skipped: N-5 (a SIGKILL cannot be trapped), N-7 (an accepted, test-pinned wording choice that belongs to Scriba and James), N-8 (rare SIGPIPE false-fail, unchanged). The G06 mutant duplicated an existing key and could not fail, so it now drops the key. J06 is removed because the stub path it mutates produces no entry in the shipped pack (0 stubs).
