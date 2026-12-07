# Scriba review v0.1.19 batch, applied in v0.1.20-poc

Source: `SCRIBA_REVIEW_v0.1.19.md` and `gen1_3_stub_proposals.json` (copied unchanged to `tools/pipeline/data/`). Every gloss text comes from Scriba's text. The pack was regenerated with `tools/pipeline/build_genesis_pack.py`, and the overrides live in `tools/pipeline/scriba_v0119.py`. The Latin text, the English underlay and `reports/SCRIBA_OPEN_QUESTIONS.md` are unchanged. The pack version is now 0.1.20-poc.

## Counts

| Item | Gloss entries | Tokens |
|---|---|---|
| Wave A, HIGH word fixes (section 1d), key-level | 227 | 671 |
| Wave A, per-verse senses (hic, tribus, vis, major, generum 19:12) | 8 | 32 |
| Wave A, proper names (Abram, Cham, Heth, Dan, Gad, Levi, Core, Dina, Ur, Cades, Ammon) | 15 | 98 |
| Wave B, Gen 1-3 stubs (section 2) | 86 | 126 |
| Probable: motabilem 1:21, visu 2:9, vesceris 3:19 (Scriba tag) and sata 18:6 | 4 | 4 |
| **Total glosses changed** | **340** | **931** |

- Stub tokens went from 3,383 to 3,254. No Gen 1-3 token is a stub any more.
- Pronunciation: 286 tokens changed, 182 distinct surfaces. 24 are ae/oe before c/g (cælum is chelum, caligæ is kalije), 148 are sc before e/i/y/æ/œ (sh) and 10 are xc before a front vowel (ksh).
- Probable glosses carry the note "Probable (Scriba confidence: probable)". The GlossDisplay policy note shows it.
- Token counts match the (N×) figures in Scriba's text: Abram 47, filia family 88, anni 18, quos 30, quas 11, isti 16, isto 10, hac 10, hic 13, hi 27, nomine 15, dux 34, gratiam 14, primogenitus 9.

## App copy

- The About "Security" line is now "Works offline; no internet permission." The Argus and emoji2 notes are gone.
- The totals line pluralises ("1 book", "1 verse", "1 gloss entry").

## Left out, with reason

1. **29 proper names with no target gloss in Scriba's text** (35 tokens): Messa, Elisa, Us, Mes, Decla, Bara, Duma, Massa, Thema, Beeri, Maheleth, Hori, Acan, Adar, Alva, Hamul, Thola, Gera, Echi, Ros, Sallem, Lud, Gazam, Aduram, Chus, Sur, Chale, Sabatha, Saul. Scriba lists the wrong gloss but not the right one. Saul is also tagged MEDIUM. Scriba needs to give the text, or OK "<Name> (proper name)" for all of them.
2. **generum at Gen 30:36.** Scriba wrote "verify" and listed it under "Not done / unsure". Only 19:12 changed.
3. **major at Gen 19:33, 19:34, 19:37.** Scriba lists six refs (4:13, 19:31, 25:23, 48:14, 48:19, 49:3) and these three are not among them. They still read "ancestors (pl.)", the same wrong gloss. Scriba should confirm "greater / elder" for them.
4. **dicturi / dicturus**: tagged MEDIUM.
5. **Section 1e MEDIUM glosses** (about 100 surfaces) and the soft Gen 1-3 glosses (omne, majus, solum and others in section 1a): Wave D, not in this batch.
6. **MEDIUM phonetics** (gn to ny, ch to k, silent h, cc to tch, z to dz): not in scope. Rebeccæ and ecce still show the old cc handling.
7. **Wave B beyond Gen 1-3:** Scriba gave no proposals for stubs with 2+ Genesis tokens or for proper-name stubs. 920 stub keys (2,021 tokens) fall in that set: 554 keys with 2+ tokens and 607 keys with a capitalised surface, with an overlap. They are listed in `SCRIBA_WAVE_B_QUEUE_0.1.20.json` for Scriba. 1,233 single-occurrence keys remain for Wave C.
8. **About copy INFO items:** the "Scriba accuracy-gates" jargon, the duplicate "Latin text" heading, the licence wording and the pack-version note were not requested.
9. **Stress marks and macrons** (section 4): not required for this release.
10. **noct / timu display truncation** (primary cut at "[" or "("): a display bug, not a content fix.

## Choices to confirm with Scriba

- Surface groups with one proposed text got that exact text on every surface: poterit and poterimus ("will be able"), emit, emistis and ememus ("bought / we will buy"), suspendi and suspendit ("hung (put on) / hanged"), pullis, pullos and pullum ("foals / colt"). Pairs whose order is clear got one text each: nosti/nostis, novi/novimus, solet/solent, vult/vultis, pone/ponet, dicit/dicitur, sede/sedisse, agere/agam, arari/meti, salvetur/salvemus.
- benedicet is "will bless", and benedicetur and benedicentur both get "will be blessed".
- Scriba's "he think" (putet) is applied as written.
- xc before a front vowel became "ksh". The brief named only sc, and Scriba's section 1a says "Same for xc".
- Gen 1-3 stub proposals are applied by key, so a key with several Genesis tokens (fecitque, fiant, comedat) changes everywhere. Scriba says those were checked against every Genesis ref.
