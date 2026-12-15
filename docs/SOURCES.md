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

## Decisions
- **Num 5:2 leprosum**: the Latin review of Dec 14, 2026, 10:32 PM ET changed the gloss from "leprous (one)" to "leprous person". The build applies it with `NUMBERS_GLOSS_FIXES`.

## Rebuild pack
```bash
python3 tools/pipeline/build_genesis_pack.py
```
