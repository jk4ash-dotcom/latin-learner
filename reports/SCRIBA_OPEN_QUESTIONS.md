# Open questions for Scriba (Biblical Latin) — post v0.1.19 Critic FULL #1 (Load/UI JVM) · content still Wave 12 @ 436fb68

## Phonetics
1. Confirm ecclesiastical-italianate-v1 rules (soft c/g, ti+vowel, ae/oe→e) for Genesis proper names.
2. ~~Diaeresis handling (*Noë*, *Israël*, *Ismaël*, …)~~ → Wave 8: ae/oe merge skipped; **`phoneticPending` cleared** (confirmed).
3. Should macron-aware or stress-marked output be required before promote?
4. Classical toggle: defer, but document any verses where ecclesiastical vs classical differs pedagogically.

## Glosses
1. ~~False Whitaker: deus/domin/sum/ejur~~ → curated Biblical primaries (v0.1.1 PASS).
2. ~~Must-list stubs (est, ait, dixit, …)~~ → curated filled; UI policy unchanged.
3. ~~v0.1.2 ship-block closed-class~~ → curated: et/in/ad/de/super/qui/mei/mi/ubi/num/vita(e)/lux (+ vocavitque/benedixitque). **mei/mi must never gloss “urinate”.**
4. ~~v0.1.3 meis/quis~~ → declined meus-family (incl. all 11× Genesis *meis*, Gen.2.23) curated my/mine with w:mei urinate guard; *Quis/quis* → who? (not how?).
5. ~~v0.1.4 illud/manus~~ → *illud* (+ ille-family) that/it (block illūdō sexual; Gen.3.3); *manum*/*manus* hand (block maneō sexual overnight; Gen.3.22).
6. ~~v0.1.5 Adam~~ → all Genesis *Adam* → proper name Adam (block `w:adam`/adamō lust; Gen.2–3 14×).
7. ~~v0.1.6 Adam genitive~~ → *Adæ*/*Adae* → Adam (gen.) (block `w:adar` plow carefully; Gen.2.20, 3.17, 3.21). Nominative-only key insufficient.
8. ~~v0.1.7 terra~~ → *terra*/*terram*/*terrae*/*terras* (+ *terrisque*/*terramque*) → earth/land (block `w:terr`/terreō frighten; Gen.1.1 *terram*). Do not fold terror/terrestris/terret.
9. ~~v0.1.8 Wave 2 prefer-N~~ → *caeli* heaven(s) not beer; *dies*/*die*/*diem*/*diei* day not diesis; *lucem* light; *aqua** water(s) not fetch-V (not *aquilonem*); *tenebr** darkness N; *faciem*/*facie*/*facies* face N (*faciam* stays make); *anim** soul/living being not mind-only; *imaginem* image; *species*/*speciem* kind; *stellas* stars.
10. ~~Gen.6.14–16 / 18.29 etc. *facies* = faciō 2sg fut.~~ → verse-context override v0.1.14 (`curated:facies_make`); face N elsewhere (Gen.4.6, 40.7) preserved. Also Gen.18.25 / 20.13 / 21.23 / 47.29.
11. ~~Gen.4.23 *Adæ* = Ada (Lamech’s wife)~~ → verse-context override v0.1.13 (Adam gen. elsewhere preserved). ~~Gen.10/14 Adamam/Adamæ Admah place~~ → curated v0.1.11 (lust primary killed).
12. ~~v0.1.9 Wave 3 pronouns~~ → *tibi* to/for you (not flute); *ei* to/for him/her (not Ah!/Woe!); *eos*/*eis*/*ea*/*eas*; *suas* own (not urge); *suum*/*eam*/*hoc*/*vobis* filled. **Scriba Wave 3 CLEAR**.
13. ~~v0.1.10 Wave 4 sum leftovers~~ → *sit* let it be/may be (not allow/permit); *erunt* they will be (not pluck/dig); *essem*/*esses* I/you were (not eat); *esset* were (stub filled); *sint* they may be (not but if); cheap *sim*/*sis*/*simus*/*sitis*/*essent*/*ero*/*eris*/*erit*/*erimus*/*eritis*/*fuerit*/*fuerint*/*fuisset*. **Scriba Wave 3 CLEAR**; Hold Critic→Argus.
14. ~~v0.1.11 Wave 5 proper-name false friends~~ → *Sara*/*Saram*/*Saræ*/*Sarai* → Sarah/Sarai (not hoe); *Lot* → Lot (not wash); *Edom* → Edom (not subdue); *sex* → six (not sex); *venit*/*Venite* → come (not go for sale); *Adamam*/*Adamæ* → Admah place (kill lust); *Bala*/*Balam*/*Balæ* → Bala (not bleat); *Her* → Her (not stick); *Sale* → Sale (not leap); *Salem* → Salem place (not leap). **Scriba Wave 5 CLEAR** (at ship); Hold Critic→Argus.
15. ~~v0.1.12 Wave 6 V-over-N mid pack~~ → *domus* house (not subdue); *locus* place (not place-V); *servus* servant (not serve-V); *pactum* covenant (not compose); *peccatum* sin N (not sin-V); *vox*/*vocem* voice; *opus* work; *genus* kind; *boves* oxen; *ancilla* maidservant; *vestis* garment; *pars* part; *nomina* names; *porta* gate; *potum* drink. **Scriba Wave 5 CLEAR**; Hold Critic→Argus.
16. ~~v0.1.13 Wave 7 high-value stubs~~ → Gen1–3-first + frequency: suus/tuus leftovers; quem/quid/haec/cui/nos/nobis/se/sibi/vos/his/eorum; dicens/respondit/tulit/…; Joseph/Abraham/Isaac/Esau/Noe+; Gen.4.23 Ada; Sella never chair. **Scriba Wave 6 CLEAR**; Hold Critic→Argus.
17. ~~v0.1.14 Wave 8~~ → phoneticPending cleared (Noë/Israël); Gen1–3 high-value stubs (subjicite/dominamini/dii/requievit/sanctificavit/formavit/inspiravit/morieris/moriemini/decepit/conteret/relinquet/adhaerebit/induit/ejecitque/collocavit); facies Gen.6.14–16/18.29(+18.25/20.13/21.23/47.29)→faciō verse-override; cheap high-freq burn-down. **Scriba Wave 7 CLEAR**; Hold Critic→Argus.
18. ~~v0.1.15 Wave 9~~ → `similis` like/similar ADJ (≠ imitate; Gen.2.20); `ornatus` adornment/array N (≠ equip; Gen.2.1); `quæ`/`qua` which/that relative (≠ where; Gen1–3); optional `Quare`→why. **Scriba Wave 8 CLEAR**; Hold Critic→Argus.
19. ~~v0.1.16 Wave 10~~ → `luminaria`/`luminare` lights (≠ car-light); `humo` ground/soil abl. (≠ bury); `comedit`/`comedi` ate (≠ meal); `me` me (acc.) (≠ my); `quod` that/which (not because-only); `vero` but/indeed (≠ yes); `scientiæ` of knowledge; `quartus` fourth; `secundum` according to; `jumenta` cattle/beasts of burden; soft `firmamentum`/`quam`. **Scriba Wave 9 surfaces PASS + FURTHER_AMENDS**; Hold Critic→Argus.
20. ~~v0.1.17 Wave 11~~ → `maria` seas (≠ Marius); `habens`/`habent` having (≠ thong/strap); `tertius`/`tertii` third (≠ three); `signa` signs (≠ battle standard); `annos` years (≠ aged); `grandia` great (≠ increase); `quintus` fifth; `sextus` sixth; `e` from/out of (≠ -dem/idem); `rem` thing/matter (≠ oar); `uxori` to/for (his) wife; `scientes`/`sciens` knowing; `amborum` of both; `abscondit` hid (V); `dedit` gave; `conceptus` conception(s) N; `paries` you will bear (≠ wall); `vivat` may live; `flammeum` flaming (≠ bridal veil); soft `firmamento`/`quo`. **Scriba Wave 10 surfaces PASS + FURTHER_AMENDS**; Hold Critic→Argus.
21. ~~v0.1.18 Wave 12~~ → Scriba FULL residual Gen1–3 (S1–S4 + MUST_FIX + cheap): feminam/caro/cost*/Tigris/vadit/auram/maledict*; os bone @2.23+29.14; spiraculum/divisit/simile/optimum/agri/uni/una/aperti/volatil*/eo/juxta/quocumque/cumque/omnia*/cunct*; septimo/secundus*/nostram/vestri/replete; factum family ≠happen; enim/carne/adjutor/pulchrum/generationes; pro@2.21; dedi/nascitur/Formatis/lign*/tunicas/ne; soft inspiravit/subjicite; mulier drop mistress; Virago etym.; Bela/venerit. **Await Scriba Re-CLEAR**; Hold Critic→Argus.
22. Remaining `stub:*` after Wave 12 — further pass expected later (FULL_PROMOTE still NO); Hold Critic→Argus.
22b. ~~v0.1.19 Critic FULL batch item #1~~ → Load/UI invariant JVM tests with fake `assetOpener` (catalog-first `glossesReady` false, `ensureGlosses`, `ensureBook`/BookIndex, `GlossDisplay.forToken` null/stub/pending/curated + Nav load/error copy). Content pack unchanged @ 436fb68. **Hold Argus.**
23. Homograph policy (v0.1.2): Biblical N/V **only** for deus/dominus — **not** prep/conj/pron/adv. Documented in `docs/SOURCES.md` + pack builder. Prefer full WORDS morphology later?

## Versification
Original 10 Douay gaps remapped or curated Challoner PD (`meta.gaps`). Additional eng-dra “dummy” slots are left as honest missing (no fake Challoner). Confirm remaps + curated 39.19 / 49.29.

## Copy
About string locked: “Latin text: Clementine Vulgate (PD; Clementine Vulgate Project / Michael Tweedale).”
