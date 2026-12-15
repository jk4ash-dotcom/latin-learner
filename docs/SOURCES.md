# Sources — Latin Learner POC

## Latin text
- **Edition:** Clementine Vulgate
- **Pin:** `https://raw.githubusercontent.com/seven1m/open-bibles/master/lat-clementine.usfx.xml`
- **Local extracts:** `vendor/open-bibles/lat-clementine-genesis.usfx.xml`, `vendor/open-bibles/lat-clementine-exodus.usfx.xml`, `vendor/open-bibles/lat-clementine-leviticus.usfx.xml`, `vendor/open-bibles/lat-clementine-numbers.usfx.xml` (sha256 of the full file in `vendor/SOURCE_PINS.md`)
- **Attribution (About copy):** Latin text: Clementine Vulgate (PD; Clementine Vulgate Project / Michael Tweedale).
- **License:** Public Domain

## English underlay
- **Edition:** Douay–Rheims Challoner (eng-dra / DOUR) — **not KJV**
- **Pin:** `https://raw.githubusercontent.com/seven1m/open-bibles/579eaba256c674beb652991bd04ad941af829532/eng-dra.zefania.xml` (deleted upstream on master on 2026-11-04)
- **Local extracts:** `vendor/open-bibles/eng-dra-genesis.zefania.xml`, `vendor/open-bibles/eng-dra-exodus.zefania.xml`, `vendor/open-bibles/eng-dra-leviticus.zefania.xml`, `vendor/open-bibles/eng-dra-numbers.zefania.xml`
- **License:** Public Domain
- **Alignment:** verse-level by `(chapter, verse)` against Vulgate USFX ids.
- **Versification:** known eng-dra drifts are remapped in-pack (`meta.gaps`, resolution `remap`). Where eng-dra is dummy/corrupt (e.g. Gen.39.19, Gen.49.29), curated Challoner PD is used — **never** show “dummy verses” as Challoner. Remaining true misses stay flagged missing.

### Remap table, Genesis (Vulgate → eng-dra)
| Vulgate | eng-dra |
|---------|---------|
| 18.2 | 18.3 |
| 20.17 | 20.18 |
| 38.17 | 38.18 |
| 38.28 | 38.30 |
| 39.9 | curated Challoner (eng-dra 39.11 OCR-corrupt) |
| 39.19 | curated Challoner |
| 40.17 | 40.19 |
| 41.7 | 41.9 |
| 49.17 | 49.19 |
| 49.29 | curated Challoner |

### Remap table, Exodus (Vulgate → eng-dra)
| Vulgate | eng-dra |
|---------|---------|
| 9.21 | missing (eng-dra has no text for it; its 9.23 is a dummy) |
| 9.22 | 9.21 |
| 9.23 | 9.22 |
| 28.43 | 28.44 |

### Remap table, Numbers (Vulgate → eng-dra)
| Vulgate | eng-dra |
|---------|---------|
| 7.4–7.12, 7.14–7.30, 7.32–7.89 | 7.(v+3) (eng-dra 7.34 by number is a dummy) |
| 7.13 | curated Challoner, verbatim from https://www.drbo.org/chapter/04007.htm (eng-dra 7.16 stops at "oil for") |
| 7.31 | 7.6 (the verse's text sits displaced at eng-dra 7.6) |
| 7.49 | 7.52, with the OCR typo "full of hour tempered" corrected to "full of flour tempered" and both "sides" corrected to "sicles", which is what https://www.drbo.org/chapter/04007.htm reads at 7:49 |

### Douay corrections, Numbers (eng-dra OCR errors → drbo.org)
Each row is one fix in `NUMBERS_DOUAY_FIXES`, applied to one verse as a whole-word match that must occur exactly once. The shipped text then equals what the https://www.drbo.org/chapter/04001.htm to https://www.drbo.org/chapter/04036.htm chapter pages read for that verse, apart from a space before some punctuation marks, which comes from eng-dra (drbo has none there) and was ruled allowed, so it is kept as it stands.

| Num | shipped (eng-dra) | drbo.org |
|-----|-------------------|----------|
| 1.44 | era | are |
| 3.44 | saving | saying |
| 4.7 | leaves | loaves |
| 4.22 | soils | sons |
| 4.23 | Sears | years |
| 5.9 | an | All |
| 6.14 | awe | ewe |
| 8.2 | leaves | loaves |
| 8.21 | Lard | Lord |
| 9.6 | men | man |
| 10.10 | end | and |
| 10.20 | Cad | Gad |
| 10.21 | same | came |
| 11.5 | Ash | fish |
| 11.9 | and | And |
| 12.7 | a who | who |
| 14.17 | their | then |
| 14.23 | aware | swore |
| 14.29 | fin | In |
| 14.30 | bend | hand |
| 14.33 | ill | in |
| 15.6 | hour | flour |
| 15.11 | do | do: |
| 15.13 | strangers | strangers, |
| 15.38 | them I | them |
| 15.40 | Cod | God |
| 16.2 | lap | up |
| 16.14 | best | hast |
| 16.15 | raid | said |
| 19.14 | mall | man |
| 20.11 | rook | rock |
| 20.22 | Her | Hor |
| 21.2 | It | If |
| 21.5 | end | and |
| 21.8 | Make | Make a |
| 22.20 | It | If |
| 23.12 | Call | Can |
| 24.18 | manfully | manfully. |
| 25.14 | Israelite, | Israelite, that |
| 25.14 | prince the | prince of the |
| 26.15 | hin; | him |
| 26.40 | tile | the |
| 26.59 | horn | born |
| 28.6 | sweet. | sweet |
| 28.8 | ill | in |
| 29.23 | tell | ten |
| 29.35 | moat | most |
| 31.22 | lend | lead |
| 32.10 | saying:. | saying: |
| 32.15 | end | and |
| 32.33 | Cad | Gad |
| 32.34 | Cad | Gad |
| 33.3 | eight | sight |
| 33.37 | Her | Hor |
| 33.38 | W the | the |
| 33.41 | Her | Hor |
| 34.9 | nod | And |
| 34.29 | Israel, | Israel |
| 35.34 | he | be |
| 36.11 | father | father, |

### Douay line-break and spelling fixes, Numbers (eng-dra → drbo.org)
Seventeen more `NUMBERS_DOUAY_FIXES` rows, one per verse, each a whole-word match that must occur exactly once: six line-break or stray-mark artefacts, "fulfil" to "fulfill" in 7 verses and "to morrow" to "tomorrow" in 4 verses (see Decisions). With them every Numbers verse reads as drbo.org reads it, apart from the space eng-dra puts before some punctuation marks.

| Num | shipped (eng-dra) | drbo.org |
|-----|-------------------|----------|
| 2.15 | forty- five | forty-five |
| 4.43 | fulfil | fulfill |
| 5.15 | frank- incense | frankincense |
| 11.18 | to morrow | tomorrow |
| 14.25 | To morrow | Tomorrow |
| 14.38 | Josue .the | Josue. the |
| 15.8 | fulfil | fulfill |
| 16.7 | to morrow | tomorrow |
| 16.16 | to morrow | tomorrow |
| 23.19 | fulfil | fulfill |
| 24.21 | in- deed | indeed |
| 26.41 | forty- five | forty-five |
| 30.3 | fulfil | fulfill |
| 30.5 | fulfil | fulfill |
| 30.10 | fulfil | fulfill |
| 30.15 | fulfil | fulfill |
| 35.20 | thing- at | thing at |

## Phonetics
- **Scheme id:** `ecclesiastical-italianate-v1`
- **Documented rules (POC):**
  - `ae`/`æ`, `oe`/`œ` → `e` **unless** the second vowel carries diaeresis (*Noë*, *Israël* → split vowels `noe` / `israel`; **Wave 8: `phoneticPending=false`**, confirmed)
  - `c` before e/i/y → `ch`; else `k`
  - `g` before e/i/y → soft `j`; else `g`
  - `ti` + vowel → `tsi` (not after `s`)
  - `ph`→`f`, `th`→`t`, `qu`→`kw`, `x`→`ks`, `j`→`y`, `v`→`v`
- **Not invented classical macron vocalization.** Classical toggle is future work.
- **Scriba** must accuracy-gate before promote. Diaeresis pending cleared in Wave 8; residual pending (if any) remains gated.

## Glosses
- **Lexicon:** Whitaker’s WORDS — https://github.com/mk270/whitakers-words
- **File:** `vendor/whitaker/DICTLINE.GEN`
- **Attribution:** William A. Whitaker (1936–2010)
- **License:** permissive (see `vendor/whitaker/LICENCE.txt`) — free use of program and data
- **POC matching:** naive stem + ending strip against DICTLINE stems (no full WORDS morphology engine).
- **Homograph / POS policy (v0.1.2):** Biblical **noun/verb** preference applies **only** to true homographs *deus* / *dominus* (masc. N over *domina* / rare *deut*). It does **not** apply to closed-class **PREP / CONJ / PRON / ADV** — when those POS exist among DICTLINE candidates, prefer them over stray N/V. Frequency and area flags break remaining ties.
- **Curated overrides (ship-block):** high-frequency Genesis forms and known false friends force curated primaries (`curated:<key>`), including:
  - Prior PASS: `deus`, `dominus`, `sum`/`est`/`sunt`, `ejus`, *dixit*, *ait*, …
  - **v0.1.2 closed-class:** `et`→and (not go/walk); `in`→in/into (not fiber); `ad`→to/toward (not Adam); `de`→of/from (not God); `super`→above/over (not gods on high); `qui`→who/which (not be able); `mei`/`mi`→my/me (**NOT** urinate — unshippable if wrong); `ubi`→where (not Ubii); `num`→whether/interrogative (not Numerius); `vita`/`vitae`→life (not rim); `lux` (Gen.1.3)→light (not luxury).
  - **v0.1.3 meus-family / quis:** declined `meus`/`mea`/`meum`/`meae`/`meo`/`meam`/`meos`/`meas`/`meorum`/`mearum`/`meis` → my/mine (**NEVER** `w:mei` urinate; Gen.2.23 *ossibus meis* + all 11× Genesis *meis*); `quis`/`Quis` → who? (**NOT** qui ADV how? — Gen.3.11). Guard blocks meiō/mingō and qui-how false stems.
  - **v0.1.4 illud / manus:** `illud` (+ ille-family) → that/it (**NEVER** illūdō mock/sexual — Gen.3.3 *ne tangeremus illud*); `manum`/`manus` (+ manu/manui/manibus/manuum) → hand (**NEVER** maneō remain/sexual overnight — Gen.3.22 *mittat manum*). Guards block false stems.
  - **v0.1.5 Adam:** all Genesis `Adam` → proper name Adam (**NEVER** `w:adam` / adamō “fall in love/lust with” — Gen.2–3 had 14 unshippable lust primaries). Guard blocks lust false stem.
  - **v0.1.6 Adam genitive:** `Adæ`/`Adae` → Adam (gen.) (**NEVER** `w:adar` “plow carefully” — Gen.2.20, 3.17, 3.21). Nominative-only `adam` key insufficient. Later (non-block): Gen.4.23 Adæ=Ada (Lamech’s wife); Gen.10/14 Adama/Admah place-names.
  - **v0.1.8 Wave 2 (prefer N):** `caeli`/`caelum`/`caelo` → heaven(s) (**NEVER** beer); `dies`/`die`/`diem`/`diei`/`diebus`/`dierum` → day (**NEVER** diesis/quarter tone); `lucem` (+ lux forms) → light (**NEVER** grove); `aqua`/`aquae`/`aquam`/`aquas`/… → water(s) (**NEVER** fetch-water V; do **not** fold `aquilonem`); `tenebrae`/`tenebras`/`tenebris` → darkness N (**NEVER** darken V / teneō); `faciem`/`facie`/`facies` → face N (**NEVER** faciō make — `faciam` etc. stay make; later verse-context for Gen.6.14–16 *facies* = you-will-make); `anima`/`animam`/… → soul/living being (**NEVER** mind-only animus; do **not** fold animant*/animal*/animadvert*); `imaginem` → image; `species`/`speciem` → kind; `stellas` → stars.
  - **v0.1.7 terra family:** `terra`/`terram`/`terrae`/`terras`/`terris`/`terrarum` (+ *-que* enclitics) → earth/land (**NEVER** `w:terr` / terreō frighten/terrify — Gen.1.1 *terram* + all Genesis noun surfaces). Do **not** fold `terror`/`terroris`, terreō verb forms (*terret*…), or `terrestris`.
  - Optional *-que*: `vocavitque`, `benedixitque`.
- UI copy remains **“Possible sense(s)”** / **“Gloss ≠ verse translation”**.
  - **v0.1.9 Wave 3 (pronouns):** `tibi` → to/for you (**NEVER** flute/pipe); `ei` → to/for him/her (**NEVER** Ah!/Woe!); `eos` → them m.acc. (**NEVER** Eos dawn); `eis`/`ea`/`eas` → them/she/that pronoun; `suas` → his/her/their own (**NEVER** suadeō urge/recommend); cheap fills `suum`/`eam`/`hoc`/`vobis` → own / her / this / to-you-pl. Keep all prior curated.
  - **v0.1.10 Wave 4 (sum leftovers):** `sit` → let it be / may be (**NEVER** allow/permit); `erunt` → they will be (**NEVER** pluck/dig); `essem`/`esses` → I/you were (**NEVER** eat); `esset` → were (fill stub); `sint` → they may be (**NEVER** but if); cheap add-ons `sim`/`sis`/`simus`/`sitis`/`essent`/`ero`/`eris`/`erit`/`erimus`/`eritis`/`fuerit`/`fuerint`/`fuisset` (+ *-que*). Keep all prior curated.
  - **v0.1.11 Wave 5 (proper names / false friends):** `Sara`/`Saram`/`Saræ`/`Sarai` → Sarah/Sarai (**NEVER** hoe); `Lot` → Lot (**NEVER** wash); `Edom` → Edom (**NEVER** subdue); `sex` → six (**NEVER** sex); `venit`/`Venite` (+ *-que*) → come (**NEVER** go for sale); `Adamam`/`Adamæ` → Admah place (**NEVER** lust — kill lust primary); `Bala`/`Balam`/`Balæ` → Bala proper name (**NEVER** bleat); `Her` → Her (**NEVER** stick/adhere); `Sale` → Sale (**NEVER** leap); `Salem` → Salem place (**NEVER** leap). Keep all prior curated.  - **v0.1.12 Wave 6 (V-over-N mid pack prefer N):** `domus`/`domum`/`domo`/`domi`/… → house/household (**NEVER** domō subdue; do **not** fold Dominus/Domine); `locus`/`locum`/`loco`/… → place N (**NEVER** locō place-V); `servus`/`servum`/`servi`/…/`servam` → servant/maidservant (**NEVER** serviō serve-V); `pactum` → covenant (**NEVER** compose); `peccatum`/`peccati` → sin N (**NEVER** peccō V); `vox`/`vocem`/`voce` → voice (**NEVER** vocō call); `opus`/`opere`/`opera`/… → work/deed (**NEVER** operiō cover); `genus`/`genere`/`generis` → kind/race (**NEVER** gener son-in-law); `boves` → oxen/cattle (**NEVER** bellow); `ancilla`/`ancillam`/`ancillas` → maidservant (**NEVER** ancillor V); `vestem`/`vestibus`/… → garment (**NEVER** vestiō clothe); `pars`/`partem`/… → part (**NEVER** forbear/bear); `nomen`/`nomina`/`nominibus` → name(s) N (**NEVER** nominō call-V); `porta`/`portam`/`portas` → gate (**NEVER** portō carry); `potum` → drink (**NEVER** possum be-able). Keep all prior curated.
  - **v0.1.13 Wave 7 (high-value stubs + Gen.4.23 Ada):** fill Gen1–3-first then frequency stubs — `suus`/`tuus` leftovers (`suo`/`suam`/`suis`/`tuum`/`tui`/…); `quem`/`quid`/`haec`/`cui`/`nos`/`nobis`/`se`/`sibi`/`vos`/`his`/`eorum`; `dicens`/`respondit`/`tulit`/`appellavit`/`viventem`/`unus`/`duo` + Gen1–3 verbs; `Joseph`/`Abraham`/`Isaac`/`Esau`/`Noë` + high-freq names; **Gen.4.23 `Adæ`→Ada** (Lamech’s wife) via verse-context (keep `Adæ`→Adam gen. elsewhere); `Sella`/`Sellæ`→Sella (**NEVER** chair). Keep all prior curated.

  - **v0.1.14 Wave 8 (phonetics + Gen1–3 stubs + facies faciō):** `phoneticPending` cleared for diaeresis (*Noë*/*Israël*/*Ismaël* — split vowels confirmed); Gen1–3 high-value stubs `subjicite`/`dominamini`/`dii`/`requievit`/`sanctificavit`/`formavit`/`inspiravit`/`morieris`/`moriemini`/`decepit`/`conteret`/`relinquet`/`adhaerebit`/`induit`/`ejecitque`/`collocavit`; **Gen.6.14–16 / 18.29 (+18.25/20.13/21.23/47.29) `facies`→faciō “you will make”** verse-context (`curated:facies_make`; face N elsewhere); cheap high-freq names/verbs burn-down. Keep all prior curated.

  - **v0.1.15 Wave 9 (Gen1–3 ship-blocks):** `similis` → like/similar ADJ (**NEVER** imitate — Gen.2.20); `ornatus` → adornment/array N (**NEVER** equip — Gen.2.1); `quæ`/`qua` → which/that relative (**NEVER** where — Gen1–3+); optional `Quare`/`quare` → why. Keep all prior curated.
  - **v0.1.16 Wave 10 (Gen1–3 wrong primaries):** `luminaria`/`luminare` → lights (**NEVER** car-light); `humo` → ground/soil abl. (**NEVER** bury); `comedit`/`comedi` → ate (**NEVER** meal); `me` → me (acc.) (**NEVER** my); `quod` → that/which (not because-only); `vero` → but/indeed (**NEVER** yes); `scientiæ` → of knowledge; `quartus` → fourth; `secundum` → according to; `jumenta` → cattle/beasts of burden; soft `firmamentum`/`quam`. Keep all prior curated.
  - **v0.1.17 Wave 11 (Gen1–3 remaining 22 hard wrong primaries):** `maria` → seas (**NEVER** Marius); `habens`/`habent` → having (**NEVER** thong/strap); `tertius`/`tertii` → third (**NEVER** three); `signa` → signs (**NEVER** battle standard); `annos` → years (**NEVER** aged); `grandia` → great (**NEVER** increase); `quintus` → fifth; `sextus` → sixth; `e` → from/out of (**NEVER** -dem/idem); `rem` → thing/matter (**NEVER** oar); `uxori` → to/for (his) wife; `scientes`/`sciens` → knowing; `amborum` → of both; `abscondit` → hid (V); `dedit` → gave; `conceptus` → conception(s) N; `paries` → you will bear (**NEVER** wall); `vivat` → may live; `flammeum` → flaming (**NEVER** bridal veil); soft `firmamento`/`quo`. Keep all prior curated.
  - **v0.1.18 Wave 12 (Gen1–3 Scriba FULL residual):** S1 `feminam`→female (≠thigh); `caro`→flesh (≠dearly); `costam`/`costis`→rib(s) (≠spice); `Tigris`→river (≠tiger); `vadit`→goes/flows (≠duel); `auram`→breeze (≠gold); `maledictus`/`maledicta`→cursed (≠insult). S2 `os` bone verse-override Gen.2.23+29.14; `spiraculum`→breath; `divisit`→he divided; `simile`→like; `optimum`→best ADJ; `agri`→of the field; `uni`/`una`→one; `aperti`→opened; `volatil*`→birds/flying; `eo`→from it/because; `juxta`→according to; `quocumque`→whichever; `cumque`→and when; `omnia`/`omnis`/`omni`→all; `cunct*`→all. S3 `septimo`→seventh; `secundus`/`secundi`→second; `nostram`→our; `vestri`→your; `replete`→fill. S4 `factum`/`facta`/`factus`→was made/done (≠happen). MUST_FIX: `enim`→for; `carne`→flesh; `adjutor`→helper; `pulchrum`→beautiful; `generationes`→generations/account; `pro`@Gen.2.21→in place of; `dedi`→I have given; `nascitur`→is produced/found; `Formatis`→having formed; `lign*`→tree(s); `tunicas`→garments; `ne`→lest/do not; soft `inspiravit`→breathed into; soft `subjicite`→subdue; drop mistress from `mulier`; `Virago` Vulgate etym. Cheap: caro/feminam/maledict* book-wide; Bela; venerit. Keep all prior curated.



- Misses become `stub:*` glosses clearly labeled pending review.
- **Exodus:** all Exodus tokens carry a reviewed gloss; no `stub:*` gloss ships. Scriba's four waves (`scriba_exodus_wave1..4_proposals.json`: 757, 803, 1,023 and 558 rows; 27 probable) apply at the verse references they list. `scriba_exodus_wave2..4_recurrence.json` extend an earlier row to the later verses where its form keeps the same sense; where the sense changes, the later wave carries its own split row, applied per verse. A form's earliest row is the default for any other occurrence. Sofer's Hebrew checks are then applied per verse with his exact text, from `exodus_sofer_gloss_fixes.json` (54 rows, Scriba's v0.1.21 list) and `exodus_sofer_sweep_addon.json` (526 rows: every dominus, vectis, tabernaculum, consecr-, malefic- and initia- occurrence, plus the exaltatio and occides decisions), both copied unchanged, except the A514 note, which the Latin review revised. 568 rows ship on 604 tokens. R03 and R08 are superseded by D1 and A521, the five FITS rows with no note and the four sweep rows marked no change leave the Latin gloss alone, and `arcum` at 30:6 is not touched. A change row ships under Scriba's key when it has one that no wave row or shipped gloss uses, otherwise under `curated:exo_<form>_<row>`; a row that keeps the gloss ships a copy of it with Sofer's note. Each row's `oldGloss` must equal the shipped primary, except for R02's descriptive text and for the domino rows whose `oldGloss` "to/for the Lord" differs from the Exodus wave gloss "owner / master (to the owner)"; that drift is intended, since those rows ship their own `newGloss`. A379 (23:17 Domino, after coram) is a keep row that ships "the Lord" with Scriba's note, replacing the wave gloss at that verse only. Scriba's FINAL Genesis sense splits (`genesis_auto_gloss_fixes.json`) apply at their Exodus references, per token (`c.v#n` names the nth occurrence in a verse), and win over a wave row at the same token. A form with no Scriba row reuses the gloss Genesis ships only when Genesis ships exactly one for it, after the FINAL fixes, and it is the pipeline's pick or one of the FINAL fixes. Rows whose text differs from the shipped Genesis gloss use Exodus-only ids `curated:exo_*`; Genesis glosses are untouched. Scriba's 39 token amends (`exodus_token_amends.json`, copied unchanged from her re-clear of 93a90a3, except that its P2 note was updated for the pack_genesis.json rename) apply last, per token by verse and word index, each checked against the form and the primary it replaces; where a key is shared with Genesis they ship as Exodus-only `curated:exo_<form>_<amend id>` copies and Genesis output is unchanged. M01 (Exo 29:34) ships through its data row A514, and M08 only trims the A379 note. Learner-visible text carries no agent names or process wording: Hebrew-check glosses cite `curated Biblical Latin (Exodus); Hebrew check`, and `user_notes.learner_note` strips only flag numbers, names and process phrases from a Hebrew explanation; a test and a name guard over source, gloss, note and senses enforce it. Base-text question left open: `arcum` at Exo 30:6 (print Clementine reads `arcam`).
- **Leviticus:** extracted from the same pinned Vulgate and Douay files (`LEV 3 Leviticus`). Latin and Douay verses align one to one (858 each), so there is no remap table. Both pinned files end chapter 26 at verse 45: the text of Lev 26:46 ("Hæc sunt judicia atque præcepta et leges …") is merged into Lev 26:45, so the pack has no Lev.26.46. Every Leviticus token carries a reviewed gloss; no `stub:*` gloss ships and none awaits a ruling. Scriba's final file (`leviticus_scriba_final.json`, 2,133 rows on 4,662 tokens, copied unchanged) applies per token by `c.v#n` and already folds in Sofer's two Hebrew checks; each row has a `status`, and the build accepts only `final`, so a row that still awaits a ruling stops the build instead of shipping; each row is checked against the token's form and against the gloss the token had before (a stub, or the shipped gloss it replaces). Where `leviticus_lev_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships, but only when the row adds no note of its own; a row whose key is already a Genesis or Exodus id with other text ships under `<key>_lev`, so Genesis and Exodus entries never change. That rule also covers Hebrew-check rows: the one Hebrew-check row whose wording matches a Genesis id, `curated:sanguine` ("blood"), ships on that Genesis id, so its token carries the Genesis source label rather than the Leviticus Hebrew-check one. A row with no note gets "Gloss ≠ verse translation." Tokens without a row reuse the one form-wide gloss Genesis and Exodus ship. All 2,133 rows are `final`. The wording of the ne rows (`ne_purpose_lev`, `ne_command_lev`, `ne_jussive_lev`, `ne_indirect_lev`, `ne_caution_lev` and the verbs they govern) is Scriba's, under James Kelly's Dec 14, 2026, 6:59 PM ET ruling, relayed by Mahomes, that the hard Latin calls are hers. The 30 tokens of lepra on people (nine `curated:lepra_people_*` rows plus one related row with no noun) ship Scriba's final wording, which follows James Kelly's Dec 14, 2026 ruling (given in Mahomes's chat between 9:28 and 9:35 AM ET and relayed by Mahomes): plain "leprosy", "of leprosy", "leprous", "of the leprous person" and "afflicted"; garments keep "mildew", houses keep "mold" and Lev 14:55 keeps "mildew or mold". The build checks the primary and note of every lepra-on-people row and rejects blank or edge-spaced text, markup, an agent name or process wording, a URL, a control character, a bidi or other format (Cf) character, any space other than a plain one (no-break, line, paragraph and other Unicode spaces), a private-use, unassigned or surrogate character, and the wordings "(tsara'at)" (also with a curly apostrophe or inner spaces), "person with leprosy" (also with extra or varied spaces, or "the") and "skin disease". Each book's pack version is declared in `BOOK_VERSIONS`; Genesis and Exodus stay at 0.1.21-poc so their bytes do not change, and the newest book must match the catalog version.
- **Numbers:** extracted from the same pinned Vulgate and Douay files (`NUM 4 Numbers`); 36 chapters, 1,288 verses, 19,410 tokens. Pipeline corrections, applied by the build and never by editing the pinned files: the Latin of Num 35:1 reads "in campes tribus Moab" in `lat-clementine.usfx.xml`; the build reads it as "in campestribus Moab" (one word, so the verse has one token fewer), and the Douay chapter 7 remap above puts each English verse under its Vulgate number, takes 7:13 from drbo.org, fixes "hour" to "flour" at 7:49, fixes 59 more OCR word and stray-punctuation errors verse by verse against drbo.org (table above, 60 fixes), and fixes "sides" to "sicles" at 3:47 and in 23 verses of chapter 7 (37 occurrences in 24 verses; https://www.drbo.org/chapter/04003.htm and https://www.drbo.org/chapter/04007.htm read "sicles" at each one). A raw count of the pinned eng-dra file finds 28 verses with 42 occurrences of "sides": 8:4, 22:27 and 33:55 are the real word, and eng-dra 7:16 (2 occurrences) is replaced by the curated 7:13, which already reads "sicles"; the other 24 verses with 37 occurrences are the fixes above. For the three real ones, https://www.drbo.org/chapter/04008.htm, https://www.drbo.org/chapter/04022.htm and https://www.drbo.org/chapter/04033.htm read "sides" there too, so they ship as pinned. Every Numbers token carries a reviewed gloss; no `stub:*` gloss ships. Scriba's final file (`numbers_scriba_final.json`, sha256 562b349de3d3bff60e861abcc34d7967f093d8ba097519b7b3ae34c58e5fb932, 4,879 rows on 19,411 tokens, all `final`, copied unchanged) applies per token by `c.v#n`; the build accepts only `final`. That file still splits Num 35:1 into `campes` and `tribus`, so the build applies her `numbers_campestribus_patch.json` (copied from hers except for its `status` and `effect` text, which were edited to describe how the build applies the patch and so differ from her copy; the build reads only `removeTokenRefs`, `reindex` and `addTokenToExistingRow`, which are identical to hers) in memory: those two rows drop, later 35:1 refs move down by one and `campestribus` joins her "plains" row, giving 4,877 rows on 19,410 tokens. A file that already carries the patch has 4,877 rows, so the build stops at the row-count pin (`NUMBERS_SCRIBA_ROWS`) until that constant is changed together with the patch. Where `numbers_num_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships, but only when the row adds no note of its own and the older id is not a Hebrew-check gloss from Exodus or Leviticus (those notes are tied to their verse's Hebrew; the reuse map offers 16 such ids, carried by 404 Numbers tokens, and 4 more Scriba keys, carried by 5 tokens, are themselves Exodus or Leviticus Hebrew-check ids, so 20 ids and 409 tokens ship under ids of their own), nor an Exodus per-verse amendment id (`curated:exo_*_mN`): the reuse map points `curated:aquae_waters` at `curated:exo_aquae_m10a`, the build refuses that, and the row ships as its own entry; a row whose key is already an earlier id with other text ships under `<key>_num`, so Genesis, Exodus and Leviticus entries never change. Hebrew-check rows cite `curated Biblical Latin (Numbers); Hebrew check`; other rows cite `curated Biblical Latin (Numbers); reviewed`. Lepra on a person (5:2, 12:10, 12:12) ships "leprous person" and "leprosy"; the Scriba file row for 5:2 reads "leprous (one)", and the `NUMBERS_GLOSS_FIXES` override in the build applies the Latin review of Dec 14, 2026, 10:32 PM ET (see Decisions below) to `curated:leprosum`, an id only Numbers uses, so the file stays unchanged. That decision is separate from the Leviticus lepra ruling, and the row is not in a lepra people group. Leviticus stays at 0.1.22-poc and Numbers ships at 0.1.23-poc.

### drbo.org pin
`vendor/drbo/drbo_douay.json` (sha256 111aa5161b52334f16573967955df8cc17e19810bd8564302712cf16e4e74de0, pinned in the build as `DRBO_DOUAY_SHA256`) holds the Douay-Rheims verse text of Genesis, Exodus, Leviticus and Numbers as the drbo.org chapter pages read on Dec 15, 2026, with chapter notes dropped. `tools/pipeline/extract_drbo_douay.py PAGES_DIR OUT_JSON` rebuilds it from saved pages; the raw pages are not committed. Their sha256:

| page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/01001.htm | f2ad94c9b527ad190d0872689f17da5b0105471fba05325669d4c3fcd2586ec7 |
| https://www.drbo.org/chapter/01002.htm | 8675d9d76a3059fffed1d1eb8c2920fb078eeed4a7251f5b9515f98122c44837 |
| https://www.drbo.org/chapter/01003.htm | 3c1d63a443d96989ef9fe6ebe8ab2af3c9524c350763966ef4b1e0c5489748db |
| https://www.drbo.org/chapter/01004.htm | 94a1d5be2c9c9e7a9c5b3db7d9cad3ebbf0b8b8e707487d571bd77816f89ab2f |
| https://www.drbo.org/chapter/01005.htm | dd782f17b7e91ede16338ed50f55d476e2283c2ee4f71fdccce5cd5a3b2c8d3f |
| https://www.drbo.org/chapter/01006.htm | 11121a87cedc0c26836d53cd2be29c29d1f95d7005811401d593be58b94b30ea |
| https://www.drbo.org/chapter/01007.htm | 618c1a1c869f813a1695a165ebaf0e63c5ebb128f5ab9778e157ec3fdfc490a7 |
| https://www.drbo.org/chapter/01008.htm | 30b82b34d9978ef86a2a569769771ad2ea5cf878cbb0eeeafe76102a0c76eb93 |
| https://www.drbo.org/chapter/01009.htm | f37fad38f310f18df63aae46c4195e898ef78f2e1e0dc34fd159435b9d74bda4 |
| https://www.drbo.org/chapter/01010.htm | 998e386df51f64f4edc627f3196c0e77744b21796e0c55c587936488167b8c07 |
| https://www.drbo.org/chapter/01011.htm | eedf89314826630dfa79bf373df765af1d2236de58393b2cf1c7d3ec75c30cd2 |
| https://www.drbo.org/chapter/01012.htm | 3713077d1b1e86a3b90fc773891c6bf57d4110c3bf3529a5f74ea0bfad356226 |
| https://www.drbo.org/chapter/01013.htm | 9e6953394a45be7341d89877da2002af2ba776961511a18aaf5fc52d4f758370 |
| https://www.drbo.org/chapter/01014.htm | a9508942143d46186ebae96d7655d433ff8d06c99293b0e7b8cadd69314f61d8 |
| https://www.drbo.org/chapter/01015.htm | 10c60addbb8d5f79016dfc75e887a966c33a163f578fe809d96c80619379833f |
| https://www.drbo.org/chapter/01016.htm | 599faa4ae89d606f2ca4469c37774a50130e71ea8669ceb6d8453d1518403830 |
| https://www.drbo.org/chapter/01017.htm | 2738f65479e89659b311ca796efb7d4cd716c8a43b38b4048b105b2fcc594352 |
| https://www.drbo.org/chapter/01018.htm | aeb45a2c7bb0702edc8a6bdae6eb3409e2c7e4022d789291011985cb8ba7e574 |
| https://www.drbo.org/chapter/01019.htm | 1909b3b2d23e076c483809651489614b29862a021656b0bc459c612a99c4d3e3 |
| https://www.drbo.org/chapter/01020.htm | 00df74af6384d8c2243779f2f520e01945328e44ee83e425ac919c5a6c57669d |
| https://www.drbo.org/chapter/01021.htm | 5b7784dd129f53113287de459e676b7e0fbfc1a571bce7e9374d8039e4d38e77 |
| https://www.drbo.org/chapter/01022.htm | 5ee7d4e7e56f85f363c497dc3e5d8d5386a7dad85fbc30a0f574875f82736699 |
| https://www.drbo.org/chapter/01023.htm | 17147c3e122d312eb4f2b5748887344d0a11c051d26bc293a07153454633ea84 |
| https://www.drbo.org/chapter/01024.htm | 91ca0c1aa13dae7df07a8f1141e67a20c35f0af293c52500bc58adbe0d3540bd |
| https://www.drbo.org/chapter/01025.htm | a8d7d52f96ad233b948c3b7dcdf0e93a66765c4a51490783a680be7e1bdcb79c |
| https://www.drbo.org/chapter/01026.htm | 7604a14fdc19cb4c02a9c067c9a3a934962eb65f5dae04908632a2c5f481a931 |
| https://www.drbo.org/chapter/01027.htm | 7d4355c0e6a9a5dc8b70617fd656aaf6fe5b511b402b3ee939dd421d505bc37a |
| https://www.drbo.org/chapter/01028.htm | 7d90bdc2a75796d87dee408eecca2f7d456c8d88406fa9a66953792e7dfd43c2 |
| https://www.drbo.org/chapter/01029.htm | e0b3cfd9c0939766b1c6d9e073d4a8d611263a0bf02b41f769bde14949b23b5b |
| https://www.drbo.org/chapter/01030.htm | df5d5c443acf18c50389d35db8fc5806ff7f6ada401a47e691707fa52b9c4e2a |
| https://www.drbo.org/chapter/01031.htm | 37f2e9cde3aeeb67ebcc733cb81b385c469e95c62fcd562f1a54dc865dc1c06f |
| https://www.drbo.org/chapter/01032.htm | a8c49cce2f8abdc944644eafbccc419ee559fa0ac46c73dbcafb99e4e98826e1 |
| https://www.drbo.org/chapter/01033.htm | 50c0d982378e21c31a33d72ae4840a28a9ed03662475a898312a9e33b4c80e45 |
| https://www.drbo.org/chapter/01034.htm | e06af2428b4b1284c3f189e856b353744f48d39fb008d1b9f64bd82e610ea297 |
| https://www.drbo.org/chapter/01035.htm | f7b195f947459a0d17fb7377084fe7bf905ee54151ed73ca3f272c3ad5b13b66 |
| https://www.drbo.org/chapter/01036.htm | 537de015684e8c9732b6fad8fe65a205a6a4146cbbfadeb59d721a42bd4b174c |
| https://www.drbo.org/chapter/01037.htm | 887f24a9be14cbbce805a74790733c0815c2b4033619f59a552c18c5cb4940bd |
| https://www.drbo.org/chapter/01038.htm | c8be633a33308f0aad630f1b1762a72aaeb2595b7d1305730874dfaeca1ea226 |
| https://www.drbo.org/chapter/01039.htm | 1b41bdbf0cd7a0739bf2ac515122a37f1ddd64e2f32191b2d8bbaeb2a30f5c4e |
| https://www.drbo.org/chapter/01040.htm | fce2e3b2dfeb5264b96f633c03290f97d0f52aa3a44b3505f17277d75b3f55db |
| https://www.drbo.org/chapter/01041.htm | 3feb76c0d56d0df37c056a7d1fd7dceb5cf9556243ec2342c009aa1d8955b1b7 |
| https://www.drbo.org/chapter/01042.htm | be71b88dd103a2d97bc6571697107dbf4ed7e37c9a1565e0745a1273457aa497 |
| https://www.drbo.org/chapter/01043.htm | 4c63272c3c080fa0e9abbea801c4146f01c675e3b07121bab14579010e67bece |
| https://www.drbo.org/chapter/01044.htm | 8e3232681d598b09e5ace7494dce7dc5d821ed47bae4b9041eef6114dbd68402 |
| https://www.drbo.org/chapter/01045.htm | efcd72b1f2604cca16cbe1da61c5b8475927a7bc1a9f427d20bbe450c5903af7 |
| https://www.drbo.org/chapter/01046.htm | abe840075466559a2357f20948fe881d995f5f927f39d6754d62ef09856fb27b |
| https://www.drbo.org/chapter/01047.htm | 5c1a17215b62a338d3fd370eb480581f3bb06312f59f10ec967badc520fcdeee |
| https://www.drbo.org/chapter/01048.htm | 5846f2199a6b767ecca7312f20ecd8d024e5516d3d6028160a75585d21dc7a24 |
| https://www.drbo.org/chapter/01049.htm | 65ae6f2a3a638028cce2b9a8d5637c28f2411a68e243b00175ce9c31c62cbf29 |
| https://www.drbo.org/chapter/01050.htm | 87c4e551b76339c4b8e927799a4419f8e7b56ef4016674fb082b1f87f6e1af82 |
| https://www.drbo.org/chapter/02001.htm | abb95ebcc4b73f1bf605181532308abf887bf6a52149698600c87645a421b64c |
| https://www.drbo.org/chapter/02002.htm | 2b0e98a76697ee4c1f6ebda21d6f822c3a0f7d30762668995dacd11a5c14cc42 |
| https://www.drbo.org/chapter/02003.htm | 67e315082a1dc703713bdeffd5d46a2bd4d93162577035e2c864556d78946c6e |
| https://www.drbo.org/chapter/02004.htm | d95cbb21a7761bf31b0d8d2b5a70ca48e3ac78eb2f9e458e9cfe4f58510e7b8a |
| https://www.drbo.org/chapter/02005.htm | 3f5b4fa4ac12c92b564e11d6ce58041b5bbcc10c0896acf391f3742f55f93ae1 |
| https://www.drbo.org/chapter/02006.htm | 066fb5ba0027afbad75cd6ffaa2a91134c9447607d0f510ef617ff3138442b95 |
| https://www.drbo.org/chapter/02007.htm | 6831a8a9670e22c5858dc68d606c39a9851a795e4fea2d65842a9d58251617a2 |
| https://www.drbo.org/chapter/02008.htm | 46699d9239892a6c1c059ae191aeaa23b7b49ed2cd5c063738a808aa6fe4e666 |
| https://www.drbo.org/chapter/02009.htm | bd3dbb357b40b097daedc90c1dfe69d201cc67ae2fc25beced9957e5f20df455 |
| https://www.drbo.org/chapter/02010.htm | fc5ef927294f7f3e3560177f51ca01615ad7d1dcdab5b32a04eb511ac21d6a85 |
| https://www.drbo.org/chapter/02011.htm | c3dd50156d6a22ebef1d5a6954834a5194de1ec128579980aeca82cc66c2e9d7 |
| https://www.drbo.org/chapter/02012.htm | c8905b939cba7f9c9af3ac8d410592dbba8d7db12289643f1a63dd2c367002fe |
| https://www.drbo.org/chapter/02013.htm | 9754fcd4ed54ff357bf58c61fd07d5206802473ad3fe3aa9ff7451f7b2fb2f24 |
| https://www.drbo.org/chapter/02014.htm | a772267c2d195617568a9b307629d50eecd5226ffc932c7226526efa98d48175 |
| https://www.drbo.org/chapter/02015.htm | e54f04669aa26951efe7dcfbeeb5b157323fe21cfef24bb531342cdc581ce3ea |
| https://www.drbo.org/chapter/02016.htm | 1f77c793625c9ba4ecd3cf9fa94f153f3b7bfbe7496ce92352616a514f0c676c |
| https://www.drbo.org/chapter/02017.htm | e293f9fb5c887af6bc318bd496740a052bb16cd634aba3fa6cbc4b735f249743 |
| https://www.drbo.org/chapter/02018.htm | 8664a9309e50297b94c209a51df6ec6320477f64dc7eb4f29943f033d3b6de5b |
| https://www.drbo.org/chapter/02019.htm | 40e75e17a5436bbbec30549d3eaa647307e5a8ba4150de1c2cfc8c02ec2adc15 |
| https://www.drbo.org/chapter/02020.htm | dac90d5c031f06ca569249ebe2a96c6010588d124f12731587eb8c161e644a4c |
| https://www.drbo.org/chapter/02021.htm | 00db5ff2fba49a9e8c8150178ec061538da002ab2d8f729ef7df9275f548bd9a |
| https://www.drbo.org/chapter/02022.htm | 2d0009ed046923c04e857f688d21cdf5d0b330913d9c8af479fbaa4d46af7782 |
| https://www.drbo.org/chapter/02023.htm | 8908bc6721c72a724cb30433e4d79c7a0bebe794f25a9350348820ea92281177 |
| https://www.drbo.org/chapter/02024.htm | 96669a8bb4963f539ed6cb4d8209960ebebb52bc1083ec4e204338a5d98f449e |
| https://www.drbo.org/chapter/02025.htm | 0b39b787a7cbac001bf8fc8f7f83d9ed1b064e54a4230964ced6b5bd0c97c6a6 |
| https://www.drbo.org/chapter/02026.htm | 0585c3c50afc1a1716c52743225deee545ea3f0e1a1d8568edfdef96daa83623 |
| https://www.drbo.org/chapter/02027.htm | 95f10f8a795e17ccd66fdc40fe4dd6543747e8ca03ed084427a4327eaa279d9b |
| https://www.drbo.org/chapter/02028.htm | 59294518e2f55c98ea96d4bea94b173bbdab3152674d2fa7d7db5c8bd7d2287b |
| https://www.drbo.org/chapter/02029.htm | e63d5af3dbc30ab941996dfedf2c28ac5408b53be8bb363d35f055ef852d4e2f |
| https://www.drbo.org/chapter/02030.htm | 9d3f5e9450b8884c6e2b20dec8191439bfd3da5c8611fa6bbcd49ab447a7d539 |
| https://www.drbo.org/chapter/02031.htm | f05ab7a19e2259804e0f755c2d54ce8079128df9604c98afe791649734415a78 |
| https://www.drbo.org/chapter/02032.htm | 6a2e4ec7fab4ffc31746b47b71e9758ce38e28272deecd04a6bee76c3b1c4e7d |
| https://www.drbo.org/chapter/02033.htm | 053646539709c19e943c136134dd77485dcf5921c76d843052f74c14a1d222e4 |
| https://www.drbo.org/chapter/02034.htm | 394828bd3dd7e28b494bb3672a4f04ad461a0d0e36d9f5d46de318d875af3daf |
| https://www.drbo.org/chapter/02035.htm | 547ce5cb97cd7d2718a4568220792090761d4d4719e2692dae6081f0ebaa4849 |
| https://www.drbo.org/chapter/02036.htm | 23b82d514696af8a25ac786c6392e8619ed2ef8fb1696927822c780476beaffe |
| https://www.drbo.org/chapter/02037.htm | a8c8750ca326d9b1bae42abb36becba14b912e74ee3ba27df2f94521cdb192d2 |
| https://www.drbo.org/chapter/02038.htm | c0d69ee646994506874a6b919154c045780c2a0919afcd727d6a3a619e08b330 |
| https://www.drbo.org/chapter/02039.htm | 586faf636017a8edac3dba6336ebf27b5be9dbc4928234fc8b1b06df4e38e177 |
| https://www.drbo.org/chapter/02040.htm | 0c16e395a10521746cc39d16f7de38e4ab247cde5b93c4b4d4ba4cd434d93c98 |
| https://www.drbo.org/chapter/03001.htm | f2be8b3bef823dcf6a9d6520f4ccbb663680e6dc83d25025abb3ba1d998cbdf3 |
| https://www.drbo.org/chapter/03002.htm | 771fb1b417255d5a7a22b1b812552043f912b1011d550319b257b5c08cc10c9d |
| https://www.drbo.org/chapter/03003.htm | 4352c1ae43fc1675b35f96d71030347bb1ff664ab6340020b15d43ce034e42d9 |
| https://www.drbo.org/chapter/03004.htm | fc26d224c90cf6c3fc27f66724f9c8edff555febadf39046fc080c91181858b2 |
| https://www.drbo.org/chapter/03005.htm | 306cfd4681ba12c1e7031e0d0e2df34eeda04a7c47ab8b59a89cf065168a240a |
| https://www.drbo.org/chapter/03006.htm | 22816233fdf100f77b0cf8d20cb06dab809a39b936ebced85ce887ecf4f3925c |
| https://www.drbo.org/chapter/03007.htm | 7259cffff77fe1ddd5f426c6b5814e7bd35f6f01c73036b1c6d81d926c673eb3 |
| https://www.drbo.org/chapter/03008.htm | daafce64693266b90292e99cdd2d28accb12ed63ad3a4d99eed8941f7cd2c0a9 |
| https://www.drbo.org/chapter/03009.htm | e6272be5968b78a66e51e41ffe7cf5d21ce2ac589429b0f32f805b60f6c814cf |
| https://www.drbo.org/chapter/03010.htm | 500807349a5627903dc2d91e1ad671d7f2ae0159fea078d156b6c938c547f985 |
| https://www.drbo.org/chapter/03011.htm | 28c37f4b707e33313e67dfbbde57e3e70fe43c3c262b42d02d129ec73312e858 |
| https://www.drbo.org/chapter/03012.htm | a7cf4585a55ec6020b4fb0b4351287c323fe2d3e8c0637226f2787fbb27faacc |
| https://www.drbo.org/chapter/03013.htm | e3b1aedc578ca9d4cdb56c1a3ae8849f4e21ba578e57f2463fd3f7bf753eec61 |
| https://www.drbo.org/chapter/03014.htm | b0f9825fdcc53662a7b5fe193f9fa0dd6ac0b05b5543360bf1c69bf651718e69 |
| https://www.drbo.org/chapter/03015.htm | 45670bb5b222b47d4ec52f1a69f278ed3dcb0d9f4c33d5ba5ce55fb077425ea6 |
| https://www.drbo.org/chapter/03016.htm | ccf08d30d897f0b4fb3aa2c1ed9e9b447668fece077e2b2de0ae5d2cf32197b6 |
| https://www.drbo.org/chapter/03017.htm | 122228d35be9d6ed215ed8adc5a5268d3a13688a0f99ebee9328650f27794cf3 |
| https://www.drbo.org/chapter/03018.htm | 653f63be3561c8481dfc350670871f2a31f479d694a7879a234fe12fdc7ec4c3 |
| https://www.drbo.org/chapter/03019.htm | 2d7da0a8a28c42d2819154ecfbb24c8292d09a0b398cf9f5294f88fa20857f0e |
| https://www.drbo.org/chapter/03020.htm | 201401e0fdc77cfb139b01c517c7017d3f57c5eb4fc1c729186036280452ebd0 |
| https://www.drbo.org/chapter/03021.htm | 89d9be79327c7c150e97962b379cd537b29030216dc11535207bf06f1393afb8 |
| https://www.drbo.org/chapter/03022.htm | 157ef0303db52e39c83248d6fe0339c5e695bfc1c4cb2fc94e2adacc664d19b6 |
| https://www.drbo.org/chapter/03023.htm | c5df478a234450540400d05697089845d495d505f0fbd54f0452b70de53f7efd |
| https://www.drbo.org/chapter/03024.htm | 696c8180dff0187b67720da6df6998f1d8c79cac75efacc87a3d045ba0f15bc1 |
| https://www.drbo.org/chapter/03025.htm | 62fca9b9aa08ccd349cce284d5b2267dbb2534706b29919b87dd09c49bf8ebd6 |
| https://www.drbo.org/chapter/03026.htm | bdc6110d4c5c9e70b9c1635e3317a038e95431aaa40465a64bc1c5ad400d20ef |
| https://www.drbo.org/chapter/03027.htm | 2d26b0e4633f8c420a3508a28beeb6dae987715eccded16f60021088700a8073 |
| https://www.drbo.org/chapter/04001.htm | 54adb607d9ac88d7c71b6aaa1290e047b7905ec7ddd9374e36293e79c3deb213 |
| https://www.drbo.org/chapter/04002.htm | d37e1a99786da3e1f9a1a95ba9463a35b4b686891f6e97658bb198da9832f068 |
| https://www.drbo.org/chapter/04003.htm | b5f6d0a6878dafcaab44da4512b49a4ca8adb325cc8508c0a674c991b9739bdf |
| https://www.drbo.org/chapter/04004.htm | 6253a0cf6b30cb6aaf0407d8739b876909d519210d4debd79633833de5d296fe |
| https://www.drbo.org/chapter/04005.htm | 4d3db03b0a97a7a403d5a98764c7819b8326a45c384020f4d4c5f86e11c5cbf9 |
| https://www.drbo.org/chapter/04006.htm | 41dd121014c373c3b4f08b2fe8002d8cb365250e6f89ac56b91bcc7771371121 |
| https://www.drbo.org/chapter/04007.htm | 452b3b18f1023c93cfbb57e3fc0de3bf9d3487c24a01bb6928822abfb0854a06 |
| https://www.drbo.org/chapter/04008.htm | da9b26b3c346712dbe3c1b50be185f541bf542f5948ffa66ac19475272a0c598 |
| https://www.drbo.org/chapter/04009.htm | 929724ab5147500995c8ea44d66a808358081a8968aec89572939185f577e5ed |
| https://www.drbo.org/chapter/04010.htm | 1eb11c9ead39c621401bb5b2d4b286e7c1259cf5f996b954819ddd1d766896f0 |
| https://www.drbo.org/chapter/04011.htm | c4ce1ad8766adebd07b734fa652b73b0ee64b0d421d406b69ac8e31f35fa8526 |
| https://www.drbo.org/chapter/04012.htm | efc5a2205cad68f4d75bc396b4d4a23d3a9339871856359651160b2c5d28ba62 |
| https://www.drbo.org/chapter/04013.htm | d9e94abcd3746b2e6fe4f4ec47c15b2706b63a39429de8d11958b6ebb0cf8798 |
| https://www.drbo.org/chapter/04014.htm | ea7ff02d1c806d52e5498453f50b7e8625f4c2ac37bbbfd6e457d3783d1257c2 |
| https://www.drbo.org/chapter/04015.htm | 3ae3fdae5bd4c3e7220496a6ad5c17093674d79ff29aa818f495ca76634d0943 |
| https://www.drbo.org/chapter/04016.htm | 694f229248e2560bd52dd83c7995dd26105ba23910e003406608647c33e756ca |
| https://www.drbo.org/chapter/04017.htm | 033ef117f10e2e3d0071c46166948455d9eef0f47897ead32d42b7557c3acd67 |
| https://www.drbo.org/chapter/04018.htm | 801bd6b3ea715ff593d97de61afded9cc540623ee936087e94c94379aca5aa48 |
| https://www.drbo.org/chapter/04019.htm | 88a61d0873526308afa5cd01fb9bcc6eb45f1216932207640c97b7f8a3d55085 |
| https://www.drbo.org/chapter/04020.htm | fbc699a3f002492e804409b41c721e71c12bb055ea5d4ec072fa0f23de15be4f |
| https://www.drbo.org/chapter/04021.htm | 886b088ddc874c2fae20c931bd176305ac5b7cab4be2617534cfec437bb28dcc |
| https://www.drbo.org/chapter/04022.htm | 18a2dae1afa57805d06699879be76e1199e863000edb31218c27236bbc89b6bf |
| https://www.drbo.org/chapter/04023.htm | b85814022573ea5b4a68bfe9d348e5551835b16bd16e443bbaf47a91bd3fa12c |
| https://www.drbo.org/chapter/04024.htm | 165bd0e9f57823a13f5c03b4512110c06ae7018c3eb2c078492a20c7605b7d76 |
| https://www.drbo.org/chapter/04025.htm | 4a53df5607c376431a1e0b780a4006d2a42a2ec2c2468e323dcbba26cfc1b618 |
| https://www.drbo.org/chapter/04026.htm | 5637205b1037c347ca2dddd0fab478aa343af881f8c28036ef812065fd6cdfbe |
| https://www.drbo.org/chapter/04027.htm | fcc8eb3cdb6581f00adf7fa23da91406eb5cc838bf8b5b1bc09a763dd6156dbc |
| https://www.drbo.org/chapter/04028.htm | d1133afc67b3db790356c0861b26c9788476bb57f2168afa7e7d56eef6fe6fe5 |
| https://www.drbo.org/chapter/04029.htm | 3f5efe3ab8b867c5098f40fea842377f1f90faf1c57aac705ae9765538f1428c |
| https://www.drbo.org/chapter/04030.htm | 2d8adc32793c748e968a831e952032ebd130e1d3c811684b24addb981b9bf323 |
| https://www.drbo.org/chapter/04031.htm | 1e9ab16f4746e395a4bc36a86687e65dd4bd9d914bfbb82a4322ddfd9244cdd8 |
| https://www.drbo.org/chapter/04032.htm | ce975d9eb91cbe38b381dbce578ead18f250ca164add3572b1eb431e834799d6 |
| https://www.drbo.org/chapter/04033.htm | f3f302353f5bfe4d9a1fe3ba80d1b14c7bb0ef9af1879f0d81357940e2314995 |
| https://www.drbo.org/chapter/04034.htm | 3f6df51147c91ae123ff6865f49e683511a9a51ba8ee54a0e818e88a6172825c |
| https://www.drbo.org/chapter/04035.htm | f34ae5789d64b29304fb7bdd785f484c403d72aabec429751bef922e35ff78da |
| https://www.drbo.org/chapter/04036.htm | 1fbbbdedcb07ef8139341f80ab12dc24e82b9985b7e7f71f1726b8a5a3c38003 |

## Decisions
- **Num 5:2 leprosum**: the Latin review of Dec 14, 2026, 10:32 PM ET changed the gloss from "leprous (one)" to "leprous person". The build applies it with `NUMBERS_GLOSS_FIXES`.

- **Numbers line breaks and spelling**: the Latin review of Dec 15, 2026 confirmed that Numbers follows drbo.org for six line-break or stray-mark artefacts (2:15, 26:41 "forty- five"; 5:15 "frank- incense"; 24:21 "in- deed"; 35:20 "thing- at"; 14:38 "Josue .the"), for "fulfil" (4:43, 15:8, 23:19, 30:3, 30:5, 30:10, 30:15) and for "to morrow" (11:18, 14:25, 16:7, 16:16). The space eng-dra puts before some punctuation marks stays.

## Rebuild pack
```bash
python3 tools/pipeline/build_genesis_pack.py
```
