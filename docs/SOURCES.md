# Sources — Latin Learner POC

## Latin text
- **Edition:** Clementine Vulgate
- **Pin:** `https://raw.githubusercontent.com/seven1m/open-bibles/master/lat-clementine.usfx.xml`
- **Local extracts:** `vendor/open-bibles/lat-clementine-genesis.usfx.xml`, `vendor/open-bibles/lat-clementine-exodus.usfx.xml`, `vendor/open-bibles/lat-clementine-leviticus.usfx.xml`, `vendor/open-bibles/lat-clementine-numbers.usfx.xml`, `vendor/open-bibles/lat-clementine-deuteronomy.usfx.xml`, `vendor/open-bibles/lat-clementine-joshua.usfx.xml`, `vendor/open-bibles/lat-clementine-judges.usfx.xml`, `vendor/open-bibles/lat-clementine-ruth.usfx.xml`, `vendor/open-bibles/lat-clementine-1kings.usfx.xml`, `vendor/open-bibles/lat-clementine-2kings.usfx.xml` (sha256 of the full file in `vendor/SOURCE_PINS.md`)
- **Attribution (About copy):** Latin text: Clementine Vulgate (PD; Clementine Vulgate Project / Michael Tweedale).
- **License:** Public Domain

## English underlay
- **Edition:** Douay–Rheims Challoner (eng-dra / DOUR) — **not KJV**
- **Pin:** `https://raw.githubusercontent.com/seven1m/open-bibles/579eaba256c674beb652991bd04ad941af829532/eng-dra.zefania.xml` (deleted upstream on master on 2026-11-04)
- **Local extracts:** `vendor/open-bibles/eng-dra-genesis.zefania.xml`, `vendor/open-bibles/eng-dra-exodus.zefania.xml`, `vendor/open-bibles/eng-dra-leviticus.zefania.xml`, `vendor/open-bibles/eng-dra-numbers.zefania.xml`, `vendor/open-bibles/eng-dra-deuteronomy.zefania.xml`, `vendor/open-bibles/eng-dra-joshua.zefania.xml`, `vendor/open-bibles/eng-dra-judges.zefania.xml`, `vendor/open-bibles/eng-dra-ruth.zefania.xml`, `vendor/open-bibles/eng-dra-1kings.zefania.xml`, `vendor/open-bibles/eng-dra-2kings.zefania.xml`
- **License:** Public Domain
- **Alignment:** verse-level by `(chapter, verse)` against Vulgate USFX ids.
- **Versification:** each Vulgate verse takes its text from the eng-dra verse that holds it (source tables below); where eng-dra has no text the drbo.org text is restored. The build refuses a dummy, empty or placeholder English verse in any book and checks every verse against the pinned drbo.org text of the same number (`douay_guard`: token overlap at least `DOUAY_SAME_VERSE_OVERLAP`, and no other verse of the chapter closer).

### Source table, Genesis (Vulgate → eng-dra)
In nine Genesis chapters (17, 18, 20, 27, 38, 39, 40, 41, 49) eng-dra carries dummy verses and skips numbers, so its text sits under other numbers. `GENESIS_DOUAY_SOURCE` lists each of the 148 Vulgate verses whose text eng-dra holds under another number, found by matching every eng-dra verse of the chapter against the drbo.org text; every other verse uses the same number. Remapped verses cite their eng-dra number in `english.source` and are not listed in `meta.gaps`.

| Vulgate | eng-dra |
|---------|---------|
| 17.26 | 17.28 |
| 18.2 | 18.3 |
| 18.3 | 18.4 |
| 18.4 | 18.5 |
| 18.5 | 18.6 |
| 18.6 | 18.7 |
| 18.7 | 18.8 |
| 18.8 | 18.9 |
| 18.9 | 18.10 |
| 18.10 | 18.11 |
| 18.11 | 18.12 |
| 18.12 | 18.13 |
| 18.13 | 18.14 |
| 18.14 | 18.15 |
| 18.15 | 18.16 |
| 18.16 | 18.17 |
| 18.17 | 18.18 |
| 18.18 | 18.19 |
| 18.19 | 18.20 |
| 18.20 | 18.21 |
| 18.21 | 18.22 |
| 18.22 | 18.23 |
| 18.23 | 18.24 |
| 18.24 | 18.25 |
| 18.25 | 18.26 |
| 18.26 | 18.27 |
| 18.27 | 18.28 |
| 18.28 | 18.29 |
| 18.29 | 18.30 |
| 18.30 | 18.31 |
| 18.31 | 18.32 |
| 18.32 | 18.33 |
| 18.33 | 18.34 |
| 20.15 | 20.16 |
| 20.17 | 20.18 |
| 20.18 | 20.19 |
| 27.24 | 27.23 |
| 38.15 | 38.16 |
| 38.17 | 38.18 |
| 38.18 | 38.19 |
| 38.19 | 38.20 |
| 38.20 | 38.21 |
| 38.21 | 38.22 |
| 38.22 | 38.23 |
| 38.23 | 38.24 |
| 38.24 | 38.25 |
| 38.25 | 38.27 |
| 38.27 | 38.29 |
| 38.28 | 38.30 |
| 38.29 | 38.31 |
| 38.30 | 38.32 |
| 39.6 | 39.8 |
| 39.8 | 39.10 |
| 39.9 | 39.11 |
| 39.10 | 39.12 |
| 39.11 | 39.13 |
| 39.12 | 39.14 |
| 39.13 | 39.15 |
| 39.14 | 39.16 |
| 39.15 | 39.18 |
| 39.16 | 39.20 |
| 39.17 | 39.21 |
| 39.18 | 39.22 |
| 39.19 | 39.23 |
| 39.20 | 39.24 |
| 39.21 | 39.25 |
| 39.22 | 39.26 |
| 39.23 | 39.27 |
| 40.15 | 40.16 |
| 40.16 | 40.18 |
| 40.17 | 40.19 |
| 40.18 | 40.20 |
| 40.19 | 40.21 |
| 40.20 | 40.22 |
| 40.21 | 40.23 |
| 40.22 | 40.24 |
| 40.23 | 40.25 |
| 41.5 | 41.6 |
| 41.6 | 41.8 |
| 41.7 | 41.9 |
| 41.8 | 41.10 |
| 41.9 | 41.11 |
| 41.10 | 41.12 |
| 41.11 | 41.13 |
| 41.12 | 41.14 |
| 41.13 | 41.15 |
| 41.14 | 41.16 |
| 41.15 | 41.17 |
| 41.16 | 41.18 |
| 41.17 | 41.19 |
| 41.18 | 41.20 |
| 41.19 | 41.21 |
| 41.20 | 41.22 |
| 41.21 | 41.23 |
| 41.22 | 41.24 |
| 41.23 | 41.25 |
| 41.24 | 41.26 |
| 41.25 | 41.27 |
| 41.26 | 41.28 |
| 41.27 | 41.29 |
| 41.28 | 41.30 |
| 41.29 | 41.31 |
| 41.30 | 41.32 |
| 41.31 | 41.33 |
| 41.32 | 41.34 |
| 41.33 | 41.35 |
| 41.34 | 41.36 |
| 41.35 | 41.37 |
| 41.36 | 41.38 |
| 41.37 | 41.39 |
| 41.38 | 41.40 |
| 41.39 | 41.41 |
| 41.40 | 41.42 |
| 41.41 | 41.43 |
| 41.42 | 41.44 |
| 41.43 | 41.45 |
| 41.44 | 41.46 |
| 41.45 | 41.47 |
| 41.46 | 41.48 |
| 41.47 | 41.49 |
| 41.48 | 41.50 |
| 41.49 | 41.51 |
| 41.50 | 41.52 |
| 41.51 | 41.53 |
| 41.52 | 41.54 |
| 41.53 | 41.55 |
| 41.54 | 41.56 |
| 41.55 | 41.57 |
| 41.56 | 41.58 |
| 41.57 | 41.59 |
| 49.15 | 49.16 |
| 49.16 | 49.18 |
| 49.17 | 49.19 |
| 49.18 | 49.20 |
| 49.19 | 49.21 |
| 49.20 | 49.22 |
| 49.21 | 49.23 |
| 49.22 | 49.24 |
| 49.23 | 49.25 |
| 49.24 | 49.26 |
| 49.25 | 49.28 |
| 49.26 | 49.30 |
| 49.27 | 49.31 |
| 49.28 | 49.32 |
| 49.29 | 49.33 |
| 49.30 | 49.34 |
| 49.31 | 49.35 |
| 49.32 | 49.36 |

### Source table, Exodus (Vulgate → eng-dra)
| Vulgate | eng-dra |
|---------|---------|
| 9.22 | 9.21 |
| 9.23 | 9.22 |
| 28.43 | 28.44 |

### Source table, Deuteronomy (Vulgate → eng-dra)
In chapters 1, 11 and 26 eng-dra holds the text of 78 verses under other numbers (`DEUTERONOMY_DOUAY_SOURCE`): 1:5 is eng-dra 1:7; 1:6–1:40, 1:42 and 1:44–1:46 are eng-dra verse+2; 1:41 is eng-dra 1:6, whose stray leading "l " is removed by a fix below; 11:7–11:31 are eng-dra verse+1; 26:8–26:19 are eng-dra verse+1. Every mapping was matched text to text against the drbo.org chapter pages. 1:43 is not in the table: eng-dra 1:43 is a dummy verse, and the verse ships as a drbo.org restore (below), whose text is the same as eng-dra 1:45. Remapped verses cite their eng-dra number in `english.source` and are not listed in `meta.gaps`.

| Vulgate | eng-dra |
|---------|---------|
| 1.5 | 1.7 |
| 1.6 | 1.8 |
| 1.7 | 1.9 |
| 1.8 | 1.10 |
| 1.9 | 1.11 |
| 1.10 | 1.12 |
| 1.11 | 1.13 |
| 1.12 | 1.14 |
| 1.13 | 1.15 |
| 1.14 | 1.16 |
| 1.15 | 1.17 |
| 1.16 | 1.18 |
| 1.17 | 1.19 |
| 1.18 | 1.20 |
| 1.19 | 1.21 |
| 1.20 | 1.22 |
| 1.21 | 1.23 |
| 1.22 | 1.24 |
| 1.23 | 1.25 |
| 1.24 | 1.26 |
| 1.25 | 1.27 |
| 1.26 | 1.28 |
| 1.27 | 1.29 |
| 1.28 | 1.30 |
| 1.29 | 1.31 |
| 1.30 | 1.32 |
| 1.31 | 1.33 |
| 1.32 | 1.34 |
| 1.33 | 1.35 |
| 1.34 | 1.36 |
| 1.35 | 1.37 |
| 1.36 | 1.38 |
| 1.37 | 1.39 |
| 1.38 | 1.40 |
| 1.39 | 1.41 |
| 1.40 | 1.42 |
| 1.41 | 1.6 |
| 1.42 | 1.44 |
| 1.44 | 1.46 |
| 1.45 | 1.47 |
| 1.46 | 1.48 |
| 11.7 | 11.8 |
| 11.8 | 11.9 |
| 11.9 | 11.10 |
| 11.10 | 11.11 |
| 11.11 | 11.12 |
| 11.12 | 11.13 |
| 11.13 | 11.14 |
| 11.14 | 11.15 |
| 11.15 | 11.16 |
| 11.16 | 11.17 |
| 11.17 | 11.18 |
| 11.18 | 11.19 |
| 11.19 | 11.20 |
| 11.20 | 11.21 |
| 11.21 | 11.22 |
| 11.22 | 11.23 |
| 11.23 | 11.24 |
| 11.24 | 11.25 |
| 11.25 | 11.26 |
| 11.26 | 11.27 |
| 11.27 | 11.28 |
| 11.28 | 11.29 |
| 11.29 | 11.30 |
| 11.30 | 11.31 |
| 11.31 | 11.32 |
| 26.8 | 26.9 |
| 26.9 | 26.10 |
| 26.10 | 26.11 |
| 26.11 | 26.12 |
| 26.12 | 26.13 |
| 26.13 | 26.14 |
| 26.14 | 26.15 |
| 26.15 | 26.16 |
| 26.16 | 26.17 |
| 26.17 | 26.18 |
| 26.18 | 26.19 |
| 26.19 | 26.20 |

### Source table, Joshua (Vulgate → eng-dra)
In Joshua chapters 2 and 18 eng-dra holds the text of 40 verses under other numbers (`JOSHUA_DOUAY_SOURCE`): 2:9 is eng-dra 2:11; 2:11–2:24 are eng-dra verse+2; 18:3–18:20 and 18:22–18:28 are eng-dra verse+1. eng-dra chapter 2 has no 2:9, holds the rest of 2:10 at eng-dra 2:10 and the opening "We have heard that" alone at eng-dra 2:12; eng-dra chapter 18 has no 18:3 and a dummy verse at eng-dra 18:22, which no verse uses. Every mapping was matched text to text against the drbo.org chapter pages. 2:10 and 18:21 are not in the table: they ship as drbo.org restores (below). The book code is `Josh`.

| Vulgate | eng-dra |
|---------|---------|
| 2.9 | 2.11 |
| 2.11 | 2.13 |
| 2.12 | 2.14 |
| 2.13 | 2.15 |
| 2.14 | 2.16 |
| 2.15 | 2.17 |
| 2.16 | 2.18 |
| 2.17 | 2.19 |
| 2.18 | 2.20 |
| 2.19 | 2.21 |
| 2.20 | 2.22 |
| 2.21 | 2.23 |
| 2.22 | 2.24 |
| 2.23 | 2.25 |
| 2.24 | 2.26 |
| 18.3 | 18.4 |
| 18.4 | 18.5 |
| 18.5 | 18.6 |
| 18.6 | 18.7 |
| 18.7 | 18.8 |
| 18.8 | 18.9 |
| 18.9 | 18.10 |
| 18.10 | 18.11 |
| 18.11 | 18.12 |
| 18.12 | 18.13 |
| 18.13 | 18.14 |
| 18.14 | 18.15 |
| 18.15 | 18.16 |
| 18.16 | 18.17 |
| 18.17 | 18.18 |
| 18.18 | 18.19 |
| 18.19 | 18.20 |
| 18.20 | 18.21 |
| 18.22 | 18.23 |
| 18.23 | 18.24 |
| 18.24 | 18.25 |
| 18.25 | 18.26 |
| 18.26 | 18.27 |
| 18.27 | 18.28 |
| 18.28 | 18.29 |

### Source table, Judges (Vulgate → eng-dra)
In Judges chapters 2 and 6 eng-dra holds the text of 39 verses under other numbers (`JUDGES_DOUAY_SOURCE`): 2:23 is eng-dra 2:29; 6:2-6:9 and 6:11-6:40 are eng-dra verse+1. eng-dra 2:23-2:28 and eng-dra 6:11 are dummy verses ("inserted by amos"), which no verse uses, and eng-dra chapter 6 has no verse numbered 6:2: the 6:2 text sits at eng-dra 6:3. Every mapping was matched text to text against the drbo.org chapter pages. 6:10 is not in the table: it ships as a drbo.org restore (below). The book code is `Judg`.

| Vulgate | eng-dra |
|---------|---------|
| 2.23 | 2.29 |
| 6.2 | 6.3 |
| 6.3 | 6.4 |
| 6.4 | 6.5 |
| 6.5 | 6.6 |
| 6.6 | 6.7 |
| 6.7 | 6.8 |
| 6.8 | 6.9 |
| 6.9 | 6.10 |
| 6.11 | 6.12 |
| 6.12 | 6.13 |
| 6.13 | 6.14 |
| 6.14 | 6.15 |
| 6.15 | 6.16 |
| 6.16 | 6.17 |
| 6.17 | 6.18 |
| 6.18 | 6.19 |
| 6.19 | 6.20 |
| 6.20 | 6.21 |
| 6.21 | 6.22 |
| 6.22 | 6.23 |
| 6.23 | 6.24 |
| 6.24 | 6.25 |
| 6.25 | 6.26 |
| 6.26 | 6.27 |
| 6.27 | 6.28 |
| 6.28 | 6.29 |
| 6.29 | 6.30 |
| 6.30 | 6.31 |
| 6.31 | 6.32 |
| 6.32 | 6.33 |
| 6.33 | 6.34 |
| 6.34 | 6.35 |
| 6.35 | 6.36 |
| 6.36 | 6.37 |
| 6.37 | 6.38 |
| 6.38 | 6.39 |
| 6.39 | 6.40 |
| 6.40 | 6.41 |

### Source table, 2 Kings (Vulgate → eng-dra)
eng-dra 2 Kings chapter 5 has no verse numbered 5:2: its 5:3-5:10 hold drbo.org 5:2-5:9, its 5:11 is a dummy verse ("dummy verses inserted by amos") that no verse uses, and its 5:12-5:26 hold drbo.org 5:11-5:25 (`SECOND_KINGS_DOUAY_SOURCE`, 23 entries). drbo.org 5:10 survives in eng-dra only as a chapter remark, so it ships as a drbo.org restore (below). Every mapping was matched text to text against the drbo.org chapter page. The book code is `2Sam`.

| Vulgate | eng-dra |
|---------|---------|
| 5.2 | 5.3 |
| 5.3 | 5.4 |
| 5.4 | 5.5 |
| 5.5 | 5.6 |
| 5.6 | 5.7 |
| 5.7 | 5.8 |
| 5.8 | 5.9 |
| 5.9 | 5.10 |
| 5.11 | 5.12 |
| 5.12 | 5.13 |
| 5.13 | 5.14 |
| 5.14 | 5.15 |
| 5.15 | 5.16 |
| 5.16 | 5.17 |
| 5.17 | 5.18 |
| 5.18 | 5.19 |
| 5.19 | 5.20 |
| 5.20 | 5.21 |
| 5.21 | 5.22 |
| 5.22 | 5.23 |
| 5.23 | 5.24 |
| 5.24 | 5.25 |
| 5.25 | 5.26 |

### Joined verse, 2 Kings 13:39 (`DOUAY_JOINED`)
The Vulgate has 695 verses in 2 Kings; drbo.org and eng-dra have 694. Douay 13:38 prints the text of Latin 13:38 and 13:39 together ("And Absalom after he was fled, and come into Gessur, was there three years. And king David ceased to pursue after Absalom, because he was comforted concerning the death of Amnon."). The shared English ships once, on 13:38. Latin 13:39 ships with empty English and `english.joinedWith` = `2Sam.13.38`, and `meta.gaps` records it with resolution `joined_with_previous`. The app shows "Joined with verse 38" on 13:39 instead of repeating the text. `douay_guard` accepts a joined verse only right after its host, with empty text and the link set, checked by `test_2kings_pack`.

### drbo.org restores
eng-dra has no text at all for these verses, so the build ships the drbo.org text verbatim (`DRBO_RESTORES`, source `Douay-Rheims Challoner (drbo.org)`). They are the only `meta.gaps` entries of Genesis, Exodus and Deuteronomy (resolution `drbo_restore`). In Deuteronomy eng-dra 1:43 is a dummy verse (its text sits at eng-dra 1:45), eng-dra has no 11:32 (a garbled copy survives only in a chapter remark), and eng-dra 26:7 stops at "looked down upon our af". In Joshua eng-dra 2:10 lacks the opening "We have heard that", which sits alone at eng-dra 2:12, and eng-dra has no 18:21 (a garbled copy survives only in a chapter remark); both restores are approved on the Deuteronomy 11:32 and 26:7 precedent. In Judges eng-dra has no 6:10 (eng-dra 6:11 is a dummy verse), so 6:10 is a drbo.org restore. In 2 Kings eng-dra has 5:10 only as a chapter remark, so 5:10 is a drbo.org restore.

| verse | drbo.org |
|-------|----------|
| Gen 20.16 | https://www.drbo.org/chapter/01020.htm |
| Gen 27.23 | https://www.drbo.org/chapter/01027.htm |
| Gen 38.16 | https://www.drbo.org/chapter/01038.htm |
| Gen 38.26 | https://www.drbo.org/chapter/01038.htm |
| Gen 40.9 | https://www.drbo.org/chapter/01040.htm |
| Exo 9.21 | https://www.drbo.org/chapter/02009.htm |
| Deut 1.43 | https://www.drbo.org/chapter/05001.htm |
| Deut 11.32 | https://www.drbo.org/chapter/05011.htm |
| Deut 26.7 | https://www.drbo.org/chapter/05026.htm |
| Josh 2.10 | https://www.drbo.org/chapter/06002.htm |
| Josh 18.21 | https://www.drbo.org/chapter/06018.htm |
| Judg 6.10 | https://www.drbo.org/chapter/07006.htm |
| 2Sam 5.10 | https://www.drbo.org/chapter/10005.htm |

### Douay corrections, Genesis, Exodus and Leviticus (eng-dra → drbo.org)
Each row is one fix in `GENESIS_DOUAY_FIXES`, `EXODUS_DOUAY_FIXES` or `LEVITICUS_DOUAY_FIXES`, applied after the source table to one verse as a whole-word match that must occur exactly the given number of times. Each fixes an OCR word, a dropped, duplicated or cut-off phrase, a line-break artefact or stray punctuation, so the verse reads as the drbo.org chapter page reads it. Gen 6:19, 24:10, 24:11, 24:16, 31:6 and 42:37 follow drbo.org. Lev 22:19 and 22:21 keep "beeves" (drbo.org reads "calves"; the Latin is bobus).

| Gen | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 1.12 | fruit | fruit, | 1 |
| 1.30 | the beasts | beasts | 1 |
| 2.5 | spring | sprung | 1 |
| 2.6 | out | out of | 1 |
| 2.10 | out | out of | 1 |
| 2.13 | Ethiopia | Ethiopia. | 1 |
| 2.15 | for | of | 1 |
| 2.15 | keep | to keep | 1 |
| 3.1 | made. | had made. | 1 |
| 3.14 | the beasts | beasts | 1 |
| 3.18 | eat | shalt eat | 1 |
| 4.11 | hand, | hand. | 1 |
| 4.12 | vagabond | a vagabond | 1 |
| 4.19 | was Sella. | Sella. | 1 |
| 4.23 | Sell: | Sella: | 1 |
| 5.11 | the | all the | 1 |
| 5.13 | forty | and forty | 1 |
| 5.29 | earth | earth, | 1 |
| 5.30 | and he | and | 1 |
| 6.1 | them. | them, | 1 |
| 6.2 | themselves | to themselves | 1 |
| 6.4 | men and | men, and | 1 |
| 6.10 | Japheth.\ | Japheth. | 1 |
| 6.19 | each | a | 1 |
| 6.20 | earth | the earth | 1 |
| 7.2 | female. | the female. | 1 |
| 7.3 | female. | the female. | 1 |
| 7.3 | seven,the | seven, the | 1 |
| 7.8 | the beasts | beasts | 1 |
| 7.10 | seven | the seven | 1 |
| 7.11 | hundreth | hundredth | 1 |
| 7.11 | Noe | Noe, | 1 |
| 7.11 | open: | opened: | 1 |
| 7.14 | and every fowl according to its kind, all | all | 1 |
| 7.14 | fly. | fly, | 1 |
| 7.17 | earth. | the earth. | 1 |
| 7.23 | to | even to | 1 |
| 8.13 | hundreth | hundredth | 1 |
| 8.17 | livings | living | 1 |
| 8.17 | increased | increase | 1 |
| 9.8 | This | Thus | 1 |
| 9.12 | will give | give | 1 |
| 9.22 | Chaanan | Chanaan | 1 |
| 9.25 | Chaanan, | Chanaan, | 1 |
| 9.25 | servants, | servants | 1 |
| 10.4 | Cetthim, | Cetthim | 1 |
| 10.7 | Chus: Saba | Chus: Saba, | 1 |
| 10.8 | earth. | the earth. | 1 |
| 10.21 | children | the children | 1 |
| 10.23 | Gether: | Gether, | 1 |
| 10.27 | Anduram, | Aduram, | 1 |
| 10.29 | Jobab. | Jobab. All these were the sons of Jectan. | 1 |
| 11.3 | them | them with fire. And they had brick instead | 1 |
| 11.7 | may | confound their tongue, that they may | 1 |
| 11.10 | old when he begot Arphaxad, two years after | after | 1 |
| 11.32 | tow | two | 1 |
| 12.1 | they | thy | 1 |
| 12.16 | maidservants, | maid servants, | 1 |
| 12.18 | wife. | wife? | 1 |
| 12.19 | Now | Now, | 1 |
| 14.16 | also | also and | 1 |
| 14.20 | gace | gave | 1 |
| 15.5 | thought | brought | 1 |
| 15.7 | gibe | give | 1 |
| 15.11 | carcasses, | the carcasses, | 1 |
| 15.21 | Chanaanits, | Chanaanites, | 1 |
| 16.1 | having | but having | 1 |
| 16.6 | its | as | 1 |
| 16.14 | Bared. | Barad. | 1 |
| 16.16 | fourscore | four score | 1 |
| 17.3 | tell | fell | 1 |
| 17.4 | father. | father | 1 |
| 17.7 | sad | seed | 1 |
| 17.11 | h sign | sign | 1 |
| 17.14 | dash | flesh | 1 |
| 17.16 | shell | shall | 1 |
| 17.22 | oil | off | 1 |
| 18.6 | Sera, | Sara, | 1 |
| 18.12 | old | old and my lord is an old man, shall I give myself to pleasure? | 1 |
| 18.13 | Sera | Sara | 1 |
| 18.18 | "Seeing | Seeing | 1 |
| 18.26 | And in | find in | 1 |
| 18.28 | Ave | five | 1 |
| 18.30 | And | find | 1 |
| 18.32 | tell | ten | 1 |
| 19.1 | ii in | in | 1 |
| 19.7 | no not | Do not | 1 |
| 19.9 | a, | a | 1 |
| 19.9 | 0 And | And | 1 |
| 19.11 | p they | they | 1 |
| 19.12 | ally | any | 1 |
| 19.15 | was- | was | 1 |
| 19.27 | Lord, U | Lord, | 1 |
| 19.31 | younger | younger: | 1 |
| 19.36 | the two | So the two | 1 |
| 19.37 | called | she called | 1 |
| 19.38 | called | she called | 1 |
| 20.1 | Cedes | Cades | 1 |
| 20.2 | Oerara | Gerara | 1 |
| 20.4 | justl | just? | 1 |
| 20.7 | thins. | thine. | 1 |
| 20.13 | I Thou | Thou | 1 |
| 20.18 | ac- count | account | 1 |
| 21.31 | both | there both | 1 |
| 22.2 | a holocaust | an holocaust | 1 |
| 22.17 | seashore: | sea shore: | 1 |
| 23.6 | principle sepulchers: | principal sepulchres: | 1 |
| 24.10 | forth | forward | 1 |
| 24.11 | Evening, | the evening, | 1 |
| 24.11 | were | are | 1 |
| 24.16 | exceedingly | exceeding | 1 |
| 24.52 | WHich | Which | 1 |
| 25.2 | to him | him | 1 |
| 25.32 | me. | me? | 1 |
| 26.7 | like | kill | 1 |
| 26.10 | hadst thou | hast thou | 1 |
| 26.24 | might, | night, | 1 |
| 27.20 | son? | son? He answered: It was the will of God, that what I sought came quickly in my way. | 1 |
| 27.27 | Lord | the Lord | 1 |
| 27.29 | they | thy | 1 |
| 27.33 | the even | that even | 1 |
| 27.38 | Esac | Esau | 1 |
| 27.44 | wrath | the wrath | 1 |
| 28.4 | Abrabam | Abraham | 1 |
| 28.22 | called | be called | 1 |
| 29.16 | Richel. | Rachel. | 1 |
| 29.19 | Lahan | Laban | 1 |
| 29.19 | thee | to thee | 1 |
| 29.24 | Zalpha. | Zelpha. | 1 |
| 29.34 | hi sname | his name | 1 |
| 30.21 | Diana. | Dina. | 1 |
| 30.23 | my | away my | 1 |
| 30.35 | name | same | 1 |
| 30.37 | robs | rods | 1 |
| 30.37 | place | plane | 1 |
| 30.41 | roughs | troughs | 1 |
| 30.42 | late ward, become | lateward, became | 1 |
| 31.6 | utmost | uttermost | 1 |
| 31.7 | changes | changed | 1 |
| 31.14 | anything | any thing | 1 |
| 31.29 | things | thing | 1 |
| 32.12 | the multitude. | multitude. | 1 |
| 32.19 | with the | the | 1 |
| 34.10 | trade,and | trade, and | 1 |
| 34.12 | dowery,, | dowry, | 1 |
| 34.15 | way | we | 1 |
| 34.15 | we be | be | 1 |
| 35.19 | that is | this is | 1 |
| 35.23 | Zebulon. | Zabulon. | 1 |
| 35.25 | Naphthali. | Nephtali. | 1 |
| 36.10 | Rahnel | Rahuel | 1 |
| 36.11 | Cenee. | Cenez. | 1 |
| 36.16 | Bone | sons | 1 |
| 36.17 | Base- math | Basemath | 1 |
| 36.32 | Beer, | Beor, | 1 |
| 37.2 | dock | flock | 1 |
| 37.2 | and of | Bala and of | 1 |
| 37.7 | end | and | 1 |
| 37.12 | docks, | flocks, | 1 |
| 37.16 | docks. | flocks. | 1 |
| 37.18 | be- fore | before | 1 |
| 37.21 | end said: | and said: | 1 |
| 37.25 | Calaad, | Galaad, | 1 |
| 37.34 | an | on | 1 |
| 37.35 | alibis | all his | 1 |
| 38.8 | add | said | 1 |
| 38.10 | be- cause | because | 1 |
| 38.23 | a,lie: | a lie: | 1 |
| 38.24 | a lie, | Juda, | 1 |
| 39.7 | h And | And | 1 |
| 39.7 | 'cast | cast | 1 |
| 39.9 | hot | not | 1 |
| 39.9 | I sin | sin | 1 |
| 39.11 | it certain | a certain | 1 |
| 39.11 | any, | any | 1 |
| 39.17 | best | hast | 1 |
| 40.7 | oountenance | countenance | 1 |
| 40.8 | Both | Doth | 1 |
| 40.8 | dreamed. g The chief butler first told his dream: I saw before me a vine, | dreamed. | 1 |
| 40.13 | shah | shalt | 1 |
| 40.15 | I of | of | 1 |
| 40.16 | bed | had | 1 |
| 40.16 | heed: | head: | 1 |
| 40.19 | hand | head | 1 |
| 40.20 | a. | a | 1 |
| 41.20 | the devoured | they devoured | 1 |
| 41.30 | scacity, | scarcity, | 1 |
| 41.36 | consumed | be consumed | 1 |
| 41.43 | govenor | governor | 1 |
| 41.45 | Eyyptian tounge, | Egyptian tongue, | 1 |
| 41.45 | Asenth | Aseneth | 1 |
| 41.47 | corm | corn | 1 |
| 41.52 | Epharaim, | Ephraim, | 1 |
| 42.21 | anguished | anguish | 1 |
| 42.25 | binking | binding | 1 |
| 42.28 | hehold | behold | 1 |
| 42.28 | thye | they | 1 |
| 42.37 | unto | into | 1 |
| 43.3 | atteststion | attestation | 1 |
| 43.7 | Bring | could we know that he would say: Bring | 1 |
| 43.8 | bou | boy | 1 |
| 43.14 | Bod | God | 1 |
| 43.17 | house.\ | house. | 1 |
| 43.27 | uou | you | 1 |
| 43.30 | becouse | because | 1 |
| 43.32 | profane:) | profane): | 1 |
| 44.4 | sendingfor | sending for | 1 |
| 44.8 | silver?\ | silver? | 1 |
| 44.11 | Them | Then | 1 |
| 44.14 | place, ) | place), | 1 |
| 44.17 | should | I should | 1 |
| 44.18 | hearer, | nearer, | 1 |
| 44.18 | ears,and | ears, and | 1 |
| 44.27 | two. | me two. | 1 |
| 44.32 | tht | thy | 1 |
| 45.2 | heard. \ | heard. | 1 |
| 45.3 | no | not | 1 |
| 45.8 | whold | whole | 1 |
| 45.10 | son's | sons' | 1 |
| 45.10 | gerds, | herds, | 1 |
| 45.11 | remaining,) | remaining), | 1 |
| 45.15 | ,peak | speak | 1 |
| 45.19 | for/ | for | 1 |
| 45.20 | house- hold | household | 1 |
| 45.22 | Ave | five | 1 |
| 45.28 | Iwill | I will | 1 |
| 46.6 | seed:" | seed: | 1 |
| 46.14 | Elo | Elon | 1 |
| 46.15 | Dins | Dina | 1 |
| 46.16 | Cad: | Gad: | 1 |
| 46.17 | Beer: | Aser: | 1 |
| 46.22 | four- teen. | fourteen. | 1 |
| 47.3 | Re | We | 1 |
| 47.7 | to | father to | 1 |
| 47.13 | op- pressed | oppressed | 1 |
| 47.15 | net | no | 1 |
| 47.16 | your | me your | 1 |
| 47.17 | end | and | 1 |
| 47.19 | thins, | thine, | 1 |
| 47.23 | people : Be- hold | people: Behold | 1 |
| 47.30 | end | and | 1 |
| 48.2 | I thy | thy | 1 |
| 48.3 | Lute, | Luza, | 1 |
| 48.7 | Ohanaan | Chanaan | 1 |
| 48.13 | bend, | hand, | 1 |
| 48.17 | Ephraims | Ephraim's | 1 |
| 48.18 | first- born, | firstborn, | 1 |
| 48.21 | Be- hold | Behold | 1 |
| 48.22 | a with | with | 1 |
| 49.6 | "be- cause | because | 1 |
| 49.11 | 0 | O | 1 |
| 49.16 | an- other | another | 1 |
| 49.18 | 0 | O | 1 |
| 49.25 | be- neath, | beneath, | 1 |
| 49.30 | to- gather | together | 1 |
| 49.32 | people." | people. | 1 |
| 50.3 | mounted | mourned | 1 |
| 50.9 | it great | a great | 1 |
| 50.11 | there- fore | therefore | 1 |
| 50.13 | held | field | 1 |
| 50.22 | Ma-nasses | Manasses | 1 |

| Exo | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 2.14 | us: wilt | us? Wilt | 1 |
| 6.10 | saying | saying: | 1 |
| 6.14 | Rubel | Ruben | 1 |
| 6.18 | EIebron, | Hebron, | 1 |
| 6.27 | Aaron | Aaron, | 1 |
| 7.17 | rods | rod | 1 |
| 8.7 | the brought | they brought | 1 |
| 8.7 | Egypt | Egypt. | 1 |
| 8.22 | lay, | day, | 1 |
| 8.24 | he houses | the houses | 1 |
| 10.2 | they | thy | 1 |
| 10.21 | they | thy | 1 |
| 10.22 | stretch | stretched | 1 |
| 14.26 | they | thy | 1 |
| 15.7 | they | thy | 1 |
| 15.8 | depth | depths | 1 |
| 16.20 | an it | and it | 1 |
| 17.5 | God | Go | 1 |
| 21.29 | an his | and his | 1 |
| 23.33 | thy make | they make | 1 |
| 23.33 | god: | gods: | 1 |
| 26.16 | on cubit | one cubit | 1 |
| 29.28 | Aarons | Aaron's | 1 |
| 29.34 | flash, | flesh, | 1 |
| 31.14 | my work | any work | 1 |
| 32.13 | you seed, | your seed, | 1 |
| 33.1 | God, | Go, | 1 |
| 35.5 | firstfuits | firstfruits | 1 |
| 36.12 | on | one | 1 |
| 39.10 | and | an | 1 |

| Lev | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 1.10 | hocks, | flocks, | 1 |
| 4.9 | hanks, | flanks, | 1 |
| 5.18 | hocks | flocks | 1 |
| 7.12 | leaves | loaves | 1 |
| 7.13 | leaves | loaves | 1 |
| 8.27 | wile | while | 1 |
| 8.32 | leaves, | loaves, | 1 |
| 11.23 | dying | flying | 1 |
| 13.51 | Axed | fixed | 1 |
| 14.3 | And | find | 1 |
| 14.12 | a. | a | 1 |
| 14.15 | left. | left | 1 |
| 14.17 | band, | hand, | 1 |
| 14.21 | hour | flour | 1 |
| 15.5 | ally | any | 1 |
| 16.27 | e and | and | 1 |
| 19.7 | ally | any | 1 |
| 20.10 | then: | them | 1 |
| 20.13 | se | as | 1 |
| 20.20 | mall | man | 1 |
| 21.8 | leaves | loaves | 1 |
| 21.10 | brethren. | brethren, | 1 |
| 23.11 | shed | sheaf | 1 |
| 23.13 | hour | flour | 1 |
| 23.16 | marrow | morrow | 1 |
| 23.17 | leaves | loaves | 1 |
| 23.18 | leaves | loaves | 1 |
| 23.18 | far | for | 1 |
| 23.20 | leaves | loaves | 1 |
| 23.24 | she | the | 1 |
| 23.32 | shell | shall | 1 |
| 24.5 | hour, | flour, | 1 |
| 24.5 | leaves | loaves | 1 |
| 25.19 | mall's | man's | 1 |
| 26.3 | rein | rain | 1 |
| 26.9 | shell | shall | 1 |
| 26.22 | held, | field, | 1 |
| 26.34 | shell | shall | 1 |
| 27.3 | sides | sicles | 1 |
| 27.6 | sides: | sicles: | 1 |
| 27.7 | aisles: | sicles: | 1 |
| 27.8 | tile | the | 2 |
| 27.9 | ally | any | 1 |
| 27.16 | sides | sicles | 1 |
| 27.25 | side | sicle | 1 |

### Douay line-break fixes, Leviticus (`LEVITICUS_DOUAY_LINE_BREAK_FIXES`)
Two eng-dra line-break artefacts of the kind fixed in Numbers, kept in their own table: Lev 14:36 and 25:30 read as drbo.org reads them.

| Lev | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 14.36 | after- wards | afterwards | 1 |
| 25.30 | can- not | cannot | 1 |

### Douay style fixes, Genesis and Exodus (`GENESIS_DOUAY_STYLE_FIXES`, `EXODUS_DOUAY_STYLE_FIXES`)
Genesis and Exodus follow drbo.org word for word, style included (spacing before punctuation, words split or joined, spelling such as favour, shew, fulfill, skillful and tomorrow, capitals). Each row is one counted whole-word fix applied after the corrections above, so every Genesis and Exodus verse equals the drbo.org pin. Leviticus keeps eng-dra style.

| Gen | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 2.17 | for | For | 1 |
| 4.14 | everyone, | every one, | 1 |
| 12.16 | menservants | men servants | 1 |
| 18.13 | indeed ? | indeed? | 1 |
| 18.14 | according | According | 1 |
| 18.32 | there ? | there? | 1 |
| 19.3 | in to | into | 1 |
| 19.8 | man : | man: | 1 |
| 19.14 | said : Arise : | said: Arise: | 1 |
| 19.17 | saying : | saying: | 1 |
| 19.17 | life : | life: | 1 |
| 19.19 | die : | die: | 1 |
| 19.33 | father : | father: | 1 |
| 19.34 | younger : | younger: | 1 |
| 20.4 | said : | said: | 1 |
| 20.5 | me : | me: | 1 |
| 22.2 | show | shew | 1 |
| 22.9 | shown | shewn | 1 |
| 23.4 | burying-place | burying place | 1 |
| 23.6 | sepulcher. | sepulchre. | 1 |
| 23.9 | buryingplace. | burying place. | 1 |
| 24.12 | show | shew | 1 |
| 24.14 | shown | shewn | 1 |
| 24.15 | he had | He had | 1 |
| 24.35 | menservants and | men servants and | 1 |
| 24.35 | womenservants, | women servants, | 1 |
| 25.29 | Pottage: | pottage: | 1 |
| 26.21 | quarreled | quarrelled | 1 |
| 30.33 | to morrow | tomorrow | 1 |
| 31.10 | diverse colors, | divers colours, | 1 |
| 31.12 | colors, | colours, | 1 |
| 31.36 | jacob | Jacob | 1 |
| 31.36 | offense | offence | 1 |
| 31.39 | show | shew | 1 |
| 31.53 | jacob | Jacob | 1 |
| 31.55 | laban | Laban | 1 |
| 32.5 | favor | favour | 1 |
| 32.20 | thy | Thy | 1 |
| 33.8 | favor | favour | 1 |
| 33.10 | favor | favour | 1 |
| 33.15 | favor, | favour, | 1 |
| 34.11 | favor | favour | 1 |
| 34.29 | and their | And their | 1 |
| 35.17 | labor | labour | 1 |
| 35.20 | sepulcher: | sepulchre: | 1 |
| 35.23 | firstborn, | first born, | 1 |
| 35.27 | Wherein | wherein | 1 |
| 36.28 | sons : | sons: | 1 |
| 37.2 | wives : | wives: | 1 |
| 37.8 | answered : | answered: | 1 |
| 37.13 | him : | him: | 1 |
| 37.20 | pit : | pit: | 1 |
| 37.20 | say : | say: | 1 |
| 37.20 | him : | him: | 1 |
| 37.31 | killed : | killed: | 1 |
| 38.5 | after | After | 1 |
| 38.18 | pledge ? | pledge? | 1 |
| 38.21 | asked | Asked | 1 |
| 38.21 | place : | place: | 1 |
| 38.23 | said : | said: | 1 |
| 38.23 | herself ; | herself; | 1 |
| 38.24 | said : | said: | 1 |
| 39.9 | wife : | wife: | 1 |
| 39.14 | me : | me: | 1 |
| 40.7 | to day | today | 1 |
| 40.10 | grapes : | grapes: | 1 |
| 41.51 | first born | firstborn | 1 |
| 43.23 | Father | father | 1 |
| 43.30 | And going | and going | 1 |
| 45.17 | saying : | saying: | 1 |
| 48.3 | said : | said: | 1 |
| 48.4 | said : | said: | 1 |
| 49.7 | Will | will | 1 |
| 49.29 | people : | people: | 1 |
| 50.15 | another : | another: | 1 |
| 50.24 | Carry | carry | 1 |

| Exo | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 1.18 | children ? | children? | 1 |
| 2.7 | babe ? | babe? | 1 |
| 2.13 | quarreling: | quarrelling: | 1 |
| 2.14 | known ? | known? | 1 |
| 5.14 | to day | today | 1 |
| 6.15 | chanaanitess: | Chanaanitess: | 1 |
| 7.9 | Shew | shew | 1 |
| 9.18 | to morrow | tomorrow | 1 |
| 10.4 | to morrow | tomorrow | 1 |
| 13.14 | to morrow, | tomorrow, | 1 |
| 16.20 | putrefied, | putrified, | 1 |
| 16.23 | To morrow | Tomorrow | 1 |
| 16.24 | putrefy, | putrify, | 1 |
| 16.25 | to day, | today, | 1 |
| 16.25 | to day | today | 1 |
| 17.9 | to morrow | tomorrow | 1 |
| 18.23 | fulfil | fulfill | 1 |
| 19.10 | to day, | today, | 1 |
| 19.10 | to morrow, | tomorrow, | 1 |
| 28.29 | judgement | judgment | 1 |
| 31.6 | skilful | skillful | 1 |
| 32.5 | To morrow | Tomorrow | 1 |
| 33.13 | show | shew | 1 |
| 33.18 | Shew | shew | 1 |
| 35.25 | skilful | skillful | 1 |
| 36.2 | skilful | skillful | 1 |
| 40.19 | fulfil | fulfill | 1 |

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

### Douay corrections, Deuteronomy (`DEUTERONOMY_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one fix, applied after the source table to one verse as a whole-word match that must occur exactly the given number of times: OCR words (Amen for Arnon, Cad for Gad or God, Are for fire, sides for sicles and others), stray footnote letters, verse-number debris, line-break splits and stray or missing punctuation.

| Deut | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.28 | td | to | 1 |
| 1.41 | l And | And | 1 |
| 1.45 | to ;your | to; your | 1 |
| 2.36 | Amen | Arnon | 1 |
| 3.5 | be- sides | besides | 1 |
| 3.8 | Amen | Arnon | 1 |
| 3.12 | Amen | Arnon | 1 |
| 3.14 | d Argob | Argob | 1 |
| 3.16 | Cad | Gad | 1 |
| 3.16 | Amen | Arnon | 1 |
| 3.21 | king- dome | kingdoms | 1 |
| 4.4 | Cad | God | 1 |
| 4.28 | shah | shall | 1 |
| 4.48 | Amen | Arnon | 1 |
| 4.49 | see | sea | 1 |
| 5.6 | of bondage | of bondage. | 1 |
| 5.25 | Are | fire | 1 |
| 7.11 | ,11 Keep | Keep | 1 |
| 8.3 | m not | not | 1 |
| 9.7 | then | thou | 1 |
| 9.10 | Are | fire | 1 |
| 9.18 | se | as | 1 |
| 9.26 | 0 | O | 1 |
| 10.1 | mood | wood | 1 |
| 10.17 | a who | who | 1 |
| 11.2 | God. | God, | 1 |
| 11.7 | greet | great | 1 |
| 11.19 | end | and | 1 |
| 11.28 | your. | your | 1 |
| 12.12 | maid- servants | maid-servants | 1 |
| 12.21 | docks | flocks | 1 |
| 14.1 | no, | nor | 1 |
| 15.18 | tree | free | 1 |
| 18.18 | m I | I | 1 |
| 19.21 | ,21Thou | Thou | 1 |
| 21.14 | Rut | But | 1 |
| 22.19 | sides | sicles | 1 |
| 22.29 | sides | sicles | 1 |
| 23.4 | hand | and | 1 |
| 23.16 | ill | in | 1 |
| 24.7 | ally | any | 1 |
| 24.19 | tabs | take | 1 |
| 26.2 | then? | them | 1 |
| 26.10 | ford | Lord | 1 |
| 26.14 | them is | them in | 1 |
| 26.17 | end | and | 1 |
| 28.22 | miser- able | miserable | 1 |
| 28.52 | end | and | 1 |
| 29.4 | al | a | 1 |
| 29.7 | sand | and | 1 |
| 29.8 | h Ruben | Ruben | 1 |
| 29.11 | , 11Your | Your | 1 |
| 31.13 | lire | live | 1 |
| 31.15 | en try | entry | 1 |
| 31.18 | gods.. | gods. | 1 |
| 31.21 | de | do | 1 |
| 32.5 | nose | not | 1 |
| 32.50 | Her | Hor | 1 |
| 33.17 | earth These | earth. These | 1 |

### Douay style fixes, Deuteronomy (`DEUTERONOMY_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
Deuteronomy follows drbo.org word for word, style included: "fulfil" to "fulfill" in 10 verses, "to morrow" to "tomorrow", "porphirion" to "porphyrion", and the space eng-dra puts before a colon in 13 verses, which drbo.org does not have. drbo.org has no space before punctuation in Deuteronomy: the fresh pages of Dec 16, 2026 match the pin byte for byte, and 1:28 reads "sky," and 13:9 "death.". With both tables every Deuteronomy verse equals the drbo.org pin.

| Deut | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 4.6 | fulfil | fulfill | 1 |
| 5.1 | fulfil | fulfill | 1 |
| 6.20 | to morrow | tomorrow | 1 |
| 8.18 | fulfil | fulfill | 1 |
| 14.17 | porphirion | porphyrion | 1 |
| 14.25 | choose : | choose: | 1 |
| 19.1 | thereof : | thereof: | 1 |
| 22.5 | apparel : | apparel: | 1 |
| 22.26 | death : | death: | 1 |
| 22.28 | judgment : | judgment: | 1 |
| 24.8 | fulfil | fulfill | 1 |
| 24.10 | pledge : | pledge: | 1 |
| 26.6 | burdens : | burdens: | 1 |
| 26.16 | fulfil | fulfill | 1 |
| 28.27 | itch : | itch: | 1 |
| 28.58 | fulfil | fulfill | 1 |
| 29.9 | fulfil | fulfill | 1 |
| 29.27 | volume : | volume: | 1 |
| 30.12 | fulfil | fulfill | 1 |
| 31.12 | fulfil | fulfill | 1 |
| 32.36 | servants : | servants: | 1 |
| 32.46 | them : | them: | 1 |
| 32.46 | fulfil | fulfill | 1 |
| 33.7 | people : | people: | 1 |
| 33.8 | contradiction : | contradiction: | 1 |

### Douay corrections, Joshua (`JOSHUA_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one fix, applied after the source table to one verse as a whole-word match that must occur exactly the given number of times: OCR words (end for and, sides for sicles, Cad for Gad and others), stray footnote letters, verse-number debris, line-break splits and stray or missing punctuation. 39 fixes in 37 verses.

| Josh | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.9 | end | and | 1 |
| 2.1 | Jericho. n | Jericho. | 1 |
| 2.13 | end | and | 1 |
| 3.14 | covenant. | covenant, | 1 |
| 4.6 | end | and | 1 |
| 4.7 | atones | stones | 1 |
| 5.6 | Luring | During | 1 |
| 5.15 | add: | said: | 1 |
| 6.20 | forth- with | forthwith | 1 |
| 6.20 | him: s | him: | 1 |
| 7.4 | thou- sand | thousand | 1 |
| 7.21 | sides | sicles | 2 |
| 8.20 | end | and | 1 |
| 8.34 | hook | book | 1 |
| 9.5 | leaves | loaves | 1 |
| 9.12 | leaves | loaves | 1 |
| 9.20 | mill | will | 1 |
| 10.24 | Drought | brought | 1 |
| 11.3 | ease | east | 1 |
| 11.19 | hot | not | 1 |
| 12.4 | herders | borders | 1 |
| 13.9 | Amen, | Arnon, | 1 |
| 13.31 | one? | one | 1 |
| 14.7 | Bears | years | 1 |
| 14.7 | me m | me | 1 |
| 15.14 | Ehac, | Enac, | 1 |
| 17.16 | iron | iron. | 1 |
| 18.18 | Been | Boen | 1 |
| 18.26 | ,26And | And | 1 |
| 20.2 | refuge, a | refuge, | 1 |
| 20.8 | Cad, | Gad, | 1 |
| 21.7 | or Cad | of Gad | 1 |
| 21.31 | ,31And | And | 1 |
| 22.11 | Cad, | Gad, | 1 |
| 22.34 | Cad | Gad | 1 |
| 23.11 | ,11This | This | 1 |
| 23.13 | be- fore | before | 1 |
| 24.29 | Null | Nun | 1 |
| 24.31 | ,31And | And | 1 |

### Douay style fixes, Joshua (`JOSHUA_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
Joshua follows drbo.org word for word, style included: "fulfil" to "fulfill", "to morrow" to "tomorrow", "to day" to "today", "show" to "shew", and the space eng-dra puts before a colon, which drbo.org does not have. 22 fixes in 21 verses. With the source table, the two restores and both tables every Joshua verse equals the drbo.org pin (658 verses), checked by `test_joshua_douay`.

| Josh | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 2.2 | said : | said: | 1 |
| 3.5 | to morrow | tomorrow | 1 |
| 4.6 | to morrow, | tomorrow, | 1 |
| 4.21 | to morrow, | tomorrow, | 1 |
| 4.24 | through : | through: | 1 |
| 7.5 | men : | men: | 1 |
| 7.13 | to morrow: | tomorrow: | 1 |
| 9.5 | show | shew | 1 |
| 11.2 | side : | side: | 1 |
| 11.6 | to morrow | tomorrow | 1 |
| 14.11 | land : | land: | 1 |
| 15.49 | Dabir : | Dabir: | 1 |
| 16.3 | Gazer :and | Gazer: and | 1 |
| 19.45 | Gethremmon : | Gethremmon: | 1 |
| 21.16 | suburbs : | suburbs: | 1 |
| 22.5 | fulfil | fulfill | 1 |
| 22.8 | them : | them: | 1 |
| 22.18 | to day, | today, | 1 |
| 22.18 | to morrow | tomorrow | 1 |
| 22.24 | To morrow | Tomorrow | 1 |
| 22.27 | to morrow | tomorrow | 1 |
| 23.16 | them : | them: | 1 |

### Douay corrections, Judges (`JUDGES_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one fix, applied after the source table to one verse as a whole-word match that must occur exactly the given number of times: OCR words ("be" for "he", Nepbtali, Zahnlonite, Thamnatlia and others), two capitalised "Shew" and the stray "I" at 7:3. 19 fixes in 19 verses.

| Judg | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.24 | Shew | shew | 1 |
| 3.19 | be | he | 1 |
| 4.10 | Nepbtali, | Nephtali, | 1 |
| 4.22 | be | he | 1 |
| 6.14 | then | thou | 1 |
| 6.32 | Joss | Joas | 1 |
| 6.34 | be | he | 1 |
| 7.3 | I Whosoever | Whosoever | 1 |
| 8.26 | went | wont | 1 |
| 12.11 | Zahnlonite: | Zabulonite: | 1 |
| 12.12 | ZahnIon. | Zabulon. | 1 |
| 13.8 | mail | man | 1 |
| 14.1 | Thamnatlia, | Thamnatha, | 1 |
| 15.15 | be | he | 1 |
| 15.18 | Arid | And | 1 |
| 16.2 | beard | heard | 1 |
| 16.9 | Jay. | lay. | 1 |
| 16.13 | Shew | shew | 1 |
| 16.18 | be | he | 1 |

### Douay style fixes, Judges (`JUDGES_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
Judges follows drbo.org word for word, style included: "to morrow" to "tomorrow", "to day" to "today" and "fulfil" to "fulfill". 6 fixes in 5 verses. With the source table, the 6:10 restore and both tables every Judges verse equals the drbo.org pin (618 verses), checked by `test_judges_pack`.

| Judg | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 6.31 | to morrow | tomorrow | 1 |
| 13.14 | fulfil | fulfill | 1 |
| 19.6 | to day, | today, | 1 |
| 19.9 | to day | today | 1 |
| 19.9 | to morrow | tomorrow | 1 |
| 20.28 | to morrow | tomorrow | 1 |

### Douay style fix, Ruth (`RUTH_DOUAY_FIXES`, eng-dra → drbo.org)
Ruth has the same verse numbers in eng-dra and drbo.org. One verse differs: eng-dra 2:19 reads "to day" where drbo.org reads "today". It is one counted whole-word fix. With it every Ruth verse equals the drbo.org pin (85 verses), checked by `test_ruth_pack`.

| Ruth | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 2.19 | to day | today | 1 |

### Douay corrections, 1 Kings (`FIRST_KINGS_DOUAY_FIXES`, eng-dra → drbo.org)
Each fix is keyed to one verse and must match whole-word the counted number of times. 23 fixes in 21 verses: OCR errors, stray letters and two lines that drbo.org prints with other punctuation. "To morrow" at the start of a sentence sits here because the style table matches lower case only (as Joshua 22:24 does).

| 1Sam | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 2.28 | sitar, | altar, | 1 |
| 3.14 | Hell, | Heli, | 1 |
| 3.15 | Hell. | Heli. | 1 |
| 5.9 | band | hand | 1 |
| 8.20 | tight | fight | 1 |
| 9.1 | I there | there | 1 |
| 9.16 | To morrow | Tomorrow | 1 |
| 10.8 | O till | till | 1 |
| 11.15 | exceedingly | exceedingly. | 1 |
| 14.12 | I srael. | Israel. | 1 |
| 15.2 | I how | how | 1 |
| 15.29 | riot | not | 1 |
| 15.29 | mail | man | 1 |
| 16.1 | Samuel. | Samuel: | 1 |
| 16.1 | It long | long | 1 |
| 17.28 | earnest | camest | 1 |
| 18.3 | be | he | 1 |
| 18.6 | be | he | 1 |
| 19.22 | axe | are | 1 |
| 20.18 | To morrow | Tomorrow | 1 |
| 25.39 | The n | Then | 1 |
| 27.1 | gone | one | 1 |
| 28.5 | Plilistines, | Philistines, | 1 |

### Douay style fixes, 1 Kings (`FIRST_KINGS_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
1 Kings follows drbo.org word for word, style included: "to morrow" to "tomorrow", "to day" to "today", "fulfil" to "fulfill" and "skilful" to "skillful". 20 fixes in 19 verses. With both tables every 1 Kings verse equals the drbo.org pin (811 verses), checked by `test_1kings_pack`.

| 1Sam | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.23 | fulfil | fulfill | 1 |
| 2.16 | to day | today | 1 |
| 4.3 | to day | today | 1 |
| 9.12 | came to day | came today | 1 |
| 9.12 | people to day | people today | 1 |
| 9.13 | to day | today | 1 |
| 9.19 | to day, | today, | 1 |
| 12.17 | to day? | today? | 1 |
| 14.38 | to day. | today. | 1 |
| 14.41 | to day. | today. | 1 |
| 16.16 | skilful | skillful | 1 |
| 16.18 | skilful | skillful | 1 |
| 19.11 | to morrow | tomorrow | 1 |
| 20.5 | to morrow | tomorrow | 1 |
| 20.12 | to morrow | tomorrow | 1 |
| 20.27 | to day? | today? | 1 |
| 22.15 | to day | today | 1 |
| 25.33 | to day, | today, | 1 |
| 27.10 | to day? | today? | 1 |
| 28.19 | to morrow | tomorrow | 1 |

### Douay corrections, 2 Kings (`SECOND_KINGS_DOUAY_FIXES`, eng-dra → drbo.org)
Each fix is keyed to one verse and must match whole-word the counted number of times. 25 fixes in 24 verses: OCR errors, stray letters and two lines that drbo.org prints with other punctuation. "To morrow" at the start of a sentence sits here because the style table matches lower case only (as Joshua 22:24 does).

| 2Sam | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 2.12 | Gabaon | Gabaon. | 1 |
| 3.21 | bad | had | 1 |
| 4.4 | bad | had | 1 |
| 4.7 | be | he | 1 |
| 5.12 | bad | had | 1 |
| 7.8 | a I | I | 1 |
| 12.11 | I and | and | 1 |
| 12.24 | I and | and | 1 |
| 14.10 | be | he | 1 |
| 14.20 | ail | an | 1 |
| 15.8 | avow, | a vow, | 1 |
| 16.3 | To day | Today | 1 |
| 17.24 | be | he | 1 |
| 18.9 | met he | met the | 1 |
| 18.9 | and he | and the | 1 |
| 18.12 | hearing he | hearing the | 1 |
| 18.16 | he | the | 1 |
| 18.17 | stories | stones | 1 |
| 18.18 | by is | by his | 1 |
| 18.31 | bad | had | 1 |
| 22.5 | sur rounded | surrounded | 1 |
| 23.23 | riot | not | 1 |
| 24.16 | thrashingfloor | threshingfloor | 1 |
| 24.18 | thrashingfloor | threshingfloor | 1 |
| 24.21 | thrashingfloor | threshingfloor | 1 |

### Douay style fixes, 2 Kings (`SECOND_KINGS_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
2 Kings follows drbo.org word for word, style included: "to morrow" to "tomorrow", "to day" to "today", "fulfil" to "fulfill" and "skilful" to "skillful". 4 fixes in 3 verses. With both tables every 2 Kings verse equals the drbo.org pin (695 verses), checked by `test_2kings_pack`.

| 2Sam | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 6.20 | to day, | today, | 1 |
| 11.12 | to day, | today, | 1 |
| 11.12 | to morrow | tomorrow | 1 |
| 15.20 | to day | today | 1 |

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
- **Leviticus:** extracted from the same pinned Vulgate and Douay files (`LEV 3 Leviticus`). Latin and Douay verses align one to one (858 each), so there is no remap table. Both pinned files end chapter 26 at verse 45: the text of Lev 26:46 ("Hæc sunt judicia atque præcepta et leges …") is merged into Lev 26:45, so the pack has no Lev.26.46. Every Leviticus token carries a reviewed gloss; no `stub:*` gloss ships and none awaits a ruling. Scriba's final file (`leviticus_scriba_final.json`, 2,133 rows on 4,662 tokens, copied unchanged) applies per token by `c.v#n` and already folds in Sofer's two Hebrew checks; each row has a `status`, and the build accepts only `final`, so a row that still awaits a ruling stops the build instead of shipping; each row is checked against the token's form and against the gloss the token had before (a stub, or the shipped gloss it replaces). Where `leviticus_lev_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships, but only when the row adds no note of its own; a row whose key is already a Genesis or Exodus id with other text ships under `<key>_lev`, so Genesis and Exodus entries never change. That rule also covers Hebrew-check rows: the one Hebrew-check row whose wording matches a Genesis id, `curated:sanguine` ("blood"), ships on that Genesis id, so its token carries the Genesis source label rather than the Leviticus Hebrew-check one. A row with no note gets "Gloss ≠ verse translation." Tokens without a row reuse the one form-wide gloss Genesis and Exodus ship. All 2,133 rows are `final`. The wording of the ne rows (`ne_purpose_lev`, `ne_command_lev`, `ne_jussive_lev`, `ne_indirect_lev`, `ne_caution_lev` and the verbs they govern) is Scriba's, under James Kelly's Dec 14, 2026, 6:59 PM ET ruling, relayed by Mahomes, that the hard Latin calls are hers. The 30 tokens of lepra on people (nine `curated:lepra_people_*` rows plus one related row with no noun) ship Scriba's final wording, which follows James Kelly's Dec 14, 2026 ruling (given in Mahomes's chat between 9:28 and 9:35 AM ET and relayed by Mahomes): plain "leprosy", "of leprosy", "leprous", "of the leprous person" and "afflicted"; garments keep "mildew", houses keep "mold" and Lev 14:55 keeps "mildew or mold". The build checks the primary and note of every lepra-on-people row and rejects blank or edge-spaced text, markup, an agent name or process wording, a URL, a control character, a bidi or other format (Cf) character, any space other than a plain one (no-break, line, paragraph and other Unicode spaces), a private-use, unassigned or surrogate character, and the wordings "(tsara'at)" (also with a curly apostrophe or inner spaces), "person with leprosy" (also with extra or varied spaces, or "the") and "skin disease". Each book's pack version is declared in `BOOK_VERSIONS`; The catalog version must equal the highest book version.
- **Numbers:** extracted from the same pinned Vulgate and Douay files (`NUM 4 Numbers`); 36 chapters, 1,288 verses, 19,410 tokens. Pipeline corrections, applied by the build and never by editing the pinned files: the Latin of Num 35:1 reads "in campes tribus Moab" in `lat-clementine.usfx.xml`; the build reads it as "in campestribus Moab" (one word, so the verse has one token fewer), and the Douay chapter 7 remap above puts each English verse under its Vulgate number, takes 7:13 from drbo.org, fixes "hour" to "flour" at 7:49, fixes 59 more OCR word and stray-punctuation errors verse by verse against drbo.org (table above, 60 fixes), and fixes "sides" to "sicles" at 3:47 and in 23 verses of chapter 7 (37 occurrences in 24 verses; https://www.drbo.org/chapter/04003.htm and https://www.drbo.org/chapter/04007.htm read "sicles" at each one). A raw count of the pinned eng-dra file finds 28 verses with 42 occurrences of "sides": 8:4, 22:27 and 33:55 are the real word, and eng-dra 7:16 (2 occurrences) is replaced by the curated 7:13, which already reads "sicles"; the other 24 verses with 37 occurrences are the fixes above. For the three real ones, https://www.drbo.org/chapter/04008.htm, https://www.drbo.org/chapter/04022.htm and https://www.drbo.org/chapter/04033.htm read "sides" there too, so they ship as pinned. Every Numbers token carries a reviewed gloss; no `stub:*` gloss ships. Scriba's final file (`numbers_scriba_final.json`, sha256 562b349de3d3bff60e861abcc34d7967f093d8ba097519b7b3ae34c58e5fb932, 4,879 rows on 19,411 tokens, all `final`, copied unchanged) applies per token by `c.v#n`; the build accepts only `final`. That file still splits Num 35:1 into `campes` and `tribus`, so the build applies her `numbers_campestribus_patch.json` (copied from hers except for its `status` and `effect` text, which were edited to describe how the build applies the patch and so differ from her copy; the build reads only `removeTokenRefs`, `reindex` and `addTokenToExistingRow`, which are identical to hers) in memory: those two rows drop, later 35:1 refs move down by one and `campestribus` joins her "plains" row, giving 4,877 rows on 19,410 tokens. A file that already carries the patch has 4,877 rows, so the build stops at the row-count pin (`NUMBERS_SCRIBA_ROWS`) until that constant is changed together with the patch. Where `numbers_num_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships, but only when the row adds no note of its own and the older id is not a Hebrew-check gloss from Exodus or Leviticus (those notes are tied to their verse's Hebrew; the reuse map offers 16 such ids, carried by 404 Numbers tokens, and 4 more Scriba keys, carried by 5 tokens, are themselves Exodus or Leviticus Hebrew-check ids, so 20 ids and 409 tokens ship under ids of their own), nor an Exodus per-verse amendment id (`curated:exo_*_mN`): the reuse map points `curated:aquae_waters` at `curated:exo_aquae_m10a`, the build refuses that, and the row ships as its own entry; a row whose key is already an earlier id with other text ships under `<key>_num`, so Genesis, Exodus and Leviticus entries never change. Hebrew-check rows cite `curated Biblical Latin (Numbers); Hebrew check`; other rows cite `curated Biblical Latin (Numbers); reviewed`. Lepra on a person (5:2, 12:10, 12:12) ships "leprous person" and "leprosy"; the Scriba file row for 5:2 reads "leprous (one)", and the `NUMBERS_GLOSS_FIXES` override in the build applies the Latin review of Dec 14, 2026, 10:32 PM ET (see Decisions below) to `curated:leprosum`, an id only Numbers uses, so the file stays unchanged. That decision is separate from the Leviticus lepra ruling, and the row is not in a lepra people group. Since the Douay restore every book and the catalog ship at 0.1.24-poc.
- **Deuteronomy:** extracted from the same pinned Vulgate and Douay files (`DEU 5 Deuteronomy`); 34 chapters, 959 verses, 18,560 tokens, 4,466 distinct forms. The book code is `Deut` (OSIS). The Douay text comes from the source table, restores and fixes above. Every Deuteronomy token carries a reviewed gloss; no `stub:*` gloss ships. Scriba's final file (`deuteronomy_scriba_final.json`, sha256 862731a840dee604bc2f0a05f6292ddf244378c52227961e50f1efb18bd4357a, 4,789 rows on 18,560 tokens, all `final`, copied unchanged and pinned in the build as `DEUTERONOMY_SCRIBA_SHA256` and `DEUTERONOMY_SCRIBA_ROWS`) applies per token by `c.v#n`; the build accepts only `final`. Where `deuteronomy_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships under the Numbers rules: only when the row adds no note of its own and the older id is neither verse-bound nor an Exodus per-verse amendment. Verse-bound sources are the Exodus, Leviticus, Numbers and Deuteronomy Hebrew checks (`VERSE_BOUND_SOURCES`). A row whose key is already an earlier id with other text ships under `<key>_deut` (7 ids), so earlier entries never change. Hebrew-check rows cite `curated Biblical Latin (Deuteronomy); Hebrew check` (87 entries); other new rows cite `curated Biblical Latin (Deuteronomy); reviewed` (2,316 entries). 14,520 tokens ship an id that earlier books already ship and 4,040 tokens ship a new Deuteronomy id. Lepra on people reads "leprosy" (17:8, twice) and "of leprosy" (24:8). Deuteronomy ships at 0.1.25-poc; the other books stay at 0.1.24-poc.
- **Joshua:** extracted from the same pinned Vulgate and Douay files (`JOS 6 Joshua`); 24 chapters, 658 verses, 12,259 tokens, 3,148 distinct forms. The book code is `Josh` (OSIS). The Douay text comes from the source table, the 2:10 and 18:21 restores and the 61 counted fixes above (39 in `JOSHUA_DOUAY_FIXES`, 22 in `JOSHUA_DOUAY_STYLE_FIXES`); every Joshua verse equals the drbo.org pin. Every Joshua token carries a reviewed gloss; no `stub:*` gloss ships. Scriba's final file (`joshua_scriba_final.json`, sha256 207ffc25d82ea9995a62d6057757ea9d60e2d8913dde6c052cd4da716312fc42, 3,427 rows on 12,259 tokens, all `final`, copied unchanged and pinned in the build as `JOSHUA_SCRIBA_SHA256` and `JOSHUA_SCRIBA_ROWS`) applies per token by `c.v#n`; the build accepts only `final`. Where `joshua_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships under the Numbers rules, and the Deuteronomy Hebrew check is verse-bound. A row whose key is already an earlier id with other text ships under `<key>_josh`. Joshua ships at 0.1.26-poc, and the catalog at 0.1.26-poc.
- **Judges:** extracted from the same pinned Vulgate and Douay files (`JDG 7 Judges`); 21 chapters, 618 verses, 12,696 tokens, 3,595 distinct forms. The book code is `Judg` (OSIS). The Douay text comes from the source table, the 6:10 restore and the 25 counted fixes above (19 in `JUDGES_DOUAY_FIXES`, 6 in `JUDGES_DOUAY_STYLE_FIXES`); every Judges verse equals the drbo.org pin. Every Judges token carries a reviewed gloss; no `stub:*` gloss ships. Scriba's final file (`judges_scriba_final.json`, sha256 be6c14c3579e8d6d64cdb1c0450c67af25c554b10888a2ee7a2562b0d16f18ef, 3,890 rows on 12,696 tokens, all `final`, copied unchanged and pinned in the build as `JUDGES_SCRIBA_SHA256` and `JUDGES_SCRIBA_ROWS`) applies per token by `c.v#n`; the build accepts only `final`. Where `judges_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships under the Numbers rules. A row whose key is already an earlier id with other text ships under `<key>_judg`. 2,031 Scriba rows ship on earlier ids; 1,859 new gloss entries. Judges ships at 0.1.27-poc, and the catalog at 0.1.27-poc.
- **Ruth:** extracted from the same pinned Vulgate and Douay files (`RUT 8 Ruth`); 4 chapters, 85 verses, 1,792 tokens, 823 distinct forms. The book code is `Ruth` (OSIS). The Douay text is eng-dra with the one counted fix above (`RUTH_DOUAY_FIXES`); every Ruth verse equals the drbo.org pin. Every Ruth token carries a reviewed gloss; no `stub:*` gloss ships. Scriba's final file (`ruth_scriba_final.json`, sha256 1205dbd9b3ac48fc986e3a2bbe9f97579a35401743aa7eb7ffaef7066510d53f, 950 rows on 1,792 tokens, all `final`, copied unchanged and pinned in the build as `RUTH_SCRIBA_SHA256` and `RUTH_SCRIBA_ROWS`) applies per token by `c.v#n`; the build accepts only `final`. Where `ruth_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships under the Numbers rules, except the seven parse-fix keys (`RUTH_OWN_IDS`), which keep their own Ruth ids. A row whose key is already an earlier id with other text ships under `<key>_rut`. 422 Scriba rows ship on earlier ids; 528 new gloss entries. Ruth ships at 0.1.28-poc, and the catalog at 0.1.28-poc.
- **1 Kings:** extracted from the same pinned Vulgate and Douay files (`1SA 9 1kings`); 31 chapters, 811 verses, 18,395 tokens, 3,996 distinct forms. The book code is `1Sam` (OSIS). The Douay text is eng-dra with the 43 counted fixes above (23 in `FIRST_KINGS_DOUAY_FIXES`, 20 in `FIRST_KINGS_DOUAY_STYLE_FIXES`); every 1 Kings verse equals the drbo.org pin. Every 1 Kings token carries a reviewed gloss; no `stub:*` gloss ships. Scriba's final file (`1kings_scriba_final.json`, sha256 4312863dbdd640be94ab82c943192ad82960157a6206885e7457b7c3dde2f301, 4,444 rows on 18,395 tokens, all `final`, copied unchanged and pinned in the build as `FIRST_KINGS_SCRIBA_SHA256` and `FIRST_KINGS_SCRIBA_ROWS`) applies per token by `c.v#n`; the build accepts only `final`. Where `1kings_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships under the Numbers rules. A row whose key is already an earlier id with other text ships under `<key>_1sam`. 1,922 Scriba rows ship on earlier ids; 2,522 new gloss entries. 1 Kings ships at 0.1.29-poc, and the catalog at 0.1.29-poc.
- **2 Kings:** extracted from the same pinned Vulgate and Douay files (`2SA 10 2Kings`); 24 chapters, 695 verses, 14,723 tokens, 3,566 distinct forms. The book code is `2Sam` (OSIS). The Douay text comes from the source table, the 5:10 restore, the 13:39 join and the 29 counted fixes above (25 in `SECOND_KINGS_DOUAY_FIXES`, 4 in `SECOND_KINGS_DOUAY_STYLE_FIXES`); every 2 Kings verse but the joined 13:39 equals the drbo.org pin. The scribe row's key `curated:scriba_2sam` ships as `curated:scribe_2sam` (`SECOND_KINGS_IDS`), so no id names an agent; its Latin lemma stays in the definition. Every 2 Kings token carries a reviewed gloss; no `stub:*` gloss ships. Scriba's final file (`2kings_scriba_final.json`, sha256 dbe1e290e1a50ad918ec86a3796c51130dac57ff64bfc91dd84bb23f191cca05, 3,704 rows on 14,723 tokens, all `final`, copied unchanged and pinned in the build as `SECOND_KINGS_SCRIBA_SHA256` and `SECOND_KINGS_SCRIBA_ROWS`) applies per token by `c.v#n`; the build accepts only `final`. Where `2kings_key_reuse_map.csv` marks a row's wording as the same as an older id, the older id ships under the Numbers rules. A row whose key is already an earlier id with other text ships under `<key>_2sam`. 1,665 Scriba rows ship on earlier ids; 2,039 new gloss entries. 2 Kings ships at 0.1.30-poc, and the catalog at 0.1.30-poc.

### drbo.org pin
`vendor/drbo/drbo_douay.json` (sha256 f88268177609bf97d00a30df29bfc151ecb2e141e7f9bb6678711db4643154fb, pinned in the build as `DRBO_DOUAY_SHA256`) holds the Douay-Rheims verse text of Genesis, Exodus, Leviticus, Numbers and Deuteronomy as the drbo.org chapter pages read on Dec 15, 2026, and of Joshua, Judges, Ruth, 1 Kings and 2 Kings as the pages read on Dec 16, 2026, with chapter notes dropped. The pages added before 2 Kings are unchanged. `tools/pipeline/extract_drbo_douay.py PAGES_DIR OUT_JSON` rebuilds it from saved pages; the raw pages are not committed. Their sha256:

### Douay OCR fixes, Ephesians through Philemon

Ephesians: 7 verses with OCR fixes, 0 shifts, 0 restores (155/155 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.3 | Blessed by | Blessed be | 1 |
| 1.12 | hoped Christ | hoped in Christ | 1 |
| 4.14 | to deceive | to deceive. | 1 |
| 4.19 | unto the working of all uncleanness, unto the working of all uncleanness, | unto the working of all uncleanness, | 1 |
| 4.25 | speak ;ye | speak ye | 1 |
| 5.27 | any; such | any such | 1 |
| 6.12 | and power | and powers | 1 |

Philippians: 5 verses with OCR fixes, 0 shifts, 0 restores (104/104 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.20 | wither | whether | 1 |
| 1.22 | that is to me | this is to me | 1 |
| 2.2 | Fulfil | Fulfill | 1 |
| 2.30 | fulfil | fulfill | 1 |
| 3.12 | I has | I had | 1 |

Colossians: 4 verses with OCR fixes, 0 shifts, 0 restores (95/95 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.19 | fullness | fulness | 1 |
| 1.25 | fulfil | fulfill | 1 |
| 4.17 | fulfil | fulfill | 1 |
| 4.18 | Amen | Amen. | 1 |

1 Thessalonians: 1 verses with OCR fixes, 6 shifts, 4 restores, 1 joined verse (`4.12` joined with `4.11`) (88/88 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.14 | coutrymen | countrymen | 1 |

2 Thessalonians: 1 verses with OCR fixes, 6 shifts, 0 restores, 1 joined verse (`2.11` joined with `2.10`) (46/46 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.16 | hathloved | hath loved | 1 |

1 Timothy: 1 verses with OCR fixes, 0 shifts, 0 restores (113/113 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.1 | Savior | Saviour | 1 |

2 Timothy: 2 verses with OCR fixes, 0 shifts, 0 restores (83/83 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 4.5 | fulfil | fulfill | 1 |
| 4.21 | winter Eubulus | winter. Eubulus | 1 |

Titus: 7 verses with OCR fixes, 0 shifts, 0 restores (46/46 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.3 | Savior | Saviour | 1 |
| 1.4 | Savior | Saviour | 1 |
| 2.10 | Savior | Saviour | 1 |
| 2.11 | Savior | Saviour | 1 |
| 2.13 | Savior | Saviour | 1 |
| 3.4 | Savior | Saviour | 1 |
| 3.6 | Savior | Saviour | 1 |

Philemon: 0 verses with OCR fixes, 0 shifts, 0 restores (25/25 exact parity with `drbo.org`).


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
| https://www.drbo.org/chapter/05001.htm | 53d8e50357051eb3588ea350fd7a5e4275de407e987337341e961ebf7c5cd210 |
| https://www.drbo.org/chapter/05002.htm | c6861041e58decb33404c61a8e5ba6fea2d43579b006f6c1178b594def847c21 |
| https://www.drbo.org/chapter/05003.htm | 5d1666060195ec2ce805359b62988f85829dca4691e5d594d4c3d99d7e8c1f7b |
| https://www.drbo.org/chapter/05004.htm | 8ac40105007532c56148bfc3f47c8286c5d8f4bdffb018f5f0fcd0e17b1f7458 |
| https://www.drbo.org/chapter/05005.htm | d144142bdbc49871b5a57bbece13e696b5399d4a1ea489262d07ab9241175954 |
| https://www.drbo.org/chapter/05006.htm | 91a09510a07c88a01f2883ef386fd770cca715982bc11a6cb23f1cb4d15a5400 |
| https://www.drbo.org/chapter/05007.htm | 87bbd0de2a03847a30a87817daf080d773cdcec96c025311ceeecc999a007627 |
| https://www.drbo.org/chapter/05008.htm | 6388d25e7af629903b8a8182de0131b408a8fcac0a5008829903b55ba7d73c9c |
| https://www.drbo.org/chapter/05009.htm | ca054eb18f1875c3ed8099ecd39a3cbf78fb7483e2006e22ba62243d92282575 |
| https://www.drbo.org/chapter/05010.htm | e0bd1331f9e3f15756d664e1a1c045554e8201e92b1199702b40082604297dbd |
| https://www.drbo.org/chapter/05011.htm | 789e1aff92a7379d03f737d0ab73351f156d216ca942f56fe8030473e877a359 |
| https://www.drbo.org/chapter/05012.htm | 7ca6ac01bd86b596d6f39773cd52ae8b18b19b092bc6332eb69e5a64c8a1a2b5 |
| https://www.drbo.org/chapter/05013.htm | 8a5c77a0d5d4e2267d69d282464a85fb1e53de87896813fd19f8f0b0aed08683 |
| https://www.drbo.org/chapter/05014.htm | b68d45cedaaa864527f1541837b08890bdbc0d9d0c41f4285ef5a75872e3610d |
| https://www.drbo.org/chapter/05015.htm | a840821dc89079bb2c6acb789338350466db0ba2f1e648e621b6eddd1b35ac6b |
| https://www.drbo.org/chapter/05016.htm | 4a40d93b3580b356223561364152bf33713e5d17729cfe2045e4747b2a620d0e |
| https://www.drbo.org/chapter/05017.htm | 9bc2ee6bc18ad156ca819a8ea91f84468089d7452a243391e07112bd551bbb25 |
| https://www.drbo.org/chapter/05018.htm | 4867c035de5435640feba4576d541637de83b46c16f87a0065a960f2c0efd87f |
| https://www.drbo.org/chapter/05019.htm | 91e7d43180901f40e0684b602940db288a3a9dfd4f495c5624f872ccff427f1b |
| https://www.drbo.org/chapter/05020.htm | 138406892f4b7fde7c806e780fbe2f9662efce268fefb1032c950935b2ba7789 |
| https://www.drbo.org/chapter/05021.htm | 89cfcb1d0cd49f06b0193cfaa7db1ffcb900f803c46de5489b4d43fdebacbaca |
| https://www.drbo.org/chapter/05022.htm | 46f585658879e3597732701d1be5cf1565c011dee7fbe02e634bd61dcfa1df90 |
| https://www.drbo.org/chapter/05023.htm | 0e455827ad60dd632d8a3d196b85a03e90a86387269461c5ecc2d872191ef0dc |
| https://www.drbo.org/chapter/05024.htm | 9113386aea397ab252d148debca7c31ed36ad99e8f410b82fd40e759a877d04c |
| https://www.drbo.org/chapter/05025.htm | 3cc7332c377a4e9004f17ebd83ee19a7869e09f4f7ac24fe929f7da25c2e9cf3 |
| https://www.drbo.org/chapter/05026.htm | 8d36bfa073976c1afeaa68e7b16ed155f5ae6697ec760a379203d9887f26b9ee |
| https://www.drbo.org/chapter/05027.htm | c9fce8c25db2c1ea00df3df3fbe85a51bf9ab75305b1e8cc4308e34bf0035156 |
| https://www.drbo.org/chapter/05028.htm | aace6c57fd33f962f36c76f0e859a85954d203d29bae6a3f203ce54624fe9a66 |
| https://www.drbo.org/chapter/05029.htm | e09a2fd9bfb75a4d1be77443551f1515b8e2203c23fc0701033f9109a413a731 |
| https://www.drbo.org/chapter/05030.htm | 9f68c031412bffccd9b9a8a516dacf62f666e09f030912080421bf6c90b65bc1 |
| https://www.drbo.org/chapter/05031.htm | 2cb86e510e3eec32e3ee45561f8fa4223fcebb5396d48373846d629fa49f3932 |
| https://www.drbo.org/chapter/05032.htm | a56f391362c0a386f645840ce5fe31eee849d9b5df925e7641e483ef5fbd168f |
| https://www.drbo.org/chapter/05033.htm | a64b8a7a54f4bd9a3957418960d169c0bcef6656681911314fc069d7365b3459 |
| https://www.drbo.org/chapter/05034.htm | 47b6643739ca7ed0f796b85fc2f79b31dc7ffabdbeee3e03bce42498b8822e27 |
| https://www.drbo.org/chapter/06001.htm | 6c050f0dd46ffa4328478a8ba6a4ce3313c2ba4bd7219e60a5f5f87ca69d31fc |
| https://www.drbo.org/chapter/06002.htm | 687048ac7c780c03b812d45532e22116ba66d77c0731ed4cdee552b5ba9d5463 |
| https://www.drbo.org/chapter/06003.htm | e9c7f38802d4912d83f3aeb40071fa3f7edeef31675aeb80d7590bdbf42a73cd |
| https://www.drbo.org/chapter/06004.htm | 8f19ea5057e211643447eb764ac0c4d68ed2e87576863d6887bd2bd8938d8899 |
| https://www.drbo.org/chapter/06005.htm | 18486153790ca12f26c8fea899e061e8e2f30c8ff436dd805e0d8f69b0489286 |
| https://www.drbo.org/chapter/06006.htm | 9f485c0a23e96aed80323341eabfb0f2691b11fe9ad7646b7f3b0e20de1e626b |
| https://www.drbo.org/chapter/06007.htm | 600de326aae9c81f1734cf2f9286a5a9167e07ed83dcd9a4b9e5225533f92597 |
| https://www.drbo.org/chapter/06008.htm | 986d5f247a5f8c89aa35a279245ae359dd35f3e945d797a3321ecf24fcae1308 |
| https://www.drbo.org/chapter/06009.htm | a70d037fd5cddf75852c8d86436b07caf23774b6ab6414ff6eacf08e7ab35ca5 |
| https://www.drbo.org/chapter/06010.htm | dbac5455f5021cec883364ad3f1e3b10fd6f129157f685620f5fb3e162d0ddc9 |
| https://www.drbo.org/chapter/06011.htm | e7bbaf8224324164882a4c01981f84d8b06f5b5b8724a8f218721d011313eee7 |
| https://www.drbo.org/chapter/06012.htm | c3d42dec95877ae3c536bd7bc194f7b1bc01b6da0288e4ebc926f789546966c0 |
| https://www.drbo.org/chapter/06013.htm | 1a2de942da85d664732f0067b700ed8aaffad9a8e64c464cad3be656d0efa713 |
| https://www.drbo.org/chapter/06014.htm | 7ba22be0c8ddc817b70cb0281b136a23d01f73859110116669bb2b5ca138bfb4 |
| https://www.drbo.org/chapter/06015.htm | 8a37d4f5cd1bdc5c53e120b85460743d811578d773d30f5d05e9b129dbbdab48 |
| https://www.drbo.org/chapter/06016.htm | 658e2f6981242fc60857358683075f397b5578c9a34969f97255abc366de0c1d |
| https://www.drbo.org/chapter/06017.htm | 8bd050f8e1c708aaebdd9d7361ecec3aa138dc9ee8e80fd5142f14163cd27450 |
| https://www.drbo.org/chapter/06018.htm | 3ba3ae5dc638978dc35985540b26c7da5f00cddad660441d260a1c53200c40ac |
| https://www.drbo.org/chapter/06019.htm | 33e00c9cabf796638a2e8ebc39a04038d210b7cc5042ced05896a6c190b01881 |
| https://www.drbo.org/chapter/06020.htm | 94c88fadd77aa91e8e92a93cea937002aee85ec51a9342978e6ac493f2aa82b4 |
| https://www.drbo.org/chapter/06021.htm | 334e5beb4725273965878b85d2b2b0f57a45fa9da73b727fbcfb224ca0b6f002 |
| https://www.drbo.org/chapter/06022.htm | 92f29f83ef7814a2c8e1e829a6b6fb384e79c3525c05c1a0742e1e9f59f5d1d8 |
| https://www.drbo.org/chapter/06023.htm | 9e4d633576a5a35bc2995b438e3b912ed48ea02dfce9e1b7448828814249b83f |
| https://www.drbo.org/chapter/06024.htm | 4909fb5c290685e84bcab7820408e0bc1f4e335b86cbf51a7d6893f3952a7204 |
| https://www.drbo.org/chapter/07001.htm | 3f450ff1199915a583aab4001014b705b52501d6a7b2c597e678caa7f652c621 |
| https://www.drbo.org/chapter/07002.htm | 3edae79ed4bcdd95fb4387d4c819eb7f313d5ea16ead4bdd6fa8253a5b376bec |
| https://www.drbo.org/chapter/07003.htm | 43c61e2a0e079ae438917abe24eecc7b14e4ecea3a3c5fa335baba0200c9a453 |
| https://www.drbo.org/chapter/07004.htm | d9c8f2ef0be1f577168758c726758413af1422fc8b686b9721e6c4a9ed49f61b |
| https://www.drbo.org/chapter/07005.htm | 4a3c704d6d477d23db8d29138e74e3a6b007784f6ce5b271c406e78d524cc25a |
| https://www.drbo.org/chapter/07006.htm | 6d82c21c43019b6aa59cc2619feeb20f5c8a40ddb87d4f85610491c1971d740b |
| https://www.drbo.org/chapter/07007.htm | 40303b93319e4c42d8cf811d1583867bc3f520a0bcbfc7c299ac83977f366b94 |
| https://www.drbo.org/chapter/07008.htm | 54505ad5ce1dd4245e87c927c67244ed989a02db7ba6e4dfd7533add996183a6 |
| https://www.drbo.org/chapter/07009.htm | 575ac2a5dbf22da02c58de42ca5f427628a0a6bc6f3f3a6e38ce3a6aa8a150c7 |
| https://www.drbo.org/chapter/07010.htm | 96955f1fdbb118b3e5ce29e63ddc563787ab09f934cbbcca1528f2322a850cef |
| https://www.drbo.org/chapter/07011.htm | 76abed84610afc0009031b53387205e0ca4f0a92bbd7c4d18495f077da5ad88b |
| https://www.drbo.org/chapter/07012.htm | c02cf96c27e246c73732a308ef02cae6b2c7338f9cfbfd0af9d0a9d1d4021887 |
| https://www.drbo.org/chapter/07013.htm | f1c1373a5f78b59e1abe9302d21a03994f0501d4ef371df2575150ecaaf94c56 |
| https://www.drbo.org/chapter/07014.htm | c39820b32b3aa8ed5498a7f5ba2a71935f0f26aaf3aec4aca516b19a023d1c63 |
| https://www.drbo.org/chapter/07015.htm | 2df0a3dcbf8b33e5f22a58a75b619ee200c0d485bebeeadd5659dae9b0562c54 |
| https://www.drbo.org/chapter/07016.htm | a2336c6727db952ef8cdadc58a2e933dda080db89a4c3cb58eb11b867aaf1372 |
| https://www.drbo.org/chapter/07017.htm | b893eee594950017241cc3782c89588307093f99399b82c96e1bf19e697f9044 |
| https://www.drbo.org/chapter/07018.htm | 8f204021aa5a366ce921c86aa145ed4dcfa7f60f9abeaba30323bacd6f9b0224 |
| https://www.drbo.org/chapter/07019.htm | 0070f936d3d7d6fe2ab5d923b6e343b5c73ca320cf6e1785030bf31f8c90cf57 |
| https://www.drbo.org/chapter/07020.htm | fa521760c6874d5fd9454f51e7fdbc1451dae58f98a2c729060ae7f5dcf4d9ab |
| https://www.drbo.org/chapter/07021.htm | 1c096315e976207595157671cb99d46be1924e19d48d986549f1792d5e23bb18 |
| https://www.drbo.org/chapter/08001.htm | e690840862a4594502c6ec5c7661e47dba3b9923c2bb958ec2b913dae8e603ce |
| https://www.drbo.org/chapter/08002.htm | ecf7444980166571a45bf939c70c2cc59a8c6459dace7f1ff74fa3b93ae2f7a1 |
| https://www.drbo.org/chapter/08003.htm | 045c00bbada6893ae607380d8a1f4b1f343cea638d029345665b51ef6ceff6f9 |
| https://www.drbo.org/chapter/08004.htm | 9ef9889be5a6f7c37c49f9bfbb92bedd535a134d17d1a538c842bced4c3eb68e |
| https://www.drbo.org/chapter/09001.htm | 3c5ad15dbd693f79b8b09dfffab7ed03064be87063a43209a40708c0c4a11c7d |
| https://www.drbo.org/chapter/09002.htm | 790bb60c6e76b4e86093861eadfef08db9700faa9233d85959ce39c635cad217 |
| https://www.drbo.org/chapter/09003.htm | 1004731edc9a6e51e311e63c84c3afa3d571b878df9b8c73599ec6618f4cec6b |
| https://www.drbo.org/chapter/09004.htm | c8a1e327fd725ac24ddb3dafc3daa4be137fdf8fc7b4d2951a2800ff759ec6b5 |
| https://www.drbo.org/chapter/09005.htm | f3147ccba6cdfd541a73bb70d60df6759e65e1164f7654bce2935bc7f0db69ac |
| https://www.drbo.org/chapter/09006.htm | cc6e245e5a5d9fafc7d25f812e6ea571bbe8df564c023d84a4a29325d213d3b6 |
| https://www.drbo.org/chapter/09007.htm | 569898741d14696ea124e9d9d1d198f6093f757d1012a09955538fa01486f153 |
| https://www.drbo.org/chapter/09008.htm | c0c464b3742f1bc359ecf995c0a4d0625d4580983b41603411261532f7b22f73 |
| https://www.drbo.org/chapter/09009.htm | 2df6983b9df7d6289ebb530c4a83669ced71b2a42964ceab507ef0b9c9bc4f71 |
| https://www.drbo.org/chapter/09010.htm | 8bfc87e92bf3841fad516b00d887685022e37bb0858d540869134eb23fd99fab |
| https://www.drbo.org/chapter/09011.htm | e6470f428b3763d8f50d51e9fdf4eeadd582bd33b139bf0f23be18744d1ae47c |
| https://www.drbo.org/chapter/09012.htm | 08b7354528a62d8d2ad837707a13c7e4818ec01b1c718bc9323d23105ec4eb75 |
| https://www.drbo.org/chapter/09013.htm | 061512046b5d4132c0ede6f42ba55f54416fd0436d844651349ed5a5b1a9242d |
| https://www.drbo.org/chapter/09014.htm | 3a4a73a2e96794520e9ac3d0c9c06afff0266f1c91d7802e29dba2a36399db4d |
| https://www.drbo.org/chapter/09015.htm | 30f7ff39dc59d22e584e0012d8342b2c9fea695d32fb26824cc1c51220f68813 |
| https://www.drbo.org/chapter/09016.htm | c0b778464d0b98c2c8e571f56f3aba89c55e0e97e3e86fe758fc6d4981c2dae1 |
| https://www.drbo.org/chapter/09017.htm | d9bba7aeccdb962dc0980c72235fafd5634f9821cac3d9def98b84c3a75343cb |
| https://www.drbo.org/chapter/09018.htm | 288822b1b42eed099e8c5f57c3226b7d2a210679792a96b503d199c29f5a274c |
| https://www.drbo.org/chapter/09019.htm | f1bdb898f1c43631ce3f175647ff49a2001e74c3299b5d2ca8600ecdfb29cd96 |
| https://www.drbo.org/chapter/09020.htm | 75a47c1aa46e9bb1f0bec68813cdb264c25bedf25e28834c9c962c598d9b04c8 |
| https://www.drbo.org/chapter/09021.htm | 6050943eb70312321f8f5b9135b62a13ba83934b9d1ba2a36c64e58320343263 |
| https://www.drbo.org/chapter/09022.htm | 1109273d5ee6c5c0968fdc2f5b76650127063bb547f4fef1625730537665f5fd |
| https://www.drbo.org/chapter/09023.htm | 8078149bc8bdce10335919687e5fbbfdb32eaa14c51680ec7f73358b577a1c25 |
| https://www.drbo.org/chapter/09024.htm | 2f4457896e50ccfae51146c19921f3639c9742bbb4f9e9c315dd8764ca06ee61 |
| https://www.drbo.org/chapter/09025.htm | 42059e0c0f9be1905af64a52e98b36d12b62f2c0046bc7fc5619efe91f336cc8 |
| https://www.drbo.org/chapter/09026.htm | 4ae3a7577f7af19ffbb0c658dfb3fbd3ac0e45effb10e5ba394444e80442e74e |
| https://www.drbo.org/chapter/09027.htm | 5adee98979420c5ffa63ac98137d72a4c5a9df4d5a6c452082ac195c7674a95c |
| https://www.drbo.org/chapter/09028.htm | 95f7a14eb85f6a7a4968fc8c04452f4aefe637c61100fb52156fa113481cb536 |
| https://www.drbo.org/chapter/09029.htm | 393b9d345772553fbc23b4d3ca513b2f2dd8d72d08bb3f58abb5d80d284065ff |
| https://www.drbo.org/chapter/09030.htm | 793f8537967d0d488346bf8a72cd267ba282279364c515fb110d398e4a74eec9 |
| https://www.drbo.org/chapter/09031.htm | be68cdc85184efc1cb481c2a200c93582dcf729a17d44f3b178a0375ffa9b793 |
| https://www.drbo.org/chapter/10001.htm | 7ff86b90a0c148daf94b39fa0ac90107fca32ca3905f6fdd5457c2d146b356a7 |
| https://www.drbo.org/chapter/10002.htm | 4c06249de8af5ce5686306508cc8b97670e2caa735e9ea56198d03498c4c190a |
| https://www.drbo.org/chapter/10003.htm | 6b8c43df5342bd239781f845b60735810fbcad185e1de3fc7b591d74fd547273 |
| https://www.drbo.org/chapter/10004.htm | 8d02bc097de0b355cb38934c19ca619169d09202f056b7a1e3098c15f6465394 |
| https://www.drbo.org/chapter/10005.htm | 7e6188a8e952935f00814d869b91e2608a0fb004ecb031c667b6cfd6047d21e4 |
| https://www.drbo.org/chapter/10006.htm | c91c84405dc484f9dd8e07aec926fd57ab8a01c327a72d8c4d3dd3fe9118fe89 |
| https://www.drbo.org/chapter/10007.htm | 2c3f1cd6e1e85087c234915e3363b7b58adf1a475bd3b1ea8f08bbf487d69b77 |
| https://www.drbo.org/chapter/10008.htm | dad091667c4e00ef358c69d6cde8304dec085be1c04ff825ba1c4f3287d83c8f |
| https://www.drbo.org/chapter/10009.htm | b0b2f289dc01a3af66b0458f4534b4ffe45e10af9e8f7bda5a1873a5be6e7de8 |
| https://www.drbo.org/chapter/10010.htm | 09bc8bfdf5339c86da5c83c4782a29cd886b604c0a809f6eb27262888c8a77c6 |
| https://www.drbo.org/chapter/10011.htm | cb60c118b899ccf6b0cef9ff1dfdd0dd991cb63dab27eeaa14cf122b744875f0 |
| https://www.drbo.org/chapter/10012.htm | 5c6aa4aa44ef18745d5555dcfa529c1ca549da7cb7d4a9c48f224e18cd64afc6 |
| https://www.drbo.org/chapter/10013.htm | d57d0bbf2a4f7828b8a8b30ee49245e933a1769b8b99e08097f23a28bb78cd2a |
| https://www.drbo.org/chapter/10014.htm | 6f4e30215168f3b4a17447a3c08ac13baecf79b399b375eab1746bfe62b3882a |
| https://www.drbo.org/chapter/10015.htm | 4244658e735e3c692e3617001f3456f13dc51dc6cc13310a4e970a083dba2cb3 |
| https://www.drbo.org/chapter/10016.htm | eccdf90b644eeba9798cf9f80cdbc192f1f656982ac82e88455a124deb37b50d |
| https://www.drbo.org/chapter/10017.htm | cf6938f34e2f51ded02eb9f220e2e07f29d8524623f99d4a4f056be719a09573 |
| https://www.drbo.org/chapter/10018.htm | cd77f47b5111fdf8ff4caa1ac4d107ea6ef690d8d6afde5bb636c1304ac7413b |
| https://www.drbo.org/chapter/10019.htm | 74ad2c06e0ac535bce03fba275c9fcb5839cbde44da335a0a9f7669149fe13da |
| https://www.drbo.org/chapter/10020.htm | b3f840feef73ab86884a90e901c810fd53a450c0cf1d7169b4bfdf7cc95b5fb5 |
| https://www.drbo.org/chapter/10021.htm | b476d6f6baedd951c5e6362dc809324db080bc8561a114416a5e816e4cf38113 |
| https://www.drbo.org/chapter/10022.htm | 933b39db98dedd569cff1f313065a00af2db14124e22dbf4e4f3c0c703847241 |
| https://www.drbo.org/chapter/10023.htm | 259cdb767e6bc8d9751c8aec04c3e810527888d7fb193c40d1b889215df18afb |
| https://www.drbo.org/chapter/10024.htm | c3be15eab2cff15f183935c01e0c9b8e118a5eb0b58ed07ef86ce3dcfe816c79 |

## Decisions
- **Num 5:2 leprosum**: the Latin review of Dec 14, 2026, 10:32 PM ET changed the gloss from "leprous (one)" to "leprous person". The build applies it with `NUMBERS_GLOSS_FIXES`.

- **Numbers line breaks and spelling**: the Latin review of Dec 15, 2026 confirmed that Numbers follows drbo.org for six line-break or stray-mark artefacts (2:15, 26:41 "forty- five"; 5:15 "frank- incense"; 24:21 "in- deed"; 35:20 "thing- at"; 14:38 "Josue .the"), for "fulfil" (4:43, 15:8, 23:19, 30:3, 30:5, 30:10, 30:15) and for "to morrow" (11:18, 14:25, 16:7, 16:16). The space eng-dra puts before some punctuation marks stays.

- **Douay style, Genesis and Exodus**: the Dec 15, 2026 ruling replaces the earlier one that kept eng-dra style: Genesis and Exodus follow drbo.org style as well, including "fulfil" and "to morrow". Leviticus keeps eng-dra style apart from its OCR, punctuation and line-break fixes.
- **Version and Leviticus line breaks**: Numbers ships at 0.1.24-poc with the other books, and Lev 14:36 and 25:30 follow drbo.org (Dec 15, 2026).
- **Deuteronomy Douay**: Deuteronomy follows drbo.org word for word, style included (Dec 15, 2026). Chapters 1, 11 and 26 take their text from the eng-dra verse that holds it, 1:43, 11:32 and 26:7 are drbo.org restores, and 14:1 "no," reads "nor".
- **Deuteronomy glosses**: every change the Hebrew check proposed is applied, declined with a reason, or kept with a note in the final gloss file; 24:8 follows the lepra wording, "of leprosy".

## Rebuild pack
```bash
python3 tools/pipeline/build_genesis_pack.py
```

## 3 Kings (`1Kgs`, 0.1.31-poc) and 4 Kings (`2Kgs`, 0.1.32-poc)

- **3 Kings (`1Kgs`, 0.1.31-poc):**
  - `tools/pipeline/data/3kings_scriba_final.json` sha256 `e57daf9bea2f505280a2d38ab4c830d23c2e6876c6e1b7a98647c1249c9a1bcb` (4,074 rows, 817 verses, 17,319 tokens, 0 stubs).
  - `vendor/open-bibles/lat-clementine-3kings.usfx.xml` sha256 `ad9b38d0ecfc965eda81512612a59e7f773e7733e82c2ba519b63c6c004711ca`; `vendor/open-bibles/eng-dra-3kings.zefania.xml` sha256 `086c4addc88c5b7543e761378077b831f5dc2b5826526869bd2febed3ef700e3`.
  - Douay English: ch. 6 remapped (`6:25 -> 6:26`, `6:26..38 -> 6:28..40`, dropping the Zefania 6:25 dummy), 81 counted error fixes and 4 counted style fixes so all 817 verses match drbo.org word for word.
- **4 Kings (`2Kgs`, 0.1.32-poc):**
  - `tools/pipeline/data/4kings_scriba_final.json` sha256 `845445043e8fadcffd75b16faf6f8486eb961d5d75cc48ea5eff82ef87032336` (3,706 rows, 719 verses, 16,061 tokens, 0 stubs).
  - `vendor/open-bibles/lat-clementine-4kings.usfx.xml` sha256 `640f161f7009b0a765227c7204544caa5c203d0bee33e96b56913c72185e217d`; `vendor/open-bibles/eng-dra-4kings.zefania.xml` sha256 `cb09fbd00878b213a0035207ad280053e28765671f76089f56567c9dd86d5149`.
  - Douay English: no verse shifts, 75 counted error fixes and 5 counted style fixes so all 719 verses match drbo.org word for word.
  - 4 Kings 15:13 (`trigesimo novo anno`) stays glossed as printed (`novo` -> "new", note `As printed: novo ("new"), between trigesimo and anno.`).

### drbo.org chapter pages (3 Kings and 4 Kings)

| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/11001.htm | 265bc4a265ae90edb280d31d69dfbac439cdca2bbd3ca0c274001270ca91a523 |
| https://www.drbo.org/chapter/11002.htm | 707c4647ba977672e848150662e9bc900eb8af05072e94e27a751fa40d3472f3 |
| https://www.drbo.org/chapter/11003.htm | 56db5ff8280a35f1b244b90a41a7623467ef0f0b4ece5cb7fa6a8cdb9406e888 |
| https://www.drbo.org/chapter/11004.htm | bc813c03fe922e84336c76f2cb4e797df0f7b056e4a223997d9b62e115f01a82 |
| https://www.drbo.org/chapter/11005.htm | f7a4cea87569caeb9bbdcf1f6cdbab8f0760d3a6241f76e4b1874d8abe6b4d74 |
| https://www.drbo.org/chapter/11006.htm | 8e061ac49e253f4b2e84778de505d296fdc02dd00b83b91ddcd016413c5b9422 |
| https://www.drbo.org/chapter/11007.htm | 8658e9dc201d8c040c080a003be96c557a786c559e29a7d895df5eaa9f5f80b7 |
| https://www.drbo.org/chapter/11008.htm | fa224eefe8968f17508b00704a0c85fc42e65395bc05a890d15cbfefa62272fb |
| https://www.drbo.org/chapter/11009.htm | 947a26c1d852ab79b11b46d564f5b79569f21a34191a6a001b7b2f135e2af4f8 |
| https://www.drbo.org/chapter/11010.htm | 477371219ab4012b1a6231aeb25d8d89e2e6662b0e70d344031a41bf653f1d75 |
| https://www.drbo.org/chapter/11011.htm | 28ed826b589c22f2207a57a77b8e0a8943014e1e201a17d713b61e978ad2127f |
| https://www.drbo.org/chapter/11012.htm | ebe01ff3e69c2bfe5855a5ed142127d19341a2d5631694e09413594d50953a59 |
| https://www.drbo.org/chapter/11013.htm | 3928329e8b0909f5e4e969db7aa305ebf2651fc81b387ac755186d382a557082 |
| https://www.drbo.org/chapter/11014.htm | f9f511cbbb6a293b2aba4ef39848f66c809c69e1b940280f0b0556efff5106c7 |
| https://www.drbo.org/chapter/11015.htm | 60a74e8a8aa2c11f8ae750e81943767a181ed62364579ebdc085c517d19c252c |
| https://www.drbo.org/chapter/11016.htm | d8222adf50dfad0d8253523c4536561d46bcd55efadc5e603162498797679135 |
| https://www.drbo.org/chapter/11017.htm | 393e8a10db19b68d1136c289101c3f3f0b8266560109e246412a826b7529b3dd |
| https://www.drbo.org/chapter/11018.htm | 85408384e3cfb02a449bdef6c5a00c5a9af187301a4748af46cc54d8f7877eb8 |
| https://www.drbo.org/chapter/11019.htm | 7727a645589fd9da3a5378493d2eb0a77e8950dfea157e04591f5d3cfcc88055 |
| https://www.drbo.org/chapter/11020.htm | fa89d1ee2c128eb2e392e993459fa227d45dde8b281a25492407ff4b55f81c51 |
| https://www.drbo.org/chapter/11021.htm | 84b7f7ef5380a0fecc66c78222cbab378e700425a72c7576d366608c0265df28 |
| https://www.drbo.org/chapter/11022.htm | 512bd5b5cda1100fc9a3adfa280252951d7da9204d9e1d292466401fd15b53a8 |
| https://www.drbo.org/chapter/12001.htm | 6e13215a22fa9d75ecf0362cd30b70d3c8e29315f6553755280f51b9c5b23b71 |
| https://www.drbo.org/chapter/12002.htm | b13ff6d4f4a436b574fd6d4140dcfaa85ca0f5b0e04a90f94083231d0f4197b9 |
| https://www.drbo.org/chapter/12003.htm | 726e7090b2378d0d6caf438c0b86c688eba5a2bd5acbb0735ac40220b245bd87 |
| https://www.drbo.org/chapter/12004.htm | 04c28c93bb2644723789f83310a70c7a7941b955846c2d8fe7e4992127d30192 |
| https://www.drbo.org/chapter/12005.htm | 19f9692763397140255632fbc69317b48b715ae1ededbb0515312d8cfbf09db0 |
| https://www.drbo.org/chapter/12006.htm | 1582eaf2fa24c2aff1e79e8d068ed401f2b6d8fcae2ab3e0618f7c8b23867856 |
| https://www.drbo.org/chapter/12007.htm | 8a813e2a3412d27825122bc687b7e99caed830bb603b2a6258e97166ca84ac2b |
| https://www.drbo.org/chapter/12008.htm | e16db225789c86b936eb96b602c274ffd2f6b863061d6af6a4206738c593f25d |
| https://www.drbo.org/chapter/12009.htm | 3092f87d402114dd43ac56703c9ef31536712fa3d00fbc9922a414b623bf0b67 |
| https://www.drbo.org/chapter/12010.htm | c01b72b2e11ef2fb2199c3fe1468e18c41e36bc1fbb33048232f748684f5e0e9 |
| https://www.drbo.org/chapter/12011.htm | acb2b31641e835de8e70b08a72732469f7f46ab1aae62e1503f21866b0736f60 |
| https://www.drbo.org/chapter/12012.htm | 77cd13bd6e2553c3e873a60e8d05436aafad7cee9801e05fd6a7cb5e1cc5fb2a |
| https://www.drbo.org/chapter/12013.htm | c91c801d25f045201fb3cc5b571567dae1375a62b0c019fa235794624d0d019c |
| https://www.drbo.org/chapter/12014.htm | f48ab2b0843dbb940532b721d36e48f112e55d0717640e9ef1b253391e61a3cf |
| https://www.drbo.org/chapter/12015.htm | cf89750fe144ac163baf449d2e41fa3dd460a2c99dee2120cdb2cd6d9a278ec1 |
| https://www.drbo.org/chapter/12016.htm | 66122d6a6ffaad541a54e64687155b35fd9af4da0707b295a18abf06cb6945c6 |
| https://www.drbo.org/chapter/12017.htm | a43d51d743848fd4a234ca48d818306ef7ea3a58d1c63bdee701a2ac557e0ddc |
| https://www.drbo.org/chapter/12018.htm | 43ea859216b6a629cf423b71edaa56bd603956d2214ee244181b26588ad32752 |
| https://www.drbo.org/chapter/12019.htm | e3167c87ee20ead7504ed3c2a54a7f9dfca2e3e69f1b19203e81adf5d427a811 |
| https://www.drbo.org/chapter/12020.htm | 0e114899e03163a54bebcff29d9fdfdcc5434e8fdc64e880c1fb14624428ca2f |
| https://www.drbo.org/chapter/12021.htm | 1734a328afd4c26661825ea1db2445b7d69e8eeac6d9f17799d585ef17e8809f |
| https://www.drbo.org/chapter/12022.htm | 45bc49e766849fa9bd5f74b8775ff3a2170125946c520459be501c443fd3f222 |
| https://www.drbo.org/chapter/12023.htm | cb9deae6cfed2f9325fb07cc528ddc1f04e1b997022624b062972964be3d5cce |
| https://www.drbo.org/chapter/12024.htm | 68f25608de04166c8140f379a5e245033a3e86467ebc0fea2a2cec03799bdf37 |
| https://www.drbo.org/chapter/12025.htm | 9b7b0e7dd83c5b3dd8558ce40ccb0e43d813bb0ae0d6043822a4cb074acc3751 |

### Douay numbering, 3 Kings
3 Kings (Vulgate 3 Regum = 1 Kings) has 22 chapters and 817 verses in the Clementine Vulgate and on drbo.org; every Latin verse has its own Douay verse, so nothing is restored and nothing is merged. eng-dra chapter 6 is shifted: its 6:25 is a dummy verse, its 6:26 holds drbo 6:25, it has no 6:27, and its 6:28-6:40 hold drbo 6:26-6:38. `THIRD_KINGS_DOUAY_SOURCE` maps (6, 25) to eng-dra (6, 26) and (6, 26)-(6, 38) to eng-dra (6, 28)-(6, 40). The dummy verse is never used. Hebrew numbering: Latin 4:21-34 = Hebrew 5:1-14 and Latin 5:1-18 = Hebrew 5:15-32; the Douay follows the Vulgate numbers.

### Douay corrections, 3 Kings (`THIRD_KINGS_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one fix, applied to one verse as a whole-word match that must occur exactly the given number of times: OCR words (for example gears, Beep, hocks, mall, sides for sicles), stray verse numbers and letters, and missing words and full stops that drbo.org prints.

| 1Kgs | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.48 | seeing | seeing it. | 1 |
| 2.3 | thyself : | thyself: | 1 |
| 2.7 | t for | for | 1 |
| 2.11 | gears: | years: | 1 |
| 2.15 | nine, | mine, | 1 |
| 2.38 | good : | good: | 1 |
| 3.2 | far | for | 1 |
| 3.5 | saying : | saying: | 1 |
| 3.6 | at, | as, | 1 |
| 3.14 | Beep | keep | 1 |
| 4.11 | ,11Benabinadab, | Benabinadab, | 1 |
| 4.21 | Philistines,. | Philistines, | 1 |
| 4.26 | thou- sand | thousand | 1 |
| 5.5 | saying: my | saying: Thy | 1 |
| 5.5 | piece, | place, | 1 |
| 5.13 | cut | out | 1 |
| 6.8 | house : | house: | 1 |
| 6.9 | end | and | 1 |
| 6.34 | side : | side: | 1 |
| 7.5 | in- | in | 1 |
| 7.17 | cast : | cast: | 1 |
| 7.45 | Hi- ram | Hiram | 1 |
| 7.48 | leaves | loaves | 1 |
| 8.7 | art, | ark, | 1 |
| 8.20 | spoke : | spoke: | 1 |
| 8.26 | father | father. | 1 |
| 8.34 | for- give | forgive | 1 |
| 8.41 | every where | everywhere | 1 |
| 8.55 | a, | a | 1 |
| 8.59 | Lord, he | Lord, be | 1 |
| 8.62 | Israel | Israel with | 1 |
| 9.11 | 11(Hiram | (Hiram | 1 |
| 10.16 | sides | sicles | 1 |
| 10.29 | sides | sicles | 1 |
| 11.6 | net | not | 1 |
| 11.21 | add | said | 1 |
| 11.23 | 'who | who | 1 |
| 11.29 | paste | pass | 1 |
| 11.29 | held. | field. | 1 |
| 11.31 | ,31And | And | 1 |
| 12.11 | a, | a | 1 |
| 12.16 | saying : | saying: | 1 |
| 12.21 | four- score | four-score | 1 |
| 12.32 | made : | made: | 1 |
| 13.16 | place : | place: | 1 |
| 13.21 | saying : | saying: | 1 |
| 13.30 | alas ! | alas! | 1 |
| 14.3 | leaves, | loaves, | 1 |
| 14.10 | cut of | cut off | 1 |
| 14.13 | be- cause | because | 1 |
| 14.21 | wee | was | 1 |
| 14.27 | the. | the | 1 |
| 14.29 | end | and | 1 |
| 15.3 | end | and | 1 |
| 15.10 | end | and | 1 |
| 15.18 | servants : | servants: | 1 |
| 16.1 | saying : | saying: | 1 |
| 16.28 | d Amri | Amri | 1 |
| 17.6 | tile | the | 1 |
| 17.20 | a so | a sort | 1 |
| 17.21 | 0 | O | 1 |
| 18.10 | thee : | thee: | 1 |
| 18.30 | se | ye | 1 |
| 19.5 | end | and | 1 |
| 20.4 | 0 | O | 1 |
| 20.6 | To morrow | Tomorrow | 1 |
| 20.26 | p Benadad | Benadad | 1 |
| 20.26 | ancient | and went | 1 |
| 20.27 | hocks | flocks | 1 |
| 20.42 | mall | man | 1 |
| 21.5 | bread ? | bread? | 1 |
| 21.22 | t house | house | 1 |
| 22.4 | Galaad ? | Galaad? | 1 |
| 22.13 | month | mouth | 1 |
| 22.18 | evil ?) | evil?) | 1 |
| 22.33 | king of | king of Israel, | 1 |
| 22.37 | b and | and | 1 |
| 22.44 | Set | yet | 1 |
| 22.46 | bat- ties, | battles, | 1 |
| 22.50 | ton | son | 1 |
| 22.52 | gear | year | 1 |

### Douay style fixes, 3 Kings (`THIRD_KINGS_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
3 Kings follows drbo.org word for word, style included: "to morrow" to "tomorrow", "to day" to "today". With the source map and both tables every drbo.org verse equals the built 3 Kings English.

| 1Kgs | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.25 | to day, | today, | 1 |
| 6.12 | fulfil | fulfill | 1 |
| 12.7 | to day, | today, | 1 |
| 19.2 | to morrow | tomorrow | 1 |


### Douay numbering, 4 Kings
4 Kings (Vulgate 4 Regum = Hebrew 2 Kings) has 25 chapters and 719 verses in the Clementine Vulgate and on drbo.org; every Latin verse has its own Douay verse, eng-dra agrees verse for verse, and there are no dummy verses, so nothing is mapped, restored or merged (`FOURTH_KINGS_DOUAY_SOURCE` is empty). Hebrew numbering: Latin 11:21 = Hebrew 12:1, and Latin 12:1-22 = Hebrew 12:2-23; the Douay follows the Vulgate numbers.

### Douay corrections, 4 Kings (`FOURTH_KINGS_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one fix, applied to one verse as a whole-word match that must occur exactly the given number of times: OCR words (for example mall, gears, sides for sicles), stray letters and verse numbers, spacing before colons, and missing full stops that drbo.org prints.

| 2Kgs | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.6 | then | thou | 1 |
| 3.1 | m Josaphat | Josaphat | 1 |
| 4.13 | de | do | 1 |
| 4.14 | said : | said: | 1 |
| 4.25 | mall | man | 1 |
| 4.25 | servant : | servant: | 1 |
| 4.42 | leaves | loaves | 1 |
| 4.44 | fief | set | 1 |
| 5.4 | tile | the | 1 |
| 5.5 | sad | said | 1 |
| 5.5 | tell | ten | 1 |
| 5.9 | Iris | his | 1 |
| 5.10 | thee | thou | 1 |
| 5.11 | he would hare | he would have | 1 |
| 5.11 | standing would hare | standing would have | 1 |
| 5.13 | shalt he | shalt be | 1 |
| 5.15 | be | he | 1 |
| 5.21 | ,21And | And | 1 |
| 6.24 | tit | it | 1 |
| 7.1 | To morrow | Tomorrow | 1 |
| 7.1 | hour | flour | 1 |
| 7.2 | hood-gates | flood-gates | 1 |
| 7.15 | end | and | 1 |
| 7.19 | mall of' | man of | 1 |
| 8.10 | bat | but | 1 |
| 8.12 | then | thou | 1 |
| 8.15 | pouted | poured | 1 |
| 8.24 | Iris | his | 1 |
| 9.1 | slid | and | 1 |
| 9.4 | awry | away | 1 |
| 9.6 | Israel : | Israel: | 1 |
| 9.8 | well, | wall, | 1 |
| 9.15 | mall | man | 1 |
| 9.18 | said : | said: | 1 |
| 9.22 | peace ? | peace? | 1 |
| 9.24 | Iris | his | 1 |
| 9.25 | saying : | saying: | 1 |
| 9.27 | house : | house: | 1 |
| 9.32 | said : | said: | 1 |
| 10.32 | he | be | 1 |
| 10.33 | Amen, | Arnon, | 1 |
| 11.4 | seat, | sent, | 1 |
| 12.12 | uphold the house | uphold the house. | 1 |
| 12.16 | sine, | sins, | 1 |
| 13.8 | Rut | But | 1 |
| 13.11 | sine | sins | 1 |
| 13.18 | him : | him: | 1 |
| 13.25 | d the | the | 1 |
| 14.2 | gears | years | 1 |
| 14.7 | h in | in | 1 |
| 14.23 | k son | son | 1 |
| 14.23 | years : | years: | 1 |
| 14.28 | velour, where- with | valour, wherewith | 1 |
| 15.20 | sides | sicles | 1 |
| 15.36 | end | and | 1 |
| 15.37 | Basin | Rasin | 1 |
| 16.2 | Cod, | God, | 1 |
| 16.5 | Basin | Rasin | 1 |
| 16.9 | Basin | Rasin | 1 |
| 16.10 | end | and | 1 |
| 18.1 | m Ezechias | Ezechias | 1 |
| 18.4 | n high | high | 1 |
| 18.34 | end | and | 1 |
| 19.18 | Rods, | gods, | 1 |
| 19.36 | re- turned | returned | 1 |
| 20.13 | showed | shewed | 1 |
| 21.17 | end | and | 1 |
| 22.3 | b king | king | 1 |
| 23.8 | tile | the | 1 |
| 23.13 | O which | which | 1 |
| 23.30 | Iris | his | 1 |
| 24.12 | end | and | 1 |
| 24.20 | face : | face: | 1 |
| 25.1 | end | and | 1 |
| 25.24 | saying : | saying: | 1 |

### Douay style fixes, 4 Kings (`FOURTH_KINGS_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
4 Kings follows drbo.org word for word, style included: "to day" to "today", "to morrow" to "tomorrow". With both tables every drbo.org verse equals the built 4 Kings English.

| 2Kgs | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 4.23 | to day | today | 1 |
| 6.28 | to day, | today, | 1 |
| 6.28 | to morrow. | tomorrow. | 1 |
| 7.18 | to morrow | tomorrow | 1 |
| 10.6 | to morrow | tomorrow | 1 |

## 1 Paralipomenon (`1Chr`, 0.1.33-poc)

- **1 Paralipomenon (`1Chr`, 0.1.33-poc):** (Vulgate 1 Paralipomenon = Hebrew 1 Chronicles) extracted from the same pinned Vulgate and Douay files (`1CH 13 1Paralipomenon`); 29 chapters, 940 verses, 14,400 tokens. The book code is `1Chr` (OSIS); the title follows the Vulgate and Douay.
  - `tools/pipeline/data/1paralipomenon_scriba_final.json` sha256 `93a3442fae0e8198a2100353dfa1abad1747ec9062575e051d10617c455997d4` (3,892 rows, 940 verses, 14,400 tokens, 0 stubs). Every new 1 Paralipomenon gloss id ends in `_1chr`.
  - `vendor/open-bibles/lat-clementine-1paralipomenon.usfx.xml` sha256 `49930825ea05eba429234a064fe1c25c74b94c3c3bd1a58663256ae3867d752e`; `vendor/open-bibles/eng-dra-1paralipomenon.zefania.xml` sha256 `bfdda06ce5d23160fa25a2a0b8b2a0d1884fd1e1ef25424179b361c8d87f50aa`.
  - Douay English: chapter 21 shifted in eng-dra (`FIRST_PAR_DOUAY_SOURCE` maps (21, v) to (21, v+1) for v = 9..30), 58 counted error fixes and 3 counted style fixes so all 940 verses match drbo.org word for word. The drbo.org text of 1 Paralipomenon is in the single pin `vendor/drbo/drbo_douay.json`.

### drbo.org chapter pages (1 Paralipomenon)

| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/13001.htm | 4fe953488371268227c5009f9919bb2ce640cf582d52dc2f5db75c33de7b8de3 |
| https://www.drbo.org/chapter/13002.htm | d4e8257d0cf0ec196c94202c733eee10a887622b87b79fa5f5541aaa572fff25 |
| https://www.drbo.org/chapter/13003.htm | b523ac41aab23c811b3851195ede75ae84978f1cb5ae13db2c43c027744d13c2 |
| https://www.drbo.org/chapter/13004.htm | be03d207979dad5868fd36e0ea2f944307f1bfcaa46e6b05937cd65bbd454611 |
| https://www.drbo.org/chapter/13005.htm | 3f5d961f1fb895485efd3850917d37505efc5d0fac2e8256bc341b6afca81510 |
| https://www.drbo.org/chapter/13006.htm | 853794d79c091fc417c7055a688044adc25a52753ee8d27d9e4f49265bbb4af0 |
| https://www.drbo.org/chapter/13007.htm | 848ea6bba12aabb0c68f46c0937e041aea97bce602b66a8a3ac1d443fc9ecba8 |
| https://www.drbo.org/chapter/13008.htm | 891895696fc65b039e230efc3fa6e33988b1f47dec873aa613b913b237370d30 |
| https://www.drbo.org/chapter/13009.htm | 6574141ddb2ca347cd813ee94835646bcceefc0567cbd150d36030607319e60a |
| https://www.drbo.org/chapter/13010.htm | fb8b23a008a2e5f4de69661e1bcd18031c8e7d741f27b246834ecebd705df2bc |
| https://www.drbo.org/chapter/13011.htm | 655dd32af8f7404a83baf193e3d4434b7a61ed48130ec7f739e970ea894ed2e4 |
| https://www.drbo.org/chapter/13012.htm | 4753f2cc7ad782901561850c25c741ef3f06ff381199ce9474a059c4b5f9ec57 |
| https://www.drbo.org/chapter/13013.htm | 75d88e522747518c0b5c6f781b3c991eb4e2791bdfa0fe425e7edf56084eed5a |
| https://www.drbo.org/chapter/13014.htm | 8be1f0ae4543b27a6d25581d6d7a59e409895f0a092cfe51f7b4b20655463142 |
| https://www.drbo.org/chapter/13015.htm | 712cee49d76d18955efce1f226e1ccf64d27fe665ad3c5ecae7d4d5bbc1b1032 |
| https://www.drbo.org/chapter/13016.htm | 230c813392cc0b65a6c1a77b7145dee63e083b0cfe4222bca6f16199863c8cbb |
| https://www.drbo.org/chapter/13017.htm | f7dbeaf0eb482961ce403b0fd389a9f89b8f9bf85ed0766093ca96a684a02c8d |
| https://www.drbo.org/chapter/13018.htm | 0faab2d7aacb978e203b49bf62facbcb6b43996704082ecf388860ac9974d313 |
| https://www.drbo.org/chapter/13019.htm | c36d50f5b3a724f7191c50c88e985b12fac8ec83eabd4fe126ce86be5137067c |
| https://www.drbo.org/chapter/13020.htm | 8b221bf85d09e4f0705a96caf584183d6633c37607b427085786015270c17658 |
| https://www.drbo.org/chapter/13021.htm | 5fee8fceeb8b387df37270f0deff4255ad5da0fece22a62380c381d048e9460b |
| https://www.drbo.org/chapter/13022.htm | f4a13f7a4c97393a21a6b6ecb9157f97969ba96307c4a227f8ff8ded1e1a63aa |
| https://www.drbo.org/chapter/13023.htm | 7374014b6429df433e1dea028dd2793b82043fa29a40a453a62177cb5e7736e8 |
| https://www.drbo.org/chapter/13024.htm | bff6b45d001f1c715282e3cc71fa35824942e9d1b5647822a7cce2a0f7ba132d |
| https://www.drbo.org/chapter/13025.htm | 1b4105fcef6b7b0b2bee46f451fb112adb5294255d663c4b2d01d5499c608f23 |
| https://www.drbo.org/chapter/13026.htm | 4a20c8531b2eb1978e8c6c6600c945c8dd3c6ebe31193bf425891febb79d1f9d |
| https://www.drbo.org/chapter/13027.htm | c81ac027ad0ac020b0ee4eb597208b1b1199f44c04a1e332c9e32a2aca2d939d |
| https://www.drbo.org/chapter/13028.htm | eb9173fc0a18a1b05fb5775a4ec91e4bdfe4232c3bd901f5b45ee172250529c5 |
| https://www.drbo.org/chapter/13029.htm | 90893dc7e808ff45df494cf62507a382c07c5df993f05350b6f842b61b93437f |

### Douay numbering, 1 Paralipomenon
1 Paralipomenon (Vulgate 1 Paralipomenon = Hebrew 1 Chronicles) has 29 chapters and 940 verses in the Clementine Vulgate and on drbo.org. eng-dra agrees verse for verse except in chapter 21: from verse 9 on, eng-dra verse v+1 holds the Vulgate/drbo verse v (21:9-30), so `FIRST_PAR_DOUAY_SOURCE` maps (21, v) to (21, v+1) for v = 9..30. Nothing is missing and there are no dummy verses, so nothing is restored or merged. Hebrew numbering differs; the Douay follows the Vulgate: Latin 6:1-15 = Hebrew 5:27-41, 6:16-81 = Hebrew 6:1-66, 11:32 = Hebrew 11:32-33, 11:33-34 = Hebrew 11:34-35, 11:46 = Hebrew 11:46-47, 12:4 = Hebrew 12:4-5, 12:5-40 = Hebrew 12:6-41, 20:7 = Hebrew 20:7-8.

### Douay corrections, 1 Paralipomenon (`FIRST_PAR_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one word-level difference between the eng-dra verse and the drbo.org verse; 58 edits in 54 verses.

| 1Chr | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.53 | ,53Duke | Duke | 1 |
| 2.7 | a Charmi: | Charmi: | 1 |
| 2.11 | Boot. | Booz. | 1 |
| 2.12 | Boot | Booz | 1 |
| 2.32 | Semei : | Semei: | 1 |
| 3.11 | be- got | begot | 1 |
| 4.13 | Othoniel,. | Othoniel, | 1 |
| 4.21 | h Sela | Sela | 1 |
| 5.22 | slain : | slain: | 1 |
| 6.18 | Caath : | Caath: | 1 |
| 6.31 | p ark | ark | 1 |
| 6.62 | cities. their | cities. | 1 |
| 6.63 | Merari by | Merari by their | 1 |
| 7.6 | s Benjamin | Benjamin | 1 |
| 7.31 | ,31And | And | 1 |
| 8.17 | ,17And | And | 1 |
| 9.13 | re | a | 1 |
| 9.22 | mere | were | 1 |
| 9.32 | leaves | loaves | 1 |
| 9.44 | heel | he | 1 |
| 11.41 | ,41Urias | Urias | 1 |
| 12.1 | Cia, | Cis, | 1 |
| 12.20 | m there | there | 1 |
| 12.40 | leaves | loaves | 1 |
| 15.12 | brine | bring | 1 |
| 15.28 | comet, | cornet, | 1 |
| 16.1 | it : | it: | 1 |
| 16.10 | I of | of | 1 |
| 16.30 | presence : | presence: | 1 |
| 17.1 | cedar : | cedar: | 1 |
| 17.17 | best | hast | 1 |
| 19.9 | city : | city: | 1 |
| 19.14 | battle : | battle: | 1 |
| 20.3 | Ammon : | Ammon: | 1 |
| 20.3 | alibis | all his | 1 |
| 21.3 | are : | are: | 1 |
| 21.15 | thrashing | thrashing floor of Ornan the Jebusite. | 1 |
| 21.18 | thrashingfloor | threshingfloor | 1 |
| 21.19 | and | And | 1 |
| 21.21 | thrashingfloor | threshingfloor | 1 |
| 21.22 | thrashingfloor, | threshingfloor, | 1 |
| 21.24 | se | as | 1 |
| 21.25 | sides | sicles | 1 |
| 21.26 | Are | fire | 1 |
| 21.28 | thrashingfloor | threshingfloor | 1 |
| 21.28 | Oman | Ornan | 1 |
| 22.18 | be- fore | before | 1 |
| 23.29 | leaves | loaves | 1 |
| 25.1 | chief .officers | chief. officers | 1 |
| 25.1 | Idithun : | Idithun: | 1 |
| 25.11 | ,11The | The | 1 |
| 25.31 | ,31The | The | 1 |
| 27.16 | Maacha : | Maacha: | 1 |
| 27.19 | Adias : | Adias: | 1 |
| 28.9 | "for | for | 1 |
| 28.9 | under- standeth | understandeth | 1 |
| 28.14 | ac- cording | according | 1 |
| 29.22 | end | and | 1 |

### Douay style fixes, 1 Paralipomenon (`FIRST_PAR_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
1 Paralipomenon follows drbo.org word for word, style included. With both tables every drbo.org verse equals the built 1 Paralipomenon English.

| 1Chr | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 15.22 | skilful. | skillful. | 1 |
| 22.15 | skilful | skillful | 1 |
| 29.5 | to day, | today, | 1 |

## 2 Paralipomenon (`2Chr`, 0.1.34-poc)
  - `tools/pipeline/data/2paralipomenon_scriba_final.json` sha256 `334536a82fcbe74814d31687a76d1cd1afade1dcabe3ab664a0fe4f6e913cb6f` (4,531 rows, 822 verses, 18,019 tokens, 0 stubs). Every new 2 Paralipomenon gloss id ends in `_2chr`.
  - `vendor/open-bibles/lat-clementine-2paralipomenon.usfx.xml` sha256 `66d28e55b47f251a50852d8fb5a8c7419817581b9f61b3ac24c2d732cd087113`; `vendor/open-bibles/eng-dra-2paralipomenon.zefania.xml` sha256 `1595fce4da440107c3391d5b4c918f1c64ab27e6b543afb1201b6bc6eaa60d27`.
  - Douay English: chapters 4 and 30 shifted in eng-dra (`SECOND_PAR_DOUAY_SOURCE` maps (4, v) to (4, v+1) for v = 2..22 and (30, v) to (30, v+1) for v = 2..27), 72 counted error fixes and 9 counted style fixes so all 822 verses match drbo.org word for word. The drbo.org text of 2 Paralipomenon is in the single pin `vendor/drbo/drbo_douay.json`.
### drbo.org chapter pages (2 Paralipomenon)
| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/14001.htm | 0bfaff557c446cc8ea5592f8144a9ecca5173c777ca361b5cd53d2847c4772e8 |
| https://www.drbo.org/chapter/14002.htm | 04dd430fd87288271cdd1cdf2d03a6b423090ea11b01f1c47e9f78e021ec87fe |
| https://www.drbo.org/chapter/14003.htm | 086aa93d36412c392485d21d36077a95ab6d44e452b03c3a720c3f05480970da |
| https://www.drbo.org/chapter/14004.htm | 9d1547803d4f04eccf7b47829e1de6e970a437c6109ee3c3ebe7283923ad35db |
| https://www.drbo.org/chapter/14005.htm | 5956578070def78ff0ed7eefb74693c207cb0267bda22526cb1251858ee4cbe2 |
| https://www.drbo.org/chapter/14006.htm | a3c8f9f7f0af8e4e00b5f6516e24ba6e3558760c5109a55f4bc735f954374404 |
| https://www.drbo.org/chapter/14007.htm | 99e0cd9178e333a9b75795c2ec1a74c898befc970061c96255b4a5b05c63030f |
| https://www.drbo.org/chapter/14008.htm | fe6a9284c56d5f6135c6a747412f38b276b3ee508ec8a2d85b4102eccfc40248 |
| https://www.drbo.org/chapter/14009.htm | 7356772269d507894ce7dc8a682681bf180f70763e8cd2b5716494afa3cd6c1a |
| https://www.drbo.org/chapter/14010.htm | 3d0eb2dae049c9c8076cb8afd7647f754f61776daee936122445e20911f32dec |
| https://www.drbo.org/chapter/14011.htm | 66776d7998ac13440246558a81d0d502d5d54c605384c3c06dd6b53fb547677a |
| https://www.drbo.org/chapter/14012.htm | ca55f18ac996d50d8b9fea087b39cfa4577bbbd1b3a82ed6e5dad4ea464a0152 |
| https://www.drbo.org/chapter/14013.htm | 7ec85352f407cd38c3db0766855cfddc21061a6e195854f5e419dc8cd2160858 |
| https://www.drbo.org/chapter/14014.htm | 0c6b2972603564991a31e80157577d0d894a1eb9c302160e5611a3c87a9d1bc4 |
| https://www.drbo.org/chapter/14015.htm | c4679006710d4633f95a136d9c70a487e48602006d76e765183cd73bd33ec94e |
| https://www.drbo.org/chapter/14016.htm | 15e65680dc20e71da76322432778571bdbbf99b90174154cab0f4cb755962c2f |
| https://www.drbo.org/chapter/14017.htm | fd405308261164064a42186ccbd33cabc68a0758700914e983cf92861934c3ac |
| https://www.drbo.org/chapter/14018.htm | 17f843be0f007b9544700c37484692f46c6b8e19e68d103814c9ab051b605c1c |
| https://www.drbo.org/chapter/14019.htm | 4fe274e0a02f5e56e0398d1a3f293bcddf6c49f3b3638efcd6f52e9d61617444 |
| https://www.drbo.org/chapter/14020.htm | ce4a58c6e2418c89c76f96612505afa95ffc4de2d7959eb613e12c8a0c2bec91 |
| https://www.drbo.org/chapter/14021.htm | 0ceb498b1f37f1d2476b4a56e32e32d968411b365c30ca520a3e7d1e0da6b071 |
| https://www.drbo.org/chapter/14022.htm | e65aa74372cf2a94724180d7e7d6d02a36b03597d7df86a5cb80a195fe174721 |
| https://www.drbo.org/chapter/14023.htm | 57551afc3adf958a2430850e30e2dbbae221d97321bd1946e31f6c5bb0394c2f |
| https://www.drbo.org/chapter/14024.htm | ea85e95b9466c23e826f4544f69ef756aba8d96a0e851c3c50e8749b90c83d53 |
| https://www.drbo.org/chapter/14025.htm | f2a3c5c571f648ad86c6da368d511ff5b2e563460bb35dbe7e3bfbfe641ecfc0 |
| https://www.drbo.org/chapter/14026.htm | 7a63701c85088e00098405bcefa0f0907657d23441a10b7d6a0dcc04d4023a9b |
| https://www.drbo.org/chapter/14027.htm | 43624b40c673b728519fadcf05798a75aa616cda8e094fb4b357899d560ed1b7 |
| https://www.drbo.org/chapter/14028.htm | d6d97752a6ff025549f0c7f6321acbc4dbb2437afdfac27561efeb50db546eb8 |
| https://www.drbo.org/chapter/14029.htm | d90b78e38a477f7d83c9faa613cdf8e2deb73d1d6971e15e149feafcaf1189ac |
| https://www.drbo.org/chapter/14030.htm | 589463c610c211c388e00245264c8cf13c75a7255cb831010f57c5ae711afcd4 |
| https://www.drbo.org/chapter/14031.htm | bc53e4f46d327b85b50e528148cf4b3a4ac692bdbc4a0b92fdeed2359f7a3b3a |
| https://www.drbo.org/chapter/14032.htm | 7338ad11497f8d631eb73146214b2263b8e227ca2285979830e73db259f7c506 |
| https://www.drbo.org/chapter/14033.htm | 37a76e1852b30b5db9f01efd44d04e32e31f36eabf4e618771984c2d47b22d5a |
| https://www.drbo.org/chapter/14034.htm | 16d359c52152baa89ebee59d66b0204711bcd37d4981ab22d601b4348dc12d28 |
| https://www.drbo.org/chapter/14035.htm | 24c8824ea4926dcaa77277a41f402ad01e9c0eb85ca5926d266ec8c5e60b37dc |
| https://www.drbo.org/chapter/14036.htm | 248fcbbe4b6328b15d81f2e76b02a48778331b9aa7ec879b164cba7ba7da7b7b |
### Douay numbering, 2 Paralipomenon
2 Paralipomenon (Vulgate 2 Paralipomenon = Hebrew 2 Chronicles) has 36 chapters and 822 verses in the Clementine Vulgate and on drbo.org. eng-dra agrees verse for verse except in chapters 4 and 30: from verse 2 on, eng-dra verse v+1 holds the Vulgate/drbo verse v, so `SECOND_PAR_DOUAY_SOURCE` maps (4, v) to (4, v+1) for v = 2..22 and (30, v) to (30, v+1) for v = 2..27. Nothing is missing and there are no dummy verses, so nothing is restored from drbo.org.
### Douay corrections, 2 Paralipomenon (`SECOND_PAR_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one word-level difference between the eng-dra verse and the drbo.org verse; 72 edits in 68 verses.
| 2Chr | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 2.2 | over- see | oversee | 1 |
| 3.1 | thrashingfloor | threshingfloor | 1 |
| 3.17 | Boot. | Booz. | 1 |
| 4.4 | in- ward | inward | 1 |
| 4.6 | see | set | 1 |
| 4.6 | mere | were | 1 |
| 4.19 | leaves | loaves | 1 |
| 4.22 | which So | which Solomon made in the house of the Lord. | 1 |
| 5.11 | mere | were | 1 |
| 5.13 | high : | high: | 1 |
| 6.10 | promised : | promised: | 1 |
| 6.12 | I Lord, | Lord, | 1 |
| 6.26 | sine | sins | 1 |
| 6.27 | sine | sins | 1 |
| 6.37 | / captive, | captive, | 1 |
| 7.1 | Are | fire | 1 |
| 7.1 | tilled | filled | 1 |
| 7.12 | said : | said: | 1 |
| 7.14 | sine | sins | 1 |
| 7.17 | judgments : | judgments: | 1 |
| 9.5 | add | said | 1 |
| 9.29 | boobs | books | 1 |
| 9.31 | d with | with | 1 |
| 9.31 | stead | stead. | 1 |
| 10.8 | end | and | 1 |
| 10.14 | men : | men: | 1 |
| 10.18 | gee | get | 1 |
| 11.16 | be- fore | before | 1 |
| 12.5 | them : | them: | 1 |
| 13.3 | thou- sand | thousand | 1 |
| 13.6 | m and | and | 1 |
| 13.11 | leaves | loaves | 1 |
| 15.7 | he weakened: | be weakened: | 1 |
| 15.15 | mere | were | 1 |
| 17.8 | end | and | 1 |
| 18.5 | forbear ? | forbear? | 1 |
| 18.8 | him : | him: | 1 |
| 18.16 | shepherd : | shepherd: | 1 |
| 18.24 | said :Thou | said: Thou | 1 |
| 19.7 | a nor | nor | 1 |
| 19.11 | shell | shall | 1 |
| 19.11 | office : | office: | 1 |
| 20.18 | hat on | flat on | 1 |
| 22.5 | Galaad : | Galaad: | 1 |
| 23.6 | sanctified : | sanctified: | 1 |
| 23.8 | bad | had | 1 |
| 23.21 | ,21And | And | 1 |
| 24.1 | Jerusalem : | Jerusalem: | 1 |
| 24.14 | silver : | silver: | 1 |
| 24.23 | end | and | 1 |
| 24.25 | him, | against him, | 1 |
| 25.19 | pride : | pride: | 1 |
| 26.11 | end | and | 1 |
| 27.5 | Ho fought | He fought | 1 |
| 27.6 | be- cause | because | 1 |
| 28.9 | Be- hold | Behold | 1 |
| 28.10 | done : | done: | 1 |
| 29.7 | tile | the | 1 |
| 29.18 | is to | in to | 1 |
| 30.10 | ZabuloI | Zabulon, whilst they laughed at them and mocked them. | 1 |
| 30.14 | sway | away | 1 |
| 32.4 | And | find | 1 |
| 32.29 | docks | flocks | 1 |
| 32.30 | David : | David: | 1 |
| 32.33 | m and | and | 1 |
| 33.8 | hare | have | 1 |
| 34.21 | ,21Go, | Go, | 1 |
| 35.3 | built : | built: | 1 |
| 35.21 | haste : | haste: | 1 |
| 35.22 | I but | but | 1 |
| 36.13 | Re also | He also | 1 |
| 36.22 | d of Cyrus | of Cyrus | 1 |
### Douay style fixes, 2 Paralipomenon (`SECOND_PAR_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
2 Paralipomenon follows drbo.org word for word, style included. With both tables every drbo.org verse equals the built 2 Paralipomenon English.
| 2Chr | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 2.7 | skilful | skillful | 1 |
| 2.8 | skilful | skillful | 1 |
| 2.13 | skilful | skillful | 1 |
| 6.16 | fulfil | fulfill | 1 |
| 8.18 | skilful | skillful | 1 |
| 20.16 | To morrow | Tomorrow | 1 |
| 20.17 | to morrow | tomorrow | 1 |
| 34.12 | skilful | skillful | 1 |
| 36.22 | fulfil | fulfill | 1 |
## 1 Esdras (`Ezra`, 0.1.35-poc)
  - `tools/pipeline/data/1esdras_scriba_final.json` sha256 `dffd270641d3a755a35c9de92584cea72485b8fdccbc9edb8e36624e469bc116` (1,723 rows, 280 verses, 5,134 tokens, 0 stubs). Every new 1 Esdras gloss id ends in `_ezra`.
  - `vendor/open-bibles/lat-clementine-1esdras.usfx.xml` sha256 `2481589a8b7eba193f77816c324d27d38ffb79c587215f850a899ac602c722e3`; `vendor/open-bibles/eng-dra-1esdras.zefania.xml` sha256 `2b24795088e48f0512870fccadcea0f9fe4a0638fbe05712f7bb7ece8f66cde1`.
  - Douay English: no chapter or verse shift in eng-dra, 21 counted error fixes in 21 verses and 1 counted style fix in 1 verse, so all 280 verses match drbo.org word for word. The drbo.org text of 1 Esdras is in the single pin `vendor/drbo/drbo_douay.json`.
### drbo.org chapter pages (1 Esdras)
| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/15001.htm | c90f4ed7171f59d6043ee5d69c214c9bd95d811e41c0b6b0644a5802846a3148 |
| https://www.drbo.org/chapter/15002.htm | 3f52b17c3655d0b88ce4a26fdc864f817bec37cce94e2fda6efaebf07a3e9040 |
| https://www.drbo.org/chapter/15003.htm | 934f2b2ccccf72a8bdb3cea95bc9e46cbbcda13b3f2b966d0e52138ead260eae |
| https://www.drbo.org/chapter/15004.htm | 7b861c5ffd959610510330f60a48072b5cfe04f75e8566046461aa732081f7e7 |
| https://www.drbo.org/chapter/15005.htm | d36f249b9691b3ba8f3edc69e1744814fdd78f4887a587823cda663538ba09bf |
| https://www.drbo.org/chapter/15006.htm | 453d5dedf8889f66bbd4da0267a6240be0688ba2c33cc7053e94302f117fafb1 |
| https://www.drbo.org/chapter/15007.htm | 0177d40dbb9a330f33749d93280f4531e9a317aab45c2b6fd44f56b768fee651 |
| https://www.drbo.org/chapter/15008.htm | 7054fb81d000962232b8aa6d31f915866883923b3babde9e10826b2363604ac5 |
| https://www.drbo.org/chapter/15009.htm | 577ed177ac9c8ed74dab5ef339e79c3955cd2ad6545e782e5bfefa0b1d2b4749 |
| https://www.drbo.org/chapter/15010.htm | 5e13c60ca32d688f944960255a3376bb7cb6c2c6478458c9e939f21ffcc6488d |
### Douay numbering, 1 Esdras
1 Esdras (Vulgate Esdras = Hebrew Ezra) has 10 chapters and 280 verses in the Clementine Vulgate and on drbo.org. eng-dra agrees verse for verse in every chapter. Nothing is missing and there are no dummy verses, so nothing is restored from drbo.org.
### Douay corrections, 1 Esdras (`FIRST_ESDRAS_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one word-level difference between the eng-dra verse and the drbo.org verse; 21 edits in 21 verses.
| Ezra | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 1.3 | Jndert, | Judea, | 1 |
| 1.4 | restin | rest in | 1 |
| 2.48 | Basin, | Rasin, | 1 |
| 2.65 | thirty-seven : | thirty-seven: | 1 |
| 2.66 | thirty- six, | thirty-six, | 1 |
| 2.69 | sixty- one | sixty-one | 1 |
| 3.2 | mall | man | 1 |
| 3.6 | Brat | first | 1 |
| 4.7 | Persians : | Persians: | 1 |
| 4.13 | fail | fall | 1 |
| 4.20 | hare | have | 1 |
| 5.13 | al decree, | a decree, | 1 |
| 6.5 | Cod, | God, | 1 |
| 6.11 | ii any | if any | 1 |
| 6.19 | 0 on | on | 1 |
| 8.29 | beep | keep | 1 |
| 8.35 | seventy- seven | seventy-seven | 1 |
| 10.10 | sine | sins | 1 |
| 10.13 | me are | we are | 1 |
| 10.24 | Telem, and | Telem, and Uri. | 1 |
| 10.26 | annd | and | 1 |
### Douay style fixes, 1 Esdras (`FIRST_ESDRAS_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
1 Esdras follows drbo.org word for word, style included. With both tables every drbo.org verse equals the built 1 Esdras English.
| Ezra | shipped (eng-dra) | drbo.org | count |
|------|-------------------|----------|-------|
| 3.5 | freewill | free-will | 1 |
## 2 Esdras (`Neh`, 0.1.36-poc)
  - `tools/pipeline/data/2esdras_scriba_final.json` sha256 `62c3a056671998527405841d982841b139527df94ac0d564b6c1b4b72880aa34` (2,364 rows, 404 verses, 7,379 tokens, 0 stubs). Every new 2 Esdras gloss id ends in `_neh`.
  - `vendor/open-bibles/lat-clementine-2esdras.usfx.xml` sha256 `6e9fb0fa779874faee465bde3a8ce35b472875867c9a1426b888ed94ad9d8d03`; `vendor/open-bibles/eng-dra-2esdras.zefania.xml` sha256 `04c90ddeb40b49bcac496d113ba2afc10707f3564c19fa5a95b86b4b2d6a851f`.
  - Douay English: no chapter or verse shift in eng-dra, 53 counted error fixes in 46 verses and 1 counted style fix in 1 verse, so all 404 verses match drbo.org word for word. The drbo.org text of 2 Esdras is in the single pin `vendor/drbo/drbo_douay.json`.
### drbo.org chapter pages (2 Esdras)
| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/16001.htm | 81640f27cc987508be21c0388171a2f759117e2d99d39690d06d81a1c62befa9 |
| https://www.drbo.org/chapter/16002.htm | d58dd36629741519f16b5381ef0563931f9f627c4aa4e9071ae9c130ae403818 |
| https://www.drbo.org/chapter/16003.htm | 3d00c76fb68ad7a43c3fdc07dd45fff1f91ef1af94ad7aff7c3618ff310a1e66 |
| https://www.drbo.org/chapter/16004.htm | 2e1271e97402da9b1a3cc8785192e51283037facfdb1fb9de49046d678f00b69 |
| https://www.drbo.org/chapter/16005.htm | 7fec7dc88541775b3798404672f8800375b5c2fbfd7acbbbd94828b30195e8f1 |
| https://www.drbo.org/chapter/16006.htm | 08e3936f527b268c5156f21bcbfb8fd8c110db667072b57a26d3a7af9c3ef247 |
| https://www.drbo.org/chapter/16007.htm | 2a8dd827269ff90eed9acfd086a9405dcf1b1977796ba2f6e1cb4bc261d6d522 |
| https://www.drbo.org/chapter/16008.htm | de213cea5c3fd875705a1bc13051bf825c83eddd62df64661d7a34e53e2f139f |
| https://www.drbo.org/chapter/16009.htm | c77150fd5a3de3c76844ba6558b6ef7d7251020699fffba63c8a45f33da1cc14 |
| https://www.drbo.org/chapter/16010.htm | f945261448b93ad20613e3d96a0de89a05193809c675f86e0f50809049f841ca |
| https://www.drbo.org/chapter/16011.htm | fa47daaa17b48f31a9a9beb3213db4b2dd40dfdb4a2386d4c79ca375a5356840 |
| https://www.drbo.org/chapter/16012.htm | cd7d17a364681eee5f2af6b5530be9faba46b0c33f69312e0750b140e5b9e374 |
| https://www.drbo.org/chapter/16013.htm | e0083b8d0e16c27a166b2db2dc08f426b4eadd20aa9c1cbd89c3d6dfe161f0ef |
### Douay numbering, 2 Esdras
2 Esdras (Vulgate Nehemias = Hebrew Nehemiah) has 13 chapters and 404 verses in the Clementine Vulgate and on drbo.org. eng-dra agrees verse for verse in every chapter. Nothing is missing and there are no dummy verses, so nothing is restored from drbo.org.
### Douay corrections, 2 Esdras (`SECOND_ESDRAS_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one word-level difference between the eng-dra verse and the drbo.org verse; 53 edits in 46 verses.
| Neh | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 1.5 | WI beseech | I beseech | 1 |
| 1.5 | 0 Lord | O Lord | 1 |
| 1.5 | commandments : | commandments: | 1 |
| 1.10 | people : | people: | 1 |
| 2.9 | wish | with | 1 |
| 3.4 | tile | the | 1 |
| 3.4 | sell | son | 1 |
| 3.11 | ,11Melchias | Melchias | 1 |
| 3.11 | Ha- sub | Hasub | 1 |
| 3.14 | Bethacharam : | Bethacharam: | 1 |
| 3.15 | bare, | bars, | 1 |
| 3.23 | house : | house: | 1 |
| 3.31 | dock | flock | 1 |
| 4.3 | said : | said: | 1 |
| 5.2 | Yet | let | 1 |
| 5.3 | be- cause | because | 1 |
| 5.7 | ex- act | exact | 1 |
| 5.7 | brethren ? | brethren? | 1 |
| 5.8 | them ? | them? | 1 |
| 5.15 | sides: | sicles: | 1 |
| 5.18 | be- sides | besides | 1 |
| 6.2 | Rent | sent | 1 |
| 6.6 | them : | them: | 1 |
| 6.11 | Bee? | flee? | 1 |
| 7.3 | mall | man | 1 |
| 7.29 | end | and | 1 |
| 7.36 | forty-Ave. | forty-five. | 1 |
| 7.41 | ,41The | The | 1 |
| 7.64 | re- cord, | record, | 1 |
| 7.68 | thirty- six: | thirty-six: | 1 |
| 7.69 | thirty- five, | thirty-five, | 1 |
| 8.1 | mall | man | 1 |
| 8.7 | end | and | 1 |
| 9.10 | land : | land: | 1 |
| 9.12 | Are | fire | 1 |
| 9.18 | hail | had | 1 |
| 9.18 | blasphemies : | blasphemies: | 1 |
| 9.25 | vine- yards, | vineyards, | 1 |
| 9.25 | de- light | delight | 1 |
| 9.26 | thee : | thee: | 1 |
| 9.28 | sight : | sight: | 1 |
| 9.29 | re turn | return | 1 |
| 9.38 | and because | And because | 1 |
| 10.33 | leaves | loaves | 1 |
| 10.34 | Moses : | Moses: | 1 |
| 10.35 | first- | first | 1 |
| 11.12 | twenty- two. | twenty-two. | 1 |
| 11.16 | Cod, | God, | 1 |
| 11.22 | Cod. | God. | 1 |
| 12.12 | were : | were: | 1 |
| 12.24 | ac- cording | according | 1 |
| 13.26 | m and | and | 1 |
| 13.30 | ministry : | ministry: | 1 |
### Douay style fixes, 2 Esdras (`SECOND_ESDRAS_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
2 Esdras follows drbo.org word for word, style included. With both tables every drbo.org verse equals the built 2 Esdras English.
| Neh | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 7.65 | skilful. | skillful. | 1 |
## Tobias (`Tob`, 0.1.37-poc)
  - `tools/pipeline/data/tobit_scriba_final.json` sha256 `3e053dd7214d7cbb85c0fd48b557cb168f81ab2e0dacef645622f57adb9fe971` (2,100 rows, 298 verses, 5,041 tokens, 0 stubs). Every new Tobias gloss id ends in `_tob`.
  - `vendor/open-bibles/lat-clementine-tobit.usfx.xml` sha256 `476150d899841c8ce0619ea62e646c2e50b6ad988049139d78fa687e2c6a038b`; `vendor/open-bibles/eng-dra-tobit.zefania.xml` sha256 `d784a105c337ee7f6b68033f3e05ba1e6a90d3c65a46b9ce76f0aca6a626f18d`.
  - eng-dra Zefania book number 79 holds Tobias but is labelled "Letter of Jeremiah"; book number 69 is labelled "Tobit" but holds Ecclesiasticus. The extract uses book number 79.
  - Douay English: no chapter or verse shift in eng-dra, 1 counted error fix in 1 verse and 3 counted style fixes in 2 verses, so all 298 verses match drbo.org word for word. The drbo.org text of Tobias is in the single pin `vendor/drbo/drbo_douay.json`.
### drbo.org chapter pages (Tobias)
| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/17001.htm | 0be68f47b9229cc18a52941d9fe303d0ea41ec435c4f33256b217739c843f13c |
| https://www.drbo.org/chapter/17002.htm | fa29ba00b22ca9c638392f29fc3ea6253ae73af5061feaa1b0d8bd3627a92e89 |
| https://www.drbo.org/chapter/17003.htm | 77c062f13fd2383908d523494b1d610a83698d4af84f1b86c827fc0d649802df |
| https://www.drbo.org/chapter/17004.htm | 82335198d39d410f4cc83abd7a0b385a0cf7e4d536518fd83b7fe8bd5fb85a59 |
| https://www.drbo.org/chapter/17005.htm | 34b43a5a708466e6711686dea4f59da3e1a527341db0c19de21657e9131329be |
| https://www.drbo.org/chapter/17006.htm | 4b6411134e9bb0196d3ef5f7a254190f28ad60b7171fcc983e04b3a3413144d9 |
| https://www.drbo.org/chapter/17007.htm | 3810437689b3004a49f3d428dc87b5159c3657c77f6b9a50022985d238339053 |
| https://www.drbo.org/chapter/17008.htm | fbaf906628a9e26ea74591ce960638e9e8723ba678d7c277461718ee6b2e7d83 |
| https://www.drbo.org/chapter/17009.htm | dd60ad52896edc8ac9fcff83df24ce62044d4a0548bb598cf0bcc28a25150226 |
| https://www.drbo.org/chapter/17010.htm | 173da46678d7551223b497ae35b016772bd4efaded1e8103a245faf2ae6edb82 |
| https://www.drbo.org/chapter/17011.htm | 5e4bfe3f815db3e67f453545e5deb4cc17f83b9d9b693fb44715b954bd68b1d7 |
| https://www.drbo.org/chapter/17012.htm | 0f510a8173a92b75c994caf8a4ad042c5f07cb3853304d4ceddce85a6557c1c1 |
| https://www.drbo.org/chapter/17013.htm | cda9793fd0cee76feaa9e2d969d040f5c75db649ad8234aaada5a1d6236efdbe |
| https://www.drbo.org/chapter/17014.htm | 8ca0d1da75ec011721ddd9a6373a1095dde883fd2de5e4f9647d6380cf317554 |
### Douay numbering, Tobias
Tobias (Vulgate Tobiæ) has 14 chapters and 298 verses in the Clementine Vulgate and on drbo.org. eng-dra agrees verse for verse in every chapter. Nothing is missing and there are no dummy verses, so nothing is restored from drbo.org.
### Douay corrections, Tobias (`TOBIT_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one word-level difference between the eng-dra verse and the drbo.org verse; 1 edit in 1 verse.
| Tob | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 7.4 | captiveof | captivity of | 1 |
### Douay style fixes, Tobias (`TOBIT_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
Tobias follows drbo.org word for word, style included. With both tables every drbo.org verse equals the built Tobias English.
| Tob | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 7.15 | fulfil | fulfill | 1 |
| 8.4 | to day, | today, | 1 |
| 8.4 | to morrow, | tomorrow, | 1 |

## Judith (`Jdt`, 0.1.38-poc)
  - `tools/pipeline/data/judith_scriba_final.json` sha256 `4c89230066e17cc6e143ef4cff3ab248a303db55d512a945428fa23614da5c79` (2,587 rows, 346 verses, 6,643 tokens, 0 stubs). Every new Judith gloss id ends in `_jdt`.
  - `vendor/open-bibles/lat-clementine-judith.usfx.xml` sha256 `127ecd864af161b117ca00e963b1dd4c0a847c15303cb1a9ab71ae76596917dd`; `vendor/open-bibles/eng-dra-judith.zefania.xml` sha256 `d7df245f87b80268bbe83c811d9be3c1c5fe4db4389afac3c91a8327df03e37b`.
  - eng-dra Zefania book number 71 holds Judith but is labelled "Baruch"; book number 67 is labelled "Judith" but holds Baruch 1:1. The extract uses book number 71.
  - Douay English: Vulgate `Jdt.4.6` is printed together with `Jdt.4.5` on drbo.org and in eng-dra (`DOUAY_JOINED["Jdt"] = {(4, 6): (4, 5)}`), shifting Vulgate `4.7`–`4.17` to Douay `4.6`–`4.16` (`JUDITH_DOUAY_SOURCE`, 11 verses). 18 counted error fixes in 18 verses and 2 counted style fixes in 2 verses, so all 345 non-joined verses match drbo.org word for word. The drbo.org text of Judith is in the single pin `vendor/drbo/drbo_douay.json` (sha256 `de5e3b323572a875de3961b5b1fca0088a290eb12548d831ead958ce0a3c099d`).
### drbo.org chapter pages (Judith)
| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/18001.htm | 81a22bf8eb6499d7aa49132336a049a0be6d2d830bb81e1fff1cc5b5514d305f |
| https://www.drbo.org/chapter/18002.htm | f3e707b43a78718b106b10769ed9de6eb9dfab0725c7f8deb34d6dca4ba9f462 |
| https://www.drbo.org/chapter/18003.htm | 7d868108b429b50019836d34e89f63623747ad48dd7faa2ca4b2ede9d1f1bd5c |
| https://www.drbo.org/chapter/18004.htm | c2610933c32ab3958ac15c5add93d5d1817ff58758020a60e7530c588c1c4793 |
| https://www.drbo.org/chapter/18005.htm | ab53c4d40e48d2c760510587fe6a1cb0ad08b170d13d2f1d3f1c3eb88272ca65 |
| https://www.drbo.org/chapter/18006.htm | 2b21380ebce5acbd8ba1f3b97b27f76ea352017de4a6737b4636b3e429936e02 |
| https://www.drbo.org/chapter/18007.htm | dbd3af330b8a472a49d985fbc268684b0327cddffa8a9a7d17c757a4c2a80d8f |
| https://www.drbo.org/chapter/18008.htm | 52a6800d9376174b2e4c3f9150b4a23d0177bc2d96f6c368518dc077bc9baeb8 |
| https://www.drbo.org/chapter/18009.htm | 0b4637b19348cc4ddaf9aadaf3f1ec0e74b2a0bbf71219330312d251cbf568c8 |
| https://www.drbo.org/chapter/18010.htm | b2d07da466658109264a8616fe035c07d193d732f3daedfa12e27c19dd255d35 |
| https://www.drbo.org/chapter/18011.htm | 434bf02e7dc119c2322892cf5b3b59aaabcaea0cafd905482bc5631153324490 |
| https://www.drbo.org/chapter/18012.htm | 9259ac04646f453d46fd697bf9505736f178d660833702998cccd1f4e7b6b81f |
| https://www.drbo.org/chapter/18013.htm | a0e58c2cc5b79f4f44cc59185656cbcd844797c729f9bab4b10dca72038ea718 |
| https://www.drbo.org/chapter/18014.htm | d302e3530170c10f5f3cab54122ca831b6eee46b43fb78cf18fcad5032ec86b5 |
| https://www.drbo.org/chapter/18015.htm | b10827c44a5158c6ce30ba6ca21e456805b0a253c659784f7fcd0148dc5fc979 |
| https://www.drbo.org/chapter/18016.htm | a1be173ecff6bc5d0b5477f8b08965f3b0aa87af680823bd2ba6d90c384d2294 |
### Douay numbering, Judith
Judith has 16 chapters and 346 verses in the Clementine Vulgate, and 345 verses on drbo.org and in eng-dra: Douay 4.5 combines Vulgate 4.5 and 4.6, so `Jdt.4.6` is marked `joinedWith: "Jdt.4.5"` and Vulgate 4.7–4.17 map to Douay 4.6–4.16. Nothing is missing and there are no dummy verses, so nothing is restored from drbo.org.
### Douay corrections, Judith (`JUDITH_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one word-level difference between the eng-dra verse and the drbo.org verse; 18 edits in 18 verses.
| Jdt | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 2.17 | cut down | cut down. | 1 |
| 2.18 | alit | all | 1 |
| 3.3 | cheep, | sheep, | 1 |
| 3.10 | tumbrels, | timbrels, | 1 |
| 5.23 | holies are | holies are. | 1 |
| 6.2 | Nabuehodonosor: | Nabuchodonosor: | 1 |
| 7.6 | to he cut | to be cut | 1 |
| 8.3 | field ; | field; | 1 |
| 8.23 | go Isaac, | So Isaac, | 1 |
| 8.26 | we suffer | we suffer. | 1 |
| 9.3 | to he made | to be made | 1 |
| 10.4 | lent from | but from | 1 |
| 12.10 | eunuch: so, | eunuch: Go, | 1 |
| 13.10 | and out off | and cut off | 1 |
| 14.11 | the chamberlains | the chamberlains: | 1 |
| 15.4 | flight ; | flight; | 1 |
| 15.12 | So be it, so be it | So be it, so be it. | 1 |
| 16.18 | rooks | rocks | 1 |
### Douay style fixes, Judith (`JUDITH_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
Judith follows drbo.org word for word, style included. With both tables every drbo.org verse equals the built Judith English.
| Jdt | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 14.9 | endeavoring | endeavouring | 1 |
| 15.2 | neighbor, | neighbour, | 1 |

## Esther (`Esth`, 0.1.39-poc)
  - `tools/pipeline/data/esther_scriba_final.json` sha256 `f28de1a9907c6b1881dcb9d42c90b0d603a4f46829161b60a7c98fcb0d158fbe` (2,396 rows, 275 verses, 5,978 tokens, 0 stubs). Every new Esther gloss id ends in `_esth`. Esther is built last, after Judith.
  - `vendor/open-bibles/lat-clementine-esther.usfx.xml` sha256 `ec12fdec648720ba9cd80593ac25812c78b5c4caae4c561635bc0036cc2cc16c`; `vendor/open-bibles/eng-dra-esther.zefania.xml` sha256 `9d1121aa0a2bf855c6e8e4f0f1428f371c4c1096e2f4d3141533cfe5b8352202`.
  - The Clementine Vulgate Esther (`EST`) has 16 chapters: 1:1–10:3 follow the Hebrew, and 10:4–16:24 are the Greek additions placed by Jerome after the Hebrew text. Hebrew-check notes cover 1:1–10:3 and Greek-check notes cover 10:4–16:24; the base Vulgate Latin text is never swapped.
  - eng-dra Zefania splits Esther. Book number 17 ("Esther") holds only 1:1–10:3 (chapters 1–9 and 10:1–10:3, 167 verses). The additions 10:4–16:24 (108 verses) sit in book number 83, which is labelled "Psalms of Solomon": its chapter 1 is the prayer of Azarias and hymn (Daniel 3), its chapter 2 verse 1 is the dummy "chapter start inserted by amos", its chapter 2 verses 2–11 are Esther 10:4–10:13, and its chapters 3–8 are Esther 11–16. The committed extract joins book 17 (1:1–10:3) with book 83 chapter 2 verses 2–11 (renumbered 10:4–10:13) and book 83 chapters 3–8 (renumbered 11–16); the dummy verse is dropped.
  - drbo.org prints Esther as book 19, chapters 1–16 (`19001.htm`–`19016.htm`, titles "Douay-Rheims Bible, Esther Chapter 1".."16"); `19017.htm` is "Webpage Not Found". drbo.org has 275 verses, one for one with the Vulgate.
  - Douay English: no chapter or verse shift, 19 counted error fixes in 19 verses and 6 counted style fixes in 4 verses, so all 275 verses match drbo.org word for word. The drbo.org text of Esther is in the single pin `vendor/drbo/drbo_douay.json` (sha256 `d3f2c3a4fd39f9efdb8a7094d37f3acb55ea907506b7fc75aaaddef05b76d067`, 472 pages, 13,612 verses).
### drbo.org chapter pages (Esther)
| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/19001.htm | 4b0a39839863ca1ad782222ad8567b8d76b02ecdc14081d7e181c30df5335325 |
| https://www.drbo.org/chapter/19002.htm | f0bef50978ebe81c4b9670966dec88327c62b009af2a2b66ceabac56dab9a8d8 |
| https://www.drbo.org/chapter/19003.htm | 6842f7a07ec145066de8870bdae201b51c93b4f318a6bef18549e99198f78128 |
| https://www.drbo.org/chapter/19004.htm | daed116c9377dc83a2c8ca7991098eba0e711423597efcdc4738dba656acad1e |
| https://www.drbo.org/chapter/19005.htm | 65bb75a6ed21d5a84825932464cda16816df35bee092f0b4af82e90ce6248eea |
| https://www.drbo.org/chapter/19006.htm | 2adfd3d00d141b21ae1b391f6766900a791847e979cb9956a0c5f3c1d2912437 |
| https://www.drbo.org/chapter/19007.htm | 6f3dcabbef8f8b38d9eab0b634e46a069b15b528781b562f758b5a92b9321b1a |
| https://www.drbo.org/chapter/19008.htm | e9ffb489ca7566a7ced7bb5e0ccd3339bb85d0a525beb470a1b1c82a72036ea6 |
| https://www.drbo.org/chapter/19009.htm | 1f5dfb88d02a7a284c10012e04c520228e947d091d3a531380b10bfc8f99ea5d |
| https://www.drbo.org/chapter/19010.htm | dc25bdb865560ba2717c2b33433a87d3bea8d083845d5f2431931ddf67ac1e3b |
| https://www.drbo.org/chapter/19011.htm | 1eee8defdc4773863e2e2f49399b53126f95e154cbe6f3b2a493465461c4050e |
| https://www.drbo.org/chapter/19012.htm | e53717a8bf01542aa0b77919de9c63806ca9a17d8afc99cb291b228b4396ea79 |
| https://www.drbo.org/chapter/19013.htm | 53acc402eb0f6d3a8a3e050e384ba5f5e068bee9641b513e12ed5b6ecb10dab0 |
| https://www.drbo.org/chapter/19014.htm | ca372b9ec93248d93650dc58d717ff252eef1b7575ccafe582b61f59ebccf70e |
| https://www.drbo.org/chapter/19015.htm | 83622e74176a2675f260cc30963adc5f164571c122dd0bc1b84966e9345770a8 |
| https://www.drbo.org/chapter/19016.htm | 873a1072d49bd03c92619567c5ba66f4153b74900473b41807322d738c594166 |
### Douay numbering, Esther
Esther has 16 chapters and 275 verses in the Clementine Vulgate, on drbo.org and in the joined eng-dra extract. Numbering agrees verse for verse in every chapter. Nothing is missing and there are no dummy verses in the joined extract, so nothing is restored from drbo.org.
### Douay corrections, Esther (`ESTHER_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one word-level difference between the eng-dra verse and the drbo.org verse; 19 edits in 19 verses.
| Esth | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 1.13 | Baked | Asked | 1 |
| 1.14 | him :) | him:) | 1 |
| 2.1 | done end | done and | 1 |
| 2.11 | werre | were | 1 |
| 2.14 | re- turn | return | 1 |
| 4.8 | en- treat | entreat | 1 |
| 4.11 | ,11All | All | 1 |
| 4.13 | king a house, | king's house, | 1 |
| 8.6 | how call I | how can I | 1 |
| 9.15 | ,15And | And | 1 |
| 9.16 | were Billed | were killed | 1 |
| 9.21 | ,21That | That | 1 |
| 11.3 | had it dream. | had a dream. | 1 |
| 13.15 | be- cause | because | 1 |
| 13.17 | 0 Lord, | O Lord, | 1 |
| 16.1 | twenty- seven | twenty-seven | 1 |
| 16.4 | re- turn | return | 1 |
| 16.23 | fidelity : | fidelity: | 1 |
| 16.24 | and disobedience | and disobedience. | 1 |
### Douay style fixes, Esther (`ESTHER_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
Esther follows drbo.org word for word, style included. With both tables every drbo.org verse equals the built Esther English.
| Esth | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 3.15 | fulfil | fulfill | 1 |
| 5.8 | fulfil | fulfill | 1 |
| 5.8 | to morrow | tomorrow | 1 |
| 5.12 | to morrow | tomorrow | 1 |
| 9.13 | to morrow | tomorrow | 1 |
| 9.13 | to day, | today, | 1 |

## Job (`Job`, 0.1.40-poc)
  - `tools/pipeline/data/job_scriba_final.json` sha256 `3786e37aea966c5fb7e75136bbef035bda5ab942aeeff8168b47df880864721f` (4,215 rows, 1,070 verses, 12,567 tokens, 0 stubs). Every new Job gloss id ends in `_job` (or `_job` plus a number). Job is built last, after Esther.
  - `vendor/open-bibles/lat-clementine-job.usfx.xml` sha256 `762e22b7339ec3a6cc29c228de0a0aee09d168c06fcac64d5903e63977c90002`; `vendor/open-bibles/eng-dra-job.zefania.xml` sha256 `83761be0dc828a0b4fb1e07a41f2e5c51b519127e511dbc6ada5260cefaba999` (eng-dra book 18, "Job").
  - The Clementine Vulgate Job (`JOB`) has 42 chapters and 1,070 verses and is Hebrew throughout. Hebrew-check notes follow the Hebrew sweep (23 applied "Latin is broader" primaries, 3 chesed tokens kept as "mercy"/"of mercy" with a note, 14 UNCERTAIN, 4 translated names, and other noted rows); the base Vulgate Latin text is never changed. 1:11 `benedixerit` is a future perfect and keeps the note "Future perfect.".
  - drbo.org prints Job as book 20, chapters 1–42 (`20001.htm`–`20042.htm`, titles "Douay-Rheims Bible, Job Chapter 1".."42"); `20043.htm` is "Webpage Not Found". drbo.org has 1,070 verses, one for one with the Vulgate.
  - Douay English: eng-dra has 1,069 verses. In chapter 32 eng-dra 32:18 holds the text of Vulgate 32:19 and eng-dra 32:19 is the dummy "dummy verses inserted by amos"; in chapter 39 eng-dra 39:34 holds the text of Vulgate 39:35 and eng-dra has no 39:35. `JOB_DOUAY_SOURCE` remaps Vulgate (32,19) to eng-dra (32,18) and Vulgate (39,35) to eng-dra (39,34). Vulgate 32:18 and 39:34 have no eng-dra text and are restored from drbo.org (`DRBO_RESTORES`).
  - Douay English: 163 counted error fixes in 145 verses and 1 counted style fix, so all 1,070 verses match drbo.org word for word. The drbo.org text of Job is in the single pin `vendor/drbo/drbo_douay.json` (sha256 `c85c8206d92795a6f4eec73d9f1de2b84288718150437591b13f591ce669b3e7`, 976 pages, 18,902 verses).
### drbo.org chapter pages (Job)
| Page | sha256 |
|------|--------|
| https://www.drbo.org/chapter/20001.htm | 4a94cb9b9327e88ef035f8cd05fc0479f309d18a63138ca027bc89ab622b4c3f |
| https://www.drbo.org/chapter/20002.htm | be3d25f9407f27ff173f82164ee9abebb96bac78122268ad0005c734ae7f5daa |
| https://www.drbo.org/chapter/20003.htm | 4ccf60de84b7c9beebc8f7eb214286edb0d26ad814c5ef80fd97f882f9441665 |
| https://www.drbo.org/chapter/20004.htm | e6faa14954b7446d860f2a72321cd8088939cdae405ad090146857d189f1a67b |
| https://www.drbo.org/chapter/20005.htm | 32ba100c40cd431d52e66f1e5a32a3a8566ca9c5c978f11254af093c035e009b |
| https://www.drbo.org/chapter/20006.htm | 57fee019f8bdca45b334207b5fff5693198ed880b9f442d167ba296303bb0ed4 |
| https://www.drbo.org/chapter/20007.htm | 5f2a538afd0686e8ab7e5ddb7ce0da08b797ffcb4ae36d101c516eda9afbdd70 |
| https://www.drbo.org/chapter/20008.htm | f1c0b410a3ecdb579d830360efbaf2d2c01fbcca809b8af59e0feb08620b9186 |
| https://www.drbo.org/chapter/20009.htm | a7107cfec4deca18512a3fea7bf13bbffcdf7d3721d1a478e687df9d4412559b |
| https://www.drbo.org/chapter/20010.htm | 727b123458e73c84bb261fd7dd62794528cda717cc93448114a84f26442db3c4 |
| https://www.drbo.org/chapter/20011.htm | c9600363c79d7c7f13831624edbfb6645cb824ce89b738015c9cbf415f388802 |
| https://www.drbo.org/chapter/20012.htm | 2d92ad207b89595617bb5425cd80409a1fb502b5b9bab483f27eb8f186784812 |
| https://www.drbo.org/chapter/20013.htm | 155674b15a8fa00383acbd0826028ecee2b412863cebbb154eca7e83fa4bda34 |
| https://www.drbo.org/chapter/20014.htm | c0c4b27c14d7dd2c076216b2ec95e59ed6e5c24b70ec6bd130b9e2a697001b69 |
| https://www.drbo.org/chapter/20015.htm | 3d00e9d5d2c3e157de02815a6088eb4dc41cf76c054f977f5932175d8f332af0 |
| https://www.drbo.org/chapter/20016.htm | 86082098d4402e4c62472629f41ac149dae1a3dd633404086ea235a6e50c751e |
| https://www.drbo.org/chapter/20017.htm | 4d061e8ed28666121f3d23b784afaa6b56d4d199fb44ece86f582209edbfc84e |
| https://www.drbo.org/chapter/20018.htm | e15b9b09f64a9c901dbf5b10f34e18ea740f2609c1f6d52de392ef3e19886cc1 |
| https://www.drbo.org/chapter/20019.htm | 1458f866d26986aa1d555e0d666d6c369e2c633d3f433445f2d556268816d89f |
| https://www.drbo.org/chapter/20020.htm | 720baaa728eca299cd25373da04c679feba9e0941307ea4381e603aaf2db28cb |
| https://www.drbo.org/chapter/20021.htm | 1745b98b4841aac19f40e9ce1d50bdb88db8fb8e1fdfeef05dfca4b73666ae61 |
| https://www.drbo.org/chapter/20022.htm | 61c2dbdbe22e36b6bf1e5c788d68e24c4350821be017ee2d5036d12e07e2b3f5 |
| https://www.drbo.org/chapter/20023.htm | 576b4e290f55e425e87d900569d0f328c5b29ba97dcf8d8e45411002d496abfb |
| https://www.drbo.org/chapter/20024.htm | 0df255fd227e49985348e8cb41194ea57ca99b6fc65e222cf746abc6f46b6f7e |
| https://www.drbo.org/chapter/20025.htm | 552d02c898e9318b1d8751c2c6a55508b5dc73566bf153f723da09e1a5572bfd |
| https://www.drbo.org/chapter/20026.htm | ce806afd19f8dc0342098493bb7b0beee07326ad02cfc8b555ab0f2613b22ec2 |
| https://www.drbo.org/chapter/20027.htm | 59c3a2e2bc5291f4f85894fea0b927fd07a56f7be23d37295baaa69dab8778d1 |
| https://www.drbo.org/chapter/20028.htm | 48c6016c6820ac476a627c616e911e0a88a06d7c3ea09b8c3b0119498503fbe6 |
| https://www.drbo.org/chapter/20029.htm | 2f979ab2aa557634a5b7cec2f8189d7197f720d388e6922f2a28a64585fae8a6 |
| https://www.drbo.org/chapter/20030.htm | 3a0aef698d869271fb5bcc05110dcfc8962dec80bf5ba84cb08dc16a3c2d1b93 |
| https://www.drbo.org/chapter/20031.htm | 32957e2dfbd214f95d8572a26fb353191fcb963e007512c0793cd046ee9e7637 |
| https://www.drbo.org/chapter/20032.htm | de1aec456f47fc320f420596b99853eba14a22dcb73f74477427e81c334e502c |
| https://www.drbo.org/chapter/20033.htm | 0a252c9d1f7e580d3d0f7d6aafd59e88dffbf5b9612dec2ac0ffab05849da300 |
| https://www.drbo.org/chapter/20034.htm | aa295a30519d6bbdd85e8830c8c056dad0a87a925d7623947d81ddfbf688a1fa |
| https://www.drbo.org/chapter/20035.htm | aa9001cb42f7bb7da2dce115c1c2bf55bbf5dcec2c864e5350993f3a1000a3bb |
| https://www.drbo.org/chapter/20036.htm | 4cf7f37ffec4a7f43012de3bd128a9084634b587826262dd35006e050d373d9c |
| https://www.drbo.org/chapter/20037.htm | 5151fb6d5cd97e55bb690ca7245c53be802a358a17a18fce13f1051c993e06c4 |
| https://www.drbo.org/chapter/20038.htm | 7c64bf35e0bd4470557c1fef60a7984065123eb8bf2a342d112577b89239e384 |
| https://www.drbo.org/chapter/20039.htm | 89665a52151500774374f4c85f4dd743d4778821f318273b9c12d49082fd50cc |
| https://www.drbo.org/chapter/20040.htm | 76bfbe8ea8b016781251d0f57ba97d554e6da12ea39322755de03e6e8681e5f5 |
| https://www.drbo.org/chapter/20041.htm | c3e60c7e0135e5515a4fd72641ce2ca61a93eb8e1723affeb058c810f0649e25 |
| https://www.drbo.org/chapter/20042.htm | 6cf0e17a4b4e1f62ce2875a010c6a5dd27eec25c8807bf09e7a5371a7bb2a547 |
| https://www.drbo.org/chapter/21001.htm | 95be3d5b7cb8d14047bd5b3759939643728a2d798d3fb9ed648a50d12d0d0e34 |
| https://www.drbo.org/chapter/21002.htm | c1d20b26eefac1041e69a2504a1f57e336b77f64107d5986518748e8495e4268 |
| https://www.drbo.org/chapter/21003.htm | 892b45e7ad4ea2ebcb2532500bdaf4a054587a855bdb28f2192b230ac5e3fe8b |
| https://www.drbo.org/chapter/21004.htm | cf99f1940cb5ba23724124b1f629c234ee1d8743afdb7cfb2e4ac88d7cadd8b9 |
| https://www.drbo.org/chapter/21005.htm | bbf2f32cc602c7192b799eee6185f2a2e668ad9a4c79b4ca681c3605a19c48f2 |
| https://www.drbo.org/chapter/21006.htm | 0c60f1d8dbe0fbec26e80133545fd8ed27b4e8ec6209b8b3b3dc3c417f4e1561 |
| https://www.drbo.org/chapter/21007.htm | 7d9e6715926a63b5cc925f7b386fc0039014328761b83cf3fbb44435f76fe38a |
| https://www.drbo.org/chapter/21008.htm | 91589dc1bf41d91af7be5de7b340e4c9f501e8d946c1cde07033633b02ff8ef0 |
| https://www.drbo.org/chapter/21009.htm | 495fc2f2036c82190899c911c373f17b7504e100fba865dd17852738fdfbe85b |
| https://www.drbo.org/chapter/21010.htm | 15befe539d39635acdbea7616f01e14ffee6f0c41d9a9755b3b638a4c1137ca7 |
| https://www.drbo.org/chapter/21011.htm | 57af4359feb94ece0184b8f824ecd3877a0ae48ce5c3ddead462d4e2d4540fe2 |
| https://www.drbo.org/chapter/21012.htm | 52d610a90b9160cfc8978812f6ed2eb1d57c3fbfb3b59f7176836e2bee3814c4 |
| https://www.drbo.org/chapter/21013.htm | 6b38f4d6cabb52e2a7fc2aeb4950e8f70d90814211d4cb8d81889e4ada527b6b |
| https://www.drbo.org/chapter/21014.htm | ecf0b7affcba52199233bd2f41ecd38f2990e2a1a93b22c153ffcd8463ed5cf1 |
| https://www.drbo.org/chapter/21015.htm | 2834aaeeb6279438b8c4c7873b659ebafb345f52ff04de60feda85323b9830eb |
| https://www.drbo.org/chapter/21016.htm | 996435883f2eda1418fc8c2f578d5d48c8bc502279430af6598fab6463cab473 |
| https://www.drbo.org/chapter/21017.htm | 536f53cf497f0befca6bfc799ca6723098bc7b05e2d7783de55418a2beae538f |
| https://www.drbo.org/chapter/21018.htm | f1a25b791ac4802ad9cb1bcfe0322ec0f4c9c876966502234755c60be419417e |
| https://www.drbo.org/chapter/21019.htm | e294d28b9abb9e46162724aa6bb6657321ed087eab385414e013e1d9d5cb213f |
| https://www.drbo.org/chapter/21020.htm | 3290a82ad4b1876d1c668b28840b28df30b812437b6f583e93fe4863fc2e0200 |
| https://www.drbo.org/chapter/21021.htm | 7e9f340dd10dc99a4ebcd7bec64d3db37336935df87ebbe57bb7975fd4107454 |
| https://www.drbo.org/chapter/21022.htm | 4a638a131e4d2d19b287438104e59caf4297be536808178bfb24915656f4fcaa |
| https://www.drbo.org/chapter/21023.htm | 8cd7c71996b8f1a5e58be80dbcaffe71225cfe7920dfe90c1066caa637653070 |
| https://www.drbo.org/chapter/21024.htm | 43ef5965e97d674646e47b6009651a874fccec25f4e903f23a33092c9a704437 |
| https://www.drbo.org/chapter/21025.htm | 68a95eda364b14df91d64d2b25bbbaa5eed933116a273e236d704c3264c4e463 |
| https://www.drbo.org/chapter/21026.htm | b231e52a5c21eedd2939c8e04c8fde9d91e42c122cdc4afaff8edb20e31f98c1 |
| https://www.drbo.org/chapter/21027.htm | 8bbe7498f0c596625eccbd5e41fb12491a3f191a798d626d9f2ac3dedfbfc945 |
| https://www.drbo.org/chapter/21028.htm | 2a08f5fed186e1041574ae9585349d31e149a99d748fda8acf2117f331b2d6e1 |
| https://www.drbo.org/chapter/21029.htm | 6a78204585e60319ccd38fd4c77fc1e5041cc6f0f2ba2d86255ca9ed2b1a112b |
| https://www.drbo.org/chapter/21030.htm | e3a4d1f6f89039f0d05e743c73966c012a7ce03784fde0565c8e8163c0321bda |
| https://www.drbo.org/chapter/21031.htm | 9183b571ace6914a81c6b241ec039adf0cb16240ff669fcff2f631d7828a7802 |
| https://www.drbo.org/chapter/21032.htm | 1f18a61aa228e5cdf65f4559fced9feba5db8d73e56a74ca40a8214092be98a0 |
| https://www.drbo.org/chapter/21033.htm | 6ca02760a39f13dd5ab28c7bb183203f4e937cdf3634e18e47ee6f96ad097497 |
| https://www.drbo.org/chapter/21034.htm | 91c1110082f3bb59da75d4e0d580ca125f393149879934264ebe7159d4a14710 |
| https://www.drbo.org/chapter/21035.htm | 136998a7d4bdaf5352808cd3eba4077d6cd05547663cfb32e830850f6238ac0c |
| https://www.drbo.org/chapter/21036.htm | 849e455a233ce5c9b21cc3855d5b91ac155cd5a672b0d68c4ab91979b75568dd |
| https://www.drbo.org/chapter/21037.htm | 812010bc7e705c4ff3bc7f2912f966117c84a2d6cdcbbb37f79e7648de986eb6 |
| https://www.drbo.org/chapter/21038.htm | b5de2f8b1a2c8e446ae6e58d85b2c533d366523a23285aa35e95caabfe1fe09b |
| https://www.drbo.org/chapter/21039.htm | 58ff578caec956ee3d1ee8dead80a747d319fd724c55ab9763f83f79c151405c |
| https://www.drbo.org/chapter/21040.htm | 0be0a79ddabbfe35eb9302516861aa758b45282ff173c603490efa9b49e9634c |
| https://www.drbo.org/chapter/21041.htm | ae19643bff8d919dbeb8465893659bf9ea5ed1ed8f09ef83cea282f8c5fc097e |
| https://www.drbo.org/chapter/21042.htm | d6e0b8103e2628a24fc7b6b83e50fa59ac764e44bacfe128449f51827329a524 |
| https://www.drbo.org/chapter/21043.htm | 5eecbf9c606417c5e26a84aed7d532d0736a5a629ad9167920154c90a6e3964e |
| https://www.drbo.org/chapter/21044.htm | 217b634f7595a74c75137edbb73b83101f1a93c348b5d935d09721ecfd6ca927 |
| https://www.drbo.org/chapter/21045.htm | f8d09e0f4747701c5491777e9bea1c2326cf1079acd3395b3cab0f96782c5fb0 |
| https://www.drbo.org/chapter/21046.htm | a9fbd513d93725b3bbe7efd3adf26c91a76055be49aba39bdbdd72813406d3b3 |
| https://www.drbo.org/chapter/21047.htm | 26c1c43f1216273d03c6dcde0cc90b35c0b4314045dbc6b7591dbab6fae42618 |
| https://www.drbo.org/chapter/21048.htm | 40245b427566a7c805d6bbabea6541f0a89d90c7ac0e0edb526cef2099505c67 |
| https://www.drbo.org/chapter/21049.htm | 0b654e3213e466a2fa515f66dae4f305a3eb742311ad3e9725a47ec8c88e9329 |
| https://www.drbo.org/chapter/21050.htm | fc1aec4f5a18ae56734c411c35feab356c3bee04647fc958780f9441aea7d87d |
| https://www.drbo.org/chapter/21051.htm | 6ec98964f124ec9a63cf59e177ea9ea067b9d5ae78c499468d3ab7dc1c31aa91 |
| https://www.drbo.org/chapter/21052.htm | ecb820fa0141492c1ae558d7514bf6798e2f2aedf4a2ad8cd00e4bd412974c16 |
| https://www.drbo.org/chapter/21053.htm | e6dd22b22a02710857d48b8a9e92d33695151ecedb4ba299145cdfea7489f188 |
| https://www.drbo.org/chapter/21054.htm | 6fa7091bbcebc01c26493a26841a703d8ebb029e5552d66bedc3fbee8bf5d3e9 |
| https://www.drbo.org/chapter/21055.htm | b52f3434b8252ddfcda1c1bf1288070579276889aa98f7b3e7c37417d85c17c9 |
| https://www.drbo.org/chapter/21056.htm | b65442c765a1560deca93dcea0246fedcea3b203f3c1eb6050c970f4cf367148 |
| https://www.drbo.org/chapter/21057.htm | 4e8088203d4e7e55ec57505a36d8eb666cd143a83b7013b4a4ffed129a7883ae |
| https://www.drbo.org/chapter/21058.htm | c0573b9539db09449c50e643c3c1a4606efdd1245f7f8020646510fb2ec88e2b |
| https://www.drbo.org/chapter/21059.htm | c0f6c5c7ffa4597d945f178a7ff18f64bd13808a45275a23bddeb5158bbc8062 |
| https://www.drbo.org/chapter/21060.htm | 6ad9fd4addc6a7e78bb8c38597c42cfe50a8fc3e138e25c01d17b2a50534722a |
| https://www.drbo.org/chapter/21061.htm | 1ec3ee99944920005de8613cb60e2b7f2b2bb74f52b3416d2617f10545aec480 |
| https://www.drbo.org/chapter/21062.htm | 611a20dde4763b1fc464fe45b05f9964be1e6c5767e7acb22c5228930a9ff0da |
| https://www.drbo.org/chapter/21063.htm | 5582d875a80f6fc4faaa5948dd00740be2250bef8be18254156b593ad50d6dc9 |
| https://www.drbo.org/chapter/21064.htm | f7b3fe61f53ac2f77d10ff4241183217f8f5f058177ac33454fc93b777e4a8f7 |
| https://www.drbo.org/chapter/21065.htm | fa695ff7dd715dc4174644f93d0eff501028bde9431712d85e4b1a9562cf7015 |
| https://www.drbo.org/chapter/21066.htm | f1cb32b2b3121f6ae941c89328ed0d2c77798be90895a34b52aa49d2e6f14506 |
| https://www.drbo.org/chapter/21067.htm | abb7263ca2c2112463b487f790014878f281046d9abad8d08df5499e598986c3 |
| https://www.drbo.org/chapter/21068.htm | a7d67642bdc43fdeeea7801798d0c136bafa7a4f6c416e5410e9bcf66b13622d |
| https://www.drbo.org/chapter/21069.htm | 2b35adad36de0432c8fca9a6972ad25794885dc0c7ce0618f33a2c468e99d229 |
| https://www.drbo.org/chapter/21070.htm | d0915cea9a2798c1df7d90b05ce24caf9f7a2a7efad65d59a0031091d5f2dd34 |
| https://www.drbo.org/chapter/21071.htm | 43f016a87d7e48eddc0c4f39299c24a7ed46747310aedb04f3e8cbb4d0131294 |
| https://www.drbo.org/chapter/21072.htm | b0cdc7dbee3a73acf35863477eaac12269433889edb0176204390e51e883f1c2 |
| https://www.drbo.org/chapter/21073.htm | f1cf173422a190ec52a209c17ef94026a4edd3412bafeecbfa9c5a2990c524ff |
| https://www.drbo.org/chapter/21074.htm | 502e19946d97be75d342123bc4531e825ecf9620c8e3af9204d7182df2772cec |
| https://www.drbo.org/chapter/21075.htm | 79341b1e40602051aced1318014b86bd7b1c42ecfc57f149a7d88b9f76977156 |
| https://www.drbo.org/chapter/21076.htm | 67f3601385a3e761e174dcec0815ae44f8d0dc9b757c01eb43c293eeeb1902fb |
| https://www.drbo.org/chapter/21077.htm | 2a56b7630ec3ce04a6478f77d52a7e1ecf1baf565a8bef620a570da1c92b6f57 |
| https://www.drbo.org/chapter/21078.htm | 8296a315b1a66fd53ac205cf41a5ff823fece5fe041b4da59ad78ddedd21cac8 |
| https://www.drbo.org/chapter/21079.htm | e3c40238165e8a64f87ef14f827bdb514c56ee565321bd886aad87c30322582b |
| https://www.drbo.org/chapter/21080.htm | 76a908701c50229797614ed5df1218784e4832fe54626e5d4a5d16c54e9b6bed |
| https://www.drbo.org/chapter/21081.htm | 87230ed553508d9eecd3d813b2eab4c9903e00615163c7338bb0d15279fd70fe |
| https://www.drbo.org/chapter/21082.htm | 09753745209b332924b0176276036aed5bf8d8a72fa7c3991cefad3cbe58def9 |
| https://www.drbo.org/chapter/21083.htm | 8ac07faa420929d73c51ea352702d4d5b7a0216f601ade7e9d27f2294cf6c4c2 |
| https://www.drbo.org/chapter/21084.htm | cb618b8e4147068e53a5d5540f98b9720d81e47e4c3a24fa7e78a0c661fcec9f |
| https://www.drbo.org/chapter/21085.htm | 94f046c05e51e74e63812e11f83d97ba4aca75204ddf3a5a1717fe7f5c161617 |
| https://www.drbo.org/chapter/21086.htm | 17f5cb48c59650c9d22c5466287432f37c17580b880fbd2210a2572e01c12da1 |
| https://www.drbo.org/chapter/21087.htm | 196cb86b4141a38ef20a03ee97ff4c22e7ee4439a4116635af479c06e6281698 |
| https://www.drbo.org/chapter/21088.htm | 03628a18636fbb3e0a8dabfe9ba399e95b72aa751f9c165362568dd2ccc006c3 |
| https://www.drbo.org/chapter/21089.htm | 87321a4ce7deea644692f2d2e0b87ffbd00a1fbb8aea8c7ff72c353c05b18904 |
| https://www.drbo.org/chapter/21090.htm | 6b03f96080bac86ba6308ce60c8178a537ca0298160f8145a86fcba70a52fc84 |
| https://www.drbo.org/chapter/21091.htm | 96dfbcef9cefd575f7176f6bd2bb2fd8453bb405f7efb6dde016183cd26610dc |
| https://www.drbo.org/chapter/21092.htm | cde5e9b87d47de05eac1d7efea1c41da7880f1060f7b28ba279d02a5d0bfa6fa |
| https://www.drbo.org/chapter/21093.htm | 8aee20a5380a76e86683d51221e417f62646c7af013bcf5e15b54497e50fec05 |
| https://www.drbo.org/chapter/21094.htm | 263483378c1f94a29f3526f9170f09b996c144fa3c6e723ed6861d9b6c798cb4 |
| https://www.drbo.org/chapter/21095.htm | 59a141854f9312b6ffb4465e97b1a9d2a8cec3dd83ecbbd3e93354381bfe8601 |
| https://www.drbo.org/chapter/21096.htm | 7781a2f016f22ea58ce45b2da9a9db7277ab66fc261ef5a9ba8bf988e411781b |
| https://www.drbo.org/chapter/21097.htm | 7891a97e00ac5bbdac4462ef57d65e8aa3646079b72653a386a3a9c4746d0899 |
| https://www.drbo.org/chapter/21098.htm | 1d2df35d2db2afee04bbc90b70be265c131cbc00f336f88c019f70cd5bd8b047 |
| https://www.drbo.org/chapter/21099.htm | 8bd09dcd177a2560ed60ee55f1e19ae53a1e0c235b5d4407bcb7d3896db49fd8 |
| https://www.drbo.org/chapter/21100.htm | 921d5616a12b9719c60ac78cbcb205243a306539cbf7c916a0737c77bc2b3c1f |
| https://www.drbo.org/chapter/21101.htm | d9405b62ea2fdaeef3ff8bd4e6753bc49d8199e355fc9fef003285e9a9f18a5e |
| https://www.drbo.org/chapter/21102.htm | 0dc6c630692ded2470122d53bd326bbc3a4948da766adf11257b3105bbdf65d6 |
| https://www.drbo.org/chapter/21103.htm | 0eb184ebf52448b1f3cb660a7972bd6c76c1699cf759420ab733474d357df336 |
| https://www.drbo.org/chapter/21104.htm | e05a0e4011747419ede591adb3e06d209b3c360bea0c797da07af32b9c4e9a32 |
| https://www.drbo.org/chapter/21105.htm | f692b55c28e485fc2e858f3f420620ef30a9b4b713717acf5b30c9161c766f62 |
| https://www.drbo.org/chapter/21106.htm | 4188d979fa64a1aa6720452e413685031b2a03e2ad9580b318edb785067c4108 |
| https://www.drbo.org/chapter/21107.htm | 4e95aab372be4b9ca0c15f8849e783a31293e8abfe2b9f985b5141fdd3e53c60 |
| https://www.drbo.org/chapter/21108.htm | 07ba8b04600af160daa6a7b0e1845b6dbc9a19e2398de32f0a733bca7e090826 |
| https://www.drbo.org/chapter/21109.htm | 8bd10bcc900fd0e393bf22ce6ab014664df5ae1efe272772ffdf6f53c074fe56 |
| https://www.drbo.org/chapter/21110.htm | 95e114ccc02178c5031c3a9d8fe4024e736e7ec0ec6fc2faf009d3f2f5cef3e4 |
| https://www.drbo.org/chapter/21111.htm | a535019e9f1260e8cfa367beda5d6a276bcb6d74a9bd6a7fcc40aacc41842b4d |
| https://www.drbo.org/chapter/21112.htm | 346154ac3f995727077ba1d6eb310523c1b80603520ebbd60dce220c50c83304 |
| https://www.drbo.org/chapter/21113.htm | 4223e6f7d0585e96aef23baf78f07ed1c150b83841e48f3e1b9fa4ca75ec179f |
| https://www.drbo.org/chapter/21114.htm | fd4d7fcec8fb1cea2df70bb7f99e33de5b3bd51fbdaa5e858da64ff05117a0f4 |
| https://www.drbo.org/chapter/21115.htm | 85cb13253f7e3b25d2d8fa0593652ff4b5cd4cd93bb4298610423714aa931980 |
| https://www.drbo.org/chapter/21116.htm | 0f3479f921134055eaa865b7eadceb54f33c6614f97c0c508cfee008259de5dd |
| https://www.drbo.org/chapter/21117.htm | d902fa705ae420bf48bf017986f0ade01b5a9eda51d84cb085495cada397d05c |
| https://www.drbo.org/chapter/21118.htm | d3f1688bfa2a23cb6fc7c498b48de4fee13e8609c3fa0723226384eb58c2189d |
| https://www.drbo.org/chapter/21119.htm | 1e71be6e295507b8d85a76beb8b3d1399874bb3a0b0a71b064f42202a0a292b4 |
| https://www.drbo.org/chapter/21120.htm | d562bb120fdeae48288cf814fbaf6252f72e189cf34370d25a86ee17d886d1b6 |
| https://www.drbo.org/chapter/21121.htm | 98437daaa7610ba416f59db380e769ffa561d3a67ce9edc2eaad83b39d5a157b |
| https://www.drbo.org/chapter/21122.htm | a7a4c90d75102a5ef1e3b7e91a63be8fc5b14b4c776051577928ad34783579ab |
| https://www.drbo.org/chapter/21123.htm | 8cd83e4a1e7a9da9dbf18c8bbc54e191fc276e8fc1ee0513a551c0398044f1a5 |
| https://www.drbo.org/chapter/21124.htm | fe543aa68ff831472fb4ff211cecc6d2e87e4c2cde4a4e7ed370a0fc9ea06408 |
| https://www.drbo.org/chapter/21125.htm | c19637e664a584c861d0c0a327d430b24d1f075314cac31019c20432d4c05bb7 |
| https://www.drbo.org/chapter/21126.htm | 3ce9e1ee2e83464ac997a097213ff209d1ee2453d8eb11fbc1a9ed64a0580565 |
| https://www.drbo.org/chapter/21127.htm | bc11407a22b3df1c02845e1f84676035ba4388a3a4952c28846ee77cbc403646 |
| https://www.drbo.org/chapter/21128.htm | 55b4f0a6b641827c0d9a5b7b8400cc02b226d67a5f5255973e924e31075324ca |
| https://www.drbo.org/chapter/21129.htm | a0cf37d754eea3562ae2553f975e929c385843a717b6bc73d717b4b1df9766d0 |
| https://www.drbo.org/chapter/21130.htm | bf0e72b975f5d2b9ac224467587957215094da6c90903dca8477d8fa6c4a1bf6 |
| https://www.drbo.org/chapter/21131.htm | f2636799ad725835d8a262103f541d5a0a06e8dba2534940a4f03e2187204169 |
| https://www.drbo.org/chapter/21132.htm | 352a969aca5e4d5a9c7d2dc0f24a004553e1b8905c9ddebbb07fcb35afd85974 |
| https://www.drbo.org/chapter/21133.htm | b4489e116c1965cc8fde12c9645b75890d4e76e42748cdefe1fe5a87e3d1c21d |
| https://www.drbo.org/chapter/21134.htm | 8587c96db55452d15f136b853c0a8d6d64f0396c830f3019809ff4f45460b8d9 |
| https://www.drbo.org/chapter/21135.htm | 57c15fce5cc7b174224be42c4befdbe6f193856d3be253238ab179fea04279ab |
| https://www.drbo.org/chapter/21136.htm | f839b72714c80d90dd936462a82ae555d82634e19f0524a3b349291b147feae2 |
| https://www.drbo.org/chapter/21137.htm | c8c39db9fbfbc4924e4a48b110bde7d711c8be7c3c11e9969f8e2da2df793a3d |
| https://www.drbo.org/chapter/21138.htm | e0a94bc6c284b8a4aae97e1aa264055f5022b558cd8d9ad1c39754ad73d8518b |
| https://www.drbo.org/chapter/21139.htm | 9a2e52d20b7fb4dae415bbaf8f6995dd535a9c827e5008493f73137e1027140c |
| https://www.drbo.org/chapter/21140.htm | e0310879fe573e9d29fb4971d62cbf1976f581b76cc812f1523a8e5fd0c7122c |
| https://www.drbo.org/chapter/21141.htm | 93e05af52cca6c67d40383f2b55584476decf7702e178aaa0f9ca02236399f35 |
| https://www.drbo.org/chapter/21142.htm | 1b75280ea1f1c63beda6dd61d25ffec51b37c8a65e95bf7efd644ffe90c462e4 |
| https://www.drbo.org/chapter/21143.htm | 0b7355ab6ef8d7613e0abb5ed6249ad93299963a643b55ca64ecb6a3ff1a25de |
| https://www.drbo.org/chapter/21144.htm | 8b65a0cb2f09a15fd09502d13485a6c2efa14ca1be6ec901820cd339cde28093 |
| https://www.drbo.org/chapter/21145.htm | d47c67ef68508b03752d4d7eded8d38cad5eea64bde811f16b2d832676d13db0 |
| https://www.drbo.org/chapter/21146.htm | f807936ecc7eaa9ec0e29d6095f8a3ddf63937b28a50b9e16512bcdbab696f84 |
| https://www.drbo.org/chapter/21147.htm | d10dddb2ccc0e39e36d4ec72f745d7c8d59641653ab8eba632c7b3dc0db8bbd9 |
| https://www.drbo.org/chapter/21148.htm | 3014b0c610cfa335aee5488a2d7e6befcbc8c9efa22c22d66c0b9c7d2dbd420e |
| https://www.drbo.org/chapter/21149.htm | 89253ff1d0b985eba5d143830d758adb9b66d782f0c33373e7008ba7536c2c9d |
| https://www.drbo.org/chapter/21150.htm | e5254aa33bb79611cff32c91fdb5ae3d5f30e3f882f7ac8f8f8f0ca2e51c2444 |
| https://www.drbo.org/chapter/22001.htm | d6bd94cf572f68e1c9dfa2000590bfd554256a8ea9625b0f109048505bbd0d74 |
| https://www.drbo.org/chapter/22002.htm | 2d6831b64f363d7c18e1a15fef3b949855e980580d74867254c38ecabb1a1517 |
| https://www.drbo.org/chapter/22003.htm | 65ad05fa4cab1860ab862db95da8e3876bd31b50be2d93bd516a88091105d662 |
| https://www.drbo.org/chapter/22004.htm | 78e9efaa17c9abf9e96777077a96a028f0cc9d54964ba1f831ed870323fb4d31 |
| https://www.drbo.org/chapter/22005.htm | 7a41002c763f7ab75a38d7d60938866f07fed50d9851eb8c5edce02f86ea7fdd |
| https://www.drbo.org/chapter/22006.htm | 5b309dad492b0bd92f8626a7ecd643187e257b619e3cbbc0b992cd39ffc383d9 |
| https://www.drbo.org/chapter/22007.htm | f5952e64f8ec5879d756c4634e92d93798c697569a93ab9b6a52d7ec661396d3 |
| https://www.drbo.org/chapter/22008.htm | 854c71643a9de884cd92656a0047bc48b923ff2e337be2c23cd288e2a23e57d7 |
| https://www.drbo.org/chapter/22009.htm | 90e8a102239bb97eff431dd7453c1b940a721e31515c4893854551e9c5dee524 |
| https://www.drbo.org/chapter/22010.htm | dc740dcf8904b353104ba02d531fad2aae820bd3bbc07def7b50d6bca7612652 |
| https://www.drbo.org/chapter/22011.htm | 43c6303a86af396aabfd8820d36700a575f082d616397e1cf7c4876efbfe8d62 |
| https://www.drbo.org/chapter/22012.htm | 54ce1f8e0220a58f54a4219cc5d65d674617e34198c52821f5ecebf754760bf4 |
| https://www.drbo.org/chapter/22013.htm | 5ee269510aee32cac93c33350fd73c76b665ff76ae43f8e80ff9113f047efc9d |
| https://www.drbo.org/chapter/22014.htm | cf1f08fb7abbfc44700e133773110b51ed62d036cd90a7e07bef4b2545435fff |
| https://www.drbo.org/chapter/22015.htm | 2caf98634a6835ae0e2ce0a7d945dc9f9f847ab9e6bbd0305503c3c257976fc7 |
| https://www.drbo.org/chapter/22016.htm | dc509a2cfcfc4fb6329b910473935ae2003bb83442d0b5f88dc85def17651f02 |
| https://www.drbo.org/chapter/22017.htm | 380e9ae03ac8df742a2940d7180e31a7ded82783361881a57846c1e9cdbb81b0 |
| https://www.drbo.org/chapter/22018.htm | ee5967a35ff6d1d01d5346b16e6bee1ca452d24dfc40f66ff1f2bffc6c640214 |
| https://www.drbo.org/chapter/22019.htm | 6ec9a12f68adfdf84d44e26f5ed73e0fa2daa6bcc90a8cc32044a17b25aa4bff |
| https://www.drbo.org/chapter/22020.htm | b2f12dbde0b7156b1189722fae3a54b4b98bd6350539f73fba8fe190e2c50b4f |
| https://www.drbo.org/chapter/22021.htm | cb477ac0342e902193141d8fc5e0e7676a69487242629a72ad886ae34e4dc467 |
| https://www.drbo.org/chapter/22022.htm | a3755f8decffc3591c3fd0d10f8a7804bfe992320b03d6175b9424bdb35972e3 |
| https://www.drbo.org/chapter/22023.htm | 44b391f8465dc388666438855be1a1bf96b1806e21dab0d400129b8459ebd2d0 |
| https://www.drbo.org/chapter/22024.htm | a8ea9a958e47e87e706aa2e5a5f52ae084d6c001eab8d70ce60b6ff9d629d3d8 |
| https://www.drbo.org/chapter/22025.htm | d060c09f605375f2ccfab7b7f1ca22687f220c2d9b1e1ddff0a41f795e7eef8b |
| https://www.drbo.org/chapter/22026.htm | 80acfe0c399038fe0cd175a25c9d1fb6c535dc9220c8f9dd8371662546b9f878 |
| https://www.drbo.org/chapter/22027.htm | 4d95d2d58d63ad41d2cb4225151421134217e600f782f530392c9cf7c229f798 |
| https://www.drbo.org/chapter/22028.htm | c92cbb6f627e5289332555e000fb1e20b7cf67c8fa01d9c90dffc2adde630a91 |
| https://www.drbo.org/chapter/22029.htm | 1fd148fb480dce5f62a23dd33ed793fd17706787b77c822e572cc3c42bde3423 |
| https://www.drbo.org/chapter/22030.htm | b019da6454c2928f994d5b116dfa2f3e2f12dde256af39e11ebf3fa0169c8aa3 |
| https://www.drbo.org/chapter/22031.htm | a04e8f649f138411c0a6595ebeda175f981a910b839e0006079e25ace716a6e9 |
| https://www.drbo.org/chapter/23001.htm | e00a5363110f19ef7eb4063371342b4460c37011fb88f6e84b58ab873b28b4f6 |
| https://www.drbo.org/chapter/23002.htm | 6741c0258a0322aa77569381c46f27686aefc79af0ee6277e817b05e8d59ae7e |
| https://www.drbo.org/chapter/23003.htm | 65a8c4c5459099edb70f6c8445e0e37536292157633f8c0423babed21302147a |
| https://www.drbo.org/chapter/23004.htm | a2a671fbcc68e2a4fcb765e5ee81ec3ad6fe973f2e075f53c8e5e5ce328c21ed |
| https://www.drbo.org/chapter/23005.htm | bc9f473fe570cb1c22e51f0dfcdb4483b19582dee9e14c9c2f926298f333a05b |
| https://www.drbo.org/chapter/23006.htm | c29d3f3cae4b2604d26c6a8d78dde6e2fbd10d8721652ccd2901aff417507bd5 |
| https://www.drbo.org/chapter/23007.htm | 8a195e791c9b3ad968b149ad0898b53ac595b341c6cddaa97fd8a9f23ef0696f |
| https://www.drbo.org/chapter/23008.htm | ca9bf8643a6dbb19955ba148d46b9171aa5d722148e7a5b041c97d123d3ccec3 |
| https://www.drbo.org/chapter/23009.htm | b91fe776d5eba513116107042b36093d2b7879dd99225132e09f771c8f2714ca |
| https://www.drbo.org/chapter/23010.htm | 47f8ec1de0b08869ba47d3f75bf757d2340fb3bf2ca70fbbaf26ac769fc0f25c |
| https://www.drbo.org/chapter/23011.htm | 8afa8c718aebb96e478d5d7eddb98899ddd48af1336b4c434035e3a02c77272a |
| https://www.drbo.org/chapter/23012.htm | c2d9cb26928eebd870567aff8365fa90145c794ecea6a1db9e3ca7e91f97213f |
| https://www.drbo.org/chapter/24001.htm | 72e54f9abced3b4e91c916ae6b45958d11cc8b113b50a9c1f699bb66e27ceea9 |
| https://www.drbo.org/chapter/24002.htm | ac3b0e6f099f1c3ff885bb828935775eb5405de79a5f78243e74fb3b40fe0082 |
| https://www.drbo.org/chapter/24003.htm | 81d4c0e1d162dcaddc965a6c072ecee3945665bcec5671555099672b138e5c94 |
| https://www.drbo.org/chapter/24004.htm | b9060586b4e44b966fd0df48e7e6f2482ebf40e5206d6cb55620b371d21d5725 |
| https://www.drbo.org/chapter/24005.htm | dee7c11aedecd836ff0d76a57b870af73783e42ec42261f82e2f0339783ffb1e |
| https://www.drbo.org/chapter/24006.htm | 4e3bb45115b1b08305a8c81e0f78948bb631905eb061e5a65e3ece89cad494b4 |
| https://www.drbo.org/chapter/24007.htm | 2d51e4740132a48253eb25de12a1f1f6c010d381e34fb1b5ac56edf19216806e |
| https://www.drbo.org/chapter/24008.htm | 3420cb2362d14805a6a5faa5b82f36fb10ad5fff07ebd22a61100f138db3cc76 |
| https://www.drbo.org/chapter/25001.htm | fbb2598134d8f9464ed045bda33407ecfd74656b4a827cbfe97590c0f8feaec0 |
| https://www.drbo.org/chapter/25002.htm | 83f71f8bd65ef6468a35efe3b86b76b880961471b902af0e5c5e931a2ab0192e |
| https://www.drbo.org/chapter/25003.htm | 7d0002255dd7b2339963dc7f83cf479bdb3fbb382797d0011a0e8ce3c1262214 |
| https://www.drbo.org/chapter/25004.htm | 7bae0194ba6ba048bd77b78d5bc42f489c2bf29675f32792426035f11e65bfae |
| https://www.drbo.org/chapter/25005.htm | 1bcdf1f32614604d88adc6344322b35ce4c76ee99beccfdbc82169f52ba9dc65 |
| https://www.drbo.org/chapter/25006.htm | 5374fc9e121483606072913afb174ce23fa4907367696b6947adbf0f8470c83a |
| https://www.drbo.org/chapter/25007.htm | 23cd0ba41119e5584f0bd85d675a92d9b8e04dd0b30c3c5da121266473cf5bd2 |
| https://www.drbo.org/chapter/25008.htm | f743bc20739dfede8182fc99e2bc587ac020cb4b47e2b8543a9fface8feeeb20 |
| https://www.drbo.org/chapter/25009.htm | 37d64ab25b677e34d57db35adef36405b27de94002ea999e91af8c8cbc351b45 |
| https://www.drbo.org/chapter/25010.htm | c1bf2807b1f8116eca6039a5c38d00dec679919b0db0987839baba8b8ae58a1f |
| https://www.drbo.org/chapter/25011.htm | e7997f9bea5537ef2ebcc34479fd351dc6beae9fe255d3a154b8e83d20cd9311 |
| https://www.drbo.org/chapter/25012.htm | e962b740df414d72590b0e5d955d7a7abcfaa2bdc004e71bfc7a91a2aef41708 |
| https://www.drbo.org/chapter/25013.htm | 40490aaa06364c0c6149ddcc6bee62d54d4020683cd63cf2249410ddafbb9c14 |
| https://www.drbo.org/chapter/25014.htm | 71b3d02bb9212eed63be99db69358d8b7a3f40a301c5f9871a1c76f4d9499ae0 |
| https://www.drbo.org/chapter/25015.htm | 4c0ea6a09e069023dcc484c7d9c57c850bba19877db5ed992168865881dab345 |
| https://www.drbo.org/chapter/25016.htm | 3ef73b05d5577a15b06882ed91fe23a886aa6bb70e7f5267156357c51774da79 |
| https://www.drbo.org/chapter/25017.htm | 7937d3b7dd58023cda381d6a4721d69a84ccc62259d60465daa761410372c98b |
| https://www.drbo.org/chapter/25018.htm | bacdba77a377ed0c71e77e306aacc7ed10959761f1b055f60ddba1f2aeb2f5f3 |
| https://www.drbo.org/chapter/25019.htm | 1df1055c4540876b99eca8b87302e3ae62953441fc68b6539aea55a554887b98 |
| https://www.drbo.org/chapter/26001.htm | b583004a0fcfeae45058d918f90892388e958b9434e7b7df75762fbc1f458418 |
| https://www.drbo.org/chapter/26002.htm | 280989b38ca2ecc023f65e920061f852fa14fa1dff8f9dc3c69ef3dbc5991ee0 |
| https://www.drbo.org/chapter/26003.htm | 54c32529fb1c7c390b440f19d895fca79cc8c6071de8f6971f26b992ae95b359 |
| https://www.drbo.org/chapter/26004.htm | c92b19b7e6c7dfd67f5fb907f6e6ea4564339fa6fc1aafd9da13e5d8d0580fd2 |
| https://www.drbo.org/chapter/26005.htm | 12c7190634afe331358bd646ccf4f0ef75ab9bcb847b18fd3709f1340d9e8183 |
| https://www.drbo.org/chapter/26006.htm | 567cf953b627f4ad4403be499a679ea4aede339a337af8cce21d056405f21de4 |
| https://www.drbo.org/chapter/26007.htm | fa573b8c0ae9d7a2ea87094d9fa1d19e98174339ea01b17bdd62f7b29361552d |
| https://www.drbo.org/chapter/26008.htm | 35e29ddec8d378582f093db6c97e4783f29b4c2c2714858e895bf6af80963e51 |
| https://www.drbo.org/chapter/26009.htm | e44c62479cabfe713a01a519fb5f4ddeb975307720bb81349c521f0a1a13b7af |
| https://www.drbo.org/chapter/26010.htm | 536e904476922234025ab16b707cc34cb5a4eed3460bb825b192ca0856cfbf30 |
| https://www.drbo.org/chapter/26011.htm | a51e5b9177179656e4098e3fe16c2b269aac6ff28b8a677f4259a106d8392637 |
| https://www.drbo.org/chapter/26012.htm | ae35b5ffda366cf37bbead1168d114667fee3ce769376370b368584c68fc3681 |
| https://www.drbo.org/chapter/26013.htm | fa6ac09c2c0ba33eab10e36666feb2ab27732857ac903da98b0a82236cd19a24 |
| https://www.drbo.org/chapter/26014.htm | ce13a219f69a0fc59f2b9b5eb27fee12e9d8bc8ea6058f9e8f26490c1aeda1ec |
| https://www.drbo.org/chapter/26015.htm | cb09f268afd49afc50c78495a054eb3f8e76c5bc365f00c92c7b075594a1d67b |
| https://www.drbo.org/chapter/26016.htm | 09004b589503dc9673fab7bcba2ae57c2ecf13cda82869d294111d6e5c1b116a |
| https://www.drbo.org/chapter/26017.htm | 763b8e20625d6865e7f2ce380163a79a248e63251fe2371512f6a63d193d0d79 |
| https://www.drbo.org/chapter/26018.htm | c04f440774df289a05804f822fdf521ae76167d84414acca47ba1b8b2233a80d |
| https://www.drbo.org/chapter/26019.htm | 47a410f0927fdadcc83359541da31779a834a273bb48e749eaec2f505e9280f4 |
| https://www.drbo.org/chapter/26020.htm | 7a4292273860af9d422979ee95dbedbccd188f26ba6673544e8c2603a86f7626 |
| https://www.drbo.org/chapter/26021.htm | 84eb60eb28aebd4db24bdcbecdf4ee53c7c6b89117882615db00ce7309610e0b |
| https://www.drbo.org/chapter/26022.htm | 98f09465ac86049db0e4f88e060e6bf57a34dad8c204b84f70599883bb0dd9e8 |
| https://www.drbo.org/chapter/26023.htm | 14442c1abab1391271dbca0f265cae74b5d67f3fc3c7ac4a6c8ba2331e0b2f49 |
| https://www.drbo.org/chapter/26024.htm | 5cb698c967932f0365f5c6fd9f5767d328b13a634615e67b6e6f441f68377867 |
| https://www.drbo.org/chapter/26025.htm | 4ff386b2ee65126884ad1fec8b154b799b145846ddeb371d18802011a8a3122b |
| https://www.drbo.org/chapter/26026.htm | ff83256a626b6e6e54cd2873681763fec4a1b5a4a8c2576ec66c666a00aece28 |
| https://www.drbo.org/chapter/26027.htm | 759965dbbc74c75c007a83a4e77da7d1e92440a49addd933d026eb9373d2b866 |
| https://www.drbo.org/chapter/26028.htm | 80cc0c887f4dac9552b7e73e3cf904863951c57844d49497a184d917a0bcdd1d |
| https://www.drbo.org/chapter/26029.htm | f4c2a3a9e9b2d69e0310d6b24527166e91b13ba5d9a3cd50ffc326e5281e3ca1 |
| https://www.drbo.org/chapter/26030.htm | 0a5c03d5e0ce6a0ad2513ce1e8cf29edd9adf5196a703c4af4b42c206a5b42b0 |
| https://www.drbo.org/chapter/26031.htm | 2e1cf94c54ba0fe10ab8ea023d376de3b45e4f2fb146c4ea91e805cdd3cb7f8a |
| https://www.drbo.org/chapter/26032.htm | 35020476494d25d8dd348469fde2adfb65455844648fbd8e622bc9816d22d448 |
| https://www.drbo.org/chapter/26033.htm | 925bbf0a70ce3844931d109575be66064433059d7ffb99794908256d3d711a13 |
| https://www.drbo.org/chapter/26034.htm | 581da4244e4ec33eeadd489e150a59384f35f0500a3afa2a4103960debf74996 |
| https://www.drbo.org/chapter/26035.htm | 5cf062eadac5e992d4b0a8338d3c98fac1d0bbd2ba2fae949dea48617ddcb4fd |
| https://www.drbo.org/chapter/26036.htm | 54d67cbf0157bf2abcb41eef55b8b8991f109ecd62bab71bbc1d913e0f1edf02 |
| https://www.drbo.org/chapter/26037.htm | 84beb284692b44e2fea8937c11597e59e6f7a090eb80f35e177290d4b20590d7 |
| https://www.drbo.org/chapter/26038.htm | 4474dcfba1818d6a501abf76e8b6a3c5dd537ab8aff55655af5f50bbad408190 |
| https://www.drbo.org/chapter/26039.htm | d96d95b754bd19d04fce37d18c66910ea7624890147d878dfa397ae841157161 |
| https://www.drbo.org/chapter/26040.htm | 3c73aae338873b37d3d51a29c88cd7ea621d4028fcff1f3c4002a6b03b3b329d |
| https://www.drbo.org/chapter/26041.htm | cd2dd10b34b2629eb3bbe662133169a4f98d1d54d3ac655281c11442846d376d |
| https://www.drbo.org/chapter/26042.htm | 84c15de969de684d8d632d4cba08544e0c8e0733965d1cc7b2f687b8c0474d95 |
| https://www.drbo.org/chapter/26043.htm | 6a70274b94ee6b7f442a3e6ae8ff5fadaafdf69512974e8abb6ed364be779d59 |
| https://www.drbo.org/chapter/26044.htm | 950d1c711c6c5cce00593fa35729b221f104b996a35d74d643e873786c686a1e |
| https://www.drbo.org/chapter/26045.htm | b0921e5e3c98248db020e3fa4c79d90547bd293c36e863c21d2ae25d0b85f59f |
| https://www.drbo.org/chapter/26046.htm | 2334baf0bc15d5300f85e186c641de0ddc6fa0807bba731abe2320ec5550f509 |
| https://www.drbo.org/chapter/26047.htm | 9684eb3ee33171af1c49cb40fffa41e788458bd06f2a9bbb572ad37f5f612a2f |
| https://www.drbo.org/chapter/26048.htm | 0160018e9a3334a92c4d51814982a3e81ebc90d48bac80d6b4a135925080c89e |
| https://www.drbo.org/chapter/26049.htm | e147e9b6e6488236bf9736394803fbde7f4f69367af0de9f4c52f1eb9c579dd2 |
| https://www.drbo.org/chapter/26050.htm | e16639c4469adddec421128136df6563b8039249255234eb20e3bc7430907867 |
| https://www.drbo.org/chapter/26051.htm | ee56d02077e4ee179b643382e6f87236eb73b7444243b8bb579e2b663fa4c174 |
| https://www.drbo.org/chapter/27001.htm | 0d4a15b14782aa6931342f0e7cea6f30f01cce5bb352d3cd3104b17402d65665 |
| https://www.drbo.org/chapter/27002.htm | 970764405cbcbde7e3fc3700ecddd0816d77c3d0e8295a07bbee2eca0cb7dfa6 |
| https://www.drbo.org/chapter/27003.htm | e3340eacc1705c10c66d8927f171a09e3baa227c8eb262ffd4d80b8c448752a9 |
| https://www.drbo.org/chapter/27004.htm | 95e0b45b8d8578fb07b4ca8497350bdb44ba1d557e5c8dfed7a155426ee1601c |
| https://www.drbo.org/chapter/27005.htm | 9e68714faddec31e9407b7cc30ad4333de4725d253b7377c097d98065ab3df19 |
| https://www.drbo.org/chapter/27006.htm | b111d4f75d34f7da44ba86753700118f9ff39320ac486177e8cc3244b8ac8e73 |
| https://www.drbo.org/chapter/27007.htm | fc6a1ae1692279a1ba44a36cd3d955c1e4754426065a4ebd9c2f4d3f29d8891e |
| https://www.drbo.org/chapter/27008.htm | d4192e3862571300e1665add9f1339cec3fb75d850e7a254a2d05622192c3e05 |
| https://www.drbo.org/chapter/27009.htm | 05dfcbdc16305281c90bc408ef161aec988fd177a4f1bc27e87b804fbdc3bc70 |
| https://www.drbo.org/chapter/27010.htm | 5c4b634f38d05fbd43855993596f5e5c7049eb49b0b31cc26cbb6c78c98fa088 |
| https://www.drbo.org/chapter/27011.htm | 528a6eb5a4136233025554e26776b5688051e134a052d9b306dfc84e8e3c8ba1 |
| https://www.drbo.org/chapter/27012.htm | 81882d400886a96b85779d440f2ca6d782ddf53f4e86c061810b40b18d5d1185 |
| https://www.drbo.org/chapter/27013.htm | b237a032fbd97b47258783d567fc070f0806605e37f03d1d664e69aa4c1594a4 |
| https://www.drbo.org/chapter/27014.htm | e071536bb033b34c9005c576d1fc3107954d1baff93ed29d291f5e1f255cb402 |
| https://www.drbo.org/chapter/27015.htm | d5a024d197417c869712b29e2ab668aad0ae8a73388d3c9a22bc833c20217f73 |
| https://www.drbo.org/chapter/27016.htm | 2cdf3b3892ca284ee86e8c670db5f8efa350e2709737ce4bc411cba550bedd1e |
| https://www.drbo.org/chapter/27017.htm | 6caece0b2cb77fa55e4a603a4843d34403f93cd7f8999f022a75e2b0f290090d |
| https://www.drbo.org/chapter/27018.htm | 82e099122140c1196238da674678fa1ea321ec2bcaae021c59ea147987748eb7 |
| https://www.drbo.org/chapter/27019.htm | 4ad90c07425aed3d54e045f5ea1460f1133b5c3c473ddd3108b7b0bdbf8a4da3 |
| https://www.drbo.org/chapter/27020.htm | 4bb4b7b7dcc5f19ab8b6496401b5aa344167371972ed7574df6afc37335a5c44 |
| https://www.drbo.org/chapter/27021.htm | e3ff7ac1c2a64c8739f465ea59d7038fae93360d83dd151ed34160d61c4de1b1 |
| https://www.drbo.org/chapter/27022.htm | fb64d27d028a4a409bfb7ff1b1fcb696a70afb5426d12d0dda43a743c3757867 |
| https://www.drbo.org/chapter/27023.htm | 353d8339cf136def8f1dcd3f3d6aa908bca41d8595cc7cebc5661ccb53d1f592 |
| https://www.drbo.org/chapter/27024.htm | 1d1584d60ae1808bdae5e1fe3074481f6bf6bcdf91967a22086d86bc6e35f5cb |
| https://www.drbo.org/chapter/27025.htm | c1541a65bb8a7aae94f1e14e274b174fd3f99e020255e1af57a7e2ecae099342 |
| https://www.drbo.org/chapter/27026.htm | d239ce1f2f1a2aa7109f399f0efa63d553e66febf53073160594e92bf7ef864e |
| https://www.drbo.org/chapter/27027.htm | e976f84e3d5d4d85a65a64bece0e0d9c21020c00753cca6aabe37f26b91de5a0 |
| https://www.drbo.org/chapter/27028.htm | c66de2657da8d826f3644a653322aa152e657df684c7071e1928b590cab1c57f |
| https://www.drbo.org/chapter/27029.htm | 58883c0497c160fb3be5d5db7c9275914b36c8737fdc985e0012690bf46ef6c9 |
| https://www.drbo.org/chapter/27030.htm | b2efc0b360bc2271e069d5cc3b61b508392cb1ad4b6416e6146b34187747f7b2 |
| https://www.drbo.org/chapter/27031.htm | 2438af563dff27cc44ab550d1ed8ae6f5d30cba6a215d3c59644616176f4f8a0 |
| https://www.drbo.org/chapter/27032.htm | 9e3960d1f6b602bfbc034334c62ed1b33a5d14d995dd06b6fb8d6a4b07cb9428 |
| https://www.drbo.org/chapter/27033.htm | 2151d73a115712e102b2ec410bd125da04c6a5987cff7398794d36c51186263c |
| https://www.drbo.org/chapter/27034.htm | 04469e617741f043b949a9ec6804dcf9f95a6b44af2d67ebaa8f30a84e6247ad |
| https://www.drbo.org/chapter/27035.htm | 33054718ca1a12ed1e17d6008c547a37ba77682fbccdd95a93f8e14027645761 |
| https://www.drbo.org/chapter/27036.htm | eb1801c8174d0acec652c254c7b32fafe8a747d0495c8144ff647749cf8accee |
| https://www.drbo.org/chapter/27037.htm | 69f06e7aeaba76f60f1fbb17e5f961346e7f187b8c55d75ea1456392a921a965 |
| https://www.drbo.org/chapter/27038.htm | 4ea94fdbe8d6d8b10d739d19ffad94dc5f9dd99719717361a6e5c95f9c3d6970 |
| https://www.drbo.org/chapter/27039.htm | 6afe6db55328a2a7517b3f8877b042ce9bbb3d32ff2ffbd9cb25f881b34584dc |
| https://www.drbo.org/chapter/27040.htm | 3c0ef102b5fb6cef3bc3190446456f52a0517df1ee72161445d74f3d9cb67076 |
| https://www.drbo.org/chapter/27041.htm | c5e7c45cdf3d5da7574d52f46cb1e90934004b92190b2052288035ab900aa5d3 |
| https://www.drbo.org/chapter/27042.htm | 4450d316bf2fd5a45c34c379c4d85103c258f76574a22f0ee94426d8fae9d788 |
| https://www.drbo.org/chapter/27043.htm | 1be9f080d4935c29e5888818fb7e27644f8d1bfed701549e4011942b52df351b |
| https://www.drbo.org/chapter/27044.htm | 85e45f151e873729a27a01c0b9f8089e4afb9f221561e7f182cc2f77d4f4d0b1 |
| https://www.drbo.org/chapter/27045.htm | 43e90139ecf367b17126f0e986b5dbb8a6cf6d01bee81c1b12de49ddfc320616 |
| https://www.drbo.org/chapter/27046.htm | 31eacffe8b2c0fd500ed5e273b14d2c66e8e76737d8772f4dd26081ebe82aabf |
| https://www.drbo.org/chapter/27047.htm | d85ff73b32c5f12ca0b384de63d1f8bfd0c4c4a7e15edc69c472362bc0f13c22 |
| https://www.drbo.org/chapter/27048.htm | 37f969637f6b9cc655f73f46bd6d08807b1771e5785e2a57bfb82df55379471a |
| https://www.drbo.org/chapter/27049.htm | 34ebcccf8442ef1e7049b13e6f048459abaaddfa3533ca999e166933c138b06d |
| https://www.drbo.org/chapter/27050.htm | 0595c7fa818c6e11cd45c00a9e83c669f59134e21f1beee92fa6a9cd690d0b13 |
| https://www.drbo.org/chapter/27051.htm | 49c75dd05663cbef171e4d62d940ae5cc70e61f56074212bf8d1e217a5610150 |
| https://www.drbo.org/chapter/27052.htm | 0a086257c9ec8867cd5f49a0f9feb52a415f4d49409ce9eebd0f34f38a733c26 |
| https://www.drbo.org/chapter/27053.htm | 8490604b124c2da05e8df2ebc55d9885eda0c7efb623d3f452579000c554e523 |
| https://www.drbo.org/chapter/27054.htm | 1b1859ba15af79b6b495414655e63a3138e2120627ea0b78a2a2e5813a408bf1 |
| https://www.drbo.org/chapter/27055.htm | 59c2ea6953f3c25e79cd3e1c2f56e6360ebd1edf6e6ec645b279f99cfcb437e6 |
| https://www.drbo.org/chapter/27056.htm | 35ce72a47db120a78cab65cf878ccfb9a124216917b925f0ca4b239130ede87e |
| https://www.drbo.org/chapter/27057.htm | de88f8d6a47ac8f4738304c21679909e12faa75fc05ad3a5482a8d30aa11130b |
| https://www.drbo.org/chapter/27058.htm | b73eeeb569e5cae250523c92477124e1109ce2e95897f70524c12a672c6448df |
| https://www.drbo.org/chapter/27059.htm | 7825e977d9e6b3f239b2ff999222e1bddd238673ea59129e9c47311c46c7298f |
| https://www.drbo.org/chapter/27060.htm | d0d9efa70a3fdd3882729e99aa4d87b015358aab6d3d651cb22621c9f1ea61d7 |
| https://www.drbo.org/chapter/27061.htm | f45a0b39a56a8cc28de93287fb3be1c847287f67a903a374af314e1ce4089a73 |
| https://www.drbo.org/chapter/27062.htm | b27f22445d0be75da013c496609bbde9a68f855c1301066a2d3b233a0cb11e9e |
| https://www.drbo.org/chapter/27063.htm | b9f3334ff74564575635ae386f2cfa94be957f97614064d5d0d941959527ff25 |
| https://www.drbo.org/chapter/27064.htm | c812729c4196f5325873f7b200effd4fca09f46e150a50d7104551dd60dd5481 |
| https://www.drbo.org/chapter/27065.htm | 326342f32b67878a58d517ace6e0ad651976d8e5a4fc39c9d3d970133feac260 |
| https://www.drbo.org/chapter/27066.htm | 1687d4069bad0fc37a441e25b7039b81f034d1f1677828b6e7b802ee14139a53 |
| https://www.drbo.org/chapter/28001.htm | 3612a2ff23d5228542d6c6b260f51ebf85d88c6cceff5cb5988a69e426db1c68 |
| https://www.drbo.org/chapter/28002.htm | 73375be5dadaee2e50ad637584226ccdc8aa8a21d0243f3bfff702fde2e62c4a |
| https://www.drbo.org/chapter/28003.htm | db30ad14cfbe82eba9606a68adf00d6b54906d44bcda06ee19673520dd637d07 |
| https://www.drbo.org/chapter/28004.htm | b2a69dda922c34a093cb63b4737c0d2dbcfebd06502592bc52a2113bea0f997a |
| https://www.drbo.org/chapter/28005.htm | e22ffea7f6bf435b8e03530c7447bf87eaa7ab3e9b9768946c08e43754d6d274 |
| https://www.drbo.org/chapter/28006.htm | 9737b374e994c33ec9ee1738c23b162d705a008836257909c9ba8c0bc902c96f |
| https://www.drbo.org/chapter/28007.htm | a9c2ae6d2273621c3fa5da703d300af45a3518161e8d8fce9524ec3d508f1040 |
| https://www.drbo.org/chapter/28008.htm | dd95618cb1bda9bcbcdcae4e7f065283e475518fd4357c6b63ddba2f6df3c428 |
| https://www.drbo.org/chapter/28009.htm | bc1e76ca53d90c4e44123727d588232547713ccc3c083df5c73a43d7a1a98b0d |
| https://www.drbo.org/chapter/28010.htm | e6fb6aaf86f49d456758d501e7220c5c5dd7a357067a48d16234398f78378a08 |
| https://www.drbo.org/chapter/28011.htm | 6f11db101dd8b9741d02bac1256099b8620f548178dbd55b0658e393c94d746f |
| https://www.drbo.org/chapter/28012.htm | a297355fa4344bb4f1d0124be47ee9b7104a0f1cf9d8831904102cf5bbecd90f |
| https://www.drbo.org/chapter/28013.htm | dc509dd4bf81d7fe405f5bd14d81c8e74a001c895127a3b13b0ece9062dff8ee |
| https://www.drbo.org/chapter/28014.htm | 56048f713859b1894b880eb5523c4c2edf97da276947e889fb1d923ea7b5cd69 |
| https://www.drbo.org/chapter/28015.htm | 7755c39574bdb403052fbec0553c89dbbfb3a91291f65a76b08117d305252d32 |
| https://www.drbo.org/chapter/28016.htm | f5039fceedb3822cc0d3b55114a950288e92cdf73dcf1914bb75a761448bf010 |
| https://www.drbo.org/chapter/28017.htm | e9ff2fdf17bd797b2e639c6564fc751d2c3e30d79318fbc20db5b2abb962f9a4 |
| https://www.drbo.org/chapter/28018.htm | 6be72fc8494b3f786c11ed78674b4a3d983afb798d9b5921232dbc665d4f42c5 |
| https://www.drbo.org/chapter/28019.htm | 02a3a0b32f5ae33585dfb7414ee552c58689a30f9da84a3ae063525d26483207 |
| https://www.drbo.org/chapter/28020.htm | ccb51e86a46bfd569e22795567ec302a780de7d4e0125a1b1952acb06ef8dd15 |
| https://www.drbo.org/chapter/28021.htm | 400f5c0768b386ff430816d34be45a7c85fd0a33ed05d1fe0f844814c4763b05 |
| https://www.drbo.org/chapter/28022.htm | b6a731c7bd9fb094d407abe6963176af19900dd9c383dd09017afd03d2ec63b3 |
| https://www.drbo.org/chapter/28023.htm | 81e2abf788fe2f29883f886a570c2d1d641e240c10b40fcf798c6151fae46cc2 |
| https://www.drbo.org/chapter/28024.htm | 4fb92e5af516e8c173ea54c10236dd49da4171ab6a7bb45b17b8b4c26665d005 |
| https://www.drbo.org/chapter/28025.htm | 757732c683e6362e2d076dd1e451fb27c979b3eccb61a16650d2b783ac0d485a |
| https://www.drbo.org/chapter/28026.htm | d4169b4dfa5fa4c3a3af9623c19a5a6004f3358c2a43f6e54e5a437407e55cf8 |
| https://www.drbo.org/chapter/28027.htm | 2635a06414dd651845fa9432689d5aa04a6f5e627098f75a7dc7d7c8e3c87375 |
| https://www.drbo.org/chapter/28028.htm | 1cc879b92bef770d8b833be061a7040c96006d691519dbb5ac6ba663aee331f9 |
| https://www.drbo.org/chapter/28029.htm | 977f2c56334c8805d77927e590323120f747bc0879f201140ea0c4e7e3680ed5 |
| https://www.drbo.org/chapter/28030.htm | 830b6487a9d8698ebfe59d32ba8b286ae3ebda3aa92b701ccf31643baf4f23a0 |
| https://www.drbo.org/chapter/28031.htm | 0902635031de0d782dfc1c5af93e607b09d2be907f809467e13ba5e42987662d |
| https://www.drbo.org/chapter/28032.htm | dfe7ee1f767cbfc89a2399fb5d385356c92fc7813d505264dfb2684dee433476 |
| https://www.drbo.org/chapter/28033.htm | a77be59ffce1b6d36ca6b9ddcad968d0969648cff4056ef3312a2e59fac736dc |
| https://www.drbo.org/chapter/28034.htm | 6aa50550793b3153fa242d58103e5f3a0f4f4e49adaca3026069bb5f5032f20d |
| https://www.drbo.org/chapter/28035.htm | ed4e9afcbd3462711abd89cc5f79b02d78190cd3dacafa0b58094359dcef6a47 |
| https://www.drbo.org/chapter/28036.htm | 1015b934db4e09bff8599f031a38aa20500ff8a28f667ae5ae96d858752bc9ac |
| https://www.drbo.org/chapter/28037.htm | bdc8a05c644f9e6a2ee8f8fd33b986f7aa348f7b880526aa7da4790d5d4501ec |
| https://www.drbo.org/chapter/28038.htm | 856eeb955285ad7a878a4f9baed7a765ba982b9dbfbde74c52d558e8438c7b46 |
| https://www.drbo.org/chapter/28039.htm | 0a4079d49d87df49b17cc3d63d16c97fa225d52caa98bfcdafe10d820b76bc1f |
| https://www.drbo.org/chapter/28040.htm | 8f1e1bbddaad34790b14a4445394172f183d228e6f32e9653b63e447f4eb2ae9 |
| https://www.drbo.org/chapter/28041.htm | 086b8891bc7a17811a9aefc6bc26fbb7a8d3d251628e27857bf9ce8154c30af1 |
| https://www.drbo.org/chapter/28042.htm | 45d737fe20b67117143f584d83bbb2d37fe46a436dd3848e5e30b3a6efc69342 |
| https://www.drbo.org/chapter/28043.htm | ff935c6b7f643b3a6bae7378a0929a28901c8aa1bbda5e1e620615d56c95234d |
| https://www.drbo.org/chapter/28044.htm | 4a44c8fbd737baf2d58cc1eafac643f132908bbf7c3892977ff7f50da0c54496 |
| https://www.drbo.org/chapter/28045.htm | 101dc34d4cbde6709dc76377d112089d6a12906f04b14f0300cb2bfe8426097d |
| https://www.drbo.org/chapter/28046.htm | 52f3c0d5b21b72b331e9022c1523549bb40b2e958f53258de93f56b13a9565b7 |
| https://www.drbo.org/chapter/28047.htm | eebeb8591eb14bbb28947969002d37a35563539bc6e8661e4182c6a85e76566a |
| https://www.drbo.org/chapter/28048.htm | 6d8f9e976537bbc294993bcc732f53bc89c2c4e7d66b9e0da577c91adaa1290b |
| https://www.drbo.org/chapter/28049.htm | 19aeaf79b443abc95317914e8cf56f39b57d60c391f47f0de050874c86c182be |
| https://www.drbo.org/chapter/28050.htm | 0196d5e904db9ec77a68102f6298a8de90d07053dec3fcec158dae48ed723616 |
| https://www.drbo.org/chapter/28051.htm | 8af20eb19851e1a932f4399e75fc05a3751cd23691f70c96c9bc8044fed7213a |
| https://www.drbo.org/chapter/28052.htm | 4ed87340d9210787573fb1c1047c6f411ed4846db6f513fde9650cf2b2ae8633 |
| https://www.drbo.org/chapter/29001.htm | 8a08ef4097e069ec1b61342afb650f40b578e3904c08ece4a5d783857046e70b |
| https://www.drbo.org/chapter/29002.htm | 0dd8a3a68c6372bac3ad22b17a59c8f7c2fbab364c33faddb5f6754b98b33f18 |
| https://www.drbo.org/chapter/29003.htm | bdba69f3595fccfde59d70635713912517cf94ffa3be2bce510363ccd5a666e0 |
| https://www.drbo.org/chapter/29004.htm | 6ce60fc2fd3a13c31a51a4459e5cd83057b838b20c55c7210290cdb2643570e8 |
| https://www.drbo.org/chapter/29005.htm | 6803807cacefe3b6b63552bd93a4aec6811de71562a58326f9569bd7f3040dfc |
| https://www.drbo.org/chapter/30001.htm | 8088c5a3a7b754c44ca5343b96fd0ca7423591aeeebf677b6a30b6d8e39c37c8 |
| https://www.drbo.org/chapter/30002.htm | b290c0c9c06dda6b96f6d10625cf9dca76db3e14ce4633521c5e71b2a8250717 |
| https://www.drbo.org/chapter/30003.htm | 9fafa80aab848cf4f4d4650276877c78ba9322b8b9833bbd66d3de0cf26388ae |
| https://www.drbo.org/chapter/30004.htm | 1302920eeb75c52ea3512a494961c3b4bf029943b02235019071a757da1a3fee |
| https://www.drbo.org/chapter/30005.htm | a33f393a15e584543aea3f4ca479f9e78949fcc0e7107a927a42c1c7992ac309 |
| https://www.drbo.org/chapter/30006.htm | f61e05fa44ff8d44f945c5363397bc6990cf32bb9b7ecdb738d915c69976a05c |
| https://www.drbo.org/chapter/31001.htm | 0e93515fbfaadf9d5a6f0951fab8ba353cb09e7ccb890feb22d78e0fef90b93f |
| https://www.drbo.org/chapter/31002.htm | 8f774c249b5f6dcf0f732f3b65c583ee59ed2dec60da047b902eebd045b5d6b3 |
| https://www.drbo.org/chapter/31003.htm | f9d5f73961299c87cf5a721a6706f5a35a2f8e1ac079f6a6302b4209132473fd |
| https://www.drbo.org/chapter/31004.htm | f1e54bee44103904b47f98f313d9cddcb65ae6e3380a9c8e1e0a14554ddcf504 |
| https://www.drbo.org/chapter/31005.htm | a0bad89bcd70c98272b9ffaa27ba6961a9bfc97dde29052be2ef172a5bf164dd |
| https://www.drbo.org/chapter/31006.htm | a149dd0e971d6e5f02148f497db5542910faf5db25bbb72e3166dfe2473ba52d |
| https://www.drbo.org/chapter/31007.htm | 5dacf953f906a5781b84796e7722d594fc48d72096e6fcf6e6cff775b881c0b1 |
| https://www.drbo.org/chapter/31008.htm | feaaa9847a87e721ead376cd7c8f5b1b693803bd0b74762ca5995da95c103d95 |
| https://www.drbo.org/chapter/31009.htm | 7ce879c73d268d54bc50a2b867da4f9c6efb6fd498c430bf140bb726d72b3955 |
| https://www.drbo.org/chapter/31010.htm | 8b10373463820812d2e88131ce5011e576266f306645179900cba841e079c083 |
| https://www.drbo.org/chapter/31011.htm | a361b0aba5cd7f611a6b366d40da84c1e3e2a4c0dde800b1c27447b9425e41e2 |
| https://www.drbo.org/chapter/31012.htm | 26026af27c9424c60a6c917905286f954d2376bc01bb94fd54220ec2438a8a46 |
| https://www.drbo.org/chapter/31013.htm | 6fa72f9f03e46658478779849761698ac1b6eca1f1a4c2f629a4d922a8c6ccd5 |
| https://www.drbo.org/chapter/31014.htm | a1d2eb1d72c2bc8cbea4de0f152e0481be32126cedc242bd13ca9e809ef3dccf |
| https://www.drbo.org/chapter/31015.htm | 69b1404422496eb54292eb7817a5efaefe1abf7c4d88677c0daf0cebb533a845 |
| https://www.drbo.org/chapter/31016.htm | 54b64d49c642322095216085d2cff9656e4faf6e8e98a68fcb6f182f44db783a |
| https://www.drbo.org/chapter/31017.htm | c611d847fb092f1a804cd7de8eb1eadffa1f5d846985881479ea9f49d891a10e |
| https://www.drbo.org/chapter/31018.htm | eec8cec20c6e1ae33df2d926b42c032e8870086d202d09985d0804fe8670a5cd |
| https://www.drbo.org/chapter/31019.htm | 5fb6ddbd45ae6c2448d75163033a11aaf098a3f548237bec6f29061b83509263 |
| https://www.drbo.org/chapter/31020.htm | 3c5f5dd514f927ccc5052aee4728167d4ec437fb166534c8f105eed01f6d006c |
| https://www.drbo.org/chapter/31021.htm | 5ce63581e36b38451acf2e76b7744eac261ea067c9e88341f2130ddd4eb49103 |
| https://www.drbo.org/chapter/31022.htm | 42111ecc8b1a494b07f6cb9b1e2985a2e855dde22404b8e6038a526a4ecefc0c |
| https://www.drbo.org/chapter/31023.htm | 15581665a42a11b7e99fdb5fb22ebf81429879a2c6a70baf0f76371cff1fbc01 |
| https://www.drbo.org/chapter/31024.htm | 1881766c19819e0599dfbf5007b5c76ad928c34318fbc20ab87fc4728d700ec6 |
| https://www.drbo.org/chapter/31025.htm | 9db5daa00939b87d46e8775cd2ba740c9c0dddcce14d03aad369f6a3faab52f9 |
| https://www.drbo.org/chapter/31026.htm | 7d4b82d38e17c7abb6d23d64bdcb68688cfa31be24f47006193ad0b81a5f2dcb |
| https://www.drbo.org/chapter/31027.htm | 6b6743a578df8ddce47619ba57ffd1168ba7b0aba68e2d78816b791ee77f1349 |
| https://www.drbo.org/chapter/31028.htm | 6355f7a746b84e0a9fa7e55daf2afb9b1f6c0d3070d7591a63cc4e041863a3d9 |
| https://www.drbo.org/chapter/31029.htm | 27d339988939b6c338f357eeef9afe07b44817e94d019b2192790b1d82ec215a |
| https://www.drbo.org/chapter/31030.htm | 0c29784a32f2f81b0291d5a751559fe85765974846b0d042f10419f970aac0a3 |
| https://www.drbo.org/chapter/31031.htm | 12d0778b3c7e32d01f038185a956d55c0aa6d0b7c52411bc9308b23a87f35619 |
| https://www.drbo.org/chapter/31032.htm | 3660cced2ffc99ed2bb837b74ea72ccaef8208b354c6cd6c23ea6b9698e3bae5 |
| https://www.drbo.org/chapter/31033.htm | 12f80819daeb9f893b175b3d8e80c0c74ae50958627c32135e2dce4fef3eb13f |
| https://www.drbo.org/chapter/31034.htm | d7d0fe58ded0106a3c6da7994f4c5995e492f7488ceaf7b5bc9ebefce6a92328 |
| https://www.drbo.org/chapter/31035.htm | c89056a500ad82c82573fc3c9e5beb47c7e2bac3caaa4e48e56992a089f6bf2b |
| https://www.drbo.org/chapter/31036.htm | 461282acd2965d81ffe8447752eeac67bd53d494655641fb5dd805695593b5a7 |
| https://www.drbo.org/chapter/31037.htm | 1b4ccb17627a9edebc125583d4db4dc150f1a7a855e63f4ced15c95c71ea0db0 |
| https://www.drbo.org/chapter/31038.htm | 46d2638977c01b51a781dc0e20f74aca19082c09d5f0f7a024f0ba8bbb8ec4e3 |
| https://www.drbo.org/chapter/31039.htm | 63819f746f69f8e6be5ccdbfeae3436820b0741f5d826153703636886289911f |
| https://www.drbo.org/chapter/31040.htm | 037477c3417a159db8e63d0292d541f62ca6ec92b96731d429c8fa555ab774f8 |
| https://www.drbo.org/chapter/31041.htm | f8f09342de0a2c5a79da3ee77889815515eea65a80b77631c375ab3e8920f670 |
| https://www.drbo.org/chapter/31042.htm | 677044603df0c7d22ba7aa2d40eecc9641da1de839475c54ff0e28685a6b7674 |
| https://www.drbo.org/chapter/31043.htm | 4d3a47f6f470eff46b21b5597d93ad6244fb6f24c86f9d8b9ebb6b799f1d52c8 |
| https://www.drbo.org/chapter/31044.htm | 5b32733d174c87421e2d1b7fe6b4f91437b3eea362ebb6da06ceb7b38d5e237b |
| https://www.drbo.org/chapter/31045.htm | a7861d2bb613b26ff8c67fd3a20be503458651f64671c68a036c22fe08c78c36 |
| https://www.drbo.org/chapter/31046.htm | 182ed904d983e6e25ebf5c8a3f96479654048d71c8c8825d461f4e4ce551c988 |
| https://www.drbo.org/chapter/31047.htm | cb20421ec6a08be195a539d4577efb5bee08add45e28783b136ce1f9c784bc60 |
| https://www.drbo.org/chapter/31048.htm | ad2a73693f57f4c23fa76d6fa70fb226ceb95f6adf476987a70bd56edd9339f4 |
| https://www.drbo.org/chapter/32001.htm | 83f26c6bca458c64f647b86f4e37ee8149cf85a6d0836da1aff5ba133451c4a4 |
| https://www.drbo.org/chapter/32002.htm | 4f921684aeebc7def23bd4a1899fd8739caedb66c3cc5ccdcff97f1e2bd64ad6 |
| https://www.drbo.org/chapter/32003.htm | 0a305ecbe36883880872d4015d74d58f23f79267e7e011ac1c06d6ab4e2cf5b7 |
| https://www.drbo.org/chapter/32004.htm | e4bb07bf8616fa754df90990d0a7514c0ee2e936f38a80af4fbce59ba1dfd506 |
| https://www.drbo.org/chapter/32005.htm | a714a4346d5906f992521495fec1570cfa4fa8383afa18aefd682cd99841bd95 |
| https://www.drbo.org/chapter/32006.htm | 9b0755788d4da3239e4affa4d333fb73ba7e6f55b4f9a343f6060b3a5dbd5017 |
| https://www.drbo.org/chapter/32007.htm | 6190fc9038047b607a3bfdf201159b57c87947a5876d3c9ac3981b062ee15746 |
| https://www.drbo.org/chapter/32008.htm | a0f172e1e44b03dfff5e5443401560bb893ec8d6ca44d5ec2e4afe5a58353921 |
| https://www.drbo.org/chapter/32009.htm | bf3b15fb156647381dac3bae76a449c1b6a13245844d8b3ced8784c9414fdbfb |
| https://www.drbo.org/chapter/32010.htm | 230a01d5c357936b947025f51857a84ae152fc231e30b49cbbb0d2ba9dc021e9 |
| https://www.drbo.org/chapter/32011.htm | c7b8f5b5656f4975d68a305da03c2a19eb8d4f20b455fdf2f23f1423b120500b |
| https://www.drbo.org/chapter/32012.htm | 57331ca7061bc58e52985b4e849696cf8cbefa46417c9a091d05a253bfb27e70 |
| https://www.drbo.org/chapter/32013.htm | 0029b5f0027f99bfeeb27178b76f4c5c1803c5cebbac9d4a48be5614e2ba4c31 |
| https://www.drbo.org/chapter/32014.htm | 3d12914342934f757512db06270dbd1a8007b5eb078d8a3416791b3931a3c371 |
### Douay numbering, Job
| Vulgate | eng-dra |
|---------|---------|
| 32.19 | 32.18 |
| 39.35 | 39.34 |

| Vulgate verse restored from drbo.org | drbo.org text |
|--------------------------------------|---------------|
| 32.18 | For I am full of matter to speak of, and the spirit of my bowels straiteneth me. |
| 39.34 | What can I answer, who hath spoken inconsiderately? I will lay my hand upon my mouth. |
### Douay corrections, Job (`JOB_DOUAY_FIXES`, eng-dra → drbo.org)
Each row is one word-level difference between the eng-dra verse and the drbo.org verse; 163 edits in 145 verses.
| Job | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 1.7 | thou ? | thou? | 1 |
| 1.9 | vain ? | vain? | 1 |
| 1.10 | earth ? | earth? | 1 |
| 1.19 | to fell | to tell | 1 |
| 2.2 | thou ? | thou? | 1 |
| 2.3 | Cod, | God, | 1 |
| 2.3 | innocence ? | innocence? | 1 |
| 2.3 | sho uld | should | 1 |
| 2.5 | gut | But | 1 |
| 2.5 | gee | see | 1 |
| 2.6 | be | he | 1 |
| 2.10 | hast; | hast | 1 |
| 2.11 | a nd | and | 1 |
| 3.2 | and | And | 1 |
| 3.12 | breasts ? | breasts? | 1 |
| 3.26 | dissembled ? | dissembled? | 1 |
| 3.26 | silence ? | silence? | 1 |
| 5.16 | he | be | 1 |
| 5.17 | mall | man | 1 |
| 5.21 | he | be | 1 |
| 5.23 | pence | peace | 1 |
| 5.27 | oat: | out: | 1 |
| 6.3 | sorrow : | sorrow: | 1 |
| 6.30 | not And | not find | 1 |
| 7.4 | When shall | When shall I | 1 |
| 7.10 | my | any | 1 |
| 7.11 | month, | mouth, | 1 |
| 9.2 | with | with God. | 1 |
| 9.4 | peace ? | peace? | 1 |
| 9.7 | tile | the | 1 |
| 9.13 | mall | man | 1 |
| 9.30 | clean : | clean: | 1 |
| 11.8 | do ? | do? | 1 |
| 11.13 | Rut | But | 1 |
| 11.14 | lot | let | 1 |
| 12.14 | a. | a | 1 |
| 13.5 | men.. | men. | 1 |
| 13.9 | concealed ? | concealed? | 1 |
| 13.9 | dealings ? | dealings? | 1 |
| 13.15 | bill | kill | 1 |
| 13.17 | Sour | your | 1 |
| 14.4 | seed ? | seed? | 1 |
| 14.13 | a. | a | 1 |
| 15.7 | hills ? | hills? | 1 |
| 15.12 | things ? | things? | 1 |
| 15.13 | mouth ? | mouth? | 1 |
| 15.17 | me : | me: | 1 |
| 15.17 | mill | will | 1 |
| 15.30 | month. | mouth. | 1 |
| 16.23 | l | I | 1 |
| 19.1 | answered , | answered, | 1 |
| 19.18 | I | I was | 1 |
| 20.5 | that | That | 1 |
| 21.28 | prince ? | prince? | 1 |
| 21.34 | truth ? | truth? | 1 |
| 22.28 | it I | it | 1 |
| 23.13 | whatsoever is | whatsoever his | 1 |
| 28.15 | for it | for it. | 1 |
| 31.18 | womb :) | womb:) | 1 |
| 32.2 | indignation : | indignation: | 1 |
| 32.6 | said : | said: | 1 |
| 32.10 | speak : | speak: | 1 |
| 32.12 | considered : | considered: | 1 |
| 32.13 | say : | say: | 1 |
| 32.16 | spoken : | spoken: | 1 |
| 32.16 | more : | more: | 1 |
| 32.20 | little : | little: | 1 |
| 33.8 | words : | words: | 1 |
| 33.9 | sin : | sin: | 1 |
| 33.12 | justified : | justified: | 1 |
| 33.15 | beds : | beds: | 1 |
| 33.18 | corruption : | corruption: | 1 |
| 33.24 | say : | say: | 1 |
| 33.24 | corruption : | corruption: | 1 |
| 33.26 | him : | him: | 1 |
| 33.27 | say : | say: | 1 |
| 33.31 | me : | me: | 1 |
| 33.32 | speak : | speak: | 1 |
| 33.33 | me : | me: | 1 |
| 34.1 | said : | said: | 1 |
| 34.2 | me : | me: | 1 |
| 34.5 | said : | said: | 1 |
| 34.6 | lie : | lie: | 1 |
| 34.9 | said : | said: | 1 |
| 34.10 | me : | me: | 1 |
| 34.18 | king : | king: | 1 |
| 34.18 | apostate : | apostate: | 1 |
| 34.19 | princes : | princes: | 1 |
| 34.19 | man : | man: | 1 |
| 34.25 | works : | works: | 1 |
| 34.27 | ways : | ways: | 1 |
| 34.32 | me : | me: | 1 |
| 34.33 | I. : | I: | 1 |
| 34.36 | end : | end: | 1 |
| 34.37 | us : | us: | 1 |
| 35.1 | words : | words: | 1 |
| 35.2 | say : | say: | 1 |
| 35.3 | saidst : | saidst: | 1 |
| 35.3 | thee : | thee: | 1 |
| 35.8 | thee : | thee: | 1 |
| 35.9 | out : | out: | 1 |
| 35.10 | said : | said: | 1 |
| 35.14 | say : | say: | 1 |
| 35.14 | not : | not: | 1 |
| 36.1 | said : | said: | 1 |
| 36.2 | thee : | thee: | 1 |
| 36.8 | poverty : | poverty: | 1 |
| 36.10 | them : | them: | 1 |
| 36.16 | it : | it: | 1 |
| 36.18 | man : | man: | 1 |
| 36.21 | iniquity : | iniquity: | 1 |
| 36.23 | him : | him: | 1 |
| 36.26 | knowledge : | knowledge: | 1 |
| 36.27 | floods : | floods: | 1 |
| 37.11 | light : | light: | 1 |
| 37.12 | earth : | earth: | 1 |
| 37.14 | Job : | Job: | 1 |
| 37.19 | Shew | shew | 1 |
| 37.19 | him : | him: | 1 |
| 37.21 | light : | light: | 1 |
| 37.23 | worthily : | worthily: | 1 |
| 38.1 | said : | said: | 1 |
| 38.3 | man : | man: | 1 |
| 38.4 | earth ? | earth? | 1 |
| 38.8 | womb : | womb: | 1 |
| 38.9 | when | When | 1 |
| 38.10 | doors : | doors: | 1 |
| 38.11 | said : | said: | 1 |
| 38.14 | garment : | garment: | 1 |
| 38.19 | darkness : | darkness: | 1 |
| 38.21 | born ? | born? | 1 |
| 38.22 | hail : | hail: | 1 |
| 38.25 | thunder : | thunder: | 1 |
| 38.26 | dwelleth : | dwelleth: | 1 |
| 38.28 | rain ? | rain? | 1 |
| 38.35 | thee : | thee: | 1 |
| 39.4 | feed : | feed: | 1 |
| 39.18 | high : | high: | 1 |
| 39.25 | saith : | saith: | 1 |
| 39.25 | ha : | ha: | 1 |
| 39.30 | blood : | blood: | 1 |
| 39.31 | Job : | Job: | 1 |
| 39.33 | said : | said: | 1 |
| 39.35 | said : | said: | 1 |
| 40.1 | said : | said: | 1 |
| 40.2 | man : | man: | 1 |
| 40.3 | judgment : | judgment: | 1 |
| 40.15 | grass : | grass: | 1 |
| 40.18 | wonder : | wonder: | 1 |
| 40.27 | him : | him: | 1 |
| 41.1 | cruel : | cruel: | 1 |
| 41.7 | them : | them: | 1 |
| 41.14 | another : | another: | 1 |
| 42.1 | said : | said: | 1 |
| 42.4 | speak : | speak: | 1 |
| 42.7 | Themanite : | Themanite: | 1 |
| 42.7 | my, | me, | 1 |
| 42.8 | holocaust : | holocaust: | 1 |
| 42.8 | for you : | for you: | 1 |
| 42.8 | you : | you: | 1 |
| 42.11 | house : | house: | 1 |
| 42.11 | fold. | gold. | 1 |
| 42.15 | Job : | Job: | 1 |
### Douay style fixes, Job (`JOB_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
Job follows drbo.org word for word, style included. With both tables every drbo.org verse equals the built Job English.
| Job | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 14.13 | mayest | mayst | 1 |

### Douay numbering, Psalms
The Clementine Vulgate Psalms (Gallican Psalter) and drbo.org use Vulgate numbering. eng-dra Zefania book 19 uses Hebrew numbering for Ps 10-147, so `PSALMS_DOUAY_SOURCE` maps each Vulgate verse to its eng-dra verse. drbo.org splits some verses differently: `PSALMS_DRBO_SOURCE` maps Vulgate 9:22-39 to drbo.org 9:101-118, 115:1-10 to 115:10-19 and 147:1-9 to 147:12-20.

| Vulgate | joined with |
|---------|---------|
| 19.10 | 19.9 |
| 28.11 | 28.10 |
| 150.6 | 150.5 |

| Vulgate verse restored from drbo.org | drbo.org page | drbo.org text |
|--------------------------------------|---------------|---------------|
| Ps 15.10 | https://www.drbo.org/chapter/21015.htm | Because thou wilt not leave my soul in hell; nor wilt thou give thy holy one to see corruption. Thou hast made known to me the ways of life, thou shalt fill me with joy with thy countenance: at thy right hand are delights even to the end. |
| Ps 42.5 | https://www.drbo.org/chapter/21042.htm | To thee, O God my God, I will give praise upon the harp: why art thou sad, O my soul? and why dost thou disquiet me? Hope in God, for I will still give praise to him: the salvation of my countenance, and my God. |
| Ps 72.5 | https://www.drbo.org/chapter/21072.htm | They are not in the labour of men: neither shall they be scourged like other men. |
| Ps 72.6 | https://www.drbo.org/chapter/21072.htm | Therefore pride hath held them fast: they are covered with their iniquity and their wickedness. |
| Ps 125.6 | https://www.drbo.org/chapter/21125.htm | Going they went and wept, casting their seeds. But coming they shall come with joyfulness, carrying their sheaves. |
| Ps 127.3 | https://www.drbo.org/chapter/21127.htm | Thy wife as a fruitful vine, on the sides of thy house. Thy children as olive plants, round about thy table. |
| Ps 135.26 | https://www.drbo.org/chapter/21135.htm | Give glory to the God of heaven: for his mercy endureth for ever. Give glory to the Lord of lords: for his mercy endureth for ever. |
| Ps 141.4 | https://www.drbo.org/chapter/21141.htm | When my spirit failed me, then thou knewest my paths. In this way wherein I walked, they have hidden a snare for me. |
| Ps 144.13 | https://www.drbo.org/chapter/21144.htm | Thy kingdom is a kingdom of all ages: and thy dominion endureth throughout all generations. The Lord is faithful in all his words: and holy in all his works. |

### Douay corrections, Psalms (`PSALMS_DOUAY_FIXES`, eng-dra → drbo.org)
| Ps | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 1.3 | whosoever | whatsoever | 1 |
| 4.1 | of | for | 1 |
| 7.17 | comedown | come down | 1 |
| 8.5 | hi | him | 1 |
| 9.13 | remembered the | remembered them | 1 |
| 11.6 | win | will | 1 |
| 11.9 | best | hast | 1 |
| 15.1 | put trust | put my trust | 1 |
| 19.7 | fulfil | fulfill | 1 |
| 20.3 | end | and | 1 |
| 28.10 | hood | flood | 1 |
| 29.3 | then | thou | 1 |
| 30.2 | Iet | let | 1 |
| 30.8 | best | hast | 1 |
| 34.8 | upon him  | upon him | 1 |
| 34.8 | him : and let the net which he hath hidden catch him  | him | 1 |
| 34.17 | thou soul | thou my soul | 1 |
| 34.17 | malice  | malice | 1 |
| 34.28 | Any | And | 1 |
| 36.33 | leave | leave him | 1 |
| 37.19 | inequity | iniquity | 1 |
| 37.19 | iniquity  | iniquity | 1 |
| 37.20 | that I  | than I | 1 |
| 37.20 | they | they that | 1 |
| 39.16 | me : 'T is | me: Tis | 1 |
| 39.16 | 't is | tis | 1 |
| 40.14 | by | be | 1 |
| 41.4 | any | my | 1 |
| 41.4 | daily  | daily | 1 |
| 41.11 | be | by | 1 |
| 41.11 | day  | day | 1 |
| 43.18 | thee  | thee | 1 |
| 43.18 | they | thy | 1 |
| 43.24 | thou | thou thy | 1 |
| 51.2 | when | When | 1 |
| 51.2 | Achimelech | Achimelech. [1 Kings 22] | 1 |
| 52.1 | hear t | heart | 1 |
| 54.22 | they | They | 1 |
| 54.22 | oil, and | oil, and the same are darts. | 1 |
| 56.1 | cave | cave. [1 Kings 24] | 1 |
| 65.7 | he | be | 1 |
| 65.12 | thou hast set | Thou hast set | 1 |
| 65.12 | tire | fire | 1 |
| 69.4 | 'T is | Tis | 1 |
| 69.4 | 't is | tis | 1 |
| 70.7 | run | am | 1 |
| 70.15 | knows | known | 1 |
| 71.7 | sway | away | 1 |
| 75.4 | battie | battle | 1 |
| 77.8 | end | and | 1 |
| 77.14 | of | of fire. | 1 |
| 77.53 | band | and | 1 |
| 77.70 | hocks | flocks | 1 |
| 77.72 | skilfulness | skillfulness | 1 |
| 79.1 | he | be | 1 |
| 79.9 | cut | out | 1 |
| 83.2 | host | hosts | 1 |
| 83.7 | in the vale | In the vale | 1 |
| 83.7 | be | he | 1 |
| 84.4 | best | hast | 1 |
| 89.9 | considered spider | considered as a spider | 1 |
| 94.8 | To day | Today | 1 |
| 97.1 | anew | a new | 1 |
| 97.3 | mercy | mercy and | 1 |
| 97.6 | with | With | 1 |
| 97.6 | comet | cornet | 1 |
| 97.7 | let | Let | 1 |
| 97.7 | end | and | 1 |
| 101.26 | end | and | 1 |
| 102.8 | ford | Lord | 1 |
| 106.12 | and their | and there | 1 |
| 108.2 | thy | my | 1 |
| 108.3 | spoken against | spoken against me | 1 |
| 108.11 | userer | usurer | 1 |
| 108.16 | show | shew | 1 |
| 108.21 | with for | with me for | 1 |
| 108.21 | names | name's | 1 |
| 108.21 | me. | me, | 1 |
| 108.29 | the their | their | 1 |
| 111.5 | showeth | sheweth | 1 |
| 111.7 | hear | fear | 1 |
| 113.2 | Judea | Judea was | 1 |
| 117.1 | to | to the | 1 |
| 117.27 | alter | altar | 1 |
| 118.8 |  BETH |  | 1 |
| 118.16 |  GIMEL |  | 1 |
| 118.22 | from | from me | 1 |
| 118.24 |  DALETH |  | 1 |
| 118.26 | tech | teach | 1 |
| 118.32 |  HE |  | 1 |
| 118.40 |  VAU |  | 1 |
| 118.48 |  ZAIN |  | 1 |
| 118.56 |  HETH |  | 1 |
| 118.57 | the | thy | 1 |
| 118.64 |  TETH |  | 1 |
| 118.72 |  JOD |  | 1 |
| 118.80 |  CAPH |  | 1 |
| 118.88 |  LAMED |  | 1 |
| 118.96 |  MEM |  | 1 |
| 118.104 |  NUN |  | 1 |
| 118.112 |  SAMECH |  | 1 |
| 118.120 |  AIN |  | 1 |
| 118.128 |  PHE |  | 1 |
| 118.136 |  SADE |  | 1 |
| 118.144 |  COPH |  | 1 |
| 118.150 | the | thy | 1 |
| 118.152 |  RES |  | 1 |
| 118.153 | the | thy | 1 |
| 118.160 |  SIN |  | 1 |
| 118.168 |  TAU |  | 1 |
| 119.7 | hate | hated | 1 |
| 120.8 | keep thy going | keep thy coming | 1 |
| 122.2 | as the eyes of the | as the eyes of | 1 |
| 123.7 | followers | fowlers | 1 |
| 135.11 | brought | brought out | 1 |
| 137.1 | lord | Lord | 1 |
| 137.1 | his | the | 1 |
| 138.2 | thou | Thou | 1 |
| 138.2 | know | known | 1 |
| 139.4 | saps | asps | 1 |
| 140.1 | the | thee | 1 |
| 141.1 | Kings | Kings 24] | 1 |
| 148.8 | fulfil | fulfill | 1 |

### Douay style fixes, Psalms (`PSALMS_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)
| Ps | shipped (eng-dra) | drbo.org | count |
|-----|-------------------|----------|-------|
| 3.2 | many | Many | 1 |
| 4.10 | for | For | 1 |
| 5.10 | for | For | 1 |
| 7.1 | 16. | 16 | 1 |
| 7.8 | and | And | 1 |
| 8.7 | and | And | 1 |
| 9.8 | but | But | 1 |
| 9.9 | and | And | 1 |
| 11.8 | us. | us | 1 |
| 12.5 | lest | Lest | 1 |
| 12.6 | but | But | 1 |
| 13.4 | bread  | bread | 1 |
| 14.5 | he | He | 1 |
| 16.10 | they | They | 1 |
| 16.14 | from the enemies | From the enemies | 1 |
| 17.1 | 22. | 22 | 1 |
| 17.47 | exalted  | exalted | 1 |
| 17.51 | anointed  | anointed | 1 |
| 18.14 | and from | And from | 1 |
| 21.12 | depart | Depart | 1 |
| 22.3 | he | He | 1 |
| 33.1 | 21. | 21 | 1 |
| 34.1 | me  | me | 1 |
| 34.2 | shield  | shield | 1 |
| 34.3 | me  | me | 1 |
| 34.3 | soul  | soul | 1 |
| 34.5 | wind  | wind | 1 |
| 34.7 | destruction  | destruction | 1 |
| 34.10 | say  | say | 1 |
| 34.12 | good  | good | 1 |
| 34.14 | please  | please | 1 |
| 34.15 | together  | together | 1 |
| 34.16 | not  | not | 1 |
| 34.16 | scorn  | scorn | 1 |
| 34.19 | me  | me | 1 |
| 34.21 | said  | said | 1 |
| 34.22 | silent  | silent | 1 |
| 34.23 | judgment  | judgment | 1 |
| 34.25 | hearts  | hearts | 1 |
| 34.25 | mind  | mind | 1 |
| 34.25 | say  | say | 1 |
| 34.26 | blush  | blush | 1 |
| 34.27 | always  | always | 1 |
| 35.2 | sin  | sin | 1 |
| 35.4 | guile  | guile | 1 |
| 35.5 | good  | good | 1 |
| 35.7 | Lord  | Lord | 1 |
| 36.9 | off  | off | 1 |
| 36.10 | be  | be | 1 |
| 36.12 | man  | man | 1 |
| 36.13 | him  | him | 1 |
| 36.14 | sword  | sword | 1 |
| 36.19 | filled  | filled | 1 |
| 36.20 | because | Because | 1 |
| 36.22 | land  | land | 1 |
| 36.28 | saints  | saints | 1 |
| 36.30 | wisdom  | wisdom | 1 |
| 36.34 | way  | way | 1 |
| 36.34 | land  | land | 1 |
| 36.36 | not  | not | 1 |
| 36.37 | justice  | justice | 1 |
| 36.38 | together  | together | 1 |
| 36.40 | them  | them | 1 |
| 37.3 | me  | me | 1 |
| 37.4 | wrath  | wrath | 1 |
| 37.5 | head  | head | 1 |
| 37.7 | end  | end | 1 |
| 37.9 | exceedingly  | exceedingly | 1 |
| 37.12 | off  | off | 1 |
| 37.14 | not  | not | 1 |
| 37.15 | not  | not | 1 |
| 37.16 | hoped  | hoped | 1 |
| 37.17 | me  | me | 1 |
| 37.18 | scourges  | scourges | 1 |
| 37.22 | God  | God | 1 |
| 38.2 | ways  | ways | 1 |
| 38.3 | things  | things | 1 |
| 38.4 | me  | me | 1 |
| 38.5 | tongue  | tongue | 1 |
| 38.5 | days  | days | 1 |
| 38.6 | measurable  | measurable | 1 |
| 38.6 | vanity  | vanity | 1 |
| 38.7 | image  | image | 1 |
| 38.7 | up  | up | 1 |
| 38.9 | iniquities  | iniquities | 1 |
| 38.12 | thou hast corrected | Thou hast corrected | 1 |
| 38.12 | spider  | spider | 1 |
| 38.13 | supplication  | supplication | 1 |
| 38.13 | silent  | silent | 1 |
| 39.4 | fear  | fear | 1 |
| 39.6 | God  | God | 1 |
| 39.7 | require  | require | 1 |
| 39.8 | then | Then | 1 |
| 39.9 | that | That | 1 |
| 39.9 | will  | will | 1 |
| 39.10 | lips  | lips | 1 |
| 39.11 | heart  | heart | 1 |
| 39.12 | me  | me | 1 |
| 39.13 | head  | head | 1 |
| 39.17 | thee  | thee | 1 |
| 39.17 | always  | always | 1 |
| 39.18 | poor  | poor | 1 |
| 39.18 | protector  | protector | 1 |
| 40.2 | poor  | poor | 1 |
| 40.3 | earth  | earth | 1 |
| 40.4 | sorrow  | sorrow | 1 |
| 40.5 | me  | me | 1 |
| 40.7 | things  | things | 1 |
| 40.8 | me  | me | 1 |
| 40.9 | word  | word | 1 |
| 40.11 | again  | again | 1 |
| 40.12 | me  | me | 1 |
| 40.13 | innocence  | innocence | 1 |
| 41.5 | me  | me | 1 |
| 41.5 | God  | God | 1 |
| 41.6 | him  | him | 1 |
| 41.7 | and my | And my | 1 |
| 41.7 | myself  | myself | 1 |
| 41.10 | God  | God | 1 |
| 41.12 | him  | him | 1 |
| 42.1 | holy  | holy | 1 |
| 42.2 | strength  | strength | 1 |
| 42.3 | truth  | truth | 1 |
| 42.4 | God  | God | 1 |
| 43.2 | ears  | ears | 1 |
| 43.3 | them  | them | 1 |
| 43.4 | sword  | sword | 1 |
| 43.4 | countenance  | countenance | 1 |
| 43.6 | horn  | horn | 1 |
| 43.7 | bow  | bow | 1 |
| 43.8 | us  | us | 1 |
| 43.9 | long  | long | 1 |
| 43.10 | shame  | shame | 1 |
| 43.11 | enemies  | enemies | 1 |
| 43.12 | eaten  | eaten | 1 |
| 43.13 | price  | price | 1 |
| 43.15 | Gentiles  | Gentiles | 1 |
| 43.16 | me  | me | 1 |
| 43.17 | me  | me | 1 |
| 43.19 | back  | back | 1 |
| 43.20 | affliction  | affliction | 1 |
| 43.21 | god  | god | 1 |
| 43.22 | things  | things | 1 |
| 43.22 | long  | long | 1 |
| 43.25 | dust  | dust | 1 |
| 44.2 | word | word: | 1 |
| 44.3 | ever | ever. | 1 |
| 44.10 | the | The | 1 |
| 44.15 | clothed | Clothed | 1 |
| 45.10 | making | Making | 1 |
| 47.7 | trembling | Trembling | 1 |
| 48.10 | and | And | 1 |
| 48.12 | and | And | 1 |
| 49.2 | out | Out | 1 |
| 49.16 | mouth  | mouth | 1 |
| 49.21 | these | These | 1 |
| 50.2 | when | When | 1 |
| 54.1 | In | in | 1 |
| 54.3 | be | Be | 1 |
| 54.4 | at the voice | At the voice | 1 |
| 54.12 | and injustice | And injustice | 1 |
| 54.21 | he | He | 1 |
| 55.1 | pillar  | pillar | 1 |
| 55.8 | for | For | 1 |
| 56.5 | and he | And he | 1 |
| 56.12 | heavens, | heavens: | 1 |
| 58.8 | us  | us | 1 |
| 58.11 | my | My | 1 |
| 58.14 | when they are consumed: when | When they are consumed: when | 1 |
| 58.15 | evening, | evening | 1 |
| 59.2 | when | When | 1 |
| 60.4 | for | For | 1 |
| 60.8 | search  | search | 1 |
| 61.13 | and | And | 1 |
| 62.8 | because | Because | 1 |
| 62.9 | my | My | 1 |
| 63.2 | thee  | thee | 1 |
| 63.5 | to | To | 1 |
| 63.8 | and | And | 1 |
| 63.9 | and | And | 1 |
| 63.10 | and every | And every | 1 |
| 64.6 | wonderful | Wonderful | 1 |
| 64.8 | who | Who | 1 |
| 64.9 | and they | And they | 1 |
| 65.2 | sing | Sing | 1 |
| 65.14 | which | Which | 1 |
| 66.7 | the | The | 1 |
| 66.8 | may | May | 1 |
| 67.6 | who | Who | 1 |
| 67.32 | ambassadors | Ambassadors | 1 |
| 67.34 | who | Who | 1 |
| 67.35 | give | Give | 1 |
| 70.2 | deliver | Deliver | 1 |
| 70.19 | and | And | 1 |
| 70.20 | earth  | earth | 1 |
| 71.16 | exalted  | exalted | 1 |
| 71.17 | evermore  | evermore | 1 |
| 72.22 | and I am | And I am | 1 |
| 73.5 | and they | And they | 1 |
| 73.6 | they have cut | They have cut | 1 |
| 73.11 | ever  | ever | 1 |
| 74.3 | when | When | 1 |
| 74.8 | for | For | 1 |
| 74.9 | for | For | 1 |
| 75.13 | even | Even | 1 |
| 76.16 | with | With | 1 |
| 76.19 | the voice | The voice | 1 |
| 76.21 | Aaron | Aaron. | 1 |
| 77.6 | that another | That another | 1 |
| 77.30 | they were | They were | 1 |
| 77.31 | and the | And the | 1 |
| 77.44 | might, | might | 1 |
| 78.11 | let | Let | 1 |
| 79.3 | before | Before | 1 |
| 80.10 | there | There | 1 |
| 82.7 | the tabernacles | The tabernacles | 1 |
| 82.13 | who | Who | 1 |
| 83.3 | my soul | My soul | 1 |
| 83.13 | innocence  | innocence | 1 |
| 87.6 | free | Free | 1 |
| 87.10 | my eyes | My eyes | 1 |
| 88.13 | the north | The north | 1 |
| 88.14 | thy arm | Thy arm | 1 |
| 88.15 | justice | Justice | 1 |
| 88.16 | blessed | Blessed | 1 |
| 88.17 | and in thy name | And in thy name | 1 |
| 88.37 | his | His | 1 |
| 89.5 | things | Things | 1 |
| 89.10 | the days | The days | 1 |
| 89.12 | can | Can | 1 |
| 91.9 | but | But | 1 |
| 91.16 | that | That | 1 |
| 92.4 | with | With | 1 |
| 95.8 | bring | Bring | 1 |
| 95.9 | adore | Adore | 1 |
| 95.12 | the fields | The fields | 1 |
| 95.13 | before | Before | 1 |
| 97.9 | at | At | 1 |
| 98.4 | and the | And the | 1 |
| 98.7 | he spoke | He spoke | 1 |
| 99.5 | for the | For the | 1 |
| 100.2 | and | And | 1 |
| 102.14 | for | For | 1 |
| 102.15 | man | Man | 1 |
| 102.18 | to such | To such | 1 |
| 103.2 | and | And | 1 |
| 103.3 | who coverest | Who coverest | 1 |
| 103.15 | and that wine | And that wine | 1 |
| 103.17 | there | There | 1 |
| 104.19 | until | Until | 1 |
| 105.22 | wondrous | Wondrous | 1 |
| 105.25 | and | And | 1 |
| 105.33 | because | Because | 1 |
| 105.36 | and served | And served | 1 |
| 105.39 | and was | And was | 1 |
| 105.43 | many | Many | 1 |
| 106.15 | him: | him, | 1 |
| 106.31 | him: | him, | 1 |
| 107.7 | that | That | 1 |
| 108.15 | lord | Lord | 1 |
| 108.31 | persecutors | persecutors. | 1 |
| 110.2 | wills | wills. | 1 |
| 110.5 | he | He | 1 |
| 110.6 | he | He | 1 |
| 110.10 | the fear | The fear | 1 |
| 111.6 | because | Because | 1 |
| 111.8 | his heart | His heart | 1 |
| 112.6 | and looketh | And looketh | 1 |
| 112.7 | : |  | 1 |
| 114.4 | and | And | 1 |
| 115.6 | precious | Precious | 1 |
| 115.10 | in the courts | In the courts | 1 |
| 117.12 | them | them. | 1 |
| 118.34 | law  | law | 1 |
| 118.79 | me" | me | 1 |
| 118.165 | block | block. | 1 |
| 119.3 | tongue. | tongue? | 1 |
| 119.5 | cedar | Cedar | 1 |
| 119.6 | my | My | 1 |
| 123.2 | against us | against us, | 1 |
| 123.3 | perhaps | Perhaps | 1 |
| 123.4 | perhaps | Perhaps | 1 |
| 124.2 | in | In | 1 |
| 125.1 | lord | Lord | 1 |
| 126.3 | behold | Behold | 1 |
| 128.5 | let | Let | 1 |
| 129.5 | my | My | 1 |
| 132.3 | as | As | 1 |
| 139.6 | the proud | The proud | 1 |
| 140.6 | their | Their | 1 |
| 140.7 | as | As | 1 |
| 142.4 | and | And | 1 |
| 142.10 | teach | Teach | 1 |
| 142.11 | for | For | 1 |
| 142.12 | and | And | 1 |
| 143.14 | their oxen | Their oxen | 1 |
| 145.3 | in the | In the | 1 |
| 145.6 | who | Who | 1 |
| 145.8 | the Lord enlighteneth | The Lord enlighteneth | 1 |
| 148.2 | him  | him | 1 |
| 148.5 | praise | Praise | 1 |
| 148.13 | for | For | 1 |

Scriba Psalms gloss file `tools/pipeline/data/psalms_scriba_final.json` sha256 `27c0ec81959ccd33e3e3b1e0a5ecfc33bc7e521295c45d6cf8348b8257673d2b`, 5813 rows.

### Douay OCR fixes, Proverbs

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 3.4 | shalt And grace | shalt find grace | 1 |
| 3.7 | I Be | Be | 1 |
| 5.13 | in- dined | inclined | 1 |
| 5.19 | he | be | 1 |
| 6.20 | beep | keep | 1 |
| 7.20 | mill | will | 1 |
| 8.11 | ,11For | For | 1 |
| 8.11 | to | to it. | 1 |
| 8.29 | be | he | 1 |
| 9.17 | hid den | hidden | 1 |
| 9.18 |  The Parables of Solomon |  | 1 |
| 12.13 | mall | man | 1 |
| 13.16 | mall | man | 1 |
| 13.21 | ,21Evil | Evil | 1 |
| 14.2 | Cis | is | 1 |
| 18.3 | sine | sins | 1 |
| 18.4 | men | man | 1 |
| 18.16 | may | way | 1 |
| 19.3 | seeps | steps | 1 |
| 20.1 | shell | shall | 1 |
| 20.30 | in- ward | inward | 1 |
| 21.5 | al- ways | always | 1 |
| 21.9 | women | woman | 1 |
| 22.16 | in- crease | increase | 1 |
| 24.12 | end | and | 1 |
| 24.13 | Fat | Eat | 1 |
| 24.16 | mall | man | 1 |
| 25.8 | after- ward | afterward | 1 |
| 25.24 | m | in | 1 |
| 28.2 | sine | sins | 1 |
| 29.3 | bar lots | harlots | 1 |
| 30.33 | papa | paps | 1 |
| 31.21 | dl | all | 1 |
| 31.24 | end | and | 1 |
| 1.8 | mother  | mother | 1 |
| 3.9 | fruits  | fruits | 1 |
| 3.15 | riches  | riches | 1 |
| 3.20 | dew | dew. | 1 |
| 3.28 | to morrow | tomorrow | 1 |
| 5.20 | another  | another | 1 |
| 8.1 | voice  | voice | 1 |
| 12.2 | Lord  | Lord | 1 |
| 14.8 | a. | a | 1 |
| 16.14 | death  | death | 1 |
| 16.29 | good | good. | 1 |
| 17.27 | words. | words, | 1 |
| 19.25 | being; | being | 1 |
| 21.26 | day  | day | 1 |
| 22.17 | doctrine  | doctrine | 1 |
| 22.20 | knowledge  | knowledge | 1 |
| 25.14 | fulfil | fulfill | 1 |
| 26.18 | death  | death | 1 |
| 27.1 | to morrow | tomorrow | 1 |
| 27.7 | honeycomb  | honeycomb | 1 |
| 27.23 | flocks  | flocks | 1 |

### Douay OCR fixes, Ecclesiastes

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.22 | bath | hath | 1 |
| 2.23 | axe | are | 1 |
| 3.11 | flnd | find | 1 |
| 5.11 | lttle | little | 1 |
| 9.11 | skilful | skillful | 1 |
| 10.3 | be | he | 1 |
| 10.15 | bow | how | 1 |

### Douay style fixes, Ecclesiastes (`ECCLESIASTES_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 7.13 | defence : but | defence: but | 1 |

### Douay OCR fixes, Canticle of Canticles

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 5.13 | myrrb | myrrh | 1 |
| 7.1 | skilful | skillful | 1 |
| 8.9 | or | of | 1 |

### Douay style fixes, Canticle of Canticles (`CANTICLE_DOUAY_STYLE_FIXES`, eng-dra → drbo.org)

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 3.8 | war : every | war: every | 1 |
| 3.10 | purple : the | purple: the | 1 |
| 6.12 | Sulamitess : return | Sulamitess: return | 1 |

### Douay OCR fixes, Wisdom
Wisdom (`Wis`, `0.1.45-poc`) ships 19 chapters and 439 verses from `vendor/open-bibles/eng-dra-wisdom.zefania.xml` (extracted from `eng-dra.zefania.xml` book 80) verified word for word against drbo.org (`25001.htm`–`25019.htm`, 0/439 mismatches, 0 joins, 0 restores, 0 metaGaps). `WISDOM_DOUAY_FIXES` applies 7 counted error fixes in 7 verses (`Wis.1.3` `seperate` → `separate`, `Wis.8.7` `anad` → `and`, `Wis.10.1` `preseved` → `preserved`, `Wis.13.18` `suspplication` → `supplication`, `Wis.14.26` `uncleaness` → `uncleanness`, `Wis.15.6` `them,and` → `them, and`, `Wis.16.26` `preseveth` → `preserveth`), and `WISDOM_DOUAY_STYLE_FIXES` applies 4 counted style fixes (`Wis.11.9` `Shewing` → `shewing`, `Wis.13.11` `skilfully` → `skillfully`, `Wis.13.14` `vermillion` → `vermilion`, `Wis.14.4` `Shewing` → `shewing`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.3 | seperate | separate | 1 |
| 8.7 | anad | and | 1 |
| 10.1 | preseved | preserved | 1 |
| 11.9 | Shewing | shewing | 1 |
| 13.11 | skilfully | skillfully | 1 |
| 13.14 | vermillion | vermilion | 1 |
| 13.18 | suspplication | supplication | 1 |
| 14.4 | Shewing | shewing | 1 |
| 14.26 | uncleaness | uncleanness | 1 |
| 15.6 | them,and | them, and | 1 |
| 16.26 | preseveth | preserveth | 1 |

### Douay source, Ecclesiasticus (Sirach)
Ecclesiasticus (`Sir`, `0.1.46-poc`) ships 51 chapters and 1,592 verses from Clementine Vulgate USFX (`vendor/open-bibles/lat-clementine-sirach.usfx.xml`, book `SIR`). Because `eng-dra.zefania.xml` omits Ecclesiasticus, its Douay-Rheims Challoner text is sourced directly from pinned `vendor/drbo/drbo_douay.json` (`26001.htm`–`26051.htm`, 1,591 verses, 0/1,591 mismatches, 0 error fixes, 0 style fixes, 0 restores, 1 join / 1 metaGap: `Sir.29.17` joined with `Sir.29.16`, shifting `Sir.29.18`–`29.35` to drbo `Sir.29.17`–`29.34`).

### Douay OCR fixes, Isaias (Isaiah)
Isaias (`Isa`, `0.1.47-poc`) ships 66 chapters and 1,292 verses from `vendor/open-bibles/eng-dra-isaiah.zefania.xml`, verified word for word against drbo.org (`27001.htm`–`27066.htm`). `ISAIAH_DOUAY_FIXES` applies 146 counted fixes in 128 verses. Numbering: Vulgate 45:24–25 read eng-dra 45:25–26, Vulgate 46:13 reads eng-dra 46:12 (`ISAIAH_DOUAY_SOURCE`); Vulgate 46:12 is joined with 46:11 (`DOUAY_JOINED`). 22 verses ship the drbo.org text verbatim (`DRBO_RESTORES`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.1 | Amos I | Amos, | 1 |
| 1.1 | of Juda | of Juda. | 1 |
| 1.13 | tome | to me | 1 |
| 1.19 | if | If | 1 |
| 1.22 | dress | dross | 1 |
| 1.23 | the run | they run | 1 |
| 1.23 | cometh | cause cometh | 1 |
| 1.25 | dress | dross | 1 |
| 1.26 | And I will restore thy judges se they were before, and thy counsellors as of old. After this thou shalt be called the city of the just, a faithful city. | And I will restore thy judges as they were before, and thy counsellors as of old. After this thou shalt be called the city of the just, a faithful city. | 1 |
| 2.21 | ,21And | And | 1 |
| 3.3 | skilful | skillful | 1 |
| 3.18 | end | and | 1 |
| 5.21 | Woe to you that rue wise in your own eyes, and prudent in your own conceits. | Woe to you that are wise in your own eyes, and prudent in your own conceits. | 1 |
| 5.24 | dame | flame | 1 |
| 5.24 | se | as | 1 |
| 5.28 | hint | flint | 1 |
| 6.2 | hew | flew | 1 |
| 6.13 | show as a turpentine tree, and as an oak that spreadeth its branches: that which shall stand therein, shall be a holy | shew as a turpentine tree, and as an oak that spreadeth its branches: that which shall stand therein, shall be a holy | 1 |
| 7.1 | Basin | Rasin | 1 |
| 7.3 | a in | in | 1 |
| 7.3 | held | field | 1 |
| 7.4 | end | and | 1 |
| 7.8 | Basin | Rasin | 1 |
| 8.1 | sway | away | 1 |
| 8.6 | Basin | Rasin | 1 |
| 8.9 | end | and | 1 |
| 8.14 | or | of | 1 |
| 9.4 | best | hast | 1 |
| 9.17 | shell | shall | 1 |
| 9.17 | bend | hand | 1 |
| 9.20 | shell | shall | 1 |
| 10.9 | kings  | kings | 1 |
| 10.10 | king- dome | kingdoms | 1 |
| 11.4 | land | and | 1 |
| 13.5 | tile | the | 1 |
| 13.13 | tierce | fierce | 1 |
| 14.11 | ,11Thy | Thy | 1 |
| 15.2 | ton | on | 1 |
| 19.21 | per- form | perform | 1 |
| 21.2 | unfaithfully  | unfaithfully | 1 |
| 21.11 | eight | night | 1 |
| 22.13 | to morrow | tomorrow | 1 |
| 22.19 | From | from | 1 |
| 24.5 | in- habitants | inhabitants | 1 |
| 24.20 | fell | fall | 1 |
| 24.23 | fend | And | 1 |
| 26.14 | best | hast | 1 |
| 27.1 | see | sea | 1 |
| 27.4 | m | me | 1 |
| 27.10 | wilderness  | wilderness | 1 |
| 28.15 | said  | said | 1 |
| 28.18 | Sour | your | 1 |
| 28.20 | can- not | cannot | 1 |
| 28.26 | judgment  | judgment | 1 |
| 30.1 | sill | sin | 1 |
| 30.3 | the- | the | 1 |
| 30.18 | be may | he may | 1 |
| 30.19 | For the people of Sion shall dwell in Jerusalem: weeping thou shalt not weep, he will surely have pity on thee: at the voice of thy cry, se soon as he shell hear, he will answer thee. | For the people of Sion shall dwell in Jerusalem: weeping thou shalt not weep, he will surely have pity on thee: at the voice of thy cry, as soon as he shall hear, he will answer thee. | 1 |
| 30.24 | pro vender | provender | 1 |
| 30.26 | se | as | 1 |
| 30.30 | dame | flame | 1 |
| 31.1 | me many | are many: and in horsemen, because they are very strong | 1 |
| 31.1 | in horsemen, because they me very strong: | have not trusted in the Holy One of Israel, | 1 |
| 31.1 | trusted in the Holy One of Israel, and have not sought | sought | 1 |
| 31.3 | al | all | 1 |
| 32.1 | shell | shall | 1 |
| 32.8 | shah | shall | 1 |
| 32.11 | yen | you | 1 |
| 32.14 | docks | flocks | 1 |
| 32.15 | Until the spirit be poured upon us from on high: and the desert shall be se a charmel, and charmel shall be counted for a forest. | Until the spirit be poured upon us from on high: and the desert shall be as a charmel, and charmel shall be counted for a forest. | 1 |
| 33.21 | it place | a place | 1 |
| 34.2 | if | is | 1 |
| 34.3 | slink | stink | 1 |
| 36.2 | held | field | 1 |
| 36.16 | dg | fig | 1 |
| 37.8 | end | and | 1 |
| 37.8 | W For | For | 1 |
| 37.11 | hare | have | 1 |
| 37.24 | out | cut | 1 |
| 37.24 | end | and | 1 |
| 37.31 | upward  | upward | 1 |
| 38.12 | out | cut | 1 |
| 38.17 | best | hast | 1 |
| 38.22 | bed | had | 1 |
| 38.22 | shah be | shall be | 1 |
| 38.22 | shah | shall | 1 |
| 39.3 | Babylon | Babylon. | 1 |
| 39.5 | Rear | Hear | 1 |
| 40.6 | held | field | 1 |
| 40.7 | dower | flower | 1 |
| 40.20 | skilful | skillful | 1 |
| 40.21 | earth  | earth | 1 |
| 41.18 | bills | hills | 1 |
| 41.26 | bath | hath | 1 |
| 42.9 | head | hear | 1 |
| 42.10 | Lora | Lord | 1 |
| 43.5 | will. | will | 1 |
| 43.21 | my- self | myself | 1 |
| 43.27 | brat | first | 1 |
| 44.6 | brat | first | 1 |
| 45.14 | thins | thine | 1 |
| 45.17 | as | an | 1 |
| 45.17 | con- founded | confounded | 1 |
| 47.10 | best trusted | hast trusted | 1 |
| 47.10 | best said in thy heart: I am, and besides | hast said in thy heart: I am, and besides | 1 |
| 47.14 | them- selves | themselves | 1 |
| 47.14 | dames | flames | 1 |
| 47.15 | best | hast | 1 |
| 49.7 | end | and | 1 |
| 49.9 | Shew | shew | 1 |
| 49.18 | se | as | 1 |
| 49.19 | end | and | 1 |
| 50.11 | dames, | flames, | 1 |
| 50.11 | dames | flames | 1 |
| 51.21 | no | not | 1 |
| 52.8 | shah | shall | 1 |
| 52.8 | Sion | Sion. | 1 |
| 53.8 | oh | off | 1 |
| 54.6 | For the Lord hath called thee as woman forsaken and mourning in spirit, end se a wife cast off from her youth, said thy God. | For the Lord hath called thee as woman forsaken and mourning in spirit, and as a wife cast off from her youth, said thy God. | 1 |
| 55.2 | breed | bread | 1 |
| 55.3 | lire | live | 1 |
| 55.12 | yen | you | 1 |
| 55.12 | shah | shall | 1 |
| 56.1 | Lord  | Lord | 1 |
| 56.12 | to day | today | 1 |
| 56.12 | to morrow | tomorrow | 1 |
| 57.8 | best | hast | 1 |
| 57.16 | end breathings | and breathings | 1 |
| 58.2 | sad | and | 1 |
| 58.4 | strife. | strife, | 1 |
| 58.8 | end | and | 1 |
| 58.11 | fail | fail. | 1 |
| 59.13 | transgression  | transgression | 1 |
| 59.14 | bath | hath | 1 |
| 59.20 | a, | a | 1 |
| 60.4 | shah | shall | 1 |
| 60.13 | Ar | fir | 1 |
| 61.3 | hint | him | 1 |
| 62.6 | wails | walls | 1 |
| 65.10 | hocks | flocks | 1 |
| 65.17 | shell | shall | 1 |
| 65.18 | end | and | 1 |
| 66.4 | y because | because | 1 |
| 66.12 | end | and | 1 |
| 66.14 | shah | shall | 1 |
| 66.24 | shah | shall | 1 |

### drbo.org restores, Isaias

| verse | drbo.org |
|-------|----------|
| Isa 5.1 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.2 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.3 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.4 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.5 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.6 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.7 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.8 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.9 | https://www.drbo.org/chapter/27005.htm |
| Isa 5.10 | https://www.drbo.org/chapter/27005.htm |
| Isa 22.25 | https://www.drbo.org/chapter/27022.htm |
| Isa 25.1 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.2 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.3 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.4 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.5 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.6 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.7 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.8 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.9 | https://www.drbo.org/chapter/27025.htm |
| Isa 25.10 | https://www.drbo.org/chapter/27025.htm |
| Isa 45.23 | https://www.drbo.org/chapter/27045.htm |

### Douay OCR fixes, Jeremias (Jeremiah)
Jeremias (`Jer`, `0.1.48-poc`) ships 52 chapters and 1,363 verses from `vendor/open-bibles/eng-dra-jeremiah.zefania.xml`, verified word for word against drbo.org (`28001.htm`–`28052.htm`). `JEREMIAH_DOUAY_FIXES` applies 230 counted fixes in 196 verses. Numbering (`JEREMIAH_DOUAY_SOURCE`): eng-dra 21:13 is a dummy verse ("dummy verses inserted by amos") and 21:15 holds drbo.org 21:14, so Vulgate 21:13–14 read eng-dra 21:14–15. eng-dra 31:32 is a dummy verse and 31:34 is blank, so Vulgate 31:32 reads eng-dra 31:33 and Vulgate 31:33–31:40 read eng-dra 31:35–31:42. No verse ships the drbo.org text as a restore.

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.16 | judgements | judgments | 1 |
| 1.17 | presence : for | presence: for | 1 |
| 2.7 | ad | and | 1 |
| 2.9 | judgement | judgment | 1 |
| 2.11 | gods,: but | gods: but | 1 |
| 2.29 | judgement | judgment | 1 |
| 2.33 | endeavor | endeavour | 1 |
| 2.35 | judgement | judgment | 1 |
| 3.2 | prostuted | prostituted | 1 |
| 3.17 | thrown | throne | 1 |
| 3.19 | cease | not cease | 1 |
| 3.25 | theLord | the Lord | 1 |
| 4.2 | judgement | judgment | 1 |
| 4.9 | amazed | amazed. | 1 |
| 4.18 | They | Thy | 1 |
| 5.1 | fins | find | 1 |
| 5.1 | judgement | judgment | 1 |
| 5.4 | judgement | judgment | 1 |
| 5.5 | known | know | 1 |
| 5.5 | judgement | judgment | 1 |
| 5.7 | thy | Thy | 1 |
| 5.8 | neighbor | neighbour | 1 |
| 5.19 | thou | Thou | 1 |
| 5.24 | fullness | fulness | 1 |
| 5.28 | andhave | and have | 1 |
| 5.28 | judgement | judgment | 1 |
| 6.12 | for my | forth my | 1 |
| 6.15 | commmitted | committed | 1 |
| 6.21 | neighbor | neighbour | 1 |
| 7.5 | judgement | judgment | 1 |
| 7.5 | neighbor | neighbour | 1 |
| 7.6 | opress | oppress | 1 |
| 7.19 | contenance | countenance | 1 |
| 7.33 | non | none | 1 |
| 7.34 | ot | to | 1 |
| 7.34 | coice | voice | 1 |
| 8.12 | know | known | 1 |
| 9.4 | neighbor | neighbour | 1 |
| 9.4 | his not | him not | 1 |
| 9.20 | neighbor | neighbour | 1 |
| 10.8 | shall | shall be | 1 |
| 10.13 | for the | forth the | 1 |
| 10.14 | knowledge | knowledge, | 1 |
| 10.24 | judgement | judgment | 1 |
| 11.3 | yethis | this | 1 |
| 11.15 | muck | much | 1 |
| 12.8 | is hath | it hath | 1 |
| 12.14 | neighbors | neighbours | 1 |
| 13.2 | accoding | according | 1 |
| 13.13 | Jerusalem. with | Jerusalem, with | 1 |
| 13.26 | my | thy | 1 |
| 14.10 | his | this | 1 |
| 14.16 | fanmine | famine | 1 |
| 15.2 | to the sword, | for the sword, | 1 |
| 15.2 | to captivity, | for captivity, | 1 |
| 15.7 | form | from | 1 |
| 16.6 | the land | this land | 1 |
| 17.2 | high | the high | 1 |
| 18.1 | from | to | 1 |
| 18.1 | to the | from the | 1 |
| 18.2 | to | into | 1 |
| 18.4 | with clay | of clay | 1 |
| 18.6 | you as | you, as | 1 |
| 18.6 | potter, saith | potter, O house of Israel, saith | 1 |
| 18.14 | Shall now | Shall | 1 |
| 18.20 | so | to | 1 |
| 18.20 | and | and to | 1 |
| 19.13 | houses of Juda | houses of the kings of Juda | 1 |
| 19.13 | roots | roofs | 1 |
| 19.14 | people | the people | 1 |
| 19.15 | and they | that they | 1 |
| 20.8 | devistation | devastation | 1 |
| 21.7 | sword , and | sword, and | 1 |
| 21.12 | this | thus | 1 |
| 21.12 | judgement | judgment | 1 |
| 21.13 | dwelleth | dwellest | 1 |
| 22.3 | judgement | judgment | 1 |
| 22.8 | neighbor | neighbour | 1 |
| 22.13 | judgement | judgment | 1 |
| 22.21 | properity | prosperity | 1 |
| 22.21 | thoiu | thou | 1 |
| 23.5 | judgement | judgment | 1 |
| 23.14 | peophets | prophets | 1 |
| 23.14 | hand | hands | 1 |
| 23.14 | that are | they are | 1 |
| 23.14 | Gamorrha | Gomorrha | 1 |
| 23.15 | and I | and | 1 |
| 23.17 | tothem | to them | 1 |
| 23.17 | to you | upon you | 1 |
| 23.25 | prophesylies | prophesy lies | 1 |
| 23.27 | neighbor | neighbour | 1 |
| 23.30 | neighbor | neighbour | 1 |
| 23.35 | neighbor | neighbour | 1 |
| 23.38 | Tne | The | 1 |
| 24.5 | oif | of | 1 |
| 24.5 | own good | good | 1 |
| 24.6 | be their God: and I will build | build | 1 |
| 25.15 | nations | the nations | 1 |
| 25.27 | Dring | Drink | 1 |
| 25.31 | judgement with the | judgment with the | 1 |
| 25.31 | judgement | judgment | 1 |
| 25.36 | watsed | wasted | 1 |
| 26.11 | judgement | judgment | 1 |
| 26.12 | you | that you | 1 |
| 26.13 | of the evil | him of the evil | 1 |
| 26.16 | judgement | judgment | 1 |
| 26.19 | they had | he had | 1 |
| 27.3 | the of | the king of | 1 |
| 27.10 | east | cast | 1 |
| 27.11 | Will | I will | 1 |
| 27.19 | hosts d | hosts | 1 |
| 27.22 | re- stored | restored | 1 |
| 29.1 | Jeremias, the | Jeremias the | 1 |
| 29.2 | Jerusalem : | Jerusalem: | 1 |
| 29.8 | hoses | hosts | 1 |
| 29.13 | And | find | 1 |
| 29.18 | pith | with | 1 |
| 29.22 | fire : | fire: | 1 |
| 29.26 | in- stead | instead | 1 |
| 29.31 | lie : | lie: | 1 |
| 30.5 | terror : there | terror: there | 1 |
| 30.6 | children ? why | children? why | 1 |
| 30.7 | Is | is | 1 |
| 30.13 | up : thou | up: thou | 1 |
| 30.16 | captivity : and | captivity: and | 1 |
| 30.18 | I | I will | 1 |
| 30.18 | place | high place | 1 |
| 30.18 | found | founded | 1 |
| 30.19 | few : and | few: and | 1 |
| 30.20 | be permanent | shall be permanent | 1 |
| 30.20 | me : and | me: and | 1 |
| 30.20 | will | will visit | 1 |
| 30.21 | them : and | them: and | 1 |
| 30.24 | o | of | 1 |
| 31.1 | and | Israel, and | 1 |
| 31.2 | people | people that | 1 |
| 31.2 | to | go to | 1 |
| 31.3 | with | with an | 1 |
| 31.4 | 0 | O | 1 |
| 31.24 | docks | flocks | 1 |
| 31.40 | Cedron, and the corner | Cedron, and to the corner | 1 |
| 32.2 | o | of | 1 |
| 32.7 | akin | next akin | 1 |
| 32.8 | cam | came | 1 |
| 32.8 | the to | the Lord, to | 1 |
| 32.8 | held | field | 1 |
| 32.8 | in in | in Anathoth in | 1 |
| 32.8 | thins | thine | 1 |
| 32.8 | this | that this | 1 |
| 32.17 | 0 | O | 1 |
| 32.22 | best | hast | 1 |
| 32.36 | pestilence : | pestilence: | 1 |
| 32.39 | days : and | days: and | 1 |
| 32.44 | their | back their | 1 |
| 33.4 | rue | are | 1 |
| 33.26 | cast; off | cast off | 1 |
| 34.15 | to day | today | 1 |
| 34.20 | life : and | life: and | 1 |
| 35.6 | answered : We | answered: We | 1 |
| 35.13 | Lord ? | Lord? | 1 |
| 35.18 | Cod | God | 1 |
| 36.23 | Are | fire | 1 |
| 36.25 | burn. the | burn the | 1 |
| 37.4 | people r | people: | 1 |
| 37.9 | al: the | all the | 1 |
| 37.9 | Are | fire | 1 |
| 37.12 | who I | who | 1 |
| 38.2 | shell | shall | 1 |
| 38.2 | pestilence : but | pestilence: but | 1 |
| 38.10 | end | and | 1 |
| 39.2 | the I | the | 1 |
| 39.18 | sword : but | sword: but | 1 |
| 40.3 | it : and | it: and | 1 |
| 40.4 | come : and | come: and | 1 |
| 40.9 | Chaldeass | Chaldeans | 1 |
| 40.15 | Oodolias | Godolias | 1 |
| 40.16 | Codolias | Godolias | 1 |
| 41.8 | Ismahel : Kill | Ismahel: Kill | 1 |
| 41.10 | Masphath : the | Masphath: the | 1 |
| 42.6 | me | we | 1 |
| 42.10 | plane | plant | 1 |
| 42.21 | and ;you | and you | 1 |
| 44.21 | Sour | your | 1 |
| 44.24 | women : Hear | women: Hear | 1 |
| 45.1 | there | these | 1 |
| 45.5 | thyself ? Seek | thyself? Seek | 1 |
| 45.5 | not : for | not: for | 1 |
| 45.5 | Lord ! but | Lord! but | 1 |
| 46.7 | rivers ? | rivers? | 1 |
| 46.8 | hood | flood | 1 |
| 46.16 | our nativity | of our nativity | 1 |
| 46.25 | upon them | and upon them | 1 |
| 46.26 | lives, into | lives, and into | 1 |
| 48.11 | captivity : therefore | captivity: therefore | 1 |
| 48.20 | Amen | Arnon | 1 |
| 48.28 | Iike | like | 1 |
| 48.39 | confounded ! And | confounded! And | 1 |
| 48.42 | people : because | people: because | 1 |
| 48.45 | Kesebon | Hesebon | 1 |
| 48.45 | Seen | Seon | 1 |
| 49.1 | cities ? | cities? | 1 |
| 49.16 | hill : but | hill: but | 1 |
| 49.19 | m | me | 1 |
| 49.25 | joy ! | joy! | 1 |
| 49.27 | rind | and | 1 |
| 49.28 | Nabuchodonouor | Nabuchodonosor | 1 |
| 49.30 | Asur | Asor | 1 |
| 49.31 | so | go | 1 |
| 49.32 | I all | all | 1 |
| 49.36 | fear | four | 1 |
| 49.37 | Lord : and | Lord: and | 1 |
| 50.3 | beast:: yea | beast: yea | 1 |
| 50.13 | hiss | shall hiss | 1 |
| 50.15 | every where | everywhere | 1 |
| 50.25 | wrath : for | wrath: for | 1 |
| 50.29 | nose | none | 1 |
| 50.34 | name : he | name: he | 1 |
| 50.43 | a, woman | a woman | 1 |
| 51.14 | saying : I | saying: I | 1 |
| 51.23 | dock | flock | 1 |
| 51.33 | thrashingfloor | threshingfloor | 1 |
| 51.35 | Sion : and | Sion: and | 1 |
| 51.44 | rations | nations | 1 |
| 51.46 | land : and | land: and | 1 |
| 51.54 | Chaldeans : | Chaldeans: | 1 |
| 51.57 | whose | king whose | 1 |
| 52.1 | Jerernias | Jeremias | 1 |
| 52.3 | t hem | them | 1 |
| 52.7 | about, ) sad | about,) and | 1 |
| 52.28 | captive : in | captive: in | 1 |

### Source table, Jeremias (Vulgate → eng-dra)

| Vulgate | eng-dra |
|---------|---------|
| 21.13 | 21.14 |
| 21.14 | 21.15 |
| 31.32 | 31.33 |
| 31.33 | 31.35 |
| 31.34 | 31.36 |
| 31.35 | 31.37 |
| 31.36 | 31.38 |
| 31.37 | 31.39 |
| 31.38 | 31.40 |
| 31.39 | 31.41 |
| 31.40 | 31.42 |

### Douay OCR fixes, Lamentations
Lamentations (`Lam`, `0.1.49-poc`) ships 5 chapters and 154 verses from `vendor/open-bibles/eng-dra-lamentations.zefania.xml` (eng-dra book 25, extracted from the pinned `eng-dra.zefania.xml`), verified word for word against drbo.org (`29001.htm`–`29005.htm`). `LAMENTATIONS_DOUAY_FIXES` applies 3 counted fixes in 3 verses. There is no numbering shift and no restore, so all 154 verses match drbo.org exactly (0 mismatches).

Prologue and chapter 5 heading: drbo.org prints the Lamentations prologue before chapter 1 verse 1 as an unnumbered paragraph (`<p class=desc>`), "And it came to pass, after Israel was carried into captivity, and Jerusalem was desolate, that Jeremias the prophet sat weeping, and mourned with this lamentation over Jerusalem, and with a sorrowful mind, sighing and moaning, he said:". eng-dra omits this prologue, and it is not shipped as verse text. Shipped `Lam.1.1` is the drbo.org verse 1 verbatim: "Aleph. How doth the city sit solitary that was full of people! how is the mistress of the Gentiles become as a widow: the princes of provinces made tributary!" The Clementine Latin of 1:1 keeps the prologue ("Prologus ...") before "Aleph". Likewise drbo.org prints the chapter 5 heading "The prayer of Jeremias the prophet." as an unnumbered paragraph; eng-dra appends it to the end of 4:22, and the fix on 4:22 removes it.

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.20 | Lord ? | Lord? | 1 |
| 4.22 | sins. The Prayer of Jeremias the Prophet. | sins. | 1 |
| 5.16 | head | head: | 1 |

### Douay OCR fixes, Baruch
Baruch (`Bar`, `0.1.50-poc`) ships 6 chapters and 213 verses from `vendor/open-bibles/eng-dra-baruch.zefania.xml` (sha256 1d70591886976c34989d1cef5e4cc1dbb9f497a92f5a51b80ee2b42d903e3f35), extracted from the pinned `eng-dra.zefania.xml`, and verified word for word against drbo.org (`30001.htm`–`30006.htm`).

Upstream mislabeling: in the pinned eng-dra Zefania file, book number 67 is labeled Judith but holds only Baruch 1:1; book number 68 is labeled Wisdom and holds Baruch 1:2 through 6:72; book number 71 is labeled Baruch but holds Judith. Inside eng-dra book 68, Baruch 1 and Baruch 2 are interleaved in chapter 1, and Baruch 3, 4, 5 and 6 are eng-dra chapters 2, 3, 4 and 5 (eng-dra chapter 6 is the prologue of Sirach). The extracted composite copies book 67 and book 68 unchanged except that the book 67 chapter attribute `cnumber="1"` is written as `cnumber="7"`, so its one verse does not collide with book 68 chapter 1; no verse text is changed. `BARUCH_DOUAY_SOURCE` maps each Baruch verse to its eng-dra source, because the Douay parser keys verses only by chapter and verse:

| Baruch verse | eng-dra source (chapter, verse) |
|--------------|----------------------------------|
| 1.1 | (7, 1) |
| 1.v, v = 2..22 | (1, 3v − 4) |
| 2.v, v = 1..22 | (1, 3v − 2) |
| 2.v, v = 23..35 | (1, v + 42) |
| 3.v | (2, v) |
| 4.v | (3, v) |
| 5.v | (4, v) |
| 6.v | (5, v) |

`BARUCH_DOUAY_FIXES` applies 10 counted fixes in 10 verses. There is no restore, so all 213 verses match drbo.org exactly (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.7 | Jerusulem | Jerusalem | 1 |
| 1.18 | harkened | hearkened | 1 |
| 1.22 |  Chapter2 |  | 1 |
| 3.12 | wisdom : | wisdom: | 1 |
| 3.31 | paths : | paths: | 1 |
| 3.35 | cheerfuIness | cheerfulness | 1 |
| 6.51 | Whence therefore | Whence, therefore, | 1 |
| 6.56 | than them | than them, | 1 |
| 6.64 | Knowing therefore | Knowing, therefore, | 1 |
| 6.72 | Better therefore | Better, therefore, | 1 |

### Douay OCR fixes, Ezechiel
Ezechiel (`Ezek`, `0.1.51-poc`) ships 48 chapters and 1,272 verses from `vendor/open-bibles/eng-dra-ezekiel.zefania.xml` (sha256 a7773d87af6fbd47a443f8bfb54c35ba473866d446e4ad0477fb50bb226de874), extracted from book 26 of the pinned `eng-dra.zefania.xml`, and verified word for word against drbo.org (`31001.htm`–`31048.htm`).

`EZEKIEL_DOUAY_SOURCE` maps 20 shifted/merged verses cleanly to their upstream eng-dra source: verse 23:2 maps to eng-dra 23:1 (where 23:1 concatenated 23:1+23:2 and 23:2 held a dummy placeholder), and chapter 43 verses 43:9–43:27 map to eng-dra 43:10–43:28 (eng-dra omitted verse number 9 and shifted 43:9–27 by +1). There is no restore (0 restores).

| Ezechiel verse | eng-dra source (chapter, verse) |
|----------------|----------------------------------|
| 23.2 | (23, 1) |
| 43.v, v = 9..27 | (43, v + 1) |

`EZEKIEL_DOUAY_FIXES` applies 142 counted exact-string fixes across 132 verses so all 1,272 verses match drbo.org byte-for-byte (0 mismatches, 0 restores).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.3 | Bud | Buzi | 1 |
| 1.8 | they bad faces | they had faces | 1 |
| 3.2 | book : | book: | 1 |
| 4.6 | for it year | for a year | 1 |
| 4.13 | Beat | eat | 1 |
| 5.11 | God : | God: | 1 |
| 5.11 | ail | all | 1 |
| 6.3 | Thus Faith | Thus saith | 1 |
| 6.5 | Sour | your | 1 |
| 7.24 | the worse of | the worst of | 1 |
| 8.12 | he add to me | he said to me | 1 |
| 8.12 | seest. | seest, | 1 |
| 8.15 | again: | again | 1 |
| 9.6 | who mere before | who were before | 1 |
| 10.1 | And saw | And I saw | 1 |
| 10.5 | out- ward | outward | 1 |
| 10.6 | wheel, | wheel. | 1 |
| 10.9 | an- other | another | 1 |
| 12.27 | this men | this man | 1 |
| 14.3 | iniquity : | iniquity: | 1 |
| 14.23 | doings : | doings: | 1 |
| 15.3 | of if, | of it, | 1 |
| 15.7 | them : | them: | 1 |
| 16.4 | wits | was | 1 |
| 16.8 | lovers : | lovers: | 1 |
| 16.10 | shed | shod | 1 |
| 16.10 | shoes : | shoes: | 1 |
| 16.13 | fine hour | fine flour | 1 |
| 16.18 | them : | them: | 1 |
| 16.20 | best | hast | 1 |
| 16.29 | wast then | wast thou | 1 |
| 16.41 | ,41And | And | 1 |
| 16.47 | thy ways | thy ways. | 1 |
| 16.48 | as I live | As I live | 1 |
| 16.52 | thy sine, | thy sins, | 1 |
| 18.14 | father's sine, | father's sins, | 1 |
| 18.14 | them : | them: | 1 |
| 19.8 | Game | came | 1 |
| 20.5 | God : | God: | 1 |
| 20.21 | he shell | he shall | 1 |
| 20.23 | countries : | countries: | 1 |
| 20.45 | saying : | saying: | 1 |
| 20.47 | And any to | And say to | 1 |
| 20.47 | the dame of | the flame of | 1 |
| 21.12 | 0 son | O son | 1 |
| 21.28 | say: sword, | say: O sword, | 1 |
| 22.12 | and then hast | and thou hast | 1 |
| 22.13 | exercised and | exercised : and | 1 |
| 22.13 | shed: In | shed in | 1 |
| 22.18 | dress | dross | 2 |
| 22.19 | dress, | dross, | 1 |
| 23.1 | saying: Son of man, there were two women, daughters of one mother. | saying: | 1 |
| 23.2 | And the word of the Lord came to me, saying: Son | Son | 1 |
| 23.21 | papa | paps | 1 |
| 23.45 | are k just | are just | 1 |
| 23.47 | And lee the | And let the | 1 |
| 24.2 | to day. | today. | 1 |
| 24.4 | into if | into it | 1 |
| 24.10 | with Are: | with fire: | 1 |
| 24.13 | be- cause | because | 1 |
| 24.16 | weep : | weep: | 1 |
| 24.21 | de sire, | desire, | 1 |
| 25.7 | behold I: will | behold I will | 1 |
| 25.15 | enmities : | enmities: | 1 |
| 26.9 | of mar | of war | 1 |
| 26.14 | then shalt | thou shalt | 1 |
| 26.17 | shall sag | shall say | 1 |
| 27.8 | rowers : | rowers: | 1 |
| 27.21 | rants, | rams, | 1 |
| 27.25 | merchandise : | merchandise: | 1 |
| 27.32 | snail | shall | 1 |
| 28.2 | and T sit | and I sit | 1 |
| 28.13 | stone teas | stone was | 1 |
| 28.17 | thou best lost | thou hast lost | 1 |
| 29.9 | and I made | and I made it. | 1 |
| 29.12 | forty gears: | forty years: | 1 |
| 29.14 | bring hack | bring back | 1 |
| 29.18 | rendered me against | rendered me against it. | 1 |
| 30.10 | God : | God: | 1 |
| 31.8 | wars not | were not | 1 |
| 31.10 | Lord God Because | Lord God: Because | 1 |
| 32.10 | kings shell | kings shall | 1 |
| 32.20 | sword : | sword: | 1 |
| 32.30 | con- founded | confounded | 1 |
| 33.19 | justice: be shall | justice: he shall | 1 |
| 33.30 | each men | each man | 1 |
| 33.33 | prophet bath | prophet hath | 1 |
| 34.2 | the hocks | the flocks | 1 |
| 34.3 | end you | and you | 1 |
| 34.6 | flocks mere | flocks were | 1 |
| 34.10 | my hock | my flock | 1 |
| 34.12 | his hock | his flock | 1 |
| 34.15 | sheep : | sheep: | 1 |
| 34.18 | dearest | clearest | 1 |
| 34.22 | my dock, | my flock, | 1 |
| 35.15 | thou best rejoiced | thou hast rejoiced | 1 |
| 36.30 | the held, | the field, | 1 |
| 36.38 | holy dock, | holy flock, | 1 |
| 37.11 | Israel : | Israel: | 1 |
| 37.26 | them : | them: | 1 |
| 38.4 | ail | all | 1 |
| 38.8 | dwell securely in | dwell securely in it. | 1 |
| 38.11 | gates : | gates: | 1 |
| 38.14 | Cog: | Gog: | 1 |
| 38.15 | And then shalt | And thou shalt | 1 |
| 39.1 | Cog, | Gog, | 2 |
| 39.11 | Cog | Gog | 2 |
| 39.15 | Cog. | Gog. | 1 |
| 40.16 | wore | were | 1 |
| 40.23 | the ease: | the east: | 1 |
| 40.24 | south : | south: | 1 |
| 40.28 | gate : | gate: | 1 |
| 40.31 | to It. | to it. | 1 |
| 40.40 | tables. and | tables: and | 1 |
| 40.49 | eight, steps | eight steps | 1 |
| 42.11 | wore | were | 1 |
| 42.11 | going is to | going in to | 1 |
| 42.12 | south : | south: | 1 |
| 43.20 | crown round | crown round about: and thou shalt cleanse, and expiate it. | 1 |
| 43.25 | for sill daily: | for sin daily: | 1 |
| 43.27 | being, expired, | being expired, | 1 |
| 44.6 | 0 house | O house | 1 |
| 44.15 | ceremonies or my | ceremonies of my | 1 |
| 44.20 | long heir: | long hair: | 1 |
| 45.7 | east; even | east even | 1 |
| 45.8 | lead in Israel: | land in Israel: | 1 |
| 45.12 | sides, | sicles, | 2 |
| 45.12 | sides make | sicles make | 1 |
| 45.19 | offering : | offering: | 1 |
| 45.25 | and the | and the oil. | 1 |
| 46.7 | find : | find: | 1 |
| 46.9 | gate : | gate: | 1 |
| 46.9 | that; goeth | that goeth | 1 |
| 46.12 | Lord : | Lord: | 1 |
| 46.14 | of ephi: | of an ephi: | 1 |
| 46.14 | a bin of oil | a hin of oil | 1 |
| 46.14 | fine hour: a to | fine flour: a sacrifice to | 1 |
| 46.18 | possession : | possession: | 1 |
| 47.5 | thousand. and | thousand, and | 1 |
| 47.10 | multitude : | multitude: | 1 |
| 48.9 | Lord : | Lord: | 1 |
| 48.22 | which ale in | which are in | 1 |
| 48.28 | shah | shall | 1 |

### Douay OCR fixes, Daniel
Daniel (`Dan`, `0.1.52-poc`) ships 14 chapters and 531 verses from `vendor/open-bibles/eng-dra-daniel.zefania.xml` (sha256 faadfaff0c7bc2e396f00b1d2fc48339a339a957d24925b2df4bd800149463d7), a composite extract from the pinned `eng-dra.zefania.xml` (book 27 Daniel plus book 83 chapter 1 labeled `cnumber="15"` for the Prayer of Azarias and Canticle of the Three Young Men, Dan 3:24–90; no verse text or verse number altered), verified word for word against drbo.org (`32001.htm`–`32014.htm`).

`DANIEL_DOUAY_SOURCE` maps 111 shifted verses cleanly to their upstream eng-dra source: 3:24–90 map to chapter 15 verses 1–67 (book 83 ch. 1), 3:91–97 map to 3:24–30, 3:98–100 map to 4:1–3, and 4:1–34 map to 4:4–37. There is no restore (0 restores).

| Daniel verse | eng-dra source (chapter, verse) |
|--------------|----------------------------------|
| 3.v, v = 24..90 | (15, v - 23) |
| 3.v, v = 91..97 | (3, v - 67) |
| 3.v, v = 98..100 | (4, v - 97) |
| 4.v, v = 1..34 | (4, v + 3) |

`DANIEL_DOUAY_FIXES` applies 34 counted exact-string fixes across 33 verses so all 531 verses match drbo.org byte-for-byte (0 mismatches, 0 restores).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.4 | skilful | skillful | 1 |
| 2.10 | Chaldeains | Chaldeans | 1 |
| 2.35 | thrashingfloor | threshingfloor | 1 |
| 2.41 | Arid | And | 1 |
| 3.10 | shall bear | shall hear | 1 |
| 3.32 | axe | are | 1 |
| 3.42 | deal. with | deal with | 1 |
| 3.82 | Lord., | Lord, | 1 |
| 3.100 | kingdom, I and | kingdom, and | 1 |
| 4.1 | I Nabuchodonosor | I, Nabuchodonosor, | 1 |
| 4.14 | word And | word and | 1 |
| 4.15 | axe | are | 1 |
| 4.17 | tire | the | 1 |
| 4.32 | will, I as | will, as | 1 |
| 5.12 | Baltarsar | Baltassar | 1 |
| 6.4 | found in him | found in him. | 1 |
| 6.15 | mer. | men | 1 |
| 6.24 | bad | had | 1 |
| 7.12 | time, and time. | time, and a time. | 1 |
| 7.19 | beast. | beast, | 1 |
| 8.3 | growing up. Afterward | growing up. | 1 |
| 8.4 | I saw the ram | Afterward I saw the ram | 1 |
| 9.5 | thv | thy | 1 |
| 9.27 | shall fall: | shall fail: | 1 |
| 9.27 | ihe | the | 1 |
| 11.13 | years, be | years, he | 1 |
| 11.14 | fulfil | fulfill | 1 |
| 12.6 | In linen | in linen | 1 |
| 13.39 | doors be | doors he | 1 |
| 13.50 | shew it as: | shew it us: | 1 |
| 13.53 | saith: I The | saith: The | 1 |
| 13.58 | together., | together. | 1 |
| 13.62 | fulfil | fulfill | 1 |
| 14.41 | bad | had | 1 |

### Douay OCR fixes, Minor Prophets batch 1

Osee, Joel, Amos, Abdias, Jonas and Micheas (Minor Prophets batch 1, `0.1.53-poc` to `0.1.58-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`33001.htm` to `38007.htm`, 38 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,014 pages (sha256 47a0477b12a81f22e56172adbbbbbe47c3e63cb2b5cf0f0a9f0e0632a0f2e253); the 976 earlier pages are unchanged.

Osee (`Hos`, `0.1.53-poc`) ships 14 chapters and 198 verses from `vendor/open-bibles/lat-clementine-hosea.usfx.xml` (sha256 cefbce3c0d0df08286129bc8e03660f22100c43e467503c416b5c17e830688f7, USFX book HOS) and `vendor/open-bibles/eng-dra-hosea.zefania.xml` (sha256 a1e10dec6fd83789ddc1c4b98724d820cb592bc529ff7cb5251125dd0ae1b2ee, eng-dra book 28), checked against drbo.org (`33001.htm` to `33014.htm`).

There is no restore (0 restores). 27 counted exact-string fixes in 27 verses make every Osee verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.2 | Osse | Osee | 1 |
| 1.7 | Iwill | I will | 1 |
| 2.16 | me : | me: | 1 |
| 2.22 | core | corn | 1 |
| 3.1 | adulteress : | adulteress: | 1 |
| 4.5 | to day | today | 1 |
| 4.14 | shell | shall | 1 |
| 6.9 | out Sichem | out of Sichem | 1 |
| 6.11 | back captivity | back the captivity | 1 |
| 7.7 | judges : | judges: | 1 |
| 7.13 | them : | them: | 1 |
| 8.5 | cleansed ? | cleansed? | 1 |
| 8.7 | meal; end if | meal; and if | 1 |
| 10.5 | king of Bethaven | kine of Bethaven | 1 |
| 11.1 | Israel Israel | Israel passed away. Because Israel | 1 |
| 11.4 | love : | love: | 1 |
| 11.6 | sha.ll | shall | 1 |
| 12.6 | God : | God: | 1 |
| 12.8 | be- come | become | 1 |
| 12.13 | pre- served | preserved | 1 |
| 13.2 | more : | more: | 1 |
| 13.3 | morning aloud | morning cloud | 1 |
| 13.9 | 0 Israel | O Israel | 1 |
| 13.10 | saidst: Q Give | saidst: Give | 1 |
| 13.13 | snail | shall | 1 |
| 13.14 | death : | death: | 1 |
| 13.15 | brothers: s the | brothers: the | 1 |

Joel (`Joel`, `0.1.54-poc`) ships 3 chapters and 73 verses from `vendor/open-bibles/lat-clementine-joel.usfx.xml` (sha256 a67ea44dfe55317e475b9f1aee310a2ac009d9eff2825a25e95673ecb5a809f6, USFX book JOL) and `vendor/open-bibles/eng-dra-joel.zefania.xml` (sha256 8b58845edd62289921e72f22f018e548e241318003fdbb50fdfb3d6f0fd7f390, eng-dra book 29), checked against drbo.org (`34001.htm` to `34003.htm`).

There is no restore (0 restores). 1 counted exact-string fix in 1 verse makes every Joel verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.19 | 0 Lord | O Lord | 1 |

Amos (`Amos`, `0.1.55-poc`) ships 9 chapters and 147 verses from `vendor/open-bibles/lat-clementine-amos.usfx.xml` (sha256 d10e1c0e9d4059c4dd95c0669ded32313a0eec9dcf9dec20cb531f7feed73c2e, USFX book AMO) and `vendor/open-bibles/eng-dra-amos.zefania.xml` (sha256 4b6e81d17ae940257c988f10aed42d8752b3a051bc4fc17e127f3168102ac9ef, eng-dra book 30), checked against drbo.org (`35001.htm` to `35009.htm`).

Amos 9:15 is printed by the Douay together with 9:14 (drbo.org has no separate 9:15), so `DOUAY_JOINED["Amos"] = {(9, 15): (9, 14)}` ships it joined with 9:14. This is the one new English gap.

There is no restore (0 restores). 7 counted exact-string fixes in 7 verses make every Amos verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.2 | will seed | will send | 1 |
| 3.4 | nothing ? | nothing? | 1 |
| 3.5 | somewhat ? | somewhat? | 1 |
| 5.12 | grievous sine | grievous sins | 1 |
| 5.16 | skilful | skillful | 1 |
| 6.11 | shall any to him | shall say to him | 1 |
| 9.3 | thence : | thence: | 1 |

Abdias (`Obad`, `0.1.56-poc`) ships 1 chapter and 21 verses from `vendor/open-bibles/lat-clementine-obadiah.usfx.xml` (sha256 8b849faaf1f204d2dd6bd38a7f055df1af24fa08bd1df7b05fa0a1e73f05b73d, USFX book OBA) and `vendor/open-bibles/eng-dra-obadiah.zefania.xml` (sha256 511138fcd391a657769af886f03dc10a2d5656eaf18ffc1d81a67157eeb3ec0b, eng-dra book 31), checked against drbo.org (`36001.htm` to `36001.htm`).

There is no restore (0 restores). 4 counted exact-string fixes in 4 verses make every Abdias verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.3 | ground ? | ground? | 1 |
| 1.5 | enough ? | enough? | 1 |
| 1.8 | Esau ? | Esau? | 1 |
| 1.20 | Bospho- rus | Bosphorus | 1 |

Jonas (`Jonah`, `0.1.57-poc`) ships 4 chapters and 48 verses from `vendor/open-bibles/lat-clementine-jonah.usfx.xml` (sha256 b1ed9c3a9a308a407881b7292b3ad46e7055c7f57e6dcf5ac9af3043889de757, USFX book JON) and `vendor/open-bibles/eng-dra-jonah.zefania.xml` (sha256 137c30fe50e30f199977460cdf4239dcd5465e0d4eacf871bee47772bd93977e, eng-dra book 32), checked against drbo.org (`37001.htm` to `37004.htm`).

There is no restore (0 restores). 2 counted exact-string fixes in 2 verses make every Jonas verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.5 | and Jones | and Jonas | 1 |
| 4.6 | fatigued): | fatigued), | 1 |

Micheas (`Mic`, `0.1.58-poc`) ships 7 chapters and 104 verses from `vendor/open-bibles/lat-clementine-micah.usfx.xml` (sha256 854e6986b91aebf83d46c9b3acad76371c626c98e7c8fcfcce9085cae79862c6, USFX book MIC) and `vendor/open-bibles/eng-dra-micah.zefania.xml` (sha256 13216ff909de69701841b8a05e81ff2c3d515b8be20589cadc42b86e7f3cad2d, eng-dra book 33), checked against drbo.org (`38001.htm` to `38007.htm`).

The eng-dra text of Micheas 6 has a dummy verse at 6:5 ("dummy verses inserted by amos"), and 6:6 is the real 6:5, with 6:8 to 6:18 holding the real 6:6 to 6:16. `MICAH_DOUAY_SOURCE` maps 6:5 to eng-dra 6:6 and 6:6 to 6:16 to eng-dra 6:8 to 6:18, so no verse is restored.

There is no restore (0 restores). 5 counted exact-string fixes in 5 verses make every Micheas verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.5 | Jerusalem ? | Jerusalem? | 1 |
| 1.10 | weep ya not | weep ye not | 1 |
| 1.14 | Geth : | Geth: | 1 |
| 2.3 | Lord : | Lord: | 1 |
| 5.8 | docks of sheep | flocks of sheep | 1 |

| drbo.org page | sha256 |
|---------------|--------|
| https://www.drbo.org/chapter/33001.htm | 4157cd9d9f98953983c6ddc91d3cecae5438144a84f7217884de68d8f923788a |
| https://www.drbo.org/chapter/33002.htm | 62f0bee799b3c3a17997d2b298238bd8867d5c4ca3edf4546d35e2205b3521f8 |
| https://www.drbo.org/chapter/33003.htm | 2b5e7505190a07b0c6321bfa108ecfbb2fa4da6e8aae2133044caf190c68458a |
| https://www.drbo.org/chapter/33004.htm | e52a5ed1f6a4509e34638533ee1a2097d07da309951857c5da5dba9140cb7a2a |
| https://www.drbo.org/chapter/33005.htm | 7b599035191a482ae1385faad0327ef4633b4ca2f02d4b648886e72373060eba |
| https://www.drbo.org/chapter/33006.htm | 53bd76dc444843c8103a3f160604b841314cca0df3801158aaa5cbed295a4b48 |
| https://www.drbo.org/chapter/33007.htm | 7a119d8a31080ab1d41e4aab6cf076fe3d0542f0bb96458577ffc50aff97cb64 |
| https://www.drbo.org/chapter/33008.htm | b98c89d5cfa208b3fd2095266da2e25d784d6c8e864952776076c78291a38fa1 |
| https://www.drbo.org/chapter/33009.htm | 5f9317424e960751584f5d459848e9bbcc428ebdebb06b4a1270a033b8849971 |
| https://www.drbo.org/chapter/33010.htm | e91f016381f31810d8d44e3e31266b7fdf09d02a3652ef8d1b240dd8adab65a1 |
| https://www.drbo.org/chapter/33011.htm | bbb92655ddd9e3ad23383102a1005fc0cc4e652e960ab75c8e5cb7c0971b31da |
| https://www.drbo.org/chapter/33012.htm | 1d70c8f1bb261fd4dd77aaf81c6a8522a6810afc639c186486a37449ab1c717f |
| https://www.drbo.org/chapter/33013.htm | 27a7f4e9cbb9e62add744d140e241a0f5ee929971c351e17395e642693443b4d |
| https://www.drbo.org/chapter/33014.htm | 51ef0a79512a1faedecc60741b9072ff43604a170d95d64d569e448f92187b77 |
| https://www.drbo.org/chapter/34001.htm | 253987a929e1cb50b750482f0aa17206a3092038254d6b25c1c5140fa82b11c9 |
| https://www.drbo.org/chapter/34002.htm | a6574591760bb0e90f40a2b24790090248b79bc1eb7a763c7cce78cb791da855 |
| https://www.drbo.org/chapter/34003.htm | b94d9823f23e3427b99300ef7d98fffe11b1d00ac52cee8046a27251bab7c8f9 |
| https://www.drbo.org/chapter/35001.htm | aab99fac50cd95e91f8f917a1cc2872ec1e40f4f76a33613e2fbec65d766d6f4 |
| https://www.drbo.org/chapter/35002.htm | f2fecd1a8703e8444e7313ebd0cdf02833411a3c16cee80a830d95d45046c3cd |
| https://www.drbo.org/chapter/35003.htm | f10331bf4e7541d687ab0da452b02a0b19cfd8b0a0a39bf14006ec0c31d1d060 |
| https://www.drbo.org/chapter/35004.htm | 7f473097e842ece4d3d381fe95a35120208b9786565abc326cf1a232347feb21 |
| https://www.drbo.org/chapter/35005.htm | 82594021f9a5aeb25e9a10d796803f32666d9600c654468f670fa0c0f17cc2e2 |
| https://www.drbo.org/chapter/35006.htm | e5e4944465b379a1dfa70b5cf37e749f2b8339e3b9cbcb66dbe4f1a077a9cd89 |
| https://www.drbo.org/chapter/35007.htm | 0bfc4ef0b90f23af7891c76878279984418e2c6150a11ccfbd37c8db0e74b109 |
| https://www.drbo.org/chapter/35008.htm | aa41fd9692e77f0656ad941336d17a06c7180e55724531f387f954aaec2c27c3 |
| https://www.drbo.org/chapter/35009.htm | 4160cc375640e3c30fb8745ffcb1a666fcd85abf555bb871bb648a4ba911c113 |
| https://www.drbo.org/chapter/36001.htm | 423ab7a1c2b4e4d7de2321856b45ef899e0525d2048cb09ff5b9cd61dd9ec90f |
| https://www.drbo.org/chapter/37001.htm | e38b25cfb259848804aa9b3b3e621e398b6a1deb96c867fae263ce8cf7b070ed |
| https://www.drbo.org/chapter/37002.htm | 40d617463fa2ed308d7cdcfd232e5949b02bc883d841ec2b4af347f276720b20 |
| https://www.drbo.org/chapter/37003.htm | 5bae4d0de27c139c27d43dc3d4a620001526a3333ab1d5cdf5582fe4ed146182 |
| https://www.drbo.org/chapter/37004.htm | b95a05198f54b7936fa460bbeea5308b26ac16aabccf32dccd5dc26eb4e8b73a |
| https://www.drbo.org/chapter/38001.htm | b8b59b423bbba3c4dbe3d25501599dd3115aa3b9975546ddb439d8bca41f1417 |
| https://www.drbo.org/chapter/38002.htm | 98afb17cf22cffd530525e9d70a1c45c6b00b8711c15eb8b7edfc40a63d16eaa |
| https://www.drbo.org/chapter/38003.htm | 86fd863d1911693774bfed78ed0109816c5101f8bcdbc0277c4fed57ec17054d |
| https://www.drbo.org/chapter/38004.htm | bd5b20c8b3fb3629f2bb2f8da393cb54a2fc432d5f656240f406d4d9e642cc20 |
| https://www.drbo.org/chapter/38005.htm | 96da69b3cc1991f0ef96bfadcf6c04c002c0357eb2e0ff3ad3d18202b7bed5fc |
| https://www.drbo.org/chapter/38006.htm | 322968a561f3ab83d9167137c5e264c0272d0e682e6eb1066d8fbbcc9febad13 |
| https://www.drbo.org/chapter/38007.htm | 8ed49ce3154e0bf0de3b519d24fab4aaaee0c3fde289ae63ab606f514761863d |

### Douay OCR fixes, Minor Prophets batch 2

Nahum, Habacuc, Sophonias, Aggeus, Zacharias and Malachias (Minor Prophets batch 2, `0.1.59-poc` to `0.1.64-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`39001.htm` to `44004.htm`, 29 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,043 pages (sha256 db4d27a8b9620bf942b5a5697afcccd3d306a8d2bb48adb81c279bf05cb2adc5); the 1,014 earlier pages are unchanged.

Nahum (`Nah`, `0.1.59-poc`) ships 3 chapters and 47 verses from `vendor/open-bibles/lat-clementine-nahum.usfx.xml` (sha256 2d829b2ab9f12bcdbf0a2e779f1170d36cf854f982ff08b57cd389224d855a3a, USFX book NAM) and `vendor/open-bibles/eng-dra-nahum.zefania.xml` (sha256 dc257631b98a6380c92f8ef45a30549195c7568607f5b741e4691f3a371c4ee6, eng-dra book 34), checked against drbo.org (`39001.htm` to `39003.htm`).

There is no restore (0 restores). 1 counted exact-string fix in 1 verse makes every Nahum verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.4 | dower of Libanus | flower of Libanus | 1 |

Habacuc (`Hab`, `0.1.60-poc`) ships 3 chapters and 56 verses from `vendor/open-bibles/lat-clementine-habakkuk.usfx.xml` (sha256 7121807d7e6f23608581b1eab4e000933ad747bf2fabe5744e7c154e9a2753b0, USFX book HAB) and `vendor/open-bibles/eng-dra-habakkuk.zefania.xml` (sha256 99aed135c08650cce5e5d0b1d0955302beb3ee3a55c500c2653a192eaa8b3eed, eng-dra book 35), checked against drbo.org (`40001.htm` to `40003.htm`).

There is no restore (0 restores) and no fix is needed (0 fixes); every Habacuc verse matches drbo.org byte for byte (0 mismatches).

Sophonias (`Zeph`, `0.1.61-poc`) ships 3 chapters and 53 verses from `vendor/open-bibles/lat-clementine-zephaniah.usfx.xml` (sha256 655690a9ed93e2aaf0ae227e23bd25d6a7856b4eeb735bdc94a32652a2c26fc6, USFX book ZEP) and `vendor/open-bibles/eng-dra-zephaniah.zefania.xml` (sha256 e02b9dd89653477d5188a253cf86cb3f8c53e7151c9768cceb68684a48b336c1, eng-dra book 36), checked against drbo.org (`41001.htm` to `41003.htm`).

There is no restore (0 restores) and no fix is needed (0 fixes); every Sophonias verse matches drbo.org byte for byte (0 mismatches).

Aggeus (`Hag`, `0.1.62-poc`) ships 2 chapters and 38 verses from `vendor/open-bibles/lat-clementine-haggai.usfx.xml` (sha256 face9c465d95a0fa0b8ed6da01f1ac89791316eac93609fcf017ebbdd50254d3, USFX book HAG) and `vendor/open-bibles/eng-dra-haggai.zefania.xml` (sha256 c5a25a2cd8df6977ab07ba7e13f00d052348e5691ea6ab6519aaa7ba89219b85, eng-dra book 37), checked against drbo.org (`42001.htm` to `42002.htm`).

There is no restore (0 restores) and no fix is needed (0 fixes); every Aggeus verse matches drbo.org byte for byte (0 mismatches).

Zacharias (`Zech`, `0.1.63-poc`) ships 14 chapters and 211 verses from `vendor/open-bibles/lat-clementine-zechariah.usfx.xml` (sha256 25a0c70ab2a9d2aaa407ce361fef2d3c51358d9a30f02f45df47b74a15d9a82b, USFX book ZEC) and `vendor/open-bibles/eng-dra-zechariah.zefania.xml` (sha256 992f19cb3ce6bd5eaf34faec0d12c67a2e7aab26f343ca1cdd9e85ba5754d7c3, eng-dra book 38), checked against drbo.org (`43001.htm` to `43014.htm`).

There is no restore (0 restores). 26 counted exact-string fixes in 25 verses make every Zacharias verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.9 | my Lord ? | my Lord? | 1 |
| 1.17 | good things : | good things: | 1 |
| 2.13 | his .holy | his. holy | 1 |
| 3.7 | Beep my charge | keep my charge | 1 |
| 3.8 | then and thy friends | thou and thy friends | 1 |
| 3.10 | shell call | shall call | 1 |
| 6.4 | an- gel | angel | 1 |
| 6.7 | earth : | earth: | 1 |
| 6.9 | saying : | saying: | 1 |
| 8.7 | hosts : | hosts: | 1 |
| 8.23 | hosts : | hosts: | 1 |
| 9.5 | confounded : | confounded: | 1 |
| 9.12 | double at, I declare to day. | double as I declare today. | 1 |
| 9.16 | as the dock of his people | as the flock of his people | 1 |
| 10.2 | as a dock: | as a flock: | 1 |
| 11.1 | 0 Libanus | O Libanus | 1 |
| 11.7 | the hock of slaughter | the flock of slaughter | 1 |
| 11.7 | poor of the dock. | poor of the flock. | 1 |
| 12.1 | in him : | in him: | 1 |
| 13.3 | thou best spoken | thou hast spoken | 1 |
| 13.4 | to deceive : | to deceive: | 1 |
| 13.5 | ex- ample | example | 1 |
| 14.5 | flee r as you fled | flee as you fled | 1 |
| 14.7 | nor night : | nor night: | 1 |
| 14.10 | wine- presses. | winepresses. | 1 |
| 14.12 | where with | wherewith | 1 |

Malachias (`Mal`, `0.1.64-poc`) ships 4 chapters and 55 verses from `vendor/open-bibles/lat-clementine-malachi.usfx.xml` (sha256 a5920dcf0882c7f25c1062303cb034ed5a61ca4bf36f7a5793b4f52bc316266f, USFX book MAL) and `vendor/open-bibles/eng-dra-malachi.zefania.xml` (sha256 f46f656b5c9c64e0347eeb26253b18db2c24716c0b345d3e60438b09eb7f9671, eng-dra book 39), checked against drbo.org (`44001.htm` to `44004.htm`).

There is no restore (0 restores). 1 counted exact-string fix in 1 verse makes every Malachias verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.11 | strange God. | strange god. | 1 |

| drbo.org page | sha256 |
|---------------|--------|
| https://www.drbo.org/chapter/39001.htm | ad767ddcb7a60a47ec3d3511f4b0ed9a47835f36c66a8a1154540439b95b0add |
| https://www.drbo.org/chapter/39002.htm | ca938491f1a8aabd2875130a2673c4b40696c4a4f0e68085fcfd8b0f229e877e |
| https://www.drbo.org/chapter/39003.htm | 4e717bbf88f0dca740893e2b01def1ab1b25c9fd00f75a0dfc9c0cce84416b21 |
| https://www.drbo.org/chapter/40001.htm | 561e65d7b2b59893f4f2347ca24ee52fc0565e97ec8daca43146b7c5f9c9122f |
| https://www.drbo.org/chapter/40002.htm | 395ab752e742d21547f6fecfd6ed7f35157831101f3a43a47096715613e0f493 |
| https://www.drbo.org/chapter/40003.htm | 26e589ac43f91c807bf36a74fd35d0ab76d6727058e5c88438e4eaa193ba6c33 |
| https://www.drbo.org/chapter/41001.htm | 4ca425bed605bf9d351881855d55e13694e6a5d1787fdefcc1b0ca1bea8e463e |
| https://www.drbo.org/chapter/41002.htm | c22c156288cdacc67aa0e0c1cd5d5c0a87537493a59d0f869d0975d48a1135a0 |
| https://www.drbo.org/chapter/41003.htm | 4c99d2d069083b335cc46f06bbe0deae38a00cea6e27a8d8a10fb54f0fb0e8fa |
| https://www.drbo.org/chapter/42001.htm | 61d021817cefc09325772c3046cd777f1875017b9e00f95756a7a64835c99f12 |
| https://www.drbo.org/chapter/42002.htm | 0d47564ee079a148fc038f196a864866b107bea1569d98b2692819ee05d68039 |
| https://www.drbo.org/chapter/43001.htm | b48a9a34a6e02b5bde271b2a4227c5d5f5b9548c48f963cd8128e900b478cc92 |
| https://www.drbo.org/chapter/43002.htm | 25d81f8056d2b22d9f3bc700e83ad41f7cc34fe270ed5b6f0766d2c058cf46b4 |
| https://www.drbo.org/chapter/43003.htm | 3b55d10afad1cfb14e9e314ae362349ddc9a5dafd33eb21a5f14f0e3e255bb94 |
| https://www.drbo.org/chapter/43004.htm | f6f3f1a7cfec61fb250fef6080c6e7c99d8f07d15d7d54431d7082cfb4257801 |
| https://www.drbo.org/chapter/43005.htm | 9c6f7c7c7ce667d60953b643e1e04c5790b3650fbfad90acd64d3ffc249d669c |
| https://www.drbo.org/chapter/43006.htm | 612450b00be657f8f00c6ca1278156a52a7ba14c42221dcbf57d5fa16ff98c5a |
| https://www.drbo.org/chapter/43007.htm | 9a7b686bbb95252377750877c14b87f08d3579b661c44b482c6c639f6e710882 |
| https://www.drbo.org/chapter/43008.htm | 1d8e16f09e715c510cc9ab31d7cfcec6b937ca1b40701c3746de1158876cd3f1 |
| https://www.drbo.org/chapter/43009.htm | 4256997d4179730fa744914ae367f8b74b3023facc25f423f11acfd2de0af109 |
| https://www.drbo.org/chapter/43010.htm | 06b5f4af155d991f4248f4e319baed0a487f5391eff1c890addb402f94046651 |
| https://www.drbo.org/chapter/43011.htm | b0988b9810e9b3e100fc482161382f30ccd19cf2a358cf51913eb25460896215 |
| https://www.drbo.org/chapter/43012.htm | 173555cd07e66c9316a9af7db99c20f43834e8a654b4a5fa2477192c9c3ede0d |
| https://www.drbo.org/chapter/43013.htm | 5915854767a7a3ba1976186de2c8001c643e333c08e26a7f46d0ec9ed113b2bf |
| https://www.drbo.org/chapter/43014.htm | 780af1010c9bc80d825796755288a7e6804cdc95572d3118ccc03486395c803c |
| https://www.drbo.org/chapter/44001.htm | c58dbb1716a9214b51618d69e52df54321c10cc00e4c457d6da50d28c5195ac5 |
| https://www.drbo.org/chapter/44002.htm | 43f9b2939710665f7c9f989916316b9e03eedc56d982b6b3d5e679e3949e36ea |
| https://www.drbo.org/chapter/44003.htm | 90737ff23bb4a9c43a601c558eedb6dcee1ec9e37f740adab78bcea777a20c8a |
| https://www.drbo.org/chapter/44004.htm | 7f831baeef8d31996e2c7d42a8c557986ace5470e9bc73369cd29247d7e4600c |

### Douay OCR fixes, 1 and 2 Machabees

1 Machabees (`1Macc`, `0.1.65-poc`) and 2 Machabees (`2Macc`, `0.1.66-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`45001.htm` to `46015.htm`, 31 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,118 pages (sha256 e1b89deddd43d03bd74f889bf3a34a792737ded307279849055a5375e07404f0); the 1,043 earlier pages are unchanged.

1 Machabees (`1Macc`, `0.1.65-poc`) ships 16 chapters and 929 verses from `vendor/open-bibles/lat-clementine-1maccabees.usfx.xml` (sha256 2b3acfd21c16c177d7f5119d35b696f168c09e604a1d1f0df3ef93c12e3e3e7a, USFX book 1MA) and `vendor/open-bibles/eng-dra-1maccabees.zefania.xml` (sha256 df765e71385a40c390a77873fcd2758de3af75684d5d2f6b8c478a510ee73a3e, eng-dra book 73), checked against drbo.org (`45001.htm` to `45016.htm`).

There is no restore (0 restores). 22 counted exact-string fixes in 20 verses make every 1 Machabees verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.28 | set | sat | 1 |
| 1.40 | habitation to strangers, | habitation of strangers, | 1 |
| 2.63 | To day | Today | 1 |
| 2.63 | to morrow | tomorrow | 1 |
| 4.20 | ad | and | 1 |
| 5.14 | Galilee | of Galilee | 1 |
| 5.17 | they | thy | 1 |
| 5.20 | alloted | allotted | 1 |
| 5.20 | Gallilee: | Galilee: | 1 |
| 5.32 | to day | today | 1 |
| 6.6 | thy | they | 1 |
| 6.36 | was, the were | was, they were | 1 |
| 7.42 | to day, | today, | 1 |
| 9.49 | man: | men: | 1 |
| 9.71 | that the would | that he would | 1 |
| 12.54 | mem. | men. | 1 |
| 13.21 | and sent them | and send them | 1 |
| 13.50 | form | for | 1 |
| 14.1 | has | his | 1 |
| 15.10 | this | his | 1 |
| 15.20 | received | receive | 1 |
| 16.22 | make | take | 1 |

2 Machabees (`2Macc`, `0.1.66-poc`) ships 15 chapters and 558 verses from `vendor/open-bibles/lat-clementine-2maccabees.usfx.xml` (sha256 8a2f3739888e5d4ec8955a6546dc0d51a904d4004672e5f84a53df83e3482ed5, USFX book 2MA) and `vendor/open-bibles/eng-dra-2maccabees.zefania.xml` (sha256 c026a7e794b2de222c727eb7f7d498ec617ebeaee3dbb9fb07ba6375bc9f1ce7, eng-dra book 74), checked against drbo.org (`46001.htm` to `46015.htm`).

There is no restore (0 restores). 146 counted exact-string fixes in 120 verses make every 2 Machabees verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.1 | are I | are | 1 |
| 1.8 | leaves. | loaves. | 1 |
| 1.10 | Bone | one | 1 |
| 1.10 | eighty- eight, | eighty-eight, | 1 |
| 1.16 | came | come | 1 |
| 1.19 | led in Persia, | led into Persia, | 1 |
| 1.19 | safe, | safe, so that the place was unknown to all men. | 1 |
| 1.24 | 0 | O | 1 |
| 1.24 | goad | good | 1 |
| 1.25 | them : | them: | 1 |
| 1.32 | -was | was | 1 |
| 1.32 | dame | flame | 1 |
| 1.35 | end | and | 1 |
| 2.4 | " where | where | 1 |
| 2.6 | And | find | 1 |
| 2.8 | "and | and | 1 |
| 2.20 | o | of | 1 |
| 2.21 | Antioch | Antiochus | 1 |
| 2.22 | that from | that came from | 1 |
| 2.22 | multitude : | multitude: | 1 |
| 2.27 | under- taking | undertaking | 1 |
| 2.29 | pro- posed, | proposed, | 1 |
| 3.3 | be- longing | belonging | 1 |
| 3.8 | in- deed | indeed | 1 |
| 3.8 | fulfil | fulfill | 1 |
| 3.13 | :all | all | 1 |
| 3.14 | mat- tar. | matter. | 1 |
| 3.15 | them- selves | themselves | 1 |
| 3.18 | hocking | flocking | 1 |
| 3.22 | al- mighty | almighty | 1 |
| 3.27 | Arid | And | 1 |
| 4.2 | wed | was | 1 |
| 4.8 | four- score | fourscore | 1 |
| 4.12 | up, U | up, | 1 |
| 4.19 | de- sired | desired | 1 |
| 4.22 | end | and | 1 |
| 4.25 | man- date, | mandate, | 1 |
| 4.26 | Ammonites | Ammonites. | 1 |
| 4.27 | called for | called for it. | 1 |
| 4.33 | him- self | himself | 1 |
| 4.36 | Creaks | Greeks | 1 |
| 5.7 | gee | get | 1 |
| 5.7 | tile | the | 1 |
| 5.12 | slay. | to slay. | 1 |
| 5.13 | children, | and children, | 1 |
| 5.14 | o | of | 1 |
| 5.17 | habitants | inhabitants | 1 |
| 5.17 | therefore | therefore this | 1 |
| 5.18 | treasury, | the treasury, | 1 |
| 5.18 | as had | as he had | 1 |
| 6.7 | wore | were | 1 |
| 6.20 | ii;, | it, | 1 |
| 6.25 | end | and | 1 |
| 6.30 | be- cause | because | 1 |
| 7.1 | To | It | 1 |
| 7.5 | Are, | fire, | 1 |
| 7.6 | "as | as | 1 |
| 7.8 | Ire | he | 1 |
| 7.11 | These | These I | 1 |
| 7.13 | manner | manner. | 1 |
| 7.19 | s | shalt | 1 |
| 7.20 | ad | admired | 1 |
| 7.21 | o | one | 1 |
| 7.23 | re- store | restore | 1 |
| 7.23 | your- selves | yourselves | 1 |
| 7.27 | her | in her | 1 |
| 7.27 | pi | pity | 1 |
| 7.27 | my | in my | 1 |
| 7.27 | save | gave | 1 |
| 7.27 | suck | suck three | 1 |
| 7.27 | b | brought | 1 |
| 7.28 | the | them | 1 |
| 7.30 | stay ? | stay? | 1 |
| 7.32 | sine. | sins. | 1 |
| 8.6 | enemies | enemies, | 1 |
| 8.7 | every where. | everywhere. | 1 |
| 8.20 | Macedonians | the Macedonians | 1 |
| 8.22 | cap | captains | 1 |
| 8.22 | one | each one | 1 |
| 8.31 | Jerusalem : | Jerusalem: | 1 |
| 9.5 | in- curable | incurable | 1 |
| 9.10 | to before | before | 1 |
| 9.10 | reach | reach to | 1 |
| 9.11 | moment | moment. | 1 |
| 9.23 | she | he | 1 |
| 9.24 | ally | any | 1 |
| 9.27 | with I | with | 1 |
| 10.3 | leaves | loaves | 1 |
| 10.11 | crown. | crown, | 1 |
| 10.15 | at- tempted | attempted | 1 |
| 10.20 | For | for | 1 |
| 10.25 | hair- cloth, | haircloth, | 1 |
| 10.28 | o | of | 1 |
| 10.29 | con- ducting | conducting | 1 |
| 10.36 | Are | fire | 1 |
| 11.2 | Gentiles : | Gentiles: | 1 |
| 11.4 | four- score | fourscore | 1 |
| 11.8 | Jerusatem | Jerusalem | 1 |
| 11.9 | blessed | blessed the | 1 |
| 11.9 | walls | and walls | 1 |
| 11.10 | Peaven, | Heaven, | 1 |
| 11.10 | the | the Lord | 1 |
| 11.11 | my, | enemy, | 1 |
| 11.11 | hundred | six hundred | 1 |
| 11.15 | Food | good | 1 |
| 11.17 | re- quested | requested | 1 |
| 11.31 | Bind | kind | 1 |
| 11.31 | be- fore, | before, | 1 |
| 12.1 | Lyslas | Lysias | 1 |
| 12.4 | peace : | peace: | 1 |
| 12.9 | end | and | 1 |
| 12.10 | Ave | five | 1 |
| 12.18 | hold : | hold: | 1 |
| 12.20 | Timetheus, | Timotheus, | 1 |
| 12.28 | thou- sand | thousand | 1 |
| 12.39 | cam | came | 1 |
| 12.40 | o | of | 1 |
| 12.40 | forbiddeth the | forbiddeth to the | 1 |
| 12.40 | Jews: | Jews: so that all plainly saw, that for this cause they were slain. | 1 |
| 12.43 | he | he sent | 1 |
| 12.44 | that the that | that they that | 1 |
| 12.45 | the | they | 1 |
| 13.1 | forty- nine, | forty-nine, | 1 |
| 13.2 | horse- men, | horsemen, | 1 |
| 13.16 | greet | great | 1 |
| 13.18 | taken | taken a | 1 |
| 13.19 | rest | lost | 1 |
| 13.23 | Jucias: | Judas: | 1 |
| 13.24 | Cerrenians. | Gerrenians. | 1 |
| 14.9 | 0 | O | 1 |
| 14.9 | know- eat | knowest | 1 |
| 14.14 | docks, | flocks, | 1 |
| 14.19 | pre- sent | present | 1 |
| 14.20 | the) | they) | 1 |
| 14.21 | them- selves: | themselves: | 1 |
| 14.22 | he | be | 1 |
| 14.22 | practised | practiced | 1 |
| 14.31 | pre- vented | prevented | 1 |
| 14.33 | de- liver | deliver | 1 |
| 14.36 | 0 | O | 1 |
| 15.13 | an- other | another | 1 |
| 15.13 | majesty : | majesty: | 1 |
| 15.14 | Raid: | said: | 1 |
| 15.17 | manfully : | manfully: | 1 |
| 15.23 | 0 | O | 1 |
| 15.32 | Nicenor, | Nicanor, | 1 |


### Douay OCR fixes, Matthew and Mark

Matthew (`Matt`, `0.1.67-poc`) and Mark (`Mark`, `0.1.67-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`47001.htm` to `48016.htm`, 44 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,118 pages (sha256 e1b89deddd43d03bd74f889bf3a34a792737ded307279849055a5375e07404f0); the 1,074 earlier pages are unchanged.

Luke (`Luke`, `0.1.68-poc`) and John (`John`, `0.1.68-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`49001.htm` to `50021.htm`, 45 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,163 pages (sha256 a01a2a68660881284bc7e441ae896bdd00f2bc3f6a033f390a94785a8f535b4f); the 1,118 earlier pages are unchanged.

Luke (`Luke`, `0.1.68-poc`) ships 24 chapters and 1,151 verses from `vendor/open-bibles/lat-clementine-luke.usfx.xml` (sha256 58a1870f95ca28432f946bdac542852369f32897c8c14c7d362b774987166bb8, USFX book LUK) and `vendor/open-bibles/eng-dra-luke.zefania.xml` (sha256 b68cc1089d109a74ca74708ea8738da257e96249cb3648a89035bc09e85f0ef1, eng-dra book 42), checked against drbo.org (`49001.htm` to `49024.htm`).

John (`John`, `0.1.68-poc`) ships 21 chapters and 879 verses from `vendor/open-bibles/lat-clementine-john.usfx.xml` (sha256 6cbfc8a5463d6534245a4c398d304b069fb903b4fd165e1b258201f6b7051a19, USFX book JHN) and `vendor/open-bibles/eng-dra-john.zefania.xml` (sha256 2f330d2f60f3cc6d83d5b9f786709dc234aaec3f755ac97b5df490dd0c2f175b, eng-dra book 43), checked against drbo.org (`50001.htm` to `50021.htm`).

Acts (`Acts`, `0.1.69-poc`) and Romans (`Rom`, `0.1.69-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`51001.htm` to `52016.htm`, 44 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,207 pages (sha256 72d6c5613d3fcbe36539736227381cafa250ad6d47b808b940e3fa0665cf8851); the 1,163 earlier pages are unchanged.

Acts (`Acts`, `0.1.69-poc`) ships 28 chapters and 1,004 verses from `vendor/open-bibles/lat-clementine-acts.usfx.xml` (sha256 df3408510c7af162bfc584f9acf7ee59e5d443a8d9373a9393ff4154dc8588e2, USFX book ACT) and `vendor/open-bibles/eng-dra-acts.zefania.xml` (sha256 0af1b84c4489fa520c8721c8781a4f5077e2fcf38c4e1d7723614fec07f0bac6, eng-dra book 44), checked against drbo.org (`51001.htm` to `51028.htm`).

Romans (`Rom`, `0.1.69-poc`) ships 16 chapters and 433 verses from `vendor/open-bibles/lat-clementine-romans.usfx.xml` (sha256 a6f9fe9318e08b1e079eeb994ae8a885a4f4c2a14d8e16262b702fff00846ee5, USFX book ROM) and `vendor/open-bibles/eng-dra-romans.zefania.xml` (sha256 eacbeb3eaf594c5a9996c498e86882837ece92bf1052e3446df1c373dc770dcd, eng-dra book 45), checked against drbo.org (`52001.htm` to `52016.htm`).

1 Corinthians (`1Cor`, `0.1.70-poc`), 2 Corinthians (`2Cor`, `0.1.70-poc`), and Galatians (`Gal`, `0.1.70-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`53001.htm` to `55006.htm`, 35 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,242 pages (sha256 dd77294d75b926c7414319ac521a5e34d8b62bb446872ac4fbbb3c0fc2c5be10); the 1,207 earlier pages are unchanged.

1 Corinthians (`1Cor`, `0.1.70-poc`) ships 16 chapters and 437 verses from `vendor/open-bibles/lat-clementine-1corinthians.usfx.xml` (sha256 f1cd603e0afec89376af4f9a64f5b63f3393b7b648375ad481efd15319c4ded3, USFX book 1CO) and `vendor/open-bibles/eng-dra-1corinthians.zefania.xml` (sha256 e50837fcd2e61f0d06aae379cabdbce1d553f5c0a4e80355beabfe32d90daf4d, eng-dra book 46), checked against drbo.org (`53001.htm` to `53016.htm`).

2 Corinthians (`2Cor`, `0.1.70-poc`) ships 13 chapters and 255 verses from `vendor/open-bibles/lat-clementine-2corinthians.usfx.xml` (sha256 dc49e639d4b551305bcc16b7e735d3066f09a9dc4bc1799f3cd6f7cc9e887534, USFX book 2CO) and `vendor/open-bibles/eng-dra-2corinthians.zefania.xml` (sha256 d31816c290ae8ec954cf1340df450f79add905be00e82ec2e68f83eb5c867dc2, eng-dra book 47), checked against drbo.org (`54001.htm` to `54013.htm`).

Galatians (`Gal`, `0.1.70-poc`) ships 6 chapters and 149 verses from `vendor/open-bibles/lat-clementine-galatians.usfx.xml` (sha256 f1e991083e260e64663dde1a9443694e33a4708b78cb5fdef1a39baf34c3fbcb, USFX book GAL) and `vendor/open-bibles/eng-dra-galatians.zefania.xml` (sha256 1d391509d8c515e46cd1c31b4992b24fbd7fbae21bd358b3a698b53a6de0ab3b, eng-dra book 48), checked against drbo.org (`55001.htm` to `55006.htm`).

Ephesians (`Eph`, `0.1.71-poc`), Philippians (`Phil`, `0.1.71-poc`), Colossians (`Col`, `0.1.71-poc`), 1 Thessalonians (`1Thess`, `0.1.71-poc`), 2 Thessalonians (`2Thess`, `0.1.71-poc`), 1 Timothy (`1Tim`, `0.1.71-poc`), 2 Timothy (`2Tim`, `0.1.71-poc`), Titus (`Titus`, `0.1.71-poc`), and Philemon (`Phlm`, `0.1.71-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`56001.htm` to `64001.htm`, 36 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,278 pages (sha256 52d9385a2c9216832e9b86f1b2619506ebc8b501b1e87ffe8c0f2fd070081213); the 1,242 earlier pages are unchanged.

Hebrews through Jude (`Heb`, `Jas`, `1Pet`, `2Pet`, `1John`, `2John`, `3John`, `Jude`, `0.1.72-poc`) are extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`65001.htm` to `72001.htm`, 34 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,312 pages (sha256 2c35f7d0dc792b63044ad73964d3c9ba12217df5b9bb5ae33c2af7ac60c12359); the 1,278 earlier pages are unchanged.

Hebrews (`Heb`, `0.1.72-poc`) ships 13 chapters and 303 verses from `vendor/open-bibles/lat-clementine-hebrews.usfx.xml` (sha256 6af0818579896d9a573b7c11dcb7bbe9b4ce8bb0a724582a888408ec151bab4c, USFX book HEB) and `vendor/open-bibles/eng-dra-hebrews.zefania.xml` (sha256 5625c9e0d2306f9f24e88c30da87698ad51eb3756e82ac3ca1263036aa02c880, eng-dra book 58), checked against drbo.org (`65001.htm` to `65013.htm`). eng-dra Hebrews 11:14 runs straight into 11:15, and 11:15 is a dummy verse ("dummy verses inserted by amos"), so both verses ship the drbo.org text verbatim (`DRBO_RESTORES`, source `Douay-Rheims Challoner (drbo.org)`). There are 2 restores. 9 counted exact-string fixes in 8 verses (`Heb 1:5`, `3:7`, `3:13`, `3:15`, `4:7` ×2, `9:15`, `11:38`, `13:8`: `to day` → `today`, `To day` → `Today`, `trangressions` → `transgressions`, `in caved of` → `in caves of`) make every Hebrews verse match drbo.org byte for byte (0 mismatches).

James (`Jas`, `0.1.72-poc`) ships 5 chapters and 108 verses from `vendor/open-bibles/lat-clementine-james.usfx.xml` (sha256 8dbb61fb8b00f4d797cd364ae39b3afcd630d2d5e4fa967d249327ea9b9a4479, USFX book JAS) and `vendor/open-bibles/eng-dra-james.zefania.xml` (sha256 e16917c964d9cc48226eba527afbaf68a9ca96e185e7d12e73474c6b59cadb92, eng-dra book 59), checked against drbo.org (`66001.htm` to `66005.htm`). 3 counted exact-string fixes in 3 verses (`Jas 2:8` `fulfil` → `fulfill`, `4:13` `To day or to morrow` → `Today or tomorrow`, `5:4` `Lord of sabaoth.` → `Lord of Sabaoth.`) make every James verse match drbo.org byte for byte (0 mismatches).

1 Peter (`1Pet`, `0.1.72-poc`) ships 5 chapters and 105 verses from `vendor/open-bibles/lat-clementine-1peter.usfx.xml` (sha256 e321758059a10040f73d52c296a0b0603595b49acb1db3d6c8893dae9b170ff2, USFX book 1PE) and `vendor/open-bibles/eng-dra-1peter.zefania.xml` (sha256 8607c9f2ae137aac51ffcf584edf906b1bd6d7c4a79e000686e1c3cefc1e21f7, eng-dra book 60), checked against drbo.org (`67001.htm` to `67005.htm`). 1 counted exact-string fix in 1 verse (`1Pet 4:2` `in the flesh ,` → `in the flesh,`) makes every 1 Peter verse match drbo.org byte for byte (0 mismatches).

2 Peter (`2Pet`, `0.1.72-poc`) ships 3 chapters and 61 verses from `vendor/open-bibles/lat-clementine-2peter.usfx.xml` (sha256 422ca2d3e3bb5d7ec57e10160f29bd17d27fbe3914303e31810a17bdac5afeec, USFX book 2PE) and `vendor/open-bibles/eng-dra-2peter.zefania.xml` (sha256 a6ba53e7b1dc06acab1d60e7476bdd27e1108279118cc4ac0a4800458a5fbca3, eng-dra book 61), checked against drbo.org (`68001.htm` to `68003.htm`). 0 exact-string fixes needed; every 2 Peter verse matches drbo.org byte for byte (0 mismatches).

1 John (`1John`, `0.1.72-poc`) ships 5 chapters and 105 verses from `vendor/open-bibles/lat-clementine-1john.usfx.xml` (sha256 8cd0c71262a2f638f2d494c180ee4076cf42a064834d39b1be9c27aaf0f555ab, USFX book 1JN) and `vendor/open-bibles/eng-dra-1john.zefania.xml` (sha256 b42492bb6d6d0d043c5492a72029e4765cf2969af513bf4185d042f8ea366810, eng-dra book 62), checked against drbo.org (`69001.htm` to `69005.htm`). 3 counted exact-string fixes in 3 verses (`1John 3:4`, `3:8`, `3:9` `commmitteth` → `committeth`) make every 1 John verse match drbo.org byte for byte (0 mismatches).

2 John (`2John`, `0.1.72-poc`) ships 1 chapter and 13 verses from `vendor/open-bibles/lat-clementine-2john.usfx.xml` (sha256 a8c090b66fec555fdb2f7550604cb4a19ca64e2452a49760a1c19c14d656f65d, USFX book 2JN) and `vendor/open-bibles/eng-dra-2john.zefania.xml` (sha256 ad8ccb1492adc321d6fbc3448a4b3fd9e103a75b5604fef1774714d8fff939e9, eng-dra book 63), checked against drbo.org (`70001.htm`). 0 exact-string fixes needed; every 2 John verse matches drbo.org byte for byte (0 mismatches).

3 John (`3John`, `0.1.72-poc`) ships 1 chapter and 14 verses from `vendor/open-bibles/lat-clementine-3john.usfx.xml` (sha256 03af1a4fde94d6cdb7ab463888a9e0489bb1ae9720b0df0655278c63b52333cc, USFX book 3JN) and `vendor/open-bibles/eng-dra-3john.zefania.xml` (sha256 c361b13323cdc5d975ebc055f824e04d526b5c610868be305babe18a2baf57d2, eng-dra book 64), checked against drbo.org (`71001.htm`). 0 exact-string fixes needed; every 3 John verse matches drbo.org byte for byte (0 mismatches).

Jude (`Jude`, `0.1.72-poc`) ships 1 chapter and 25 verses from `vendor/open-bibles/lat-clementine-jude.usfx.xml` (sha256 5dc241fdbd39be42bcc0d038227fd9f3a8d4aea258615b541b0d573aa0a2f5c6, USFX book JUD) and `vendor/open-bibles/eng-dra-jude.zefania.xml` (sha256 07250d05c57401c19e338bb9f11e1596de853c91278f9e4410b652bfaf236181, eng-dra book 65), checked against drbo.org (`72001.htm`). 1 counted exact-string fix in 1 verse (`Jude 1:20` `upon you most holy` → `upon your most holy`) makes every Jude verse match drbo.org byte for byte (0 mismatches).

Revelation (`Rev`, `0.1.73-poc`) is extracted from the pinned `lat-clementine.usfx.xml` and `eng-dra.zefania.xml` and verified word for word against drbo.org (`73001.htm` to `73022.htm`, 22 pages). The single drbo pin `vendor/drbo/drbo_douay.json` now holds 1,334 pages (sha256 c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9); the 1,312 earlier pages are unchanged.

Revelation (`Rev`, `0.1.73-poc`) ships 22 chapters and 405 verses from `vendor/open-bibles/lat-clementine-revelation.usfx.xml` (sha256 a1672f1e6fb46975bbde02bf39798bcfd521f4b534c40ae2fcb4de73fe72ced7, USFX book REV) and `vendor/open-bibles/eng-dra-revelation.zefania.xml` (sha256 664c33a750e235d713b56294daa9dec53e7459275286cf00883eb7bfc6bc5126, eng-dra book 66), checked against drbo.org (`73001.htm` to `73022.htm`). 5 counted exact-string fixes in 5 verses make every Revelation verse match drbo.org byte for byte (0 mismatches).

Ephesians (`Eph`, `0.1.71-poc`) ships 6 chapters and 155 verses from `vendor/open-bibles/lat-clementine-ephesians.usfx.xml` (sha256 a35a2c7ededb02f776d07e6d9fa6ebebb6f6f76ff598a33326f4e15b0717bfd1, USFX book EPH) and `vendor/open-bibles/eng-dra-ephesians.zefania.xml` (sha256 57df864e04c6151f78996397f6e9772e14245143f8c8a3068560dbc4277cc942, eng-dra book 49), checked against drbo.org (`56001.htm` to `56006.htm`).

Philippians (`Phil`, `0.1.71-poc`) ships 4 chapters and 104 verses from `vendor/open-bibles/lat-clementine-philippians.usfx.xml` (sha256 67be9a0f17c445e275d02eff56d11be213f9373b9be8407468c487e7db6535e3, USFX book PHP) and `vendor/open-bibles/eng-dra-philippians.zefania.xml` (sha256 af4e2790deecee1c123fdb40ab07ea3ce06ce286bb13e9760a3611dc0a3df5ed, eng-dra book 50), checked against drbo.org (`57001.htm` to `57004.htm`).

Colossians (`Col`, `0.1.71-poc`) ships 4 chapters and 95 verses from `vendor/open-bibles/lat-clementine-colossians.usfx.xml` (sha256 df663df75bdfef0b027475962c9fd1bf46c5422217422b9d89f154e0b0f29019, USFX book COL) and `vendor/open-bibles/eng-dra-colossians.zefania.xml` (sha256 d809b30da333f9224b0e1b8dd7e75302134da0f45861bdfdb9b9fa0abd7f7fa4, eng-dra book 51), checked against drbo.org (`58001.htm` to `58004.htm`).

1 Thessalonians (`1Thess`, `0.1.71-poc`) ships 5 chapters and 89 verses from `vendor/open-bibles/lat-clementine-1thessalonians.usfx.xml` (sha256 039f55b47fbae271c91303e623b7acb3edaaa91f3b0cb175b0e1a9c6d1ae8008, USFX book 1TH) and `vendor/open-bibles/eng-dra-1thessalonians.zefania.xml` (sha256 70f85dd7b523f31e28d72fda1363652042f179b5a45b486e16399d9b6b49bb4f, eng-dra book 52), checked against drbo.org (`59001.htm` to `59005.htm`).

2 Thessalonians (`2Thess`, `0.1.71-poc`) ships 3 chapters and 47 verses from `vendor/open-bibles/lat-clementine-2thessalonians.usfx.xml` (sha256 520ca2bdf75d68180d4390290852a8e0bfd66036c182803820bedd993961e228, USFX book 2TH) and `vendor/open-bibles/eng-dra-2thessalonians.zefania.xml` (sha256 12ab58cc84c363796118bb721ef71700a8133c8222cd8ea059798abfa5d0a246, eng-dra book 53), checked against drbo.org (`60001.htm` to `60003.htm`).

1 Timothy (`1Tim`, `0.1.71-poc`) ships 6 chapters and 113 verses from `vendor/open-bibles/lat-clementine-1timothy.usfx.xml` (sha256 63307fae83d7440d9a4aee2eda2c0a4ae185a7e9897242449c2e659880e9ce6c, USFX book 1TI) and `vendor/open-bibles/eng-dra-1timothy.zefania.xml` (sha256 5bce34bb1b0d1ea407908eb28c188978b5f69d76436b783f62cea7a422ccf8dc, eng-dra book 54), checked against drbo.org (`61001.htm` to `61006.htm`).

2 Timothy (`2Tim`, `0.1.71-poc`) ships 4 chapters and 83 verses from `vendor/open-bibles/lat-clementine-2timothy.usfx.xml` (sha256 02fcecf1e81ac63fd60c6d49c609cb2b983605484efb92c46883f5b2c5a71e81, USFX book 2TI) and `vendor/open-bibles/eng-dra-2timothy.zefania.xml` (sha256 50e00acd53d07a7ef807a1beebca9570d799ffe48dc30a7025e98efcab33ac51, eng-dra book 55), checked against drbo.org (`62001.htm` to `62004.htm`).

Titus (`Titus`, `0.1.71-poc`) ships 3 chapters and 46 verses from `vendor/open-bibles/lat-clementine-titus.usfx.xml` (sha256 18a807eb396f71ff15a9c12713f1dbb5e53f2af95bf7325025fc9e9255a3b5c6, USFX book TIT) and `vendor/open-bibles/eng-dra-titus.zefania.xml` (sha256 ae990649b13f9ff4f8eb0ce080737a7b6b919aad54c7a4cd1d46da0cd7898abd, eng-dra book 56), checked against drbo.org (`63001.htm` to `63003.htm`).

Philemon (`Phlm`, `0.1.71-poc`) ships 1 chapter and 25 verses from `vendor/open-bibles/lat-clementine-philemon.usfx.xml` (sha256 f35e39743da6813f77a0b960cbec042bc56d4bacd08e69f5488fc87b191f3c40, USFX book PHM) and `vendor/open-bibles/eng-dra-philemon.zefania.xml` (sha256 64e8bc4749953d845f9d86e19b4125af0745768fd7f58e8fbc467d2e3260f374, eng-dra book 57), checked against drbo.org (`64001.htm`).

Matthew (`Matt`, `0.1.67-poc`) ships 28 chapters and 1,070 verses from `vendor/open-bibles/lat-clementine-matthew.usfx.xml` (sha256 a9991192fcada1c5ef9ff6c173c3533900ffa76f095cb94bc6fb459824060856, USFX book MAT) and `vendor/open-bibles/eng-dra-matthew.zefania.xml` (sha256 ab5c57318d47f0a492afb2e37d02891df2eb34e829c3053b9065f4847fec6dae, eng-dra book 40), checked against drbo.org (`47001.htm` to `47028.htm`).

eng-dra Matthew 12:42 runs straight into 12:43 after a "Transfer interrupted!" break, and 12:43 is a dummy verse ("dummy verses inserted by amos"), so both verses ship the drbo.org text verbatim (`DRBO_RESTORES`, source `Douay-Rheims Challoner (drbo.org)`). There are 2 restores. 32 counted exact-string fixes in 31 verses make every Matthew verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.10 | Manesses | Manasses | 1 |
| 5.9 | Blesses | Blessed | 1 |
| 5.31 | Whoseoever | whosoever | 1 |
| 5.43 | neighbor | neighbour | 1 |
| 6.30 | to day | today | 1 |
| 6.30 | to morrow | tomorrow | 1 |
| 6.34 | to morrow | tomorrow | 1 |
| 7.3 | Any why | And why | 1 |
| 9.16 | fullness | fulness | 1 |
| 9.18 | And he was speaking | As he was speaking | 1 |
| 10.36 | And as a man's | And a man's | 1 |
| 12.9 | he has passed | he had passed | 1 |
| 12.12 | it it lawful | it is lawful | 1 |
| 12.45 | that man in made | that man is made | 1 |
| 15.2 | trangress | transgress | 1 |
| 16.1 | Sadduccees | Sadducees | 1 |
| 16.3 | To day | Today | 1 |
| 16.13 | Cesarea | Caesarea | 1 |
| 17.23 | recieved | received | 1 |
| 19.4 | Made them | made them | 1 |
| 19.19 | neighbor | neighbour | 1 |
| 20.3 | going about | going out about | 1 |
| 21.28 | to day | today | 1 |
| 22.4 | beeves | calves | 1 |
| 22.39 | neighbor | neighbour | 1 |
| 23.10 | is you master | is your master | 1 |
| 23.21 | by temple | by the temple | 1 |
| 23.38 | you house | your house | 1 |
| 24.24 | shall show | shall shew | 1 |
| 26.65 | high priests | high priest | 1 |
| 27.20 | ask Barabbas, and make Jesus away | ask for Barabbas, and take Jesus away | 1 |
| 28.17 | seeing them | seeing him | 1 |

| verse | drbo.org |
|-------|----------|
| Matt 12.42 | https://www.drbo.org/chapter/47012.htm |
| Matt 12.43 | https://www.drbo.org/chapter/47012.htm |

Mark (`Mark`, `0.1.67-poc`) ships 16 chapters and 677 verses from `vendor/open-bibles/lat-clementine-mark.usfx.xml` (sha256 c6cd540ff61410de899ba4c2c475508c304c26b31625ab559c3b35370537b229, USFX book MRK) and `vendor/open-bibles/eng-dra-mark.zefania.xml` (sha256 986c649b129f5def7b81e96d7bcdfb6d60f66e64dc04369bca2138f302149286, eng-dra book 41), checked against drbo.org (`48001.htm` to `48016.htm`).

There is no restore (0 restores). 18 counted exact-string fixes in 18 verses make every Mark verse match drbo.org byte for byte (0 mismatches).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.10 | of he water | of the water | 1 |
| 2.16 | disiples | disciples | 1 |
| 2.18 | disiples | disciples | 1 |
| 3.31 | bretheren | brethren | 1 |
| 4.16 | recieve | receive | 1 |
| 6.38 | two fishes | two fishes. | 1 |
| 7.7 | to they worship | do they worship | 1 |
| 7.10 | Honor | Honour | 1 |
| 9.30 | his disciple, | his disciples, | 1 |
| 9.43 | Where there worm | Where their worm | 1 |
| 9.47 | Where the worm | Where their worm | 1 |
| 9.49 | unsavory | unsavoury | 1 |
| 12.1 | winefat | winevat | 1 |
| 13.35 | therefor, | therefore, | 1 |
| 14.30 | to day | today | 1 |
| 14.39 | A going away | And going away | 1 |
| 14.47 | An one of them | And one of them | 1 |
| 16.20 | every where | everywhere | 1 |



### Douay OCR fixes, Luke and John

Luke: 28 verses with OCR fixes, 0 shifts, 0 restores (1,151/1,151 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.11 | alter | altar | 1 |
| 3.16 | mightier that I | mightier than I | 1 |
| 5.12 | ina certain | in a certain | 1 |
| 5.26 | to day | today | 1 |
| 5.37 | old bottle: | old bottles: | 1 |
| 6.13 | apostles): | apostles). | 1 |
| 7.28 | prophet that John | prophet than John | 1 |
| 9.6 | every where | everywhere | 1 |
| 9.57 | withersoever | whithersoever | 1 |
| 10.14 | judgement | judgment | 1 |
| 10.18 | lightening | lightning | 1 |
| 11.33 | nore | nor | 1 |
| 11.51 | alter | altar | 1 |
| 12.28 | to day | today | 1 |
| 12.28 | to morrow | tomorrow | 1 |
| 13.7 | Cut it done | Cut it down | 1 |
| 13.32 | to day | today | 1 |
| 13.32 | to morrow | tomorrow | 1 |
| 13.33 | to day | today | 1 |
| 13.33 | to morrow | tomorrow | 1 |
| 14.29 | able ti finish | able to finish | 1 |
| 16.18 | commmitteth | committeth | 1 |
| 16.25 | Lazareth | Lazarus | 1 |
| 17.24 | lightening | lightning | 1 |
| 17.35 | keft | left | 1 |
| 18.13 | O god | O God | 1 |
| 18.14 | rather that the other | rather than the other | 1 |
| 20.24 | Shew me a | shew me a | 1 |
| 22.66 | cane together | came together | 1 |
| 24.21 | to day | today | 1 |
| 24.28 | drew night to | drew nigh to | 1 |

John: 11 verses with OCR fixes, 2 shifts (`4.17` from `eng-dra` `4.16` where verse 17 was merged into verse 16; `15.10` from `eng-dra` `15.1` where verse 10 was placed at verse 1), and 9 restores (`15.1`–`15.9`, replaced by `dummy verses inserted by amos` upstream and absent from `eng-dra`) (879/879 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 4.16 | hither. 17 The woman answered, and said: I have no husband. Jesus said to her: Thou hast said well, I have no husband: | hither. | 1 |
| 4.17 | Jesus saith to her: Go, call thy husband, and come hither. 17 The woman | The woman | 1 |
| 4.21 | not in Jerusalem | nor in Jerusalem | 1 |
| 4.25 | Christ); therefore | Christ). Therefore | 1 |
| 8.46 | convince | convict | 1 |
| 9.17 | opened they eyes | opened thy eyes | 1 |
| 10.35 | to whom to word | to whom the word | 1 |
| 14.9 | Shew us | shew us | 1 |
| 16.8 | convince | convict | 1 |
| 19.24 | cast lot. | cast lots. | 1 |
| 19.29 | vinegar and hyssop | vinegar about hyssop | 1 |

### Douay OCR fixes, Acts and Romans

Acts: 18 verses with OCR fixes, 0 shifts, 0 restores (1,004/1,004 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.26 | any tongue | my tongue | 1 |
| 3.10 | Beartiful | Beautiful | 1 |
| 5.16 | neighboring | neighbouring | 1 |
| 5.17 | prist | priest | 1 |
| 8.28 | this chariot | his chariot | 1 |
| 9.2 | wemen | women | 1 |
| 9.11 | Stait | Strait | 1 |
| 10.25 | Cornelius came to meet him, Cornelius came to meet him, | Cornelius came to meet him, | 1 |
| 17.30 | every where | everywhere | 1 |
| 18.9 | nights | night | 1 |
| 21.16 | Mnason | Manson | 1 |
| 21.25 | strangles | strangled | 1 |
| 21.28 | every where | everywhere | 1 |
| 21.37 | May speak | May I speak | 1 |
| 23.20 | to morrow | tomorrow | 1 |
| 24.16 | toward God | towards God | 1 |
| 25.22 | To morrow | Tomorrow | 1 |
| 28.22 | every where | everywhere | 1 |

Romans: 1 verse with OCR fixes, 2 shifts (`9.10` from `eng-dra` `9.1` and `11.10` from `eng-dra` `11.1`), and 18 restores (`9.1`–`9.9` and `11.1`–`11.9`, replaced by `dummy verses inserted by amos` upstream and absent from `eng-dra`) (433/433 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.27 | fulfil | fulfill | 1 |

### Douay OCR fixes, 1 Corinthians, 2 Corinthians, and Galatians

1 Corinthians: 53 verses with OCR fixes, 0 shifts, 0 restores (437/437 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 2.7 | glory : | glory: | 1 |
| 2.10 | this Spirit | his Spirit | 1 |
| 3.1 | in Christ. | in Christ, | 1 |
| 3.3 | man ? | man? | 1 |
| 3.4 | men ? | men? | 1 |
| 3.8 | ate one | are one | 1 |
| 3.16 | in you ? | in you? | 1 |
| 3.22 | to some | to come | 1 |
| 4.7 | thee ? | thee? | 1 |
| 4.7 | received ? | received? | 1 |
| 4.7 | received it ? | received it? | 1 |
| 4.17 | every where | everywhere | 1 |
| 4.21 | will you ? | will you? | 1 |
| 4.21 | meekness ? | meekness? | 1 |
| 5.6 | lump ? | lump? | 1 |
| 5.12 | without ? | without? | 1 |
| 5.12 | within ? | within? | 1 |
| 6.1 | saints ? | saints? | 1 |
| 6.2 | world ? | world? | 1 |
| 6.2 | matters ? | matters? | 1 |
| 6.3 | angels ? | angels? | 1 |
| 6.3 | world ? | world? | 1 |
| 6.5 | brethren ? | brethren? | 1 |
| 6.15 | Christ ? | Christ? | 1 |
| 6.15 | harlot ? | harlot? | 1 |
| 6.16 | body ? | body? | 1 |
| 6.19 | own ? | own? | 1 |
| 7.16 | husband ? | husband? | 1 |
| 7.16 | wife ? | wife? | 1 |
| 7.18 | circumcised ? | circumcised? | 1 |
| 7.18 | uncircumcision ? | uncircumcision? | 1 |
| 7.21 | bondman ? | bondman? | 1 |
| 7.27 | a wife ? | a wife? | 2 |
| 8.3 | any any | any man | 1 |
| 8.5 | many); | many). | 1 |
| 8.10 | idols ? | idols? | 1 |
| 8.11 | died ? | died? | 1 |
| 9.24 | prize ? | prize? | 1 |
| 10.16 | Christ ? | Christ? | 1 |
| 10.16 | Lord ? | Lord? | 1 |
| 10.18 | altar ? | altar? | 1 |
| 10.19 | then ? | then? | 1 |
| 10.19 | thing ? | thing? | 2 |
| 10.22 | jealousy ? | jealousy? | 1 |
| 10.29 | conscience ? | conscience? | 1 |
| 10.30 | thanks ? | thanks? | 1 |
| 11.22 | not ? | not? | 1 |
| 11.30 | inform | infirm | 1 |
| 12.15 | body ? | body? | 1 |
| 12.16 | body ? | body? | 1 |
| 13.12 | know I part | know in part | 1 |
| 14.7 | harped ? | harped? | 1 |
| 14.8 | battle ? | battle? | 1 |
| 14.9 | said ? | said? | 1 |
| 14.15 | then ? | then? | 1 |
| 14.16 | blessing ? | blessing? | 1 |
| 14.23 | mad ? | mad? | 1 |
| 14.26 | brethren ? | brethren? | 1 |
| 14.36 | from you ? | from you? | 1 |
| 14.36 | unto you ? | unto you? | 1 |
| 15.20 | sleep : | sleep: | 1 |
| 15.32 | to morrow | tomorrow | 1 |
| 16.11 | breatheren | brethren | 1 |
| 16.12 | breatheren | brethren | 1 |
| 16.13 | faith,do | faith, do | 1 |

2 Corinthians: 8 verses with OCR fixes, 0 shifts, 0 restores (255/255 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.8 | ignorant,brethren | ignorant, brethren | 1 |
| 5.10 | judgement | judgment | 1 |
| 7.1 | sactification | sanctification | 1 |
| 7.12 | that I did the wrong | that did the wrong | 1 |
| 8.3 | ( I bear | (I bear | 1 |
| 11.23 | wise): | wise). | 1 |
| 12.1 | indeed): | indeed), | 1 |
| 12.3 | knoweth): | knoweth), | 1 |

Galatians: 3 verses with OCR fixes, 0 shifts, 0 restores (149/149 exact parity with `drbo.org`).

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 5.16 | fulfil | fulfill | 1 |
| 5.26 | envying on another | envying one another | 1 |
| 6.2 | fulfil | fulfill | 1 |


| drbo.org page | sha256 |
|---------------|--------|
| https://www.drbo.org/chapter/45001.htm | 9425f866120c1ce5f0654bd858d08d6618ed42323d31ff6057ee8d79d8c4c954 |
| https://www.drbo.org/chapter/45002.htm | 7d89ce0ddb26a507e8734de839207cf39dce101d2af6b5fc2c61b5b9e0b04366 |
| https://www.drbo.org/chapter/45003.htm | 535fa0ce77a8a93159b5977da599d6c5b6a25ab35be6afbff33ce6d5e03d42e5 |
| https://www.drbo.org/chapter/45004.htm | 5c1280771d41ce5f327e5ea63ed6e72fb6e331a302c67589dd09211b7b967435 |
| https://www.drbo.org/chapter/45005.htm | ae1d362691fea3371aab0878fe50634ee2bc12f3344fce2395d5678406c6819a |
| https://www.drbo.org/chapter/45006.htm | fd99c94a8ee50654a810f5791479983a6976598546c37e91c9c035beb35b2c78 |
| https://www.drbo.org/chapter/45007.htm | 7493058c53edc1d5b3c95476a4e3b00ba94d4f1dee7cc2833211758bf83cdcc4 |
| https://www.drbo.org/chapter/45008.htm | b91a0578385aae71e6beb9212c6d84724aced05ec86540b74a19b29ce1937720 |
| https://www.drbo.org/chapter/45009.htm | 6c0aab6101673e6ea65ac673444f0fa5363b5f321868b8b7ea49f9aaf3b63c52 |
| https://www.drbo.org/chapter/45010.htm | 852218e24fcada53e442e97d2d81f4c88ac50b6d20529652202ccd83ecb4181d |
| https://www.drbo.org/chapter/45011.htm | 9299ba383cfa29152de45500f77b2501541e8ee6a883931a56e0f0501e856792 |
| https://www.drbo.org/chapter/45012.htm | 8817de3b0f90018d7e4fa5481bebcab43ded6c22de8c315b9c676f0fff3bd44b |
| https://www.drbo.org/chapter/45013.htm | 7903dfa392243eb7c2154e4618df0640ba45eb001e6612b702cdad0c0435865e |
| https://www.drbo.org/chapter/45014.htm | 52226b9dd41291c5b95c055b18addb06ae52b316fbfc2153bd74f287bccbdedc |
| https://www.drbo.org/chapter/45015.htm | 6bada972a27ebe14208592c81b4616cb62d9a59b141085e9ed854259b9eecada |
| https://www.drbo.org/chapter/45016.htm | 07dc5eb1c1aded4dfa8ebd8c3d8f1673481d358b804b771dfbf340d54c32e4cb |
| https://www.drbo.org/chapter/46001.htm | 762faf5ae5cd32b7005b7be4b96d16be298ad93a15442d12b5aafab04e8d8d03 |
| https://www.drbo.org/chapter/46002.htm | 438538725be4aca5d9ac3e5f2d73ff9c37ccd0f382f138c18e29a2c6128081d9 |
| https://www.drbo.org/chapter/46003.htm | 1f981e337fb635acf95d316c1caea5d78986cc7ef4c30ca15cd906e2e74d65fc |
| https://www.drbo.org/chapter/46004.htm | 8349dc43e4f4c9faa18f39c2d8e277ac34b5b838c1d8b6c133b847e602065057 |
| https://www.drbo.org/chapter/46005.htm | 1ae5f66b78c85abfcb7bf34caec9881490c141f4560efd9085c6d65f880971c3 |
| https://www.drbo.org/chapter/46006.htm | 8767425e4a84abc423f8c0a8abb1f35643913ecff5c04adbc46bbe0e88276825 |
| https://www.drbo.org/chapter/46007.htm | 5138f531323972662d0adaf5679d20260c2e92284ffdd649e8b69e026e69140a |
| https://www.drbo.org/chapter/46008.htm | 94747238bf324a125f5a6bcacc8efce82cea727de31bb55659fbee499ca97cbb |
| https://www.drbo.org/chapter/46009.htm | 7f651f692d2126ab9cbf49d3c7911a98424ba98b59dc61606511c35f294c4436 |
| https://www.drbo.org/chapter/46010.htm | 0ab384bac6eb8cf166aeb213496d2154c655b4b4096a4088e6330b3663dbb910 |
| https://www.drbo.org/chapter/46011.htm | e14bb1e1111337948192e0f9fed06c2b7b0999f30850b090857e44a698bb9f6c |
| https://www.drbo.org/chapter/46012.htm | 0306be91d07b8f01a8b1c434eb03843d9c256a38d197cca23a44854bd9e2f692 |
| https://www.drbo.org/chapter/46013.htm | 2de9c515ae7bfbb97955525d2ef28a29bc66a699f8415831d4991e319f6194d7 |
| https://www.drbo.org/chapter/46014.htm | 1c8d35d9a12efb9e1bbea2f5eb13fd6f5759966b930a038ac65567dd1f2ebaa0 |
| https://www.drbo.org/chapter/46015.htm | 66394a9596a8162f20716d1ece0f4b7a90686e06cc362f742a7ad208ada51347 |
| https://www.drbo.org/chapter/47001.htm | d0b6c74b898d53c7bb571427176ea16b03fb8b46c9bc646bbb836052c69d16e8 |
| https://www.drbo.org/chapter/47002.htm | 0507ecc777d4e8705a7c9182c40ab182aec7a699d1b33d14186cbcd5699183ed |
| https://www.drbo.org/chapter/47003.htm | 0a842a1a7eb4d33c597099cec45f3567f93d33ae1986bd6187bebc2d6c91c3f1 |
| https://www.drbo.org/chapter/47004.htm | 74e91734aca800dbda3d5c87beae37fcf7aa57f91350c86e4fa3e84f937147f6 |
| https://www.drbo.org/chapter/47005.htm | 6e5d4dae38f41dc5ec580dde9241e3fa2fab66c185187d1173278e1c072cf4d8 |
| https://www.drbo.org/chapter/47006.htm | 79adc4dafc08e5a004c11554fe0e9b33b9b8f0b86218dc9fb0d53e4884d9b312 |
| https://www.drbo.org/chapter/47007.htm | 10f61b443451d09a739e7e09bfbc6e3396d55286b944937e3f05b8c3a1f44102 |
| https://www.drbo.org/chapter/47008.htm | 80f415edd5a5cf99950a8c8fb55be48e736f386520d3226efcfa60d0a859b159 |
| https://www.drbo.org/chapter/47009.htm | 6e6bc2746b57082456f26118fd72f76ae1d49a7748d51d9c25f2689e2487d293 |
| https://www.drbo.org/chapter/47010.htm | fe8bbfd4687fa1818cc58dac644f8994ecd4f4cac98eddefbc70643140a3d3ca |
| https://www.drbo.org/chapter/47011.htm | 3159a5befcd40ede955e6edd71bd4886d69dac517859494f11683b182b6f0c73 |
| https://www.drbo.org/chapter/47012.htm | 05d1169f469572a1e44c81fa91951aae468bee2073aa7d2e691375e912bb89fc |
| https://www.drbo.org/chapter/47013.htm | 176dddfd8251a14e8783d06d7706e4e902ab39186085d45d0203a12a081174d7 |
| https://www.drbo.org/chapter/47014.htm | 7d26ab51044f9170980246865cb2a50c7f1a9dd589fa948c49ea03ebe0f320fa |
| https://www.drbo.org/chapter/47015.htm | 17460dfa9bed5a23442e7c70ad35928683b5ff05efe0f732aedfaa2ace0ac770 |
| https://www.drbo.org/chapter/47016.htm | 1301bac08447d85c4b0751b47a833719a8feaba6448ed4401a8198896936bf98 |
| https://www.drbo.org/chapter/47017.htm | 27326a509ba7a2402bf46a672e49b09a97ea3e5151459cce130cfd659617e184 |
| https://www.drbo.org/chapter/47018.htm | d447e564788f4e5b5936639be9f9da96f9a727190f946bb0e23b43b4a651aa46 |
| https://www.drbo.org/chapter/47019.htm | 06c7c98d4a83d64c6b39169fe2c95b45142ad5d0d26eec98dd9cc5d43d6231df |
| https://www.drbo.org/chapter/47020.htm | 07e1b5d33ae63bd0912ef5ad0463fd23ec91206f4a1a3066c15e8ff287fa9b59 |
| https://www.drbo.org/chapter/47021.htm | 843eea2a4a2da8c03e652cb80e8b091f8fcc161f9e6bdeb9d6d6881f71268644 |
| https://www.drbo.org/chapter/47022.htm | d6737998ff10229ebf23037fe33a471d91caf4d11d97c9d35123a56b4c3e9d25 |
| https://www.drbo.org/chapter/47023.htm | 357562d4ba05a5576c1e13dc9a771cc5cfd4cd5037faf60eabddd969d6ed7e8a |
| https://www.drbo.org/chapter/47024.htm | 8d3178e7704ec87b89286cae4cd73ca9435d14c9c9786befa984a54edcd0e8f4 |
| https://www.drbo.org/chapter/47025.htm | a0c38880dc2d38debf00493e72160a1c4d1c43ef58c714c9229a470176996f6b |
| https://www.drbo.org/chapter/47026.htm | 5b775e1f5b2a782337084ca3eafffbdf88d5c7322d3bc2d7319a413942fb806a |
| https://www.drbo.org/chapter/47027.htm | ed9ceadf85daaba55ba66f798300f3ec729cbf0da0eae80872b71762f44ac9b7 |
| https://www.drbo.org/chapter/47028.htm | 0b5998fd7c55206c3bd2b8337a2610cfc5c7bab270a4fcc3dca2b3e73f1dd9eb |
| https://www.drbo.org/chapter/48001.htm | 2c15ea8dca5f2a5ac4652aa28f99e2136e1aed0fda7bdcd37ce321abe1764b20 |
| https://www.drbo.org/chapter/48002.htm | 749fff1f3173b4cf5091fca899d3d0ed456b74add20d3120f032bd6bd69b95b9 |
| https://www.drbo.org/chapter/48003.htm | 30c4fc1fd4f75b3a89ad42ae264ae488e9791e9f2c3a2f8215a0a3d37a323d21 |
| https://www.drbo.org/chapter/48004.htm | ccea37e27ebec4de896c41a206391e33ca6fc5ebeeb350616a15c114f1b036ea |
| https://www.drbo.org/chapter/48005.htm | c96721fec107cc6859f5fc4788922a4f6bf85403e92e525e69da07292411602a |
| https://www.drbo.org/chapter/48006.htm | 17ba3625746c388440450eb4e20d1994f155871de476221c1352ed05da165e29 |
| https://www.drbo.org/chapter/48007.htm | a99411fa7f4f6ff8ea6068cd4db7abef0cf504e42ab6a0f71d95f19fec3bcf01 |
| https://www.drbo.org/chapter/48008.htm | ef4cc74fc5d8f13ca03e94303355e23c229048a2c3ba27bc0a2ba517657e6991 |
| https://www.drbo.org/chapter/48009.htm | 9b07d691a2b72188667fb33832d7f7bb6726edb6f27d19757862df96a37edb92 |
| https://www.drbo.org/chapter/48010.htm | 285c94ba479a024b4d8807672194903e278b7ef5ec6b5e1b6ef3f38f8739208b |
| https://www.drbo.org/chapter/48011.htm | 1b54bcba9f66d0324bf5c3373a19f03ee1c06986243a177b0f5485906aabfc61 |
| https://www.drbo.org/chapter/48012.htm | d9cf501634724d696b7dd65e5808f0c45dca89f09e45e61c8504359010145b02 |
| https://www.drbo.org/chapter/48013.htm | cc7e3e896198b6865b41032b8f81ba4099b3778b3742572f975cc3a27ad172a5 |
| https://www.drbo.org/chapter/48014.htm | 1a81e552b1804a4456a50f1dc0178995f4dfcbfcbd875f758f4fa54c6a52f2d1 |
| https://www.drbo.org/chapter/48015.htm | d105f79db42023d7c323412fb7ea1c2b2da5de8a8ff7928c599f816414a782c3 |
| https://www.drbo.org/chapter/48016.htm | 967b082780c94804575d9fe724d21ff509da3d3810924939aff0ff41df0434c4 |
| https://www.drbo.org/chapter/49001.htm | e1939897776a3319f7b7e557541b35f7bc3f360f0c2586d6e95e8d15601e1605 |
| https://www.drbo.org/chapter/49002.htm | 2e8de05ef0ef3e24cf839758fcd2de66fb1b3fff3b121e6f5ae1179090ffd76a |
| https://www.drbo.org/chapter/49003.htm | 73b69e09b5f797e298e9d6e166eae2e5bda784bab94bc97019ff68ab60bb2d86 |
| https://www.drbo.org/chapter/49004.htm | e4779d706df61acc2850a75b27376fb65b2298147d7656d192faf9b1f06541a2 |
| https://www.drbo.org/chapter/49005.htm | e32ba9215cd87d23372add7191ae4664cf1701a9b597252310f1a8f0cc8b5627 |
| https://www.drbo.org/chapter/49006.htm | a2db6d080abc175636df58434d1d5b38a136a3ac9d227141cb213415bc76a937 |
| https://www.drbo.org/chapter/49007.htm | ac8ab58ef2554e359fd31244eb08b6f351a04c3f0bed55f4f5a55419b1875006 |
| https://www.drbo.org/chapter/49008.htm | 868324e1087ea21900dd0fcf63d3d29567abaa423ee2b173b584560f5d27fc3b |
| https://www.drbo.org/chapter/49009.htm | ecb9269ec6827aaa179642eea8cfcf058bd2979078bbf108dc7557f3f02ac41c |
| https://www.drbo.org/chapter/49010.htm | 0fd26a3cb7de68213ee05b708aac59c38e0e02f9d989d94a4b64db173c06abef |
| https://www.drbo.org/chapter/49011.htm | bfc18ec1ae568140e0858fd0c0d4f1c8d588be8f83f2fa3c4ee04e0e21bf90c2 |
| https://www.drbo.org/chapter/49012.htm | 93bcebba18c2a0a539531212763e9fff5c36fbdab558f6b3a634935b8446ccaf |
| https://www.drbo.org/chapter/49013.htm | 78cbcba05627ba885730455ababf8b04c60a54dedbbf943e2fe514469d8d3667 |
| https://www.drbo.org/chapter/49014.htm | 9f85759e41485b95e9e03376a79c9f1204cc726cb7f2b403fd0cfcff98b51c73 |
| https://www.drbo.org/chapter/49015.htm | dfd4c50796e4a1949da8079784a99fdeb264655f1668d458354893f24882e63d |
| https://www.drbo.org/chapter/49016.htm | ea77533621c2eea13b4446da62917f71bdabef6a2ff17eb8484198a651687e2e |
| https://www.drbo.org/chapter/49017.htm | a88919348560f7f8426ed0e7f776f4cda1f82eac0489b87c38db06dc8cf6486b |
| https://www.drbo.org/chapter/49018.htm | b48f62e47e47bb67862d56f8cc75fd55e4ae837dc953ee36178084e8cfcbcc9d |
| https://www.drbo.org/chapter/49019.htm | 2c9f3386b87ea47072c3dc03f406ac1d683292cb4737e2f984ca4ae2949c5ea4 |
| https://www.drbo.org/chapter/49020.htm | 0d2e0ab1a443d908f23452c385efa36fdce437f0016da61ed07478cd06df78ba |
| https://www.drbo.org/chapter/49021.htm | f5d7f9a0e2d86f6f88cc02fa9cca67ad292d7ff04a9ada521a41c1f2d49196fe |
| https://www.drbo.org/chapter/49022.htm | 35d2c68e90cd09c03193bdbcb4a44c898bf293a95c77797119c4c10d50d1bb86 |
| https://www.drbo.org/chapter/49023.htm | 83e1f61af70395236551985e57ab1669a6ea013b10d4557b169ee5fdb812802e |
| https://www.drbo.org/chapter/49024.htm | 61d794c5115263da8778f16b06d8f5008a62575adfe99231aa2ded5a87bd55ce |
| https://www.drbo.org/chapter/50001.htm | 80a31d4b27c9a0164172ed7a8e106af0b5b4b1da8637ad111f525e7b37aa469a |
| https://www.drbo.org/chapter/50002.htm | d7f651b8a4ab6212f13b819e6e81332a80db2c26367600df1c998b269b29ec58 |
| https://www.drbo.org/chapter/50003.htm | 9dde55d1f0dbe71e53cd5b3eb80457596b7edf7691dc620f121791678f15cee8 |
| https://www.drbo.org/chapter/50004.htm | 47d4380588ebea366eb32b5330847ba461d957eb44eda9a37e37310bb46b7228 |
| https://www.drbo.org/chapter/50005.htm | b87660c13afacf516c58ac8478525c527912255af2d0cfe9e2d69bbce4d5788e |
| https://www.drbo.org/chapter/50006.htm | 631032138540b8a70705ae683c23c32edfe3cc658b42161d135c58c5e3a1a75b |
| https://www.drbo.org/chapter/50007.htm | 616f2770fa6524694f30868ea275f24edb44fa785c72f79f336dd3ca546d8abe |
| https://www.drbo.org/chapter/50008.htm | 281e6fd34323353f57009615d92407faa97eb1e3323676c227749fc9d8af57c8 |
| https://www.drbo.org/chapter/50009.htm | b73a57a0eefd6c6ae77532298591dc5694409fd4f178fda791bec5a65bde728e |
| https://www.drbo.org/chapter/50010.htm | 400aa2f4f9f2c8763200620d9aeb84ede468f3099c99489458e6133fe765ace2 |
| https://www.drbo.org/chapter/50011.htm | 0e9c9264c8887eef4744b919dc0f59cd17291037e86114aad69b64aa5eeb8383 |
| https://www.drbo.org/chapter/50012.htm | 2eec871df084dd58fa9dbc38df009b8197c9a8d7531b33a2fb2a4bd65906422a |
| https://www.drbo.org/chapter/50013.htm | e1d31b2aa346efcd65822c0102aa6bd699a0d34363b95fad7b404d4a80c43431 |
| https://www.drbo.org/chapter/50014.htm | c1734542f75a38aa5e6a38f9a47fb7d3a68ed0b7fadd12e7f739ee6e83744590 |
| https://www.drbo.org/chapter/50015.htm | 6c9f04fd37c178afa023efcee99ddd0570fc1a31a4ece507f6fd014af6c09b21 |
| https://www.drbo.org/chapter/50016.htm | 12a568d09db03115d5efd8fff00fd35f2e0c1cac8e42077ad6dc84344bd90b34 |
| https://www.drbo.org/chapter/50017.htm | 6dd3c0073d5c565fe211cda230db13e8a635dbcca2879b00a0d4d3d97355a877 |
| https://www.drbo.org/chapter/50018.htm | 6a0e5c34421cfe6541a516a09c27c97e523da27366e0a854733f70665202ac91 |
| https://www.drbo.org/chapter/50019.htm | aafdc189b4c15e0ef6cfcab1f38379bd7abbf663cce10c8b74ccfb5896b00a0e |
| https://www.drbo.org/chapter/50020.htm | 537c8444649d268cc5a022055c15e171f3822adb71780d482adac94853ba2c21 |
| https://www.drbo.org/chapter/50021.htm | 28ec1492f056874557349d7dff6b78cab384d2f0d7db5687b84c50001677a8a6 |
| https://www.drbo.org/chapter/51001.htm | d61a29772c0a9b64ab09c6c95a3ce80e31df3ea53040a159668b50fb6529bda3 |
| https://www.drbo.org/chapter/51002.htm | 84f90f2a0cd83c3271a3042c36eff3ce12dea28b0a2e502bc275d88771c14314 |
| https://www.drbo.org/chapter/51003.htm | dfc259ac21474841d1b599f8df2b72607eb8a3182953c77d16c33afaac805a0b |
| https://www.drbo.org/chapter/51004.htm | f4a7c47f2d29ff21f7d526e25e6cc83890e857e04f47168a71ea20eb1814afb7 |
| https://www.drbo.org/chapter/51005.htm | 3873daeda673b406dabc70dfb0cd24786148fddc125ed2c0f0ea81a0923c3801 |
| https://www.drbo.org/chapter/51006.htm | 96681c29bf7fba78669e945cf49ad95c34642c79a44aa314237a2648b1a6034e |
| https://www.drbo.org/chapter/51007.htm | 5fd56def43a948a58fac095a337e4e208025b8927a2d5968d3b70273fdbc6474 |
| https://www.drbo.org/chapter/51008.htm | e2210c24d7a0bafcb3d04a439309357e9e18e52215902e9952c8c557c243ffd8 |
| https://www.drbo.org/chapter/51009.htm | f36e882be3f4b8fbcd2e45eebe4455432a32c60d6581d30d4a49e6b2e1116b80 |
| https://www.drbo.org/chapter/51010.htm | 11d7e3d27312d3d4d53c800e6b810d86a30b90b56ec4ec188da664567c807b1f |
| https://www.drbo.org/chapter/51011.htm | a8e46a5edc4f02ecb5d94fb18b956bd898023092b85f0ff62d89b958b04925c7 |
| https://www.drbo.org/chapter/51012.htm | 44cf079620087cbd7639eb2a3f91df42acb393dd7e8c4cec5822381e954346e7 |
| https://www.drbo.org/chapter/51013.htm | ab546ad8f8b7a95a876fb5fef4df7dee8ee2ad46aeab9f17a2c1594b673d84e5 |
| https://www.drbo.org/chapter/51014.htm | a5f8a66f36bab923d313e270e5ba78e77536470a9bec865a27ec12e300622a26 |
| https://www.drbo.org/chapter/51015.htm | f1b3046893a6013b142f0cca0571cfaeb84469446db096afe4a6e37d78bbe8d1 |
| https://www.drbo.org/chapter/51016.htm | 746c1c2d790db0d8560ddd1533f63ac7bbf0b180fb53b693640051d332f2efe5 |
| https://www.drbo.org/chapter/51017.htm | 7b913254dc95aa9a981454a4926f759f14b56ac877cb9f088bc33d395b8c1ee8 |
| https://www.drbo.org/chapter/51018.htm | b5dc1b8e6d03c9c2a80104a7aa1e0e5f003fb9464cd11840b1caa3b70453d02e |
| https://www.drbo.org/chapter/51019.htm | f29c09eab51b8d4a6c4f8f78d09a8eda7a150734c9b0e2b1afc4cd0c833cc709 |
| https://www.drbo.org/chapter/51020.htm | 93a0b7121377fbeee3bf1f24fe4574c428c3be9c6dc32b155a90ca52a9ca6750 |
| https://www.drbo.org/chapter/51021.htm | 6208f11d88f3187f39145fa42752d3cfec8024532c4e31d31db34105888b3875 |
| https://www.drbo.org/chapter/51022.htm | 5f91cacdb13d1a2ed2128c87c33d7cea6e6295775f8a2ca72f95830c6b3e70d1 |
| https://www.drbo.org/chapter/51023.htm | da417d8aad89bdb6814607e07a1676b55bab8001acd0612bb0b69fb3fc2c6397 |
| https://www.drbo.org/chapter/51024.htm | 7a06b2e8d8106e5deddb0fa735daae30e50630eda8b8edb588d7ef46317739bd |
| https://www.drbo.org/chapter/51025.htm | c1441b2b2ecdbd282fba30dbab445888328a75db5ec849fa6c6f639afc417851 |
| https://www.drbo.org/chapter/51026.htm | d38680f00d44f3996ff9544a94120e280fbf8e344ea94f93baa6694a62cbf77c |
| https://www.drbo.org/chapter/51027.htm | d190f5852feb709d0860e161415212fdc101bedc98d2d2cb44faafdb1b9757f6 |
| https://www.drbo.org/chapter/51028.htm | 781ece3cd03d110c570addab8c800690b37df09b7ab5b2f48e4e346cda277295 |
| https://www.drbo.org/chapter/52001.htm | a0668a91491d5747e5943180788a5936bf35a145a297efa7e2bfb14ad1dbbbcf |
| https://www.drbo.org/chapter/52002.htm | 551229116fc91b0b2f1aae88b913cade1f771b9e1e5ca6dee773af4f7caa968d |
| https://www.drbo.org/chapter/52003.htm | bcd06e9931ce1dfb329313624eae1b15646c962e34af19f96e92f405acf83f42 |
| https://www.drbo.org/chapter/52004.htm | dc08be59a9dcc1ae0393669f1c9f1a3df3d3e1140f54c75fcd1522be609d3c97 |
| https://www.drbo.org/chapter/52005.htm | 4d09e617dd2f9baf7ea72608e08b9d9524f3981e97504471a9aa0c8b40569cae |
| https://www.drbo.org/chapter/52006.htm | 2f9005fa7b0c0498f51904482a94d94309b426e604908512922fb60a1dc30345 |
| https://www.drbo.org/chapter/52007.htm | 954df90d522c81be9be5c18072bd7b244c474dc60501a63cef28a29ca9e8cc25 |
| https://www.drbo.org/chapter/52008.htm | 53379cbb0535042536810667ac19b6f71e8ef721eb0db8636a843d1f24fcbc67 |
| https://www.drbo.org/chapter/52009.htm | 06ebb3fdb8d56d2f7a9594ba9c828f23b2918c547219b6286bec08bea8f3086a |
| https://www.drbo.org/chapter/52010.htm | 2a71dbcad640029f81f7b8de72ef83133eb7762a44106dc48c6fe8a8a171adff |
| https://www.drbo.org/chapter/52011.htm | 7a34a06b2cb01548f09dc8a4cc76616003c43d858abb3babca8b58a499671cf2 |
| https://www.drbo.org/chapter/52012.htm | fe62cf088cbf942a0c3b8bd458888f3662aa4e71cd829c10c5bc0f784ab01428 |
| https://www.drbo.org/chapter/52013.htm | f7a930010e1a7e13e4aba965df03bb7833b33ce565f8997caf0b409936415ef6 |
| https://www.drbo.org/chapter/52014.htm | ee5254fdb85e9b196cd44b431d23196e21b5745d50a790171e0ce73ba3bb2daf |
| https://www.drbo.org/chapter/52015.htm | bc2ddccbf839a5bbbbdc33fa0a3c9f0d0e3d2183282214c509c2cb35d4c11b29 |
| https://www.drbo.org/chapter/52016.htm | 121d6c0f40d25752f6a8cd539717289c3d3167fe9998d74171179926e589e2c7 |
| https://www.drbo.org/chapter/53001.htm | 897abd5c39efd79a5b6b40f5969a72a77329632550ad9734c36830576e1ddcd9 |
| https://www.drbo.org/chapter/53002.htm | 5996c9fbd4b449ce7e71d8412af90db993b170d3ca933827b8880301482108ca |
| https://www.drbo.org/chapter/53003.htm | b6dcd60c4e3d8e09d2cde274f94e9eef0cddac6f66f20c00a899afd0f422dee1 |
| https://www.drbo.org/chapter/53004.htm | c1986bfbe8c59d7cb6f3834234bc8427ed54812415204517cc2906adbca03552 |
| https://www.drbo.org/chapter/53005.htm | f6aff58f7651d738a7c940c655e99e94668488f7703cdb3869700d23a77539e3 |
| https://www.drbo.org/chapter/53006.htm | b79eb3602c94e4e8e41ebd06fc6a37be678e74909571dc1cd27c91ca33320a4b |
| https://www.drbo.org/chapter/53007.htm | 1c0d7c5531e038ac8686b60e1b98154e5853336786495757622edbe91b2ec01c |
| https://www.drbo.org/chapter/53008.htm | 1a3fa51fe77b3a3ca3468bb124da3f259703a983e94c52f2b0180325ca5ca282 |
| https://www.drbo.org/chapter/53009.htm | 73f66c7045a311eb2465d45891664e2a55eda27e25a4ea0dba156881f93eab9c |
| https://www.drbo.org/chapter/53010.htm | 8a90a1de144242669a6fbf97f9f358c96d09ec959d30d11abd57461363ab95c7 |
| https://www.drbo.org/chapter/53011.htm | a516a2259a50349c63d68cf0b85a11eddc36767bec237838a7fea4ef47eb33cb |
| https://www.drbo.org/chapter/53012.htm | caff040a1fb3ee62404738aab8f4e3f6c603a64945d9396f292c5e2cd2ad4495 |
| https://www.drbo.org/chapter/53013.htm | a966efa7863a3e12c7de005d591bb352f8507f282d25f31385519c7058e6fa21 |
| https://www.drbo.org/chapter/53014.htm | 8578453ed37c00652ec6086fab020d70f7e34901e3d17320bc3295ca7643ccd5 |
| https://www.drbo.org/chapter/53015.htm | 4c9d35320c703c23ba1b00feb297ae9a43de497541e65ff9c0ae4323df9ef918 |
| https://www.drbo.org/chapter/53016.htm | 69326c9c938604b012865a81e769351e2677d1fdc90a01e2da2bee59ea9a4256 |
| https://www.drbo.org/chapter/54001.htm | 131d78538cf175eb210c7b5d5dbf3777e12e1b89510390920a4046c0ab893b69 |
| https://www.drbo.org/chapter/54002.htm | 059a319cf14c755c26feed4fa7b0da1c754f007a666837d8c0c2b7f82036e072 |
| https://www.drbo.org/chapter/54003.htm | e9075bb2724ad42946bc5a7183104621846da87bbc767e74f57be094ef738d80 |
| https://www.drbo.org/chapter/54004.htm | 328758d94474e125a8b64b1c76926efee5264b01218404f08f4bc1f4ae72aab3 |
| https://www.drbo.org/chapter/54005.htm | 799101063b17fbc833da8e2e0a533c820cbad633637d10a34cb72f9ffbb0647f |
| https://www.drbo.org/chapter/54006.htm | 97b8af9354b5405f1fcdd60209df8f81c466db07a7c308099289b465e259fe8f |
| https://www.drbo.org/chapter/54007.htm | 2a917e2c8596d571b64a7cde087bde65ebcb082bf0a724c08ae196841c18ec1c |
| https://www.drbo.org/chapter/54008.htm | 90abfad07e003257b5a337272b022def17822fdc55468387827b84348a6041c3 |
| https://www.drbo.org/chapter/54009.htm | ffff0d1fc8eb219515ef99f9846187eb0f264f7e4101c705fdadb5048b945083 |
| https://www.drbo.org/chapter/54010.htm | 7e244d1b75e8c55bf1de2d22c5094f9cbdd853fb6966d0e2bfd79e576359518c |
| https://www.drbo.org/chapter/54011.htm | 038670d0d4f7af53769682d699c15a0b74929574c2217553464f371bd021fcc9 |
| https://www.drbo.org/chapter/54012.htm | cebafe84d35d7b9b05d3841d22491a907dfcda2f004dfa9d1ec081b78234d135 |
| https://www.drbo.org/chapter/54013.htm | 3d22a229649c166fd8def265b71b4f7a9d6662c73c5b94e7d7f7500fea10d477 |
| https://www.drbo.org/chapter/55001.htm | 311a05d575a777a332fc00711e38e3e9b29647ac4f58c983b8697107b97e0044 |
| https://www.drbo.org/chapter/55002.htm | 32ed721eceb53fa789e171576c5b79c36542e9ab9f4a95074a58d0725dc810fb |
| https://www.drbo.org/chapter/55003.htm | 31c6a7758f90e75d31e3463b440bea95c6e3e8b5617f9b403753af1dfdc69313 |
| https://www.drbo.org/chapter/55004.htm | 55ff213c5d0ab71121f713d870a3ad2f2bd2629aa53613f85f147cc6a404fce7 |
| https://www.drbo.org/chapter/55005.htm | c957736a704c120bc06a47b75f6d76aa10dabf3ef21e345544df48f70fc277dc |
| https://www.drbo.org/chapter/55006.htm | 95e4a1e50edaeef6ec5ec9b89a598c49fb024c9272185c117d116ff9626b563c |
| https://www.drbo.org/chapter/56001.htm | 43c65d1700714a2b9f468faa9c9dc2692c95a22a02653ecd381fdb17c200ad14 |
| https://www.drbo.org/chapter/56002.htm | 8b6ece2f17df042116a69d08f33f448199bb9b039271d3115ba4d1fe1708c8b0 |
| https://www.drbo.org/chapter/56003.htm | 108231feb4fff8d88caaa2863d0a4080ae8ae6faaf50405df53129602ff36bf8 |
| https://www.drbo.org/chapter/56004.htm | 1d0c040cf55bf3da3fa96d27b4e6bff5dc773c305bdd2fee550323164554638f |
| https://www.drbo.org/chapter/56005.htm | cd3e08f503ef943b696577a440fdcf203d0e8a070018101551a5193d1154c6df |
| https://www.drbo.org/chapter/56006.htm | 8605648b125b7e691a4e5cb896a4c4a069c67adb9ede2f2a97388580c2301046 |
| https://www.drbo.org/chapter/57001.htm | 5f2b8eeaf111bce3a43fa954b7c278ffa9f5ab2eb42810a0c46d54a73e25995f |
| https://www.drbo.org/chapter/57002.htm | ed05aafab0450c3f0b6c24ad7608b5fb8d05d986fb6df6f7cd4cd0b579fba5bf |
| https://www.drbo.org/chapter/57003.htm | 55f6ac35725b1356fd48c3292f62d95191aee527678ab8a7a8486404db97abf8 |
| https://www.drbo.org/chapter/57004.htm | 8e6145e75b08bfac4b10813446c096a4ad01fa7055517456feb93f6f4d2d3f84 |
| https://www.drbo.org/chapter/58001.htm | 47d1c05252b3a3fc8e0135bec9c3fc122890ce9aeb40a4dd73e19407fb07cd6f |
| https://www.drbo.org/chapter/58002.htm | da6dcad6e337fdc887cb80cffe9e8c388ee9c26f5887af310cf26d60d37dfd23 |
| https://www.drbo.org/chapter/58003.htm | 877a514aa82a67c88948a7da3fb403d9ff006e713eb6c8bc1d38a792aebd9cd8 |
| https://www.drbo.org/chapter/58004.htm | 86c09bdecc38c67019a926b807abfd8bfc65da44b9fdc2c35cad0cf55fb34a9c |
| https://www.drbo.org/chapter/59001.htm | 867edc57c070bf06ecba75e0b3a383da73c7bfe037212f00fb97d4a3726c47ec |
| https://www.drbo.org/chapter/59002.htm | 08a7bce3b223184418e21446248e5c7b6c3814b4230c3ec5b0b976edbbeb0d87 |
| https://www.drbo.org/chapter/59003.htm | 6cfeed5a1deb0582cfbe98bffd48e6a6247a4bbf0c843a69fc29a861874a3ef1 |
| https://www.drbo.org/chapter/59004.htm | 2232702be781587159218c3760251eae648835805dcbf84c31ac2ee1bebc4078 |
| https://www.drbo.org/chapter/59005.htm | a44ff2f5a4ad30199345bbd88fff8277a4a65f1fb3efc980161c48a807c50421 |
| https://www.drbo.org/chapter/60001.htm | f6494173ecae777d67498a3b6cf07940577a4e9e27b7c8a4c398b3f02504e809 |
| https://www.drbo.org/chapter/60002.htm | 8c238c65b616822f71dde8efabaf6efb58f6265f9863957fcba447bf408281af |
| https://www.drbo.org/chapter/60003.htm | 72099b3639109b31c39e365ddd502108b907dc3497b9021320e025a3d739d3c3 |
| https://www.drbo.org/chapter/61001.htm | a5082969bd3152d5ba28b74bd64a034b5b1f309a8bfd79999fed2ba7671a3bf0 |
| https://www.drbo.org/chapter/61002.htm | 8d74305968be8f824cfbdd5d1840605828eb0ab893db3ccd51b6c173501194d3 |
| https://www.drbo.org/chapter/61003.htm | 5bf7984aff10343792cad95edc2eb2b4d43c09175604d7a4d1f4a924df00ebbc |
| https://www.drbo.org/chapter/61004.htm | af3e828e46f3c68401beca5bdb908fdb66578fd4cfcdd395af29c02fb5ccfaf0 |
| https://www.drbo.org/chapter/61005.htm | 0b7c2f361deda228fef14dcb64eed3c1ab8a5e33799015a85bdde1987e258b49 |
| https://www.drbo.org/chapter/61006.htm | e47e8ee057bbc35a1130752f1e6024b80829e44be36128480af4238dd2ffe9bb |
| https://www.drbo.org/chapter/62001.htm | bad80cd001242a445a073ca2a179ade6ad7d3dadcf0487ac485e54cbc24220ac |
| https://www.drbo.org/chapter/62002.htm | 2a43fc8524a12d7f13699a9843f92a3de0ec849333f3c7ffbc289708aea3d935 |
| https://www.drbo.org/chapter/62003.htm | 7b462bf8a4f6c6819fb0aff960e240c4b5b4a0436d0627a3ef7e6bf0dd21755b |
| https://www.drbo.org/chapter/62004.htm | 6dd2ef996995a45db7886a0ddb7ca02f3c609c6f9323b24d7fba2c3b4adc4f91 |
| https://www.drbo.org/chapter/63001.htm | 8c02ca86efe0d2196f93b14105398eff13a1801054302fef90c2aff2cb3841f4 |
| https://www.drbo.org/chapter/63002.htm | 8715ea86b71fc75983d4adc0d7d212436368a3999b4bc5ef40acf4cdd123900b |
| https://www.drbo.org/chapter/63003.htm | 2dc0879499d3a2ad2fc7a87aa1614dbb74a7e6dd998e104b002e4c23dcc921c3 |
| https://www.drbo.org/chapter/64001.htm | a10e7dcda25e8eee6b56c2322b1cdd89df67697f865d34c15cfab220f9061a87 |
| https://www.drbo.org/chapter/65001.htm | d1eddf47260bb8e20364411ec75f1ee2c312b32a3dfa3148893904bc5e635918 |
| https://www.drbo.org/chapter/65002.htm | d8282a342fbb30b4045e6f5fd3037caeee07d78713e285f6587cc98a7d55a324 |
| https://www.drbo.org/chapter/65003.htm | 92a77fe0e51484bfe592bcd695bd37ba06f894f4d11d83a4b440cea4706e9665 |
| https://www.drbo.org/chapter/65004.htm | cfe2ad4cc54e20c5be7c822b87426fa7afb72e17069d8c6f4f3afb003d99d078 |
| https://www.drbo.org/chapter/65005.htm | 660dfce7e2cf6cf2491a20699c4303c55d6e5dee71d437d3f8a3d37dc5512bc0 |
| https://www.drbo.org/chapter/65006.htm | fdae70a0193773b6db6dad15ffe6c4068e11a65956f8a23ae832f5a61b82aca4 |
| https://www.drbo.org/chapter/65007.htm | 033f0aa41ccf981cda0654fad2d7ed914ec6fd93ee96c8dedd3366f223f7f4bd |
| https://www.drbo.org/chapter/65008.htm | 696d56d7d3b1ac08de542d7ee6dec679697e712da2084e5c1a2e198afb3f95c6 |
| https://www.drbo.org/chapter/65009.htm | a9fb69d24aa9a752440c89d7beadd59884649a6ea3308bdb6fe7bab24079ea7a |
| https://www.drbo.org/chapter/65010.htm | 7c476c27a0dadfad240e3183978ad0d6464fd711fa1414527c10ca150dfe171e |
| https://www.drbo.org/chapter/65011.htm | 5b17942aee0a3258a7e04ed4d585ddf57b1559ee30af74faa7e59d1a69d48f74 |
| https://www.drbo.org/chapter/65012.htm | b245009658458b9b51e7805f5a978630fcf95ecae38ef9068efa15c37f51ed9f |
| https://www.drbo.org/chapter/65013.htm | 008d92ff2a0750f8a73e4aa14c9dcd2ed59df7aa8b409b4cd20290580c66dbea |
| https://www.drbo.org/chapter/66001.htm | 1b6212db042f07c7cc5aef61daa328be417c3cbc959f5e5d772a433118e0460c |
| https://www.drbo.org/chapter/66002.htm | 42ac7e5bf3108a511b1363c4a615765eecf8b71c972f04e751e203e29112d5c1 |
| https://www.drbo.org/chapter/66003.htm | ac7e8b61c32c5cd77f192ea958028d00ee8565c35230fdb9483a8a17e12df8d9 |
| https://www.drbo.org/chapter/66004.htm | a6f6f0a5fcf3d13f7193fa6d19c8ef57b7b51b84159bffa8b591ad5706e5c684 |
| https://www.drbo.org/chapter/66005.htm | f7de970450533e3c195404a05e2c8d891e15c2afbdfa4fda3015830d4ec294a0 |
| https://www.drbo.org/chapter/67001.htm | df072e0ce41ebce02629e7d7ad9fa0961d02e66e7e3505aa279bcecee62204f3 |
| https://www.drbo.org/chapter/67002.htm | a443df50bdf1d7f24a34dffbf7392274b7b6b655731ae6928f5971e189ea1af0 |
| https://www.drbo.org/chapter/67003.htm | a95ff7ad39f57344022fa56a65ffdfedc33b2f81b1d65e474a3d01348f0bb46a |
| https://www.drbo.org/chapter/67004.htm | c091ac602dab8af8abdfba5f47889a2e4840d203242b0102813ada32487cdbbe |
| https://www.drbo.org/chapter/67005.htm | e0799db5532732510922786a631c2aab15f346cb51faf3fe7b24e11dfeba6049 |
| https://www.drbo.org/chapter/68001.htm | 610cd07f202aab82a750d5f790d0d295aa64a138a01b86675538e573c6d5b4c8 |
| https://www.drbo.org/chapter/68002.htm | 7411de5f171b07335453d73e08881ac2e37f616c43b4a9e879ee882b6ad15770 |
| https://www.drbo.org/chapter/68003.htm | d51da501625cd804a4c1cfd4c376f94ebaa964a9f6c2f0819e97a352e6c7dd32 |
| https://www.drbo.org/chapter/69001.htm | a9dba26f63cef8429475db6959d7a8d3a833e6d74ddce5a78b7d68806570c412 |
| https://www.drbo.org/chapter/69002.htm | c60a11995530d9a0a40496c8d1f65a232518ba40e8af6557126221b61923239e |
| https://www.drbo.org/chapter/69003.htm | 75a1c0da4a9e64925997cb49aad9f858766fa8c8a721287a66e636ddffc039c7 |
| https://www.drbo.org/chapter/69004.htm | 1ba360c139cbf84a5b24615214360f8d7875ad396456bfcac3fd2c9035395ed7 |
| https://www.drbo.org/chapter/69005.htm | e879b3d367ec8a047be926e523ba09f4e6cab340709c332ac011ad96e5e0ed19 |
| https://www.drbo.org/chapter/70001.htm | d2715eb6df4911f5f8983ee742e94d2e580320ae591ddf9048843515d62f35b9 |
| https://www.drbo.org/chapter/71001.htm | 30061fbd7fee67935d92784c86989e5f16b4874fa9def6b70d898a0c40adad86 |
| https://www.drbo.org/chapter/72001.htm | 0802f1389c0e5512823315f2405d6e1f613b2356eef0652fda9dc195daf5369e |
| https://www.drbo.org/chapter/73001.htm | 3a8e80f5897c0eaf5b40b476e1d4aa86d20636b0877c7525a0d05fbeb06f90bd |
| https://www.drbo.org/chapter/73002.htm | 595832690315850482b35b93514e3e723b2a19b4cd6472275010ddfee4242cd0 |
| https://www.drbo.org/chapter/73003.htm | 532988fa5f360a37dbc53695392c385f0a739035d97a5a4fe7e479edd222d20d |
| https://www.drbo.org/chapter/73004.htm | 2b7262ae11dc49ec90c7e98ca55bf27efe5fdb88f3530c343e94125d72fb9794 |
| https://www.drbo.org/chapter/73005.htm | d94bff6c7f5d7fd76842d4b707bff1eee8fee878db48070bc479668274246f0b |
| https://www.drbo.org/chapter/73006.htm | c25cfb35872dd51bbd05ca4cdf2c1c220d7ab0141cc10898dea5bdc37993e698 |
| https://www.drbo.org/chapter/73007.htm | 2bc754c7b5164f5ccf67d91554244c52021ad861b48880e33d056bd11eead337 |
| https://www.drbo.org/chapter/73008.htm | e791def5705cc52bd670e792aee9207f2500d4bf76b3bb805e2fcbd291a59dab |
| https://www.drbo.org/chapter/73009.htm | 513acb0848ededfd57b12c0f89529d07682c7ec7b410739b003ef4b68e68dac3 |
| https://www.drbo.org/chapter/73010.htm | f05518c1c03fdf76e0082dc0403bf17bf12368cdafa199feb8e2a227a0cd259d |
| https://www.drbo.org/chapter/73011.htm | d3ea2d1f75736cb77ea69788882e8ec43932fb4a3f997e62bcf60d54ee34c95b |
| https://www.drbo.org/chapter/73012.htm | b7cc02cbb4cc6a4187d9bb0a946bebdbe76a1a1fff5661bfc314fc99a94d65b0 |
| https://www.drbo.org/chapter/73013.htm | e06d83dc326679a3d01831c6274ad6ce81d3a4d63ceb11b0deff3acd9dfd5079 |
| https://www.drbo.org/chapter/73014.htm | dbb64d5ec2edadf3c82d8870f51e9823e66b9c48a11c3fc3679caf50c61ae816 |
| https://www.drbo.org/chapter/73015.htm | 4ef35537bedee45b73edade1cc68d92328d1a1c4e90e8fc4d4f6d86aa988cd37 |
| https://www.drbo.org/chapter/73016.htm | 3caf5c3d9cfb07b3caa0760b469f57bdfd2239f671181b2c2a56f7907a8548f4 |
| https://www.drbo.org/chapter/73017.htm | 0d959717cde5f121fa7aa58583e890ea4cc49a75f1021ba14b7d0b7a9216ab6b |
| https://www.drbo.org/chapter/73018.htm | 50368e0c29d2effe2e6d19fca059665ca9e877c7284d90c8a1f548803582027b |
| https://www.drbo.org/chapter/73019.htm | aa683d356a01fe5aef31ffd99cbe322f80b964e9b3556b4e4a60eb6c9b9bb839 |
| https://www.drbo.org/chapter/73020.htm | a261ee2356d95ff1fa87d744c49ee2ab7332497d8adddf12b3422c9a0f8db082 |
| https://www.drbo.org/chapter/73021.htm | c4b5a9bb273a0c9f3d36cc5ab428106fae847b20b0b9df0d7f00e50920fa8353 |
| https://www.drbo.org/chapter/73022.htm | 06206554c782cf8c12da79c90f4c052d60a4d0e5ac3c5c9156b0e3e22f23d20b |

### Douay OCR fixes, Hebrews through Jude

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 1.5 | to day | today | 1 |
| 3.7 | To day | Today | 1 |
| 3.13 | to day | today | 1 |
| 3.15 | To day | Today | 1 |
| 4.7 | To day | Today | 2 |
| 9.15 | trangressions | transgressions | 1 |
| 11.38 | in caved of | in caves of | 1 |
| 13.8 | to day | today | 1 |
| 2.8 | fulfil | fulfill | 1 |
| 4.13 | To day or to morrow | Today or tomorrow | 1 |
| 5.4 | Lord of sabaoth. | Lord of Sabaoth. | 1 |
| 4.2 | in the flesh , | in the flesh, | 1 |
| 3.4 | commmitteth | committeth | 1 |
| 3.8 | commmitteth | committeth | 1 |
| 3.9 | commmitteth | committeth | 1 |
| 1.20 | upon you most holy | upon your most holy | 1 |

### Douay OCR fixes, Revelation

| Verse | eng-dra | drbo.org | Count |
|-------|---------|----------|-------|
| 3.16 | neither cold, not hot | neither cold, nor hot | 1 |
| 12.3 | on his head seven diadems | on his heads seven diadems | 1 |
| 13.8 | all the dwell upon | all that dwell upon | 1 |
| 17.2 | with the whine of her | with the wine of her | 1 |
| 22.1 | And he showed me | And he shewed me | 1 |
