#!/usr/bin/env python3
"""Build the offline Genesis, Exodus, Leviticus and Numbers packs for Latin Learner POC.

Sources (see docs/SOURCES.md):
  - Clementine Vulgate USFX (seven1m/open-bibles)
  - Douay–Rheims Challoner (eng-dra zefania, open-bibles)
  - Whitaker's WORDS DICTLINE.GEN (permissive)
  - Curated Biblical Latin overrides (homograph / false-stem fixes)

Phonetics: documented ecclesiastical (Italianate) scheme — not classical.
  Scriba must accuracy-gate before promote.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import scriba_v0119
import genesis_recheck
import user_notes

ROOT = Path(__file__).resolve().parents[2]
VENDOR = ROOT / "vendor"
ASSETS_REL = Path("app") / "src" / "main" / "assets" / "data"
TEST_RES_REL = Path("app") / "src" / "test" / "resources" / "data"
REPORTS_REL = Path("reports")
HASH_SEED = "0"
DEFAULT_SOURCE_DATE_EPOCH = 1796644800

VULGATE = VENDOR / "open-bibles" / "lat-clementine-genesis.usfx.xml"
DOUAY = VENDOR / "open-bibles" / "eng-dra-genesis.zefania.xml"
VULGATE_EXODUS = VENDOR / "open-bibles" / "lat-clementine-exodus.usfx.xml"
DOUAY_EXODUS = VENDOR / "open-bibles" / "eng-dra-exodus.zefania.xml"
VULGATE_LEVITICUS = VENDOR / "open-bibles" / "lat-clementine-leviticus.usfx.xml"
DOUAY_LEVITICUS = VENDOR / "open-bibles" / "eng-dra-leviticus.zefania.xml"
VULGATE_NUMBERS = VENDOR / "open-bibles" / "lat-clementine-numbers.usfx.xml"
DOUAY_NUMBERS = VENDOR / "open-bibles" / "eng-dra-numbers.zefania.xml"
VULGATE_DEUTERONOMY = VENDOR / "open-bibles" / "lat-clementine-deuteronomy.usfx.xml"
DOUAY_DEUTERONOMY = VENDOR / "open-bibles" / "eng-dra-deuteronomy.zefania.xml"
VULGATE_JOSHUA = VENDOR / "open-bibles" / "lat-clementine-joshua.usfx.xml"
DOUAY_JOSHUA = VENDOR / "open-bibles" / "eng-dra-joshua.zefania.xml"
VULGATE_JUDGES = VENDOR / "open-bibles" / "lat-clementine-judges.usfx.xml"
DOUAY_JUDGES = VENDOR / "open-bibles" / "eng-dra-judges.zefania.xml"
VULGATE_RUTH = VENDOR / "open-bibles" / "lat-clementine-ruth.usfx.xml"
DOUAY_RUTH = VENDOR / "open-bibles" / "eng-dra-ruth.zefania.xml"
VULGATE_SECOND_KINGS = VENDOR / "open-bibles" / "lat-clementine-2kings.usfx.xml"
DOUAY_SECOND_KINGS = VENDOR / "open-bibles" / "eng-dra-2kings.zefania.xml"
VULGATE_FIRST_KINGS = VENDOR / "open-bibles" / "lat-clementine-1kings.usfx.xml"
DOUAY_FIRST_KINGS = VENDOR / "open-bibles" / "eng-dra-1kings.zefania.xml"
VULGATE_THIRD_KINGS = VENDOR / "open-bibles" / "lat-clementine-3kings.usfx.xml"
DOUAY_THIRD_KINGS = VENDOR / "open-bibles" / "eng-dra-3kings.zefania.xml"
VULGATE_FOURTH_KINGS = VENDOR / "open-bibles" / "lat-clementine-4kings.usfx.xml"
DOUAY_FOURTH_KINGS = VENDOR / "open-bibles" / "eng-dra-4kings.zefania.xml"
VULGATE_FIRST_PAR = VENDOR / "open-bibles" / "lat-clementine-1paralipomenon.usfx.xml"
DOUAY_FIRST_PAR = VENDOR / "open-bibles" / "eng-dra-1paralipomenon.zefania.xml"
VULGATE_SECOND_PAR = VENDOR / "open-bibles" / "lat-clementine-2paralipomenon.usfx.xml"
DOUAY_SECOND_PAR = VENDOR / "open-bibles" / "eng-dra-2paralipomenon.zefania.xml"
VULGATE_FIRST_ESDRAS = VENDOR / "open-bibles" / "lat-clementine-1esdras.usfx.xml"
DOUAY_FIRST_ESDRAS = VENDOR / "open-bibles" / "eng-dra-1esdras.zefania.xml"
VULGATE_SECOND_ESDRAS = VENDOR / "open-bibles" / "lat-clementine-2esdras.usfx.xml"
DOUAY_SECOND_ESDRAS = VENDOR / "open-bibles" / "eng-dra-2esdras.zefania.xml"
VULGATE_TOBIT = VENDOR / "open-bibles" / "lat-clementine-tobit.usfx.xml"
DOUAY_TOBIT = VENDOR / "open-bibles" / "eng-dra-tobit.zefania.xml"
VULGATE_JUDITH = VENDOR / "open-bibles" / "lat-clementine-judith.usfx.xml"
DOUAY_JUDITH = VENDOR / "open-bibles" / "eng-dra-judith.zefania.xml"
VULGATE_ESTHER = VENDOR / "open-bibles" / "lat-clementine-esther.usfx.xml"
VULGATE_JOB = VENDOR / "open-bibles" / "lat-clementine-job.usfx.xml"
VULGATE_PSALMS = VENDOR / "open-bibles" / "lat-clementine-psalms.usfx.xml"
VULGATE_PROVERBS = VENDOR / "open-bibles" / "lat-clementine-proverbs.usfx.xml"
VULGATE_ECCLESIASTES = VENDOR / "open-bibles" / "lat-clementine-ecclesiastes.usfx.xml"
VULGATE_CANTICLE = VENDOR / "open-bibles" / "lat-clementine-canticle.usfx.xml"
VULGATE_WISDOM = VENDOR / "open-bibles" / "lat-clementine-wisdom.usfx.xml"
VULGATE_SIRACH = VENDOR / "open-bibles" / "lat-clementine-sirach.usfx.xml"
VULGATE_ISAIAH = VENDOR / "open-bibles" / "lat-clementine-isaiah.usfx.xml"
VULGATE_JEREMIAH = VENDOR / "open-bibles" / "lat-clementine-jeremiah.usfx.xml"
VULGATE_LAMENTATIONS = VENDOR / "open-bibles" / "lat-clementine-lamentations.usfx.xml"
VULGATE_BARUCH = VENDOR / "open-bibles" / "lat-clementine-baruch.usfx.xml"
VULGATE_EZEKIEL = VENDOR / "open-bibles" / "lat-clementine-ezekiel.usfx.xml"
VULGATE_DANIEL = VENDOR / "open-bibles" / "lat-clementine-daniel.usfx.xml"
VULGATE_HOSEA = VENDOR / "open-bibles" / "lat-clementine-hosea.usfx.xml"
VULGATE_JOEL = VENDOR / "open-bibles" / "lat-clementine-joel.usfx.xml"
VULGATE_AMOS = VENDOR / "open-bibles" / "lat-clementine-amos.usfx.xml"
VULGATE_OBADIAH = VENDOR / "open-bibles" / "lat-clementine-obadiah.usfx.xml"
VULGATE_JONAH = VENDOR / "open-bibles" / "lat-clementine-jonah.usfx.xml"
VULGATE_MICAH = VENDOR / "open-bibles" / "lat-clementine-micah.usfx.xml"
VULGATE_NAHUM = VENDOR / "open-bibles" / "lat-clementine-nahum.usfx.xml"
VULGATE_HABAKKUK = VENDOR / "open-bibles" / "lat-clementine-habakkuk.usfx.xml"
VULGATE_ZEPHANIAH = VENDOR / "open-bibles" / "lat-clementine-zephaniah.usfx.xml"
VULGATE_HAGGAI = VENDOR / "open-bibles" / "lat-clementine-haggai.usfx.xml"
VULGATE_ZECHARIAH = VENDOR / "open-bibles" / "lat-clementine-zechariah.usfx.xml"
VULGATE_MALACHI = VENDOR / "open-bibles" / "lat-clementine-malachi.usfx.xml"
VULGATE_FIRST_MACC = VENDOR / "open-bibles" / "lat-clementine-1maccabees.usfx.xml"
VULGATE_SECOND_MACC = VENDOR / "open-bibles" / "lat-clementine-2maccabees.usfx.xml"
VULGATE_MATTHEW = VENDOR / "open-bibles" / "lat-clementine-matthew.usfx.xml"
VULGATE_MARK = VENDOR / "open-bibles" / "lat-clementine-mark.usfx.xml"
VULGATE_LUKE = VENDOR / "open-bibles" / "lat-clementine-luke.usfx.xml"
VULGATE_JOHN = VENDOR / "open-bibles" / "lat-clementine-john.usfx.xml"
VULGATE_ACTS = VENDOR / "open-bibles" / "lat-clementine-acts.usfx.xml"
VULGATE_ROMANS = VENDOR / "open-bibles" / "lat-clementine-romans.usfx.xml"
VULGATE_FIRST_COR = VENDOR / "open-bibles" / "lat-clementine-1corinthians.usfx.xml"
VULGATE_SECOND_COR = VENDOR / "open-bibles" / "lat-clementine-2corinthians.usfx.xml"
VULGATE_GALATIANS = VENDOR / "open-bibles" / "lat-clementine-galatians.usfx.xml"
VULGATE_EPHESIANS = VENDOR / "open-bibles" / "lat-clementine-ephesians.usfx.xml"
VULGATE_PHILIPPIANS = VENDOR / "open-bibles" / "lat-clementine-philippians.usfx.xml"
VULGATE_COLOSSIANS = VENDOR / "open-bibles" / "lat-clementine-colossians.usfx.xml"
VULGATE_FIRST_THESS = VENDOR / "open-bibles" / "lat-clementine-1thessalonians.usfx.xml"
VULGATE_SECOND_THESS = VENDOR / "open-bibles" / "lat-clementine-2thessalonians.usfx.xml"
VULGATE_FIRST_TIM = VENDOR / "open-bibles" / "lat-clementine-1timothy.usfx.xml"
VULGATE_SECOND_TIM = VENDOR / "open-bibles" / "lat-clementine-2timothy.usfx.xml"
VULGATE_TITUS = VENDOR / "open-bibles" / "lat-clementine-titus.usfx.xml"
VULGATE_PHILEMON = VENDOR / "open-bibles" / "lat-clementine-philemon.usfx.xml"
VULGATE_HEBREWS = VENDOR / "open-bibles" / "lat-clementine-hebrews.usfx.xml"
VULGATE_JAMES = VENDOR / "open-bibles" / "lat-clementine-james.usfx.xml"
VULGATE_FIRST_PET = VENDOR / "open-bibles" / "lat-clementine-1peter.usfx.xml"
VULGATE_SECOND_PET = VENDOR / "open-bibles" / "lat-clementine-2peter.usfx.xml"
VULGATE_FIRST_JOHN = VENDOR / "open-bibles" / "lat-clementine-1john.usfx.xml"
VULGATE_SECOND_JOHN = VENDOR / "open-bibles" / "lat-clementine-2john.usfx.xml"
VULGATE_THIRD_JOHN = VENDOR / "open-bibles" / "lat-clementine-3john.usfx.xml"
VULGATE_JUDE = VENDOR / "open-bibles" / "lat-clementine-jude.usfx.xml"
VULGATE_REVELATION = VENDOR / "open-bibles" / "lat-clementine-revelation.usfx.xml"
DOUAY_ESTHER = VENDOR / "open-bibles" / "eng-dra-esther.zefania.xml"
DOUAY_JOB = VENDOR / "open-bibles" / "eng-dra-job.zefania.xml"
DOUAY_PSALMS = VENDOR / "open-bibles" / "eng-dra-psalms.zefania.xml"
DOUAY_PROVERBS = VENDOR / "open-bibles" / "eng-dra-proverbs.zefania.xml"
DOUAY_ECCLESIASTES = VENDOR / "open-bibles" / "eng-dra-ecclesiastes.zefania.xml"
DOUAY_CANTICLE = VENDOR / "open-bibles" / "eng-dra-canticle.zefania.xml"
DOUAY_WISDOM = VENDOR / "open-bibles" / "eng-dra-wisdom.zefania.xml"
DOUAY_ISAIAH = VENDOR / "open-bibles" / "eng-dra-isaiah.zefania.xml"
DOUAY_JEREMIAH = VENDOR / "open-bibles" / "eng-dra-jeremiah.zefania.xml"
DOUAY_LAMENTATIONS = VENDOR / "open-bibles" / "eng-dra-lamentations.zefania.xml"
DOUAY_BARUCH = VENDOR / "open-bibles" / "eng-dra-baruch.zefania.xml"
DOUAY_EZEKIEL = VENDOR / "open-bibles" / "eng-dra-ezekiel.zefania.xml"
DOUAY_DANIEL = VENDOR / "open-bibles" / "eng-dra-daniel.zefania.xml"
DOUAY_HOSEA = VENDOR / "open-bibles" / "eng-dra-hosea.zefania.xml"
DOUAY_JOEL = VENDOR / "open-bibles" / "eng-dra-joel.zefania.xml"
DOUAY_AMOS = VENDOR / "open-bibles" / "eng-dra-amos.zefania.xml"
DOUAY_OBADIAH = VENDOR / "open-bibles" / "eng-dra-obadiah.zefania.xml"
DOUAY_JONAH = VENDOR / "open-bibles" / "eng-dra-jonah.zefania.xml"
DOUAY_MICAH = VENDOR / "open-bibles" / "eng-dra-micah.zefania.xml"
DOUAY_NAHUM = VENDOR / "open-bibles" / "eng-dra-nahum.zefania.xml"
DOUAY_HABAKKUK = VENDOR / "open-bibles" / "eng-dra-habakkuk.zefania.xml"
DOUAY_ZEPHANIAH = VENDOR / "open-bibles" / "eng-dra-zephaniah.zefania.xml"
DOUAY_HAGGAI = VENDOR / "open-bibles" / "eng-dra-haggai.zefania.xml"
DOUAY_ZECHARIAH = VENDOR / "open-bibles" / "eng-dra-zechariah.zefania.xml"
DOUAY_MALACHI = VENDOR / "open-bibles" / "eng-dra-malachi.zefania.xml"
DOUAY_FIRST_MACC = VENDOR / "open-bibles" / "eng-dra-1maccabees.zefania.xml"
DOUAY_SECOND_MACC = VENDOR / "open-bibles" / "eng-dra-2maccabees.zefania.xml"
DOUAY_MATTHEW = VENDOR / "open-bibles" / "eng-dra-matthew.zefania.xml"
DOUAY_MARK = VENDOR / "open-bibles" / "eng-dra-mark.zefania.xml"
DOUAY_LUKE = VENDOR / "open-bibles" / "eng-dra-luke.zefania.xml"
DOUAY_JOHN = VENDOR / "open-bibles" / "eng-dra-john.zefania.xml"
DOUAY_ACTS = VENDOR / "open-bibles" / "eng-dra-acts.zefania.xml"
DOUAY_ROMANS = VENDOR / "open-bibles" / "eng-dra-romans.zefania.xml"
DOUAY_FIRST_COR = VENDOR / "open-bibles" / "eng-dra-1corinthians.zefania.xml"
DOUAY_SECOND_COR = VENDOR / "open-bibles" / "eng-dra-2corinthians.zefania.xml"
DOUAY_GALATIANS = VENDOR / "open-bibles" / "eng-dra-galatians.zefania.xml"
DOUAY_EPHESIANS = VENDOR / "open-bibles" / "eng-dra-ephesians.zefania.xml"
DOUAY_PHILIPPIANS = VENDOR / "open-bibles" / "eng-dra-philippians.zefania.xml"
DOUAY_COLOSSIANS = VENDOR / "open-bibles" / "eng-dra-colossians.zefania.xml"
DOUAY_FIRST_THESS = VENDOR / "open-bibles" / "eng-dra-1thessalonians.zefania.xml"
DOUAY_SECOND_THESS = VENDOR / "open-bibles" / "eng-dra-2thessalonians.zefania.xml"
DOUAY_FIRST_TIM = VENDOR / "open-bibles" / "eng-dra-1timothy.zefania.xml"
DOUAY_SECOND_TIM = VENDOR / "open-bibles" / "eng-dra-2timothy.zefania.xml"
DOUAY_TITUS = VENDOR / "open-bibles" / "eng-dra-titus.zefania.xml"
DOUAY_PHILEMON = VENDOR / "open-bibles" / "eng-dra-philemon.zefania.xml"
DOUAY_HEBREWS = VENDOR / "open-bibles" / "eng-dra-hebrews.zefania.xml"
DOUAY_JAMES = VENDOR / "open-bibles" / "eng-dra-james.zefania.xml"
DOUAY_FIRST_PET = VENDOR / "open-bibles" / "eng-dra-1peter.zefania.xml"
DOUAY_SECOND_PET = VENDOR / "open-bibles" / "eng-dra-2peter.zefania.xml"
DOUAY_FIRST_JOHN = VENDOR / "open-bibles" / "eng-dra-1john.zefania.xml"
DOUAY_SECOND_JOHN = VENDOR / "open-bibles" / "eng-dra-2john.zefania.xml"
DOUAY_THIRD_JOHN = VENDOR / "open-bibles" / "eng-dra-3john.zefania.xml"
DOUAY_JUDE = VENDOR / "open-bibles" / "eng-dra-jude.zefania.xml"
DOUAY_REVELATION = VENDOR / "open-bibles" / "eng-dra-revelation.zefania.xml"
DICTLINE = VENDOR / "whitaker" / "DICTLINE.GEN"
DRBO_DOUAY = VENDOR / "drbo" / "drbo_douay.json"
DRBO_DOUAY_SHA256 = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"

PACK_VERSION = "0.1.73-poc"
BOOK_VERSIONS = {"Gen": "0.1.24-poc", "Exo": "0.1.24-poc", "Lev": "0.1.24-poc", "Num": "0.1.24-poc", "Deut": "0.1.25-poc", "Josh": "0.1.26-poc", "Judg": "0.1.27-poc", "Ruth": "0.1.28-poc", "1Sam": "0.1.29-poc", "2Sam": "0.1.30-poc", "1Kgs": "0.1.31-poc", "2Kgs": "0.1.32-poc", "1Chr": "0.1.33-poc", "2Chr": "0.1.34-poc", "Ezra": "0.1.35-poc", "Neh": "0.1.36-poc", "Tob": "0.1.37-poc", "Jdt": "0.1.38-poc", "Esth": "0.1.39-poc", "Job": "0.1.40-poc", "Ps": "0.1.41-poc", "Prov": "0.1.42-poc", "Eccl": "0.1.43-poc", "Song": "0.1.44-poc", "Wis": "0.1.45-poc", "Sir": "0.1.46-poc", "Isa": "0.1.47-poc", "Jer": "0.1.48-poc", "Lam": "0.1.49-poc", "Bar": "0.1.50-poc", "Ezek": "0.1.51-poc", "Dan": "0.1.52-poc", "Hos": "0.1.53-poc", "Joel": "0.1.54-poc", "Amos": "0.1.55-poc", "Obad": "0.1.56-poc", "Jonah": "0.1.57-poc", "Mic": "0.1.58-poc", "Nah": "0.1.59-poc", "Hab": "0.1.60-poc", "Zeph": "0.1.61-poc", "Hag": "0.1.62-poc", "Zech": "0.1.63-poc", "Mal": "0.1.64-poc", "1Macc": "0.1.65-poc", "2Macc": "0.1.66-poc", "Matt": "0.1.67-poc", "Mark": "0.1.67-poc", "Luke": "0.1.68-poc", "John": "0.1.68-poc", "Acts": "0.1.69-poc", "Rom": "0.1.69-poc", "1Cor": "0.1.70-poc", "2Cor": "0.1.70-poc", "Gal": "0.1.70-poc", "Eph": "0.1.71-poc", "Phil": "0.1.71-poc", "Col": "0.1.71-poc", "1Thess": "0.1.71-poc", "2Thess": "0.1.71-poc", "1Tim": "0.1.71-poc", "2Tim": "0.1.71-poc", "Titus": "0.1.71-poc", "Phlm": "0.1.71-poc", "Heb": "0.1.72-poc", "Jas": "0.1.72-poc", "1Pet": "0.1.72-poc", "2Pet": "0.1.72-poc", "1John": "0.1.72-poc", "2John": "0.1.72-poc", "3John": "0.1.72-poc", "Jude": "0.1.72-poc", "Rev": "0.1.73-poc"}
GENERATED_AT = datetime.fromtimestamp(
    int(os.environ.get("SOURCE_DATE_EPOCH", DEFAULT_SOURCE_DATE_EPOCH)), timezone.utc
).strftime("%Y-%m-%dT%H:%M:%SZ")

# --- Ecclesiastical (Italianate) phonetics ---------------------------------
FRONT = set("eiy")

GENESIS_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (17, 26): (17, 28),
    (18, 2): (18, 3), (18, 3): (18, 4), (18, 4): (18, 5), (18, 5): (18, 6), (18, 6): (18, 7), (18, 7): (18, 8), (18, 8): (18, 9), (18, 9): (18, 10), (18, 10): (18, 11), (18, 11): (18, 12), (18, 12): (18, 13), (18, 13): (18, 14), (18, 14): (18, 15), (18, 15): (18, 16), (18, 16): (18, 17), (18, 17): (18, 18), (18, 18): (18, 19), (18, 19): (18, 20), (18, 20): (18, 21), (18, 21): (18, 22), (18, 22): (18, 23), (18, 23): (18, 24), (18, 24): (18, 25), (18, 25): (18, 26), (18, 26): (18, 27), (18, 27): (18, 28), (18, 28): (18, 29), (18, 29): (18, 30), (18, 30): (18, 31), (18, 31): (18, 32), (18, 32): (18, 33), (18, 33): (18, 34),
    (20, 15): (20, 16), (20, 17): (20, 18), (20, 18): (20, 19),
    (27, 24): (27, 23),
    (38, 15): (38, 16), (38, 17): (38, 18), (38, 18): (38, 19), (38, 19): (38, 20), (38, 20): (38, 21), (38, 21): (38, 22), (38, 22): (38, 23), (38, 23): (38, 24), (38, 24): (38, 25), (38, 25): (38, 27), (38, 27): (38, 29), (38, 28): (38, 30), (38, 29): (38, 31), (38, 30): (38, 32),
    (39, 6): (39, 8), (39, 8): (39, 10), (39, 9): (39, 11), (39, 10): (39, 12), (39, 11): (39, 13), (39, 12): (39, 14), (39, 13): (39, 15), (39, 14): (39, 16), (39, 15): (39, 18), (39, 16): (39, 20), (39, 17): (39, 21), (39, 18): (39, 22), (39, 19): (39, 23), (39, 20): (39, 24), (39, 21): (39, 25), (39, 22): (39, 26), (39, 23): (39, 27),
    (40, 15): (40, 16), (40, 16): (40, 18), (40, 17): (40, 19), (40, 18): (40, 20), (40, 19): (40, 21), (40, 20): (40, 22), (40, 21): (40, 23), (40, 22): (40, 24), (40, 23): (40, 25),
    (41, 5): (41, 6), (41, 6): (41, 8), (41, 7): (41, 9), (41, 8): (41, 10), (41, 9): (41, 11), (41, 10): (41, 12), (41, 11): (41, 13), (41, 12): (41, 14), (41, 13): (41, 15), (41, 14): (41, 16), (41, 15): (41, 17), (41, 16): (41, 18), (41, 17): (41, 19), (41, 18): (41, 20), (41, 19): (41, 21), (41, 20): (41, 22), (41, 21): (41, 23), (41, 22): (41, 24), (41, 23): (41, 25), (41, 24): (41, 26), (41, 25): (41, 27), (41, 26): (41, 28), (41, 27): (41, 29), (41, 28): (41, 30), (41, 29): (41, 31), (41, 30): (41, 32), (41, 31): (41, 33), (41, 32): (41, 34), (41, 33): (41, 35), (41, 34): (41, 36), (41, 35): (41, 37), (41, 36): (41, 38), (41, 37): (41, 39), (41, 38): (41, 40), (41, 39): (41, 41), (41, 40): (41, 42), (41, 41): (41, 43), (41, 42): (41, 44), (41, 43): (41, 45), (41, 44): (41, 46), (41, 45): (41, 47), (41, 46): (41, 48), (41, 47): (41, 49), (41, 48): (41, 50), (41, 49): (41, 51), (41, 50): (41, 52), (41, 51): (41, 53), (41, 52): (41, 54), (41, 53): (41, 55), (41, 54): (41, 56), (41, 55): (41, 57), (41, 56): (41, 58), (41, 57): (41, 59),
    (49, 15): (49, 16), (49, 16): (49, 18), (49, 17): (49, 19), (49, 18): (49, 20), (49, 19): (49, 21), (49, 20): (49, 22), (49, 21): (49, 23), (49, 22): (49, 24), (49, 23): (49, 25), (49, 24): (49, 26), (49, 25): (49, 28), (49, 26): (49, 30), (49, 27): (49, 31), (49, 28): (49, 32), (49, 29): (49, 33), (49, 30): (49, 34), (49, 31): (49, 35), (49, 32): (49, 36),
}
EXODUS_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (9, 22): (9, 21), (9, 23): (9, 22),
    (28, 43): (28, 44),
}
DEUTERONOMY_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (1, 5): (1, 7),
    **{(1, v): (1, v + 2) for v in (*range(6, 41), 42, 44, 45, 46)},
    (1, 41): (1, 6),
    **{(11, v): (11, v + 1) for v in range(7, 32)},
    **{(26, v): (26, v + 1) for v in range(8, 20)},
}
JOSHUA_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (2, 9): (2, 11),
    **{(2, v): (2, v + 2) for v in range(11, 25)},
    **{(18, v): (18, v + 1) for v in range(3, 21)},
    **{(18, v): (18, v + 1) for v in range(22, 29)},
}
JUDGES_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (2, 23): (2, 29),
    **{(6, v): (6, v + 1) for v in (*range(2, 10), *range(11, 41))},
}
FIRST_KINGS_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {}
SECOND_KINGS_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (5, 2): (5, 3),
    (5, 3): (5, 4),
    (5, 4): (5, 5),
    (5, 5): (5, 6),
    (5, 6): (5, 7),
    (5, 7): (5, 8),
    (5, 8): (5, 9),
    (5, 9): (5, 10),
    (5, 11): (5, 12),
    (5, 12): (5, 13),
    (5, 13): (5, 14),
    (5, 14): (5, 15),
    (5, 15): (5, 16),
    (5, 16): (5, 17),
    (5, 17): (5, 18),
    (5, 18): (5, 19),
    (5, 19): (5, 20),
    (5, 20): (5, 21),
    (5, 21): (5, 22),
    (5, 22): (5, 23),
    (5, 23): (5, 24),
    (5, 24): (5, 25),
    (5, 25): (5, 26),
}
DOUAY_JOINED: dict[str, dict[tuple[int, int], tuple[int, int]]] = {"2Sam": {(13, 39): (13, 38)}, "Jdt": {(4, 6): (4, 5)}, "Ps": {(19, 10): (19, 9), (28, 11): (28, 10), (150, 6): (150, 5)}, "Sir": {(29, 17): (29, 16)}, "Isa": {(46, 12): (46, 11)}, "Amos": {(9, 15): (9, 14)}, "1Thess": {(4, 12): (4, 11)}, "2Thess": {(2, 11): (2, 10)}}
THIRD_KINGS_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (6, 25): (6, 26),
    (6, 26): (6, 28),
    (6, 27): (6, 29),
    (6, 28): (6, 30),
    (6, 29): (6, 31),
    (6, 30): (6, 32),
    (6, 31): (6, 33),
    (6, 32): (6, 34),
    (6, 33): (6, 35),
    (6, 34): (6, 36),
    (6, 35): (6, 37),
    (6, 36): (6, 38),
    (6, 37): (6, 39),
    (6, 38): (6, 40),
}
FIRST_PAR_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (21, 9): (21, 10),
    (21, 10): (21, 11),
    (21, 11): (21, 12),
    (21, 12): (21, 13),
    (21, 13): (21, 14),
    (21, 14): (21, 15),
    (21, 15): (21, 16),
    (21, 16): (21, 17),
    (21, 17): (21, 18),
    (21, 18): (21, 19),
    (21, 19): (21, 20),
    (21, 20): (21, 21),
    (21, 21): (21, 22),
    (21, 22): (21, 23),
    (21, 23): (21, 24),
    (21, 24): (21, 25),
    (21, 25): (21, 26),
    (21, 26): (21, 27),
    (21, 27): (21, 28),
    (21, 28): (21, 29),
    (21, 29): (21, 30),
    (21, 30): (21, 31),
}
SECOND_PAR_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (4, 2): (4, 3),
    (4, 3): (4, 4),
    (4, 4): (4, 5),
    (4, 5): (4, 6),
    (4, 6): (4, 7),
    (4, 7): (4, 8),
    (4, 8): (4, 9),
    (4, 9): (4, 10),
    (4, 10): (4, 11),
    (4, 11): (4, 12),
    (4, 12): (4, 13),
    (4, 13): (4, 14),
    (4, 14): (4, 15),
    (4, 15): (4, 16),
    (4, 16): (4, 17),
    (4, 17): (4, 18),
    (4, 18): (4, 19),
    (4, 19): (4, 20),
    (4, 20): (4, 21),
    (4, 21): (4, 22),
    (4, 22): (4, 23),
    (30, 2): (30, 3),
    (30, 3): (30, 4),
    (30, 4): (30, 5),
    (30, 5): (30, 6),
    (30, 6): (30, 7),
    (30, 7): (30, 8),
    (30, 8): (30, 9),
    (30, 9): (30, 10),
    (30, 10): (30, 11),
    (30, 11): (30, 12),
    (30, 12): (30, 13),
    (30, 13): (30, 14),
    (30, 14): (30, 15),
    (30, 15): (30, 16),
    (30, 16): (30, 17),
    (30, 17): (30, 18),
    (30, 18): (30, 19),
    (30, 19): (30, 20),
    (30, 20): (30, 21),
    (30, 21): (30, 22),
    (30, 22): (30, 23),
    (30, 23): (30, 24),
    (30, 24): (30, 25),
    (30, 25): (30, 26),
    (30, 26): (30, 27),
    (30, 27): (30, 28),
}
JUDITH_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (4, 7): (4, 6),
    (4, 8): (4, 7),
    (4, 9): (4, 8),
    (4, 10): (4, 9),
    (4, 11): (4, 10),
    (4, 12): (4, 11),
    (4, 13): (4, 12),
    (4, 14): (4, 13),
    (4, 15): (4, 14),
    (4, 16): (4, 15),
    (4, 17): (4, 16),
}
PSALMS_DRBO_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    **{(9, 22 + i): (9, 101 + i) for i in range(18)},
    **{(115, 1 + i): (115, 10 + i) for i in range(10)},
    **{(147, 1 + i): (147, 12 + i) for i in range(9)},
}
DOUAY_DRBO_MERGED: dict[str, dict[tuple[int, int], tuple[tuple[int, int], ...]]] = {
    "Ps": {
        (15, 10): ((15, 10), (15, 11)),
        (42, 5): ((42, 5), (42, 6)),
        (125, 6): ((125, 6), (125, 7)),
        (135, 26): ((135, 26), (135, 27)),
    },
    "Isa": {
        (45, 23): ((45, 23), (45, 24)),
    },
}
SIRACH_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {(29, v): (29, v - 1) for v in range(18, 36)}
ISAIAH_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {(45, 24): (45, 25), (45, 25): (45, 26), (46, 13): (46, 12)}
JEREMIAH_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {(21, 13): (21, 14), (21, 14): (21, 15), (31, 32): (31, 33), (31, 33): (31, 35), (31, 34): (31, 36), (31, 35): (31, 37), (31, 36): (31, 38), (31, 37): (31, 39), (31, 38): (31, 40), (31, 39): (31, 41), (31, 40): (31, 42)}
DOUAY_DRBO_SOURCES: dict[str, dict[tuple[int, int], tuple[int, int]]] = {"Jdt": JUDITH_DOUAY_SOURCE, "Ps": PSALMS_DRBO_SOURCE, "Sir": SIRACH_DOUAY_SOURCE, "Isa": ISAIAH_DOUAY_SOURCE, "Jer": {}, "1Thess": {(4, 13): (4, 12), (4, 14): (4, 13), (4, 15): (4, 14), (4, 16): (4, 15), (4, 17): (4, 16), (4, 18): (4, 17)}, "2Thess": {(2, 12): (2, 11), (2, 13): (2, 12), (2, 14): (2, 13), (2, 15): (2, 14), (2, 16): (2, 15), (2, 17): (2, 16)}}


PROVERBS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (3, 4): (('shalt And grace', 'shalt find grace', 1),),
    (3, 7): (('I Be', 'Be', 1),),
    (5, 13): (('in- dined', 'inclined', 1),),
    (5, 19): (('he', 'be', 1),),
    (6, 20): (('beep', 'keep', 1),),
    (7, 20): (('mill', 'will', 1),),
    (8, 11): ((',11For', 'For', 1), ('to', 'to it.', 1)),
    (8, 29): (('be', 'he', 1),),
    (9, 17): (('hid den', 'hidden', 1),),
    (9, 18): ((' The Parables of Solomon', '', 1),),
    (12, 13): (('mall', 'man', 1),),
    (13, 16): (('mall', 'man', 1),),
    (13, 21): ((',21Evil', 'Evil', 1),),
    (14, 2): (('Cis', 'is', 1),),
    (18, 3): (('sine', 'sins', 1),),
    (18, 4): (('men', 'man', 1),),
    (18, 16): (('may', 'way', 1),),
    (19, 3): (('seeps', 'steps', 1),),
    (20, 1): (('shell', 'shall', 1),),
    (20, 30): (('in- ward', 'inward', 1),),
    (21, 5): (('al- ways', 'always', 1),),
    (21, 9): (('women', 'woman', 1),),
    (22, 16): (('in- crease', 'increase', 1),),
    (24, 12): (('end', 'and', 1),),
    (24, 13): (('Fat', 'Eat', 1),),
    (24, 16): (('mall', 'man', 1),),
    (25, 8): (('after- ward', 'afterward', 1),),
    (25, 24): (('m', 'in', 1),),
    (28, 2): (('sine', 'sins', 1),),
    (29, 3): (('bar lots', 'harlots', 1),),
    (30, 33): (('papa', 'paps', 1),),
    (31, 21): (('dl', 'all', 1),),
    (31, 24): (('end', 'and', 1),),
}

PROVERBS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 8): (('mother ', 'mother', 1),),
    (3, 9): (('fruits ', 'fruits', 1),),
    (3, 15): (('riches ', 'riches', 1),),
    (3, 20): (('dew', 'dew.', 1),),
    (3, 28): (('to morrow', 'tomorrow', 1),),
    (5, 20): (('another ', 'another', 1),),
    (8, 1): (('voice ', 'voice', 1),),
    (12, 2): (('Lord ', 'Lord', 1),),
    (14, 8): (('a.', 'a', 1),),
    (16, 14): (('death ', 'death', 1),),
    (16, 29): (('good', 'good.', 1),),
    (17, 27): (('words.', 'words,', 1),),
    (19, 25): (('being;', 'being', 1),),
    (21, 26): (('day ', 'day', 1),),
    (22, 17): (('doctrine ', 'doctrine', 1),),
    (22, 20): (('knowledge ', 'knowledge', 1),),
    (25, 14): (('fulfil', 'fulfill', 1),),
    (26, 18): (('death ', 'death', 1),),
    (27, 1): (('to morrow', 'tomorrow', 1),),
    (27, 7): (('honeycomb ', 'honeycomb', 1),),
    (27, 23): (('flocks ', 'flocks', 1),),
}


ECCLESIASTES_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 22): (('bath', 'hath', 1),),
    (2, 23): (('axe', 'are', 1),),
    (3, 11): (('flnd', 'find', 1),),
    (5, 11): (('lttle', 'little', 1),),
    (9, 11): (('skilful', 'skillful', 1),),
    (10, 3): (('be', 'he', 1),),
    (10, 15): (('bow', 'how', 1),),
}

ECCLESIASTES_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (7, 13): (('defence : but', 'defence: but', 1),),
}


CANTICLE_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (5, 13): (('myrrb', 'myrrh', 1),),
    (7, 1): (('skilful', 'skillful', 1),),
    (8, 9): (('or', 'of', 1),),
}

CANTICLE_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (3, 8): (('war : every', 'war: every', 1),),
    (3, 10): (('purple : the', 'purple: the', 1),),
    (6, 12): (('Sulamitess : return', 'Sulamitess: return', 1),),
}

PSALMS_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (9, 22): (10, 1),
    (9, 23): (11, 2),
    (9, 24): (11, 5),
    (9, 25): (11, 8),
    (9, 26): (11, 11),
    (9, 27): (11, 14),
    (9, 28): (11, 17),
    (9, 29): (11, 20),
    **{(9, v): (11, v + -7) for v in range(30, 40)},
    (10, 1): (11, 1),
    (10, 2): (11, 4),
    (10, 3): (11, 7),
    (10, 4): (11, 10),
    (10, 5): (11, 13),
    (10, 6): (11, 16),
    (10, 7): (11, 19),
    (10, 8): (11, 22),
    **{(11, v): (12, v + 0) for v in range(1, 10)},
    **{(12, v): (13, v + 0) for v in range(1, 7)},
    **{(13, v): (14, v + 0) for v in range(1, 8)},
    **{(14, v): (15, v + 0) for v in range(1, 6)},
    **{(15, v): (16, v + 0) for v in range(1, 10)},
    **{(16, v): (17, v + 0) for v in range(1, 16)},
    **{(17, v): (18, v + 0) for v in range(1, 52)},
    **{(18, v): (19, v + 0) for v in range(1, 16)},
    **{(19, v): (20, v + 0) for v in range(2, 10)},
    (20, 1): (19, 1),
    **{(20, v): (21, v + 0) for v in range(2, 15)},
    **{(21, v): (22, v + 0) for v in range(1, 33)},
    **{(22, v): (23, v + 0) for v in range(1, 7)},
    (23, 9): (24, 7),
    (23, 1): (24, 1),
    (23, 2): (24, 2),
    (23, 3): (24, 3),
    (23, 4): (24, 4),
    (23, 5): (24, 5),
    (23, 6): (24, 6),
    (23, 7): (24, 7),
    (23, 8): (24, 8),
    (23, 10): (24, 10),
    **{(24, v): (25, v + 0) for v in range(1, 23)},
    **{(25, v): (26, v + 0) for v in range(1, 13)},
    **{(26, v): (27, v + 0) for v in range(1, 15)},
    **{(27, v): (28, v + 0) for v in range(1, 10)},
    **{(28, v): (29, v + 0) for v in range(1, 11)},
    **{(29, v): (30, v + 0) for v in range(1, 14)},
    **{(30, v): (31, v + 0) for v in range(1, 26)},
    **{(31, v): (32, v + 0) for v in range(1, 12)},
    **{(32, v): (33, v + 0) for v in range(1, 23)},
    **{(33, v): (34, v + 0) for v in range(1, 24)},
    **{(34, v): (35, v + 0) for v in range(1, 29)},
    **{(35, v): (36, v + 0) for v in range(1, 14)},
    **{(36, v): (37, v + 0) for v in range(1, 41)},
    **{(37, v): (38, v + 0) for v in range(1, 24)},
    **{(38, v): (39, v + 0) for v in range(1, 15)},
    **{(39, v): (40, v + 0) for v in range(1, 19)},
    **{(40, v): (41, v + 0) for v in range(2, 15)},
    **{(41, v): (42, v + 0) for v in range(1, 13)},
    **{(42, v): (43, v + 0) for v in range(1, 5)},
    **{(43, v): (44, v + 0) for v in range(1, 27)},
    **{(44, v): (45, v + 0) for v in range(1, 19)},
    (45, 12): (46, 8),
    **{(45, v): (46, v + 0) for v in range(1, 12)},
    **{(46, v): (47, v + 0) for v in range(1, 11)},
    **{(47, v): (48, v + 0) for v in range(1, 16)},
    **{(48, v): (49, v + 0) for v in range(1, 22)},
    **{(49, v): (50, v + 0) for v in range(1, 24)},
    **{(50, v): (51, v + 0) for v in range(1, 22)},
    **{(51, v): (52, v + 0) for v in range(1, 12)},
    **{(52, v): (53, v + 0) for v in range(1, 8)},
    **{(53, v): (54, v + 0) for v in range(1, 10)},
    (54, 2): (55, 2),
    **{(54, v): (55, v + 2) for v in range(3, 25)},
    **{(55, v): (56, v + 0) for v in range(1, 14)},
    (56, 12): (57, 6),
    **{(56, v): (57, v + 0) for v in range(1, 12)},
    **{(57, v): (58, v + 0) for v in range(1, 13)},
    (58, 15): (59, 7),
    (58, 1): (59, 1),
    (58, 2): (59, 2),
    (58, 3): (59, 3),
    (58, 4): (59, 4),
    (58, 5): (59, 5),
    (58, 6): (59, 6),
    (58, 7): (59, 7),
    (58, 8): (59, 8),
    (58, 9): (59, 9),
    (58, 10): (59, 10),
    (58, 11): (59, 11),
    (58, 12): (59, 12),
    (58, 13): (59, 13),
    (58, 14): (59, 14),
    (58, 16): (59, 16),
    (58, 17): (59, 17),
    (58, 18): (59, 18),
    **{(59, v): (60, v + 0) for v in range(1, 15)},
    **{(60, v): (61, v + 0) for v in range(1, 10)},
    **{(61, v): (62, v + 0) for v in range(1, 14)},
    **{(62, v): (63, v + 0) for v in range(1, 13)},
    **{(63, v): (64, v + 0) for v in range(1, 12)},
    **{(64, v): (65, v + 0) for v in range(1, 15)},
    **{(65, v): (66, v + 0) for v in range(1, 21)},
    **{(66, v): (67, v + 0) for v in range(1, 9)},
    **{(67, v): (68, v + 0) for v in range(1, 37)},
    **{(68, v): (69, v + 0) for v in range(1, 38)},
    **{(69, v): (70, v + 0) for v in range(1, 7)},
    **{(70, v): (71, v + 0) for v in range(1, 25)},
    **{(71, v): (72, v + 0) for v in range(1, 21)},
    (72, 1): (73, 1),
    (72, 2): (73, 2),
    (72, 3): (73, 3),
    (72, 4): (73, 4),
    (72, 7): (73, 7),
    (72, 8): (73, 8),
    (72, 9): (73, 9),
    (72, 10): (73, 10),
    (72, 11): (73, 11),
    (72, 12): (73, 12),
    (72, 13): (73, 13),
    (72, 14): (73, 14),
    (72, 15): (73, 15),
    (72, 16): (73, 16),
    (72, 17): (73, 17),
    (72, 18): (73, 18),
    (72, 19): (73, 19),
    (72, 20): (73, 20),
    (72, 21): (73, 21),
    (72, 22): (73, 22),
    (72, 23): (73, 23),
    (72, 24): (73, 24),
    (72, 25): (73, 25),
    (72, 26): (73, 26),
    (72, 27): (73, 27),
    (72, 28): (73, 28),
    **{(73, v): (74, v + 0) for v in range(1, 24)},
    **{(74, v): (75, v + 0) for v in range(1, 12)},
    **{(75, v): (76, v + 0) for v in range(1, 14)},
    **{(76, v): (77, v + 0) for v in range(1, 22)},
    **{(77, v): (78, v + 0) for v in range(1, 73)},
    **{(78, v): (79, v + 0) for v in range(1, 14)},
    **{(79, v): (80, v + 0) for v in range(1, 21)},
    **{(80, v): (81, v + 0) for v in range(1, 18)},
    **{(81, v): (82, v + 0) for v in range(1, 9)},
    **{(82, v): (83, v + 0) for v in range(1, 20)},
    **{(83, v): (84, v + 0) for v in range(1, 14)},
    **{(84, v): (85, v + 0) for v in range(1, 15)},
    **{(85, v): (86, v + 0) for v in range(1, 18)},
    **{(86, v): (87, v + 0) for v in range(1, 8)},
    **{(87, v): (88, v + 0) for v in range(1, 20)},
    **{(88, v): (89, v + 0) for v in range(1, 54)},
    **{(89, v): (90, v + 0) for v in range(1, 18)},
    **{(90, v): (91, v + 0) for v in range(1, 17)},
    **{(91, v): (92, v + 0) for v in range(1, 17)},
    **{(92, v): (93, v + 0) for v in range(1, 6)},
    **{(93, v): (94, v + 0) for v in range(1, 24)},
    **{(94, v): (95, v + 0) for v in range(1, 12)},
    **{(95, v): (96, v + 0) for v in range(1, 14)},
    **{(96, v): (97, v + 0) for v in range(1, 13)},
    **{(97, v): (98, v + 0) for v in range(1, 10)},
    **{(98, v): (99, v + 0) for v in range(1, 10)},
    **{(99, v): (100, v + 0) for v in range(1, 6)},
    **{(100, v): (101, v + 0) for v in range(1, 9)},
    **{(101, v): (102, v + 0) for v in range(1, 30)},
    **{(102, v): (103, v + 0) for v in range(1, 23)},
    **{(103, v): (104, v + 0) for v in range(1, 36)},
    **{(104, v): (105, v + 0) for v in range(1, 46)},
    **{(105, v): (106, v + 0) for v in range(1, 49)},
    (106, 31): (107, 8),
    (106, 21): (107, 8),
    (106, 15): (107, 8),
    (106, 1): (107, 1),
    (106, 2): (107, 2),
    (106, 3): (107, 3),
    (106, 4): (107, 4),
    (106, 5): (107, 5),
    (106, 6): (107, 6),
    (106, 7): (107, 7),
    (106, 8): (107, 8),
    (106, 9): (107, 9),
    (106, 10): (107, 10),
    (106, 11): (107, 11),
    (106, 12): (107, 12),
    (106, 13): (107, 13),
    (106, 14): (107, 14),
    (106, 16): (107, 16),
    (106, 17): (107, 17),
    (106, 18): (107, 18),
    (106, 19): (107, 19),
    (106, 20): (107, 20),
    (106, 22): (107, 22),
    (106, 23): (107, 23),
    (106, 24): (107, 24),
    (106, 25): (107, 25),
    (106, 26): (107, 26),
    (106, 27): (107, 27),
    (106, 28): (107, 28),
    (106, 29): (107, 29),
    (106, 30): (107, 30),
    (106, 32): (107, 32),
    (106, 33): (107, 33),
    (106, 34): (107, 34),
    (106, 35): (107, 35),
    (106, 36): (107, 36),
    (106, 37): (107, 37),
    (106, 38): (107, 38),
    (106, 39): (107, 39),
    (106, 40): (107, 40),
    (106, 41): (107, 41),
    (106, 42): (107, 42),
    (106, 43): (107, 43),
    **{(107, v): (108, v + 0) for v in range(1, 15)},
    **{(108, v): (109, v + 0) for v in range(1, 32)},
    **{(109, v): (110, v + 0) for v in range(1, 8)},
    **{(110, v): (111, v + 0) for v in range(1, 11)},
    **{(111, v): (112, v + 0) for v in range(1, 11)},
    **{(112, v): (113, v + 0) for v in range(1, 10)},
    **{(113, v): (114, v + 0) for v in range(1, 27)},
    **{(114, v): (115, v + 0) for v in range(1, 10)},
    (115, 1): (116, 1),
    **{(115, v): (116, v + 9) for v in range(2, 11)},
    (116, 1): (117, 1),
    (116, 2): (117, 2),
    **{(117, v): (118, v + 0) for v in range(1, 30)},
    **{(118, v): (120, v + 0) for v in range(1, 177)},
    **{(119, v): (121, v + 0) for v in range(1, 8)},
    **{(120, v): (122, v + 0) for v in range(1, 9)},
    **{(121, v): (123, v + 0) for v in range(1, 10)},
    **{(122, v): (124, v + 0) for v in range(1, 5)},
    **{(123, v): (125, v + 0) for v in range(1, 9)},
    **{(124, v): (126, v + 0) for v in range(1, 6)},
    **{(125, v): (127, v + 0) for v in range(1, 6)},
    **{(126, v): (128, v + 0) for v in range(1, 6)},
    (127, 1): (129, 1),
    (127, 2): (129, 2),
    (127, 4): (129, 4),
    (127, 5): (129, 5),
    (127, 6): (129, 6),
    **{(128, v): (130, v + 0) for v in range(1, 9)},
    **{(129, v): (131, v + 0) for v in range(1, 9)},
    (130, 1): (132, 1),
    (130, 2): (132, 2),
    (130, 3): (132, 3),
    **{(131, v): (133, v + 0) for v in range(1, 19)},
    (132, 1): (134, 1),
    (132, 2): (134, 2),
    (132, 3): (134, 3),
    (133, 1): (135, 1),
    (133, 2): (135, 2),
    (133, 3): (135, 3),
    **{(134, v): (136, v + 0) for v in range(1, 22)},
    **{(135, v): (137, v + 0) for v in range(1, 26)},
    **{(136, v): (138, v + 0) for v in range(1, 10)},
    **{(137, v): (139, v + 0) for v in range(1, 9)},
    **{(138, v): (140, v + 0) for v in range(1, 25)},
    **{(139, v): (141, v + 0) for v in range(1, 15)},
    **{(140, v): (142, v + 0) for v in range(1, 11)},
    (141, 1): (143, 1),
    (141, 2): (143, 2),
    (141, 3): (143, 3),
    (141, 5): (143, 5),
    (141, 6): (143, 6),
    (141, 7): (143, 7),
    (141, 8): (143, 8),
    **{(142, v): (144, v + 0) for v in range(1, 13)},
    **{(143, v): (145, v + 0) for v in range(1, 16)},
    (144, 1): (146, 1),
    (144, 2): (146, 2),
    (144, 3): (146, 3),
    (144, 4): (146, 4),
    (144, 5): (146, 5),
    (144, 6): (146, 6),
    (144, 7): (146, 7),
    (144, 8): (146, 8),
    (144, 9): (146, 9),
    (144, 10): (146, 10),
    (144, 11): (146, 11),
    (144, 12): (146, 12),
    (144, 14): (146, 14),
    (144, 15): (146, 15),
    (144, 16): (146, 16),
    (144, 17): (146, 17),
    (144, 18): (146, 18),
    (144, 19): (146, 19),
    (144, 20): (146, 20),
    (144, 21): (146, 21),
    **{(145, v): (147, v + 0) for v in range(1, 11)},
    **{(146, v): (148, v + 0) for v in range(1, 12)},
    (147, 1): (149, 1),
    **{(147, v): (149, v + 11) for v in range(2, 10)},
    **{(148, v): (150, v + 0) for v in range(1, 15)},
    **{(149, v): (151, v + 0) for v in range(1, 10)},
    **{(150, v): (152, v + 0) for v in range(1, 6)},
}

PSALMS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 3): (('whosoever', 'whatsoever', 1),),
    (4, 1): (('of', 'for', 1),),
    (7, 17): (('comedown', 'come down', 1),),
    (8, 5): (('hi', 'him', 1),),
    (9, 13): (('remembered the', 'remembered them', 1),),
    (11, 6): (('win', 'will', 1),),
    (11, 9): (('best', 'hast', 1),),
    (15, 1): (('put trust', 'put my trust', 1),),
    (19, 7): (('fulfil', 'fulfill', 1),),
    (20, 3): (('end', 'and', 1),),
    (28, 10): (('hood', 'flood', 1),),
    (29, 3): (('then', 'thou', 1),),
    (30, 2): (('Iet', 'let', 1),),
    (30, 8): (('best', 'hast', 1),),
    (34, 8): (('upon him ', 'upon him', 1), ('him : and let the net which he hath hidden catch him ', 'him', 1)),
    (34, 17): (('thou soul', 'thou my soul', 1), ('malice ', 'malice', 1)),
    (34, 28): (('Any', 'And', 1),),
    (36, 33): (('leave', 'leave him', 1),),
    (37, 19): (('inequity', 'iniquity', 1), ('iniquity ', 'iniquity', 1)),
    (37, 20): (('that I ', 'than I', 1), ('they', 'they that', 1)),
    (39, 16): (("me : 'T is", 'me: Tis', 1), ("'t is", 'tis', 1)),
    (40, 14): (('by', 'be', 1),),
    (41, 4): (('any', 'my', 1), ('daily ', 'daily', 1)),
    (41, 11): (('be', 'by', 1), ('day ', 'day', 1)),
    (43, 18): (('thee ', 'thee', 1), ('they', 'thy', 1)),
    (43, 24): (('thou', 'thou thy', 1),),
    (51, 2): (('when', 'When', 1), ('Achimelech', 'Achimelech. [1 Kings 22]', 1)),
    (52, 1): (('hear t', 'heart', 1),),
    (54, 22): (('they', 'They', 1), ('oil, and', 'oil, and the same are darts.', 1)),
    (56, 1): (('cave', 'cave. [1 Kings 24]', 1),),
    (65, 7): (('he', 'be', 1),),
    (65, 12): (('thou hast set', 'Thou hast set', 1), ('tire', 'fire', 1)),
    (69, 4): (("'T is", 'Tis', 1), ("'t is", 'tis', 1)),
    (70, 7): (('run', 'am', 1),),
    (70, 15): (('knows', 'known', 1),),
    (71, 7): (('sway', 'away', 1),),
    (75, 4): (('battie', 'battle', 1),),
    (77, 8): (('end', 'and', 1),),
    (77, 14): (('of', 'of fire.', 1),),
    (77, 53): (('band', 'and', 1),),
    (77, 70): (('hocks', 'flocks', 1),),
    (77, 72): (('skilfulness', 'skillfulness', 1),),
    (79, 1): (('he', 'be', 1),),
    (79, 9): (('cut', 'out', 1),),
    (83, 2): (('host', 'hosts', 1),),
    (83, 7): (('in the vale', 'In the vale', 1), ('be', 'he', 1)),
    (84, 4): (('best', 'hast', 1),),
    (89, 9): (('considered spider', 'considered as a spider', 1),),
    (94, 8): (('To day', 'Today', 1),),
    (97, 1): (('anew', 'a new', 1),),
    (97, 3): (('mercy', 'mercy and', 1),),
    (97, 6): (('with', 'With', 1), ('comet', 'cornet', 1)),
    (97, 7): (('let', 'Let', 1), ('end', 'and', 1)),
    (101, 26): (('end', 'and', 1),),
    (102, 8): (('ford', 'Lord', 1),),
    (106, 12): (('and their', 'and there', 1),),
    (108, 2): (('thy', 'my', 1),),
    (108, 3): (('spoken against', 'spoken against me', 1),),
    (108, 11): (('userer', 'usurer', 1),),
    (108, 16): (('show', 'shew', 1),),
    (108, 21): (('with for', 'with me for', 1), ('names', "name's", 1), ('me.', 'me,', 1)),
    (108, 29): (('the their', 'their', 1),),
    (111, 5): (('showeth', 'sheweth', 1),),
    (111, 7): (('hear', 'fear', 1),),
    (113, 2): (('Judea', 'Judea was', 1),),
    (117, 1): (('to', 'to the', 1),),
    (117, 27): (('alter', 'altar', 1),),
    (118, 8): ((' BETH', '', 1),),
    (118, 16): ((' GIMEL', '', 1),),
    (118, 22): (('from', 'from me', 1),),
    (118, 24): ((' DALETH', '', 1),),
    (118, 26): (('tech', 'teach', 1),),
    (118, 32): ((' HE', '', 1),),
    (118, 40): ((' VAU', '', 1),),
    (118, 48): ((' ZAIN', '', 1),),
    (118, 56): ((' HETH', '', 1),),
    (118, 57): (('the', 'thy', 1),),
    (118, 64): ((' TETH', '', 1),),
    (118, 72): ((' JOD', '', 1),),
    (118, 80): ((' CAPH', '', 1),),
    (118, 88): ((' LAMED', '', 1),),
    (118, 96): ((' MEM', '', 1),),
    (118, 104): ((' NUN', '', 1),),
    (118, 112): ((' SAMECH', '', 1),),
    (118, 120): ((' AIN', '', 1),),
    (118, 128): ((' PHE', '', 1),),
    (118, 136): ((' SADE', '', 1),),
    (118, 144): ((' COPH', '', 1),),
    (118, 150): (('the', 'thy', 1),),
    (118, 152): ((' RES', '', 1),),
    (118, 153): (('the', 'thy', 1),),
    (118, 160): ((' SIN', '', 1),),
    (118, 168): ((' TAU', '', 1),),
    (119, 7): (('hate', 'hated', 1),),
    (120, 8): (('keep thy going', 'keep thy coming', 1),),
    (122, 2): (('as the eyes of the', 'as the eyes of', 1),),
    (123, 7): (('followers', 'fowlers', 1),),
    (135, 11): (('brought', 'brought out', 1),),
    (137, 1): (('lord', 'Lord', 1), ('his', 'the', 1)),
    (138, 2): (('thou', 'Thou', 1), ('know', 'known', 1)),
    (139, 4): (('saps', 'asps', 1),),
    (140, 1): (('the', 'thee', 1),),
    (141, 1): (('Kings', 'Kings 24]', 1),),
    (148, 8): (('fulfil', 'fulfill', 1),),
}

PSALMS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (3, 2): (('many', 'Many', 1),),
    (4, 10): (('for', 'For', 1),),
    (5, 10): (('for', 'For', 1),),
    (7, 1): (('16.', '16', 1),),
    (7, 8): (('and', 'And', 1),),
    (8, 7): (('and', 'And', 1),),
    (9, 8): (('but', 'But', 1),),
    (9, 9): (('and', 'And', 1),),
    (11, 8): (('us.', 'us', 1),),
    (12, 5): (('lest', 'Lest', 1),),
    (12, 6): (('but', 'But', 1),),
    (13, 4): (('bread ', 'bread', 1),),
    (14, 5): (('he', 'He', 1),),
    (16, 10): (('they', 'They', 1),),
    (16, 14): (('from the enemies', 'From the enemies', 1),),
    (17, 1): (('22.', '22', 1),),
    (17, 47): (('exalted ', 'exalted', 1),),
    (17, 51): (('anointed ', 'anointed', 1),),
    (18, 14): (('and from', 'And from', 1),),
    (21, 12): (('depart', 'Depart', 1),),
    (22, 3): (('he', 'He', 1),),
    (33, 1): (('21.', '21', 1),),
    (34, 1): (('me ', 'me', 1),),
    (34, 2): (('shield ', 'shield', 1),),
    (34, 3): (('me ', 'me', 1), ('soul ', 'soul', 1)),
    (34, 5): (('wind ', 'wind', 1),),
    (34, 7): (('destruction ', 'destruction', 1),),
    (34, 10): (('say ', 'say', 1),),
    (34, 12): (('good ', 'good', 1),),
    (34, 14): (('please ', 'please', 1),),
    (34, 15): (('together ', 'together', 1),),
    (34, 16): (('not ', 'not', 1), ('scorn ', 'scorn', 1)),
    (34, 19): (('me ', 'me', 1),),
    (34, 21): (('said ', 'said', 1),),
    (34, 22): (('silent ', 'silent', 1),),
    (34, 23): (('judgment ', 'judgment', 1),),
    (34, 25): (('hearts ', 'hearts', 1), ('mind ', 'mind', 1), ('say ', 'say', 1)),
    (34, 26): (('blush ', 'blush', 1),),
    (34, 27): (('always ', 'always', 1),),
    (35, 2): (('sin ', 'sin', 1),),
    (35, 4): (('guile ', 'guile', 1),),
    (35, 5): (('good ', 'good', 1),),
    (35, 7): (('Lord ', 'Lord', 1),),
    (36, 9): (('off ', 'off', 1),),
    (36, 10): (('be ', 'be', 1),),
    (36, 12): (('man ', 'man', 1),),
    (36, 13): (('him ', 'him', 1),),
    (36, 14): (('sword ', 'sword', 1),),
    (36, 19): (('filled ', 'filled', 1),),
    (36, 20): (('because', 'Because', 1),),
    (36, 22): (('land ', 'land', 1),),
    (36, 28): (('saints ', 'saints', 1),),
    (36, 30): (('wisdom ', 'wisdom', 1),),
    (36, 34): (('way ', 'way', 1), ('land ', 'land', 1)),
    (36, 36): (('not ', 'not', 1),),
    (36, 37): (('justice ', 'justice', 1),),
    (36, 38): (('together ', 'together', 1),),
    (36, 40): (('them ', 'them', 1),),
    (37, 3): (('me ', 'me', 1),),
    (37, 4): (('wrath ', 'wrath', 1),),
    (37, 5): (('head ', 'head', 1),),
    (37, 7): (('end ', 'end', 1),),
    (37, 9): (('exceedingly ', 'exceedingly', 1),),
    (37, 12): (('off ', 'off', 1),),
    (37, 14): (('not ', 'not', 1),),
    (37, 15): (('not ', 'not', 1),),
    (37, 16): (('hoped ', 'hoped', 1),),
    (37, 17): (('me ', 'me', 1),),
    (37, 18): (('scourges ', 'scourges', 1),),
    (37, 22): (('God ', 'God', 1),),
    (38, 2): (('ways ', 'ways', 1),),
    (38, 3): (('things ', 'things', 1),),
    (38, 4): (('me ', 'me', 1),),
    (38, 5): (('tongue ', 'tongue', 1), ('days ', 'days', 1)),
    (38, 6): (('measurable ', 'measurable', 1), ('vanity ', 'vanity', 1)),
    (38, 7): (('image ', 'image', 1), ('up ', 'up', 1)),
    (38, 9): (('iniquities ', 'iniquities', 1),),
    (38, 12): (('thou hast corrected', 'Thou hast corrected', 1), ('spider ', 'spider', 1)),
    (38, 13): (('supplication ', 'supplication', 1), ('silent ', 'silent', 1)),
    (39, 4): (('fear ', 'fear', 1),),
    (39, 6): (('God ', 'God', 1),),
    (39, 7): (('require ', 'require', 1),),
    (39, 8): (('then', 'Then', 1),),
    (39, 9): (('that', 'That', 1), ('will ', 'will', 1)),
    (39, 10): (('lips ', 'lips', 1),),
    (39, 11): (('heart ', 'heart', 1),),
    (39, 12): (('me ', 'me', 1),),
    (39, 13): (('head ', 'head', 1),),
    (39, 17): (('thee ', 'thee', 1), ('always ', 'always', 1)),
    (39, 18): (('poor ', 'poor', 1), ('protector ', 'protector', 1)),
    (40, 2): (('poor ', 'poor', 1),),
    (40, 3): (('earth ', 'earth', 1),),
    (40, 4): (('sorrow ', 'sorrow', 1),),
    (40, 5): (('me ', 'me', 1),),
    (40, 7): (('things ', 'things', 1),),
    (40, 8): (('me ', 'me', 1),),
    (40, 9): (('word ', 'word', 1),),
    (40, 11): (('again ', 'again', 1),),
    (40, 12): (('me ', 'me', 1),),
    (40, 13): (('innocence ', 'innocence', 1),),
    (41, 5): (('me ', 'me', 1), ('God ', 'God', 1)),
    (41, 6): (('him ', 'him', 1),),
    (41, 7): (('and my', 'And my', 1), ('myself ', 'myself', 1)),
    (41, 10): (('God ', 'God', 1),),
    (41, 12): (('him ', 'him', 1),),
    (42, 1): (('holy ', 'holy', 1),),
    (42, 2): (('strength ', 'strength', 1),),
    (42, 3): (('truth ', 'truth', 1),),
    (42, 4): (('God ', 'God', 1),),
    (43, 2): (('ears ', 'ears', 1),),
    (43, 3): (('them ', 'them', 1),),
    (43, 4): (('sword ', 'sword', 1), ('countenance ', 'countenance', 1)),
    (43, 6): (('horn ', 'horn', 1),),
    (43, 7): (('bow ', 'bow', 1),),
    (43, 8): (('us ', 'us', 1),),
    (43, 9): (('long ', 'long', 1),),
    (43, 10): (('shame ', 'shame', 1),),
    (43, 11): (('enemies ', 'enemies', 1),),
    (43, 12): (('eaten ', 'eaten', 1),),
    (43, 13): (('price ', 'price', 1),),
    (43, 15): (('Gentiles ', 'Gentiles', 1),),
    (43, 16): (('me ', 'me', 1),),
    (43, 17): (('me ', 'me', 1),),
    (43, 19): (('back ', 'back', 1),),
    (43, 20): (('affliction ', 'affliction', 1),),
    (43, 21): (('god ', 'god', 1),),
    (43, 22): (('things ', 'things', 1), ('long ', 'long', 1)),
    (43, 25): (('dust ', 'dust', 1),),
    (44, 2): (('word', 'word:', 1),),
    (44, 3): (('ever', 'ever.', 1),),
    (44, 10): (('the', 'The', 1),),
    (44, 15): (('clothed', 'Clothed', 1),),
    (45, 10): (('making', 'Making', 1),),
    (47, 7): (('trembling', 'Trembling', 1),),
    (48, 10): (('and', 'And', 1),),
    (48, 12): (('and', 'And', 1),),
    (49, 2): (('out', 'Out', 1),),
    (49, 16): (('mouth ', 'mouth', 1),),
    (49, 21): (('these', 'These', 1),),
    (50, 2): (('when', 'When', 1),),
    (54, 1): (('In', 'in', 1),),
    (54, 3): (('be', 'Be', 1),),
    (54, 4): (('at the voice', 'At the voice', 1),),
    (54, 12): (('and injustice', 'And injustice', 1),),
    (54, 21): (('he', 'He', 1),),
    (55, 1): (('pillar ', 'pillar', 1),),
    (55, 8): (('for', 'For', 1),),
    (56, 5): (('and he', 'And he', 1),),
    (56, 12): (('heavens,', 'heavens:', 1),),
    (58, 8): (('us ', 'us', 1),),
    (58, 11): (('my', 'My', 1),),
    (58, 14): (('when they are consumed: when', 'When they are consumed: when', 1),),
    (58, 15): (('evening,', 'evening', 1),),
    (59, 2): (('when', 'When', 1),),
    (60, 4): (('for', 'For', 1),),
    (60, 8): (('search ', 'search', 1),),
    (61, 13): (('and', 'And', 1),),
    (62, 8): (('because', 'Because', 1),),
    (62, 9): (('my', 'My', 1),),
    (63, 2): (('thee ', 'thee', 1),),
    (63, 5): (('to', 'To', 1),),
    (63, 8): (('and', 'And', 1),),
    (63, 9): (('and', 'And', 1),),
    (63, 10): (('and every', 'And every', 1),),
    (64, 6): (('wonderful', 'Wonderful', 1),),
    (64, 8): (('who', 'Who', 1),),
    (64, 9): (('and they', 'And they', 1),),
    (65, 2): (('sing', 'Sing', 1),),
    (65, 14): (('which', 'Which', 1),),
    (66, 7): (('the', 'The', 1),),
    (66, 8): (('may', 'May', 1),),
    (67, 6): (('who', 'Who', 1),),
    (67, 32): (('ambassadors', 'Ambassadors', 1),),
    (67, 34): (('who', 'Who', 1),),
    (67, 35): (('give', 'Give', 1),),
    (70, 2): (('deliver', 'Deliver', 1),),
    (70, 19): (('and', 'And', 1),),
    (70, 20): (('earth ', 'earth', 1),),
    (71, 16): (('exalted ', 'exalted', 1),),
    (71, 17): (('evermore ', 'evermore', 1),),
    (72, 22): (('and I am', 'And I am', 1),),
    (73, 5): (('and they', 'And they', 1),),
    (73, 6): (('they have cut', 'They have cut', 1),),
    (73, 11): (('ever ', 'ever', 1),),
    (74, 3): (('when', 'When', 1),),
    (74, 8): (('for', 'For', 1),),
    (74, 9): (('for', 'For', 1),),
    (75, 13): (('even', 'Even', 1),),
    (76, 16): (('with', 'With', 1),),
    (76, 19): (('the voice', 'The voice', 1),),
    (76, 21): (('Aaron', 'Aaron.', 1),),
    (77, 6): (('that another', 'That another', 1),),
    (77, 30): (('they were', 'They were', 1),),
    (77, 31): (('and the', 'And the', 1),),
    (77, 44): (('might,', 'might', 1),),
    (78, 11): (('let', 'Let', 1),),
    (79, 3): (('before', 'Before', 1),),
    (80, 10): (('there', 'There', 1),),
    (82, 7): (('the tabernacles', 'The tabernacles', 1),),
    (82, 13): (('who', 'Who', 1),),
    (83, 3): (('my soul', 'My soul', 1),),
    (83, 13): (('innocence ', 'innocence', 1),),
    (87, 6): (('free', 'Free', 1),),
    (87, 10): (('my eyes', 'My eyes', 1),),
    (88, 13): (('the north', 'The north', 1),),
    (88, 14): (('thy arm', 'Thy arm', 1),),
    (88, 15): (('justice', 'Justice', 1),),
    (88, 16): (('blessed', 'Blessed', 1),),
    (88, 17): (('and in thy name', 'And in thy name', 1),),
    (88, 37): (('his', 'His', 1),),
    (89, 5): (('things', 'Things', 1),),
    (89, 10): (('the days', 'The days', 1),),
    (89, 12): (('can', 'Can', 1),),
    (91, 9): (('but', 'But', 1),),
    (91, 16): (('that', 'That', 1),),
    (92, 4): (('with', 'With', 1),),
    (95, 8): (('bring', 'Bring', 1),),
    (95, 9): (('adore', 'Adore', 1),),
    (95, 12): (('the fields', 'The fields', 1),),
    (95, 13): (('before', 'Before', 1),),
    (97, 9): (('at', 'At', 1),),
    (98, 4): (('and the', 'And the', 1),),
    (98, 7): (('he spoke', 'He spoke', 1),),
    (99, 5): (('for the', 'For the', 1),),
    (100, 2): (('and', 'And', 1),),
    (102, 14): (('for', 'For', 1),),
    (102, 15): (('man', 'Man', 1),),
    (102, 18): (('to such', 'To such', 1),),
    (103, 2): (('and', 'And', 1),),
    (103, 3): (('who coverest', 'Who coverest', 1),),
    (103, 15): (('and that wine', 'And that wine', 1),),
    (103, 17): (('there', 'There', 1),),
    (104, 19): (('until', 'Until', 1),),
    (105, 22): (('wondrous', 'Wondrous', 1),),
    (105, 25): (('and', 'And', 1),),
    (105, 33): (('because', 'Because', 1),),
    (105, 36): (('and served', 'And served', 1),),
    (105, 39): (('and was', 'And was', 1),),
    (105, 43): (('many', 'Many', 1),),
    (106, 15): (('him:', 'him,', 1),),
    (106, 31): (('him:', 'him,', 1),),
    (107, 7): (('that', 'That', 1),),
    (108, 15): (('lord', 'Lord', 1),),
    (108, 31): (('persecutors', 'persecutors.', 1),),
    (110, 2): (('wills', 'wills.', 1),),
    (110, 5): (('he', 'He', 1),),
    (110, 6): (('he', 'He', 1),),
    (110, 10): (('the fear', 'The fear', 1),),
    (111, 6): (('because', 'Because', 1),),
    (111, 8): (('his heart', 'His heart', 1),),
    (112, 6): (('and looketh', 'And looketh', 1),),
    (112, 7): ((':', '', 1),),
    (114, 4): (('and', 'And', 1),),
    (115, 6): (('precious', 'Precious', 1),),
    (115, 10): (('in the courts', 'In the courts', 1),),
    (117, 12): (('them', 'them.', 1),),
    (118, 34): (('law ', 'law', 1),),
    (118, 79): (('me"', 'me', 1),),
    (118, 165): (('block', 'block.', 1),),
    (119, 3): (('tongue.', 'tongue?', 1),),
    (119, 5): (('cedar', 'Cedar', 1),),
    (119, 6): (('my', 'My', 1),),
    (123, 2): (('against us', 'against us,', 1),),
    (123, 3): (('perhaps', 'Perhaps', 1),),
    (123, 4): (('perhaps', 'Perhaps', 1),),
    (124, 2): (('in', 'In', 1),),
    (125, 1): (('lord', 'Lord', 1),),
    (126, 3): (('behold', 'Behold', 1),),
    (128, 5): (('let', 'Let', 1),),
    (129, 5): (('my', 'My', 1),),
    (132, 3): (('as', 'As', 1),),
    (139, 6): (('the proud', 'The proud', 1),),
    (140, 6): (('their', 'Their', 1),),
    (140, 7): (('as', 'As', 1),),
    (142, 4): (('and', 'And', 1),),
    (142, 10): (('teach', 'Teach', 1),),
    (142, 11): (('for', 'For', 1),),
    (142, 12): (('and', 'And', 1),),
    (143, 14): (('their oxen', 'Their oxen', 1),),
    (145, 3): (('in the', 'In the', 1),),
    (145, 6): (('who', 'Who', 1),),
    (145, 8): (('the Lord enlighteneth', 'The Lord enlighteneth', 1),),
    (148, 2): (('him ', 'him', 1),),
    (148, 5): (('praise', 'Praise', 1),),
    (148, 13): (('for', 'For', 1),),
}

JOB_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (32, 19): (32, 18),
    (39, 35): (39, 34),
}

BARUCH_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (1, 1): (7, 1),
    (1, 3): (1, 5),
    (1, 4): (1, 8),
    (1, 5): (1, 11),
    (1, 6): (1, 14),
    (1, 7): (1, 17),
    (1, 8): (1, 20),
    (1, 9): (1, 23),
    (1, 10): (1, 26),
    (1, 11): (1, 29),
    (1, 12): (1, 32),
    (1, 13): (1, 35),
    (1, 14): (1, 38),
    (1, 15): (1, 41),
    (1, 16): (1, 44),
    (1, 17): (1, 47),
    (1, 18): (1, 50),
    (1, 19): (1, 53),
    (1, 20): (1, 56),
    (1, 21): (1, 59),
    (1, 22): (1, 62),
    (2, 1): (1, 1),
    (2, 2): (1, 4),
    (2, 3): (1, 7),
    (2, 4): (1, 10),
    (2, 5): (1, 13),
    (2, 6): (1, 16),
    (2, 7): (1, 19),
    (2, 8): (1, 22),
    (2, 9): (1, 25),
    (2, 10): (1, 28),
    (2, 11): (1, 31),
    (2, 12): (1, 34),
    (2, 13): (1, 37),
    (2, 14): (1, 40),
    (2, 15): (1, 43),
    (2, 16): (1, 46),
    (2, 17): (1, 49),
    (2, 18): (1, 52),
    (2, 19): (1, 55),
    (2, 20): (1, 58),
    (2, 21): (1, 61),
    (2, 22): (1, 64),
    (2, 23): (1, 65),
    (2, 24): (1, 66),
    (2, 25): (1, 67),
    (2, 26): (1, 68),
    (2, 27): (1, 69),
    (2, 28): (1, 70),
    (2, 29): (1, 71),
    (2, 30): (1, 72),
    (2, 31): (1, 73),
    (2, 32): (1, 74),
    (2, 33): (1, 75),
    (2, 34): (1, 76),
    (2, 35): (1, 77),
    (3, 1): (2, 1),
    (3, 2): (2, 2),
    (3, 3): (2, 3),
    (3, 4): (2, 4),
    (3, 5): (2, 5),
    (3, 6): (2, 6),
    (3, 7): (2, 7),
    (3, 8): (2, 8),
    (3, 9): (2, 9),
    (3, 10): (2, 10),
    (3, 11): (2, 11),
    (3, 12): (2, 12),
    (3, 13): (2, 13),
    (3, 14): (2, 14),
    (3, 15): (2, 15),
    (3, 16): (2, 16),
    (3, 17): (2, 17),
    (3, 18): (2, 18),
    (3, 19): (2, 19),
    (3, 20): (2, 20),
    (3, 21): (2, 21),
    (3, 22): (2, 22),
    (3, 23): (2, 23),
    (3, 24): (2, 24),
    (3, 25): (2, 25),
    (3, 26): (2, 26),
    (3, 27): (2, 27),
    (3, 28): (2, 28),
    (3, 29): (2, 29),
    (3, 30): (2, 30),
    (3, 31): (2, 31),
    (3, 32): (2, 32),
    (3, 33): (2, 33),
    (3, 34): (2, 34),
    (3, 35): (2, 35),
    (3, 36): (2, 36),
    (3, 37): (2, 37),
    (3, 38): (2, 38),
    (4, 1): (3, 1),
    (4, 2): (3, 2),
    (4, 3): (3, 3),
    (4, 4): (3, 4),
    (4, 5): (3, 5),
    (4, 6): (3, 6),
    (4, 7): (3, 7),
    (4, 8): (3, 8),
    (4, 9): (3, 9),
    (4, 10): (3, 10),
    (4, 11): (3, 11),
    (4, 12): (3, 12),
    (4, 13): (3, 13),
    (4, 14): (3, 14),
    (4, 15): (3, 15),
    (4, 16): (3, 16),
    (4, 17): (3, 17),
    (4, 18): (3, 18),
    (4, 19): (3, 19),
    (4, 20): (3, 20),
    (4, 21): (3, 21),
    (4, 22): (3, 22),
    (4, 23): (3, 23),
    (4, 24): (3, 24),
    (4, 25): (3, 25),
    (4, 26): (3, 26),
    (4, 27): (3, 27),
    (4, 28): (3, 28),
    (4, 29): (3, 29),
    (4, 30): (3, 30),
    (4, 31): (3, 31),
    (4, 32): (3, 32),
    (4, 33): (3, 33),
    (4, 34): (3, 34),
    (4, 35): (3, 35),
    (4, 36): (3, 36),
    (4, 37): (3, 37),
    (5, 1): (4, 1),
    (5, 2): (4, 2),
    (5, 3): (4, 3),
    (5, 4): (4, 4),
    (5, 5): (4, 5),
    (5, 6): (4, 6),
    (5, 7): (4, 7),
    (5, 8): (4, 8),
    (5, 9): (4, 9),
    (6, 1): (5, 1),
    (6, 2): (5, 2),
    (6, 3): (5, 3),
    (6, 4): (5, 4),
    (6, 5): (5, 5),
    (6, 6): (5, 6),
    (6, 7): (5, 7),
    (6, 8): (5, 8),
    (6, 9): (5, 9),
    (6, 10): (5, 10),
    (6, 11): (5, 11),
    (6, 12): (5, 12),
    (6, 13): (5, 13),
    (6, 14): (5, 14),
    (6, 15): (5, 15),
    (6, 16): (5, 16),
    (6, 17): (5, 17),
    (6, 18): (5, 18),
    (6, 19): (5, 19),
    (6, 20): (5, 20),
    (6, 21): (5, 21),
    (6, 22): (5, 22),
    (6, 23): (5, 23),
    (6, 24): (5, 24),
    (6, 25): (5, 25),
    (6, 26): (5, 26),
    (6, 27): (5, 27),
    (6, 28): (5, 28),
    (6, 29): (5, 29),
    (6, 30): (5, 30),
    (6, 31): (5, 31),
    (6, 32): (5, 32),
    (6, 33): (5, 33),
    (6, 34): (5, 34),
    (6, 35): (5, 35),
    (6, 36): (5, 36),
    (6, 37): (5, 37),
    (6, 38): (5, 38),
    (6, 39): (5, 39),
    (6, 40): (5, 40),
    (6, 41): (5, 41),
    (6, 42): (5, 42),
    (6, 43): (5, 43),
    (6, 44): (5, 44),
    (6, 45): (5, 45),
    (6, 46): (5, 46),
    (6, 47): (5, 47),
    (6, 48): (5, 48),
    (6, 49): (5, 49),
    (6, 50): (5, 50),
    (6, 51): (5, 51),
    (6, 52): (5, 52),
    (6, 53): (5, 53),
    (6, 54): (5, 54),
    (6, 55): (5, 55),
    (6, 56): (5, 56),
    (6, 57): (5, 57),
    (6, 58): (5, 58),
    (6, 59): (5, 59),
    (6, 60): (5, 60),
    (6, 61): (5, 61),
    (6, 62): (5, 62),
    (6, 63): (5, 63),
    (6, 64): (5, 64),
    (6, 65): (5, 65),
    (6, 66): (5, 66),
    (6, 67): (5, 67),
    (6, 68): (5, 68),
    (6, 69): (5, 69),
    (6, 70): (5, 70),
    (6, 71): (5, 71),
    (6, 72): (5, 72),
}

EZEKIEL_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    (23, 2): (23, 1),
    **{(43, v): (43, v + 1) for v in range(9, 28)},
}
DANIEL_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    **{(3, v): (15, v - 23) for v in range(24, 91)},
    **{(3, v): (3, v - 67) for v in range(91, 98)},
    **{(3, v): (4, v - 97) for v in range(98, 101)},
    **{(4, v): (4, v + 3) for v in range(1, 35)},
}
MICAH_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {(6, 5): (6, 6)} | {(6, v): (6, v + 2) for v in range(6, 17)}
SECOND_MACC_DOUAY_SOURCE: dict[tuple[int, int], tuple[int, int]] = {
    **{(7, v): (8, v) for v in range(2, 43) if v != 11},
    **{(8, v): (9, v) for v in range(1, 37)},
    **{(9, v): (10, v) for v in range(1, 30)},
    **{(10, v): (11, v) for v in range(1, 39)},
    **{(11, v): (12, v) for v in range(1, 39)},
    **{(12, v): (13, v) for v in range(1, 47)},
    **{(13, v): (14, v) for v in range(1, 9)},
    **{(13, v): (14, v + 2) for v in range(9, 18)},
    **{(13, v): (14, v + 2) for v in range(19, 27)},
    **{(14, v): (15, v) for v in range(1, 47)},
    **{(15, v): (16, v) for v in range(1, 41)},
}
DOUAY_SOURCES = {"Gen": GENESIS_DOUAY_SOURCE, "Exo": EXODUS_DOUAY_SOURCE, "Lev": {}, "Deut": DEUTERONOMY_DOUAY_SOURCE, "Josh": JOSHUA_DOUAY_SOURCE, "Judg": JUDGES_DOUAY_SOURCE, "Ruth": {}, "1Sam": FIRST_KINGS_DOUAY_SOURCE, "2Sam": SECOND_KINGS_DOUAY_SOURCE, "1Kgs": THIRD_KINGS_DOUAY_SOURCE, "2Kgs": {}, "1Chr": FIRST_PAR_DOUAY_SOURCE, "2Chr": SECOND_PAR_DOUAY_SOURCE, "Ezra": {}, "Neh": {}, "Tob": {}, "Jdt": JUDITH_DOUAY_SOURCE, "Esth": {}, "Job": JOB_DOUAY_SOURCE, "Ps": PSALMS_DOUAY_SOURCE, "Prov": {}, "Eccl": {}, "Song": {}, "Wis": {}, "Sir": SIRACH_DOUAY_SOURCE, "Isa": ISAIAH_DOUAY_SOURCE, "Jer": JEREMIAH_DOUAY_SOURCE, "Lam": {}, "Bar": BARUCH_DOUAY_SOURCE, "Ezek": EZEKIEL_DOUAY_SOURCE, "Dan": DANIEL_DOUAY_SOURCE, "Hos": {}, "Joel": {}, "Amos": {}, "Obad": {}, "Jonah": {}, "Mic": MICAH_DOUAY_SOURCE, "Nah": {}, "Hab": {}, "Zeph": {}, "Hag": {}, "Zech": {}, "Mal": {}, "1Macc": {}, "2Macc": SECOND_MACC_DOUAY_SOURCE, "Matt": {}, "Mark": {}, "Luke": {}, "John": {(4, 17): (4, 16), (15, 10): (15, 1)}, "Acts": {}, "Rom": {(9, 10): (9, 1), (11, 10): (11, 1)}, "1Cor": {}, "2Cor": {}, "Gal": {}, "Eph": {}, "Phil": {}, "Col": {}, "1Thess": {(4, 13): (4, 12), (4, 14): (4, 13), (4, 15): (4, 14), (4, 16): (4, 15), (4, 17): (4, 16), (4, 18): (4, 17)}, "2Thess": {(2, 12): (2, 11), (2, 13): (2, 12), (2, 14): (2, 13), (2, 15): (2, 14), (2, 16): (2, 15), (2, 17): (2, 16)}, "1Tim": {}, "2Tim": {}, "Titus": {}, "Phlm": {}, "Heb": {}, "Jas": {}, "1Pet": {}, "2Pet": {}, "1John": {}, "2John": {}, "3John": {}, "Jude": {}, "Rev": {}}


DRBO_RESTORE_SOURCE = "Douay-Rheims Challoner (drbo.org)"
DRBO_RESTORES: dict[str, dict[tuple[int, int], str]] = {
    "Gen": {
        (20, 16): "And to Sara he said: Behold I have given thy brother a thousand pieces of silver: this shall serve thee for a covering of thy eyes to all that are with thee, and whithersoever thou shalt go: and remember thou wast taken.",
        (27, 23): "And he knew him not, because his hairy hands made him like to the elder. Then blessing him,",
        (38, 16): "And going to her, he said: Suffer me to lie with thee: for he knew her not to be his daughter in law. And she answered: What wilt thou give me to enjoy my company?",
        (38, 26): "But he acknowledging the gifts, said: She is juster than I: because I did not give her to Sela, my son. However, he knew her no more.",
        (40, 9): "The chief butler first told his dream: I saw before me a vine,",
    },
    "Exo": {
        (9, 21): "But he that regarded not the word of the Lord, left his servants and his cattle in the fields:",
    },
    "Lev": {},
    "Deut": {
        (1, 43): "I spoke, and you hearkened not: but resisting the commandment of the Lord, and swelling with pride, you went up into the mountain.",
        (11, 32): "See therefore that you fulfill the ceremonies and judgments, which I shall set this day before you.",
        (26, 7): "And we cried to the Lord God of our fathers: who heard us, and looked down upon our affliction, and labour, and distress:",
    },
    "Josh": {
        (2, 10): "We have heard that the Lord dried up the water of the Red Sea at your going in, when you came out of Egypt: and what things you did to the two kings of the Amorrhites, that were beyond the Jordan: Sehon and Og whom you slew.",
        (18, 21): "And their cities were, Jericho and Bethhagla and Vale-Casis,",
    },
    "Ruth": {},
    "2Sam": {
        (5, 10): "And he went on prospering and growing up, and the Lord God of hosts was with him.",
    },
    "1Sam": {},
    "Judg": {
        (6, 10): "And I said: I am the Lord your God, fear not the gods of the Amorrhites, in whose land you dwell. And you would not hear my voice.",
    },
    "1Kgs": {},
    "2Kgs": {},
    "1Chr": {},
    "2Chr": {},
    "Ezra": {},
    "Neh": {},
    "Tob": {},
    "Jdt": {},
    "Esth": {},
    "Job": {
        (32, 18): 'For I am full of matter to speak of, and the spirit of my bowels straiteneth me.',
        (39, 34): 'What can I answer, who hath spoken inconsiderately? I will lay my hand upon my mouth.',
    },
    "Ps": {
        (15, 10): 'Because thou wilt not leave my soul in hell; nor wilt thou give thy holy one to see corruption. Thou hast made known to me the ways of life, thou shalt fill me with joy with thy countenance: at thy right hand are delights even to the end.',
        (42, 5): 'To thee, O God my God, I will give praise upon the harp: why art thou sad, O my soul? and why dost thou disquiet me? Hope in God, for I will still give praise to him: the salvation of my countenance, and my God.',
        (72, 5): 'They are not in the labour of men: neither shall they be scourged like other men.',
        (72, 6): 'Therefore pride hath held them fast: they are covered with their iniquity and their wickedness.',
        (125, 6): 'Going they went and wept, casting their seeds. But coming they shall come with joyfulness, carrying their sheaves.',
        (127, 3): 'Thy wife as a fruitful vine, on the sides of thy house. Thy children as olive plants, round about thy table.',
        (135, 26): 'Give glory to the God of heaven: for his mercy endureth for ever. Give glory to the Lord of lords: for his mercy endureth for ever.',
        (141, 4): 'When my spirit failed me, then thou knewest my paths. In this way wherein I walked, they have hidden a snare for me.',
        (144, 13): 'Thy kingdom is a kingdom of all ages: and thy dominion endureth throughout all generations. The Lord is faithful in all his words: and holy in all his works.',
    },
    "Prov": {},
    "Eccl": {},
    "Song": {},
    "Wis": {},
    "Sir": {},
    "Isa": {
        (5, 1): 'I will sing to my beloved the canticle of my cousin concerning his vineyard. My beloved had a vineyard on a hill in a fruitful place.',
        (5, 2): 'And he fenced it in, and picked the stones out of it, and planted it with the choicest vines, and built a tower in the midst thereof, and set up a winepress therein: and he looked that it should bring forth grapes, and it broutht forth wild grapes.',
        (5, 3): 'And now, O ye inhabitants of Jerusalem, and ye men of Juda, judge between me and my vineyard.',
        (5, 4): 'What is there that I ought to do more to my vineyard, that I have not done to it?',
        (5, 5): 'And now I will shew you what I will do to my vineyard. I will take away the hedge thereof, and it shall be wasted: I will break down the wall thereof, and it shall be trodden down.',
        (5, 6): 'And I will make it desolate: it shall not be pruned, and it shall not be digged: but briers and thorns shall come up: and I will command the clouds to rain no rain upon it.',
        (5, 7): 'For the vineyard of the Lord of hosts is the house of Israel: and the man of Juda, his pleasant plant: and I looked that he should do judgment, and behold iniquity: and do justice, and behold a cry.',
        (5, 8): 'Woe to you that join house to house and lay field to field, even to the end of the place: shall you alone dwell in the midst of the earth?',
        (5, 9): 'These things are in my ears, saith the Lord of hosts: unless many great and fair houses shall become desolate, without an inhabitant.',
        (5, 10): 'For ten acres of vineyard shall yield one little measure, and thirty bushels of seed shall yield three bushels.',
        (22, 25): 'In that day, saith the Lord of hosts, shall the peg be removed, that was fastened in the sure place: and it shall be broken and shall fall: and that which hung thereon, shall perish, because the Lord hath spoken it.',
        (25, 1): 'O Lord, thou art my God, I will exalt thee, and give glory to thy name: for thou hast done wonderful things, thy designs of old faithful, amen.',
        (25, 2): 'For thou hast reduced the city to a heap, the strong city to ruin, the house of strangers, to be no city, and to be no more built up for ever.',
        (25, 3): 'Therefore shall a strong people praise thee, the city of mighty nations shall fear thee.',
        (25, 4): 'Because thou hast been a strength to the poor, a strength to the needy in his distress: a refuge from the whirlwind, a shadow from the heat. For the blast of the mighty is like a whirlwind beating against a wall.',
        (25, 5): 'Thou shalt bring down the tumult of strangers, as heat in thirst: and as with heat under a burning cloud, thou shalt make the branch of the mighty to wither away.',
        (25, 6): 'And the Lord of hosts shall make unto all people in this mountain, a feast of fat things, a feast of wine, of fat things full of marrow, of wine purified from the lees.',
        (25, 7): 'And he shall destroy in this mountain the face of the bond with which all people were tied, and the web that he began over all nations.',
        (25, 8): 'He shall cast death down headlong for ever: and the Lord God shall wipe away tears from every face, and the reproach of his people he shall take away from off the whole earth: for the Lord hath spoken it.',
        (25, 9): 'And they shall say in that day: Lo, this is our God, we have waited for him, and he will save us: this is the Lord, we have patiently waited for him, we shall rejoice and be joyfull in his salvation.',
        (25, 10): 'For the hand of the Lord shall rest in this mountain: and Moab shall be trodden down under him, as straw is broken in pieces with the wain.',
        (45, 23): 'I have sworn by myself, the word of justice shall go out of my mouth, and shall not return: For every knee shall be bowed to me, and every tongue shall swear.',
    },
    "Jer": {},
    "Lam": {},
    "Bar": {},
    "Ezek": {},
    "Dan": {}, "Hos": {}, "Joel": {}, "Amos": {}, "Obad": {}, "Jonah": {}, "Mic": {}, "Nah": {}, "Hab": {}, "Zeph": {}, "Hag": {}, "Zech": {}, "Mal": {}, "1Macc": {}, "2Macc": {},
    "Matt": {
        (12, 42): 'The queen of the south shall rise in judgment with this generation, and shall condemn it: because she came from the ends of the earth to hear the wisdom of Solomon, and behold a greater than Solomon here.',
        (12, 43): 'And when an unclean spirit is gone out of a man he walketh through dry places seeking rest, and findeth none.',
    },
    "Mark": {},
    "Luke": {},
    "John": {
        (15, 1): 'I am the true vine; and my Father is the husbandman.',
        (15, 2): 'Every branch in me, that beareth not fruit, he will take away: and every one that beareth fruit, he will purge it, that it may bring forth more fruit.',
        (15, 3): 'Now you are clean by reason of the word, which I have spoken to you.',
        (15, 4): 'Abide in me, and I in you. As the branch cannot bear fruit of itself, unless it abide in the vine, so neither can you, unless you abide in me.',
        (15, 5): 'I am the vine: you the branches: he that abideth in me, and I in him, the same beareth much fruit: for without me you can do nothing.',
        (15, 6): 'If any one abide not in me, he shall be cast forth as a branch, and shall wither, and they shall gather him up, and cast him into the fire, and he burneth.',
        (15, 7): 'If you abide in me, and my words abide in you, you shall ask whatever you will, and it shall be done unto you.',
        (15, 8): 'In this is my Father glorified; that you bring forth very much fruit, and become my disciples.',
        (15, 9): 'As the Father hath loved me, I also have loved you. Abide in my love.',
    },
    "Acts": {},
    "1Cor": {},
    "2Cor": {},
    "Gal": {},
    "Eph": {},
    "Phil": {},
    "Col": {},
    "1Thess": {
        (2, 6): "Nor sought we glory of men, neither of you, nor of others.",
        (2, 7): "Whereas we might have been burdensome to you, as the apostles of Christ: but we became little ones in the midst of you, as if a nurse should cherish her children:",
        (5, 5): "For all you are the children of light, and children of the day: we are not of the night, nor of darkness.",
        (5, 6): "Therefore, let us not sleep, as others do; but let us watch, and be sober.",
    },
    "2Thess": {},
    "1Tim": {},
    "2Tim": {},
    "Titus": {},
    "Phlm": {},
    "Heb": {
        (11, 14): "For they that say these things, do signify that they seek a country.",
        (11, 15): "And truly if they had been mindful of that from whence they came out, they had doubtless time to return.",
    },
    "Jas": {},
    "1Pet": {},
    "2Pet": {},
    "1John": {},
    "2John": {},
    "3John": {},
    "Jude": {},
    "Rev": {},
    "Rom": {
        (9, 1): 'I speak the truth in Christ, I lie not, my conscience bearing me witness in the Holy Ghost:',
        (9, 2): 'That I have great sadness, and continual sorrow in my heart.',
        (9, 3): 'For I wished myself to be an anathema from Christ, for my brethren, who are my kinsmen according to the flesh,',
        (9, 4): 'Who are Israelites, to whom belongeth the adoption as of children, and the glory, and the testament, and the giving of the law, and the service of God, and the promises:',
        (9, 5): 'Whose are the fathers, and of whom is Christ, according to the flesh, who is over all things, God blessed for ever. Amen.',
        (9, 6): 'Not as though the word of God hath miscarried. For all are not Israelites that are of Israel:',
        (9, 7): 'Neither are all they that are the seed of Abraham, children; but in Isaac shall thy seed be called:',
        (9, 8): 'That is to say, not they that are the children of the flesh, are the children of God; but they, that are the children of the promise, are accounted for the seed.',
        (9, 9): 'For this is the word of promise: According to this time will I come; and Sara shall have a son.',
        (11, 1): 'I say then: Hath God cast away his people? God forbid. For I also am an Israelite of the seed of Abraham, of the tribe of Benjamin.',
        (11, 2): 'God hath not cast away his people, which he foreknew. Know you not what the scripture saith of Elias; how he calleth on God against Israel?',
        (11, 3): 'Lord, they have slain thy prophets, they have dug down thy altars; and I am left alone, and they seek my life.',
        (11, 4): 'But what saith the divine answer to him? I have left me seven thousand men, that have not bowed their knees to Baal.',
        (11, 5): 'Even so then at this present time also, there is a remnant saved according to the election of grace.',
        (11, 6): 'And if by grace, it is not now by works: otherwise grace is no more grace.',
        (11, 7): 'What then? That which Israel sought, he hath not obtained: but the election hath obtained it; and the rest have been blinded.',
        (11, 8): 'As it is written: God hath given them the spirit of insensibility; eyes that they should not see; and ears that they should not hear, until this present day.',
        (11, 9): 'And David saith: Let their table be made a snare, and a trap, and a stumbling block, and a recompense unto them.',
    },
}

# Biblical Latin curated glosses — force correct primary for high-freq / false Whitaker.
# UI policy: Possible sense(s); Gloss ≠ verse translation.
def _cur(primary: str, senses: list[str], note: str | None = None) -> dict:
    return {
        "primary": primary,
        "senses": senses,
        "source": "curated Biblical Latin (Genesis POC)",
        "definition": "; ".join(senses),
        "note": note
        or "Curated for Biblical Latin; Gloss ≠ verse translation. Prefer over naive DICTLINE stem.",
    }


CURATED_GLOSS_DEFS: dict[str, dict] = {
    # Blocker false Whitaker hits
    "deus": _cur("God / deity", ["God", "deity", "divine being"], "Biblical noun Deus (not Whitaker deut/misuse)."),
    "dei": _cur("of God / God's", ["of God", "God's", "divine (gen.)"], "Genitive of Deus."),
    "deo": _cur("to/for God", ["to God", "for God", "by God (abl.)"]),
    "deum": _cur("God (acc.)", ["God (accusative)", "deity"]),
    "dominus": _cur("Lord / master", ["Lord", "master", "owner (m.)"], "Biblical Dominus — not domina/mistress."),
    "domine": _cur("O Lord / master (voc.)", ["O Lord", "master (vocative)"]),
    "domini": _cur("of the Lord / master's", ["of the Lord", "of the master", "lords (nom. pl.)"]),
    "domino": _cur("to/for the Lord", ["to the Lord", "for/by the master"]),
    "dominum": _cur("the Lord / master (acc.)", ["the Lord (acc.)", "master (acc.)"]),
    "sum": _cur("to be (I am)", ["I am", "to be (1sg present)"], "Irregular esse — not summus/highest or sumo."),
    "es": _cur("you are", ["you are (2sg)", "to be"]),
    "est": _cur("is / there is", ["is", "there is", "he/she/it is"], "esse 3sg — not Whitaker miss."),
    "sumus": _cur("we are", ["we are"]),
    "estis": _cur("you (pl.) are", ["you are (pl.)"]),
    "sunt": _cur("are / there are", ["are", "there are", "they are"]),
    "eram": _cur("I was", ["I was", "I used to be"]),
    "eras": _cur("you were", ["you were"]),
    "erat": _cur("was / there was", ["was", "there was", "he/she/it was"]),
    "erant": _cur("were / there were", ["were", "there were"]),
    "fui": _cur("I have been / I was", ["I was", "I have been"]),
    "fuit": _cur("was / has been", ["was", "has been", "he/she/it was"]),
    "fuerunt": _cur("were / have been", ["were", "have been"]),
    "esse": _cur("to be", ["to be", "exist"]),
    "ejus": _cur("his / her / its", ["his", "her", "its", "of him/her/it"], "is/ea/id gen. — not ejuro/abjure."),
    "eius": _cur("his / her / its", ["his", "her", "its", "of him/her/it"]),
    # Must-list stubs (surface forms)
    "ait": _cur("says / said (defective)", ["says", "said", "he/she says"]),
    "dixit": _cur("he/she said", ["said", "spoke", "declared"]),
    "dixitque": _cur("and he/she said", ["and said", "and spoke"]),
    "genuit": _cur("he begot / fathered", ["begot", "fathered", "brought forth"]),
    "eum": _cur("him / it (acc.)", ["him", "it (m./n. acc.)", "that one"]),
    "te": _cur("you (acc./abl. sg.)", ["you (sg.)", "thee"]),
    "mihi": _cur("to/for me", ["to me", "for me", "me (dat.)"]),
    "vocavit": _cur("he/she called", ["called", "named", "summoned"]),
    "vidit": _cur("he/she saw", ["saw", "beheld"]),
    "fecit": _cur("he/she made / did", ["made", "did", "performed"]),
    "creavit": _cur("he/she created", ["created", "brought into being"]),
    "fiat": _cur("let it be / may it happen", ["let it be done", "may it be", "let there be"]),
    "benedixit": _cur("he/she blessed", ["blessed", "spoke well of"]),
    "posuit": _cur("he/she placed / put", ["placed", "put", "set"]),
    "vocavitque": _cur("and he/she called", ["and called", "and named", "and summoned"]),
    "benedixitque": _cur("and he/she blessed", ["and blessed", "and spoke well of"]),
    # v0.1.2 ship-block closed-class / false Whitaker (Mahomes/Scriba)
    "et": _cur("and", ["and", "also", "even"], "Conjunction et — not eo/go/walk."),
    "in": _cur("in / into", ["in", "into", "on", "among"], "Preposition in — not fiber/sinew."),
    "ad": _cur("to / toward", ["to", "toward", "near", "at"], "Preposition ad — not Adam."),
    "de": _cur("of / from", ["of", "from", "about", "concerning"], "Preposition de — not Deus/God."),
    "super": _cur("above / over", ["above", "over", "upon", "concerning"], "Prep/adv super — not 'gods on high'."),
    "qui": _cur("who / which", ["who", "which", "that (rel.)"], "Relative qui — not queo/be able."),
    "mei": _cur(
        "my / of me",
        ["my", "of me", "mine (gen.)"],
        "Genitive of meus/ego — NOT meiō/urinate. Unshippable if wrong.",
    ),
    "mi": _cur(
        "my / me (voc./dat.)",
        ["my (voc.)", "to me", "me"],
        "Vocative meus (domine mi) / dat. ego — NOT mingō/urinate. Unshippable if wrong.",
    ),
    "ubi": _cur("where", ["where", "when", "whenever"], "Adverb/conj ubi — not Ubii tribe."),
    "num": _cur(
        "whether / interrogative",
        ["whether", "surely not?", "really?"],
        "Interrogative particle — not Numerius.",
    ),
    "vita": _cur("life", ["life", "livelihood", "manner of life"], "Noun vita — not vit rim."),
    "vitae": _cur(
        "of life / lives",
        ["of life", "lives", "life (gen./dat./nom.pl.)"],
        "vita declined — not vit rim.",
    ),
    "lux": _cur(
        "light",
        ["light", "daylight", "day"],
        "Gen.1.3 Fiat lux — noun lux/lucis, not luxury/sprain.",
    ),
    # v0.1.3: declined meus-family (block w:mei urinate) + interrogative quis
    "meus": _cur(
        "my / mine",
        ["my", "mine", "my own"],
        "Possessive adjective meus — NOT meiō/mingō urinate. Unshippable if wrong.",
    ),
    "mea": _cur(
        "my / mine (f.)",
        ["my", "mine", "my (f.)"],
        "meus-family (f.) — NOT urinate.",
    ),
    "meum": _cur(
        "my / mine (n./acc.)",
        ["my", "mine", "my (n./acc.)"],
        "meus-family — NOT urinate.",
    ),
    "meae": _cur(
        "my / of my (f.)",
        ["my", "of my", "mine (f. gen./dat./nom.pl.)"],
        "meus-family — NOT urinate.",
    ),
    "meo": _cur(
        "to/for/by my",
        ["to my", "for my", "by/with my (m./n.)"],
        "meus-family — NOT urinate.",
    ),
    "meam": _cur(
        "my (f. acc.)",
        ["my (f. acc.)", "mine"],
        "meus-family — NOT urinate.",
    ),
    "meos": _cur(
        "my (m. pl. acc.)",
        ["my (m. pl.)", "mine"],
        "meus-family — NOT urinate.",
    ),
    "meas": _cur(
        "my (f. pl. acc.)",
        ["my (f. pl.)", "mine"],
        "meus-family — NOT urinate.",
    ),
    "meorum": _cur(
        "of my (m./n. pl.)",
        ["of my", "of mine", "my (gen. pl.)"],
        "meus-family — NOT urinate.",
    ),
    "mearum": _cur(
        "of my (f. pl.)",
        ["of my", "of mine", "my (f. gen. pl.)"],
        "meus-family — NOT urinate.",
    ),
    "meis": _cur(
        "my / mine",
        ["my", "mine", "with/from/to my (dat./abl. pl.)"],
        "Gen.2.23 ossibus meis + all Genesis meis — meus-family dat./abl. pl. NEVER meiō/urinate.",
    ),
    "quis": _cur(
        "who?",
        ["who?", "who", "anyone/someone (indef.)"],
        "Gen.3.11 Quis enim — interrogative quis, NOT qui ADV how?.",
    ),
    # v0.1.4: illud/ille-family (block illūdō sexual) + manus-family (block maneō sexual overnight)
    "illud": _cur(
        "that / it",
        ["that", "it", "that thing (n. nom./acc.)"],
        "Gen.3.3 ne tangeremus illud — demonstrative ille/illud, NEVER illūdō mock/sexual. Unshippable if wrong.",
    ),
    "ille": _cur(
        "that (m.)",
        ["that", "he", "that one (m.)"],
        "Demonstrative ille — NOT illūdō mock/sexual.",
    ),
    "illa": _cur(
        "that (f./n.pl.)",
        ["that", "she", "those (n. pl.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "illum": _cur(
        "that / him (m. acc.)",
        ["that", "him", "that one (m. acc.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "illam": _cur(
        "that / her (f. acc.)",
        ["that", "her", "that one (f. acc.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "illius": _cur(
        "of that / his / her / its",
        ["of that", "his", "her", "its (gen.)"],
        "Demonstrative ille gen. — NOT illūdō.",
    ),
    "illi": _cur(
        "to that / those (m.)",
        ["to that", "to him", "those (m. nom. pl.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "illo": _cur(
        "by/with that (abl.)",
        ["by that", "with that", "from that (m./n. abl.)"],
        "Demonstrative ille abl. — NOT ADV illo/thither alone; NOT illūdō.",
    ),
    "illis": _cur(
        "to/for/by those",
        ["to those", "for those", "by/with those (dat./abl. pl.)"],
        "Demonstrative ille-family — NOT illidō strike; NOT illūdō.",
    ),
    "illos": _cur(
        "those (m. acc. pl.)",
        ["those", "them (m. acc.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "illas": _cur(
        "those (f. acc. pl.)",
        ["those", "them (f. acc.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "illae": _cur(
        "those (f. nom. pl.)",
        ["those", "they (f.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "illorum": _cur(
        "of those (m./n.)",
        ["of those", "their (m./n. gen. pl.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "illarum": _cur(
        "of those (f.)",
        ["of those", "their (f. gen. pl.)"],
        "Demonstrative ille-family — NOT illūdō.",
    ),
    "manus": _cur(
        "hand",
        ["hand", "fist", "band/troop"],
        "Noun manus — NEVER maneō remain/spend the night (sexual). Unshippable if wrong.",
    ),
    "manum": _cur(
        "hand (acc.)",
        ["hand (acc.)", "hand"],
        "Gen.3.22 mittat manum — manus acc. NEVER maneō remain/sexual overnight. Unshippable if wrong.",
    ),
    "manu": _cur(
        "by/with the hand (abl.)",
        ["by hand", "with the hand", "hand (abl.)"],
        "manus abl. — NEVER maneō.",
    ),
    "manui": _cur(
        "to/for the hand (dat.)",
        ["to the hand", "for the hand", "hand (dat.)"],
        "manus dat. — NEVER maneō.",
    ),
    "manibus": _cur(
        "hands (dat./abl. pl.)",
        ["hands", "by/with hands", "to hands"],
        "manus dat./abl. pl. — NEVER maneō.",
    ),
    "manuum": _cur(
        "of hands (gen. pl.)",
        ["of hands", "hands (gen. pl.)"],
        "manus gen. pl. — NEVER maneō.",
    ),
    # v0.1.5: Adam proper name (block w:adam / adamō lust)
    "adam": _cur(
        "Adam",
        ["Adam", "Adam (first man)", "proper name"],
        "All Genesis Adam — proper name Adam. NEVER adamō/w:adam fall in love/lust with. Unshippable if wrong.",
    ),
    # Adæ is dative of Adam (block w:adar plow carefully)
    "adae": {
        "primary": "to/for Adam (dat.)",
        "senses": ["to/for Adam (dat.)"],
        "source": "curated Biblical Latin (Genesis POC)",
        "definition": "Adam; dat. sg.",
        "note": "Adæ — dative of Adam.",
    },
    # v0.1.7: terra NOUN family → earth/land (block w:terr / terreō frighten)
    # Do NOT fold: terror/terroris; terreō verb forms (terret…); terrestris.
    "terra": _cur(
        "earth / land",
        ["earth", "land", "ground", "country"],
        "Noun terra — NEVER terreō/w:terr frighten/terrify/terror. Unshippable if wrong.",
    ),
    "terram": _cur(
        "earth / land (acc.)",
        ["earth (acc.)", "land (acc.)", "ground"],
        "Gen.1.1 cælum et terram — terra acc. NEVER terreō/w:terr frighten. Unshippable if wrong.",
    ),
    "terrae": _cur(
        "of/to the earth / lands",
        ["of the earth", "to the earth", "lands (nom. pl.)", "earth (gen./dat.)"],
        "terra gen./dat./nom.pl. (incl. terræ) — NEVER terreō. Unshippable if frighten.",
    ),
    "terras": _cur(
        "lands (acc. pl.)",
        ["lands", "earths (acc. pl.)"],
        "terra acc. pl. — NEVER terreō/w:terr.",
    ),
    "terris": _cur(
        "lands (dat./abl. pl.)",
        ["lands", "by/with/from lands", "to lands"],
        "terra dat./abl. pl. — NEVER terreō. Covers terrisque (Gen.10.20).",
    ),
    "terrarum": _cur(
        "of lands (gen. pl.)",
        ["of lands", "of the earth (gen. pl.)"],
        "terra gen. pl. — NEVER terreō. Family completeness (no bare form in Genesis).",
    ),

    # v0.1.8 Wave 2 SHIP_BLOCK — surface families prefer N sense (Mahomes/Scriba)
    # 1) caelum family → heaven(s) (block w:caeli beer)
    "caelum": _cur(
        "heaven / sky",
        ["heaven", "sky", "heavens"],
        "Noun caelum — NEVER caeli beer. Unshippable if beer.",
    ),
    "caeli": _cur(
        "of heaven / heavens",
        ["of heaven", "heavens", "heaven (gen./nom.pl.)"],
        "Gen.1.14+ cæli/caeli — caelum gen./nom.pl. NEVER w:caeli beer. Unshippable if beer.",
    ),
    "caelo": _cur(
        "in/from heaven (abl./dat.)",
        ["in heaven", "from heaven", "to heaven", "heaven (abl./dat.)"],
        "caelum abl./dat. — NEVER beer.",
    ),
    "caelos": _cur(
        "heavens (acc. pl.)",
        ["heavens", "skies (acc. pl.)"],
        "caelum acc. pl. — NEVER beer.",
    ),
    "caelis": _cur(
        "heavens (dat./abl. pl.)",
        ["heavens", "in/from heavens"],
        "caelum dat./abl. pl. — NEVER beer.",
    ),
    "caelorum": _cur(
        "of the heavens (gen. pl.)",
        ["of the heavens", "of heaven (gen. pl.)"],
        "caelum gen. pl. — NEVER beer.",
    ),
    # 2) dies family → day (block w:dies diesis/quarter tone)
    "dies": _cur(
        "day",
        ["day", "daylight", "daytime"],
        "Noun dies — NEVER diesis/quarter tone (w:dies). Unshippable if quarter/diesis.",
    ),
    "die": _cur(
        "on/in the day (abl.)",
        ["on the day", "in the day", "day (abl.)"],
        "dies abl. — NEVER diesis. Unshippable if quarter/diesis.",
    ),
    "diem": _cur(
        "day (acc.)",
        ["day (acc.)", "day"],
        "dies acc. — NEVER diesis.",
    ),
    "diei": _cur(
        "of the day (gen.)",
        ["of the day", "day (gen./dat.)"],
        "dies gen./dat. — NEVER diesis.",
    ),
    "diebus": _cur(
        "days (dat./abl. pl.)",
        ["days", "in/on the days", "to the days"],
        "dies dat./abl. pl. — NEVER diesis.",
    ),
    "dierum": _cur(
        "of days (gen. pl.)",
        ["of days", "days (gen. pl.)"],
        "dies gen. pl. — NEVER diesis. Covers dierumque.",
    ),
    # 3) lux declined → light (lux already curated v0.1.2; block grove/luxury)
    "lucem": _cur(
        "light (acc.)",
        ["light (acc.)", "light", "daylight"],
        "lux acc. Gen.1.4–5 — NEVER w:luc grove; NOT luxury. Unshippable if grove.",
    ),
    "lucis": _cur(
        "of light (gen.)",
        ["of light", "light (gen.)"],
        "lux gen. — NEVER grove/luxury.",
    ),
    "luce": _cur(
        "by/with light (abl.)",
        ["by light", "with light", "light (abl.)"],
        "lux abl. — NEVER grove/luxury. Do NOT fold luceant/lucerent (shine V).",
    ),
    "luci": _cur(
        "to/for light (dat.)",
        ["to light", "for light", "light (dat.)"],
        "lux dat. — NEVER grove/luxury.",
    ),
    # 4) aqua family → water(s) (block w:aqu fetch-water V); NOT aquilo north
    "aqua": _cur(
        "water",
        ["water", "waters", "a water"],
        "Noun aqua — NEVER aquor fetch/bring water. Unshippable if fetch.",
    ),
    "aquae": _cur(
        "of water / waters",
        ["of water", "waters", "water (gen./dat./nom.pl.)"],
        "aqua declined — NEVER fetch-water V.",
    ),
    "aquam": _cur(
        "water (acc.)",
        ["water (acc.)", "water"],
        "aqua acc. — NEVER fetch-water V.",
    ),
    "aquas": _cur(
        "waters (acc. pl.)",
        ["waters", "water (acc. pl.)"],
        "aqua acc. pl. Gen.1.2+ — NEVER fetch-water V.",
    ),
    "aquarum": _cur(
        "of waters (gen. pl.)",
        ["of waters", "of water (gen. pl.)"],
        "aqua gen. pl. — NEVER fetch-water V.",
    ),
    "aquis": _cur(
        "waters (dat./abl. pl.)",
        ["waters", "in/by/from waters", "to waters"],
        "aqua dat./abl. pl. — NEVER fetch-water V.",
    ),
    # 5) tenebrae family → darkness N (block darken V; not teneō hold)
    "tenebrae": _cur(
        "darkness",
        ["darkness", "gloom", "shadows"],
        "Noun tenebrae — NEVER tenebrō darken V; NOT teneō hold. Unshippable if darken/hold.",
    ),
    "tenebras": _cur(
        "darkness (acc. pl.)",
        ["darkness", "darkness (acc.)", "gloom"],
        "tenebrae acc. — NEVER darken V; NOT teneō.",
    ),
    "tenebris": _cur(
        "in/from darkness (dat./abl. pl.)",
        ["in darkness", "from darkness", "darkness (dat./abl.)"],
        "tenebrae dat./abl. — NEVER darken V; NOT teneō.",
    ),
    "tenebrarum": _cur(
        "of darkness (gen. pl.)",
        ["of darkness", "darkness (gen. pl.)"],
        "tenebrae gen. pl. — NEVER darken V.",
    ),
    # 6) facies N → face (faciam/faciat/faciens stay make V). Prefer N on these surfaces.
    "faciem": _cur(
        "face",
        ["face", "countenance", "surface/face (of)"],
        "Noun facies acc. Gen.1.2+ — NEVER faciō make/build. faciam etc. stay make. Unshippable if make.",
    ),
    "facie": _cur(
        "face (abl.)",
        ["face (abl.)", "from the face", "countenance"],
        "facies abl. — NEVER faciō make. Prefer N.",
    ),
    "facies": _cur(
        "face",
        ["face", "countenance", "appearance"],
        "Noun facies — prefer N face (Gen.4.6, 40.7). Faciō 2sg fut. (Gen.6.14–16, 18.29, etc.) via verse-context override curated:facies_make. Unshippable if make as sole primary here.",
    ),
    "facies_make": _cur(
        "you will make",
        ["you will make", "you will do", "faciō 2sg future"],
        "Verse-context: Gen.6.14–16 / 18.25 / 18.29 / 20.13 / 21.23 / 47.29 facies = faciō 2sg fut. "
        "Default surface curated:facies stays face N. Mirror Ada Gen.4.23 pattern. Unshippable if face on these verses.",
    ),
    # 7) anima family → soul/living being (NOT animus mind); do not fold animant/animal/animadvert*
    "anima": _cur(
        "soul / living being",
        ["soul", "living being", "life", "breath"],
        "Noun anima — NEVER animus mind as primary. Biblical living soul. Unshippable if mind-only.",
    ),
    "animam": _cur(
        "soul / living being (acc.)",
        ["soul (acc.)", "living being", "life"],
        "anima acc. Gen.1.21+ — NEVER mind-only animus.",
    ),
    "animae": _cur(
        "of the soul / living beings",
        ["of the soul", "living beings", "soul (gen./dat./nom.pl.)"],
        "anima declined — NEVER mind-only.",
    ),
    "animas": _cur(
        "souls / living beings (acc. pl.)",
        ["souls", "living beings", "lives (acc. pl.)"],
        "anima acc. pl. — NEVER mind-only.",
    ),
    "animarum": _cur(
        "of souls / living beings (gen. pl.)",
        ["of souls", "of living beings", "souls (gen. pl.)"],
        "anima gen. pl. — NEVER mind-only.",
    ),
    "animo": _cur(
        "soul / spirit (dat./abl.)",
        ["soul", "spirit", "living being (dat./abl.)"],
        "Prefer anima/spirit sense — NOT mind-only animus. Do not fold animadvert*.",
    ),
    "animis": _cur(
        "souls / spirits (dat./abl. pl.)",
        ["souls", "spirits", "living beings (dat./abl. pl.)"],
        "Prefer soul/living being — NOT mind-only.",
    ),
    "animum": _cur(
        "soul / spirit (acc.)",
        ["soul", "spirit", "heart (acc.)"],
        "Prefer soul/spirit over Whitaker animus mind-only (Gen.26.35). Unshippable if mind-only.",
    ),
    # 8) imago / species / stella
    "imaginem": _cur(
        "image",
        ["image", "likeness", "copy"],
        "Noun imago acc. Gen.1.26–27 — NEVER imaginor imagine V. Unshippable if imagine.",
    ),
    "imago": _cur(
        "image",
        ["image", "likeness", "copy"],
        "Noun imago — NEVER imagine V.",
    ),
    "imagine": _cur(
        "image (abl.)",
        ["image (abl.)", "likeness"],
        "imago abl. — NEVER imagine V.",
    ),
    "species": _cur(
        "kind / species",
        ["kind", "species", "sort", "appearance"],
        "Noun species Gen.1.21+ — NEVER speciō look-at V. Unshippable if look.",
    ),
    "speciem": _cur(
        "kind / appearance (acc.)",
        ["kind (acc.)", "species", "appearance"],
        "species acc. Gen.1.12 — NEVER look-at V.",
    ),
    "stella": _cur(
        "star",
        ["star", "planet", "constellation"],
        "Noun stella — NEVER stellō set-with-stars V.",
    ),
    "stellas": _cur(
        "stars (acc. pl.)",
        ["stars", "stars (acc. pl.)"],
        "stella acc. pl. Gen.1.16+ — NEVER stellō set/furnish with stars. Unshippable if set/furnish.",
    ),
    "stellae": _cur(
        "of the star / stars",
        ["of the star", "stars", "star (gen./dat./nom.pl.)"],
        "stella declined — NEVER stellō V.",
    ),
    "stellis": _cur(
        "stars (dat./abl. pl.)",
        ["stars", "with/from stars"],
        "stella dat./abl. pl. — NEVER stellō V.",
    ),
    "stellarum": _cur(
        "of stars (gen. pl.)",
        ["of stars", "stars (gen. pl.)"],
        "stella gen. pl. — NEVER stellō V.",
    ),

    # v0.1.9 Wave 3 SHIP_BLOCK — pronouns (Mahomes/Scriba; Wave 2 CLEAR)
    # Core blockers
    "tibi": _cur(
        "to/for you",
        ["to you", "for you", "you (dat. sg.)"],
        "Dative of tu — NEVER tibi flute/pipe. Unshippable if flute/pipe.",
    ),
    "ei": _cur(
        "to/for him/her",
        ["to him", "to her", "for him/her", "him/her (dat.)"],
        "Dative of is/ea/id — NEVER interjection Ah!/Woe!. Unshippable if Ah/Woe/alas.",
    ),
    # is/ea/id pronoun mess (cheap add-ons)
    "eos": _cur(
        "them (m. acc. pl.)",
        ["them", "those (m. acc. pl.)", "them (m.)"],
        "Acc. pl. of is — NEVER Eos dawn. Unshippable if dawn.",
    ),
    "eis": _cur(
        "to/for them",
        ["to them", "for them", "by/with them (dat./abl. pl.)"],
        "Dat./abl. pl. of is/ea/id — pronoun, not Whitaker miss.",
    ),
    "ea": _cur(
        "she / that (f.) / them (n.)",
        ["she", "that (f.)", "them (n. nom./acc. pl.)", "by that (abl.)"],
        "is/ea/id feminine / n.pl. — Biblical pronoun.",
    ),
    "eas": _cur(
        "them (f. acc. pl.)",
        ["them", "those (f. acc. pl.)", "them (f.)"],
        "Acc. pl. f. of is/ea/id — Biblical pronoun.",
    ),
    # Mahomes extras / cheap stubs filled
    "suas": _cur(
        "his/her/their own (f. pl.)",
        ["his own", "her own", "their own", "own (f. pl. acc.)"],
        "Possessive suus f.pl. (Gen.1.21 species suas) — NEVER suadeō urge/recommend or suāsus advice. Unshippable if urge/advice.",
    ),
    "suum": _cur(
        "his/her/its/their own",
        ["his own", "her own", "its own", "their own", "own (n./m. acc.)"],
        "Possessive suus — Biblical pronoun/adj.",
    ),
    "eam": _cur(
        "her / it (f. acc.)",
        ["her", "it (f. acc.)", "that one (f. acc.)"],
        "Acc. f. of is/ea/id — Biblical pronoun.",
    ),
    "hoc": _cur(
        "this",
        ["this", "this thing (n. nom./acc.)", "by this (abl.)"],
        "Demonstrative hic/hoc — Biblical pronoun. NOT hockey.",
    ),
    "vobis": _cur(
        "to/for you (pl.)",
        ["to you (pl.)", "for you (pl.)", "you (dat./abl. pl.)"],
        "Dative/abl. of vos — Biblical pronoun.",
    ),

    # v0.1.10 Wave 4 SHIP_BLOCK — sum leftovers (Mahomes/Scriba; Wave 3 CLEAR)
    # Core blockers
    "sit": _cur(
        "let it be / may be",
        ["let it be", "may be", "may it be", "let there be (subj.)"],
        "esse 3sg present subjunctive — NEVER sinō allow/permit. Unshippable if allow/permit.",
    ),
    "erunt": _cur(
        "they will be",
        ["they will be", "will be (3pl)", "there will be"],
        "esse 3pl future — NEVER eruō pluck/dig/root up. Unshippable if pluck/dig.",
    ),
    "essem": _cur(
        "I were / I might be",
        ["I were", "I might be", "I would be (1sg impf. subj.)"],
        "esse 1sg imperfect subjunctive — NEVER edō/ess- eat/consume. Unshippable if eat.",
    ),
    "esses": _cur(
        "you were / you might be",
        ["you were", "you might be", "you would be (2sg impf. subj.)"],
        "esse 2sg imperfect subjunctive — NEVER edō/ess- eat/consume. Unshippable if eat.",
    ),
    "esset": _cur(
        "were / might be",
        ["were", "might be", "would be", "he/she/it were (3sg impf. subj.)"],
        "esse 3sg imperfect subjunctive — fill stub; NEVER edō eat.",
    ),
    "sint": _cur(
        "they may be",
        ["they may be", "may be (3pl)", "let them be"],
        "esse 3pl present subjunctive — NEVER sin CONJ but if. Unshippable if but if.",
    ),
    # Cheap add-ons — other broken sum/esse forms in Genesis
    "sim": _cur(
        "I may be",
        ["I may be", "I might be", "let me be (1sg subj.)"],
        "esse 1sg present subjunctive — NEVER sim- flatnosed/snub-nosed. Unshippable if flatnosed.",
    ),
    "sis": _cur(
        "you may be",
        ["you may be", "you might be", "be (2sg subj.)"],
        "esse 2sg present subjunctive — fill stub.",
    ),
    "simus": _cur(
        "we may be",
        ["we may be", "we might be", "let us be"],
        "esse 1pl present subjunctive — NEVER sim- flatnosed.",
    ),
    "sitis": _cur(
        "you (pl.) may be",
        ["you may be (pl.)", "you might be (pl.)", "be (2pl subj.)"],
        "esse 2pl present subjunctive — NEVER sitis thirst. Unshippable if thirst.",
    ),
    "essent": _cur(
        "they were / might be",
        ["they were", "they might be", "they would be (3pl impf. subj.)"],
        "esse 3pl imperfect subjunctive — NEVER essentō make real. Unshippable if make real.",
    ),
    "ero": _cur(
        "I will be",
        ["I will be", "I shall be"],
        "esse 1sg future — NEVER ero basket of reeds. Unshippable if basket.",
    ),
    "eris": _cur(
        "you will be",
        ["you will be", "you shall be (2sg fut.)"],
        "esse 2sg future — NEVER eris hedgehog. Unshippable if hedgehog.",
    ),
    "erit": _cur(
        "he/she/it will be",
        ["will be", "he/she/it will be", "there will be"],
        "esse 3sg future — fill stub.",
    ),
    "erimus": _cur(
        "we will be",
        ["we will be", "we shall be"],
        "esse 1pl future — fill stub.",
    ),
    "eritis": _cur(
        "you (pl.) will be",
        ["you will be (pl.)", "you shall be (pl.)"],
        "esse 2pl future — fill stub.",
    ),
    "fuerit": _cur(
        "will have been / may have been",
        ["will have been", "may have been", "has been (fut. perf./perf. subj.)"],
        "esse future perfect / perfect subjunctive 3sg — fill stub.",
    ),
    "fuerint": _cur(
        "will have been / may have been (pl.)",
        ["will have been (pl.)", "may have been (pl.)", "have been (3pl)"],
        "esse future perfect / perfect subjunctive 3pl — fill stub.",
    ),
    "fuisset": _cur(
        "had been / would have been",
        ["had been", "would have been", "might have been"],
        "esse pluperfect subjunctive 3sg — fill stub.",
    ),

    # v0.1.11 Wave 5 SHIP_BLOCK — proper names / false friends (Mahomes/Scriba; Wave 4 CLEAR)
    "sara": _cur(
        "Sarah",
        ["Sarah", "Sara (proper name)"],
        "Genesis Sara/Saram/Saræ — proper name Sarah. NEVER sar-/hoe. Unshippable if hoe.",
    ),
    "saram": _cur(
        "Sarah (acc.)",
        ["Sarah (acc.)", "Sara (acc.)", "Sarah"],
        "Acc. of Sara — NEVER sar-/hoe. Unshippable if hoe.",
    ),
    "sarae": _cur(
        "Sarah (gen./dat.)",
        ["Sarah (gen./dat.)", "of Sarah", "to/for Sarah", "Sarah"],
        "Gen./dat. of Sara (Saræ) — NEVER sar-/hoe. Unshippable if hoe.",
    ),
    "sarai": _cur(
        "Sarai",
        ["Sarai", "Sarai (proper name)", "Sarah (earlier name)"],
        "Genesis Sarai — proper name (later Sara/Sarah). Fill stub; never hoe.",
    ),
    "lot": _cur(
        "Lot",
        ["Lot", "Lot (proper name)"],
        "Genesis Lot — proper name. NEVER lot-/wash/bathe. Unshippable if wash.",
    ),
    "edom": _cur(
        "Edom",
        ["Edom", "Edom (proper name / place)"],
        "Genesis Edom — proper name/place (Esau). NEVER edom-/subdue. Unshippable if subdue.",
    ),
    "sex": _cur(
        "six",
        ["six", "6"],
        "Cardinal numeral sex — NEVER English 'sex'. Unshippable if sex.",
    ),
    "venit": _cur(
        "come / comes",
        ["come", "comes", "he/she/it comes", "came (hist. present)"],
        "veniō 3sg — NEVER vēnum īre / go for sale. Unshippable if go for sale / sold.",
    ),
    "venite": _cur(
        "come! (pl.)",
        ["come! (pl.)", "come ye", "come (2pl imp.)"],
        "veniō 2pl imperative — NEVER go for sale. Unshippable if go for sale.",
    ),
    "adamam": _cur(
        "Admah (place)",
        ["Admah (place)", "Adama", "Admah"],
        "Genesis Adamam — place-name Admah (Gen.10.19). NEVER adamō/lust. Kill lust primary. Unshippable if lust.",
    ),
    "adamae": _cur(
        "Admah (place, gen./dat.)",
        ["Admah (place)", "of Admah", "Adama (gen.)", "Admah"],
        "Genesis Adamæ — place-name Admah (Gen.14.2/14.8). NEVER adamō/lust. Kill lust primary. Unshippable if lust.",
    ),
    "bala": _cur(
        "Bala (proper name)",
        ["Bala", "Bala (proper name)", "Bilhah", "Bela"],
        "Genesis Bala/Balam/Balæ — proper name (Bilhah maid / place Bela). NEVER bal-/bleat. Unshippable if bleat.",
    ),
    "balam": _cur(
        "Bala (acc.)",
        ["Bala (acc.)", "Bilhah (acc.)", "Bala"],
        "Acc. of Bala/Bilhah — NEVER bal-/bleat. Unshippable if bleat.",
    ),
    "balae": _cur(
        "Bala (gen./dat.)",
        ["Bala (gen./dat.)", "of Bala", "Bilhah (gen.)", "Bela (gen.)"],
        "Gen./dat. Balæ — proper name (Bilhah / place Bela). NEVER bal-/bleat. Unshippable if bleat.",
    ),
    "her": _cur(
        "Her (proper name)",
        ["Her", "Her (proper name)", "Er"],
        "Genesis Her — proper name (Judah's son Er). NEVER haereō stick/adhere. Unshippable if stick/adhere.",
    ),
    "sale": _cur(
        "Sale (proper name)",
        ["Sale", "Sale (proper name)", "Salah"],
        "Genesis Sale — proper name (genealogy). NEVER sal-/leap/jump. Unshippable if leap.",
    ),
    "salem": _cur(
        "Salem (place)",
        ["Salem", "Salem (place)", "city of Salem"],
        "Genesis Salem — place-name (Melchizedek / Sichem). NEVER sal-/leap. Unshippable if leap.",
    ),

    # v0.1.12 Wave 6 SHIP_BLOCK — V-over-N mid pack prefer N (Mahomes/Scriba; Wave 5 CLEAR)
    # 1) domus → house (block w:dom / domō subdue). Do NOT fold Dominus/Domine.
    "domus": _cur(
        "house / household",
        ["house", "home", "household", "family"],
        "Noun domus — NEVER domō subdue/tame/master. Unshippable if subdue. Dominus/Domine stay Lord.",
    ),
    "domum": _cur(
        "house (acc.)",
        ["house (acc.)", "home", "household"],
        "domus acc. — NEVER domō subdue. Unshippable if subdue.",
    ),
    "domo": _cur(
        "from/in the house (abl.)",
        ["from the house", "in the house", "house (abl.)", "home"],
        "domus abl. — NEVER domō subdue V. Unshippable if subdue.",
    ),
    "domui": _cur(
        "to/for the house (dat.)",
        ["to the house", "for the household", "house (dat.)"],
        "domus dat. — NEVER domō subdue.",
    ),
    "domi": _cur(
        "at home (loc.)",
        ["at home", "in the house", "home (loc.)"],
        "domus locative — NEVER domō subdue. Not Domine (voc. Dominus).",
    ),
    "domos": _cur(
        "houses (acc. pl.)",
        ["houses", "homes (acc. pl.)"],
        "domus acc. pl. — NEVER domō subdue.",
    ),
    "domibus": _cur(
        "houses (dat./abl. pl.)",
        ["houses", "households", "in/from houses"],
        "domus dat./abl. pl. — NEVER domō subdue.",
    ),
    # 2) locus → place N (block locō place-as-verb)
    "locus": _cur(
        "place",
        ["place", "spot", "location", "site"],
        "Noun locus — NEVER locō place/put/station V. Unshippable if put/station as sole primary.",
    ),
    "locum": _cur(
        "place (acc.)",
        ["place (acc.)", "place", "spot"],
        "locus acc. Gen.1.9+ — NEVER locō place-V. Unshippable if put/station.",
    ),
    "loco": _cur(
        "in/from the place (abl./dat.)",
        ["in the place", "from the place", "place (abl./dat.)", "instead of (adv. sense)"],
        "locus abl./dat. — prefer place N; NEVER locō place-V as primary.",
    ),
    "loci": _cur(
        "of the place / places",
        ["of the place", "places", "place (gen./nom.pl.)"],
        "locus gen./nom.pl. — NEVER locō place-V.",
    ),
    "locis": _cur(
        "places (dat./abl. pl.)",
        ["places", "in/from places"],
        "locus dat./abl. pl. — NEVER locō place-V.",
    ),
    # 3) servus → servant N (block serviō serve-V). Includes servam maidservant.
    "servus": _cur(
        "servant / slave",
        ["servant", "slave", "bondman"],
        "Noun servus — NEVER serviō serve V. Unshippable if serve as sole primary.",
    ),
    "servum": _cur(
        "servant (acc.)",
        ["servant (acc.)", "slave", "servant"],
        "servus acc. — NEVER serviō serve V. Covers servumque.",
    ),
    "servi": _cur(
        "of the servant / servants",
        ["of the servant", "servants", "slaves"],
        "servus gen./nom.pl. — NEVER serviō serve V.",
    ),
    "servo": _cur(
        "to/for the servant (dat./abl.)",
        ["to the servant", "for the servant", "servant (dat./abl.)"],
        "servus dat./abl. — NEVER serviō/servō keep V as primary.",
    ),
    "servos": _cur(
        "servants (acc. pl.)",
        ["servants", "slaves (acc. pl.)"],
        "servus acc. pl. — NEVER serve V.",
    ),
    "servorum": _cur(
        "of servants (gen. pl.)",
        ["of servants", "of slaves", "servants (gen. pl.)"],
        "servus gen. pl. — NEVER serve V.",
    ),
    "servis": _cur(
        "servants (dat./abl. pl.)",
        ["servants", "to/for servants", "slaves (dat./abl. pl.)"],
        "servus dat./abl. pl. — NEVER serve V.",
    ),
    "servam": _cur(
        "maidservant (acc.)",
        ["maidservant", "female servant", "handmaid (acc.)"],
        "serva acc. — maidservant N; NEVER serviō serve V.",
    ),
    # 4) pactum → covenant (block compose)
    "pactum": _cur(
        "covenant / pact",
        ["covenant", "pact", "agreement", "treaty"],
        "Noun pactum — Biblical covenant. NEVER pangō/compōnō compose. Unshippable if compose.",
    ),
    # 5) peccatum → sin N (not sin-V peccō)
    "peccatum": _cur(
        "sin",
        ["sin", "offense", "transgression", "fault"],
        "Noun peccatum — sin N. NEVER peccō sin/err V as primary. Unshippable if verb-only.",
    ),
    "peccati": _cur(
        "of sin (gen.)",
        ["of sin", "sin (gen.)", "guilt"],
        "peccatum gen. — sin N; NEVER peccō V.",
    ),
    # 6) vox → voice N (block vocō call on declined forms)
    "vox": _cur(
        "voice",
        ["voice", "sound", "cry", "tone"],
        "Noun vox — NEVER vocō call/summon V. Unshippable if call/summon as sole primary.",
    ),
    "vocem": _cur(
        "voice (acc.)",
        ["voice (acc.)", "voice", "sound"],
        "vox acc. Gen.3.8+ — NEVER vocō call V. Unshippable if call/summon.",
    ),
    "voce": _cur(
        "with/by voice (abl.)",
        ["with voice", "by voice", "voice (abl.)"],
        "vox abl. — NEVER vocō call V.",
    ),
    "voci": _cur(
        "to/for the voice (dat.)",
        ["to the voice", "voice (dat.)"],
        "vox dat. — NEVER vocō call V.",
    ),
    # 7) opus → work/deed N (block operiō cover; not mere 'need' sole)
    "opus": _cur(
        "work / deed",
        ["work", "deed", "task", "labor"],
        "Noun opus — work/deed. NEVER operiō cover; prefer work over bare need. Unshippable if cover.",
    ),
    "opere": _cur(
        "by/in work (abl.)",
        ["by work", "in work", "work (abl.)", "deed"],
        "opus abl. — NEVER operiō cover. Unshippable if cover.",
    ),
    "opera": _cur(
        "works / deeds",
        ["works", "deeds", "tasks", "labors"],
        "opus nom/acc.pl. (or opera help) — prefer works/deeds N; NEVER cover V.",
    ),
    "operis": _cur(
        "of work (gen.)",
        ["of work", "of the deed", "work (gen.)"],
        "opus gen. — NEVER cover V.",
    ),
    "operi": _cur(
        "to/for work (dat.)",
        ["to work", "for the task", "work (dat.)"],
        "opus dat. — NEVER cover V.",
    ),
    "operibus": _cur(
        "works (dat./abl. pl.)",
        ["works", "deeds", "in/by works"],
        "opus dat./abl. pl. — NEVER cover V.",
    ),
    # 8) genus → kind/race N (block gener son-in-law on declined)
    "genus": _cur(
        "kind / race",
        ["kind", "race", "species", "stock", "offspring"],
        "Noun genus — kind/race/stock. Biblical Gen.1+ each after its kind. Prefer over gener son-in-law.",
    ),
    "genere": _cur(
        "of/in kind (abl.)",
        ["in kind", "of its kind", "kind (abl.)", "race"],
        "genus abl. — NEVER gener son-in-law as primary. Unshippable if son-in-law.",
    ),
    "generis": _cur(
        "of kind / race (gen.)",
        ["of kind", "of race", "of its kind", "kind (gen.)"],
        "genus gen. — NEVER gener son-in-law. Unshippable if son-in-law.",
    ),
    "generum": _cur(
        "of kinds (gen. pl.)",
        ["of kinds", "of races", "kinds (gen. pl.)"],
        "genus gen. pl. — NEVER gener son-in-law as primary.",
    ),
    # 9) boves → oxen/cattle (block bovō bellow)
    "boves": _cur(
        "oxen / cattle",
        ["oxen", "cattle", "cows", "herd"],
        "Noun bōs pl. — oxen/cattle. NEVER bovō cry/roar/bellow. Unshippable if bellow/roar.",
    ),
    # 10) ancilla → maidservant N (block ancillor V)
    "ancilla": _cur(
        "maidservant / handmaid",
        ["maidservant", "handmaid", "female slave", "maid"],
        "Noun ancilla — NEVER ancillor act-as-handmaid V. Unshippable if wait on / serve hand and foot.",
    ),
    "ancillam": _cur(
        "maidservant (acc.)",
        ["maidservant (acc.)", "handmaid", "maid"],
        "ancilla acc. Gen.16+ — NEVER ancillor V.",
    ),
    "ancillae": _cur(
        "of the maidservant / maidservants",
        ["of the maidservant", "maidservants", "handmaid (gen./dat./nom.pl.)"],
        "ancilla declined — NEVER ancillor V / adjectival-only.",
    ),
    "ancillas": _cur(
        "maidservants (acc. pl.)",
        ["maidservants", "handmaids (acc. pl.)"],
        "ancilla acc. pl. — NEVER ancillor V. Covers ancillasque.",
    ),
    # 11) vestis → garment N (block vestiō clothe)
    "vestem": _cur(
        "garment (acc.)",
        ["garment", "clothing", "robe (acc.)", "clothes"],
        "vestis acc. — NEVER vestiō clothe V. Unshippable if clothe.",
    ),
    "veste": _cur(
        "with/in a garment (abl.)",
        ["with a garment", "in clothing", "garment (abl.)"],
        "vestis abl. — NEVER vestiō clothe V.",
    ),
    "vestibus": _cur(
        "garments (dat./abl. pl.)",
        ["garments", "clothes", "in/with clothing"],
        "vestis dat./abl. pl. — NEVER vestiō clothe V.",
    ),
    "vestium": _cur(
        "of garments (gen. pl.)",
        ["of garments", "of clothes", "garments (gen. pl.)"],
        "vestis gen. pl. — NEVER vestiō clothe V.",
    ),
    # 12) pars → part N (block forbear/bear false stems)
    "pars": _cur(
        "part / portion",
        ["part", "portion", "share", "piece"],
        "Noun pars — NEVER parco forbear; NEVER pariō bear. Unshippable if forbear/bear.",
    ),
    "partem": _cur(
        "part (acc.)",
        ["part (acc.)", "portion", "share"],
        "pars acc. — NEVER pariō bear. Unshippable if bear.",
    ),
    "parte": _cur(
        "in/from a part (abl.)",
        ["in part", "from a part", "part (abl.)", "portion"],
        "pars abl. — NEVER bear/forbear.",
    ),
    "partes": _cur(
        "parts (nom./acc. pl.)",
        ["parts", "portions", "shares"],
        "pars pl. — NEVER bear/forbear.",
    ),
    "partibus": _cur(
        "parts (dat./abl. pl.)",
        ["parts", "portions", "in/from parts"],
        "pars dat./abl. pl. — NEVER bear/forbear.",
    ),
    # 13) nomen → name N (block nominō name-V on nomina)
    "nomen": _cur(
        "name",
        ["name", "title", "reputation"],
        "Noun nomen — name N. Prefer over nominō call/name V on declined. Covers nomenque.",
    ),
    "nomina": _cur(
        "names (nom./acc. pl.)",
        ["names", "name (pl.)"],
        "nomen pl. — NEVER nominō name/call V. Unshippable if call/name-V as sole primary.",
    ),
    "nominibus": _cur(
        "names (dat./abl. pl.)",
        ["names", "by names", "with names"],
        "nomen dat./abl. pl. Gen.2.20 — NEVER nominō call V.",
    ),
    # 14) porta → gate N (block portō carry)
    "porta": _cur(
        "gate",
        ["gate", "door", "entrance"],
        "Noun porta — gate. NEVER portō carry/bring. Unshippable if carry/bring.",
    ),
    "portam": _cur(
        "gate (acc.)",
        ["gate (acc.)", "gate", "door"],
        "porta acc. — NEVER portō carry. Unshippable if carry/bring.",
    ),
    "portas": _cur(
        "gates (acc. pl.)",
        ["gates", "doors (acc. pl.)"],
        "porta acc. pl. — NEVER portō carry.",
    ),
    # 15) potus → drink N (block possum be-able on potum)
    "potum": _cur(
        "drink (acc.)",
        ["drink", "a drink", "draught"],
        "Noun potus acc. — drink. NEVER possum be able/can. Unshippable if be able/can.",
    ),
    "potus": _cur(
        "drink",
        ["drink", "drinking", "draught"],
        "Noun potus — drink N. NEVER possum be able.",
    ),

    # v0.1.13 Wave 7 — high-value remaining stubs (Gen1–3 first, then by frequency)
    # + Gen.4.23 Adæ→Ada verse-context; Sella never chair (Mahomes/Scriba; Wave 6 CLEAR)

    # --- A) suus family leftovers (suum/suas already Wave 3) ---
    "suo": _cur(
        "his/her/its/their own (m./n. dat./abl.)",
        ["his own", "her own", "its own", "their own", "own (dat./abl.)"],
        "Possessive suus — Gen.1.24+ suo. Biblical pronoun/adj. Fill stub.",
    ),
    "suam": _cur(
        "his/her/its/their own (f. acc.)",
        ["his own", "her own", "its own", "their own", "own (f. acc.)"],
        "Possessive suus f.acc. — Gen.1.12+ suam. Fill stub.",
    ),
    "suae": _cur(
        "his/her/its/their own (f. gen./dat.)",
        ["his own", "her own", "its own", "their own", "own (f. gen./dat.)"],
        "Possessive suus f.gen./dat. — Gen.2.24+ suæ. Fill stub.",
    ),
    "suis": _cur(
        "his/her/their own (dat./abl. pl.)",
        ["his own", "her own", "their own", "own (dat./abl. pl.)", "to/for his own"],
        "Possessive suus pl. — Gen.4.23 uxoribus suis. Fill stub.",
    ),
    "sui": _cur(
        "his/her/its/their own / of himself",
        ["his own", "her own", "their own", "of himself", "own (gen./nom.pl.)"],
        "Possessive suus / reflexive gen. — Biblical. Fill stub.",
    ),
    "suos": _cur(
        "his/her/their own (m. acc. pl.)",
        ["his own", "her own", "their own", "own (m. acc. pl.)"],
        "Possessive suus m.acc.pl. — Fill stub.",
    ),
    "sua": _cur(
        "his/her/its/their own (f. nom. / n. pl.)",
        ["his own", "her own", "its own", "their own", "own"],
        "Possessive suus — Fill stub.",
    ),
    "suorum": _cur(
        "of his/her/their own (gen. pl.)",
        ["of his own", "of their own", "own (gen. pl.)"],
        "Possessive suus gen.pl. — Fill stub.",
    ),
    "suarum": _cur(
        "of his/her/their own (f. gen. pl.)",
        ["of his own", "of their own", "own (f. gen. pl.)"],
        "Possessive suus f.gen.pl. — Fill stub.",
    ),

    # --- B) tuus family ---
    "tuus": _cur(
        "your (sg.)",
        ["your", "thy", "yours (sg. m.)"],
        "Possessive tuus — Biblical. Fill stub.",
    ),
    "tua": _cur(
        "your (f./n.pl.)",
        ["your", "thy", "yours (f./n.pl.)"],
        "Possessive tuus — Fill stub.",
    ),
    "tuum": _cur(
        "your (m./n. acc./nom.n.)",
        ["your", "thy", "yours"],
        "Possessive tuus — Gen.3.14+ tuum. Fill stub.",
    ),
    "tui": _cur(
        "of you / your (gen./nom.pl.)",
        ["of you", "your", "thy", "yours"],
        "Possessive tuus / tū gen. — Gen.3.16+ tui. Fill stub.",
    ),
    "tuo": _cur(
        "your (m./n. dat./abl.)",
        ["your", "thy", "to/for your", "by your"],
        "Possessive tuus dat./abl. — Fill stub.",
    ),
    "tuam": _cur(
        "your (f. acc.)",
        ["your", "thy", "yours (f. acc.)"],
        "Possessive tuus f.acc. — Fill stub.",
    ),
    "tuae": _cur(
        "your (f. gen./dat.)",
        ["your", "thy", "of your", "to/for your"],
        "Possessive tuus f.gen./dat. — Gen.3.14+ tuæ. Fill stub.",
    ),
    "tuis": _cur(
        "your (dat./abl. pl.)",
        ["your", "thy", "to/for your (pl.)"],
        "Possessive tuus dat./abl.pl. — Fill stub.",
    ),
    "tuos": _cur(
        "your (m. acc. pl.)",
        ["your", "thy", "yours (m. acc. pl.)"],
        "Possessive tuus m.acc.pl. — Fill stub.",
    ),
    "tuas": _cur(
        "your (f. acc. pl.)",
        ["your", "thy", "yours (f. acc. pl.)"],
        "Possessive tuus f.acc.pl. — Fill stub.",
    ),
    "tuorum": _cur(
        "of your (gen. pl.)",
        ["of your", "of thy", "yours (gen. pl.)"],
        "Possessive tuus gen.pl. — Fill stub.",
    ),
    "tuarum": _cur(
        "of your (f. gen. pl.)",
        ["of your", "of thy", "yours (f. gen. pl.)"],
        "Possessive tuus f.gen.pl. — Fill stub.",
    ),

    # --- C) high-freq pronoun stubs ---
    "quem": _cur(
        "whom / which (m. acc.)",
        ["whom", "which", "that (m. acc.)"],
        "Relative/interrogative quī — Biblical. Fill stub.",
    ),
    "quid": _cur(
        "what? / anything",
        ["what?", "what", "anything", "something"],
        "Interrogative/indefinite quid — Biblical. Fill stub. Not quis how?.",
    ),
    "quibus": _cur(
        "to/for/by whom/which (pl.)",
        ["to whom", "by which", "whom/which (dat./abl. pl.)"],
        "Relative quī dat./abl.pl. — Fill stub.",
    ),
    "haec": _cur(
        "this / these",
        ["this", "these", "this (f./n.pl.)"],
        "Demonstrative hic/haec/hoc — Biblical. Fill stub.",
    ),
    "hae": _cur(
        "these (f. nom.)",
        ["these", "these (f.)"],
        "Demonstrative hae — Fill stub.",
    ),
    "hanc": _cur(
        "this (f. acc.)",
        ["this", "this one (f. acc.)"],
        "Demonstrative hic f.acc. — Fill stub.",
    ),
    "cui": _cur(
        "to/for whom / to which",
        ["to whom", "for whom", "to which", "whom (dat.)"],
        "Relative/interrogative quī dat. — Gen.3.2+ Cui. Fill stub.",
    ),
    "nos": _cur(
        "we / us",
        ["we", "us"],
        "Personal pronoun nōs — Fill stub.",
    ),
    "nobis": _cur(
        "to/for us",
        ["to us", "for us", "us (dat./abl.)", "by us"],
        "Personal pronoun nōs dat./abl. — Gen.3.3+. Fill stub.",
    ),
    "se": _cur(
        "himself / herself / itself / themselves",
        ["himself", "herself", "itself", "themselves", "oneself"],
        "Reflexive sē — Gen.3.7+. Fill stub.",
    ),
    "sibi": _cur(
        "to/for himself / herself / themselves",
        ["to himself", "for himself", "to herself", "to themselves"],
        "Reflexive sibi — Gen.2.18+. Fill stub.",
    ),
    "vos": _cur(
        "you (pl.)",
        ["you (pl.)", "ye"],
        "Personal pronoun vōs — Fill stub.",
    ),
    "his": _cur(
        "to/for/by these",
        ["to these", "by these", "these (dat./abl. pl.)", "with these"],
        "Demonstrative hic dat./abl.pl. — Gen.1.7+. Fill stub. Not English his.",
    ),
    "eorum": _cur(
        "of them / their",
        ["of them", "their", "of those"],
        "Gen. pl. of is/ea/id — Biblical. Fill stub.",
    ),

    # --- D) Gen1–3 / high-freq verb & noun stubs ---
    "dicens": _cur(
        "saying",
        ["saying", "speaking", "while saying"],
        "Present participle of dīcō — Gen.1.22+. Fill stub.",
    ),
    "dicentes": _cur(
        "saying (pl.)",
        ["saying", "speaking (pl.)"],
        "Present participle pl. of dīcō — Fill stub.",
    ),
    "respondit": _cur(
        "answered / replied",
        ["answered", "replied", "he/she answered"],
        "Perfect of respondeō — Gen.3.2+. Fill stub.",
    ),
    "responderunt": _cur(
        "they answered",
        ["they answered", "they replied"],
        "Perfect pl. of respondeō — Fill stub.",
    ),
    "tulit": _cur(
        "took / brought / bore",
        ["took", "brought", "bore", "carried"],
        "Perfect of ferō — Gen.2.15+. Fill stub.",
    ),
    "appellavit": _cur(
        "called / named",
        ["called", "named", "he/she called"],
        "Perfect of appellō — Gen.1.10+. Fill stub.",
    ),
    "appellavitque": _cur(
        "and (he) called / named",
        ["and called", "and named", "and he called"],
        "appellō perfect + -que — Gen.1.5+. Fill stub.",
    ),
    "viventem": _cur(
        "living (acc.)",
        ["living", "alive", "living creature (acc.)"],
        "Present participle of vīvō — Gen.1.21+. Fill stub.",
    ),
    "viventis": _cur(
        "of the living",
        ["of the living", "living (gen.)"],
        "Present participle gen. of vīvō — Fill stub.",
    ),
    "vescendum": _cur(
        "for food / to eat",
        ["for food", "to eat", "for eating"],
        "Gerund(ive) of vēscor — Gen.1.30+. Fill stub.",
    ),
    "fecerat": _cur(
        "had made / had done",
        ["had made", "had done", "he/she had made"],
        "Pluperfect of faciō — Gen.1.31+. Fill stub.",
    ),
    "operaretur": _cur(
        "might work / till",
        ["might work", "should till", "to work (subj.)"],
        "Imperfect subjunctive of operor — Gen.2.5+. Fill stub.",
    ),
    "fructu": _cur(
        "fruit (abl.)",
        ["fruit", "produce", "from the fruit"],
        "Noun fructus abl. — Gen.3.2+. Fill stub.",
    ),
    "unus": _cur(
        "one / a single",
        ["one", "a single", "alone"],
        "Numeral ūnus — Gen.1.5+. Fill stub.",
    ),
    "unum": _cur(
        "one (n./m. acc.)",
        ["one", "a single one", "one thing"],
        "Numeral ūnus — Gen.1.9+. Fill stub.",
    ),
    "duo": _cur(
        "two",
        ["two", "both"],
        "Numeral duo — Gen.1.16+. Fill stub.",
    ),
    "faciamus": _cur(
        "let us make",
        ["let us make", "let us do", "we may make"],
        "faciō 1pl present subjunctive — Gen.1.26+. Fill stub. Not face N.",
    ),
    "multiplicamini": _cur(
        "be multiplied / multiply",
        ["multiply", "be fruitful", "increase (pl. pass./mid.)"],
        "multiplicō imperative/passive — Gen.1.22+. Fill stub.",
    ),
    "crescite": _cur(
        "grow / increase",
        ["grow", "increase", "be fruitful"],
        "crēscō imperative pl. — Gen.1.22+. Fill stub.",
    ),
    "fecisti": _cur(
        "you made / you did",
        ["you made", "you did", "you have done"],
        "Perfect 2sg of faciō — Gen.3.13+. Fill stub.",
    ),
    "praecepit": _cur(
        "commanded / ordered",
        ["commanded", "ordered", "charged"],
        "Perfect of praecipiō — Gen.3.1+. Fill stub.",
    ),
    "praeceperam": _cur(
        "I had commanded",
        ["I had commanded", "I had ordered"],
        "Pluperfect of praecipiō — Gen.3.11+. Fill stub.",
    ),
    "comederes": _cur(
        "you should eat / eat (subj.)",
        ["you should eat", "you might eat", "eat (subj.)"],
        "Imperfect subjunctive of comedō — Gen.3.11+. Fill stub.",
    ),
    "comedisti": _cur(
        "you ate / have eaten",
        ["you ate", "you have eaten"],
        "Perfect 2sg of comedō — Gen.3.11+. Fill stub.",
    ),
    "adduxit": _cur(
        "brought / led to",
        ["brought", "led to", "he/she brought"],
        "Perfect of addūcō — Gen.2.19+. Fill stub.",
    ),
    "moventur": _cur(
        "move / are moved",
        ["move", "are moved", "creep"],
        "Passive/middle of moveō — Gen.1.28+. Fill stub.",
    ),
    "facientem": _cur(
        "making / bearing (acc.)",
        ["making", "bearing", "producing (acc.)"],
        "Present participle of faciō — Gen.1.11+. Fill stub.",
    ),
    "faciens": _cur(
        "making / bearing",
        ["making", "bearing", "producing"],
        "Present participle of faciō — Gen.1.11+. Fill stub.",
    ),
    "dixerunt": _cur(
        "they said",
        ["they said", "they spoke"],
        "Perfect pl. of dīcō — Fill stub.",
    ),
    "dabo": _cur(
        "I will give",
        ["I will give", "I shall give"],
        "Future 1sg of dō — Fill stub.",
    ),
    "viam": _cur(
        "way / road (acc.)",
        ["way", "road", "path", "journey"],
        "Noun via acc. — Fill stub.",
    ),
    "sumptus": _cur(
        "taken / assumed",
        ["taken", "assumed", "having been taken"],
        "Perfect participle of sūmō — Gen.3.19+. Fill stub.",
    ),
    "ferebatur": _cur(
        "was being carried / moved",
        ["was being carried", "was moving", "was borne"],
        "Imperfect passive of ferō — Gen.1.2+. Fill stub.",
    ),
    "dividat": _cur(
        "let it divide / may divide",
        ["let it divide", "may divide", "should divide"],
        "Present subjunctive of dīvidō — Gen.1.6. Fill stub.",
    ),
    "divisitque": _cur(
        "and (he) divided",
        ["and divided", "and he divided"],
        "dīvidō perfect + -que — Gen.1.7+. Fill stub.",
    ),
    "germinet": _cur(
        "let it bring forth / sprout",
        ["let it sprout", "let it bring forth", "may germinate"],
        "Present subjunctive of germinō — Gen.1.11. Fill stub.",
    ),
    "protulit": _cur(
        "brought forth / produced",
        ["brought forth", "produced", "put forth"],
        "Perfect of prōferō — Gen.1.12+. Fill stub.",
    ),
    "praeesset": _cur(
        "should be over / preside",
        ["should be over", "might preside", "to rule over (subj.)"],
        "Imperfect subjunctive of praesum — Gen.1.16. Fill stub.",
    ),
    "omnique": _cur(
        "and every / and all",
        ["and every", "and all", "and to every"],
        "omnis + -que — Gen.1.26+. Fill stub.",
    ),
    "factumque": _cur(
        "and it was made / done",
        ["and it was made", "and it was done", "and it came to pass"],
        "factum + -que — Gen.1.5+. Wave 12: prefer was made/done (≠ happen).",
    ),
    "lignumque": _cur(
        "and the tree",
        ["and the tree", "and wood", "and timber"],
        "lignum + -que — Gen.1.12+. Wave 12: prefer tree(s).",
    ),
    "tecum": _cur(
        "with you (sg.)",
        ["with you", "with thee"],
        "tēcum = cum + tē — Fill stub.",
    ),
    "mecum": _cur(
        "with me",
        ["with me"],
        "mēcum = cum + mē — Fill stub.",
    ),
    "vobiscum": _cur(
        "with you (pl.)",
        ["with you (pl.)"],
        "vōbīscum = cum + vōbīs — Fill stub.",
    ),
    "peperit": _cur(
        "bore / gave birth",
        ["bore", "gave birth", "she bore"],
        "Perfect of pariō — Fill stub.",
    ),
    "vixit": _cur(
        "lived",
        ["lived", "he/she lived"],
        "Perfect of vīvō — Fill stub.",
    ),
    "vixitque": _cur(
        "and (he) lived",
        ["and lived", "and he lived"],
        "vīvō perfect + -que — Fill stub.",
    ),
    "abiit": _cur(
        "went away / departed",
        ["went away", "departed", "he/she went"],
        "Perfect of abeō — Fill stub.",
    ),
    "habitavit": _cur(
        "dwelt / lived",
        ["dwelt", "lived", "inhabited"],
        "Perfect of habitō — Fill stub.",
    ),
    "apparuit": _cur(
        "appeared",
        ["appeared", "he/she/it appeared"],
        "Perfect of appāreō — Fill stub.",
    ),
    "misit": _cur(
        "sent",
        ["sent", "he/she sent"],
        "Perfect of mittō — Fill stub.",
    ),
    "venerunt": _cur(
        "they came",
        ["they came", "they arrived"],
        "Perfect pl. of veniō — Fill stub.",
    ),
    "habebat": _cur(
        "had / was having",
        ["had", "was having", "possessed"],
        "Imperfect of habeō — Fill stub.",
    ),
    "vidisset": _cur(
        "had seen / would have seen",
        ["had seen", "would have seen", "saw (subj.)"],
        "Pluperfect subjunctive of videō — Fill stub.",
    ),
    "quidquam": _cur(
        "anything / something",
        ["anything", "something", "at all"],
        "Indefinite quidquam — Fill stub.",
    ),
    "conspectu": _cur(
        "sight / presence (abl.)",
        ["sight", "presence", "in the sight"],
        "Noun cōnspectus abl. — Fill stub.",
    ),
    "rursumque": _cur(
        "and again",
        ["and again", "again"],
        "rursum + -que — Fill stub.",
    ),
    "tres": _cur(
        "three",
        ["three"],
        "Numeral trēs — Fill stub.",
    ),
    "oves": _cur(
        "sheep",
        ["sheep", "ewes", "flock"],
        "Noun ovis pl. — Fill stub. Prefer sheep N.",
    ),
    "ovium": _cur(
        "of sheep",
        ["of sheep", "sheep (gen. pl.)"],
        "Noun ovis gen.pl. — Fill stub.",
    ),

    # --- E) high-freq proper-name stubs ---
    "joseph": _cur(
        "Joseph",
        ["Joseph", "Joseph (son of Jacob)", "proper name"],
        "Genesis Joseph — proper name. Fill stub.",
    ),
    "abraham": _cur(
        "Abraham",
        ["Abraham", "Abram/Abraham", "proper name"],
        "Genesis Abraham — proper name. Fill stub.",
    ),
    "isaac": _cur(
        "Isaac",
        ["Isaac", "Isaac (son of Abraham)", "proper name"],
        "Genesis Isaac — proper name. Fill stub.",
    ),
    "esau": _cur(
        "Esau",
        ["Esau", "Esau (son of Isaac)", "proper name"],
        "Genesis Esau — proper name. Fill stub.",
    ),
    "noe": _cur(
        "Noah",
        ["Noah", "Noe", "proper name"],
        "Genesis Noë — proper name Noah. Fill stub.",
    ),
    "laban": _cur(
        "Laban",
        ["Laban", "Laban (of Haran)", "proper name"],
        "Genesis Laban — proper name. Fill stub.",
    ),
    "rachel": _cur(
        "Rachel",
        ["Rachel", "Rachel (wife of Jacob)", "proper name"],
        "Genesis Rachel — proper name. Fill stub.",
    ),
    "cain": _cur(
        "Cain",
        ["Cain", "Cain (son of Adam)", "proper name"],
        "Genesis Cain — proper name. Fill stub.",
    ),
    "lamech": _cur(
        "Lamech",
        ["Lamech", "Lamech (proper name)"],
        "Genesis Lamech — proper name. Fill stub.",
    ),
    "benjamin": _cur(
        "Benjamin",
        ["Benjamin", "Benjamin (son of Jacob)", "proper name"],
        "Genesis Benjamin — proper name. Fill stub.",
    ),
    "nachor": _cur(
        "Nahor",
        ["Nahor", "Nachor", "proper name"],
        "Genesis Nachor — proper name Nahor. Fill stub.",
    ),
    "abimelech": _cur(
        "Abimelech",
        ["Abimelech", "Abimelech (king)", "proper name"],
        "Genesis Abimelech — proper name. Fill stub.",
    ),
    "sem": _cur(
        "Shem",
        ["Shem", "Sem", "proper name"],
        "Genesis Sem — proper name Shem. Fill stub.",
    ),
    "rebecca": _cur(
        "Rebekah",
        ["Rebekah", "Rebecca", "proper name"],
        "Genesis Rebecca — proper name Rebekah. Fill stub.",
    ),
    "ruben": _cur(
        "Reuben",
        ["Reuben", "Ruben", "proper name"],
        "Genesis Ruben — proper name Reuben. Fill stub.",
    ),
    "ismael": _cur(
        "Ishmael",
        ["Ishmael", "Ismael", "proper name"],
        "Genesis Ismaël — proper name Ishmael. Fill stub.",
    ),
    "henoch": _cur(
        "Enoch",
        ["Enoch", "Henoch", "proper name"],
        "Genesis Henoch — proper name Enoch. Fill stub.",
    ),
    "ephraim": _cur(
        "Ephraim",
        ["Ephraim", "Ephraim (son of Joseph)", "proper name"],
        "Genesis Ephraim — proper name. Fill stub.",
    ),
    "sichem": _cur(
        "Shechem",
        ["Shechem", "Sichem", "place / proper name"],
        "Genesis Sichem — place/person Shechem. Fill stub.",
    ),
    "bethel": _cur(
        "Bethel",
        ["Bethel", "Bethel (place)", "house of God"],
        "Genesis Bethel — place-name. Fill stub.",
    ),

    # --- F) Gen.4.23 Ada + Sella (Lamech wives); Ada verse-override target ---
    "ada": {
        "primary": "Ada (Lamech's wife)",
        "senses": ["Ada (Lamech's wife)"],
        "source": "curated Biblical Latin (Genesis POC)",
        "definition": "Ada (Adah), wife of Lamech",
        "note": "Ada (Adah), wife of Lamech. At 4:23 Adæ is dative: 'to his wives Ada and Sella'.",
    },
    "ada_esau": {
        "primary": "Ada (Adah, Esau's wife)",
        "senses": ["Ada (Adah, Esau's wife)"],
        "source": "curated Biblical Latin (Genesis POC)",
        "definition": "Ada (Adah), wife of Esau",
        "note": "Ada (Adah), wife of Esau.",
    },
    "sella": _cur(
        "Sella (Lamech's wife)",
        ["Sella", "Sella (wife of Lamech)", "Zillah", "proper name"],
        "Genesis Sella/Sellæ — Lamech's wife (Gen.4.19–23). NEVER sell-/chair/seat. Unshippable if chair.",
    ),
    "sellae": _cur(
        "Sella (gen./dat.)",
        ["Sella", "of Sella", "to Sella", "Zillah"],
        "Genesis Sellæ — Lamech's wife (Gen.4.23). NEVER sellar/chair. Unshippable if chair.",
    ),

    # v0.1.14 Wave 8 — Gen1–3 high-value stubs + cheap high-freq burn-down
    # + facies faciō verse-context; phonetics diaeresis gate cleared (Mahomes/Scriba; Wave 7 CLEAR)
    # --- A) Gen1–3 high-value stubs (ship-block list) ---
    "subjicite": _cur(
        "subdue",
        ["subdue", "bring under", "subject (imperative pl.)"],
        "Gen.1.28 subjicite — subiciō imperative. Soft Wave 12: prefer subdue.",
    ),
    "dominamini": _cur(
        "rule / have dominion",
        ["rule", "have dominion", "dominate (imperative pl.)"],
        "Gen.1.28 dominamini — dominor imperative. Fill stub. Not domina mistress as primary.",
    ),
    "dii": _cur(
        "gods (pl.)",
        ["gods", "gods (nom. pl.)", "deities"],
        "Gen.3.5 dii — deus nom. pl. Biblical. Fill stub. Not single Deus primary here.",
    ),
    "requievit": _cur(
        "rested",
        ["rested", "he rested", "ceased from work"],
        "Gen.2.2 requievit — requiescō perfect. Fill stub.",
    ),
    "sanctificavit": _cur(
        "sanctified / made holy",
        ["sanctified", "made holy", "consecrated"],
        "Gen.2.3 sanctificavit — sanctificō perfect. Fill stub.",
    ),
    "formavit": _cur(
        "formed",
        ["formed", "he formed", "shaped"],
        "Gen.2.7 Formavit — formō perfect. Fill stub.",
    ),
    "inspiravit": _cur(
        "breathed into",
        ["breathed into", "inspired (spirit)", "blew into"],
        "Gen.2.7 inspiravit — īnspīrō perfect. Soft Wave 12: prefer breathed into (Biblical).",
    ),
    "morieris": _cur(
        "you will die",
        ["you will die", "you shall die", "morior 2sg future"],
        "Gen.2.17+ morieris — morior future. Fill stub.",
    ),
    "moriemini": _cur(
        "you will die (pl.)",
        ["you will die", "you shall die (pl.)", "morior 2pl future"],
        "Gen.3.4 moriemini — morior future pl. Fill stub.",
    ),
    "decepit": _cur(
        "deceived",
        ["deceived", "she/he deceived", "beguiled"],
        "Gen.3.13 decepit — dēcipiō perfect. Fill stub.",
    ),
    "conteret": _cur(
        "will crush / bruise",
        ["will crush", "will bruise", "will grind"],
        "Gen.3.15 conteret — conterō future. Fill stub.",
    ),
    "relinquet": _cur(
        "will leave",
        ["will leave", "will forsake", "will abandon"],
        "Gen.2.24 relinquet — relinquō future. Fill stub.",
    ),
    "adhaerebit": _cur(
        "will cling / cleave",
        ["will cling", "will cleave", "will adhere"],
        "Gen.2.24 adhærebit — adhaereō future. Fill stub.",
    ),
    "induit": _cur(
        "clothed / put on",
        ["clothed", "put on", "dressed"],
        "Gen.3.21 induit — induō perfect. Fill stub.",
    ),
    "ejecitque": _cur(
        "and cast out",
        ["and cast out", "and drove out", "ēiciō perfect + -que"],
        "Gen.3.24 Ejecitque — ēiciō perfect + -que. Fill stub.",
    ),
    "collocavit": _cur(
        "placed / stationed",
        ["placed", "stationed", "set"],
        "Gen.3.24 collocavit — collocō perfect. Fill stub.",
    ),

    # --- B) Cheap high-freq stub burn-down (names + clear verbs) ---
    "deditque": _cur(
        "and gave",
        ["and gave", "gave", "dō perfect + -que"],
        "High-freq deditque — dō perfect + -que. Fill stub.",
    ),
    "da": _cur(
        "give (imperative)",
        ["give", "grant", "dō imperative"],
        "Biblical da — dō 2sg imperative (Gen.14.21+). Fill stub. Not Dan place unless surface Dan.",
    ),
    "videns": _cur(
        "seeing",
        ["seeing", "when he/she saw", "videō present participle"],
        "videns — videō participle. Fill stub.",
    ),
    "praeceperat": _cur(
        "had commanded",
        ["had commanded", "had ordered", "praecipiō pluperfect"],
        "præceperat — praecipiō pluperfect. Fill stub.",
    ),
    "facere": _cur(
        "to make / to do",
        ["to make", "to do", "faciō infinitive"],
        "facere — faciō infinitive. Fill stub. Not face N.",
    ),
    "audisset": _cur(
        "had heard",
        ["had heard", "heard", "audiō pluperfect subjunctive"],
        "audisset — audiō pluperfect subj. Fill stub.",
    ),
    "aedificavit": _cur(
        "built",
        ["built", "he built", "aedificō perfect"],
        "ædificavit — aedificō perfect. Fill stub.",
    ),
    "multiplicabo": _cur(
        "I will multiply",
        ["I will multiply", "I will increase", "multiplicō future"],
        "Multiplicabo — multiplicō future. Fill stub.",
    ),
    "concepit": _cur(
        "conceived",
        ["conceived", "she conceived", "concipiō perfect"],
        "concepit — concipiō perfect. Fill stub.",
    ),
    "timere": _cur(
        "to fear",
        ["to fear", "to be afraid", "timeō infinitive"],
        "timere — timeō infinitive. Fill stub.",
    ),
    "adoravit": _cur(
        "worshipped / bowed down",
        ["worshipped", "bowed down", "adored"],
        "adoravit — adōrō perfect. Fill stub.",
    ),
    "nolite": _cur(
        "do not (pl.)",
        ["do not", "do not wish", "nōlō imperative pl."],
        "Nolite — nōlō imperative pl. Fill stub.",
    ),
    "flevit": _cur(
        "wept",
        ["wept", "he/she wept", "fleō perfect"],
        "flevit — fleō perfect. Fill stub.",
    ),
    "viditque": _cur(
        "and saw",
        ["and saw", "saw", "videō perfect + -que"],
        "Viditque — videō perfect + -que. Fill stub.",
    ),
    "praecepitque": _cur(
        "and commanded",
        ["and commanded", "commanded", "praecipiō perfect + -que"],
        "præcepitque — praecipiō perfect + -que. Fill stub.",
    ),
    "accepit": _cur(
        "received / took",
        ["received", "took", "accepted"],
        "accepit — accipiō perfect. Fill stub.",
    ),
    "suus": _cur(
        "his / her / its own",
        ["his own", "her own", "its own", "their own"],
        "Possessive suus nom. — Biblical. Fill stub. Align with suo/suam family.",
    ),
    # Proper names
    "mambre": _cur(
        "Mamre",
        ["Mamre", "Mambre", "place / proper name"],
        "Genesis Mambre — Mamre. Fill stub.",
    ),
    "ephron": _cur(
        "Ephron",
        ["Ephron", "Ephron the Hittite", "proper name"],
        "Genesis Ephron — proper name. Fill stub.",
    ),
    "simeon": _cur(
        "Simeon",
        ["Simeon", "Simeon (son of Jacob)", "proper name"],
        "Genesis Simeon — proper name. Fill stub.",
    ),
    "japheth": _cur(
        "Japheth",
        ["Japheth", "Japheth (son of Noah)", "proper name"],
        "Genesis Japheth — proper name. Fill stub.",
    ),
    "seir": _cur(
        "Seir",
        ["Seir", "Seir (place/people)", "proper name"],
        "Genesis Seir — place/people. Fill stub.",
    ),
    "agar": _cur(
        "Hagar",
        ["Hagar", "Agar", "proper name"],
        "Genesis Agar — Hagar. Fill stub.",
    ),
    "abrahae": _cur(
        "Abraham (gen./dat.)",
        ["of Abraham", "to Abraham", "Abraham (gen./dat.)"],
        "Genesis Abrahæ — Abraham declined. Fill stub.",
    ),
    "lia": _cur(
        "Leah",
        ["Leah", "Lia", "proper name"],
        "Genesis Lia — Leah. Fill stub.",
    ),
    "liae": _cur(
        "Leah (gen./dat.)",
        ["of Leah", "to Leah", "Leah (gen./dat.)"],
        "Genesis Liæ — Leah declined. Fill stub.",
    ),
    "abel": _cur(
        "Abel",
        ["Abel", "Abel (son of Adam)", "proper name"],
        "Genesis Abel — proper name. Fill stub.",
    ),
    "heber": _cur(
        "Eber / Heber",
        ["Eber", "Heber", "proper name"],
        "Genesis Heber — Eber. Fill stub.",
    ),
    "thare": _cur(
        "Terah",
        ["Terah", "Thare", "proper name"],
        "Genesis Thare — Terah. Fill stub.",
    ),
    "gessen": _cur(
        "Goshen",
        ["Goshen", "Gessen", "place-name"],
        "Genesis Gessen — Goshen. Fill stub.",
    ),

    # v0.1.15 Wave 9 — Gen1–3 ship-blocks (similis / ornatus / quæ|qua / Quare)
    # (Mahomes/Scriba; Wave 8 CLEAR; Hold Critic→Argus)
    "similis": _cur(
        "like / similar",
        ["like", "similar", "alike (adj.)"],
        "Gen.2.20 similis — adjective like/similar. NEVER similō imitate/copy V. Unshippable if imitate.",
    ),
    "ornatus": _cur(
        "adornment / array",
        ["adornment", "array", "ornament", "host"],
        "Gen.2.1 ornatus — noun adornment/array (omnis ornatus eorum). NEVER ornō equip V. Unshippable if equip.",
    ),
    "qua": _cur(
        "which / that (rel.)",
        ["which", "that", "whom (abl./rel.)", "by which"],
        "Relative quā (Gen.3.19/3.23 de qua…). NEVER ubi-style where ADV as sole primary. Unshippable if where.",
    ),
    "quae": _cur(
        "which / that (rel.)",
        ["which", "that", "who (f./n.pl. rel.)"],
        "Relative quae/quæ (Gen1–3+). NEVER where ADV. Unshippable if where.",
    ),
    "quare": _cur(
        "why",
        ["why", "wherefore", "for what reason"],
        "Quare/quare (Gen.3.13+) — why. Prefer why over bare how/in-what-way as sole primary.",
    ),



    # v0.1.16 Wave 10 — Gen1–3 wrong primaries (promote blockers)
    # (Mahomes/Scriba; Wave 9 surfaces PASS + FURTHER_AMENDS; Hold Critic→Argus)
    "luminaria": _cur(
        "lights",
        ["lights", "luminaries", "heavenly lights"],
        "Gen.1.14/1.16 luminaria — lights/luminaries. NEVER car-light. Unshippable if car-light.",
    ),
    "luminare": _cur(
        "light / luminary",
        ["light", "luminary", "lamp (heavenly)"],
        "Gen.1.16 luminare — light/luminary. NEVER car-light. Unshippable if car-light.",
    ),
    "humo": _cur(
        "ground / soil (abl.)",
        ["from the ground", "from the soil", "ground/soil (abl.)"],
        "Gen.2.9/2.19 humo — abl. of humus ground/soil. NEVER bury/inter V. Unshippable if bury.",
    ),
    "comedit": _cur(
        "ate",
        ["ate", "has eaten", "ate up"],
        "Gen.3.6 comedit — perfect of comedō ate. NEVER meal N as sole primary. Unshippable if meal.",
    ),
    "comedi": _cur(
        "I ate",
        ["I ate", "I have eaten"],
        "Gen.3.12/3.13 comedi — perfect 1sg of comedō. NEVER meal N. Unshippable if meal.",
    ),
    "me": _cur(
        "me (acc.)",
        ["me (accusative)", "me"],
        "Gen.3.10/3.13 me — accusative of ego. NEVER my (possessive) as sole primary. Unshippable if my.",
    ),
    "quod": _cur(
        "that / which",
        ["that", "which", "what (rel./conj.)", "because (also)"],
        "Gen1–3 quod — relative/conj that/which (vidit … quod esset bonum). NOT because-only. Unshippable if because-only.",
    ),
    "vero": _cur(
        "but / indeed",
        ["but", "indeed", "however", "in truth"],
        "Gen.1.9+ vero — but/indeed. NEVER yes as sole primary. Unshippable if yes.",
    ),
    "scientiae": _cur(
        "of knowledge",
        ["of knowledge", "knowledge (gen.)"],
        "Gen.2.9/2.17 scientiæ — gen. of scientia of knowledge. NEVER conscious-of as sole primary.",
    ),
    "quartus": _cur(
        "fourth",
        ["fourth", "the fourth"],
        "Gen.1.19/2.14 quartus — fourth (ordinal). Prefer fourth over bare four.",
    ),
    "secundum": _cur(
        "according to",
        ["according to", "after", "along"],
        "Gen.1.12+ secundum — according to (prep + acc.). Prefer according to over bare after.",
    ),
    "jumenta": _cur(
        "cattle / beasts of burden",
        ["cattle", "beasts of burden", "draft animals"],
        "Gen.1.24/1.25 jumenta — cattle/beasts of burden. Prefer over bare mule as sole primary.",
    ),
    # Soft / optional cheap
    "firmamentum": _cur(
        "firmament",
        ["firmament", "expanse", "vault of heaven"],
        "Gen.1.6–8 firmamentum — firmament/expanse. Prefer over support/prop as sole primary.",
    ),
    "quam": _cur(
        "than / which (rel./conj.)",
        ["than", "which", "whom", "how"],
        "Gen1–3 quam — relative/conj than/which (also how). Prefer than/which over how-only when contextual.",
    ),

    # v0.1.17 Wave 11 — Gen1–3 remaining 22 hard wrong primaries
    # (Mahomes/Scriba; Wave 10 surfaces PASS + FURTHER_AMENDS; Hold Critic→Argus)
    "maria": _cur(
        "seas",
        ["seas", "seas (gathering of waters)", "maria (pl.)"],
        "Gen.1.10 Maria — seas (congregationes aquarum). NEVER Marius proper name. Unshippable if Marius.",
    ),
    "habens": _cur(
        "having",
        ["having", "holding", "possessing (pres. ppl.)"],
        "Gen.1.12 habens — present participle of habeō having. NEVER habēna thong/strap. Unshippable if thong/strap.",
    ),
    "habent": _cur(
        "they have / having",
        ["they have", "have (3pl)", "holding"],
        "Gen.1.29 habent — habeō 3pl. NEVER habēna thong/strap. Unshippable if thong/strap.",
    ),
    "tertius": _cur(
        "third",
        ["third", "the third"],
        "Gen.1.13 tertius — third (ordinal). Prefer third over bare three.",
    ),
    "tertii": _cur(
        "of the third / third",
        ["of the third", "third (gen.)", "the third"],
        "Gen.2.14 tertii — third (ordinal gen.). Prefer third over bare three.",
    ),
    "signa": _cur(
        "signs",
        ["signs", "marks", "tokens"],
        "Gen.1.14 signa — signs (sint in signa et tempora). NEVER battle standard as sole primary. Unshippable if battle standard.",
    ),
    "annos": _cur(
        "years",
        ["years", "years (acc.pl.)"],
        "Gen.1.14 annos — years (acc.pl. of annus). NEVER aged/old as sole primary. Unshippable if aged.",
    ),
    "grandia": _cur(
        "great",
        ["great", "large", "grand (n.pl.)"],
        "Gen.1.21 grandia — great (cete grandia). NEVER increase V. Unshippable if increase.",
    ),
    "quintus": _cur(
        "fifth",
        ["fifth", "the fifth"],
        "Gen.1.23 quintus — fifth (ordinal). Prefer fifth over bare five.",
    ),
    "sextus": _cur(
        "sixth",
        ["sixth", "the sixth"],
        "Gen.1.31 sextus — sixth (ordinal). Prefer sixth over bare six.",
    ),
    "e": _cur(
        "from / out of",
        ["from", "out of", "e / ex (prep.)"],
        "Gen.2.6 e terra — prep. e/ex from/out of. NEVER -dem/idem same. Unshippable if same/-dem.",
    ),
    "rem": _cur(
        "thing / matter",
        ["thing", "matter", "affair", "res (acc.)"],
        "Gen.2.24 Quam ob rem — res acc. thing/matter. NEVER oar. Unshippable if oar.",
    ),
    "uxori": _cur(
        "to/for (his) wife",
        ["to his wife", "for his wife", "wife (dat.)"],
        "Gen.2.24/3.21 uxori — dative of uxor to/for (his) wife. Prefer dat. over bare belonging-to.",
    ),
    "scientes": _cur(
        "knowing",
        ["knowing", "aware", "who know (pres. ppl.)"],
        "Gen.3.5 scientes — present participle of sciō knowing. Prefer knowing over conscious-of as sole primary.",
    ),
    "sciens": _cur(
        "knowing",
        ["knowing", "aware", "who knows (pres. ppl.)"],
        "Gen.3.22 sciens — present participle of sciō knowing. Prefer knowing over conscious-of as sole primary.",
    ),
    "amborum": _cur(
        "of both",
        ["of both", "of the two", "both (gen.)"],
        "Gen.3.7 amborum — gen. of ambō of both. NEVER ambō go-round V. Unshippable if go round/visit.",
    ),
    "abscondit": _cur(
        "hid",
        ["hid", "has hidden", "concealed"],
        "Gen.3.8 abscondit — perfect of abscondō hid (V). NEVER hidden-adj as sole primary. Unshippable if hidden-adj-only.",
    ),
    "dedit": _cur(
        "gave",
        ["gave", "has given", "granted"],
        "Gen.3.12+ dedit — perfect of dō gave. Prefer gave over give-up/surrender as sole primary.",
    ),
    "conceptus": _cur(
        "conception(s)",
        ["conception", "conceptions", "pregnancy"],
        "Gen.3.16 conceptus — noun conception(s) (conceptus tuos). NEVER take-in/receive V. Unshippable if take in.",
    ),
    "paries": _cur(
        "you will bear",
        ["you will bear", "you shall bring forth", "you will give birth"],
        "Gen.3.16 paries — pariō 2sg fut. you will bear. NEVER wall N. Unshippable if wall.",
    ),
    "vivat": _cur(
        "may live",
        ["may live", "let him/her live", "live (subj.)"],
        "Gen.3.22 vivat — vivō subjunctive may live. NEVER animated as sole primary. Unshippable if animated.",
    ),
    "flammeum": _cur(
        "flaming",
        ["flaming", "fiery", "flame-colored (adj.)"],
        "Gen.3.24 flammeum gladium — flaming (adj.). NEVER bridal veil as sole primary. Unshippable if bridal veil.",
    ),
    # Soft / optional cheap
    "firmamento": _cur(
        "firmament",
        ["firmament", "in the firmament", "expanse (abl.)"],
        "Gen.1.7+ firmamento — abl. of firmamentum firmament. Prefer over support/prop as sole primary.",
    ),
    "quo": _cur(
        "in/from which",
        ["in which", "from which", "by which", "where (also)"],
        "Gen1–3+ quo — relative abl. in/from which (in die quo / de quo / ex quo). Prefer over where-only when contextual.",
    ),

    # v0.1.18 Wave 12 — Gen1–3 Scriba FULL residual (S1–S4 + MUST_FIX + cheap book-wide)
    # (Mahomes/Scriba; Wave 11 PASS; Hold Critic→Argus; FULL_PROMOTE still NO)
    # --- S1 hard false friends ---
    "feminam": _cur(
        "female",
        ["female", "woman (acc.)", "female (of pair)"],
        "Gen.1.27+ feminam — female (masculum et feminam). NEVER thigh. Unshippable if thigh.",
    ),
    "caro": _cur(
        "flesh",
        ["flesh", "meat", "body (flesh)"],
        "Gen.2.23+ caro — flesh. NEVER dearly. Unshippable if dearly.",
    ),
    "carne": _cur(
        "flesh",
        ["flesh", "of flesh", "from flesh (abl.)"],
        "Gen.2.23+ carne — flesh (abl.). NEVER carnal-adj as sole primary.",
    ),
    "costam": _cur(
        "rib",
        ["rib", "a rib (acc.)"],
        "Gen.2.22 costam — rib. NEVER spice/aromatic plant. Unshippable if spice.",
    ),
    "costis": _cur(
        "ribs",
        ["ribs", "from the ribs (abl.pl.)"],
        "Gen.2.21 costis — ribs. NEVER spice/aromatic plant. Unshippable if spice.",
    ),
    "tigris": _cur(
        "Tigris (river)",
        ["Tigris", "Tigris (river)", "the river Tigris"],
        "Gen.2.14 Tigris — river name. NEVER tiger. Unshippable if tiger.",
    ),
    "vadit": _cur(
        "goes / flows",
        ["goes", "flows", "advances"],
        "Gen.2.14 vadit — vādō goes/flows (river). NEVER fight a duel. Unshippable if duel.",
    ),
    "auram": _cur(
        "breeze",
        ["breeze", "air", "breath of wind (acc.)"],
        "Gen.3.8 auram — breeze (ad auram post meridiem). NEVER gold. Unshippable if gold.",
    ),
    "maledictus": _cur(
        "cursed",
        ["cursed", "accursed", "under a curse"],
        "Gen.3.14+ maledictus — cursed. NEVER insult/reproach/taunt as sole primary.",
    ),
    "maledicta": _cur(
        "cursed",
        ["cursed", "accursed (f.)", "under a curse"],
        "Gen.3.17 maledicta — cursed (terra). NEVER insult/reproach/taunt.",
    ),
    # --- S2 ---
    "os_bone": _cur(
        "bone",
        ["bone", "bone (of the body)"],
        "Verse-context: Gen.2.23 / 29.14 os = bone (os ex ossibus / Os meum). Mouth elsewhere. Mirror Ada pattern.",
    ),
    "spiraculum": _cur(
        "breath",
        ["breath", "breath of life", "spirit/breath"],
        "Gen.2.7 spiraculum — breath (spiraculum vitae). NEVER air-hole/vent as sole primary.",
    ),
    "divisit": _cur(
        "he divided",
        ["he divided", "divided", "separated"],
        "Gen.1.4 divisit — dīvidō perfect he divided. NEVER division N as sole primary.",
    ),
    "simile": _cur(
        "like",
        ["like", "similar", "a like (n.)"],
        "Gen.2.18 simile — like (adj./n.). Prefer like over comparison as sole primary.",
    ),
    "optimum": _cur(
        "best",
        ["best", "very good", "excellent (adj. n./acc.)"],
        "Gen.2.12 optimum — best ADJ. NEVER well/cheaply ADV as sole primary.",
    ),
    "agri": _cur(
        "of the field",
        ["of the field", "field (gen.)", "of the land"],
        "Gen.2.5 agri — gen. of ager of the field. NEVER wild (of plants) as sole primary.",
    ),
    "uni": _cur(
        "one",
        ["one", "to/for one", "a single"],
        "Gen.2.11 uni — ūnus dat./… one. NEVER unite V.",
    ),
    "una": _cur(
        "one",
        ["one", "one (f.)", "a single"],
        "Gen.2.24 una — ūnus f. one (caro una). Prefer one over together-only.",
    ),
    "aperti": _cur(
        "opened",
        ["opened", "were opened", "opened (ppl.)"],
        "Gen.3.7 aperti — aperiō ppl. opened (aperti sunt oculi).",
    ),
    "volatile": _cur(
        "flying creature / bird",
        ["flying creature", "bird", "that which flies"],
        "Gen.1.20+ volatile — flying creature/bird. Prefer birds/flying over fleeting/transient.",
    ),
    "volatilia": _cur(
        "birds / flying creatures",
        ["birds", "flying creatures", "fowl"],
        "Gen.2.20 volatilia — birds/flying creatures.",
    ),
    "volatilibus": _cur(
        "to/for the birds",
        ["to the birds", "for flying creatures", "birds (dat./abl.pl.)"],
        "Gen.1.26+ volatilibus — birds/flying creatures.",
    ),
    "eo": _cur(
        "from it / because",
        ["from it", "because", "thereby", "by that"],
        "Gen1–3 eo — ex eo from it; eo quod because. Prefer from it/because over there-to.",
    ),
    "juxta": _cur(
        "according to",
        ["according to", "after (kind)", "near (also)"],
        "Gen.1.11+ juxta genus — according to (kind). Prefer according to over near-only.",
    ),
    "quocumque": _cur(
        "whichever",
        ["whichever", "in whichever (day)", "whatever"],
        "Gen.2.17/3.5 in quocumque die — whichever (day). Prefer whichever over wherever-only.",
    ),
    "cumque": _cur(
        "and when",
        ["and when", "and whenever", "when"],
        "Gen.2.21/3.7 cumque — and when. Prefer and when over at-any-time.",
    ),
    "omnia": _cur(
        "all",
        ["all", "all things", "everything"],
        "Gen.3.14 omnia — all. Prefer all over in-all-respects.",
    ),
    "omnis": _cur(
        "all",
        ["all", "every", "the whole"],
        "Gen.2.1 omnis — all. Prefer all over all-men.",
    ),
    "omni": _cur(
        "all / every",
        ["all", "every", "to/for every"],
        "Gen1–3 omni — all/every.",
    ),
    "cuncta": _cur(
        "all",
        ["all", "all things", "the whole"],
        "Gen.1.31+ cuncta — all. Prefer all over altogether/in-a-body.",
    ),
    "cunctis": _cur(
        "to/for all",
        ["to all", "for all", "all (dat./abl.pl.)"],
        "Gen.1.30+ cunctis — all. Prefer all over altogether/in-a-body.",
    ),
    "cunctorum": _cur(
        "of all",
        ["of all", "of everyone", "all (gen.pl.)"],
        "Gen.3.20 cunctorum — of all.",
    ),
    # --- S3 ---
    "septimo": _cur(
        "seventh",
        ["seventh", "on the seventh", "the seventh"],
        "Gen.2.2–3 septimo — seventh (ordinal). Prefer seventh over bare seven.",
    ),
    "secundus": _cur(
        "second",
        ["second", "the second"],
        "Gen.1.8 secundus — second (ordinal). Prefer second over next/following.",
    ),
    "secundi": _cur(
        "of the second / second",
        ["of the second", "second (gen.)", "the second"],
        "Gen.2.13 secundi — second (ordinal gen.).",
    ),
    "nostram": _cur(
        "our",
        ["our", "ours (f.acc.)", "our (image)"],
        "Gen.1.26 nostram — our (ad imaginem nostram). Prefer our over we/us.",
    ),
    "vestri": _cur(
        "your (pl.)",
        ["your", "of you (pl.)", "yours"],
        "Gen.3.5 vestri — your (pl.). Prefer your over bare you/ye.",
    ),
    "replete": _cur(
        "fill",
        ["fill", "fill ye", "replenish (imperative)"],
        "Gen.1.22/28 replete — repleō imperative fill. Prefer fill over fill-again.",
    ),
    # --- S4 factum family ---
    "factum": _cur(
        "was made / done",
        ["was made", "was done", "it was made"],
        "Gen.1.7+ factum est — was made/done. NEVER happen/come about as sole primary.",
    ),
    "facta": _cur(
        "was made / done",
        ["was made", "was done", "things made (also)"],
        "Gen.1.3 facta — was made/done (facta est lux). NEVER happen as sole primary.",
    ),
    "factus": _cur(
        "was made / became",
        ["was made", "became", "made (m.)"],
        "Gen.2.7/3.22 factus — was made/became. NEVER happen as sole primary.",
    ),
    # --- MUST_FIX ---
    "enim": _cur(
        "for",
        ["for", "for (conj.)", "indeed (also)"],
        "Gen.2.5+ enim — for (postpositive conj.). Prefer for over namely.",
    ),
    "adjutor": _cur(
        "helper",
        ["helper", "help-mate", "assistant"],
        "Gen.2.20 adjutor — helper (adjutor similis). Prefer helper over deputy.",
    ),
    "pulchrum": _cur(
        "beautiful",
        ["beautiful", "fair", "lovely"],
        "Gen.2.9/3.6 pulchrum — beautiful. Prefer beautiful over pretty.",
    ),
    "generationes": _cur(
        "generations / account",
        ["generations", "account", "genealogy"],
        "Gen.2.4 generationes — generations/account (hae sunt generationes).",
    ),
    "pro_inplace": _cur(
        "in place of",
        ["in place of", "instead of", "for (in exchange)"],
        "Verse-context Gen.2.21 pro ea — in place of.",
    ),
    "dedi": _cur(
        "I have given",
        ["I have given", "I gave", "I granted"],
        "Gen.1.29 dedi — dō perfect I have given.",
    ),
    "nascitur": _cur(
        "is produced / found",
        ["is produced", "is found", "rises / is born"],
        "Gen.2.11 nascitur — is produced/found (ubi nascitur aurum).",
    ),
    "formatis": _cur(
        "having formed",
        ["having formed", "when (they) had been formed", "formed (abl.abs.)"],
        "Gen.2.19 Formatis — formō abl.abs. having formed.",
    ),
    "lignum": _cur(
        "tree",
        ["tree", "wood", "timber"],
        "Gen1–3 lignum — tree (lignum vitae / scientiae). Prefer tree(s) over bare wood.",
    ),
    "ligni": _cur(
        "of the tree",
        ["of the tree", "of wood", "tree (gen.)"],
        "Gen1–3 ligni — of the tree. Prefer tree over bare wood.",
    ),
    "ligno": _cur(
        "from/on the tree",
        ["from the tree", "on the tree", "tree (abl.)"],
        "Gen1–3 ligno — from/on the tree. Prefer tree over bare wood.",
    ),
    "ligna": _cur(
        "trees",
        ["trees", "wood (pl.)", "timber"],
        "Gen.1.29 ligna — trees. Prefer trees over bare wood.",
    ),
    "lignorum": _cur(
        "of the trees",
        ["of the trees", "of the woods", "trees (gen.pl.)"],
        "Gen.3.2 lignorum — of the trees.",
    ),
    "lignis": _cur(
        "trees / woods",
        ["trees", "woods", "with trees (abl.pl.)"],
        "lignis — trees/woods. Prefer trees over bare wood.",
    ),
    "tunicas": _cur(
        "garments",
        ["garments", "tunics", "coats"],
        "Gen.3.21 tunicas — garments (tunicas pelliceas). Prefer garments over undergarment/shirt.",
    ),
    "ne": _cur(
        "lest / do not",
        ["lest", "do not", "that not"],
        "Gen.2.17+ ne — lest / do not (ne comedas).",
    ),
    "mulier": _cur(
        "woman",
        ["woman", "wife"],
        "Genesis mulier — woman/wife. NEVER mistress. Wave 12: drop mistress from senses.",
    ),
    "mulierem": _cur(
        "woman",
        ["woman", "wife (acc.)"],
        "Genesis mulierem — woman/wife. NEVER mistress.",
    ),
    "mulieri": _cur(
        "to/for the woman",
        ["to the woman", "for the woman", "wife (dat.)"],
        "Gen.3.16 Mulieri — to/for the woman. NEVER mistress.",
    ),
    "virago": _cur(
        "woman (from vir)",
        ["woman (from vir)", "woman", "female (Vulgate etym.)"],
        "Gen.2.23 Virago — Vulgate etym. from vir (de viro sumpta). Keep etym. sense; not warlike as sole primary.",
    ),
    # --- cheap book-wide ---
    "bela": _cur(
        "Bela",
        ["Bela", "Bela (proper name)"],
        "Gen.36.32+ Bela — proper name.",
    ),
    "venerit": _cur(
        "will have come",
        ["will have come", "shall have come", "comes (fut.perf.)"],
        "Gen.32.8+ venerit — veniō fut.perf. will have come.",
    ),

}




# Map surface lemma_key → curated gloss key (defaults to itself if in CURATED_GLOSS_DEFS).
# Also catch declined Dominus/Deus forms that naive stemming mis-assigns.
CURATED_SURFACE_ALIASES: dict[str, str] = {
    # Dominus family → lord/master (block domina / dominor false hits)
    "dominus": "dominus",
    "domine": "domine",
    "domini": "domini",
    "domino": "domino",
    "dominum": "dominum",
    "dominos": "dominus",
    "dominis": "dominus",
    "dominorum": "dominus",
    # Deus family → God (block deut/misuse). Do NOT alias bare "de" (prep).
    "deus": "deus",
    "dei": "dei",
    "deo": "deo",
    "deum": "deum",
    "deos": "deus",
    "deis": "deus",
    "deorum": "deus",
    # esse / sum
    "sum": "sum",
    "es": "es",
    "est": "est",
    "sumus": "sumus",
    "estis": "estis",
    "sunt": "sunt",
    "eram": "eram",
    "eras": "eras",
    "erat": "erat",
    "erant": "erant",
    "fui": "fui",
    "fuit": "fuit",
    "fuerunt": "fuerunt",
    "esse": "esse",
    # ejus
    "ejus": "ejus",
    "eius": "eius",
    # v0.1.2 closed-class + life/light + -que forms
    "et": "et",
    "in": "in",
    "ad": "ad",
    "de": "de",
    "super": "super",
    "qui": "qui",
    "mei": "mei",
    "mi": "mi",
    "ubi": "ubi",
    "num": "num",
    "vita": "vita",
    "vitae": "vitae",
    "lux": "lux",
    "vocavitque": "vocavitque",
    "benedixitque": "benedixitque",
    # v0.1.3 meus-family declined forms + quis (block w:mei urinate / w:qui how?)
    "meus": "meus",
    "mea": "mea",
    "meum": "meum",
    "meae": "meae",
    "meo": "meo",
    "meam": "meam",
    "meos": "meos",
    "meas": "meas",
    "meorum": "meorum",
    "mearum": "mearum",
    "meis": "meis",
    "quis": "quis",
    # v0.1.4 illud/ille-family + manus-family (block illūdō sexual / maneō sexual overnight)
    "illud": "illud",
    "ille": "ille",
    "illa": "illa",
    "illum": "illum",
    "illam": "illam",
    "illius": "illius",
    "illi": "illi",
    "illo": "illo",
    "illis": "illis",
    "illos": "illos",
    "illas": "illas",
    "illae": "illae",
    "illorum": "illorum",
    "illarum": "illarum",
    "manus": "manus",
    "manum": "manum",
    "manu": "manu",
    "manui": "manui",
    "manibus": "manibus",
    "manuum": "manuum",
    # v0.1.5 Adam proper name (block w:adam / adamō lust)
    "adam": "adam",
    # v0.1.6 Adam genitive Adæ/Adae (block w:adar plow carefully)
    "adae": "adae",
    # v0.1.7 terra NOUN family + enclitics (block w:terr / terreō frighten)
    "terra": "terra",
    "terram": "terram",
    "terrae": "terrae",
    "terras": "terras",
    "terris": "terris",
    "terrarum": "terrarum",
    "terraque": "terra",
    "terramque": "terram",
    "terraeque": "terrae",
    "terrasque": "terras",
    "terrisque": "terris",
    "terrarumque": "terrarum",
    # v0.1.8 Wave 2 families + enclitics
    "caelum": "caelum",
    "caeli": "caeli",
    "caelo": "caelo",
    "caelos": "caelos",
    "caelis": "caelis",
    "caelorum": "caelorum",
    "caelumque": "caelum",
    "caelique": "caeli",
    "caeloque": "caelo",
    "caelosque": "caelos",
    "caelisque": "caelis",
    "caelorumque": "caelorum",
    "dies": "dies",
    "die": "die",
    "diem": "diem",
    "diei": "diei",
    "diebus": "diebus",
    "dierum": "dierum",
    "diesque": "dies",
    "dieque": "die",
    "diemque": "diem",
    "dieique": "diei",
    "diebusque": "diebus",
    "dierumque": "dierum",
    "lucem": "lucem",
    "lucis": "lucis",
    "luce": "luce",
    "luci": "luci",
    "lucemque": "lucem",
    "aqua": "aqua",
    "aquae": "aquae",
    "aquam": "aquam",
    "aquas": "aquas",
    "aquarum": "aquarum",
    "aquis": "aquis",
    "aquaque": "aqua",
    "aquaeque": "aquae",
    "aquamque": "aquam",
    "aquasque": "aquas",
    "aquarumque": "aquarum",
    "aquisque": "aquis",
    "tenebrae": "tenebrae",
    "tenebras": "tenebras",
    "tenebris": "tenebris",
    "tenebrarum": "tenebrarum",
    "tenebraeque": "tenebrae",
    "tenebrasque": "tenebras",
    "tenebrisque": "tenebris",
    "faciem": "faciem",
    "facie": "facie",
    "facies": "facies",
    "faciemque": "faciem",
    "facieque": "facie",
    "faciesque": "facies",
    "anima": "anima",
    "animam": "animam",
    "animae": "animae",
    "animas": "animas",
    "animarum": "animarum",
    "animo": "animo",
    "animis": "animis",
    "animum": "animum",
    "animaque": "anima",
    "animamque": "animam",
    "animaeque": "animae",
    "animasque": "animas",
    "imaginem": "imaginem",
    "imago": "imago",
    "imagine": "imagine",
    "imaginemque": "imaginem",
    "species": "species",
    "speciem": "speciem",
    "speciesque": "species",
    "speciemque": "speciem",
    "stella": "stella",
    "stellas": "stellas",
    "stellae": "stellae",
    "stellis": "stellis",
    "stellarum": "stellarum",
    "stellasque": "stellas",
    "stellaque": "stella",
    # v0.1.9 Wave 3 pronouns
    "tibi": "tibi",
    "ei": "ei",
    "eos": "eos",
    "eis": "eis",
    "ea": "ea",
    "eas": "eas",
    "suas": "suas",
    "suum": "suum",
    "eam": "eam",
    "hoc": "hoc",
    "vobis": "vobis",
    # v0.1.10 Wave 4 sum leftovers + enclitics
    "sit": "sit",
    "sitque": "sit",
    "erunt": "erunt",
    "eruntque": "erunt",
    "essem": "essem",
    "esses": "esses",
    "esset": "esset",
    "essent": "essent",
    "sint": "sint",
    "sim": "sim",
    "sis": "sis",
    "simus": "simus",
    "sitis": "sitis",
    "ero": "ero",
    "eroque": "ero",
    "eris": "eris",
    "erisque": "eris",
    "erit": "erit",
    "eritque": "erit",
    "erimus": "erimus",
    "erimusque": "erimus",
    "eritis": "eritis",
    "fuerit": "fuerit",
    "fuerint": "fuerint",
    "fuisset": "fuisset",
    # v0.1.11 Wave 5 proper names / false friends + enclitics
    "sara": "sara",
    "saram": "saram",
    "sarae": "sarae",
    "sarai": "sarai",
    "lot": "lot",
    "edom": "edom",
    "sex": "sex",
    "venit": "venit",
    "venitque": "venit",
    "venite": "venite",
    "veniteque": "venite",
    "adamam": "adamam",
    "adamae": "adamae",
    "bala": "bala",
    "balam": "balam",
    "balae": "balae",
    "her": "her",
    "sale": "sale",
    "salem": "salem",
    # v0.1.12 Wave 6 V-over-N mid pack prefer N + enclitics
    "domus": "domus",
    "domum": "domum",
    "domo": "domo",
    "domui": "domui",
    "domi": "domi",
    "domos": "domos",
    "domibus": "domibus",
    "domusque": "domus",
    "domumque": "domum",
    "domoque": "domo",
    "domuique": "domui",
    "domique": "domi",
    "domosque": "domos",
    "domibusque": "domibus",
    "locus": "locus",
    "locum": "locum",
    "loco": "loco",
    "loci": "loci",
    "locis": "locis",
    "locumque": "locum",
    "locoque": "loco",
    "locisque": "locis",
    "servus": "servus",
    "servum": "servum",
    "servi": "servi",
    "servo": "servo",
    "servos": "servos",
    "servorum": "servorum",
    "servis": "servis",
    "servam": "servam",
    "servumque": "servum",
    "servosque": "servos",
    "servisque": "servis",
    "pactum": "pactum",
    "pactumque": "pactum",
    "peccatum": "peccatum",
    "peccati": "peccati",
    "peccatumque": "peccatum",
    "vox": "vox",
    "vocem": "vocem",
    "voce": "voce",
    "voci": "voci",
    "vocemque": "vocem",
    "voceque": "voce",
    "opus": "opus",
    "opere": "opere",
    "opera": "opera",
    "operis": "operis",
    "operi": "operi",
    "operibus": "operibus",
    "opusque": "opus",
    "opereque": "opere",
    "operaque": "opera",
    "genus": "genus",
    "genere": "genere",
    "generis": "generis",
    "generum": "generum",
    "genusque": "genus",
    "genereque": "genere",
    "boves": "boves",
    "bovesque": "boves",
    "ancilla": "ancilla",
    "ancillam": "ancillam",
    "ancillae": "ancillae",
    "ancillas": "ancillas",
    "ancillasque": "ancillas",
    "ancillamque": "ancillam",
    "vestem": "vestem",
    "veste": "veste",
    "vestibus": "vestibus",
    "vestium": "vestium",
    "vestibusque": "vestibus",
    "pars": "pars",
    "partem": "partem",
    "parte": "parte",
    "partes": "partes",
    "partibus": "partibus",
    "partemque": "partem",
    "nomen": "nomen",
    "nomina": "nomina",
    "nominibus": "nominibus",
    "nomenque": "nomen",
    "nominaque": "nomina",
    "porta": "porta",
    "portam": "portam",
    "portas": "portas",
    "portamque": "portam",
    "portasque": "portas",
    "potum": "potum",
    "potus": "potus",
    "potumque": "potum",

    # v0.1.13 Wave 7 high-value stubs + Ada/Sella + enclitics
    "suo": "suo",
    "suam": "suam",
    "suae": "suae",
    "suis": "suis",
    "sui": "sui",
    "suos": "suos",
    "sua": "sua",
    "suorum": "suorum",
    "suarum": "suarum",
    "suoque": "suo",
    "suamque": "suam",
    "suaeque": "suae",
    "suisque": "suis",
    "suique": "sui",
    "suosque": "suos",
    "suaque": "sua",
    "tuus": "tuus",
    "tua": "tua",
    "tuum": "tuum",
    "tui": "tui",
    "tuo": "tuo",
    "tuam": "tuam",
    "tuae": "tuae",
    "tuis": "tuis",
    "tuos": "tuos",
    "tuas": "tuas",
    "tuorum": "tuorum",
    "tuarum": "tuarum",
    "tuusque": "tuus",
    "tuaque": "tua",
    "tuumque": "tuum",
    "tuique": "tui",
    "tuoque": "tuo",
    "tuamque": "tuam",
    "tuaeque": "tuae",
    "tuisque": "tuis",
    "quem": "quem",
    "quemque": "quem",
    "quid": "quid",
    "quibus": "quibus",
    "quibusque": "quibus",
    "haec": "haec",
    "hae": "hae",
    "hanc": "hanc",
    "hancque": "hanc",
    "cui": "cui",
    "nos": "nos",
    "nobis": "nobis",
    "nobisque": "nobis",
    "se": "se",
    "sese": "se",
    "sibi": "sibi",
    "vos": "vos",
    "his": "his",
    "eorum": "eorum",
    "eorumque": "eorum",
    "dicens": "dicens",
    "dicentes": "dicentes",
    "respondit": "respondit",
    "responderunt": "responderunt",
    "tulit": "tulit",
    "appellavit": "appellavit",
    "appellavitque": "appellavitque",
    "viventem": "viventem",
    "viventis": "viventis",
    "vescendum": "vescendum",
    "fecerat": "fecerat",
    "operaretur": "operaretur",
    "fructu": "fructu",
    "fructuque": "fructu",
    "unus": "unus",
    "unum": "unum",
    "duo": "duo",
    "faciamus": "faciamus",
    "multiplicamini": "multiplicamini",
    "crescite": "crescite",
    "fecisti": "fecisti",
    "praecepit": "praecepit",
    "praeceperam": "praeceperam",
    "comederes": "comederes",
    "comedisti": "comedisti",
    "adduxit": "adduxit",
    "moventur": "moventur",
    "facientem": "facientem",
    "faciens": "faciens",
    "dixerunt": "dixerunt",
    "dabo": "dabo",
    "viam": "viam",
    "viamque": "viam",
    "sumptus": "sumptus",
    "ferebatur": "ferebatur",
    "dividat": "dividat",
    "divisitque": "divisitque",
    "germinet": "germinet",
    "protulit": "protulit",
    "praeesset": "praeesset",
    "omnique": "omnique",
    "factumque": "factumque",
    "lignumque": "lignumque",
    "tecum": "tecum",
    "mecum": "mecum",
    "vobiscum": "vobiscum",
    "peperit": "peperit",
    "vixit": "vixit",
    "vixitque": "vixitque",
    "abiit": "abiit",
    "habitavit": "habitavit",
    "apparuit": "apparuit",
    "misit": "misit",
    "venerunt": "venerunt",
    "habebat": "habebat",
    "vidisset": "vidisset",
    "quidquam": "quidquam",
    "conspectu": "conspectu",
    "rursumque": "rursumque",
    "tres": "tres",
    "oves": "oves",
    "ovium": "ovium",
    "joseph": "joseph",
    "abraham": "abraham",
    "isaac": "isaac",
    "esau": "esau",
    "noe": "noe",
    "laban": "laban",
    "rachel": "rachel",
    "cain": "cain",
    "lamech": "lamech",
    "benjamin": "benjamin",
    "nachor": "nachor",
    "abimelech": "abimelech",
    "sem": "sem",
    "rebecca": "rebecca",
    "ruben": "ruben",
    "ismael": "ismael",
    "henoch": "henoch",
    "ephraim": "ephraim",
    "sichem": "sichem",
    "bethel": "bethel",
    "ada": "ada",
    "sella": "sella",
    "sellae": "sellae",

    # v0.1.14 Wave 8 Gen1–3 stubs + high-freq burn-down + facies_make
    "subjicite": "subjicite",
    "dominamini": "dominamini",
    "dii": "dii",
    "requievit": "requievit",
    "sanctificavit": "sanctificavit",
    "formavit": "formavit",
    "inspiravit": "inspiravit",
    "morieris": "morieris",
    "moriemini": "moriemini",
    "decepit": "decepit",
    "conteret": "conteret",
    "relinquet": "relinquet",
    "adhaerebit": "adhaerebit",
    "induit": "induit",
    "ejecitque": "ejecitque",
    "collocavit": "collocavit",
    "facies_make": "facies_make",
    "deditque": "deditque",
    "da": "da",
    "videns": "videns",
    "praeceperat": "praeceperat",
    "facere": "facere",
    "audisset": "audisset",
    "aedificavit": "aedificavit",
    "multiplicabo": "multiplicabo",
    "concepit": "concepit",
    "timere": "timere",
    "adoravit": "adoravit",
    "nolite": "nolite",
    "flevit": "flevit",
    "viditque": "viditque",
    "praecepitque": "praecepitque",
    "accepit": "accepit",
    "suus": "suus",
    "mambre": "mambre",
    "ephron": "ephron",
    "simeon": "simeon",
    "japheth": "japheth",
    "seir": "seir",
    "agar": "agar",
    "abrahae": "abrahae",
    "lia": "lia",
    "liae": "liae",
    "abel": "abel",
    "heber": "heber",
    "thare": "thare",
    "gessen": "gessen",

    # v0.1.15 Wave 9 Gen1–3 ship-blocks
    "similis": "similis",
    "ornatus": "ornatus",
    "qua": "qua",
    "quae": "quae",
    "quare": "quare",

    # v0.1.16 Wave 10 Gen1–3 wrong-primary blockers
    "luminaria": "luminaria",
    "luminare": "luminare",
    "humo": "humo",
    "comedit": "comedit",
    "comedi": "comedi",
    "me": "me",
    "quod": "quod",
    "vero": "vero",
    "scientiae": "scientiae",
    "quartus": "quartus",
    "secundum": "secundum",
    "jumenta": "jumenta",
    "firmamentum": "firmamentum",
    "quam": "quam",

    # v0.1.17 Wave 11 Gen1–3 remaining 22 hard wrong primaries + soft
    "maria": "maria",
    "habens": "habens",
    "habent": "habent",
    "tertius": "tertius",
    "tertii": "tertii",
    "signa": "signa",
    "annos": "annos",
    "grandia": "grandia",
    "quintus": "quintus",
    "sextus": "sextus",
    "e": "e",
    "rem": "rem",
    "uxori": "uxori",
    "scientes": "scientes",
    "sciens": "sciens",
    "amborum": "amborum",
    "abscondit": "abscondit",
    "dedit": "dedit",
    "conceptus": "conceptus",
    "paries": "paries",
    "vivat": "vivat",
    "flammeum": "flammeum",
    "firmamento": "firmamento",
    "quo": "quo",

    # v0.1.18 Wave 12 Gen1–3 Scriba FULL residual + MUST_FIX + cheap
    "feminam": "feminam",
    "caro": "caro",
    "carne": "carne",
    "costam": "costam",
    "costis": "costis",
    "tigris": "tigris",
    "vadit": "vadit",
    "auram": "auram",
    "maledictus": "maledictus",
    "maledicta": "maledicta",
    "spiraculum": "spiraculum",
    "divisit": "divisit",
    "simile": "simile",
    "optimum": "optimum",
    "agri": "agri",
    "uni": "uni",
    "una": "una",
    "aperti": "aperti",
    "volatile": "volatile",
    "volatilia": "volatilia",
    "volatilibus": "volatilibus",
    "eo": "eo",
    "juxta": "juxta",
    "quocumque": "quocumque",
    "cumque": "cumque",
    "omnia": "omnia",
    "omnis": "omnis",
    "omni": "omni",
    "cuncta": "cuncta",
    "cunctis": "cunctis",
    "cunctorum": "cunctorum",
    "septimo": "septimo",
    "secundus": "secundus",
    "secundi": "secundi",
    "nostram": "nostram",
    "vestri": "vestri",
    "replete": "replete",
    "factum": "factum",
    "facta": "facta",
    "factus": "factus",
    "enim": "enim",
    "adjutor": "adjutor",
    "pulchrum": "pulchrum",
    "generationes": "generationes",
    "dedi": "dedi",
    "nascitur": "nascitur",
    "formatis": "formatis",
    "lignum": "lignum",
    "ligni": "ligni",
    "ligno": "ligno",
    "ligna": "ligna",
    "lignorum": "lignorum",
    "lignis": "lignis",
    "tunicas": "tunicas",
    "ne": "ne",
    "mulier": "mulier",
    "mulierem": "mulierem",
    "mulieri": "mulieri",
    "virago": "virago",
    "bela": "bela",
    "venerit": "venerit",

}





# Verse-context curated overrides: (verse_id, lemma_key) → curated gloss key.
# Applied in build() before generic resolve_gloss (Wave 7+).
VERSE_GLOSS_OVERRIDES: dict[tuple[str, str], str] = {
    # Gen.4.23 Adæ = Ada (Lamech's wife), NOT Adam (gen.)
    ("Gen.4.23", "adae"): "ada",
    ("Gen.36.2", "ada"): "ada_esau",
    ("Gen.36.4", "ada"): "ada_esau",
    ("Gen.36.10", "ada"): "ada_esau",
    ("Gen.36.12", "ada"): "ada_esau",
    ("Gen.36.16", "ada"): "ada_esau",
    # Gen.6.14–16 / 18.29 (+ same faciō 2sg fut.) facies = you will make/do — NOT face N
    ("Gen.6.14", "facies"): "facies_make",
    ("Gen.6.15", "facies"): "facies_make",
    ("Gen.6.16", "facies"): "facies_make",
    ("Gen.18.25", "facies"): "facies_make",
    ("Gen.18.29", "facies"): "facies_make",
    ("Gen.20.13", "facies"): "facies_make",
    ("Gen.21.23", "facies"): "facies_make",
    ("Gen.47.29", "facies"): "facies_make",
    # Wave 12: os = bone (not mouth) at Gen.2.23 and Gen.29.14
    ("Gen.2.23", "os"): "os_bone",
    ("Gen.29.14", "os"): "os_bone",
    # Wave 12: Gen.2.21 pro ea = in place of
    ("Gen.2.21", "pro"): "pro_inplace",
}


def normalize_latin_surface(s: str) -> str:
    s = unicodedata.normalize("NFC", s)
    return s


def lemma_key(s: str) -> str:
    """Lowercase lookup key: fold æ/œ, strip combining marks, drop punctuation."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("æ", "ae").replace("Æ", "ae").replace("œ", "oe").replace("Œ", "oe")
    s = s.lower()
    s = re.sub(r"[^a-z]", "", s)
    return s


def has_diaeresis(surface: str) -> bool:
    if re.search(r"[ëïöüÿËÏÖÜŸ]", surface):
        return True
    nfd = unicodedata.normalize("NFD", surface)
    return "\u0308" in nfd


def ecclesiastical_phonetic(surface: str) -> tuple[str, bool]:
    """Return (phonetic, pending). Diaeresis (Noë, Israël) skips ae/oe digraph merge."""
    pending = False
    dia = has_diaeresis(surface)

    # Build char list with diaeresis flags per base letter
    nfd = unicodedata.normalize("NFD", surface)
    letters: list[tuple[str, bool]] = []
    i = 0
    while i < len(nfd):
        ch = nfd[i]
        if unicodedata.combining(ch):
            i += 1
            continue
        if ch in "æÆ":
            letters.append(("a", False))
            letters.append(("e", False))
            i += 1
            continue
        if ch in "œŒ":
            letters.append(("o", False))
            letters.append(("e", False))
            i += 1
            continue
        base = ch.lower()
        marked = False
        j = i + 1
        while j < len(nfd) and unicodedata.combining(nfd[j]):
            if nfd[j] == "\u0308":
                marked = True
            j += 1
        if base.isalpha():
            letters.append((base, marked))
        i = j

    if not letters:
        return ("", True)

    # Diaeresis (Noë, Israël, Ismaël, …): skip ae/oe digraph merge.
    # Wave 8: confirmed — emit split vowels; do NOT mark phoneticPending.
    _ = dia  # retained for clarity / future classical toggle

    def is_digraph(j: int) -> bool:
        return (
            j + 1 < len(letters)
            and letters[j][0] in ("a", "o")
            and letters[j + 1][0] == "e"
            and not letters[j][1]
            and not letters[j + 1][1]
        )

    def front_at(j: int) -> bool:
        return j < len(letters) and (letters[j][0] in FRONT or is_digraph(j))

    out: list[str] = []
    i = 0
    while i < len(letters):
        ch, marked = letters[i]
        nxt = letters[i + 1][0] if i + 1 < len(letters) else ""

        # ae/oe digraph → e UNLESS second vowel has diaeresis (Israël, Noë)
        if is_digraph(i):
            out.append("e")
            i += 2
            continue
        if ch == "s" and nxt == "c" and front_at(i + 2):
            out.append("sh")
            i += 2
            continue
        if ch == "x" and nxt == "c" and front_at(i + 2):
            out.append("ksh")
            i += 2
            continue
        if ch == "p" and nxt == "h":
            out.append("f")
            i += 2
            continue
        if ch == "t" and nxt == "h":
            out.append("t")
            i += 2
            continue
        if ch == "q" and nxt == "u":
            out.append("kw")
            i += 2
            continue
        if ch == "g" and nxt == "u" and i + 2 < len(letters) and letters[i + 2][0] in "aeiouy":
            out.append("gw")
            i += 2
            continue
        if (
            ch == "t"
            and nxt == "i"
            and i + 2 < len(letters)
            and letters[i + 2][0] in "aeiouy"
            and not (i > 0 and letters[i - 1][0] == "s")
        ):
            out.append("tsi")
            i += 2
            continue
        if ch == "c":
            out.append("ch" if front_at(i + 1) else "k")
            i += 1
            continue
        if ch == "g":
            out.append("j" if front_at(i + 1) else "g")
            i += 1
            continue
        if ch == "x":
            out.append("ks")
            i += 1
            continue
        if ch == "j":
            out.append("y")
            i += 1
            continue
        if ch == "v":
            out.append("v")
            i += 1
            continue
        vowel_map = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u", "y": "i"}
        if ch in vowel_map:
            out.append(vowel_map[ch])
            i += 1
            continue
        cons = {
            "b": "b", "d": "d", "f": "f", "h": "h", "k": "k", "l": "l", "m": "m",
            "n": "n", "p": "p", "r": "r", "s": "s", "t": "t", "z": "z", "w": "w",
        }
        if ch in cons:
            out.append(cons[ch])
            i += 1
            continue
        pending = True
        i += 1

    phonetic = "".join(out)
    if len(phonetic) < 1:
        pending = True
    return phonetic, pending


# --- Tokenize Latin verse ----------------------------------------------------

PUNCT_SPLIT = re.compile(r"(\s+|[.,:;!?«»\"'()\[\]—–\-]+)")


def tokenize_latin(verse_text: str) -> list[str]:
    parts = PUNCT_SPLIT.split(verse_text.strip())
    tokens = []
    for p in parts:
        if not p or p.isspace():
            continue
        if re.fullmatch(r"[.,:;!?«»\"'()\[\]—–\-]+", p):
            continue
        w = p.strip(".,:;!?«»\"'()[]—–")
        if w:
            tokens.append(normalize_latin_surface(w))
    return tokens


# --- Parse Vulgate USFX ------------------------------------------------------

def parse_vulgate(path: Path, book_id: str) -> dict[tuple[int, int], str]:
    text = path.read_text(encoding="utf-8")
    m = re.search(rf'<book id="{book_id}">(.*?)</book>', text, re.S)
    assert m, f"{book_id} not found in {path}"
    body = m.group(1)

    verses: dict[tuple[int, int], str] = {}
    cur_c = None
    cur_v = None
    buf: list[str] = []

    def flush():
        nonlocal cur_c, cur_v, buf
        if cur_c is not None and cur_v is not None:
            t = " ".join(buf)
            t = re.sub(r"\s+", " ", t).strip()
            t = re.sub(r"<[^>]+>", "", t).strip()
            if t:
                verses[(cur_c, cur_v)] = t
        buf = []

    for m in re.finditer(r"<(c|v|ve)\b([^>]*)/?>|([^<]+)", body):
        tag, attrs, txt = m.group(1), m.group(2) or "", m.group(3)
        if tag == "c":
            flush()
            cur_c = int(re.search(r'id="(\d+)"', attrs).group(1))
            cur_v = None
        elif tag == "v":
            flush()
            cur_v = int(re.search(r'id="(\d+)"', attrs).group(1))
        elif tag == "ve":
            flush()
            cur_v = None
        elif txt:
            piece = txt.strip()
            if piece and cur_v is not None:
                buf.append(piece)
    flush()
    return verses


def parse_douay(path: Path) -> dict[tuple[int, int], str]:
    text = path.read_text(encoding="utf-8")
    verses: dict[tuple[int, int], str] = {}
    for cm in re.finditer(
        r'<CHAPTER cnumber="(\d+)">(.*?)</CHAPTER>', text, re.S
    ):
        c = int(cm.group(1))
        for vm in re.finditer(
            r'<VERS vnumber="(\d+)">(.*?)</VERS>', cm.group(2), re.S
        ):
            v = int(vm.group(1))
            t = re.sub(r"<[^>]+>", "", vm.group(2))
            t = re.sub(r"\s+", " ", t).strip()
            verses[(c, v)] = t
    return verses


def load_drbo_douay() -> dict[str, str]:
    raw = DRBO_DOUAY.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DRBO_DOUAY_SHA256, DRBO_DOUAY
    return json.loads(raw)["verses"]


def load_drbo_first_par() -> dict[str, str]:
    return {k: t for k, t in load_drbo_douay().items() if k.startswith("1Chr.")}


def load_drbo_second_par() -> dict[str, str]:
    return {k: t for k, t in load_drbo_douay().items() if k.startswith("2Chr.")}


def load_drbo_first_esdras() -> dict[str, str]:
    return {k: t for k, t in load_drbo_douay().items() if k.startswith("Ezra.")}


def load_drbo_second_esdras() -> dict[str, str]:
    return {k: t for k, t in load_drbo_douay().items() if k.startswith("Neh.")}

def load_drbo_sirach() -> dict[tuple[int, int], str]:
    out: dict[tuple[int, int], str] = {}
    for k, t in load_drbo_douay().items():
        if k.startswith("Sir."):
            _, c, v = k.split(".")
            out[(int(c), int(v))] = t
    return out


def resolve_english(
    book: str,
    c: int,
    v: int,
    eng: dict[tuple[int, int], str],
    remap: dict[tuple[int, int], tuple[int, int] | None],
    curated: dict[tuple[int, int], str],
) -> tuple[str, str, list[dict]]:
    """Return (text, source_note, gap_meta_entries). Never show fake/dummy Challoner."""
    gaps: list[dict] = []
    if (c, v) in curated:
        gaps.append(
            {
                "vulgate": f"{book}.{c}.{v}",
                "reason": "eng-dra missing/dummy; curated Challoner PD",
                "resolution": "curated_challoner",
            }
        )
        return curated[(c, v)], "Douay-Rheims Challoner (curated PD)", gaps

    src_cv = remap.get((c, v), (c, v))
    text = eng.get(src_cv, "") if src_cv else ""
    if src_cv and src_cv != (c, v):
        gaps.append(
            {
                "vulgate": f"{book}.{c}.{v}",
                "douay": f"{book}.{src_cv[0]}.{src_cv[1]}",
                "reason": "versification remap (eng-dra drift)",
                "resolution": "remap",
            }
        )

    if not text or text.lower().startswith("dummy"):
        raise ValueError(f"eng-dra has no text for {book}.{c}.{v} (source {src_cv})")
    src = (
        f"Douay-Rheims Challoner (eng-dra {book}.{src_cv[0]}.{src_cv[1]})"
        if src_cv != (c, v)
        else "Douay-Rheims Challoner (eng-dra)"
    )
    return text, src, gaps


GENESIS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 12): (("fruit", "fruit,", 1),),
    (1, 30): (("the beasts", "beasts", 1),),
    (2, 5): (("spring", "sprung", 1),),
    (2, 6): (("out", "out of", 1),),
    (2, 10): (("out", "out of", 1),),
    (2, 13): (("Ethiopia", "Ethiopia.", 1),),
    (2, 15): (("for", "of", 1), ("keep", "to keep", 1),),
    (3, 1): (("made.", "had made.", 1),),
    (3, 14): (("the beasts", "beasts", 1),),
    (3, 18): (("eat", "shalt eat", 1),),
    (4, 11): (("hand,", "hand.", 1),),
    (4, 12): (("vagabond", "a vagabond", 1),),
    (4, 19): (("was Sella.", "Sella.", 1),),
    (4, 23): (("Sell:", "Sella:", 1),),
    (5, 11): (("the", "all the", 1),),
    (5, 13): (("forty", "and forty", 1),),
    (5, 29): (("earth", "earth,", 1),),
    (5, 30): (("and he", "and", 1),),
    (6, 1): (("them.", "them,", 1),),
    (6, 2): (("themselves", "to themselves", 1),),
    (6, 4): (("men and", "men, and", 1),),
    (6, 10): (("Japheth.\\", "Japheth.", 1),),
    (6, 19): (("each", "a", 1),),
    (6, 20): (("earth", "the earth", 1),),
    (7, 2): (("female.", "the female.", 1),),
    (7, 3): (("female.", "the female.", 1), ("seven,the", "seven, the", 1),),
    (7, 8): (("the beasts", "beasts", 1),),
    (7, 10): (("seven", "the seven", 1),),
    (7, 11): (("hundreth", "hundredth", 1), ("Noe", "Noe,", 1), ("open:", "opened:", 1),),
    (7, 14): (("and every fowl according to its kind, all", "all", 1), ("fly.", "fly,", 1),),
    (7, 17): (("earth.", "the earth.", 1),),
    (7, 23): (("to", "even to", 1),),
    (8, 13): (("hundreth", "hundredth", 1),),
    (8, 17): (("livings", "living", 1), ("increased", "increase", 1),),
    (9, 8): (("This", "Thus", 1),),
    (9, 12): (("will give", "give", 1),),
    (9, 22): (("Chaanan", "Chanaan", 1),),
    (9, 25): (("Chaanan,", "Chanaan,", 1), ("servants,", "servants", 1),),
    (10, 4): (("Cetthim,", "Cetthim", 1),),
    (10, 7): (("Chus: Saba", "Chus: Saba,", 1),),
    (10, 8): (("earth.", "the earth.", 1),),
    (10, 21): (("children", "the children", 1),),
    (10, 23): (("Gether:", "Gether,", 1),),
    (10, 27): (("Anduram,", "Aduram,", 1),),
    (10, 29): (("Jobab.", "Jobab. All these were the sons of Jectan.", 1),),
    (11, 3): (("them", "them with fire. And they had brick instead", 1),),
    (11, 7): (("may", "confound their tongue, that they may", 1),),
    (11, 10): (("old when he begot Arphaxad, two years after", "after", 1),),
    (11, 32): (("tow", "two", 1),),
    (12, 1): (("they", "thy", 1),),
    (12, 16): (("maidservants,", "maid servants,", 1),),
    (12, 18): (("wife.", "wife?", 1),),
    (12, 19): (("Now", "Now,", 1),),
    (14, 16): (("also", "also and", 1),),
    (14, 20): (("gace", "gave", 1),),
    (15, 5): (("thought", "brought", 1),),
    (15, 7): (("gibe", "give", 1),),
    (15, 11): (("carcasses,", "the carcasses,", 1),),
    (15, 21): (("Chanaanits,", "Chanaanites,", 1),),
    (16, 1): (("having", "but having", 1),),
    (16, 6): (("its", "as", 1),),
    (16, 14): (("Bared.", "Barad.", 1),),
    (16, 16): (("fourscore", "four score", 1),),
    (17, 3): (("tell", "fell", 1),),
    (17, 4): (("father.", "father", 1),),
    (17, 7): (("sad", "seed", 1),),
    (17, 11): (("h sign", "sign", 1),),
    (17, 14): (("dash", "flesh", 1),),
    (17, 16): (("shell", "shall", 1),),
    (17, 22): (("oil", "off", 1),),
    (18, 6): (("Sera,", "Sara,", 1),),
    (18, 12): (("old", "old and my lord is an old man, shall I give myself to pleasure?", 1),),
    (18, 13): (("Sera", "Sara", 1),),
    (18, 18): (("\"Seeing", "Seeing", 1),),
    (18, 26): (("And in", "find in", 1),),
    (18, 28): (("Ave", "five", 1),),
    (18, 30): (("And", "find", 1),),
    (18, 32): (("tell", "ten", 1),),
    (19, 1): (("ii in", "in", 1),),
    (19, 7): (("no not", "Do not", 1),),
    (19, 9): (("a,", "a", 1), ("0 And", "And", 1),),
    (19, 11): (("p they", "they", 1),),
    (19, 12): (("ally", "any", 1),),
    (19, 15): (("was-", "was", 1),),
    (19, 27): (("Lord, U", "Lord,", 1),),
    (19, 31): (("younger", "younger:", 1),),
    (19, 36): (("the two", "So the two", 1),),
    (19, 37): (("called", "she called", 1),),
    (19, 38): (("called", "she called", 1),),
    (20, 1): (("Cedes", "Cades", 1),),
    (20, 2): (("Oerara", "Gerara", 1),),
    (20, 4): (("justl", "just?", 1),),
    (20, 7): (("thins.", "thine.", 1),),
    (20, 13): (("I Thou", "Thou", 1),),
    (20, 18): (("ac- count", "account", 1),),
    (21, 31): (("both", "there both", 1),),
    (22, 2): (("a holocaust", "an holocaust", 1),),
    (22, 17): (("seashore:", "sea shore:", 1),),
    (23, 6): (("principle sepulchers:", "principal sepulchres:", 1),),
    (24, 10): (("forth", "forward", 1),),
    (24, 11): (("Evening,", "the evening,", 1), ("were", "are", 1),),
    (24, 16): (("exceedingly", "exceeding", 1),),
    (24, 52): (("WHich", "Which", 1),),
    (25, 2): (("to him", "him", 1),),
    (25, 32): (("me.", "me?", 1),),
    (26, 7): (("like", "kill", 1),),
    (26, 10): (("hadst thou", "hast thou", 1),),
    (26, 24): (("might,", "night,", 1),),
    (27, 20): (("son?", "son? He answered: It was the will of God, that what I sought came quickly in my way.", 1),),
    (27, 27): (("Lord", "the Lord", 1),),
    (27, 29): (("they", "thy", 1),),
    (27, 33): (("the even", "that even", 1),),
    (27, 38): (("Esac", "Esau", 1),),
    (27, 44): (("wrath", "the wrath", 1),),
    (28, 4): (("Abrabam", "Abraham", 1),),
    (28, 22): (("called", "be called", 1),),
    (29, 16): (("Richel.", "Rachel.", 1),),
    (29, 19): (("Lahan", "Laban", 1), ("thee", "to thee", 1),),
    (29, 24): (("Zalpha.", "Zelpha.", 1),),
    (29, 34): (("hi sname", "his name", 1),),
    (30, 21): (("Diana.", "Dina.", 1),),
    (30, 23): (("my", "away my", 1),),
    (30, 35): (("name", "same", 1),),
    (30, 37): (("robs", "rods", 1), ("place", "plane", 1),),
    (30, 41): (("roughs", "troughs", 1),),
    (30, 42): (("late ward, become", "lateward, became", 1),),
    (31, 6): (("utmost", "uttermost", 1),),
    (31, 7): (("changes", "changed", 1),),
    (31, 14): (("anything", "any thing", 1),),
    (31, 29): (("things", "thing", 1),),
    (32, 12): (("the multitude.", "multitude.", 1),),
    (32, 19): (("with the", "the", 1),),
    (34, 10): (("trade,and", "trade, and", 1),),
    (34, 12): (("dowery,,", "dowry,", 1),),
    (34, 15): (("way", "we", 1), ("we be", "be", 1),),
    (35, 19): (("that is", "this is", 1),),
    (35, 23): (("Zebulon.", "Zabulon.", 1),),
    (35, 25): (("Naphthali.", "Nephtali.", 1),),
    (36, 10): (("Rahnel", "Rahuel", 1),),
    (36, 11): (("Cenee.", "Cenez.", 1),),
    (36, 16): (("Bone", "sons", 1),),
    (36, 17): (("Base- math", "Basemath", 1),),
    (36, 32): (("Beer,", "Beor,", 1),),
    (37, 2): (("dock", "flock", 1), ("and of", "Bala and of", 1),),
    (37, 7): (("end", "and", 1),),
    (37, 12): (("docks,", "flocks,", 1),),
    (37, 16): (("docks.", "flocks.", 1),),
    (37, 18): (("be- fore", "before", 1),),
    (37, 21): (("end said:", "and said:", 1),),
    (37, 25): (("Calaad,", "Galaad,", 1),),
    (37, 34): (("an", "on", 1),),
    (37, 35): (("alibis", "all his", 1),),
    (38, 8): (("add", "said", 1),),
    (38, 10): (("be- cause", "because", 1),),
    (38, 23): (("a,lie:", "a lie:", 1),),
    (38, 24): (("a lie,", "Juda,", 1),),
    (39, 7): (("h And", "And", 1), ("'cast", "cast", 1),),
    (39, 9): (("hot", "not", 1), ("I sin", "sin", 1),),
    (39, 11): (("it certain", "a certain", 1), ("any,", "any", 1),),
    (39, 17): (("best", "hast", 1),),
    (40, 7): (("oountenance", "countenance", 1),),
    (40, 8): (("Both", "Doth", 1), ("dreamed. g The chief butler first told his dream: I saw before me a vine,", "dreamed.", 1),),
    (40, 13): (("shah", "shalt", 1),),
    (40, 15): (("I of", "of", 1),),
    (40, 16): (("bed", "had", 1), ("heed:", "head:", 1),),
    (40, 19): (("hand", "head", 1),),
    (40, 20): (("a.", "a", 1),),
    (41, 20): (("the devoured", "they devoured", 1),),
    (41, 30): (("scacity,", "scarcity,", 1),),
    (41, 36): (("consumed", "be consumed", 1),),
    (41, 43): (("govenor", "governor", 1),),
    (41, 45): (("Eyyptian tounge,", "Egyptian tongue,", 1), ("Asenth", "Aseneth", 1),),
    (41, 47): (("corm", "corn", 1),),
    (41, 52): (("Epharaim,", "Ephraim,", 1),),
    (42, 21): (("anguished", "anguish", 1),),
    (42, 25): (("binking", "binding", 1),),
    (42, 28): (("hehold", "behold", 1), ("thye", "they", 1),),
    (42, 37): (("unto", "into", 1),),
    (43, 3): (("atteststion", "attestation", 1),),
    (43, 7): (("Bring", "could we know that he would say: Bring", 1),),
    (43, 8): (("bou", "boy", 1),),
    (43, 14): (("Bod", "God", 1),),
    (43, 17): (("house.\\", "house.", 1),),
    (43, 27): (("uou", "you", 1),),
    (43, 30): (("becouse", "because", 1),),
    (43, 32): (("profane:)", "profane):", 1),),
    (44, 4): (("sendingfor", "sending for", 1),),
    (44, 8): (("silver?\\", "silver?", 1),),
    (44, 11): (("Them", "Then", 1),),
    (44, 14): (("place, )", "place),", 1),),
    (44, 17): (("should", "I should", 1),),
    (44, 18): (("hearer,", "nearer,", 1), ("ears,and", "ears, and", 1),),
    (44, 27): (("two.", "me two.", 1),),
    (44, 32): (("tht", "thy", 1),),
    (45, 2): (("heard. \\", "heard.", 1),),
    (45, 3): (("no", "not", 1),),
    (45, 8): (("whold", "whole", 1),),
    (45, 10): (("son's", "sons'", 1), ("gerds,", "herds,", 1),),
    (45, 11): (("remaining,)", "remaining),", 1),),
    (45, 15): ((",peak", "speak", 1),),
    (45, 19): (("for/", "for", 1),),
    (45, 20): (("house- hold", "household", 1),),
    (45, 22): (("Ave", "five", 1),),
    (45, 28): (("Iwill", "I will", 1),),
    (46, 6): (("seed:\"", "seed:", 1),),
    (46, 14): (("Elo", "Elon", 1),),
    (46, 15): (("Dins", "Dina", 1),),
    (46, 16): (("Cad:", "Gad:", 1),),
    (46, 17): (("Beer:", "Aser:", 1),),
    (46, 22): (("four- teen.", "fourteen.", 1),),
    (47, 3): (("Re", "We", 1),),
    (47, 7): (("to", "father to", 1),),
    (47, 13): (("op- pressed", "oppressed", 1),),
    (47, 15): (("net", "no", 1),),
    (47, 16): (("your", "me your", 1),),
    (47, 17): (("end", "and", 1),),
    (47, 19): (("thins,", "thine,", 1),),
    (47, 23): (("people : Be- hold", "people: Behold", 1),),
    (47, 30): (("end", "and", 1),),
    (48, 2): (("I thy", "thy", 1),),
    (48, 3): (("Lute,", "Luza,", 1),),
    (48, 7): (("Ohanaan", "Chanaan", 1),),
    (48, 13): (("bend,", "hand,", 1),),
    (48, 17): (("Ephraims", "Ephraim's", 1),),
    (48, 18): (("first- born,", "firstborn,", 1),),
    (48, 21): (("Be- hold", "Behold", 1),),
    (48, 22): (("a with", "with", 1),),
    (49, 6): (("\"be- cause", "because", 1),),
    (49, 11): (("0", "O", 1),),
    (49, 16): (("an- other", "another", 1),),
    (49, 18): (("0", "O", 1),),
    (49, 25): (("be- neath,", "beneath,", 1),),
    (49, 30): (("to- gather", "together", 1),),
    (49, 32): (("people.\"", "people.", 1),),
    (50, 3): (("mounted", "mourned", 1),),
    (50, 9): (("it great", "a great", 1),),
    (50, 11): (("there- fore", "therefore", 1),),
    (50, 13): (("held", "field", 1),),
    (50, 22): (("Ma-nasses", "Manasses", 1),),
}

EXODUS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 14): (("us: wilt", "us? Wilt", 1),),
    (6, 10): (("saying", "saying:", 1),),
    (6, 14): (("Rubel", "Ruben", 1),),
    (6, 18): (("EIebron,", "Hebron,", 1),),
    (6, 27): (("Aaron", "Aaron,", 1),),
    (7, 17): (("rods", "rod", 1),),
    (8, 7): (("the brought", "they brought", 1), ("Egypt", "Egypt.", 1),),
    (8, 22): (("lay,", "day,", 1),),
    (8, 24): (("he houses", "the houses", 1),),
    (10, 2): (("they", "thy", 1),),
    (10, 21): (("they", "thy", 1),),
    (10, 22): (("stretch", "stretched", 1),),
    (14, 26): (("they", "thy", 1),),
    (15, 7): (("they", "thy", 1),),
    (15, 8): (("depth", "depths", 1),),
    (16, 20): (("an it", "and it", 1),),
    (17, 5): (("God", "Go", 1),),
    (21, 29): (("an his", "and his", 1),),
    (23, 33): (("thy make", "they make", 1), ("god:", "gods:", 1),),
    (26, 16): (("on cubit", "one cubit", 1),),
    (29, 28): (("Aarons", "Aaron's", 1),),
    (29, 34): (("flash,", "flesh,", 1),),
    (31, 14): (("my work", "any work", 1),),
    (32, 13): (("you seed,", "your seed,", 1),),
    (33, 1): (("God,", "Go,", 1),),
    (35, 5): (("firstfuits", "firstfruits", 1),),
    (36, 12): (("on", "one", 1),),
    (39, 10): (("and", "an", 1),),
}

LEVITICUS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 10): (("hocks,", "flocks,", 1),),
    (4, 9): (("hanks,", "flanks,", 1),),
    (5, 18): (("hocks", "flocks", 1),),
    (7, 12): (("leaves", "loaves", 1),),
    (7, 13): (("leaves", "loaves", 1),),
    (8, 27): (("wile", "while", 1),),
    (8, 32): (("leaves,", "loaves,", 1),),
    (11, 23): (("dying", "flying", 1),),
    (13, 51): (("Axed", "fixed", 1),),
    (14, 3): (("And", "find", 1),),
    (14, 12): (("a.", "a", 1),),
    (14, 15): (("left.", "left", 1),),
    (14, 17): (("band,", "hand,", 1),),
    (14, 21): (("hour", "flour", 1),),
    (15, 5): (("ally", "any", 1),),
    (16, 27): (("e and", "and", 1),),
    (19, 7): (("ally", "any", 1),),
    (20, 10): (("then:", "them", 1),),
    (20, 13): (("se", "as", 1),),
    (20, 20): (("mall", "man", 1),),
    (21, 8): (("leaves", "loaves", 1),),
    (21, 10): (("brethren.", "brethren,", 1),),
    (23, 11): (("shed", "sheaf", 1),),
    (23, 13): (("hour", "flour", 1),),
    (23, 16): (("marrow", "morrow", 1),),
    (23, 17): (("leaves", "loaves", 1),),
    (23, 18): (("leaves", "loaves", 1), ("far", "for", 1),),
    (23, 20): (("leaves", "loaves", 1),),
    (23, 24): (("she", "the", 1),),
    (23, 32): (("shell", "shall", 1),),
    (24, 5): (("hour,", "flour,", 1), ("leaves", "loaves", 1),),
    (25, 19): (("mall's", "man's", 1),),
    (26, 3): (("rein", "rain", 1),),
    (26, 9): (("shell", "shall", 1),),
    (26, 22): (("held,", "field,", 1),),
    (26, 34): (("shell", "shall", 1),),
    (27, 3): (("sides", "sicles", 1),),
    (27, 6): (("sides:", "sicles:", 1),),
    (27, 7): (("aisles:", "sicles:", 1),),
    (27, 8): (("tile", "the", 2),),
    (27, 9): (("ally", "any", 1),),
    (27, 16): (("sides", "sicles", 1),),
    (27, 25): (("side", "sicle", 1),),
}

GENESIS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 17): (("for", "For", 1),),
    (4, 14): (("everyone,", "every one,", 1),),
    (12, 16): (("menservants", "men servants", 1),),
    (18, 13): (("indeed ?", "indeed?", 1),),
    (18, 14): (("according", "According", 1),),
    (18, 32): (("there ?", "there?", 1),),
    (19, 3): (("in to", "into", 1),),
    (19, 8): (("man :", "man:", 1),),
    (19, 14): (("said : Arise :", "said: Arise:", 1),),
    (19, 17): (("saying :", "saying:", 1), ("life :", "life:", 1),),
    (19, 19): (("die :", "die:", 1),),
    (19, 33): (("father :", "father:", 1),),
    (19, 34): (("younger :", "younger:", 1),),
    (20, 4): (("said :", "said:", 1),),
    (20, 5): (("me :", "me:", 1),),
    (22, 2): (("show", "shew", 1),),
    (22, 9): (("shown", "shewn", 1),),
    (23, 4): (("burying-place", "burying place", 1),),
    (23, 6): (("sepulcher.", "sepulchre.", 1),),
    (23, 9): (("buryingplace.", "burying place.", 1),),
    (24, 12): (("show", "shew", 1),),
    (24, 14): (("shown", "shewn", 1),),
    (24, 15): (("he had", "He had", 1),),
    (24, 35): (("menservants and", "men servants and", 1), ("womenservants,", "women servants,", 1),),
    (25, 29): (("Pottage:", "pottage:", 1),),
    (26, 21): (("quarreled", "quarrelled", 1),),
    (30, 33): (("to morrow", "tomorrow", 1),),
    (31, 10): (("diverse colors,", "divers colours,", 1),),
    (31, 12): (("colors,", "colours,", 1),),
    (31, 36): (("jacob", "Jacob", 1), ("offense", "offence", 1),),
    (31, 39): (("show", "shew", 1),),
    (31, 53): (("jacob", "Jacob", 1),),
    (31, 55): (("laban", "Laban", 1),),
    (32, 5): (("favor", "favour", 1),),
    (32, 20): (("thy", "Thy", 1),),
    (33, 8): (("favor", "favour", 1),),
    (33, 10): (("favor", "favour", 1),),
    (33, 15): (("favor,", "favour,", 1),),
    (34, 11): (("favor", "favour", 1),),
    (34, 29): (("and their", "And their", 1),),
    (35, 17): (("labor", "labour", 1),),
    (35, 20): (("sepulcher:", "sepulchre:", 1),),
    (35, 23): (("firstborn,", "first born,", 1),),
    (35, 27): (("Wherein", "wherein", 1),),
    (36, 28): (("sons :", "sons:", 1),),
    (37, 2): (("wives :", "wives:", 1),),
    (37, 8): (("answered :", "answered:", 1),),
    (37, 13): (("him :", "him:", 1),),
    (37, 20): (("pit :", "pit:", 1), ("say :", "say:", 1), ("him :", "him:", 1),),
    (37, 31): (("killed :", "killed:", 1),),
    (38, 5): (("after", "After", 1),),
    (38, 18): (("pledge ?", "pledge?", 1),),
    (38, 21): (("asked", "Asked", 1), ("place :", "place:", 1),),
    (38, 23): (("said :", "said:", 1), ("herself ;", "herself;", 1),),
    (38, 24): (("said :", "said:", 1),),
    (39, 9): (("wife :", "wife:", 1),),
    (39, 14): (("me :", "me:", 1),),
    (40, 7): (("to day", "today", 1),),
    (40, 10): (("grapes :", "grapes:", 1),),
    (41, 51): (("first born", "firstborn", 1),),
    (43, 23): (("Father", "father", 1),),
    (43, 30): (("And going", "and going", 1),),
    (45, 17): (("saying :", "saying:", 1),),
    (48, 3): (("said :", "said:", 1),),
    (48, 4): (("said :", "said:", 1),),
    (49, 7): (("Will", "will", 1),),
    (49, 29): (("people :", "people:", 1),),
    (50, 15): (("another :", "another:", 1),),
    (50, 24): (("Carry", "carry", 1),),
}

EXODUS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 18): (("children ?", "children?", 1),),
    (2, 7): (("babe ?", "babe?", 1),),
    (2, 13): (("quarreling:", "quarrelling:", 1),),
    (2, 14): (("known ?", "known?", 1),),
    (5, 14): (("to day", "today", 1),),
    (6, 15): (("chanaanitess:", "Chanaanitess:", 1),),
    (7, 9): (("Shew", "shew", 1),),
    (9, 18): (("to morrow", "tomorrow", 1),),
    (10, 4): (("to morrow", "tomorrow", 1),),
    (13, 14): (("to morrow,", "tomorrow,", 1),),
    (16, 20): (("putrefied,", "putrified,", 1),),
    (16, 23): (("To morrow", "Tomorrow", 1),),
    (16, 24): (("putrefy,", "putrify,", 1),),
    (16, 25): (("to day,", "today,", 1), ("to day", "today", 1),),
    (17, 9): (("to morrow", "tomorrow", 1),),
    (18, 23): (("fulfil", "fulfill", 1),),
    (19, 10): (("to day,", "today,", 1), ("to morrow,", "tomorrow,", 1),),
    (28, 29): (("judgement", "judgment", 1),),
    (31, 6): (("skilful", "skillful", 1),),
    (32, 5): (("To morrow", "Tomorrow", 1),),
    (33, 13): (("show", "shew", 1),),
    (33, 18): (("Shew", "shew", 1),),
    (35, 25): (("skilful", "skillful", 1),),
    (36, 2): (("skilful", "skillful", 1),),
    (40, 19): (("fulfil", "fulfill", 1),),
}
LEVITICUS_DOUAY_LINE_BREAK_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (14, 36): (("after- wards", "afterwards", 1),),
    (25, 30): (("can- not", "cannot", 1),),
}
DEUTERONOMY_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 28): (("td", "to", 1),),
    (1, 41): (("l And", "And", 1),),
    (1, 45): (("to ;your", "to; your", 1),),
    (2, 36): (("Amen", "Arnon", 1),),
    (3, 5): (("be- sides", "besides", 1),),
    (3, 8): (("Amen", "Arnon", 1),),
    (3, 12): (("Amen", "Arnon", 1),),
    (3, 14): (("d Argob", "Argob", 1),),
    (3, 16): (("Cad", "Gad", 1), ("Amen", "Arnon", 1)),
    (3, 21): (("king- dome", "kingdoms", 1),),
    (4, 4): (("Cad", "God", 1),),
    (4, 28): (("shah", "shall", 1),),
    (4, 48): (("Amen", "Arnon", 1),),
    (4, 49): (("see", "sea", 1),),
    (5, 6): (("of bondage", "of bondage.", 1),),
    (5, 25): (("Are", "fire", 1),),
    (7, 11): ((",11 Keep", "Keep", 1),),
    (8, 3): (("m not", "not", 1),),
    (9, 7): (("then", "thou", 1),),
    (9, 10): (("Are", "fire", 1),),
    (9, 18): (("se", "as", 1),),
    (9, 26): (("0", "O", 1),),
    (10, 1): (("mood", "wood", 1),),
    (10, 17): (("a who", "who", 1),),
    (11, 2): (("God.", "God,", 1),),
    (11, 7): (("greet", "great", 1),),
    (11, 19): (("end", "and", 1),),
    (11, 28): (("your.", "your", 1),),
    (12, 12): (("maid- servants", "maid-servants", 1),),
    (12, 21): (("docks", "flocks", 1),),
    (14, 1): (("no,", "nor", 1),),
    (15, 18): (("tree", "free", 1),),
    (18, 18): (("m I", "I", 1),),
    (19, 21): ((",21Thou", "Thou", 1),),
    (21, 14): (("Rut", "But", 1),),
    (22, 19): (("sides", "sicles", 1),),
    (22, 29): (("sides", "sicles", 1),),
    (23, 4): (("hand", "and", 1),),
    (23, 16): (("ill", "in", 1),),
    (24, 7): (("ally", "any", 1),),
    (24, 19): (("tabs", "take", 1),),
    (26, 2): (("then?", "them", 1),),
    (26, 10): (("ford", "Lord", 1),),
    (26, 14): (("them is", "them in", 1),),
    (26, 17): (("end", "and", 1),),
    (28, 22): (("miser- able", "miserable", 1),),
    (28, 52): (("end", "and", 1),),
    (29, 4): (("al", "a", 1),),
    (29, 7): (("sand", "and", 1),),
    (29, 8): (("h Ruben", "Ruben", 1),),
    (29, 11): ((", 11Your", "Your", 1),),
    (31, 13): (("lire", "live", 1),),
    (31, 15): (("en try", "entry", 1),),
    (31, 18): (("gods..", "gods.", 1),),
    (31, 21): (("de", "do", 1),),
    (32, 5): (("nose", "not", 1),),
    (32, 50): (("Her", "Hor", 1),),
    (33, 17): (("earth These", "earth. These", 1),),
}
DEUTERONOMY_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (4, 6): (("fulfil", "fulfill", 1),),
    (5, 1): (("fulfil", "fulfill", 1),),
    (6, 20): (("to morrow", "tomorrow", 1),),
    (8, 18): (("fulfil", "fulfill", 1),),
    (14, 17): (("porphirion", "porphyrion", 1),),
    (14, 25): (("choose :", "choose:", 1),),
    (19, 1): (("thereof :", "thereof:", 1),),
    (22, 5): (("apparel :", "apparel:", 1),),
    (22, 26): (("death :", "death:", 1),),
    (22, 28): (("judgment :", "judgment:", 1),),
    (24, 8): (("fulfil", "fulfill", 1),),
    (24, 10): (("pledge :", "pledge:", 1),),
    (26, 6): (("burdens :", "burdens:", 1),),
    (26, 16): (("fulfil", "fulfill", 1),),
    (28, 27): (("itch :", "itch:", 1),),
    (28, 58): (("fulfil", "fulfill", 1),),
    (29, 9): (("fulfil", "fulfill", 1),),
    (29, 27): (("volume :", "volume:", 1),),
    (30, 12): (("fulfil", "fulfill", 1),),
    (31, 12): (("fulfil", "fulfill", 1),),
    (32, 36): (("servants :", "servants:", 1),),
    (32, 46): (("them :", "them:", 1), ("fulfil", "fulfill", 1)),
    (33, 7): (("people :", "people:", 1),),
    (33, 8): (("contradiction :", "contradiction:", 1),),
}
JOSHUA_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 9): (("end", "and", 1),),
    (2, 1): (("Jericho. n", "Jericho.", 1),),
    (2, 13): (("end", "and", 1),),
    (3, 14): (("covenant.", "covenant,", 1),),
    (4, 6): (("end", "and", 1),),
    (4, 7): (("atones", "stones", 1),),
    (5, 6): (("Luring", "During", 1),),
    (5, 15): (("add:", "said:", 1),),
    (6, 20): (("forth- with", "forthwith", 1), ("him: s", "him:", 1),),
    (7, 4): (("thou- sand", "thousand", 1),),
    (7, 21): (("sides", "sicles", 2),),
    (8, 20): (("end", "and", 1),),
    (8, 34): (("hook", "book", 1),),
    (9, 5): (("leaves", "loaves", 1),),
    (9, 12): (("leaves", "loaves", 1),),
    (9, 20): (("mill", "will", 1),),
    (10, 24): (("Drought", "brought", 1),),
    (11, 3): (("ease", "east", 1),),
    (11, 19): (("hot", "not", 1),),
    (12, 4): (("herders", "borders", 1),),
    (13, 9): (("Amen,", "Arnon,", 1),),
    (13, 31): (("one?", "one", 1),),
    (14, 7): (("Bears", "years", 1), ("me m", "me", 1),),
    (15, 14): (("Ehac,", "Enac,", 1),),
    (17, 16): (("iron", "iron.", 1),),
    (18, 18): (("Been", "Boen", 1),),
    (18, 26): ((",26And", "And", 1),),
    (20, 2): (("refuge, a", "refuge,", 1),),
    (20, 8): (("Cad,", "Gad,", 1),),
    (21, 7): (("or Cad", "of Gad", 1),),
    (21, 31): ((",31And", "And", 1),),
    (22, 11): (("Cad,", "Gad,", 1),),
    (22, 34): (("Cad", "Gad", 1),),
    (23, 11): ((",11This", "This", 1),),
    (23, 13): (("be- fore", "before", 1),),
    (24, 29): (("Null", "Nun", 1),),
    (24, 31): ((",31And", "And", 1),),
}
JOSHUA_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 2): (("said :", "said:", 1),),
    (3, 5): (("to morrow", "tomorrow", 1),),
    (4, 6): (("to morrow,", "tomorrow,", 1),),
    (4, 21): (("to morrow,", "tomorrow,", 1),),
    (4, 24): (("through :", "through:", 1),),
    (7, 5): (("men :", "men:", 1),),
    (7, 13): (("to morrow:", "tomorrow:", 1),),
    (9, 5): (("show", "shew", 1),),
    (11, 2): (("side :", "side:", 1),),
    (11, 6): (("to morrow", "tomorrow", 1),),
    (14, 11): (("land :", "land:", 1),),
    (15, 49): (("Dabir :", "Dabir:", 1),),
    (16, 3): (("Gazer :and", "Gazer: and", 1),),
    (19, 45): (("Gethremmon :", "Gethremmon:", 1),),
    (21, 16): (("suburbs :", "suburbs:", 1),),
    (22, 5): (("fulfil", "fulfill", 1),),
    (22, 8): (("them :", "them:", 1),),
    (22, 18): (("to day,", "today,", 1), ("to morrow", "tomorrow", 1),),
    (22, 24): (("To morrow", "Tomorrow", 1),),
    (22, 27): (("to morrow", "tomorrow", 1),),
    (23, 16): (("them :", "them:", 1),),
}
RUTH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 19): (("to day", "today", 1),),
}
JUDGES_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 24): (("Shew", "shew", 1),),
    (3, 19): (("be", "he", 1),),
    (4, 10): (("Nepbtali,", "Nephtali,", 1),),
    (4, 22): (("be", "he", 1),),
    (6, 14): (("then", "thou", 1),),
    (6, 32): (("Joss", "Joas", 1),),
    (6, 34): (("be", "he", 1),),
    (7, 3): (("I Whosoever", "Whosoever", 1),),
    (8, 26): (("went", "wont", 1),),
    (12, 11): (("Zahnlonite:", "Zabulonite:", 1),),
    (12, 12): (("ZahnIon.", "Zabulon.", 1),),
    (13, 8): (("mail", "man", 1),),
    (14, 1): (("Thamnatlia,", "Thamnatha,", 1),),
    (15, 15): (("be", "he", 1),),
    (15, 18): (("Arid", "And", 1),),
    (16, 2): (("beard", "heard", 1),),
    (16, 9): (("Jay.", "lay.", 1),),
    (16, 13): (("Shew", "shew", 1),),
    (16, 18): (("be", "he", 1),),
}
JUDGES_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (6, 31): (("to morrow", "tomorrow", 1),),
    (13, 14): (("fulfil", "fulfill", 1),),
    (19, 6): (("to day,", "today,", 1),),
    (19, 9): (("to day", "today", 1), ("to morrow", "tomorrow", 1),),
    (20, 28): (("to morrow", "tomorrow", 1),),
}
FIRST_KINGS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 28): (("sitar,", "altar,", 1),),
    (3, 14): (("Hell,", "Heli,", 1),),
    (3, 15): (("Hell.", "Heli.", 1),),
    (5, 9): (("band", "hand", 1),),
    (8, 20): (("tight", "fight", 1),),
    (9, 1): (("I there", "there", 1),),
    (9, 16): (("To morrow", "Tomorrow", 1),),
    (10, 8): (("O till", "till", 1),),
    (11, 15): (("exceedingly", "exceedingly.", 1),),
    (14, 12): (("I srael.", "Israel.", 1),),
    (15, 2): (("I how", "how", 1),),
    (15, 29): (("riot", "not", 1), ("mail", "man", 1),),
    (16, 1): (("Samuel.", "Samuel:", 1), ("It long", "long", 1),),
    (17, 28): (("earnest", "camest", 1),),
    (18, 3): (("be", "he", 1),),
    (18, 6): (("be", "he", 1),),
    (19, 22): (("axe", "are", 1),),
    (20, 18): (("To morrow", "Tomorrow", 1),),
    (25, 39): (("The n", "Then", 1),),
    (27, 1): (("gone", "one", 1),),
    (28, 5): (("Plilistines,", "Philistines,", 1),),
}
FIRST_KINGS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 23): (("fulfil", "fulfill", 1),),
    (2, 16): (("to day", "today", 1),),
    (4, 3): (("to day", "today", 1),),
    (9, 12): (("came to day", "came today", 1), ("people to day", "people today", 1),),
    (9, 13): (("to day", "today", 1),),
    (9, 19): (("to day,", "today,", 1),),
    (12, 17): (("to day?", "today?", 1),),
    (14, 38): (("to day.", "today.", 1),),
    (14, 41): (("to day.", "today.", 1),),
    (16, 16): (("skilful", "skillful", 1),),
    (16, 18): (("skilful", "skillful", 1),),
    (19, 11): (("to morrow", "tomorrow", 1),),
    (20, 5): (("to morrow", "tomorrow", 1),),
    (20, 12): (("to morrow", "tomorrow", 1),),
    (20, 27): (("to day?", "today?", 1),),
    (22, 15): (("to day", "today", 1),),
    (25, 33): (("to day,", "today,", 1),),
    (27, 10): (("to day?", "today?", 1),),
    (28, 19): (("to morrow", "tomorrow", 1),),
}
SECOND_KINGS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 12): (("Gabaon", "Gabaon.", 1),),
    (3, 21): (("bad", "had", 1),),
    (4, 4): (("bad", "had", 1),),
    (4, 7): (("be", "he", 1),),
    (5, 12): (("bad", "had", 1),),
    (7, 8): (("a I", "I", 1),),
    (12, 11): (("I and", "and", 1),),
    (12, 24): (("I and", "and", 1),),
    (14, 10): (("be", "he", 1),),
    (14, 20): (("ail", "an", 1),),
    (15, 8): (("avow,", "a vow,", 1),),
    (16, 3): (("To day", "Today", 1),),
    (17, 24): (("be", "he", 1),),
    (18, 9): (("met he", "met the", 1), ("and he", "and the", 1),),
    (18, 12): (("hearing he", "hearing the", 1),),
    (18, 16): (("he", "the", 1),),
    (18, 17): (("stories", "stones", 1),),
    (18, 18): (("by is", "by his", 1),),
    (18, 31): (("bad", "had", 1),),
    (22, 5): (("sur rounded", "surrounded", 1),),
    (23, 23): (("riot", "not", 1),),
    (24, 16): (("thrashingfloor", "threshingfloor", 1),),
    (24, 18): (("thrashingfloor", "threshingfloor", 1),),
    (24, 21): (("thrashingfloor", "threshingfloor", 1),),
}
SECOND_KINGS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (6, 20): (("to day,", "today,", 1),),
    (11, 12): (("to day,", "today,", 1), ("to morrow", "tomorrow", 1),),
    (15, 20): (("to day", "today", 1),),
}
THIRD_KINGS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 48): (('seeing', 'seeing it.', 1), ),
    (2, 3): (('thyself :', 'thyself:', 1), ),
    (2, 7): (('t for', 'for', 1), ),
    (2, 11): (('gears:', 'years:', 1), ),
    (2, 15): (('nine,', 'mine,', 1), ),
    (2, 38): (('good :', 'good:', 1), ),
    (3, 2): (('far', 'for', 1), ),
    (3, 5): (('saying :', 'saying:', 1), ),
    (3, 6): (('at,', 'as,', 1), ),
    (3, 14): (('Beep', 'keep', 1), ),
    (4, 11): ((',11Benabinadab,', 'Benabinadab,', 1), ),
    (4, 21): (('Philistines,.', 'Philistines,', 1), ),
    (4, 26): (('thou- sand', 'thousand', 1), ),
    (5, 5): (('saying: my', 'saying: Thy', 1), ('piece,', 'place,', 1), ),
    (5, 13): (('cut', 'out', 1), ),
    (6, 8): (('house :', 'house:', 1), ),
    (6, 9): (('end', 'and', 1), ),
    (6, 34): (('side :', 'side:', 1), ),
    (7, 5): (('in-', 'in', 1), ),
    (7, 17): (('cast :', 'cast:', 1), ),
    (7, 45): (('Hi- ram', 'Hiram', 1), ),
    (7, 48): (('leaves', 'loaves', 1), ),
    (8, 7): (('art,', 'ark,', 1), ),
    (8, 20): (('spoke :', 'spoke:', 1), ),
    (8, 26): (('father', 'father.', 1), ),
    (8, 34): (('for- give', 'forgive', 1), ),
    (8, 41): (('every where', 'everywhere', 1), ),
    (8, 55): (('a,', 'a', 1), ),
    (8, 59): (('Lord, he', 'Lord, be', 1), ),
    (8, 62): (('Israel', 'Israel with', 1), ),
    (9, 11): (('11(Hiram', '(Hiram', 1), ),
    (10, 16): (('sides', 'sicles', 1), ),
    (10, 29): (('sides', 'sicles', 1), ),
    (11, 6): (('net', 'not', 1), ),
    (11, 21): (('add', 'said', 1), ),
    (11, 23): (("'who", 'who', 1), ),
    (11, 29): (('paste', 'pass', 1), ('held.', 'field.', 1), ),
    (11, 31): ((',31And', 'And', 1), ),
    (12, 11): (('a,', 'a', 1), ),
    (12, 16): (('saying :', 'saying:', 1), ),
    (12, 21): (('four- score', 'four-score', 1), ),
    (12, 32): (('made :', 'made:', 1), ),
    (13, 16): (('place :', 'place:', 1), ),
    (13, 21): (('saying :', 'saying:', 1), ),
    (13, 30): (('alas !', 'alas!', 1), ),
    (14, 3): (('leaves,', 'loaves,', 1), ),
    (14, 10): (('cut of', 'cut off', 1), ),
    (14, 13): (('be- cause', 'because', 1), ),
    (14, 21): (('wee', 'was', 1), ),
    (14, 27): (('the.', 'the', 1), ),
    (14, 29): (('end', 'and', 1), ),
    (15, 3): (('end', 'and', 1), ),
    (15, 10): (('end', 'and', 1), ),
    (15, 18): (('servants :', 'servants:', 1), ),
    (16, 1): (('saying :', 'saying:', 1), ),
    (16, 28): (('d Amri', 'Amri', 1), ),
    (17, 6): (('tile', 'the', 1), ),
    (17, 20): (('a so', 'a sort', 1), ),
    (17, 21): (('0', 'O', 1), ),
    (18, 10): (('thee :', 'thee:', 1), ),
    (18, 30): (('se', 'ye', 1), ),
    (19, 5): (('end', 'and', 1), ),
    (20, 4): (('0', 'O', 1), ),
    (20, 6): (('To morrow', 'Tomorrow', 1), ),
    (20, 26): (('p Benadad', 'Benadad', 1), ('ancient', 'and went', 1), ),
    (20, 27): (('hocks', 'flocks', 1), ),
    (20, 42): (('mall', 'man', 1), ),
    (21, 5): (('bread ?', 'bread?', 1), ),
    (21, 22): (('t house', 'house', 1), ),
    (22, 4): (('Galaad ?', 'Galaad?', 1), ),
    (22, 13): (('month', 'mouth', 1), ),
    (22, 18): (('evil ?)', 'evil?)', 1), ),
    (22, 33): (('king of', 'king of Israel,', 1), ),
    (22, 37): (('b and', 'and', 1), ),
    (22, 44): (('Set', 'yet', 1), ),
    (22, 46): (('bat- ties,', 'battles,', 1), ),
    (22, 50): (('ton', 'son', 1), ),
    (22, 52): (('gear', 'year', 1), ),
}
THIRD_KINGS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 25): (('to day,', 'today,', 1), ),
    (6, 12): (('fulfil', 'fulfill', 1), ),
    (12, 7): (('to day,', 'today,', 1), ),
    (19, 2): (('to morrow', 'tomorrow', 1), ),
}
FIRST_PAR_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 53): ((',53Duke', 'Duke', 1), ),
    (2, 7): (('a Charmi:', 'Charmi:', 1), ),
    (2, 11): (('Boot.', 'Booz.', 1), ),
    (2, 12): (('Boot', 'Booz', 1), ),
    (2, 32): (('Semei :', 'Semei:', 1), ),
    (3, 11): (('be- got', 'begot', 1), ),
    (4, 13): (('Othoniel,.', 'Othoniel,', 1), ),
    (4, 21): (('h Sela', 'Sela', 1), ),
    (5, 22): (('slain :', 'slain:', 1), ),
    (6, 18): (('Caath :', 'Caath:', 1), ),
    (6, 31): (('p ark', 'ark', 1), ),
    (6, 62): (('cities. their', 'cities.', 1), ),
    (6, 63): (('Merari by', 'Merari by their', 1), ),
    (7, 6): (('s Benjamin', 'Benjamin', 1), ),
    (7, 31): ((',31And', 'And', 1), ),
    (8, 17): ((',17And', 'And', 1), ),
    (9, 13): (('re', 'a', 1), ),
    (9, 22): (('mere', 'were', 1), ),
    (9, 32): (('leaves', 'loaves', 1), ),
    (9, 44): (('heel', 'he', 1), ),
    (11, 41): ((',41Urias', 'Urias', 1), ),
    (12, 1): (('Cia,', 'Cis,', 1), ),
    (12, 20): (('m there', 'there', 1), ),
    (12, 40): (('leaves', 'loaves', 1), ),
    (15, 12): (('brine', 'bring', 1), ),
    (15, 28): (('comet,', 'cornet,', 1), ),
    (16, 1): (('it :', 'it:', 1), ),
    (16, 10): (('I of', 'of', 1), ),
    (16, 30): (('presence :', 'presence:', 1), ),
    (17, 1): (('cedar :', 'cedar:', 1), ),
    (17, 17): (('best', 'hast', 1), ),
    (19, 9): (('city :', 'city:', 1), ),
    (19, 14): (('battle :', 'battle:', 1), ),
    (20, 3): (('Ammon :', 'Ammon:', 1), ('alibis', 'all his', 1), ),
    (21, 3): (('are :', 'are:', 1), ),
    (21, 15): (('thrashing', 'thrashing floor of Ornan the Jebusite.', 1), ),
    (21, 18): (('thrashingfloor', 'threshingfloor', 1), ),
    (21, 19): (('and', 'And', 1), ),
    (21, 21): (('thrashingfloor', 'threshingfloor', 1), ),
    (21, 22): (('thrashingfloor,', 'threshingfloor,', 1), ),
    (21, 24): (('se', 'as', 1), ),
    (21, 25): (('sides', 'sicles', 1), ),
    (21, 26): (('Are', 'fire', 1), ),
    (21, 28): (('thrashingfloor', 'threshingfloor', 1), ('Oman', 'Ornan', 1), ),
    (22, 18): (('be- fore', 'before', 1), ),
    (23, 29): (('leaves', 'loaves', 1), ),
    (25, 1): (('chief .officers', 'chief. officers', 1), ('Idithun :', 'Idithun:', 1), ),
    (25, 11): ((',11The', 'The', 1), ),
    (25, 31): ((',31The', 'The', 1), ),
    (27, 16): (('Maacha :', 'Maacha:', 1), ),
    (27, 19): (('Adias :', 'Adias:', 1), ),
    (28, 9): (('"for', 'for', 1), ('under- standeth', 'understandeth', 1), ),
    (28, 14): (('ac- cording', 'according', 1), ),
    (29, 22): (('end', 'and', 1), ),
}
FIRST_PAR_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (15, 22): (('skilful.', 'skillful.', 1), ),
    (22, 15): (('skilful', 'skillful', 1), ),
    (29, 5): (('to day,', 'today,', 1), ),
}
FOURTH_KINGS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 6): (('then', 'thou', 1), ),
    (3, 1): (('m Josaphat', 'Josaphat', 1), ),
    (4, 13): (('de', 'do', 1), ),
    (4, 14): (('said :', 'said:', 1), ),
    (4, 25): (('mall', 'man', 1), ('servant :', 'servant:', 1), ),
    (4, 42): (('leaves', 'loaves', 1), ),
    (4, 44): (('fief', 'set', 1), ),
    (5, 4): (('tile', 'the', 1), ),
    (5, 5): (('sad', 'said', 1), ('tell', 'ten', 1), ),
    (5, 9): (('Iris', 'his', 1), ),
    (5, 10): (('thee', 'thou', 1), ),
    (5, 11): (('he would hare', 'he would have', 1), ('standing would hare', 'standing would have', 1), ),
    (5, 13): (('shalt he', 'shalt be', 1), ),
    (5, 15): (('be', 'he', 1), ),
    (5, 21): ((',21And', 'And', 1), ),
    (6, 24): (('tit', 'it', 1), ),
    (7, 1): (('To morrow', 'Tomorrow', 1), ('hour', 'flour', 1), ),
    (7, 2): (('hood-gates', 'flood-gates', 1), ),
    (7, 15): (('end', 'and', 1), ),
    (7, 19): (("mall of'", 'man of', 1), ),
    (8, 10): (('bat', 'but', 1), ),
    (8, 12): (('then', 'thou', 1), ),
    (8, 15): (('pouted', 'poured', 1), ),
    (8, 24): (('Iris', 'his', 1), ),
    (9, 1): (('slid', 'and', 1), ),
    (9, 4): (('awry', 'away', 1), ),
    (9, 6): (('Israel :', 'Israel:', 1), ),
    (9, 8): (('well,', 'wall,', 1), ),
    (9, 15): (('mall', 'man', 1), ),
    (9, 18): (('said :', 'said:', 1), ),
    (9, 22): (('peace ?', 'peace?', 1), ),
    (9, 24): (('Iris', 'his', 1), ),
    (9, 25): (('saying :', 'saying:', 1), ),
    (9, 27): (('house :', 'house:', 1), ),
    (9, 32): (('said :', 'said:', 1), ),
    (10, 32): (('he', 'be', 1), ),
    (10, 33): (('Amen,', 'Arnon,', 1), ),
    (11, 4): (('seat,', 'sent,', 1), ),
    (12, 12): (('uphold the house', 'uphold the house.', 1), ),
    (12, 16): (('sine,', 'sins,', 1), ),
    (13, 8): (('Rut', 'But', 1), ),
    (13, 11): (('sine', 'sins', 1), ),
    (13, 18): (('him :', 'him:', 1), ),
    (13, 25): (('d the', 'the', 1), ),
    (14, 2): (('gears', 'years', 1), ),
    (14, 7): (('h in', 'in', 1), ),
    (14, 23): (('k son', 'son', 1), ('years :', 'years:', 1), ),
    (14, 28): (('velour, where- with', 'valour, wherewith', 1), ),
    (15, 20): (('sides', 'sicles', 1), ),
    (15, 36): (('end', 'and', 1), ),
    (15, 37): (('Basin', 'Rasin', 1), ),
    (16, 2): (('Cod,', 'God,', 1), ),
    (16, 5): (('Basin', 'Rasin', 1), ),
    (16, 9): (('Basin', 'Rasin', 1), ),
    (16, 10): (('end', 'and', 1), ),
    (18, 1): (('m Ezechias', 'Ezechias', 1), ),
    (18, 4): (('n high', 'high', 1), ),
    (18, 34): (('end', 'and', 1), ),
    (19, 18): (('Rods,', 'gods,', 1), ),
    (19, 36): (('re- turned', 'returned', 1), ),
    (20, 13): (('showed', 'shewed', 1), ),
    (21, 17): (('end', 'and', 1), ),
    (22, 3): (('b king', 'king', 1), ),
    (23, 8): (('tile', 'the', 1), ),
    (23, 13): (('O which', 'which', 1), ),
    (23, 30): (('Iris', 'his', 1), ),
    (24, 12): (('end', 'and', 1), ),
    (24, 20): (('face :', 'face:', 1), ),
    (25, 1): (('end', 'and', 1), ),
    (25, 24): (('saying :', 'saying:', 1), ),
}
FOURTH_KINGS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (4, 23): (('to day', 'today', 1), ),
    (6, 28): (('to day,', 'today,', 1), ('to morrow.', 'tomorrow.', 1), ),
    (7, 18): (('to morrow', 'tomorrow', 1), ),
    (10, 6): (('to morrow', 'tomorrow', 1), ),
}
SECOND_PAR_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 2): (("over- see", "oversee", 1), ),
    (3, 1): (("thrashingfloor", "threshingfloor", 1), ),
    (3, 17): (("Boot.", "Booz.", 1), ),
    (4, 4): (("in- ward", "inward", 1), ),
    (4, 6): (("see", "set", 1), ("mere", "were", 1), ),
    (4, 19): (("leaves", "loaves", 1), ),
    (4, 22): (("which So", "which Solomon made in the house of the Lord.", 1), ),
    (5, 11): (("mere", "were", 1), ),
    (5, 13): (("high :", "high:", 1), ),
    (6, 10): (("promised :", "promised:", 1), ),
    (6, 12): (("I Lord,", "Lord,", 1), ),
    (6, 26): (("sine", "sins", 1), ),
    (6, 27): (("sine", "sins", 1), ),
    (6, 37): (("/ captive,", "captive,", 1), ),
    (7, 1): (("Are", "fire", 1), ("tilled", "filled", 1), ),
    (7, 12): (("said :", "said:", 1), ),
    (7, 14): (("sine", "sins", 1), ),
    (7, 17): (("judgments :", "judgments:", 1), ),
    (9, 5): (("add", "said", 1), ),
    (9, 29): (("boobs", "books", 1), ),
    (9, 31): (("d with", "with", 1), ("stead", "stead.", 1), ),
    (10, 8): (("end", "and", 1), ),
    (10, 14): (("men :", "men:", 1), ),
    (10, 18): (("gee", "get", 1), ),
    (11, 16): (("be- fore", "before", 1), ),
    (12, 5): (("them :", "them:", 1), ),
    (13, 3): (("thou- sand", "thousand", 1), ),
    (13, 6): (("m and", "and", 1), ),
    (13, 11): (("leaves", "loaves", 1), ),
    (15, 7): (("he weakened:", "be weakened:", 1), ),
    (15, 15): (("mere", "were", 1), ),
    (17, 8): (("end", "and", 1), ),
    (18, 5): (("forbear ?", "forbear?", 1), ),
    (18, 8): (("him :", "him:", 1), ),
    (18, 16): (("shepherd :", "shepherd:", 1), ),
    (18, 24): (("said :Thou", "said: Thou", 1), ),
    (19, 7): (("a nor", "nor", 1), ),
    (19, 11): (("shell", "shall", 1), ("office :", "office:", 1), ),
    (20, 18): (("hat on", "flat on", 1), ),
    (22, 5): (("Galaad :", "Galaad:", 1), ),
    (23, 6): (("sanctified :", "sanctified:", 1), ),
    (23, 8): (("bad", "had", 1), ),
    (23, 21): ((",21And", "And", 1), ),
    (24, 1): (("Jerusalem :", "Jerusalem:", 1), ),
    (24, 14): (("silver :", "silver:", 1), ),
    (24, 23): (("end", "and", 1), ),
    (24, 25): (("him,", "against him,", 1), ),
    (25, 19): (("pride :", "pride:", 1), ),
    (26, 11): (("end", "and", 1), ),
    (27, 5): (("Ho fought", "He fought", 1), ),
    (27, 6): (("be- cause", "because", 1), ),
    (28, 9): (("Be- hold", "Behold", 1), ),
    (28, 10): (("done :", "done:", 1), ),
    (29, 7): (("tile", "the", 1), ),
    (29, 18): (("is to", "in to", 1), ),
    (30, 10): (("ZabuloI", "Zabulon, whilst they laughed at them and mocked them.", 1), ),
    (30, 14): (("sway", "away", 1), ),
    (32, 4): (("And", "find", 1), ),
    (32, 29): (("docks", "flocks", 1), ),
    (32, 30): (("David :", "David:", 1), ),
    (32, 33): (("m and", "and", 1), ),
    (33, 8): (("hare", "have", 1), ),
    (34, 21): ((",21Go,", "Go,", 1), ),
    (35, 3): (("built :", "built:", 1), ),
    (35, 21): (("haste :", "haste:", 1), ),
    (35, 22): (("I but", "but", 1), ),
    (36, 13): (("Re also", "He also", 1), ),
    (36, 22): (("d of Cyrus", "of Cyrus", 1), ),
}
SECOND_PAR_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 7): (("skilful", "skillful", 1), ),
    (2, 8): (("skilful", "skillful", 1), ),
    (2, 13): (("skilful", "skillful", 1), ),
    (6, 16): (("fulfil", "fulfill", 1), ),
    (8, 18): (("skilful", "skillful", 1), ),
    (20, 16): (("To morrow", "Tomorrow", 1), ),
    (20, 17): (("to morrow", "tomorrow", 1), ),
    (34, 12): (("skilful", "skillful", 1), ),
    (36, 22): (("fulfil", "fulfill", 1), ),
}
FIRST_ESDRAS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 3): (("Jndert,", "Judea,", 1), ),
    (1, 4): (("restin", "rest in", 1), ),
    (2, 48): (("Basin,", "Rasin,", 1), ),
    (2, 65): (("thirty-seven :", "thirty-seven:", 1), ),
    (2, 66): (("thirty- six,", "thirty-six,", 1), ),
    (2, 69): (("sixty- one", "sixty-one", 1), ),
    (3, 2): (("mall", "man", 1), ),
    (3, 6): (("Brat", "first", 1), ),
    (4, 7): (("Persians :", "Persians:", 1), ),
    (4, 13): (("fail", "fall", 1), ),
    (4, 20): (("hare", "have", 1), ),
    (5, 13): (("al decree,", "a decree,", 1), ),
    (6, 5): (("Cod,", "God,", 1), ),
    (6, 11): (("ii any", "if any", 1), ),
    (6, 19): (("0 on", "on", 1), ),
    (8, 29): (("beep", "keep", 1), ),
    (8, 35): (("seventy- seven", "seventy-seven", 1), ),
    (10, 10): (("sine", "sins", 1), ),
    (10, 13): (("me are", "we are", 1), ),
    (10, 24): (("Telem, and", "Telem, and Uri.", 1), ),
    (10, 26): (("annd", "and", 1), ),
}
FIRST_ESDRAS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (3, 5): (("freewill", "free-will", 1), ),
}
SECOND_ESDRAS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 5): (("WI beseech", "I beseech", 1), ("0 Lord", "O Lord", 1), ("commandments :", "commandments:", 1), ),
    (1, 10): (("people :", "people:", 1), ),
    (2, 9): (("wish", "with", 1), ),
    (3, 4): (("tile", "the", 1), ("sell", "son", 1), ),
    (3, 11): ((",11Melchias", "Melchias", 1), ("Ha- sub", "Hasub", 1), ),
    (3, 14): (("Bethacharam :", "Bethacharam:", 1), ),
    (3, 15): (("bare,", "bars,", 1), ),
    (3, 23): (("house :", "house:", 1), ),
    (3, 31): (("dock", "flock", 1), ),
    (4, 3): (("said :", "said:", 1), ),
    (5, 2): (("Yet", "let", 1), ),
    (5, 3): (("be- cause", "because", 1), ),
    (5, 7): (("ex- act", "exact", 1), ("brethren ?", "brethren?", 1), ),
    (5, 8): (("them ?", "them?", 1), ),
    (5, 15): (("sides:", "sicles:", 1), ),
    (5, 18): (("be- sides", "besides", 1), ),
    (6, 2): (("Rent", "sent", 1), ),
    (6, 6): (("them :", "them:", 1), ),
    (6, 11): (("Bee?", "flee?", 1), ),
    (7, 3): (("mall", "man", 1), ),
    (7, 29): (("end", "and", 1), ),
    (7, 36): (("forty-Ave.", "forty-five.", 1), ),
    (7, 41): ((",41The", "The", 1), ),
    (7, 64): (("re- cord,", "record,", 1), ),
    (7, 68): (("thirty- six:", "thirty-six:", 1), ),
    (7, 69): (("thirty- five,", "thirty-five,", 1), ),
    (8, 1): (("mall", "man", 1), ),
    (8, 7): (("end", "and", 1), ),
    (9, 10): (("land :", "land:", 1), ),
    (9, 12): (("Are", "fire", 1), ),
    (9, 18): (("hail", "had", 1), ("blasphemies :", "blasphemies:", 1), ),
    (9, 25): (("vine- yards,", "vineyards,", 1), ("de- light", "delight", 1), ),
    (9, 26): (("thee :", "thee:", 1), ),
    (9, 28): (("sight :", "sight:", 1), ),
    (9, 29): (("re turn", "return", 1), ),
    (9, 38): (("and because", "And because", 1), ),
    (10, 33): (("leaves", "loaves", 1), ),
    (10, 34): (("Moses :", "Moses:", 1), ),
    (10, 35): (("first-", "first", 1), ),
    (11, 12): (("twenty- two.", "twenty-two.", 1), ),
    (11, 16): (("Cod,", "God,", 1), ),
    (11, 22): (("Cod.", "God.", 1), ),
    (12, 12): (("were :", "were:", 1), ),
    (12, 24): (("ac- cording", "according", 1), ),
    (13, 26): (("m and", "and", 1), ),
    (13, 30): (("ministry :", "ministry:", 1), ),
}
SECOND_ESDRAS_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (7, 65): (("skilful.", "skillful.", 1), ),
}
TOBIT_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (7, 4): (("captiveof", "captivity of", 1), ),
}
TOBIT_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (7, 15): (("fulfil", "fulfill", 1), ),
    (8, 4): (("to day,", "today,", 1), ("to morrow,", "tomorrow,", 1), ),
}
JUDITH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 17): (("cut down", "cut down.", 1), ),
    (2, 18): (("alit", "all", 1), ),
    (3, 3): (("cheep,", "sheep,", 1), ),
    (3, 10): (("tumbrels,", "timbrels,", 1), ),
    (5, 23): (("holies are", "holies are.", 1), ),
    (6, 2): (("Nabuehodonosor:", "Nabuchodonosor:", 1), ),
    (7, 6): (("to he cut", "to be cut", 1), ),
    (8, 3): (("field ;", "field;", 1), ),
    (8, 23): (("go Isaac,", "So Isaac,", 1), ),
    (8, 26): (("we suffer", "we suffer.", 1), ),
    (9, 3): (("to he made", "to be made", 1), ),
    (10, 4): (("lent from", "but from", 1), ),
    (12, 10): (("eunuch: so,", "eunuch: Go,", 1), ),
    (13, 10): (("and out off", "and cut off", 1), ),
    (14, 11): (("the chamberlains", "the chamberlains:", 1), ),
    (15, 4): (("flight ;", "flight;", 1), ),
    (15, 12): (("So be it, so be it", "So be it, so be it.", 1), ),
    (16, 18): (("rooks", "rocks", 1), ),
}
JUDITH_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (14, 9): (("endeavoring", "endeavouring", 1), ),
    (15, 2): (("neighbor,", "neighbour,", 1), ),
}
ESTHER_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 13): (("Baked", "Asked", 1), ),
    (1, 14): (("him :)", "him:)", 1), ),
    (2, 1): (("done end", "done and", 1), ),
    (2, 11): (("werre", "were", 1), ),
    (2, 14): (("re- turn", "return", 1), ),
    (4, 8): (("en- treat", "entreat", 1), ),
    (4, 11): ((",11All", "All", 1), ),
    (4, 13): (("king a house,", "king's house,", 1), ),
    (8, 6): (("how call I", "how can I", 1), ),
    (9, 15): ((",15And", "And", 1), ),
    (9, 16): (("were Billed", "were killed", 1), ),
    (9, 21): ((",21That", "That", 1), ),
    (11, 3): (("had it dream.", "had a dream.", 1), ),
    (13, 15): (("be- cause", "because", 1), ),
    (13, 17): (("0 Lord,", "O Lord,", 1), ),
    (16, 1): (("twenty- seven", "twenty-seven", 1), ),
    (16, 4): (("re- turn", "return", 1), ),
    (16, 23): (("fidelity :", "fidelity:", 1), ),
    (16, 24): (("and disobedience", "and disobedience.", 1), ),
}

JOB_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 7): (('thou ?', 'thou?', 1),),
    (1, 9): (('vain ?', 'vain?', 1),),
    (1, 10): (('earth ?', 'earth?', 1),),
    (1, 19): (('to fell', 'to tell', 1),),
    (2, 2): (('thou ?', 'thou?', 1),),
    (2, 3): (('Cod,', 'God,', 1), ('innocence ?', 'innocence?', 1), ('sho uld', 'should', 1)),
    (2, 5): (('gut', 'But', 1), ('gee', 'see', 1)),
    (2, 6): (('be', 'he', 1),),
    (2, 10): (('hast;', 'hast', 1),),
    (2, 11): (('a nd', 'and', 1),),
    (3, 2): (('and', 'And', 1),),
    (3, 12): (('breasts ?', 'breasts?', 1),),
    (3, 26): (('dissembled ?', 'dissembled?', 1), ('silence ?', 'silence?', 1)),
    (5, 16): (('he', 'be', 1),),
    (5, 17): (('mall', 'man', 1),),
    (5, 21): (('he', 'be', 1),),
    (5, 23): (('pence', 'peace', 1),),
    (5, 27): (('oat:', 'out:', 1),),
    (6, 3): (('sorrow :', 'sorrow:', 1),),
    (6, 30): (('not And', 'not find', 1),),
    (7, 4): (('When shall', 'When shall I', 1),),
    (7, 10): (('my', 'any', 1),),
    (7, 11): (('month,', 'mouth,', 1),),
    (9, 2): (('with', 'with God.', 1),),
    (9, 4): (('peace ?', 'peace?', 1),),
    (9, 7): (('tile', 'the', 1),),
    (9, 13): (('mall', 'man', 1),),
    (9, 30): (('clean :', 'clean:', 1),),
    (11, 8): (('do ?', 'do?', 1),),
    (11, 13): (('Rut', 'But', 1),),
    (11, 14): (('lot', 'let', 1),),
    (12, 14): (('a.', 'a', 1),),
    (13, 5): (('men..', 'men.', 1),),
    (13, 9): (('concealed ?', 'concealed?', 1), ('dealings ?', 'dealings?', 1)),
    (13, 15): (('bill', 'kill', 1),),
    (13, 17): (('Sour', 'your', 1),),
    (14, 4): (('seed ?', 'seed?', 1),),
    (14, 13): (('a.', 'a', 1),),
    (15, 7): (('hills ?', 'hills?', 1),),
    (15, 12): (('things ?', 'things?', 1),),
    (15, 13): (('mouth ?', 'mouth?', 1),),
    (15, 17): (('me :', 'me:', 1), ('mill', 'will', 1)),
    (15, 30): (('month.', 'mouth.', 1),),
    (16, 23): (('l', 'I', 1),),
    (19, 1): (('answered ,', 'answered,', 1),),
    (19, 18): (('I', 'I was', 1),),
    (20, 5): (('that', 'That', 1),),
    (21, 28): (('prince ?', 'prince?', 1),),
    (21, 34): (('truth ?', 'truth?', 1),),
    (22, 28): (('it I', 'it', 1),),
    (23, 13): (('whatsoever is', 'whatsoever his', 1),),
    (28, 15): (('for it', 'for it.', 1),),
    (31, 18): (('womb :)', 'womb:)', 1),),
    (32, 2): (('indignation :', 'indignation:', 1),),
    (32, 6): (('said :', 'said:', 1),),
    (32, 10): (('speak :', 'speak:', 1),),
    (32, 12): (('considered :', 'considered:', 1),),
    (32, 13): (('say :', 'say:', 1),),
    (32, 16): (('spoken :', 'spoken:', 1), ('more :', 'more:', 1)),
    (32, 20): (('little :', 'little:', 1),),
    (33, 8): (('words :', 'words:', 1),),
    (33, 9): (('sin :', 'sin:', 1),),
    (33, 12): (('justified :', 'justified:', 1),),
    (33, 15): (('beds :', 'beds:', 1),),
    (33, 18): (('corruption :', 'corruption:', 1),),
    (33, 24): (('say :', 'say:', 1), ('corruption :', 'corruption:', 1)),
    (33, 26): (('him :', 'him:', 1),),
    (33, 27): (('say :', 'say:', 1),),
    (33, 31): (('me :', 'me:', 1),),
    (33, 32): (('speak :', 'speak:', 1),),
    (33, 33): (('me :', 'me:', 1),),
    (34, 1): (('said :', 'said:', 1),),
    (34, 2): (('me :', 'me:', 1),),
    (34, 5): (('said :', 'said:', 1),),
    (34, 6): (('lie :', 'lie:', 1),),
    (34, 9): (('said :', 'said:', 1),),
    (34, 10): (('me :', 'me:', 1),),
    (34, 18): (('king :', 'king:', 1), ('apostate :', 'apostate:', 1)),
    (34, 19): (('princes :', 'princes:', 1), ('man :', 'man:', 1)),
    (34, 25): (('works :', 'works:', 1),),
    (34, 27): (('ways :', 'ways:', 1),),
    (34, 32): (('me :', 'me:', 1),),
    (34, 33): (('I. :', 'I:', 1),),
    (34, 36): (('end :', 'end:', 1),),
    (34, 37): (('us :', 'us:', 1),),
    (35, 1): (('words :', 'words:', 1),),
    (35, 2): (('say :', 'say:', 1),),
    (35, 3): (('saidst :', 'saidst:', 1), ('thee :', 'thee:', 1)),
    (35, 8): (('thee :', 'thee:', 1),),
    (35, 9): (('out :', 'out:', 1),),
    (35, 10): (('said :', 'said:', 1),),
    (35, 14): (('say :', 'say:', 1), ('not :', 'not:', 1)),
    (36, 1): (('said :', 'said:', 1),),
    (36, 2): (('thee :', 'thee:', 1),),
    (36, 8): (('poverty :', 'poverty:', 1),),
    (36, 10): (('them :', 'them:', 1),),
    (36, 16): (('it :', 'it:', 1),),
    (36, 18): (('man :', 'man:', 1),),
    (36, 21): (('iniquity :', 'iniquity:', 1),),
    (36, 23): (('him :', 'him:', 1),),
    (36, 26): (('knowledge :', 'knowledge:', 1),),
    (36, 27): (('floods :', 'floods:', 1),),
    (37, 11): (('light :', 'light:', 1),),
    (37, 12): (('earth :', 'earth:', 1),),
    (37, 14): (('Job :', 'Job:', 1),),
    (37, 19): (('Shew', 'shew', 1), ('him :', 'him:', 1)),
    (37, 21): (('light :', 'light:', 1),),
    (37, 23): (('worthily :', 'worthily:', 1),),
    (38, 1): (('said :', 'said:', 1),),
    (38, 3): (('man :', 'man:', 1),),
    (38, 4): (('earth ?', 'earth?', 1),),
    (38, 8): (('womb :', 'womb:', 1),),
    (38, 9): (('when', 'When', 1),),
    (38, 10): (('doors :', 'doors:', 1),),
    (38, 11): (('said :', 'said:', 1),),
    (38, 14): (('garment :', 'garment:', 1),),
    (38, 19): (('darkness :', 'darkness:', 1),),
    (38, 21): (('born ?', 'born?', 1),),
    (38, 22): (('hail :', 'hail:', 1),),
    (38, 25): (('thunder :', 'thunder:', 1),),
    (38, 26): (('dwelleth :', 'dwelleth:', 1),),
    (38, 28): (('rain ?', 'rain?', 1),),
    (38, 35): (('thee :', 'thee:', 1),),
    (39, 4): (('feed :', 'feed:', 1),),
    (39, 18): (('high :', 'high:', 1),),
    (39, 25): (('saith :', 'saith:', 1), ('ha :', 'ha:', 1)),
    (39, 30): (('blood :', 'blood:', 1),),
    (39, 31): (('Job :', 'Job:', 1),),
    (39, 33): (('said :', 'said:', 1),),
    (39, 35): (('said :', 'said:', 1),),
    (40, 1): (('said :', 'said:', 1),),
    (40, 2): (('man :', 'man:', 1),),
    (40, 3): (('judgment :', 'judgment:', 1),),
    (40, 15): (('grass :', 'grass:', 1),),
    (40, 18): (('wonder :', 'wonder:', 1),),
    (40, 27): (('him :', 'him:', 1),),
    (41, 1): (('cruel :', 'cruel:', 1),),
    (41, 7): (('them :', 'them:', 1),),
    (41, 14): (('another :', 'another:', 1),),
    (42, 1): (('said :', 'said:', 1),),
    (42, 4): (('speak :', 'speak:', 1),),
    (42, 7): (('Themanite :', 'Themanite:', 1), ('my,', 'me,', 1)),
    (42, 8): (('holocaust :', 'holocaust:', 1), ('for you :', 'for you:', 1), ('you :', 'you:', 1)),
    (42, 11): (('house :', 'house:', 1), ('fold.', 'gold.', 1)),
    (42, 15): (('Job :', 'Job:', 1),),
}

JOB_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (14, 13): (('mayest', 'mayst', 1),),
}

ESTHER_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (3, 15): (("fulfil", "fulfill", 1), ),
    (5, 8): (("fulfil", "fulfill", 1), ("to morrow", "tomorrow", 1), ),
    (5, 12): (("to morrow", "tomorrow", 1), ),
    (9, 13): (("to morrow", "tomorrow", 1), ("to day,", "today,", 1), ),
}
WISDOM_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 3): (("seperate", "separate", 1),),
    (8, 7): (("anad", "and", 1),),
    (10, 1): (("preseved", "preserved", 1),),
    (13, 18): (("suspplication", "supplication", 1),),
    (14, 26): (("uncleaness", "uncleanness", 1),),
    (15, 6): (("them,and", "them, and", 1),),
    (16, 26): (("preseveth", "preserveth", 1),),
}
WISDOM_DOUAY_STYLE_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (11, 9): (("Shewing", "shewing", 1),),
    (13, 11): (("skilfully", "skillfully", 1),),
    (13, 14): (("vermillion", "vermilion", 1),),
    (14, 4): (("Shewing", "shewing", 1),),
}
ISAIAH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 1): (('Amos I', 'Amos,', 1), ('of Juda', 'of Juda.', 1)),
    (1, 13): (('tome', 'to me', 1),),
    (1, 19): (('if', 'If', 1),),
    (1, 22): (('dress', 'dross', 1),),
    (1, 23): (('the run', 'they run', 1), ('cometh', 'cause cometh', 1)),
    (1, 25): (('dress', 'dross', 1),),
    (1, 26): (('And I will restore thy judges se they were before, and thy counsellors as of old. After this thou shalt be called the city of the just, a faithful city.', 'And I will restore thy judges as they were before, and thy counsellors as of old. After this thou shalt be called the city of the just, a faithful city.', 1),),
    (2, 21): ((',21And', 'And', 1),),
    (3, 3): (('skilful', 'skillful', 1),),
    (3, 18): (('end', 'and', 1),),
    (5, 21): (('Woe to you that rue wise in your own eyes, and prudent in your own conceits.', 'Woe to you that are wise in your own eyes, and prudent in your own conceits.', 1),),
    (5, 24): (('dame', 'flame', 1), ('se', 'as', 1)),
    (5, 28): (('hint', 'flint', 1),),
    (6, 2): (('hew', 'flew', 1),),
    (6, 13): (('show as a turpentine tree, and as an oak that spreadeth its branches: that which shall stand therein, shall be a holy', 'shew as a turpentine tree, and as an oak that spreadeth its branches: that which shall stand therein, shall be a holy', 1),),
    (7, 1): (('Basin', 'Rasin', 1),),
    (7, 3): (('a in', 'in', 1), ('held', 'field', 1)),
    (7, 4): (('end', 'and', 1),),
    (7, 8): (('Basin', 'Rasin', 1),),
    (8, 1): (('sway', 'away', 1),),
    (8, 6): (('Basin', 'Rasin', 1),),
    (8, 9): (('end', 'and', 1),),
    (8, 14): (('or', 'of', 1),),
    (9, 4): (('best', 'hast', 1),),
    (9, 17): (('shell', 'shall', 1), ('bend', 'hand', 1)),
    (9, 20): (('shell', 'shall', 1),),
    (10, 9): (('kings ', 'kings', 1),),
    (10, 10): (('king- dome', 'kingdoms', 1),),
    (11, 4): (('land', 'and', 1),),
    (13, 5): (('tile', 'the', 1),),
    (13, 13): (('tierce', 'fierce', 1),),
    (14, 11): ((',11Thy', 'Thy', 1),),
    (15, 2): (('ton', 'on', 1),),
    (19, 21): (('per- form', 'perform', 1),),
    (21, 2): (('unfaithfully ', 'unfaithfully', 1),),
    (21, 11): (('eight', 'night', 1),),
    (22, 13): (('to morrow', 'tomorrow', 1),),
    (22, 19): (('From', 'from', 1),),
    (24, 5): (('in- habitants', 'inhabitants', 1),),
    (24, 20): (('fell', 'fall', 1),),
    (24, 23): (('fend', 'And', 1),),
    (26, 14): (('best', 'hast', 1),),
    (27, 1): (('see', 'sea', 1),),
    (27, 4): (('m', 'me', 1),),
    (27, 10): (('wilderness ', 'wilderness', 1),),
    (28, 15): (('said ', 'said', 1),),
    (28, 18): (('Sour', 'your', 1),),
    (28, 20): (('can- not', 'cannot', 1),),
    (28, 26): (('judgment ', 'judgment', 1),),
    (30, 1): (('sill', 'sin', 1),),
    (30, 3): (('the-', 'the', 1),),
    (30, 18): (('be may', 'he may', 1),),
    (30, 19): (('For the people of Sion shall dwell in Jerusalem: weeping thou shalt not weep, he will surely have pity on thee: at the voice of thy cry, se soon as he shell hear, he will answer thee.', 'For the people of Sion shall dwell in Jerusalem: weeping thou shalt not weep, he will surely have pity on thee: at the voice of thy cry, as soon as he shall hear, he will answer thee.', 1),),
    (30, 24): (('pro vender', 'provender', 1),),
    (30, 26): (('se', 'as', 1),),
    (30, 30): (('dame', 'flame', 1),),
    (31, 1): (('me many', 'are many: and in horsemen, because they are very strong', 1), ('in horsemen, because they me very strong:', 'have not trusted in the Holy One of Israel,', 1), ('trusted in the Holy One of Israel, and have not sought', 'sought', 1)),
    (31, 3): (('al', 'all', 1),),
    (32, 1): (('shell', 'shall', 1),),
    (32, 8): (('shah', 'shall', 1),),
    (32, 11): (('yen', 'you', 1),),
    (32, 14): (('docks', 'flocks', 1),),
    (32, 15): (('Until the spirit be poured upon us from on high: and the desert shall be se a charmel, and charmel shall be counted for a forest.', 'Until the spirit be poured upon us from on high: and the desert shall be as a charmel, and charmel shall be counted for a forest.', 1),),
    (33, 21): (('it place', 'a place', 1),),
    (34, 2): (('if', 'is', 1),),
    (34, 3): (('slink', 'stink', 1),),
    (36, 2): (('held', 'field', 1),),
    (36, 16): (('dg', 'fig', 1),),
    (37, 8): (('end', 'and', 1), ('W For', 'For', 1)),
    (37, 11): (('hare', 'have', 1),),
    (37, 24): (('out', 'cut', 1), ('end', 'and', 1)),
    (37, 31): (('upward ', 'upward', 1),),
    (38, 12): (('out', 'cut', 1),),
    (38, 17): (('best', 'hast', 1),),
    (38, 22): (('bed', 'had', 1), ('shah be', 'shall be', 1), ('shah', 'shall', 1)),
    (39, 3): (('Babylon', 'Babylon.', 1),),
    (39, 5): (('Rear', 'Hear', 1),),
    (40, 6): (('held', 'field', 1),),
    (40, 7): (('dower', 'flower', 1),),
    (40, 20): (('skilful', 'skillful', 1),),
    (40, 21): (('earth ', 'earth', 1),),
    (41, 18): (('bills', 'hills', 1),),
    (41, 26): (('bath', 'hath', 1),),
    (42, 9): (('head', 'hear', 1),),
    (42, 10): (('Lora', 'Lord', 1),),
    (43, 5): (('will.', 'will', 1),),
    (43, 21): (('my- self', 'myself', 1),),
    (43, 27): (('brat', 'first', 1),),
    (44, 6): (('brat', 'first', 1),),
    (45, 14): (('thins', 'thine', 1),),
    (45, 17): (('as', 'an', 1), ('con- founded', 'confounded', 1)),
    (47, 10): (('best trusted', 'hast trusted', 1), ('best said in thy heart: I am, and besides', 'hast said in thy heart: I am, and besides', 1)),
    (47, 14): (('them- selves', 'themselves', 1), ('dames', 'flames', 1)),
    (47, 15): (('best', 'hast', 1),),
    (49, 7): (('end', 'and', 1),),
    (49, 9): (('Shew', 'shew', 1),),
    (49, 18): (('se', 'as', 1),),
    (49, 19): (('end', 'and', 1),),
    (50, 11): (('dames,', 'flames,', 1), ('dames', 'flames', 1)),
    (51, 21): (('no', 'not', 1),),
    (52, 8): (('shah', 'shall', 1), ('Sion', 'Sion.', 1)),
    (53, 8): (('oh', 'off', 1),),
    (54, 6): (('For the Lord hath called thee as woman forsaken and mourning in spirit, end se a wife cast off from her youth, said thy God.', 'For the Lord hath called thee as woman forsaken and mourning in spirit, and as a wife cast off from her youth, said thy God.', 1),),
    (55, 2): (('breed', 'bread', 1),),
    (55, 3): (('lire', 'live', 1),),
    (55, 12): (('yen', 'you', 1), ('shah', 'shall', 1)),
    (56, 1): (('Lord ', 'Lord', 1),),
    (56, 12): (('to day', 'today', 1), ('to morrow', 'tomorrow', 1)),
    (57, 8): (('best', 'hast', 1),),
    (57, 16): (('end breathings', 'and breathings', 1),),
    (58, 2): (('sad', 'and', 1),),
    (58, 4): (('strife.', 'strife,', 1),),
    (58, 8): (('end', 'and', 1),),
    (58, 11): (('fail', 'fail.', 1),),
    (59, 13): (('transgression ', 'transgression', 1),),
    (59, 14): (('bath', 'hath', 1),),
    (59, 20): (('a,', 'a', 1),),
    (60, 4): (('shah', 'shall', 1),),
    (60, 13): (('Ar', 'fir', 1),),
    (61, 3): (('hint', 'him', 1),),
    (62, 6): (('wails', 'walls', 1),),
    (65, 10): (('hocks', 'flocks', 1),),
    (65, 17): (('shell', 'shall', 1),),
    (65, 18): (('end', 'and', 1),),
    (66, 4): (('y because', 'because', 1),),
    (66, 12): (('end', 'and', 1),),
    (66, 14): (('shah', 'shall', 1),),
    (66, 24): (('shah', 'shall', 1),),
}

JEREMIAH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 16): (('judgements', 'judgments', 1),),
    (1, 17): (('presence : for', 'presence: for', 1),),
    (2, 7): (('ad', 'and', 1),),
    (2, 9): (('judgement', 'judgment', 1),),
    (2, 11): (('gods,: but', 'gods: but', 1),),
    (2, 29): (('judgement', 'judgment', 1),),
    (2, 33): (('endeavor', 'endeavour', 1),),
    (2, 35): (('judgement', 'judgment', 1),),
    (3, 2): (('prostuted', 'prostituted', 1),),
    (3, 17): (('thrown', 'throne', 1),),
    (3, 19): (('cease', 'not cease', 1),),
    (3, 25): (('theLord', 'the Lord', 1),),
    (4, 2): (('judgement', 'judgment', 1),),
    (4, 9): (('amazed', 'amazed.', 1),),
    (4, 18): (('They', 'Thy', 1),),
    (5, 1): (('fins', 'find', 1), ('judgement', 'judgment', 1)),
    (5, 4): (('judgement', 'judgment', 1),),
    (5, 5): (('known', 'know', 1), ('judgement', 'judgment', 1)),
    (5, 7): (('thy', 'Thy', 1),),
    (5, 8): (('neighbor', 'neighbour', 1),),
    (5, 19): (('thou', 'Thou', 1),),
    (5, 24): (('fullness', 'fulness', 1),),
    (5, 28): (('andhave', 'and have', 1), ('judgement', 'judgment', 1)),
    (6, 12): (('for my', 'forth my', 1),),
    (6, 15): (('commmitted', 'committed', 1),),
    (6, 21): (('neighbor', 'neighbour', 1),),
    (7, 5): (('judgement', 'judgment', 1), ('neighbor', 'neighbour', 1)),
    (7, 6): (('opress', 'oppress', 1),),
    (7, 19): (('contenance', 'countenance', 1),),
    (7, 33): (('non', 'none', 1),),
    (7, 34): (('ot', 'to', 1), ('coice', 'voice', 1)),
    (8, 12): (('know', 'known', 1),),
    (9, 4): (('neighbor', 'neighbour', 1), ('his not', 'him not', 1)),
    (9, 20): (('neighbor', 'neighbour', 1),),
    (10, 8): (('shall', 'shall be', 1),),
    (10, 13): (('for the', 'forth the', 1),),
    (10, 14): (('knowledge', 'knowledge,', 1),),
    (10, 24): (('judgement', 'judgment', 1),),
    (11, 3): (('yethis', 'this', 1),),
    (11, 15): (('muck', 'much', 1),),
    (12, 8): (('is hath', 'it hath', 1),),
    (12, 14): (('neighbors', 'neighbours', 1),),
    (13, 2): (('accoding', 'according', 1),),
    (13, 13): (('Jerusalem. with', 'Jerusalem, with', 1),),
    (13, 26): (('my', 'thy', 1),),
    (14, 10): (('his', 'this', 1),),
    (14, 16): (('fanmine', 'famine', 1),),
    (15, 2): (('to the sword,', 'for the sword,', 1), ('to captivity,', 'for captivity,', 1)),
    (15, 7): (('form', 'from', 1),),
    (16, 6): (('the land', 'this land', 1),),
    (17, 2): (('high', 'the high', 1),),
    (18, 1): (('from', 'to', 1), ('to the', 'from the', 1)),
    (18, 2): (('to', 'into', 1),),
    (18, 4): (('with clay', 'of clay', 1),),
    (18, 6): (('you as', 'you, as', 1), ('potter, saith', 'potter, O house of Israel, saith', 1)),
    (18, 14): (('Shall now', 'Shall', 1),),
    (18, 20): (('so', 'to', 1), ('and', 'and to', 1)),
    (19, 13): (('houses of Juda', 'houses of the kings of Juda', 1), ('roots', 'roofs', 1)),
    (19, 14): (('people', 'the people', 1),),
    (19, 15): (('and they', 'that they', 1),),
    (20, 8): (('devistation', 'devastation', 1),),
    (21, 7): (('sword , and', 'sword, and', 1),),
    (21, 12): (('this', 'thus', 1), ('judgement', 'judgment', 1)),
    (21, 13): (('dwelleth', 'dwellest', 1),),
    (22, 3): (('judgement', 'judgment', 1),),
    (22, 8): (('neighbor', 'neighbour', 1),),
    (22, 13): (('judgement', 'judgment', 1),),
    (22, 21): (('properity', 'prosperity', 1), ('thoiu', 'thou', 1)),
    (23, 5): (('judgement', 'judgment', 1),),
    (23, 14): (('peophets', 'prophets', 1), ('hand', 'hands', 1), ('that are', 'they are', 1), ('Gamorrha', 'Gomorrha', 1)),
    (23, 15): (('and I', 'and', 1),),
    (23, 17): (('tothem', 'to them', 1), ('to you', 'upon you', 1)),
    (23, 25): (('prophesylies', 'prophesy lies', 1),),
    (23, 27): (('neighbor', 'neighbour', 1),),
    (23, 30): (('neighbor', 'neighbour', 1),),
    (23, 35): (('neighbor', 'neighbour', 1),),
    (23, 38): (('Tne', 'The', 1),),
    (24, 5): (('oif', 'of', 1), ('own good', 'good', 1)),
    (24, 6): (('be their God: and I will build', 'build', 1),),
    (25, 15): (('nations', 'the nations', 1),),
    (25, 27): (('Dring', 'Drink', 1),),
    (25, 31): (('judgement with the', 'judgment with the', 1), ('judgement', 'judgment', 1)),
    (25, 36): (('watsed', 'wasted', 1),),
    (26, 11): (('judgement', 'judgment', 1),),
    (26, 12): (('you', 'that you', 1),),
    (26, 13): (('of the evil', 'him of the evil', 1),),
    (26, 16): (('judgement', 'judgment', 1),),
    (26, 19): (('they had', 'he had', 1),),
    (27, 3): (('the of', 'the king of', 1),),
    (27, 10): (('east', 'cast', 1),),
    (27, 11): (('Will', 'I will', 1),),
    (27, 19): (('hosts d', 'hosts', 1),),
    (27, 22): (('re- stored', 'restored', 1),),
    (29, 1): (('Jeremias, the', 'Jeremias the', 1),),
    (29, 2): (('Jerusalem :', 'Jerusalem:', 1),),
    (29, 8): (('hoses', 'hosts', 1),),
    (29, 13): (('And', 'find', 1),),
    (29, 18): (('pith', 'with', 1),),
    (29, 22): (('fire :', 'fire:', 1),),
    (29, 26): (('in- stead', 'instead', 1),),
    (29, 31): (('lie :', 'lie:', 1),),
    (30, 5): (('terror : there', 'terror: there', 1),),
    (30, 6): (('children ? why', 'children? why', 1),),
    (30, 7): (('Is', 'is', 1),),
    (30, 13): (('up : thou', 'up: thou', 1),),
    (30, 16): (('captivity : and', 'captivity: and', 1),),
    (30, 18): (('I', 'I will', 1), ('place', 'high place', 1), ('found', 'founded', 1)),
    (30, 19): (('few : and', 'few: and', 1),),
    (30, 20): (('be permanent', 'shall be permanent', 1), ('me : and', 'me: and', 1), ('will', 'will visit', 1)),
    (30, 21): (('them : and', 'them: and', 1),),
    (30, 24): (('o', 'of', 1),),
    (31, 1): (('and', 'Israel, and', 1),),
    (31, 2): (('people', 'people that', 1), ('to', 'go to', 1)),
    (31, 3): (('with', 'with an', 1),),
    (31, 4): (('0', 'O', 1),),
    (31, 24): (('docks', 'flocks', 1),),
    (31, 40): (('Cedron, and the corner', 'Cedron, and to the corner', 1),),
    (32, 2): (('o', 'of', 1),),
    (32, 7): (('akin', 'next akin', 1),),
    (32, 8): (('cam', 'came', 1), ('the to', 'the Lord, to', 1), ('held', 'field', 1), ('in in', 'in Anathoth in', 1), ('thins', 'thine', 1), ('this', 'that this', 1)),
    (32, 17): (('0', 'O', 1),),
    (32, 22): (('best', 'hast', 1),),
    (32, 36): (('pestilence :', 'pestilence:', 1),),
    (32, 39): (('days : and', 'days: and', 1),),
    (32, 44): (('their', 'back their', 1),),
    (33, 4): (('rue', 'are', 1),),
    (33, 26): (('cast; off', 'cast off', 1),),
    (34, 15): (('to day', 'today', 1),),
    (34, 20): (('life : and', 'life: and', 1),),
    (35, 6): (('answered : We', 'answered: We', 1),),
    (35, 13): (('Lord ?', 'Lord?', 1),),
    (35, 18): (('Cod', 'God', 1),),
    (36, 23): (('Are', 'fire', 1),),
    (36, 25): (('burn. the', 'burn the', 1),),
    (37, 4): (('people r', 'people:', 1),),
    (37, 9): (('al: the', 'all the', 1), ('Are', 'fire', 1)),
    (37, 12): (('who I', 'who', 1),),
    (38, 2): (('shell', 'shall', 1), ('pestilence : but', 'pestilence: but', 1)),
    (38, 10): (('end', 'and', 1),),
    (39, 2): (('the I', 'the', 1),),
    (39, 18): (('sword : but', 'sword: but', 1),),
    (40, 3): (('it : and', 'it: and', 1),),
    (40, 4): (('come : and', 'come: and', 1),),
    (40, 9): (('Chaldeass', 'Chaldeans', 1),),
    (40, 15): (('Oodolias', 'Godolias', 1),),
    (40, 16): (('Codolias', 'Godolias', 1),),
    (41, 8): (('Ismahel : Kill', 'Ismahel: Kill', 1),),
    (41, 10): (('Masphath : the', 'Masphath: the', 1),),
    (42, 6): (('me', 'we', 1),),
    (42, 10): (('plane', 'plant', 1),),
    (42, 21): (('and ;you', 'and you', 1),),
    (44, 21): (('Sour', 'your', 1),),
    (44, 24): (('women : Hear', 'women: Hear', 1),),
    (45, 1): (('there', 'these', 1),),
    (45, 5): (('thyself ? Seek', 'thyself? Seek', 1), ('not : for', 'not: for', 1), ('Lord ! but', 'Lord! but', 1)),
    (46, 7): (('rivers ?', 'rivers?', 1),),
    (46, 8): (('hood', 'flood', 1),),
    (46, 16): (('our nativity', 'of our nativity', 1),),
    (46, 25): (('upon them', 'and upon them', 1),),
    (46, 26): (('lives, into', 'lives, and into', 1),),
    (48, 11): (('captivity : therefore', 'captivity: therefore', 1),),
    (48, 20): (('Amen', 'Arnon', 1),),
    (48, 28): (('Iike', 'like', 1),),
    (48, 39): (('confounded ! And', 'confounded! And', 1),),
    (48, 42): (('people : because', 'people: because', 1),),
    (48, 45): (('Kesebon', 'Hesebon', 1), ('Seen', 'Seon', 1)),
    (49, 1): (('cities ?', 'cities?', 1),),
    (49, 16): (('hill : but', 'hill: but', 1),),
    (49, 19): (('m', 'me', 1),),
    (49, 25): (('joy !', 'joy!', 1),),
    (49, 27): (('rind', 'and', 1),),
    (49, 28): (('Nabuchodonouor', 'Nabuchodonosor', 1),),
    (49, 30): (('Asur', 'Asor', 1),),
    (49, 31): (('so', 'go', 1),),
    (49, 32): (('I all', 'all', 1),),
    (49, 36): (('fear', 'four', 1),),
    (49, 37): (('Lord : and', 'Lord: and', 1),),
    (50, 3): (('beast:: yea', 'beast: yea', 1),),
    (50, 13): (('hiss', 'shall hiss', 1),),
    (50, 15): (('every where', 'everywhere', 1),),
    (50, 25): (('wrath : for', 'wrath: for', 1),),
    (50, 29): (('nose', 'none', 1),),
    (50, 34): (('name : he', 'name: he', 1),),
    (50, 43): (('a, woman', 'a woman', 1),),
    (51, 14): (('saying : I', 'saying: I', 1),),
    (51, 23): (('dock', 'flock', 1),),
    (51, 33): (('thrashingfloor', 'threshingfloor', 1),),
    (51, 35): (('Sion : and', 'Sion: and', 1),),
    (51, 44): (('rations', 'nations', 1),),
    (51, 46): (('land : and', 'land: and', 1),),
    (51, 54): (('Chaldeans :', 'Chaldeans:', 1),),
    (51, 57): (('whose', 'king whose', 1),),
    (52, 1): (('Jerernias', 'Jeremias', 1),),
    (52, 3): (('t hem', 'them', 1),),
    (52, 7): (('about, ) sad', 'about,) and', 1),),
    (52, 28): (('captive : in', 'captive: in', 1),),
}

LAMENTATIONS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 20): (("Lord ?", "Lord?", 1),),
    (4, 22): (("sins. The Prayer of Jeremias the Prophet.", "sins.", 1),),
    (5, 16): (("head", "head:", 1),),
}

BARUCH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 7): (("Jerusulem", "Jerusalem", 1),),
    (1, 18): (("harkened", "hearkened", 1),),
    (1, 22): ((" Chapter2", "", 1),),
    (3, 12): (("wisdom :", "wisdom:", 1),),
    (3, 31): (("paths :", "paths:", 1),),
    (3, 35): (("cheerfuIness", "cheerfulness", 1),),
    (6, 51): (("Whence therefore", "Whence, therefore,", 1),),
    (6, 56): (("than them", "than them,", 1),),
    (6, 64): (("Knowing therefore", "Knowing, therefore,", 1),),
    (6, 72): (("Better therefore", "Better, therefore,", 1),),
}
EZEKIEL_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 3): (("Bud", "Buzi", 1),),
    (1, 8): (("they bad faces", "they had faces", 1),),
    (3, 2): (("book :", "book:", 1),),
    (4, 6): (("for it year", "for a year", 1),),
    (4, 13): (("Beat", "eat", 1),),
    (5, 11): (("God :", "God:", 1), ("ail", "all", 1),),
    (6, 3): (("Thus Faith", "Thus saith", 1),),
    (6, 5): (("Sour", "your", 1),),
    (7, 24): (("the worse of", "the worst of", 1),),
    (8, 12): (("he add to me", "he said to me", 1), ("seest.", "seest,", 1),),
    (8, 15): (("again:", "again", 1),),
    (9, 6): (("who mere before", "who were before", 1),),
    (10, 1): (("And saw", "And I saw", 1),),
    (10, 5): (("out- ward", "outward", 1),),
    (10, 6): (("wheel,", "wheel.", 1),),
    (10, 9): (("an- other", "another", 1),),
    (12, 27): (("this men", "this man", 1),),
    (14, 3): (("iniquity :", "iniquity:", 1),),
    (14, 23): (("doings :", "doings:", 1),),
    (15, 3): (("of if,", "of it,", 1),),
    (15, 7): (("them :", "them:", 1),),
    (16, 4): (("wits", "was", 1),),
    (16, 8): (("lovers :", "lovers:", 1),),
    (16, 10): (("shed", "shod", 1), ("shoes :", "shoes:", 1),),
    (16, 13): (("fine hour", "fine flour", 1),),
    (16, 18): (("them :", "them:", 1),),
    (16, 20): (("best", "hast", 1),),
    (16, 29): (("wast then", "wast thou", 1),),
    (16, 41): ((",41And", "And", 1),),
    (16, 47): (("thy ways", "thy ways.", 1),),
    (16, 48): (("as I live", "As I live", 1),),
    (16, 52): (("thy sine,", "thy sins,", 1),),
    (18, 14): (("father's sine,", "father's sins,", 1), ("them :", "them:", 1),),
    (19, 8): (("Game", "came", 1),),
    (20, 5): (("God :", "God:", 1),),
    (20, 21): (("he shell", "he shall", 1),),
    (20, 23): (("countries :", "countries:", 1),),
    (20, 45): (("saying :", "saying:", 1),),
    (20, 47): (("And any to", "And say to", 1), ("the dame of", "the flame of", 1),),
    (21, 12): (("0 son", "O son", 1),),
    (21, 28): (("say: sword,", "say: O sword,", 1),),
    (22, 12): (("and then hast", "and thou hast", 1),),
    (22, 13): (("exercised and", "exercised : and", 1), ("shed: In", "shed in", 1),),
    (22, 18): (("dress", "dross", 2),),
    (22, 19): (("dress,", "dross,", 1),),
    (23, 1): (("saying: Son of man, there were two women, daughters of one mother.", "saying:", 1),),
    (23, 2): (("And the word of the Lord came to me, saying: Son", "Son", 1),),
    (23, 21): (("papa", "paps", 1),),
    (23, 45): (("are k just", "are just", 1),),
    (23, 47): (("And lee the", "And let the", 1),),
    (24, 2): (("to day.", "today.", 1),),
    (24, 4): (("into if", "into it", 1),),
    (24, 10): (("with Are:", "with fire:", 1),),
    (24, 13): (("be- cause", "because", 1),),
    (24, 16): (("weep :", "weep:", 1),),
    (24, 21): (("de sire,", "desire,", 1),),
    (25, 7): (("behold I: will", "behold I will", 1),),
    (25, 15): (("enmities :", "enmities:", 1),),
    (26, 9): (("of mar", "of war", 1),),
    (26, 14): (("then shalt", "thou shalt", 1),),
    (26, 17): (("shall sag", "shall say", 1),),
    (27, 8): (("rowers :", "rowers:", 1),),
    (27, 21): (("rants,", "rams,", 1),),
    (27, 25): (("merchandise :", "merchandise:", 1),),
    (27, 32): (("snail", "shall", 1),),
    (28, 2): (("and T sit", "and I sit", 1),),
    (28, 13): (("stone teas", "stone was", 1),),
    (28, 17): (("thou best lost", "thou hast lost", 1),),
    (29, 9): (("and I made", "and I made it.", 1),),
    (29, 12): (("forty gears:", "forty years:", 1),),
    (29, 14): (("bring hack", "bring back", 1),),
    (29, 18): (("rendered me against", "rendered me against it.", 1),),
    (30, 10): (("God :", "God:", 1),),
    (31, 8): (("wars not", "were not", 1),),
    (31, 10): (("Lord God Because", "Lord God: Because", 1),),
    (32, 10): (("kings shell", "kings shall", 1),),
    (32, 20): (("sword :", "sword:", 1),),
    (32, 30): (("con- founded", "confounded", 1),),
    (33, 19): (("justice: be shall", "justice: he shall", 1),),
    (33, 30): (("each men", "each man", 1),),
    (33, 33): (("prophet bath", "prophet hath", 1),),
    (34, 2): (("the hocks", "the flocks", 1),),
    (34, 3): (("end you", "and you", 1),),
    (34, 6): (("flocks mere", "flocks were", 1),),
    (34, 10): (("my hock", "my flock", 1),),
    (34, 12): (("his hock", "his flock", 1),),
    (34, 15): (("sheep :", "sheep:", 1),),
    (34, 18): (("dearest", "clearest", 1),),
    (34, 22): (("my dock,", "my flock,", 1),),
    (35, 15): (("thou best rejoiced", "thou hast rejoiced", 1),),
    (36, 30): (("the held,", "the field,", 1),),
    (36, 38): (("holy dock,", "holy flock,", 1),),
    (37, 11): (("Israel :", "Israel:", 1),),
    (37, 26): (("them :", "them:", 1),),
    (38, 4): (("ail", "all", 1),),
    (38, 8): (("dwell securely in", "dwell securely in it.", 1),),
    (38, 11): (("gates :", "gates:", 1),),
    (38, 14): (("Cog:", "Gog:", 1),),
    (38, 15): (("And then shalt", "And thou shalt", 1),),
    (39, 1): (("Cog,", "Gog,", 2),),
    (39, 11): (("Cog", "Gog", 2),),
    (39, 15): (("Cog.", "Gog.", 1),),
    (40, 16): (("wore", "were", 1),),
    (40, 23): (("the ease:", "the east:", 1),),
    (40, 24): (("south :", "south:", 1),),
    (40, 28): (("gate :", "gate:", 1),),
    (40, 31): (("to It.", "to it.", 1),),
    (40, 40): (("tables. and", "tables: and", 1),),
    (40, 49): (("eight, steps", "eight steps", 1),),
    (42, 11): (("wore", "were", 1), ("going is to", "going in to", 1),),
    (42, 12): (("south :", "south:", 1),),
    (43, 20): (("crown round", "crown round about: and thou shalt cleanse, and expiate it.", 1),),
    (43, 25): (("for sill daily:", "for sin daily:", 1),),
    (43, 27): (("being, expired,", "being expired,", 1),),
    (44, 6): (("0 house", "O house", 1),),
    (44, 15): (("ceremonies or my", "ceremonies of my", 1),),
    (44, 20): (("long heir:", "long hair:", 1),),
    (45, 7): (("east; even", "east even", 1),),
    (45, 8): (("lead in Israel:", "land in Israel:", 1),),
    (45, 12): (("sides,", "sicles,", 2), ("sides make", "sicles make", 1),),
    (45, 19): (("offering :", "offering:", 1),),
    (45, 25): (("and the", "and the oil.", 1),),
    (46, 7): (("find :", "find:", 1),),
    (46, 9): (("gate :", "gate:", 1), ("that; goeth", "that goeth", 1),),
    (46, 12): (("Lord :", "Lord:", 1),),
    (46, 14): (("of ephi:", "of an ephi:", 1), ("a bin of oil", "a hin of oil", 1), ("fine hour: a to", "fine flour: a sacrifice to", 1),),
    (46, 18): (("possession :", "possession:", 1),),
    (47, 5): (("thousand. and", "thousand, and", 1),),
    (47, 10): (("multitude :", "multitude:", 1),),
    (48, 9): (("Lord :", "Lord:", 1),),
    (48, 22): (("which ale in", "which are in", 1),),
    (48, 28): (("shah", "shall", 1),),
}

HOSEA_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 2): (('Osse', 'Osee', 1),),
    (1, 7): (('Iwill', 'I will', 1),),
    (2, 16): (('me :', 'me:', 1),),
    (2, 22): (('core', 'corn', 1),),
    (3, 1): (('adulteress :', 'adulteress:', 1),),
    (4, 5): (('to day', 'today', 1),),
    (4, 14): (('shell', 'shall', 1),),
    (6, 9): (('out Sichem', 'out of Sichem', 1),),
    (6, 11): (('back captivity', 'back the captivity', 1),),
    (7, 7): (('judges :', 'judges:', 1),),
    (7, 13): (('them :', 'them:', 1),),
    (8, 5): (('cleansed ?', 'cleansed?', 1),),
    (8, 7): (('meal; end if', 'meal; and if', 1),),
    (10, 5): (('king of Bethaven', 'kine of Bethaven', 1),),
    (11, 1): (('Israel Israel', 'Israel passed away. Because Israel', 1),),
    (11, 4): (('love :', 'love:', 1),),
    (11, 6): (('sha.ll', 'shall', 1),),
    (12, 6): (('God :', 'God:', 1),),
    (12, 8): (('be- come', 'become', 1),),
    (12, 13): (('pre- served', 'preserved', 1),),
    (13, 2): (('more :', 'more:', 1),),
    (13, 3): (('morning aloud', 'morning cloud', 1),),
    (13, 9): (('0 Israel', 'O Israel', 1),),
    (13, 10): (('saidst: Q Give', 'saidst: Give', 1),),
    (13, 13): (('snail', 'shall', 1),),
    (13, 14): (('death :', 'death:', 1),),
    (13, 15): (('brothers: s the', 'brothers: the', 1),),
}

JOEL_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 19): (('0 Lord', 'O Lord', 1),),
}

AMOS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 2): (('will seed', 'will send', 1),),
    (3, 4): (('nothing ?', 'nothing?', 1),),
    (3, 5): (('somewhat ?', 'somewhat?', 1),),
    (5, 12): (('grievous sine', 'grievous sins', 1),),
    (5, 16): (('skilful', 'skillful', 1),),
    (6, 11): (('shall any to him', 'shall say to him', 1),),
    (9, 3): (('thence :', 'thence:', 1),),
}

OBADIAH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 3): (('ground ?', 'ground?', 1),),
    (1, 5): (('enough ?', 'enough?', 1),),
    (1, 8): (('Esau ?', 'Esau?', 1),),
    (1, 20): (('Bospho- rus', 'Bosphorus', 1),),
}

JONAH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 5): (('and Jones', 'and Jonas', 1),),
    (4, 6): (('fatigued):', 'fatigued),', 1),),
}

MICAH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 5): (('Jerusalem ?', 'Jerusalem?', 1),),
    (1, 10): (('weep ya not', 'weep ye not', 1),),
    (1, 14): (('Geth :', 'Geth:', 1),),
    (2, 3): (('Lord :', 'Lord:', 1),),
    (5, 8): (('docks of sheep', 'flocks of sheep', 1),),
}

NAHUM_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 4): (('dower of Libanus', 'flower of Libanus', 1),),
}

HABAKKUK_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {}

ZEPHANIAH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {}

HAGGAI_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {}

ZECHARIAH_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 9): (('my Lord ?', 'my Lord?', 1),),
    (1, 17): (('good things :', 'good things:', 1),),
    (2, 13): (('his .holy', 'his. holy', 1),),
    (3, 7): (('Beep my charge', 'keep my charge', 1),),
    (3, 8): (('then and thy friends', 'thou and thy friends', 1),),
    (3, 10): (('shell call', 'shall call', 1),),
    (6, 4): (('an- gel', 'angel', 1),),
    (6, 7): (('earth :', 'earth:', 1),),
    (6, 9): (('saying :', 'saying:', 1),),
    (8, 7): (('hosts :', 'hosts:', 1),),
    (8, 23): (('hosts :', 'hosts:', 1),),
    (9, 5): (('confounded :', 'confounded:', 1),),
    (9, 12): (('double at, I declare to day.', 'double as I declare today.', 1),),
    (9, 16): (('as the dock of his people', 'as the flock of his people', 1),),
    (10, 2): (('as a dock:', 'as a flock:', 1),),
    (11, 1): (('0 Libanus', 'O Libanus', 1),),
    (11, 7): (('the hock of slaughter', 'the flock of slaughter', 1), ('poor of the dock.', 'poor of the flock.', 1)),
    (12, 1): (('in him :', 'in him:', 1),),
    (13, 3): (('thou best spoken', 'thou hast spoken', 1),),
    (13, 4): (('to deceive :', 'to deceive:', 1),),
    (13, 5): (('ex- ample', 'example', 1),),
    (14, 5): (('flee r as you fled', 'flee as you fled', 1),),
    (14, 7): (('nor night :', 'nor night:', 1),),
    (14, 10): (('wine- presses.', 'winepresses.', 1),),
    (14, 12): (('where with', 'wherewith', 1),),
}

MALACHI_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 11): (('strange God.', 'strange god.', 1),),
}

DANIEL_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 4): (('skilful', 'skillful', 1),),
    (2, 10): (('Chaldeains', 'Chaldeans', 1),),
    (2, 35): (('thrashingfloor', 'threshingfloor', 1),),
    (2, 41): (('Arid', 'And', 1),),
    (3, 10): (('shall bear', 'shall hear', 1),),
    (3, 32): (('axe', 'are', 1),),
    (3, 42): (('deal. with', 'deal with', 1),),
    (3, 82): (('Lord.,', 'Lord,', 1),),
    (3, 100): (('kingdom, I and', 'kingdom, and', 1),),
    (4, 1): (('I Nabuchodonosor', 'I, Nabuchodonosor,', 1),),
    (4, 14): (('word And', 'word and', 1),),
    (4, 15): (('axe', 'are', 1),),
    (4, 17): (('tire', 'the', 1),),
    (4, 32): (('will, I as', 'will, as', 1),),
    (5, 12): (('Baltarsar', 'Baltassar', 1),),
    (6, 4): (('found in him', 'found in him.', 1),),
    (6, 15): (('mer.', 'men', 1),),
    (6, 24): (('bad', 'had', 1),),
    (7, 12): (('time, and time.', 'time, and a time.', 1),),
    (7, 19): (('beast.', 'beast,', 1),),
    (8, 3): (('growing up. Afterward', 'growing up.', 1),),
    (8, 4): (('I saw the ram', 'Afterward I saw the ram', 1),),
    (9, 5): (('thv', 'thy', 1),),
    (9, 27): (('shall fall:', 'shall fail:', 1), ('ihe', 'the', 1)),
    (11, 13): (('years, be', 'years, he', 1),),
    (11, 14): (('fulfil', 'fulfill', 1),),
    (12, 6): (('In linen', 'in linen', 1),),
    (13, 39): (('doors be', 'doors he', 1),),
    (13, 50): (('shew it as:', 'shew it us:', 1),),
    (13, 53): (('saith: I The', 'saith: The', 1),),
    (13, 58): (('together.,', 'together.', 1),),
    (13, 62): (('fulfil', 'fulfill', 1),),
    (14, 41): (('bad', 'had', 1),),
}

FIRST_MACC_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 28): (('set', 'sat', 1),),
    (1, 40): (('habitation to strangers,', 'habitation of strangers,', 1),),
    (2, 63): (('To day', 'Today', 1), ('to morrow', 'tomorrow', 1)),
    (4, 20): (('ad', 'and', 1),),
    (5, 14): (('Galilee', 'of Galilee', 1),),
    (5, 17): (('they', 'thy', 1),),
    (5, 20): (('alloted', 'allotted', 1), ('Gallilee:', 'Galilee:', 1)),
    (5, 32): (('to day', 'today', 1),),
    (6, 6): (('thy', 'they', 1),),
    (6, 36): (('was, the were', 'was, they were', 1),),
    (7, 42): (('to day,', 'today,', 1),),
    (9, 49): (('man:', 'men:', 1),),
    (9, 71): (('that the would', 'that he would', 1),),
    (12, 54): (('mem.', 'men.', 1),),
    (13, 21): (('and sent them', 'and send them', 1),),
    (13, 50): (('form', 'for', 1),),
    (14, 1): (('has', 'his', 1),),
    (15, 10): (('this', 'his', 1),),
    (15, 20): (('received', 'receive', 1),),
    (16, 22): (('make', 'take', 1),),
}

SECOND_MACC_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 1): (('are I', 'are', 1),),
    (1, 8): (('leaves.', 'loaves.', 1),),
    (1, 10): (('Bone', 'one', 1), ('eighty- eight,', 'eighty-eight,', 1)),
    (1, 16): (('came', 'come', 1),),
    (1, 19): (('led in Persia,', 'led into Persia,', 1), ('safe,', 'safe, so that the place was unknown to all men.', 1)),
    (1, 24): (('0', 'O', 1), ('goad', 'good', 1)),
    (1, 25): (('them :', 'them:', 1),),
    (1, 32): (('-was', 'was', 1), ('dame', 'flame', 1)),
    (1, 35): (('end', 'and', 1),),
    (2, 4): (('" where', 'where', 1),),
    (2, 6): (('And', 'find', 1),),
    (2, 8): (('"and', 'and', 1),),
    (2, 20): (('o', 'of', 1),),
    (2, 21): (('Antioch', 'Antiochus', 1),),
    (2, 22): (('that from', 'that came from', 1), ('multitude :', 'multitude:', 1)),
    (2, 27): (('under- taking', 'undertaking', 1),),
    (2, 29): (('pro- posed,', 'proposed,', 1),),
    (3, 3): (('be- longing', 'belonging', 1),),
    (3, 8): (('in- deed', 'indeed', 1), ('fulfil', 'fulfill', 1)),
    (3, 13): ((':all', 'all', 1),),
    (3, 14): (('mat- tar.', 'matter.', 1),),
    (3, 15): (('them- selves', 'themselves', 1),),
    (3, 18): (('hocking', 'flocking', 1),),
    (3, 22): (('al- mighty', 'almighty', 1),),
    (3, 27): (('Arid', 'And', 1),),
    (4, 2): (('wed', 'was', 1),),
    (4, 8): (('four- score', 'fourscore', 1),),
    (4, 12): (('up, U', 'up,', 1),),
    (4, 19): (('de- sired', 'desired', 1),),
    (4, 22): (('end', 'and', 1),),
    (4, 25): (('man- date,', 'mandate,', 1),),
    (4, 26): (('Ammonites', 'Ammonites.', 1),),
    (4, 27): (('called for', 'called for it.', 1),),
    (4, 33): (('him- self', 'himself', 1),),
    (4, 36): (('Creaks', 'Greeks', 1),),
    (5, 7): (('gee', 'get', 1), ('tile', 'the', 1)),
    (5, 12): (('slay.', 'to slay.', 1),),
    (5, 13): (('children,', 'and children,', 1),),
    (5, 14): (('o', 'of', 1),),
    (5, 17): (('habitants', 'inhabitants', 1), ('therefore', 'therefore this', 1)),
    (5, 18): (('treasury,', 'the treasury,', 1), ('as had', 'as he had', 1)),
    (6, 7): (('wore', 'were', 1),),
    (6, 20): (('ii;,', 'it,', 1),),
    (6, 25): (('end', 'and', 1),),
    (6, 30): (('be- cause', 'because', 1),),
    (7, 1): (('To', 'It', 1),),
    (7, 5): (('Are,', 'fire,', 1),),
    (7, 6): (('"as', 'as', 1),),
    (7, 8): (('Ire', 'he', 1),),
    (7, 11): (('These', 'These I', 1),),
    (7, 13): (('manner', 'manner.', 1),),
    (7, 19): (('s', 'shalt', 1),),
    (7, 20): (('ad', 'admired', 1),),
    (7, 21): (('o', 'one', 1),),
    (7, 23): (('re- store', 'restore', 1), ('your- selves', 'yourselves', 1)),
    (7, 27): (('her', 'in her', 1), ('pi', 'pity', 1), ('my', 'in my', 1), ('save', 'gave', 1), ('suck', 'suck three', 1), ('b', 'brought', 1)),
    (7, 28): (('the', 'them', 1),),
    (7, 30): (('stay ?', 'stay?', 1),),
    (7, 32): (('sine.', 'sins.', 1),),
    (8, 6): (('enemies', 'enemies,', 1),),
    (8, 7): (('every where.', 'everywhere.', 1),),
    (8, 20): (('Macedonians', 'the Macedonians', 1),),
    (8, 22): (('cap', 'captains', 1), ('one', 'each one', 1)),
    (8, 31): (('Jerusalem :', 'Jerusalem:', 1),),
    (9, 5): (('in- curable', 'incurable', 1),),
    (9, 10): (('to before', 'before', 1), ('reach', 'reach to', 1)),
    (9, 11): (('moment', 'moment.', 1),),
    (9, 23): (('she', 'he', 1),),
    (9, 24): (('ally', 'any', 1),),
    (9, 27): (('with I', 'with', 1),),
    (10, 3): (('leaves', 'loaves', 1),),
    (10, 11): (('crown.', 'crown,', 1),),
    (10, 15): (('at- tempted', 'attempted', 1),),
    (10, 20): (('For', 'for', 1),),
    (10, 25): (('hair- cloth,', 'haircloth,', 1),),
    (10, 28): (('o', 'of', 1),),
    (10, 29): (('con- ducting', 'conducting', 1),),
    (10, 36): (('Are', 'fire', 1),),
    (11, 2): (('Gentiles :', 'Gentiles:', 1),),
    (11, 4): (('four- score', 'fourscore', 1),),
    (11, 8): (('Jerusatem', 'Jerusalem', 1),),
    (11, 9): (('blessed', 'blessed the', 1), ('walls', 'and walls', 1)),
    (11, 10): (('Peaven,', 'Heaven,', 1), ('the', 'the Lord', 1)),
    (11, 11): (('my,', 'enemy,', 1), ('hundred', 'six hundred', 1)),
    (11, 15): (('Food', 'good', 1),),
    (11, 17): (('re- quested', 'requested', 1),),
    (11, 31): (('Bind', 'kind', 1), ('be- fore,', 'before,', 1)),
    (12, 1): (('Lyslas', 'Lysias', 1),),
    (12, 4): (('peace :', 'peace:', 1),),
    (12, 9): (('end', 'and', 1),),
    (12, 10): (('Ave', 'five', 1),),
    (12, 18): (('hold :', 'hold:', 1),),
    (12, 20): (('Timetheus,', 'Timotheus,', 1),),
    (12, 28): (('thou- sand', 'thousand', 1),),
    (12, 39): (('cam', 'came', 1),),
    (12, 40): (('o', 'of', 1), ('forbiddeth the', 'forbiddeth to the', 1), ('Jews:', 'Jews: so that all plainly saw, that for this cause they were slain.', 1)),
    (12, 43): (('he', 'he sent', 1),),
    (12, 44): (('that the that', 'that they that', 1),),
    (12, 45): (('the', 'they', 1),),
    (13, 1): (('forty- nine,', 'forty-nine,', 1),),
    (13, 2): (('horse- men,', 'horsemen,', 1),),
    (13, 16): (('greet', 'great', 1),),
    (13, 18): (('taken', 'taken a', 1),),
    (13, 19): (('rest', 'lost', 1),),
    (13, 23): (('Jucias:', 'Judas:', 1),),
    (13, 24): (('Cerrenians.', 'Gerrenians.', 1),),
    (14, 9): (('0', 'O', 1), ('know- eat', 'knowest', 1)),
    (14, 14): (('docks,', 'flocks,', 1),),
    (14, 19): (('pre- sent', 'present', 1),),
    (14, 20): (('the)', 'they)', 1),),
    (14, 21): (('them- selves:', 'themselves:', 1),),
    (14, 22): (('he', 'be', 1), ('practised', 'practiced', 1)),
    (14, 31): (('pre- vented', 'prevented', 1),),
    (14, 33): (('de- liver', 'deliver', 1),),
    (14, 36): (('0', 'O', 1),),
    (15, 13): (('an- other', 'another', 1), ('majesty :', 'majesty:', 1)),
    (15, 14): (('Raid:', 'said:', 1),),
    (15, 17): (('manfully :', 'manfully:', 1),),
    (15, 23): (('0', 'O', 1),),
    (15, 32): (('Nicenor,', 'Nicanor,', 1),),
}

MATTHEW_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 10): (('Manesses', 'Manasses', 1),),
    (5, 9): (('Blesses', 'Blessed', 1),),
    (5, 31): (('Whoseoever', 'whosoever', 1),),
    (5, 43): (('neighbor', 'neighbour', 1),),
    (6, 30): (('to day', 'today', 1), ('to morrow', 'tomorrow', 1)),
    (6, 34): (('to morrow', 'tomorrow', 1),),
    (7, 3): (('Any why', 'And why', 1),),
    (9, 16): (('fullness', 'fulness', 1),),
    (9, 18): (('And he was speaking', 'As he was speaking', 1),),
    (10, 36): (("And as a man's", "And a man's", 1),),
    (12, 9): (('he has passed', 'he had passed', 1),),
    (12, 12): (('it it lawful', 'it is lawful', 1),),
    (12, 45): (('that man in made', 'that man is made', 1),),
    (15, 2): (('trangress', 'transgress', 1),),
    (16, 1): (('Sadduccees', 'Sadducees', 1),),
    (16, 3): (('To day', 'Today', 1),),
    (16, 13): (('Cesarea', 'Caesarea', 1),),
    (17, 23): (('recieved', 'received', 1),),
    (19, 4): (('Made them', 'made them', 1),),
    (19, 19): (('neighbor', 'neighbour', 1),),
    (20, 3): (('going about', 'going out about', 1),),
    (21, 28): (('to day', 'today', 1),),
    (22, 4): (('beeves', 'calves', 1),),
    (22, 39): (('neighbor', 'neighbour', 1),),
    (23, 10): (('is you master', 'is your master', 1),),
    (23, 21): (('by temple', 'by the temple', 1),),
    (23, 38): (('you house', 'your house', 1),),
    (24, 24): (('shall show', 'shall shew', 1),),
    (26, 65): (('high priests', 'high priest', 1),),
    (27, 20): (('ask Barabbas, and make Jesus away', 'ask for Barabbas, and take Jesus away', 1),),
    (28, 17): (('seeing them', 'seeing him', 1),),
}

MARK_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 10): (('of he water', 'of the water', 1),),
    (2, 16): (('disiples', 'disciples', 1),),
    (2, 18): (('disiples', 'disciples', 1),),
    (3, 31): (('bretheren', 'brethren', 1),),
    (4, 16): (('recieve', 'receive', 1),),
    (6, 38): (('two fishes', 'two fishes.', 1),),
    (7, 7): (('to they worship', 'do they worship', 1),),
    (7, 10): (('Honor', 'Honour', 1),),
    (9, 30): (('his disciple,', 'his disciples,', 1),),
    (9, 43): (('Where there worm', 'Where their worm', 1),),
    (9, 47): (('Where the worm', 'Where their worm', 1),),
    (9, 49): (('unsavory', 'unsavoury', 1),),
    (12, 1): (('winefat', 'winevat', 1),),
    (13, 35): (('therefor,', 'therefore,', 1),),
    (14, 30): (('to day', 'today', 1),),
    (14, 39): (('A going away', 'And going away', 1),),
    (14, 47): (('An one of them', 'And one of them', 1),),
    (16, 20): (('every where', 'everywhere', 1),),
}

LUKE_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 11): (('alter', 'altar', 1),),
    (3, 16): (('mightier that I', 'mightier than I', 1),),
    (5, 12): (('ina certain', 'in a certain', 1),),
    (5, 26): (('to day', 'today', 1),),
    (5, 37): (('old bottle:', 'old bottles:', 1),),
    (6, 13): (('apostles):', 'apostles).', 1),),
    (7, 28): (('prophet that John', 'prophet than John', 1),),
    (9, 6): (('every where', 'everywhere', 1),),
    (9, 57): (('withersoever', 'whithersoever', 1),),
    (10, 14): (('judgement', 'judgment', 1),),
    (10, 18): (('lightening', 'lightning', 1),),
    (11, 33): (('nore', 'nor', 1),),
    (11, 51): (('alter', 'altar', 1),),
    (12, 28): (('to day', 'today', 1), ('to morrow', 'tomorrow', 1)),
    (13, 7): (('Cut it done', 'Cut it down', 1),),
    (13, 32): (('to day', 'today', 1), ('to morrow', 'tomorrow', 1)),
    (13, 33): (('to day', 'today', 1), ('to morrow', 'tomorrow', 1)),
    (14, 29): (('able ti finish', 'able to finish', 1),),
    (16, 18): (('commmitteth', 'committeth', 1),),
    (16, 25): (('Lazareth', 'Lazarus', 1),),
    (17, 24): (('lightening', 'lightning', 1),),
    (17, 35): (('keft', 'left', 1),),
    (18, 13): (('O god', 'O God', 1),),
    (18, 14): (('rather that the other', 'rather than the other', 1),),
    (20, 24): (('Shew me a', 'shew me a', 1),),
    (22, 66): (('cane together', 'came together', 1),),
    (24, 21): (('to day', 'today', 1),),
    (24, 28): (('drew night to', 'drew nigh to', 1),),
}

JOHN_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (4, 16): (('hither. 17 The woman answered, and said: I have no husband. Jesus said to her: Thou hast said well, I have no husband:', 'hither.', 1),),
    (4, 17): (('Jesus saith to her: Go, call thy husband, and come hither. 17 The woman', 'The woman', 1),),
    (4, 21): (('not in Jerusalem', 'nor in Jerusalem', 1),),
    (4, 25): (('Christ); therefore', 'Christ). Therefore', 1),),
    (8, 46): (('convince', 'convict', 1),),
    (9, 17): (('opened they eyes', 'opened thy eyes', 1),),
    (10, 35): (('to whom to word', 'to whom the word', 1),),
    (14, 9): (('Shew us', 'shew us', 1),),
    (16, 8): (('convince', 'convict', 1),),
    (19, 24): (('cast lot.', 'cast lots.', 1),),
    (19, 29): (('vinegar and hyssop', 'vinegar about hyssop', 1),),
}

ACTS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 26): (('any tongue', 'my tongue', 1),),
    (3, 10): (('Beartiful', 'Beautiful', 1),),
    (5, 16): (('neighboring', 'neighbouring', 1),),
    (5, 17): (('prist', 'priest', 1),),
    (8, 28): (('this chariot', 'his chariot', 1),),
    (9, 2): (('wemen', 'women', 1),),
    (9, 11): (('Stait', 'Strait', 1),),
    (10, 25): (('Cornelius came to meet him, Cornelius came to meet him,', 'Cornelius came to meet him,', 1),),
    (17, 30): (('every where', 'everywhere', 1),),
    (18, 9): (('nights', 'night', 1),),
    (21, 16): (('Mnason', 'Manson', 1),),
    (21, 25): (('strangles', 'strangled', 1),),
    (21, 28): (('every where', 'everywhere', 1),),
    (21, 37): (('May speak', 'May I speak', 1),),
    (23, 20): (('to morrow', 'tomorrow', 1),),
    (24, 16): (('toward God', 'towards God', 1),),
    (25, 22): (('To morrow', 'Tomorrow', 1),),
    (28, 22): (('every where', 'everywhere', 1),),
}

ROMANS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 27): (('fulfil', 'fulfill', 1),),
}

FIRST_COR_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 7): (('glory :', 'glory:', 1),),
    (2, 10): (('this Spirit', 'his Spirit', 1),),
    (3, 1): (('in Christ.', 'in Christ,', 1),),
    (3, 3): (('man ?', 'man?', 1),),
    (3, 4): (('men ?', 'men?', 1),),
    (3, 8): (('ate one', 'are one', 1),),
    (3, 16): (('in you ?', 'in you?', 1),),
    (3, 22): (('to some', 'to come', 1),),
    (4, 7): (('thee ?', 'thee?', 1), ('received ?', 'received?', 1), ('received it ?', 'received it?', 1)),
    (4, 17): (('every where', 'everywhere', 1),),
    (4, 21): (('will you ?', 'will you?', 1), ('meekness ?', 'meekness?', 1)),
    (5, 6): (('lump ?', 'lump?', 1),),
    (5, 12): (('without ?', 'without?', 1), ('within ?', 'within?', 1)),
    (6, 1): (('saints ?', 'saints?', 1),),
    (6, 2): (('world ?', 'world?', 1), ('matters ?', 'matters?', 1)),
    (6, 3): (('angels ?', 'angels?', 1), ('world ?', 'world?', 1)),
    (6, 5): (('brethren ?', 'brethren?', 1),),
    (6, 15): (('Christ ?', 'Christ?', 1), ('harlot ?', 'harlot?', 1)),
    (6, 16): (('body ?', 'body?', 1),),
    (6, 19): (('own ?', 'own?', 1),),
    (7, 16): (('husband ?', 'husband?', 1), ('wife ?', 'wife?', 1)),
    (7, 18): (('circumcised ?', 'circumcised?', 1), ('uncircumcision ?', 'uncircumcision?', 1)),
    (7, 21): (('bondman ?', 'bondman?', 1),),
    (7, 27): (('a wife ?', 'a wife?', 2),),
    (8, 3): (('any any', 'any man', 1),),
    (8, 5): (('many);', 'many).', 1),),
    (8, 10): (('idols ?', 'idols?', 1),),
    (8, 11): (('died ?', 'died?', 1),),
    (9, 24): (('prize ?', 'prize?', 1),),
    (10, 16): (('Christ ?', 'Christ?', 1), ('Lord ?', 'Lord?', 1)),
    (10, 18): (('altar ?', 'altar?', 1),),
    (10, 19): (('then ?', 'then?', 1), ('thing ?', 'thing?', 2)),
    (10, 22): (('jealousy ?', 'jealousy?', 1),),
    (10, 29): (('conscience ?', 'conscience?', 1),),
    (10, 30): (('thanks ?', 'thanks?', 1),),
    (11, 22): (('not ?', 'not?', 1),),
    (11, 30): (('inform', 'infirm', 1),),
    (12, 15): (('body ?', 'body?', 1),),
    (12, 16): (('body ?', 'body?', 1),),
    (13, 12): (('know I part', 'know in part', 1),),
    (14, 7): (('harped ?', 'harped?', 1),),
    (14, 8): (('battle ?', 'battle?', 1),),
    (14, 9): (('said ?', 'said?', 1),),
    (14, 15): (('then ?', 'then?', 1),),
    (14, 16): (('blessing ?', 'blessing?', 1),),
    (14, 23): (('mad ?', 'mad?', 1),),
    (14, 26): (('brethren ?', 'brethren?', 1),),
    (14, 36): (('from you ?', 'from you?', 1), ('unto you ?', 'unto you?', 1)),
    (15, 20): (('sleep :', 'sleep:', 1),),
    (15, 32): (('to morrow', 'tomorrow', 1),),
    (16, 11): (('breatheren', 'brethren', 1),),
    (16, 12): (('breatheren', 'brethren', 1),),
    (16, 13): (('faith,do', 'faith, do', 1),),
}

SECOND_COR_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 8): (('ignorant,brethren', 'ignorant, brethren', 1),),
    (5, 10): (('judgement', 'judgment', 1),),
    (7, 1): (('sactification', 'sanctification', 1),),
    (7, 12): (('that I did the wrong', 'that did the wrong', 1),),
    (8, 3): (('( I bear', '(I bear', 1),),
    (11, 23): (('wise):', 'wise).', 1),),
    (12, 1): (('indeed):', 'indeed),', 1),),
    (12, 3): (('knoweth):', 'knoweth),', 1),),
}

GALATIANS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (5, 16): (('fulfil', 'fulfill', 1),),
    (5, 26): (('envying on another', 'envying one another', 1),),
    (6, 2): (('fulfil', 'fulfill', 1),),
}



EPHESIANS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 3): (("Blessed by", "Blessed be", 1),),
    (1, 12): (("hoped Christ", "hoped in Christ", 1),),
    (4, 14): (("to deceive", "to deceive.", 1),),
    (4, 19): (("unto the working of all uncleanness, unto the working of all uncleanness,", "unto the working of all uncleanness,", 1),),
    (4, 25): (("speak ;ye", "speak ye", 1),),
    (5, 27): (("any; such", "any such", 1),),
    (6, 12): (("and power", "and powers", 1),),
}

PHILIPPIANS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 20): (("wither", "whether", 1),),
    (1, 22): (("that is to me", "this is to me", 1),),
    (2, 2): (("Fulfil", "Fulfill", 1),),
    (2, 30): (("fulfil", "fulfill", 1),),
    (3, 12): (("I has", "I had", 1),),
}

COLOSSIANS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 19): (("fullness", "fulness", 1),),
    (1, 25): (("fulfil", "fulfill", 1),),
    (4, 17): (("fulfil", "fulfill", 1),),
    (4, 18): (("Amen", "Amen.", 1),),
}

FIRST_THESS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 14): (("coutrymen", "countrymen", 1),),
}

SECOND_THESS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 16): (("hathloved", "hath loved", 1),),
}

FIRST_TIM_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 1): (("Savior", "Saviour", 1),),
}

SECOND_TIM_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (4, 5): (("fulfil", "fulfill", 1),),
    (4, 21): (("winter Eubulus", "winter. Eubulus", 1),),
}

TITUS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 3): (("Savior", "Saviour", 1),),
    (1, 4): (("Savior", "Saviour", 1),),
    (2, 10): (("Savior", "Saviour", 1),),
    (2, 11): (("Savior", "Saviour", 1),),
    (2, 13): (("Savior", "Saviour", 1),),
    (3, 4): (("Savior", "Saviour", 1),),
    (3, 6): (("Savior", "Saviour", 1),),
}

PHILEMON_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {}
HEBREWS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 5): (("to day", "today", 1),),
    (3, 7): (("To day", "Today", 1),),
    (3, 13): (("to day", "today", 1),),
    (3, 15): (("To day", "Today", 1),),
    (4, 7): (("To day", "Today", 2),),
    (9, 15): (("trangressions", "transgressions", 1),),
    (11, 38): (("in caved of", "in caves of", 1),),
    (13, 8): (("to day", "today", 1),),
}
JAMES_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (2, 8): (("fulfil", "fulfill", 1),),
    (4, 13): (("To day or to morrow", "Today or tomorrow", 1),),
    (5, 4): (("Lord of sabaoth.", "Lord of Sabaoth.", 1),),
}
FIRST_PET_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (4, 2): (("in the flesh ,", "in the flesh,", 1),),
}
SECOND_PET_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {}
FIRST_JOHN_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (3, 4): (("commmitteth", "committeth", 1),),
    (3, 8): (("commmitteth", "committeth", 1),),
    (3, 9): (("commmitteth", "committeth", 1),),
}
SECOND_JOHN_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {}
THIRD_JOHN_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {}
JUDE_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (1, 20): (("upon you most holy", "upon your most holy", 1),),
}
REVELATION_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (3, 16): (("neither cold, not hot", "neither cold, nor hot", 1),),
    (12, 3): (("on his head seven diadems", "on his heads seven diadems", 1),),
    (13, 8): (("all the dwell upon", "all that dwell upon", 1),),
    (17, 2): (("with the whine of her", "with the wine of her", 1),),
    (22, 1): (("And he showed me", "And he shewed me", 1),),
}

DOUAY_FIXES: dict[str, tuple[dict[tuple[int, int], tuple[tuple[str, str, int], ...]], ...]] = {
    "Gen": (GENESIS_DOUAY_FIXES, GENESIS_DOUAY_STYLE_FIXES),
    "Exo": (EXODUS_DOUAY_FIXES, EXODUS_DOUAY_STYLE_FIXES),
    "Lev": (LEVITICUS_DOUAY_FIXES, LEVITICUS_DOUAY_LINE_BREAK_FIXES),
    "Deut": (DEUTERONOMY_DOUAY_FIXES, DEUTERONOMY_DOUAY_STYLE_FIXES),
    "Josh": (JOSHUA_DOUAY_FIXES, JOSHUA_DOUAY_STYLE_FIXES),
    "Judg": (JUDGES_DOUAY_FIXES, JUDGES_DOUAY_STYLE_FIXES),
    "Ruth": (RUTH_DOUAY_FIXES,),
    "1Sam": (FIRST_KINGS_DOUAY_FIXES, FIRST_KINGS_DOUAY_STYLE_FIXES),
    "2Sam": (SECOND_KINGS_DOUAY_FIXES, SECOND_KINGS_DOUAY_STYLE_FIXES),
    "1Kgs": (THIRD_KINGS_DOUAY_FIXES, THIRD_KINGS_DOUAY_STYLE_FIXES),
    "2Kgs": (FOURTH_KINGS_DOUAY_FIXES, FOURTH_KINGS_DOUAY_STYLE_FIXES),
    "1Chr": (FIRST_PAR_DOUAY_FIXES, FIRST_PAR_DOUAY_STYLE_FIXES),
    "2Chr": (SECOND_PAR_DOUAY_FIXES, SECOND_PAR_DOUAY_STYLE_FIXES),
    "Ezra": (FIRST_ESDRAS_DOUAY_FIXES, FIRST_ESDRAS_DOUAY_STYLE_FIXES),
    "Neh": (SECOND_ESDRAS_DOUAY_FIXES, SECOND_ESDRAS_DOUAY_STYLE_FIXES),
    "Tob": (TOBIT_DOUAY_FIXES, TOBIT_DOUAY_STYLE_FIXES),
    "Jdt": (JUDITH_DOUAY_FIXES, JUDITH_DOUAY_STYLE_FIXES),
    "Esth": (ESTHER_DOUAY_FIXES, ESTHER_DOUAY_STYLE_FIXES),
    "Job": (JOB_DOUAY_FIXES, JOB_DOUAY_STYLE_FIXES),
    "Ps": (PSALMS_DOUAY_FIXES, PSALMS_DOUAY_STYLE_FIXES),
    "Prov": (PROVERBS_DOUAY_FIXES, PROVERBS_DOUAY_STYLE_FIXES),
    "Eccl": (ECCLESIASTES_DOUAY_FIXES, ECCLESIASTES_DOUAY_STYLE_FIXES),
    "Song": (CANTICLE_DOUAY_FIXES, CANTICLE_DOUAY_STYLE_FIXES),
    "Wis": (WISDOM_DOUAY_FIXES, WISDOM_DOUAY_STYLE_FIXES),
    "Sir": (),
    "Isa": (ISAIAH_DOUAY_FIXES,),
    "Jer": (JEREMIAH_DOUAY_FIXES,),
    "Lam": (LAMENTATIONS_DOUAY_FIXES,),
    "Bar": (BARUCH_DOUAY_FIXES,),
    "Ezek": (EZEKIEL_DOUAY_FIXES,),
    "Dan": (DANIEL_DOUAY_FIXES,),
    "Hos": (HOSEA_DOUAY_FIXES,),
    "Joel": (JOEL_DOUAY_FIXES,),
    "Amos": (AMOS_DOUAY_FIXES,),
    "Obad": (OBADIAH_DOUAY_FIXES,),
    "Jonah": (JONAH_DOUAY_FIXES,),
    "Mic": (MICAH_DOUAY_FIXES,),
    "Nah": (NAHUM_DOUAY_FIXES,),
    "Hab": (HABAKKUK_DOUAY_FIXES,),
    "Zeph": (ZEPHANIAH_DOUAY_FIXES,),
    "Hag": (HAGGAI_DOUAY_FIXES,),
    "Zech": (ZECHARIAH_DOUAY_FIXES,),
    "Mal": (MALACHI_DOUAY_FIXES,),
    "1Macc": (FIRST_MACC_DOUAY_FIXES,),
    "2Macc": (SECOND_MACC_DOUAY_FIXES,),
    "Matt": (MATTHEW_DOUAY_FIXES,),
    "Mark": (MARK_DOUAY_FIXES,),
    "Luke": (LUKE_DOUAY_FIXES,),
    "John": (JOHN_DOUAY_FIXES,),
    "Acts": (ACTS_DOUAY_FIXES,),
    "Rom": (ROMANS_DOUAY_FIXES,),
    "1Cor": (FIRST_COR_DOUAY_FIXES,),
    "2Cor": (SECOND_COR_DOUAY_FIXES,),
    "Gal": (GALATIANS_DOUAY_FIXES,),
    "Eph": (EPHESIANS_DOUAY_FIXES,),
    "Phil": (PHILIPPIANS_DOUAY_FIXES,),
    "Col": (COLOSSIANS_DOUAY_FIXES,),
    "1Thess": (FIRST_THESS_DOUAY_FIXES,),
    "2Thess": (SECOND_THESS_DOUAY_FIXES,),
    "1Tim": (FIRST_TIM_DOUAY_FIXES,),
    "2Tim": (SECOND_TIM_DOUAY_FIXES,),
    "Titus": (TITUS_DOUAY_FIXES,),
    "Phlm": (PHILEMON_DOUAY_FIXES,),
    "Heb": (HEBREWS_DOUAY_FIXES,),
    "Jas": (JAMES_DOUAY_FIXES,),
    "1Pet": (FIRST_PET_DOUAY_FIXES,),
    "2Pet": (SECOND_PET_DOUAY_FIXES,),
    "1John": (FIRST_JOHN_DOUAY_FIXES,),
    "2John": (SECOND_JOHN_DOUAY_FIXES,),
    "3John": (THIRD_JOHN_DOUAY_FIXES,),
    "Jude": (JUDE_DOUAY_FIXES,),
    "Rev": (REVELATION_DOUAY_FIXES,),
}
DOUAY_SAME_VERSE_OVERLAP = 0.9
DOUAY_PLACEHOLDER = re.compile(r"(?i)dummy|\[English underlay missing")


def douay_fixed(c: int, v: int, text: str, fixes: dict[tuple[int, int], tuple[tuple[str, str, int], ...]]) -> str:
    for wrong, right, expected in fixes.get((c, v), ()):
        whole_word = re.compile(rf"(?<!\w){re.escape(wrong)}(?!\w)")
        assert len(whole_word.findall(text)) == expected, (c, v, wrong, text)
        text = whole_word.sub(lambda _: right, text)
    return text


def douay_joined(book: str, c: int, v: int) -> dict:
    host = DOUAY_JOINED.get(book, {}).get((c, v))
    return {"joinedWith": f"{book}.{host[0]}.{host[1]}"} if host else {}


def douay_english(book: str, c: int, v: int, eng: dict[tuple[int, int], str]) -> tuple[str, str, list[dict]]:
    if (c, v) in DOUAY_JOINED.get(book, {}):
        host = "%s.%d.%d" % (book, *DOUAY_JOINED[book][(c, v)])
        gap = {"vulgate": f"{book}.{c}.{v}", "douay": host, "reason": "the Douay prints this verse together with the verse before", "resolution": "joined_with_previous"}
        return "", f"Douay-Rheims Challoner (joined with {host})", [gap]
    if (c, v) in DRBO_RESTORES[book]:
        gap = {"vulgate": f"{book}.{c}.{v}", "reason": "eng-dra has no text for this verse", "resolution": "drbo_restore"}
        return DRBO_RESTORES[book][(c, v)], DRBO_RESTORE_SOURCE, [gap]
    src = DOUAY_SOURCES[book].get((c, v), (c, v))
    text = eng.get(src, "")
    if not text or text.lower().startswith("dummy"):
        raise ValueError(f"eng-dra has no text for {book}.{c}.{v} (source {src})")
    for fixes in DOUAY_FIXES[book]:
        text = douay_fixed(c, v, text, fixes)
    label = "Douay-Rheims Challoner (eng-dra)" if src == (c, v) else f"Douay-Rheims Challoner (eng-dra {book}.{src[0]}.{src[1]})"
    return text, label, []


def douay_tokens(text: str) -> Counter:
    return Counter(t for t in (re.sub(r"[^\w]", "", w).casefold() for w in text.split()) if t)


def douay_overlap(a: Counter, b: Counter) -> float:
    return sum((a & b).values()) / max(sum(a.values()), sum(b.values()))


def douay_guard(packs: dict[str, dict]) -> None:
    drbo = load_drbo_douay()
    for osis, pack in packs.items():
        verses = pack["verses"]
        joined = DOUAY_JOINED.get(osis, {})
        drbo_src = DOUAY_DRBO_SOURCES.get(osis, {})
        drbo_merged = DOUAY_DRBO_MERGED.get(osis, {})
        def drbo_id(c: int, v: int) -> str:
            sc, sv = drbo_src.get((c, v), (c, v))
            return f"{osis}.{sc}.{sv}"
        def drbo_text_for(c: int, v: int) -> str:
            if (c, v) in drbo_merged:
                return " ".join(drbo[f"{osis}.{mc}.{mv}"] for mc, mv in drbo_merged[(c, v)])
            return drbo[drbo_id(c, v)]
        want_drbo = [k for k in drbo if k.startswith(f"{osis}.")]
        actual_drbo = []
        for v in verses:
            key = (v["chapter"], v["verse"])
            if key in joined:
                continue
            if key in drbo_merged:
                actual_drbo.extend(f"{osis}.{mc}.{mv}" for mc, mv in drbo_merged[key])
            else:
                actual_drbo.append(drbo_id(*key))
        assert actual_drbo == want_drbo, osis
        assert not [g for g in pack["meta"].get("gaps", []) if g.get("resolution") == "missing"], osis
        keys = {(v["chapter"], v["verse"]) for v in verses}
        for table in (DOUAY_SOURCES.get(osis, {}), DRBO_RESTORES.get(osis, {}), joined, *DOUAY_FIXES.get(osis, ())):
            assert set(table) <= keys, (osis, sorted(set(table) - keys))
        chapters = defaultdict(list)
        for verse in verses:
            chapters[verse["chapter"]].append(verse)
        for chapter in chapters.values():
            pinned = {drbo_id(v["chapter"], v["verse"]): douay_tokens(drbo_text_for(v["chapter"], v["verse"])) for v in chapter if (v["chapter"], v["verse"]) not in joined}
            for verse in chapter:
                if (verse["chapter"], verse["verse"]) in joined:
                    host = "%s.%d.%d" % (osis, *joined[(verse["chapter"], verse["verse"])])
                    assert (verse["english"]["text"], verse["english"].get("joinedWith")) == ("", host), verse["id"]
                    continue
                assert "joinedWith" not in verse["english"], verse["id"]
                text = verse["english"]["text"]
                assert text.strip() and not DOUAY_PLACEHOLDER.search(text), (verse["id"], text)
                tokens = douay_tokens(text)
                scores = {vid: douay_overlap(tokens, other) for vid, other in pinned.items()}
                did = drbo_id(verse["chapter"], verse["verse"])
                same = scores[did]
                assert same >= DOUAY_SAME_VERSE_OVERLAP and same == max(scores.values()), (verse["id"], did, same, text, drbo[did])


# --- Whitaker DICTLINE index -------------------------------------------------

POS_RANK = {
    "N": 0,
    "V": 1,
    "PRON": 2,
    "ADJ": 3,
    "ADV": 4,
    "PREP": 5,
    "CONJ": 6,
    "INTERJ": 7,
    "NUM": 8,
}


def _freq_rank(flags: str) -> int:
    # Whitaker freq letter near end of flag block: A (very frequent) … F
    m = re.search(r"\b([A-F])\b(?:\s+[A-Z]){0,3}\s+[A-Za-z\[\(]", flags)
    if not m:
        return 5
    return "ABCDEF".index(m.group(1)) if m.group(1) in "ABCDEF" else 5


def load_whitaker_index(path: Path) -> dict[str, list[dict]]:
    """Index DICTLINE by stem → list of entries (Biblical POS preference at resolve)."""
    index: dict[str, list[dict]] = defaultdict(list)
    if not path.exists():
        print("WARN: DICTLINE missing — all glosses will be stubs")
        return index

    meaning_re = re.compile(r"\s[A-Z]\s[A-Z]\s[A-Z]\s[A-Z]\s[A-Z]\s+(.*)$")
    for line in path.read_text(encoding="latin-1", errors="replace").splitlines():
        if not line.strip() or line.startswith("--"):
            continue
        mpos = re.search(
            r"\s(N|V|ADJ|ADV|PREP|CONJ|INTERJ|PRON|NUM|PACK|SUPINE|TACKON|PREFIX|SUFFIX)\s+",
            line,
        )
        if not mpos:
            continue
        pos = mpos.group(1)
        stem_field = line[: mpos.start()].strip()
        stems = [lemma_key(x) for x in stem_field.split() if lemma_key(x)]
        # Gender if noun (after POS N … F/M/C/N)
        gender = None
        gm = re.search(r"\sN\s+\d+\s+\d+\s+([FMCN])\s+", line)
        if gm:
            gender = gm.group(1)
        mm = meaning_re.search(line)
        if mm:
            meaning = mm.group(1).strip()
        else:
            meaning = line[mpos.end() :].strip()
            meaning = (
                re.sub(r"^.*?([A-Za-z\[\(].*)$", r"\1", meaning)
                if re.search(r"[A-Za-z\[\(]", meaning)
                else meaning
            )
        if not meaning or len(meaning) < 2:
            continue
        primary = re.split(r"[;]", meaning)[0].strip()
        primary = re.sub(r"\s+", " ", primary)
        if len(primary) > 120:
            primary = primary[:117] + "..."
        # Prefer Christian/Biblical area flag E
        area_e = bool(re.search(r"\sE\s+[A-Z]\s+[A-Z]\s+", line[mpos.end() : mpos.end() + 40]))
        entry = {
            "primary": primary,
            "definition": meaning[:500],
            "source": "Whitaker WORDS (DICTLINE.GEN)",
            "pos": pos,
            "gender": gender,
            "freq": _freq_rank(line),
            "biblical_area": area_e,
        }
        for st in stems:
            if st:
                index[st].append(entry)
    print(f"Whitaker stems indexed: {len(index)}")
    return index


# True Biblical noun homographs only — NOT bare prep "de", not all "de*" stems.
DEUS_HOMOGRAPH_KEYS = frozenset(
    {"deus", "dei", "deo", "deum", "deos", "deis", "deorum"}
)
CLOSED_CLASS_POS = frozenset({"PREP", "CONJ", "PRON", "ADV", "INTERJ"})


def _is_dominus_homograph(surface_key: str) -> bool:
    return surface_key.startswith("domin")


def _is_deus_homograph(surface_key: str) -> bool:
    return surface_key in DEUS_HOMOGRAPH_KEYS


def pick_whitaker_entry(entries: list[dict], surface_key: str) -> dict:
    """Select DICTLINE sense.

    Policy (v0.1.2):
      - Biblical N/V preference ONLY for true homographs deus/dominus families.
      - Do NOT apply that preference to prep/conj/pron/adv (closed-class).
      - When closed-class POS exists among candidates, prefer it over N/V.
    """

    has_closed = any((e.get("pos") or "") in CLOSED_CLASS_POS for e in entries)
    homograph_nv = _is_dominus_homograph(surface_key) or _is_deus_homograph(surface_key)

    def score(e: dict) -> tuple:
        pos = e.get("pos") or ""
        gender = e.get("gender")
        prefer_m_n = 0
        if homograph_nv:
            if pos == "N" and gender == "M":
                prefer_m_n = -2
            elif pos == "N" and gender == "F":
                prefer_m_n = 3  # demote mistress/goddess
        if has_closed and not homograph_nv:
            # Prefer prep/conj/pron/adv when present; demote stray N/V
            pos_penalty = 0 if pos in CLOSED_CLASS_POS else 5
        elif homograph_nv:
            pos_penalty = POS_RANK.get(pos, 9)
        else:
            # Neutral POS — frequency / biblical area break ties
            pos_penalty = 0
        bib = 0 if e.get("biblical_area") else 1
        return (prefer_m_n, pos_penalty, e.get("freq", 5), bib, e.get("primary", ""))

    return sorted(entries, key=score)[0]


def simple_stem_candidates(key: str) -> list[str]:
    """Naive de-inflection candidates for Biblical Latin POC (Scriba to improve)."""
    cands = [key]
    for suf in (
        "orum", "arum", "ibus",
        "is", "os", "as", "am", "um", "us", "a", "o", "e", "i",
        "ae", "ei", "ui", "em", "es", "ea", "ia",
        "tur", "ntur", "mini", "mur", "tis", "mus", "nt", "t", "s",
        "re", "ri", "isse",
    ):
        if key.endswith(suf) and len(key) - len(suf) >= 3:
            cands.append(key[: -len(suf)])
            base = key[: -len(suf)]
            for add in ("us", "a", "um", "is", "o", "e", "r"):
                cands.append(base + add)
    seen = set()
    out = []
    for c in cands:
        if c and c not in seen:
            seen.add(c)
            out.append(c)
    return out


def ensure_curated_gloss(ckey: str, gloss_ids: dict) -> str:
    gid = f"curated:{ckey}"
    if gid not in gloss_ids:
        d = CURATED_GLOSS_DEFS[ckey]
        gloss_ids[gid] = {
            "id": gid,
            "primary": d["primary"],
            "senses": list(d["senses"]),
            "source": d["source"],
            "definition": d["definition"],
            "note": d["note"],
        }
    return gid


def resolve_gloss(key: str, whitaker: dict[str, list[dict]], gloss_ids: dict) -> str | None:
    """Return glossId. Curated Biblical overrides beat naive Whitaker stem hits."""
    if not key:
        return None

    # 1) Curated surface / alias (blockers + must-list)
    ckey = CURATED_SURFACE_ALIASES.get(key)
    if ckey is None and key in CURATED_GLOSS_DEFS:
        ckey = key
    if ckey is not None and ckey in CURATED_GLOSS_DEFS:
        return ensure_curated_gloss(ckey, gloss_ids)

    # 2) Whitaker with Biblical POS preference
    entry = None
    matched = None
    for cand in simple_stem_candidates(key):
        if cand in whitaker and whitaker[cand]:
            entry = pick_whitaker_entry(whitaker[cand], key)
            matched = cand
            break
    if entry is None:
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — Whitaker miss]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": "No DICTLINE stem hit for surface; pending review.",
            }
        return gid

    # Guard: if Whitaker primary is a known false friend for this surface family, demote
    FALSE_FRIEND = {
        "deus": ("misuse", "use wrongly"),
        "sum": ("highest", "take up"),
        "ejus": ("abjure",),
        "ejur": ("abjure",),
    }
    # meus-family surfaces must never resolve via w:mei (mingō) "urinate"
    MEUS_FAMILY = frozenset({
        "meus", "mea", "meum", "mei", "meae", "meo", "meam",
        "meorum", "mearum", "meis", "meos", "meas", "mi",
    })
    prim = (entry.get("primary") or "").lower()
    if key in MEUS_FAMILY and (
        matched == "mei"
        or "urinate" in prim
        or "make water" in prim
    ):
        # Prefer curated if available; else stub rather than ship mingō
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked meiō/urinate]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker mei/mingō hit ({entry.get('primary')}); meus-family only.",
            }
        return gid
    # quis must never take qui ADV "how?"
    if key == "quis" and (
        "how?" in prim or prim.startswith("how") or matched == "qui"
    ):
        if "quis" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("quis", gloss_ids)
        gid = f"stub:quis"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked qui how?]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker qui ADV how? for quis ({entry.get('primary')}).",
            }
        return gid
    # illud/ille-family must never take illūdō mock/sexual
    ILLE_FAMILY = frozenset({
        "illud", "ille", "illa", "illum", "illam", "illius", "illi", "illo",
        "illis", "illos", "illas", "illae", "illorum", "illarum",
    })
    if key in ILLE_FAMILY and (
        matched == "illud"
        or "sexual" in prim
        or "mock" in prim
        or "ridicule" in prim
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked illūdō/sexual]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker illūdō hit ({entry.get('primary')}); ille demonstrative only.",
            }
        return gid
    # manus-family must never take maneō remain / sexual overnight
    MANUS_FAMILY = frozenset({
        "manus", "manum", "manu", "manui", "manibus", "manuum",
    })
    if key in MANUS_FAMILY and (
        "remain" in prim
        or "abide" in prim
        or "spend the night" in prim
        or "sexual" in prim
        or ("hand" not in prim and matched == "man")
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked maneō/sexual overnight]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker maneō hit ({entry.get('primary')}); manus hand only.",
            }
        return gid
    # Adam proper name must never take adamō / w:adam lust
    if key == "adam" and (
        matched == "adam"
        or "lust" in prim
        or "fall in love" in prim
        or "love passionately" in prim
    ):
        if "adam" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("adam", gloss_ids)
        gid = f"stub:adam"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked adamō/lust]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker adamō/lust hit ({entry.get('primary')}); proper name Adam only.",
            }
        return gid
    # Adam genitive Adæ/Adae must never take w:adar plow carefully
    if key == "adae" and (
        matched == "adar"
        or "plow" in prim
        or "plough" in prim
    ):
        if "adae" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("adae", gloss_ids)
        gid = f"stub:adae"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked adar/plow]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker adar/plow hit ({entry.get('primary')}); Adam genitive only.",
            }
        return gid

    # Sella/Sellæ (Lamech wife) must never take sell-/chair
    if key in ("sella", "sellae") and (
        "chair" in prim
        or "seat" in prim
        or "stool" in prim
        or "saddle" in prim
        or matched in ("sell", "sellar")
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sell/chair]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker sell/chair hit ({entry.get('primary')}); Sella proper name only.",
            }
        return gid

    # terra NOUN family must never take terreō / w:terr frighten (do NOT fold terror/terrestris/terret)
    TERRA_FAMILY = frozenset({
        "terra", "terram", "terrae", "terras", "terris", "terrarum",
        "terraque", "terramque", "terraeque", "terrasque", "terrisque", "terrarumque",
    })
    if key in TERRA_FAMILY and (
        "frighten" in prim
        or "terrify" in prim
        or "scare" in prim
        or "deter" in prim
        or (matched == "terr" and "earth" not in prim and "land" not in prim and "ground" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked terreō/frighten]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker terreō/w:terr hit ({entry.get('primary')}); terra earth/land only.",
            }
        return gid

    # --- v0.1.8 Wave 2 SHIP_BLOCK guards (prefer N) ---
    CAELUM_FAMILY = frozenset({
        "caelum", "caeli", "caelo", "caelos", "caelis", "caelorum",
        "caelumque", "caelique", "caeloque", "caelosque", "caelisque", "caelorumque",
    })
    if key in CAELUM_FAMILY and (
        "beer" in prim
        or matched == "caeli"
        or (matched == "cael" and "heaven" not in prim and "sky" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked caeli/beer]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker caeli/beer hit ({entry.get('primary')}); caelum heaven only.",
            }
        return gid
    DIES_FAMILY = frozenset({
        "dies", "die", "diem", "diei", "diebus", "dierum",
        "diesque", "dieque", "diemque", "dieique", "diebusque", "dierumque",
    })
    if key in DIES_FAMILY and (
        "quarter" in prim
        or "diesis" in prim
        or "tone" in prim
        or matched == "dies"
        or (matched == "di" and "day" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked diesis/quarter tone]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker diesis hit ({entry.get('primary')}); dies day only.",
            }
        return gid
    LUX_FAMILY = frozenset({
        "lux", "lucem", "lucis", "luce", "luci",
        "lucemque", "lucisque", "luceque", "lucique",
    })
    # Do NOT fold luceant/lucerent (shine V) or luctus grief
    if key in LUX_FAMILY and (
        "grove" in prim
        or "luxury" in prim
        or "sprain" in prim
        or (matched == "luc" and "light" not in prim and "day" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked luc grove/luxury]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker luc grove/luxury ({entry.get('primary')}); lux light only.",
            }
        return gid
    AQUA_FAMILY = frozenset({
        "aqua", "aquae", "aquam", "aquas", "aquarum", "aquis",
        "aquaque", "aquaeque", "aquamque", "aquasque", "aquarumque", "aquisque",
    })
    # Do NOT fold aquilonem (north wind)
    if key in AQUA_FAMILY and (
        "fetch" in prim
        or "bring water" in prim
        or "get/fetch" in prim
        or (matched == "aqu" and "water" not in prim and "sea" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked aquor/fetch-water]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker aquor fetch-water ({entry.get('primary')}); aqua water only.",
            }
        return gid
    TENEBRAE_FAMILY = frozenset({
        "tenebrae", "tenebras", "tenebris", "tenebrarum",
        "tenebraeque", "tenebrasque", "tenebrisque",
    })
    if key in TENEBRAE_FAMILY and (
        "darken" in prim
        or "make dark" in prim
        or "hold" in prim
        or "keep" in prim and "dark" not in prim
        or (matched == "tenebr" and "darkness" not in prim and "dark" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked tenebrō/darken]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker tenebrō/darken ({entry.get('primary')}); tenebrae darkness only.",
            }
        return gid
    FACIES_FAMILY = frozenset({
        "faciem", "facie", "facies",
        "faciemque", "facieque", "faciesque",
    })
    # Prefer N face; do NOT fold faciam/faciat/faciens/faciet (make V)
    if key in FACIES_FAMILY and (
        "make" in prim
        or "build" in prim
        or "construct" in prim
        or "create" in prim
        or "cause" in prim
        or (
            matched == "faci"
            and "face" not in prim
            and "shape" not in prim
        )
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked faciō/make]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker faciō/make ({entry.get('primary')}); facies face N only.",
            }
        return gid
    ANIMA_FAMILY = frozenset({
        "anima", "animam", "animae", "animas", "animarum", "animo", "animis", "animum",
        "animaque", "animamque", "animaeque", "animasque",
    })
    # Do NOT fold animant*/animal*/animadvert*
    if key in ANIMA_FAMILY and (
        prim.strip() == "mind"
        or prim.startswith("mind;")
        or prim.startswith("mind,")
        or (matched == "anim" and "soul" not in prim and "spirit" not in prim and "life" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked animus/mind]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker animus/mind ({entry.get('primary')}); anima soul/living being only.",
            }
        return gid
    if key in ("imaginem", "imago", "imagine", "imaginemque") and (
        "imagine" in prim
        or "conceive" in prim
        or "picture" in prim
        or matched == "imagin"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key if key in CURATED_GLOSS_DEFS else "imaginem")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked imaginor/imagine]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker imaginor ({entry.get('primary')}); imago image only.",
            }
        return gid
    if key in ("species", "speciem", "speciesque", "speciemque") and (
        "look" in prim
        or "see" in prim
        or (
            matched == "speci"
            and "kind" not in prim
            and "sight" not in prim
            and "appear" not in prim
        )
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key if key in CURATED_GLOSS_DEFS else "species")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked speciō/look]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker speciō/look ({entry.get('primary')}); species kind only.",
            }
        return gid
    STELLA_FAMILY = frozenset({
        "stella", "stellas", "stellae", "stellis", "stellarum",
        "stellasque", "stellaque", "stellaeque", "stellisque", "stellarumque",
    })
    if key in STELLA_FAMILY and (
        "set" in prim
        or "furnish" in prim
        or "cover with stars" in prim
        or (matched == "stell" and "star" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        alias = CURATED_SURFACE_ALIASES.get(key)
        if alias and alias in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(alias, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked stellō/set-with-stars]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker stellō ({entry.get('primary')}); stella star only.",
            }
        return gid

    # --- v0.1.9 Wave 3 SHIP_BLOCK guards (pronouns) ---
    if key == "tibi" and (
        "flute" in prim
        or "pipe" in prim
        or matched == "tibi"
        or (matched == "tib" and "you" not in prim)
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked tibi/flute]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker tibi flute/pipe ({entry.get('primary')}); tibi to/for you only.",
            }
        return gid
    if key == "ei" and (
        "ah" in prim
        or "woe" in prim
        or "alas" in prim
        or "oh dear" in prim
        or matched == "ei"
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked ei/Ah-Woe]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker ei Ah!/Woe! ({entry.get('primary')}); ei to/for him/her only.",
            }
        return gid
    if key == "eos" and (
        "dawn" in prim
        or matched == "eos"
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked Eos/dawn]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker Eos/dawn ({entry.get('primary')}); eos them (acc.) only.",
            }
        return gid
    if key == "suas" and (
        "urge" in prim
        or "recommend" in prim
        or "advice" in prim
        or "persuade" in prim
        or matched in ("suas", "suad")
    ):
        if key in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(key, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked suas/suadeō]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker suadeō/suāsus ({entry.get('primary')}); suas his/her/their own only.",
            }
        return gid
    # Cheap pronoun stubs that were Whitaker misses — prefer curated when present
    for pkey in ("eis", "ea", "eas", "suum", "eam", "hoc", "vobis"):
        if key == pkey and pkey in CURATED_GLOSS_DEFS:
            # Always prefer curated for these surfaces even if Whitaker later gains a hit
            return ensure_curated_gloss(pkey, gloss_ids)


    # --- v0.1.10 Wave 4 SHIP_BLOCK guards (sum leftovers) ---
    if key in ("sit", "sitque") and (
        "allow" in prim
        or "permit" in prim
        or matched == "sit"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, "sit")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sit/allow]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker sinō allow/permit ({entry.get('primary')}); sit let it be/may be only.",
            }
        return gid
    if key in ("erunt", "eruntque") and (
        "pluck" in prim
        or "dig" in prim
        or "root up" in prim
        or "overthrow" in prim
        or matched in ("eru", "eruo")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, "erunt")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked erunt/eruō]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker eruō pluck/dig ({entry.get('primary')}); erunt they will be only.",
            }
        return gid
    if key in ("essem", "esses", "esset", "essent") and (
        "eat" in prim
        or "consume" in prim
        or "devour" in prim
        or "make real" in prim
        or matched in ("ess", "essent", "edo")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked ess-/eat]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker edō/essentō ({entry.get('primary')}); esse imperfect subjunctive only.",
            }
        return gid
    if key == "sint" and (
        "but if" in prim
        or matched == "sin"
    ):
        if "sint" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("sint", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sint/but-if]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker sin but if ({entry.get('primary')}); sint they may be only.",
            }
        return gid
    if key in ("sim", "simus") and (
        "flatnosed" in prim
        or "snub" in prim
        or matched == "sim"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sim/flatnosed]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker sim- flatnosed ({entry.get('primary')}); sim/simus esse subjunctive only.",
            }
        return gid
    if key == "sitis" and (
        "thirst" in prim
        or matched == "sitis"
    ):
        if "sitis" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("sitis", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sitis/thirst]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker sitis thirst ({entry.get('primary')}); sitis you (pl.) may be only.",
            }
        return gid
    if key in ("ero", "eroque") and (
        "basket" in prim
        or "reed" in prim
        or matched == "ero"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, "ero")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked ero/basket]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker ero basket ({entry.get('primary')}); ero I will be only.",
            }
        return gid
    if key in ("eris", "erisque") and (
        "hedgehog" in prim
        or matched == "eris"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, "eris")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked eris/hedgehog]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker eris hedgehog ({entry.get('primary')}); eris you will be only.",
            }
        return gid
    # Cheap sum stubs / futures — prefer curated when present
    for pkey in (
        "esset", "sis", "erit", "eritque", "erimus", "erimusque", "eritis",
        "fuerit", "fuerint", "fuisset", "eruntque", "sitque", "eroque", "erisque",
    ):
        if key == pkey and CURATED_SURFACE_ALIASES.get(pkey, pkey) in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(CURATED_SURFACE_ALIASES.get(pkey, pkey), gloss_ids)


    # --- v0.1.11 Wave 5 SHIP_BLOCK guards (proper names / false friends) ---
    if key in ("sara", "saram", "sarae", "sarai") and (
        "hoe" in prim
        or matched in ("sar", "sara")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sara/hoe]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker sar-/hoe ({entry.get('primary')}); Sarah/Sarai proper name only.",
            }
        return gid
    if key == "lot" and (
        "wash" in prim
        or "bathe" in prim
        or matched == "lot"
    ):
        if "lot" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("lot", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked lot/wash]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker lot-/wash ({entry.get('primary')}); Lot proper name only.",
            }
        return gid
    if key == "edom" and (
        "subdue" in prim
        or "tame" in prim
        or "subjugate" in prim
        or matched == "edom"
    ):
        if "edom" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("edom", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked edom/subdue]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker edom-/subdue ({entry.get('primary')}); Edom proper name only.",
            }
        return gid
    if key == "sex" and (
        prim.strip() in ("sex", "sex;")
        or prim == "sex"
        or matched == "sex"
    ):
        # Cardinal six — never leave bare English "sex" as primary
        if "sex" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("sex", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sex≠six]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker sex primary ({entry.get('primary')}); numeral six only.",
            }
        return gid
    if key in ("venit", "venitque", "venite", "veniteque") and (
        "sale" in prim
        or "sold" in prim
        or "venal" in prim
        or "go for sale" in prim
        or matched in ("venit", "vene")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, "venit")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked venit/sale]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker vēnum īre / go for sale ({entry.get('primary')}); veniō come only.",
            }
        return gid
    if key in ("adamam", "adamae") and (
        "lust" in prim
        or "love" in prim
        or "enamoured" in prim
        or matched in ("adam", "adama")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked Admah/lust]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker adamō/lust ({entry.get('primary')}); Admah place-name only.",
            }
        return gid
    if key in ("bala", "balam", "balae") and (
        "bleat" in prim
        or "baa" in prim
        or matched in ("bal", "bala")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked bala/bleat]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker bal-/bleat ({entry.get('primary')}); Bala proper name only.",
            }
        return gid
    if key == "her" and (
        "stick" in prim
        or "adhere" in prim
        or "cling" in prim
        or matched == "her"
    ):
        if "her" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("her", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked her/adhere]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker haereō/her- ({entry.get('primary')}); Her proper name only.",
            }
        return gid
    if key in ("sale", "salem") and (
        "leap" in prim
        or "jump" in prim
        or matched == "sal"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sale/leap]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker sal-/leap ({entry.get('primary')}); Sale/Salem proper name only.",
            }
        return gid


    # --- v0.1.12 Wave 6 SHIP_BLOCK guards (V-over-N mid pack prefer N) ---
    DOMUS_FAMILY = frozenset({
        "domus", "domum", "domo", "domui", "domi", "domos", "domibus",
        "domusque", "domumque", "domoque", "domuique", "domique", "domosque", "domibusque",
    })
    # Do NOT fold Dominus/Domine/dominum (Lord) — those are curated separately
    if key in DOMUS_FAMILY and (
        "subdue" in prim
        or "tame" in prim
        or "master" in prim and "house" not in prim and "home" not in prim
        or matched in ("dom", "domu")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked domō/subdue]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker domō/subdue ({entry.get('primary')}); domus house only.",
            }
        return gid
    LOCUS_FAMILY = frozenset({
        "locus", "locum", "loco", "loci", "locis",
        "locumque", "locoque", "locisque", "locusque", "locique",
    })
    if key in LOCUS_FAMILY and (
        "put" in prim
        or "station" in prim
        or ("place" in prim and ("put" in prim or "," in (entry.get("primary") or "")))
        or matched == "loc"
        or (matched == "loco" and "place of" not in prim and "instead" not in prim and "house" not in prim)
    ):
        # Prefer curated place N whenever Whitaker chose locō V (place, put, station)
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            # Always prefer curated for these surfaces (alias path normally hits first)
            if "put" in prim or "station" in prim or matched == "loc":
                return ensure_curated_gloss(ckey, gloss_ids)
            if matched == "loco" and key in LOCUS_FAMILY:
                return ensure_curated_gloss(ckey, gloss_ids)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked locō/place-V]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker locō place-V ({entry.get('primary')}); locus place N only.",
            }
        return gid
    SERVUS_FAMILY = frozenset({
        "servus", "servum", "servi", "servo", "servos", "servorum", "servis", "servam",
        "servumque", "servosque", "servisque", "servusque", "servorumque",
    })
    if key in SERVUS_FAMILY and (
        prim.strip() in ("serve", "serve;")
        or prim.startswith("serve")
        or matched in ("serv", "servi")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked serviō/serve]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker serviō/serve ({entry.get('primary')}); servus servant N only.",
            }
        return gid
    if key in ("pactum", "pactumque") and (
        "compose" in prim
        or matched == "pact"
    ):
        if "pactum" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("pactum", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked pactum/compose]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker compose ({entry.get('primary')}); pactum covenant only.",
            }
        return gid
    PECCATUM_FAMILY = frozenset({"peccatum", "peccati", "peccatumque", "peccatique"})
    if key in PECCATUM_FAMILY and (
        matched in ("pecc", "pecca")
        or ("sin" in prim and entry.get("pos") == "V")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key if key in CURATED_GLOSS_DEFS else "peccatum")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
    # Always force curated peccatum family when present (prefer N)
    if key in PECCATUM_FAMILY:
        ckey = CURATED_SURFACE_ALIASES.get(key, "peccatum")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
    VOX_FAMILY = frozenset({
        "vox", "vocem", "voce", "voci",
        "vocemque", "voceque", "voxque", "vocique",
    })
    if key in VOX_FAMILY and (
        "call" in prim
        or "summon" in prim
        or matched == "voc"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked vocō/call]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker vocō/call ({entry.get('primary')}); vox voice N only.",
            }
        return gid
    OPUS_FAMILY = frozenset({
        "opus", "opere", "opera", "operis", "operi", "operibus",
        "opusque", "opereque", "operaque", "operibusque",
    })
    if key in OPUS_FAMILY and (
        "cover" in prim
        or matched in ("oper", "operi")
        or (matched == "opus" and prim.strip() in ("need", "need;"))
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked operiō/cover]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker operiō/cover or bare need ({entry.get('primary')}); opus work N only.",
            }
        return gid
    GENUS_FAMILY = frozenset({
        "genus", "genere", "generis", "generum",
        "genusque", "genereque", "generisque", "generumque",
    })
    if key in GENUS_FAMILY and (
        "son-in-law" in prim
        or "son in law" in prim
        or matched == "gener"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked gener/son-in-law]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker gener/son-in-law ({entry.get('primary')}); genus kind/race only.",
            }
        return gid
    if key in ("boves", "bovesque") and (
        "bellow" in prim
        or "roar" in prim
        or "cry aloud" in prim
        or matched == "bov"
    ):
        if "boves" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("boves", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked bovō/bellow]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker bovō/bellow ({entry.get('primary')}); boves oxen only.",
            }
        return gid
    ANCILLA_FAMILY = frozenset({
        "ancilla", "ancillam", "ancillae", "ancillas",
        "ancillasque", "ancillamque", "ancillaque",
    })
    if key in ANCILLA_FAMILY and (
        "wait on" in prim
        or "hand and foot" in prim
        or "act as handmaid" in prim
        or matched in ("ancill", "ancillar")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked ancillor/V]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker ancillor V ({entry.get('primary')}); ancilla maidservant N only.",
            }
        return gid
    VESTIS_FAMILY = frozenset({
        "vestem", "veste", "vestibus", "vestium", "vestis",
        "vestibusque", "vestemque", "vestique",
    })
    if key in VESTIS_FAMILY and (
        "clothe" in prim
        or matched in ("vest", "vesti")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked vestiō/clothe]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker vestiō/clothe ({entry.get('primary')}); vestis garment N only.",
            }
        return gid
    PARS_FAMILY = frozenset({
        "pars", "partem", "parte", "partes", "partibus",
        "partemque", "parteque", "partesque", "partibusque",
    })
    if key in PARS_FAMILY and (
        "forbear" in prim
        or "refrain" in prim
        or prim.strip() in ("bear", "bear;")
        or matched in ("part", "pars") and ("forbear" in prim or "bear" in prim)
        or matched == "part"
        or (matched == "pars" and "part" not in prim and "portion" not in prim)
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked pars/forbear-bear]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker forbear/bear ({entry.get('primary')}); pars part N only.",
            }
        return gid
    NOMEN_FAMILY = frozenset({
        "nomen", "nomina", "nominibus",
        "nomenque", "nominaque", "nominibusque",
    })
    if key in NOMEN_FAMILY and (
        matched == "nomin"
        or ("call" in prim and "name" in prim)
        or prim.strip().startswith("name, call")
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked nominō/name-V]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker nominō name-V ({entry.get('primary')}); nomen name N only.",
            }
        return gid
    PORTA_FAMILY = frozenset({
        "porta", "portam", "portas",
        "portamque", "portasque", "portaque",
    })
    if key in PORTA_FAMILY and (
        "carry" in prim
        or "bring" in prim
        or matched == "port"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, key)
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked portō/carry]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker portō/carry ({entry.get('primary')}); porta gate N only.",
            }
        return gid
    if key in ("potum", "potus", "potumque") and (
        "be able" in prim
        or "can" == prim.strip()
        or prim.startswith("be able")
        or matched == "pot"
    ):
        ckey = CURATED_SURFACE_ALIASES.get(key, "potum")
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked potum/possum]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker possum/be able ({entry.get('primary')}); potus drink N only.",
            }
        return gid


    # --- v0.1.15 Wave 9 SHIP_BLOCK guards (similis / ornatus / qua|quae / quare) ---
    if key == "similis" and (
        "imitate" in prim
        or "copy" in prim
        or matched == "simil"
        or (matched == "similis" and "like" not in prim and "similar" not in prim)
    ):
        if "similis" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("similis", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked similō/imitate]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker similō/imitate ({entry.get('primary')}); similis ADJ like/similar only.",
            }
        return gid
    if key == "ornatus" and (
        "equip" in prim
        or "furnish" in prim
        or matched == "ornat"
        or (matched == "orno" and "adorn" not in prim and "ornament" not in prim and "array" not in prim)
    ):
        if "ornatus" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("ornatus", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked ornō/equip]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker ornō/equip ({entry.get('primary')}); ornatus N adornment/array only.",
            }
        return gid
    if key in ("qua", "quae") and (
        prim.strip() == "where"
        or prim.startswith("where")
        or (matched == "qua" and "which" not in prim and "that" not in prim and "who" not in prim)
    ):
        ckey = "quae" if key == "quae" else "qua"
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked qua/where]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker qua ADV where ({entry.get('primary')}); relative which/that only.",
            }
        return gid
    if key == "quare" and (
        ("how" in prim and "why" not in prim)
        or "in what way" in prim
        or matched == "quare" and "why" not in prim
    ):
        if "quare" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("quare", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked quare/how]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker quare how-only ({entry.get('primary')}); prefer why.",
            }
        return gid

    
    # --- v0.1.16 Wave 10 SHIP_BLOCK guards (wrong primaries) ---
    if key in ("luminaria", "luminare") and (
        "car-light" in prim or "car light" in prim or "projector" in prim
    ):
        ckey = key
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked luminare/car-light]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker car-light ({entry.get('primary')}); lights/luminary only.",
            }
        return gid
    if key == "humo" and (
        "bury" in prim or "inter" in prim or matched == "hum"
    ):
        if "humo" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("humo", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked humō/bury]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker bury ({entry.get('primary')}); humus abl. ground/soil only.",
            }
        return gid
    if key in ("comedit", "comedi") and (
        prim.strip() == "meal" or prim.startswith("meal") or matched == "comedi"
    ):
        ckey = key
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked comedi/meal]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker meal ({entry.get('primary')}); comedō ate only.",
            }
        return gid
    if key == "me" and (
        prim.startswith("my") or "personal possession" in prim
    ):
        if "me" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("me", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked me/my]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker my ({entry.get('primary')}); ego acc. me only.",
            }
        return gid
    if key == "quod" and (
        prim.startswith("because") and "that" not in prim and "which" not in prim
    ):
        if "quod" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("quod", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked quod/because-only]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker because-only ({entry.get('primary')}); that/which required.",
            }
        return gid
    if key == "vero" and (
        prim.strip() == "yes" or prim.startswith("yes")
    ):
        if "vero" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("vero", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked vero/yes]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker yes ({entry.get('primary')}); but/indeed only.",
            }
        return gid
    if key == "scientiae" and (
        "conscious" in prim or matched == "scienti"
    ):
        if "scientiae" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("scientiae", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked scientia/conscious]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker conscious ({entry.get('primary')}); of knowledge only.",
            }
        return gid
    if key == "quartus" and (
        (prim.strip() == "four" or prim == "four") and "fourth" not in prim
    ):
        if "quartus" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("quartus", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked quartus/four]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker four ({entry.get('primary')}); fourth ordinal only.",
            }
        return gid
    if key == "secundum" and (
        prim.strip() == "after" or (prim.startswith("after") and "according" not in prim)
    ):
        if "secundum" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("secundum", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked secundum/after]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker after-only ({entry.get('primary')}); according to preferred.",
            }
        return gid
    if key == "jumenta" and (
        prim.strip() == "mule" or (prim.startswith("mule") and "beast" not in prim and "cattle" not in prim)
    ):
        if "jumenta" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("jumenta", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked jumentum/mule]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker mule-only ({entry.get('primary')}); cattle/beasts of burden.",
            }
        return gid
    if key == "firmamentum" and (
        "support" in prim or "prop" in prim or "mainstay" in prim
    ):
        if "firmamentum" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("firmamentum", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked firmamentum/support]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker support/prop ({entry.get('primary')}); firmament only.",
            }
        return gid
    if key == "quam" and (
        (prim.startswith("how") and "than" not in prim and "which" not in prim)
    ):
        if "quam" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("quam", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked quam/how-only]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker how-only ({entry.get('primary')}); than/which preferred.",
            }
        return gid

    # --- v0.1.17 Wave 11 SHIP_BLOCK guards (remaining Gen1–3 wrong primaries) ---
    if key == "maria" and (
        "marius" in prim
    ):
        if "maria" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("maria", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked maria/Marius]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker Marius ({entry.get('primary')}); seas only.",
            }
        return gid
    if key in ("habens", "habent") and (
        "thong" in prim or "strap" in prim or matched == "haben"
    ):
        ckey = key
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked haben/thong]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker thong/strap ({entry.get('primary')}); habeō having only.",
            }
        return gid
    if key in ("tertius", "tertii") and (
        (prim.strip() == "three" or prim == "three") and "third" not in prim
    ):
        ckey = key
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked tertius/three]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker three ({entry.get('primary')}); third ordinal only.",
            }
        return gid
    if key == "signa" and (
        "battle standard" in prim or "battle-standard" in prim
    ):
        if "signa" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("signa", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked signa/battle-standard]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker battle standard ({entry.get('primary')}); signs only.",
            }
        return gid
    if key == "annos" and (
        "aged" in prim or (prim.startswith("old") and "year" not in prim)
    ):
        if "annos" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("annos", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked annos/aged]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker aged ({entry.get('primary')}); years only.",
            }
        return gid
    if key == "grandia" and (
        "increase" in prim or matched == "grandi"
    ):
        if "grandia" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("grandia", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked grandia/increase]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker increase ({entry.get('primary')}); great only.",
            }
        return gid
    if key == "quintus" and (
        (prim.strip() == "five" or prim == "five") and "fifth" not in prim
    ):
        if "quintus" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("quintus", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked quintus/five]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker five ({entry.get('primary')}); fifth ordinal only.",
            }
        return gid
    if key == "sextus" and (
        (prim.strip() == "six" or prim == "six") and "sixth" not in prim
    ):
        if "sextus" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("sextus", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sextus/six]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker six ({entry.get('primary')}); sixth ordinal only.",
            }
        return gid
    if key == "e" and (
        "same" in prim or "-dem" in prim or "idem" in prim or "eadem" in prim
    ):
        if "e" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("e", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked e/-dem]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker -dem/idem ({entry.get('primary')}); e/ex from only.",
            }
        return gid
    if key == "rem" and (
        prim.strip() == "oar" or prim.startswith("oar")
    ):
        if "rem" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("rem", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked rem/oar]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker oar ({entry.get('primary')}); res thing/matter only.",
            }
        return gid
    if key == "uxori" and (
        "belonging" in prim and "to/for" not in prim and "wife (dat" not in prim
    ):
        if "uxori" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("uxori", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked uxori/belonging]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker belonging-only ({entry.get('primary')}); dat. to/for wife.",
            }
        return gid
    if key in ("scientes", "sciens") and (
        "conscious" in prim
    ):
        ckey = key
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked sciens/conscious]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker conscious ({entry.get('primary')}); knowing only.",
            }
        return gid
    if key == "amborum" and (
        "go round" in prim or "visit in rotation" in prim or "inspect" in prim or matched == "amb"
    ):
        if "amborum" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("amborum", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked amborum/go-round]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker go-round ({entry.get('primary')}); of both only.",
            }
        return gid
    if key == "abscondit" and (
        ("hidden" in prim or "secret" in prim or "concealed" in prim)
        and not prim.strip().startswith("hid")
    ):
        if "abscondit" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("abscondit", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked abscondit/hidden-adj]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker hidden-adj ({entry.get('primary')}); hid V only.",
            }
        return gid
    if key == "dedit" and (
        "surrender" in prim or "give up" in prim or "give in" in prim or "give up/in" in prim
    ):
        if "dedit" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("dedit", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked dedit/surrender]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker surrender ({entry.get('primary')}); gave only.",
            }
        return gid
    if key == "conceptus" and (
        "take in" in prim or "receive" in prim or "catch" in prim or matched == "concept"
    ):
        if "conceptus" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("conceptus", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked conceptus/take-in]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker take-in V ({entry.get('primary')}); conception(s) N only.",
            }
        return gid
    if key == "paries" and (
        "wall" in prim
    ):
        if "paries" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("paries", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked paries/wall]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker wall ({entry.get('primary')}); pariō you-will-bear only.",
            }
        return gid
    if key == "vivat" and (
        "animated" in prim
    ):
        if "vivat" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("vivat", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked vivat/animated]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker animated ({entry.get('primary')}); may live only.",
            }
        return gid
    if key == "flammeum" and (
        "bridal" in prim or "veil" in prim
    ):
        if "flammeum" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("flammeum", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked flammeum/bridal-veil]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker bridal veil ({entry.get('primary')}); flaming adj only.",
            }
        return gid
    if key == "firmamento" and (
        "support" in prim or "prop" in prim or "mainstay" in prim
    ):
        if "firmamento" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("firmamento", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked firmamento/support]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker support/prop ({entry.get('primary')}); firmament only.",
            }
        return gid
    if key == "quo" and (
        (prim.startswith("where") and "which" not in prim)
    ):
        if "quo" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("quo", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked quo/where-only]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker where-only ({entry.get('primary')}); in/from which preferred.",
            }
        return gid


    # --- v0.1.18 Wave 12 SHIP_BLOCK guards (Scriba FULL residual Gen1–3) ---
    if key == "feminam" and (
        "thigh" in prim
    ):
        if "feminam" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("feminam", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked feminam/thigh]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker thigh ({entry.get('primary')}); female only.",
            }
        return gid
    if key == "caro" and (
        "dearly" in prim or prim.strip() == "dear"
    ):
        if "caro" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("caro", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked caro/dearly]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker dearly ({entry.get('primary')}); flesh only.",
            }
        return gid
    if key == "carne" and (
        "carnal" in prim or "of the_flesh" in prim
    ):
        if "carne" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("carne", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked carne/carnal]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker carnal ({entry.get('primary')}); flesh only.",
            }
        return gid
    if key in ("costam", "costis") and (
        "aromatic" in prim or "spice" in prim or "powdered root" in prim or matched == "cost"
    ):
        ckey = key
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked costa/spice]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker spice ({entry.get('primary')}); rib(s) only.",
            }
        return gid
    if key == "tigris" and (
        "tiger" in prim
    ):
        if "tigris" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("tigris", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked tigris/tiger]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker tiger ({entry.get('primary')}); Tigris river only.",
            }
        return gid
    if key == "vadit" and (
        "duel" in prim or "fight" in prim
    ):
        if "vadit" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("vadit", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked vadit/duel]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker duel ({entry.get('primary')}); goes/flows only.",
            }
        return gid
    if key == "auram" and (
        "gold" in prim or "riches" in prim
    ):
        if "auram" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("auram", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked auram/gold]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker gold ({entry.get('primary')}); breeze only.",
            }
        return gid
    if key in ("maledictus", "maledicta") and (
        "insult" in prim or "reproach" in prim or "taunt" in prim
    ):
        ckey = key
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked maledict/insult]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker insult ({entry.get('primary')}); cursed only.",
            }
        return gid
    if key in ("factum", "facta", "factus") and (
        "happen" in prim or "come about" in prim
    ):
        ckey = key
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked factum/happen]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker happen ({entry.get('primary')}); was made/done only.",
            }
        return gid
    if key == "divisit" and (
        "division" in prim and "divid" not in prim
    ):
        if "divisit" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("divisit", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked divisit/division]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker division N ({entry.get('primary')}); he divided only.",
            }
        return gid
    if key == "spiraculum" and (
        "air-hole" in prim or "vent" in prim
    ):
        if "spiraculum" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("spiraculum", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked spiraculum/vent]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker vent ({entry.get('primary')}); breath only.",
            }
        return gid
    if key == "optimum" and (
        "well" in prim or "cheaply" in prim or "agreeably" in prim or matched == "optime"
    ):
        if "optimum" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("optimum", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked optimum/well-adv]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker well-ADV ({entry.get('primary')}); best ADJ only.",
            }
        return gid
    if key == "agri" and (
        "wild" in prim
    ):
        if "agri" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("agri", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked agri/wild]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker wild ({entry.get('primary')}); of the field only.",
            }
        return gid
    if key == "uni" and (
        "unite" in prim or "combine" in prim
    ):
        if "uni" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("uni", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked uni/unite]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker unite ({entry.get('primary')}); one only.",
            }
        return gid
    if key in ("mulier", "mulierem", "mulieri") and (
        "mistress" in prim
    ):
        ckey = key if key in CURATED_GLOSS_DEFS else "mulier"
        if ckey in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss(ckey, gloss_ids)
    if key == "virago" and (
        "warlike" in prim or "heroic" in prim
    ):
        if "virago" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("virago", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked virago/warlike]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker warlike ({entry.get('primary')}); Vulgate etym. woman-from-vir.",
            }
        return gid
    if key == "septimo" and (
        (prim.strip() == "seven" or prim == "seven") and "seventh" not in prim
    ):
        if "septimo" in CURATED_GLOSS_DEFS:
            return ensure_curated_gloss("septimo", gloss_ids)
        gid = f"stub:{key}"
        if gid not in gloss_ids:
            gloss_ids[gid] = {
                "id": gid,
                "primary": "[pending review — blocked septimo/seven]",
                "senses": [],
                "source": "stub",
                "definition": None,
                "note": f"Blocked Whitaker seven ({entry.get('primary')}); seventh ordinal only.",
            }
        return gid


    for prefix, bad_bits in FALSE_FRIEND.items():
        if key == prefix or key.startswith(prefix):
            prim_ff = (entry.get("primary") or "").lower()
            if any(b in prim_ff for b in bad_bits):
                gid = f"stub:{key}"
                if gid not in gloss_ids:
                    gloss_ids[gid] = {
                        "id": gid,
                        "primary": "[pending review — false Whitaker demoted]",
                        "senses": [],
                        "source": "stub",
                        "definition": None,
                        "note": f"Demoted Whitaker hit ({entry.get('primary')}); pending review.",
                    }
                return gid

    gid = f"w:{matched}"
    if gid not in gloss_ids:
        gloss_ids[gid] = {
            "id": gid,
            "primary": entry["primary"],
            "senses": [s.strip() for s in entry["definition"].split(";") if s.strip()][:6],
            "source": entry["source"],
            "definition": entry["definition"],
            "note": f"POS-preferred ({entry.get('pos')}"
            + (f",{entry.get('gender')}" if entry.get("gender") else "")
            + ") over first DICTLINE stem.",
        }
    return gid


# --- Build pack --------------------------------------------------------------

def token_phonetic(surface: str) -> tuple[str, bool]:
    phonetic, pending = ecclesiastical_phonetic(surface)
    display_override = scriba_v0119.phonetic_override(surface)
    if display_override:
        phonetic, pending = display_override, False
    if not phonetic:
        return "[pending review]", True
    return phonetic, pending


EXODUS_STUB_NOTE = "Exodus form awaiting a reviewed gloss."
SOFER_OLD_GLOSS_DRIFT = frozenset({
    ("owner / master (to the owner)", "to/for the Lord"),
    ("you shall (not) kill", "you shall (not) kill (same text; 23.7 had no explicit row)"),
})
SOFER_KEEP_ROWS_WITH_NEW_GLOSS = frozenset({"A379"})


def exodus_final_splits() -> tuple[dict[tuple[str, str], str], dict[str, dict], frozenset[str], frozenset[str]]:
    """Scriba's FINAL Genesis sense splits, restricted to their Exodus references, the FINAL gloss ids and the
    ids that are sense splits.

    A refining sense (genesis_recheck.REFINES) takes a token from the sense it refines, so a later row wins.
    """
    splits: dict[tuple[str, str], str] = {}
    fix_rows = genesis_recheck.rows()
    for row in fix_rows:
        key = row["glossKey"]
        if row["section"] != "gen_sense_split":
            continue
        for form in genesis_recheck.forms_of(row):
            for ref in row["allRefs"].split():
                if ref.startswith("Exo."):
                    splits[(lemma_key(form), ref.removeprefix("Exo."))] = key
    entries = genesis_recheck.plan(fix_rows)[2]
    split_ids = frozenset(row["glossKey"] for row in fix_rows if row["section"] == "gen_sense_split")
    return splits, entries, frozenset(entries), split_ids


def exodus_gloss(
    vid: str, label: str, key: str, whitaker: dict, genesis_glosses: dict[str, set[str]],
    rows: scriba_v0119.ExodusRows, final: tuple[dict, dict, frozenset, frozenset], gloss_ids: dict,
) -> tuple[str, str]:
    """Return (glossId, how) with how in final, scriba, default, reused or stub.

    Precedence: Scriba's FINAL Genesis split at this verse reference; a recurrence that points at a gloss
    Genesis already ships; a Scriba row for this form at this verse; the form's earliest Scriba row;
    the gloss Genesis ships when it ships exactly one for the form and it is the pipeline's pick or one of
    Scriba's FINAL fixes; the one Genesis gloss that is not a sense split when Genesis splits the form
    by sense and no split claims this token. Anything else is a stub. A Scriba id that Genesis already ships with the same
    primary is shared; one that Genesis ships with other text, or that corrects Genesis, gets an
    Exodus-only id so Genesis is untouched.
    """
    splits, entries, final_ids, split_ids = final
    ref = vid.removeprefix("Exo.")
    split = splits.get((key, label)) or splits.get((key, ref))
    if split:
        gloss_ids.setdefault(split, dict(entries[split]))
        return split, "final"
    if (key, ref) in rows.genesis_sense:
        return rows.genesis_sense[(key, ref)], "reused"
    row = rows.by_ref.get((key, ref))
    how = "scriba"
    if row is None:
        row = rows.defaults.get(key)
        how = "default"
    if row:
        suffix = row["glossKey"].split(":", 1)[1]
        shared = row["glossKey"] if not row["glossKey"].startswith("stub:") else f"curated:{suffix}"
        taken = gloss_ids.get(shared)
        if row["section"].endswith("reuse_mismatch") or (taken and taken["primary"] != row["proposedPrimary"]):
            shared = f"curated:exo_{suffix}"
        if shared not in gloss_ids:
            gloss_ids[shared] = scriba_v0119.exodus_row_gloss(row, shared)
        assert gloss_ids[shared]["primary"] == row["proposedPrimary"], (key, ref, shared)
        return shared, how
    scriba = scriba_v0119.resolve(vid, key)
    candidate = scriba["id"] if scriba else resolve_gloss(key, whitaker, {})
    shipped = genesis_glosses.get(key, set())
    if len(shipped) == 1:
        only = next(iter(shipped))
        if only == candidate or only in final_ids:
            return only, "reused"
    elif len(shipped - split_ids) == 1 and len(shipped) > 1:
        return next(iter(shipped - split_ids)), "reused"
    return f"stub:{key}", "stub"


def exodus_sofer_gloss(
    gid: str, token: tuple[str, str, str], fixes: dict[tuple[str, str], dict], gloss_ids: dict, made: dict[str, str],
    reserved: frozenset[str], reviewed: dict[str, str],
) -> str:
    """Return the gloss id after Sofer's per-verse fix for this token, if one lists it.

    A change row ships its new gloss under Scriba's key when it has one that no wave row or shipped gloss uses,
    otherwise under curated:exo_<form>_<row>. A keep row ships a copy of the token's gloss with the row's note,
    except A379 (23:17 Domino), whose newGloss "the Lord" replaces the Genesis curated:domino gloss at that verse.
    The domino rows record oldGloss "to/for the Lord", while the Exodus pack had Scriba's wave gloss
    "owner / master (to the owner)" there; the other 58 such rows are change rows that ship their own newGloss,
    so that drift is intended. A row's note ships in learner wording (user_notes.learner_note); a row without a
    note keeps the old note.
    """
    key, label, ref = token
    row = fixes.get((key, label)) or fixes.get((key, ref))
    if row is None:
        return gid
    base = gloss_ids[gid]
    keeps_gloss = row["role"] == "keep" and row["rowId"] not in SOFER_KEEP_ROWS_WITH_NEW_GLOSS
    primary = base["primary"] if keeps_gloss else row["newGloss"]
    assert base["primary"] == row["oldGloss"] or (base["primary"], row["oldGloss"]) in SOFER_OLD_GLOSS_DRIFT, (
        row["rowId"], base["primary"], row["oldGloss"])
    if row["rowId"] not in made:
        wanted = (row["key"] or "").replace("stub:", "curated:", 1) if row["role"] == "change" else ""
        if not wanted or wanted in reserved or wanted in gloss_ids:
            wanted = f"curated:exo_{key}_{row['rowId'].lower()}"
        assert wanted not in gloss_ids, wanted
        made[row["rowId"]] = wanted
        gloss_ids[wanted] = {
            **base,
            "id": wanted,
            "primary": primary,
            "senses": primary.split(" / "),
            "source": user_notes.HEBREW_CHECK_SOURCE,
            "note": user_notes.learner_note(row["note"]) if row["note"] else base["note"],
        }
        if row["note"]:
            reviewed[wanted] = gloss_ids[wanted]["note"]
    return made[row["rowId"]]


DATA_ROW_AMENDS = frozenset({"M01"})


def exodus_token_amend(
    gid: str, key: str, ref: str, index: int, amends: dict[tuple[str, int], dict], gloss_ids: dict,
    made: dict[tuple[str, str, str | None, str | None], str], applied: set[str], reviewed: dict[str, str],
) -> str:
    """Return the gloss id after Scriba's per-token amend for this token, if one lists it.

    The amend ships as an Exodus-only gloss copied from the token's current gloss, so a key shared with Genesis
    stays as Genesis has it. Amends that agree on the gloss and the new text share one id. An amend that only
    drops a sentence from the note keeps the gloss. An amend whose text the data row already carries (DATA_ROW_AMENDS)
    changes nothing.
    """
    amend = amends.get((ref, index))
    if amend is None:
        return gid
    assert lemma_key(amend["form"]) == key, (amend["id"], amend["form"], key)
    base = gloss_ids[gid]
    drop = re.fullmatch(r'note: drop the sentence "(.+)"', amend["proposed"])
    if drop:
        assert base["primary"] == amend["ships"].removesuffix(" (gloss OK)"), (amend["id"], base["primary"])
        sentence = drop.group(1).replace("'", '"')
        assert sentence in base["note"], (amend["id"], base["note"])
        primary, note = base["primary"], base["note"].replace(" " + sentence, "")
    else:
        primary, note = amend["proposed"], amend.get("note") or base.get("note")
        if (base["primary"], base.get("note")) == (primary, note):
            assert amend["id"] in DATA_ROW_AMENDS, amend["id"]
            applied.add(amend["id"])
            return gid
        assert base["primary"] == amend["ships"], (amend["id"], base["primary"], amend["ships"])
    variant = (gid, primary, note, amend["id"] if drop else None)
    if variant not in made:
        wanted = f"curated:exo_{key}_{amend['id'].lower()}"
        assert wanted not in gloss_ids, wanted
        made[variant] = wanted
        gloss_ids[wanted] = {**base, "id": wanted, "primary": primary, "senses": primary.split(" / ")}
        if amend["id"] == "M02":
            note = f"{note} Latin initiare is broader (begin / initiate / install) than this Hebrew word."
        if note is not None:
            note = user_notes.learner_note(note)
            gloss_ids[wanted]["note"] = note
        if amend["id"] in AMEND_SCREEN_TEXT:
            gloss_ids[wanted].pop("definition", None)
            gloss_ids[wanted]["note"] = AMEND_SCREEN_NOTES[amend["id"]]
        if drop or amend.get("note") or gid in reviewed or gloss_ids[wanted].get("note") == user_notes.GENERIC_NOTE:
            reviewed[wanted] = gloss_ids[wanted].get("note")
    applied.add(amend["id"])
    return made[variant]


CARRY_OVER_NOTE_ROWS = frozenset({"A054", "A060", "A062"})
AMEND_SCREEN_TEXT = frozenset({"M07", "M13a", "M13b", "M18", "M14a", "M14b", "M14c", "M14d"})
AMEND_SCREEN_NOTES = {
    "M07": "Deo: ablative singular after coram.",
    "M13a": "nomine: ablative singular after in.",
    "M13b": "nomine: ablative singular after in.",
    "M18": "ornatus: perfect passive participle of ornare, 'adorned', here agreeing with pontifex.",
    "M14a": "Quo: 'he', in the ablative absolute 'Quo mortuo' = 'when he had died'. It links back to Joseph in the previous verse.",
    "M14b": "Quo: 'he' (the LORD), in the ablative absolute 'Quo transeunte', 'as he passed by'.",
    "M14c": "Quo: 'whither, to which place', referring back to the top of the mountain; 'Quo cum ascendisset' = 'and when he had gone up there'.",
    "M14d": "quo: 'whither, to where', the place to which the people are to be led.",
}


def exodus_carry_over_notes() -> dict[tuple[str, str], dict]:
    rows = json.loads((scriba_v0119.DATA / "exodus_sofer_sweep_addon.json").read_text(encoding="utf-8"))["rows"]
    return {(lemma_key(r["form"]), r["latinRef"]): r for r in rows if r["rowId"] in CARRY_OVER_NOTE_ROWS}


def exodus_carry_over_note(
    gid: str, key: str, ref: str, rows: dict, gloss_ids: dict, made: dict[tuple[str, str], str], reviewed: dict[str, str],
) -> str:
    """Ship the note of a no-change Hebrew-check row on its token, as an Exodus-only copy of the token's gloss."""
    row = rows.get((key, ref))
    if row is None:
        return gid
    note = user_notes.learner_note(row["note"])
    variant = (gid, note)
    if variant not in made:
        wanted = f"curated:exo_{key}_{row['rowId'].lower()}"
        assert wanted not in gloss_ids, wanted
        made[variant] = wanted
        gloss_ids[wanted] = {**gloss_ids[gid], "id": wanted, "note": note, "source": user_notes.HEBREW_CHECK_SOURCE}
        reviewed[wanted] = note
    return made[variant]


def build_exodus(whitaker: dict, genesis_glosses: dict[str, set[str]], gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_EXODUS, "EXO")
    eng = parse_douay(DOUAY_EXODUS)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    rows = scriba_v0119.exodus_rows(lemma_key)
    final = exodus_final_splits()
    sofer = scriba_v0119.exodus_sofer_fixes(lemma_key)
    sofer_made: dict[str, str] = {}
    amends = scriba_v0119.exodus_token_amends()
    amend_made: dict[tuple, str] = {}
    amends_applied: set[str] = set()
    reviewed: dict[str, str] = {}
    carry_over = exodus_carry_over_notes()
    carry_made: dict[tuple[str, str], str] = {}
    reserved = frozenset(r["glossKey"].replace("stub:", "curated:", 1) for wave in scriba_v0119.exodus_wave_rows() for r in wave) | frozenset(gloss_ids)
    entries_before = len(gloss_ids)
    ids_before = set(gloss_ids)
    how_tokens: dict[str, int] = defaultdict(int)
    form_keys: dict[str, set[str]] = defaultdict(set)
    tokens = phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Exo", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Exo.{c}.{v}"
        words = []
        surfaces = tokenize_latin(lat[(c, v)])
        occurrences = Counter(lemma_key(surface) for surface in surfaces)
        seen: Counter = Counter()
        for surface in surfaces:
            key = lemma_key(surface)
            seen[key] += 1
            label = f"{c}.{v}" if occurrences[key] == 1 else f"{c}.{v}#{seen[key]}"
            phonetic, pending = token_phonetic(surface)
            gid, how = exodus_gloss(vid, label, key, whitaker, genesis_glosses, rows, final, gloss_ids)
            gid = exodus_sofer_gloss(gid, (key, label, f"{c}.{v}"), sofer, gloss_ids, sofer_made, reserved, reviewed)
            gid = exodus_token_amend(gid, key, f"{c}.{v}", len(words), amends, gloss_ids, amend_made, amends_applied, reviewed)
            gid = exodus_carry_over_note(gid, key, f"{c}.{v}", carry_over, gloss_ids, carry_made, reviewed)
            how_tokens[how] += 1
            form_keys[how].add(key)
            if how == "stub":
                gloss_ids.setdefault(gid, {
                    "id": gid,
                    "primary": "[pending review]",
                    "senses": [],
                    "source": "stub",
                    "definition": None,
                    "note": EXODUS_STUB_NOTE,
                })
            tokens += 1
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": key or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Exo",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    words_out = [w for verse in verses_out for w in verse["words"]]
    assert set(sofer_made) == {row["rowId"] for row in sofer.values()}, set(sofer_made) ^ {row["rowId"] for row in sofer.values()}
    assert amends_applied == {a["id"] for a in amends.values()}, amends_applied ^ {a["id"] for a in amends.values()}
    for gid in set(gloss_ids) - ids_before - {w["glossId"] for w in words_out}:
        del gloss_ids[gid]
        reviewed.pop(gid, None)
    stub_forms = {w["glossId"] for w in words_out if w["glossId"].startswith("stub:")}
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Exo"],
            "scope": "Exodus (Clementine Vulgate)",
            "book": "Exo",
            "title": "Exodus",
            "glosses": {
                **meta["glosses"],
                "policy": meta["glosses"]["policy"] + " Exodus forms without a reviewed gloss are marked pending review.",
            },
            "gaps": gaps,
        },
        "chapters": [{"book": "Exo", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": tokens,
        "scribaTokens": how_tokens["scriba"] + how_tokens["default"],
        "scribaForms": len(form_keys["scriba"] | form_keys["default"]),
        "scribaDefaultTokens": how_tokens["default"],
        "scribaDefaultForms": len(form_keys["default"]),
        "finalSplitTokens": how_tokens["final"],
        "finalSplitForms": len(form_keys["final"]),
        "glossStubTokens": how_tokens["stub"],
        "glossStubForms": len(stub_forms),
        "reusedGenesisTokens": how_tokens["reused"] + how_tokens["final"],
        "reusedGenesisForms": len(form_keys["reused"] | form_keys["final"]),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, reviewed


LEVITICUS_SCRIBA_FINAL = scriba_v0119.DATA / "leviticus_scriba_final.json"
LEVITICUS_SCRIBA_ROWS = 2133
LEVITICUS_KEY_REUSE = scriba_v0119.DATA / "leviticus_lev_key_reuse_map.csv"
LEVITICUS_SOURCE = "curated Biblical Latin (Leviticus); reviewed"
LEVITICUS_HEBREW_SOURCE = "curated Biblical Latin (Leviticus); Hebrew check"
LEVITICUS_ROW_STATUSES = frozenset({"final"})
LEPRA_GROUPS = frozenset({"lepra_people", "lepra_people_related"})
LEPRA_MARKUP = re.compile(r"[\[\]{}<>~=]")
LEPRA_URL = re.compile(r"(?i)https?://|www\.")
LEPRA_DROPPED = re.compile(r"[^a-z0-9\s/_\-\u2010-\u2015]")
LEPRA_SEPARATORS = re.compile(r"[\s/_\-\u2010-\u2015]+")
LEPRA_BANNED = re.compile(r"person with (?:the )?leprosy|skin disease")
LEPRA_PARENTHESES = re.compile(r"\(([^()]*)\)")
LEPRA_TSARAAT = re.compile(r"t[sz]ara+th?")
LEPRA_LINE_BREAKS = frozenset({"Zl", "Zp"})
LEPRA_UNASSIGNED = frozenset({"Co", "Cn", "Cs"})
LEPRA_RULING = "James Kelly's Dec 14, 2026 ruling, given in Mahomes's chat between 9:28 and 9:35 AM ET and relayed by Mahomes"
AMEND_ID = re.compile(r"^curated:exo_.+_m\d+[a-z]?$")


def leviticus_reusable(gid: str, gloss_ids: dict) -> bool:
    return not gid.startswith("stub:") and gloss_ids[gid]["source"] != user_notes.HEBREW_CHECK_SOURCE and not AMEND_ID.match(gid)


def leviticus_gloss(
    vid: str, key: str, whitaker: dict, shipped: dict[str, set[str]], exodus_ids: frozenset[str],
    final_ids: frozenset[str], gloss_ids: dict,
) -> tuple[str, str]:
    earlier = shipped.get(key, set())
    if len(earlier) == 1:
        only = next(iter(earlier))
        scriba = scriba_v0119.resolve(vid, key)
        candidate = scriba["id"] if scriba else resolve_gloss(key, whitaker, {})
        if leviticus_reusable(only, gloss_ids) and (only in exodus_ids or only == candidate or only in final_ids):
            return only, "reused"
    return f"stub:{key}", "stub"


def lepra_gloss(text: object) -> str:
    if not isinstance(text, str) or not text.strip() or text != text.strip():
        raise ValueError(f"lepra people text must be non-blank without edge whitespace: {text!r}")
    if LEPRA_MARKUP.search(text) or user_notes.AGENT_NAMES.search(text) or user_notes.PROCESS_WORDING.search(text):
        raise ValueError(f"lepra people text carries markup, an agent name or process wording: {text!r}")
    if LEPRA_URL.search(text):
        raise ValueError(f"lepra people text carries a URL: {text!r}")
    if any(unicodedata.category(c) == "Cc" for c in text):
        raise ValueError(f"lepra people text carries a control character: {text!r}")
    if any(unicodedata.category(c) == "Cf" for c in text):
        raise ValueError(f"lepra people text carries a format or bidi character: {text!r}")
    if any(unicodedata.category(c) in LEPRA_LINE_BREAKS or (unicodedata.category(c) == "Zs" and c != " ") for c in text):
        raise ValueError(f"lepra people text carries a space other than a plain one, or a line separator: {text!r}")
    if any(unicodedata.category(c) in LEPRA_UNASSIGNED for c in text):
        raise ValueError(f"lepra people text carries a private-use, unassigned or surrogate character: {text!r}")
    if lepra_ruled_out(text):
        raise ValueError(f"lepra people text carries a wording ruled out by {LEPRA_RULING}: {text!r}")
    return text


def scriba_row_text(row: dict) -> tuple[str, str | None]:
    if row["swapGroup"] not in LEPRA_GROUPS:
        return row["proposedPrimary"], row["note"] or None
    return lepra_gloss(row["proposedPrimary"]), lepra_gloss(row["note"]) if row["note"] else None


def lepra_nfkc(text: str) -> str:
    nfkc = "".join(c if c.isspace() else re.sub(r"\s", "", unicodedata.normalize("NFKC", c)) for c in text).casefold()
    return "".join(ch for ch in unicodedata.normalize("NFKD", nfkc) if unicodedata.category(ch) != "Mn")


def lepra_ruled_out(text: str) -> bool:
    nfkc = lepra_nfkc(text)
    expanded = nfkc.replace("w/", "with ")
    folded = LEPRA_SEPARATORS.sub(" ", LEPRA_DROPPED.sub("", expanded))
    spaced = re.sub(r"[^a-z0-9]+", " ", expanded)
    if LEPRA_BANNED.search(folded) or LEPRA_BANNED.search(spaced):
        return True
    return any(LEPRA_TSARAAT.fullmatch(re.sub(r"[^a-z]", "", inner)) for inner in LEPRA_PARENTHESES.findall(nfkc))


def leviticus_row_id(
    key: str, older: str | None, primary: str, note: str | None, gloss_ids: dict, scriba_keys: set[str],
) -> str:
    for candidate in (older, key):
        known = gloss_ids.get(candidate) if candidate else None
        if known and known["primary"] == primary and note in (None, known.get("note")):
            return candidate
    taken = gloss_ids.keys() | {f"curated:{k}" for k in CURATED_GLOSS_DEFS}
    own = key if key not in taken else f"{key}_lev"
    assert own not in taken and (own == key or own not in scriba_keys), own
    return own


def leviticus_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = json.loads(LEVITICUS_SCRIBA_FINAL.read_text(encoding="utf-8"))["rows"]
    assert len(rows) == LEVITICUS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - LEVITICUS_ROW_STATUSES
    if unknown:
        raise ValueError(f"unknown Leviticus row status: {sorted(unknown)}")
    with LEVITICUS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = leviticus_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys)
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = LEVITICUS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else LEVITICUS_SOURCE
            gloss_ids[gid] = {
                **scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE),
                "source": source,
            }
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_leviticus(
    whitaker: dict, shipped: dict[str, set[str]], exodus_ids: frozenset[str], gloss_ids: dict, meta: dict,
) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_LEVITICUS, "LEV")
    eng = parse_douay(DOUAY_LEVITICUS)
    final_ids = exodus_final_splits()[2]
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = leviticus_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    how_tokens: dict[str, int] = defaultdict(int)
    form_keys: dict[str, set[str]] = defaultdict(set)
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Lev", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Lev.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            key = lemma_key(surface)
            phonetic, pending = token_phonetic(surface)
            gid, how = leviticus_gloss(vid, key, whitaker, shipped, exodus_ids, final_ids, gloss_ids)
            row_gloss = scriba.pop((f"{c}.{v}", index), None)
            if row_gloss:
                scriba_id, row = row_gloss
                assert surface in row["surfaceForms"], (vid, index, surface)
                assert gid in (row.get("replacesShippedGlossKey"), f"stub:{key}"), (vid, index, gid)
                gid, how = scriba_id, "scriba"
            assert how != "stub", (vid, index, surface)
            how_tokens[how] += 1
            form_keys[how].add(key)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": key or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Lev",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Lev"],
            "scope": "Leviticus (Clementine Vulgate)",
            "book": "Lev",
            "title": "Leviticus",
            "gaps": gaps,
        },
        "chapters": [{"book": "Lev", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len(form_keys["reused"] | form_keys["scriba"]),
        "reusedTokens": how_tokens["reused"],
        "reusedForms": len(form_keys["reused"]),
        "scribaTokens": how_tokens["scriba"],
        "scribaForms": len(form_keys["scriba"]),
        "scribaRows": LEVITICUS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


NUMBERS_SCRIBA_FINAL = scriba_v0119.DATA / "numbers_scriba_final.json"
NUMBERS_SCRIBA_ROWS = 4879
NUMBERS_KEY_REUSE = scriba_v0119.DATA / "numbers_num_key_reuse_map.csv"
NUMBERS_CAMPESTRIBUS_PATCH = scriba_v0119.DATA / "numbers_campestribus_patch.json"
NUMBERS_SOURCE = "curated Biblical Latin (Numbers); reviewed"
NUMBERS_HEBREW_SOURCE = "curated Biblical Latin (Numbers); Hebrew check"
VERSE_BOUND_SOURCES = frozenset({user_notes.HEBREW_CHECK_SOURCE, LEVITICUS_HEBREW_SOURCE, NUMBERS_HEBREW_SOURCE, "curated Biblical Latin (Deuteronomy); Hebrew check"})
NUMBERS_LATIN_FIXES = {(35, 1): ("in campes tribus Moab", "in campestribus Moab")}
NUMBERS_DOUAY_REMAP: dict[tuple[int, int], tuple[int, int] | None] = {
    (7, v): (7, 6) if v == 31 else (7, v + 3) for v in range(4, 90)
}
NUMBERS_DOUAY_FIXES: dict[tuple[int, int], tuple[tuple[str, str, int], ...]] = {
    (3, 47): (("sides", "sicles", 1),),
    (7, 14): (("sides", "sicles", 1),),
    (7, 19): (("sides", "sicles", 2),),
    (7, 20): (("sides", "sicles", 1),),
    (7, 25): (("sides", "sicles", 2),),
    (7, 26): (("sides", "sicles", 1),),
    (7, 31): (("sides", "sicles", 2),),
    (7, 32): (("sides", "sicles", 1),),
    (7, 37): (("sides", "sicles", 2),),
    (7, 38): (("sides", "sicles", 1),),
    (7, 43): (("sides", "sicles", 2),),
    (7, 44): (("sides", "sicles", 1),),
    (7, 49): (("full of hour tempered", "full of flour tempered", 1), ("sides", "sicles", 2),),
    (7, 50): (("sides", "sicles", 1),),
    (7, 61): (("sides", "sicles", 2),),
    (7, 62): (("sides", "sicles", 1),),
    (7, 67): (("sides", "sicles", 2),),
    (7, 68): (("sides", "sicles", 1),),
    (7, 73): (("sides", "sicles", 2),),
    (7, 74): (("sides", "sicles", 1),),
    (7, 79): (("sides", "sicles", 2),),
    (7, 80): (("sides", "sicles", 1),),
    (7, 85): (("sides", "sicles", 3),),
    (7, 86): (("sides", "sicles", 2),),
    (1, 44): (("era", "are", 1),),
    (3, 44): (("saving", "saying", 1),),
    (4, 7): (("leaves", "loaves", 1),),
    (4, 22): (("soils", "sons", 1),),
    (4, 23): (("Sears", "years", 1),),
    (5, 9): (("an", "All", 1),),
    (6, 14): (("awe", "ewe", 1),),
    (8, 2): (("leaves", "loaves", 1),),
    (8, 21): (("Lard", "Lord", 1),),
    (9, 6): (("men", "man", 1),),
    (10, 10): (("end", "and", 1),),
    (10, 20): (("Cad", "Gad", 1),),
    (10, 21): (("same", "came", 1),),
    (11, 5): (("Ash", "fish", 1),),
    (11, 9): (("and", "And", 1),),
    (12, 7): (("a who", "who", 1),),
    (14, 17): (("their", "then", 1),),
    (14, 23): (("aware", "swore", 1),),
    (14, 29): (("fin", "In", 1),),
    (14, 30): (("bend", "hand", 1),),
    (14, 33): (("ill", "in", 1),),
    (15, 6): (("hour", "flour", 1),),
    (15, 11): (("do", "do:", 1),),
    (15, 13): (("strangers", "strangers,", 1),),
    (15, 38): (("them I", "them", 1),),
    (15, 40): (("Cod", "God", 1),),
    (16, 2): (("lap", "up", 1),),
    (16, 14): (("best", "hast", 1),),
    (16, 15): (("raid", "said", 1),),
    (19, 14): (("mall", "man", 1),),
    (20, 11): (("rook", "rock", 1),),
    (20, 22): (("Her", "Hor", 1),),
    (21, 2): (("It", "If", 1),),
    (21, 5): (("end", "and", 1),),
    (21, 8): (("Make", "Make a", 1),),
    (22, 20): (("It", "If", 1),),
    (23, 12): (("Call", "Can", 1),),
    (24, 18): (("manfully", "manfully.", 1),),
    (25, 14): (("Israelite,", "Israelite, that", 1), ("prince the", "prince of the", 1),),
    (26, 15): (("hin;", "him", 1),),
    (26, 40): (("tile", "the", 1),),
    (26, 59): (("horn", "born", 1),),
    (28, 6): (("sweet.", "sweet", 1),),
    (28, 8): (("ill", "in", 1),),
    (29, 23): (("tell", "ten", 1),),
    (29, 35): (("moat", "most", 1),),
    (31, 22): (("lend", "lead", 1),),
    (32, 10): (("saying:.", "saying:", 1),),
    (32, 15): (("end", "and", 1),),
    (32, 33): (("Cad", "Gad", 1),),
    (32, 34): (("Cad", "Gad", 1),),
    (33, 3): (("eight", "sight", 1),),
    (33, 37): (("Her", "Hor", 1),),
    (33, 38): (("W the", "the", 1),),
    (33, 41): (("Her", "Hor", 1),),
    (34, 9): (("nod", "And", 1),),
    (34, 29): (("Israel,", "Israel", 1),),
    (35, 34): (("he", "be", 1),),
    (36, 11): (("father", "father,", 1),),
    (2, 15): (("forty- five", "forty-five", 1),),
    (4, 43): (("fulfil", "fulfill", 1),),
    (5, 15): (("frank- incense", "frankincense", 1),),
    (11, 18): (("to morrow", "tomorrow", 1),),
    (14, 25): (("To morrow", "Tomorrow", 1),),
    (14, 38): (("Josue .the", "Josue. the", 1),),
    (15, 8): (("fulfil", "fulfill", 1),),
    (16, 7): (("to morrow", "tomorrow", 1),),
    (16, 16): (("to morrow", "tomorrow", 1),),
    (23, 19): (("fulfil", "fulfill", 1),),
    (24, 21): (("in- deed", "indeed", 1),),
    (26, 41): (("forty- five", "forty-five", 1),),
    (30, 3): (("fulfil", "fulfill", 1),),
    (30, 5): (("fulfil", "fulfill", 1),),
    (30, 10): (("fulfil", "fulfill", 1),),
    (30, 15): (("fulfil", "fulfill", 1),),
    (35, 20): (("thing- at", "thing at", 1),),
}
NUMBERS_GLOSS_FIXES = {"curated:leprosum": ("leprous (one)", "leprous person")}
NUMBERS_CURATED_CHALLONER = {
    (7, 13): (
        "And his offering was a silver dish weighing one hundred and thirty sicles, a silver bowl of seventy sicles "
        "according to the weight of the sanctuary, both full of flour tempered with oil for a sacrifice:"
    ),
}


def numbers_latin(path: Path) -> dict[tuple[int, int], str]:
    lat = parse_vulgate(path, "NUM")
    for cv, (wrong, right) in NUMBERS_LATIN_FIXES.items():
        assert lat[cv].count(wrong) == 1, (cv, lat[cv])
        lat[cv] = lat[cv].replace(wrong, right)
    return lat


def numbers_english(c: int, v: int, eng: dict[tuple[int, int], str]) -> tuple[str, str, list[dict]]:
    text, source, gaps = resolve_english("Num", c, v, eng, NUMBERS_DOUAY_REMAP, NUMBERS_CURATED_CHALLONER)
    return douay_fixed(c, v, text, NUMBERS_DOUAY_FIXES), source, gaps


def numbers_rows() -> list[dict]:
    rows = json.loads(NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))["rows"]
    assert len(rows) == NUMBERS_SCRIBA_ROWS, len(rows)
    patch = json.loads(NUMBERS_CAMPESTRIBUS_PATCH.read_text(encoding="utf-8"))
    removed = patch["removeTokenRefs"]["from"]
    if not any(row["glossKey"] in removed for row in rows):
        return rows
    for row in rows:
        refs = [ref for ref in row["tokenRefs"].split() if ref not in removed.get(row["glossKey"], ())]
        row["tokenRefs"] = " ".join(patch["reindex"].get(ref, ref) for ref in refs)
    rows = [row for row in rows if row["tokenRefs"]]
    added = patch["addTokenToExistingRow"]
    target = next(row for row in rows if row["glossKey"] == added["glossKey"])
    assert target["proposedPrimary"] == added["gloss"] and "campestribus" in target["surfaceForms"], target
    target["tokenRefs"] += " " + added["tokenRef"]
    assert len(rows) == NUMBERS_SCRIBA_ROWS - len(removed), len(rows)
    return rows


def own_book_id(key: str, gloss_ids: dict, scriba_keys: set[str], suffix: str) -> str:
    taken = gloss_ids.keys() | {f"curated:{k}" for k in CURATED_GLOSS_DEFS}
    own = key if key not in taken else f"{key}{suffix}"
    assert own not in taken and (own == key or own not in scriba_keys), own
    return own


JOSHUA_OWN_KEYS = {"curated:calcaverit", "curated:confugerit"}
JUDGES_OWN_KEYS = {
    "curated:jerusalem", "curated:ahiman", "curated:litterarum", "curated:quae_she", "curated:superius",
    "curated:inferius", "curated:illius_that", "curated:subvertere", "curated:eglon", "curated:jabin",
    "curated:se_itself", "curated:fugientibus", "curated:tu", "curated:abiezer", "curated:de_by",
    "curated:videbatur", "curated:regalium", "curated:interfectis", "curated:veteribus", "curated:pugnante",
    "curated:circuiens", "curated:sociis", "curated:abdon", "curated:parentes", "curated:frustra_pieces",
    "curated:junior", "curated:complesset", "curated:missi", "curated:dominus_lord_master", "curated:vertentes",
    "curated:simulantes", "curated:insidiae", "curated:bellatores", "curated:prostrati", "curated:consurgentes",
    "curated:datae", "curated:aedificantes",
}
RUTH_CLASH_KEYS = {
    "curated:obed", "curated:in_toward", "curated:quae_what", "curated:jacentem", "curated:melior",
    "curated:flere", "curated:ingressis", "curated:quod_which", "curated:vocabulum", "curated:majores",
    "curated:reliqueris",
}
OWN_BOOK_ENTRIES = {
    "curated:calcaverit_josh": ("will have trodden", "calco; fut. perf. 3 sg."),
    "curated:confugerit_josh": ("will have fled (for refuge)", "confugio; fut. perf. 3 sg."),
    "curated:reliqueris_rut": ("you will have left", "relinquo; fut. perf. 2 sg."),
}


def scriba_row_id(
    key: str, older: str | None, primary: str, note: str | None, gloss_ids: dict, scriba_keys: set[str], suffix: str
) -> str:
    for candidate in (older, key):
        known = gloss_ids.get(candidate) if candidate else None
        if (
            known
            and known["source"] not in VERSE_BOUND_SOURCES
            and not AMEND_ID.match(candidate)
            and known["primary"] == primary
            and note in (None, known.get("note"))
        ):
            return candidate
    taken = gloss_ids.keys() | {f"curated:{k}" for k in CURATED_GLOSS_DEFS}
    own = key if key not in taken else f"{key}{suffix}"
    n = 2
    while own in taken or (own != key and own in scriba_keys):
        own = f"{key}{suffix}_{n}"
        n += 1
    return own


def numbers_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int, int]:
    rows = numbers_rows()
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Numbers row status: {sorted(unknown)}")
    with NUMBERS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        if row["glossKey"] in NUMBERS_GLOSS_FIXES:
            wrong, right = NUMBERS_GLOSS_FIXES[row["glossKey"]]
            assert primary == wrong, (row["glossKey"], primary)
            primary = lepra_gloss(right)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_num")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = NUMBERS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else NUMBERS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids, len(rows)


def build_numbers(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = numbers_latin(VULGATE_NUMBERS)
    eng = parse_douay(DOUAY_NUMBERS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids, rows_applied = numbers_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = numbers_english(c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Num.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Num",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Num"],
            "scope": "Numbers (Clementine Vulgate)",
            "book": "Num",
            "title": "Numbers",
            "gaps": gaps,
        },
        "chapters": [{"book": "Num", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": NUMBERS_SCRIBA_ROWS,
        "scribaRowsApplied": rows_applied,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


JOSHUA_SCRIBA_FINAL = scriba_v0119.DATA / "joshua_scriba_final.json"
JOSHUA_SCRIBA_SHA256 = "207ffc25d82ea9995a62d6057757ea9d60e2d8913dde6c052cd4da716312fc42"
JOSHUA_SCRIBA_ROWS = 3427
JOSHUA_KEY_REUSE = scriba_v0119.DATA / "joshua_key_reuse_map.csv"
JOSHUA_SOURCE = "curated Biblical Latin (Joshua); reviewed"
JOSHUA_HEBREW_SOURCE = "curated Biblical Latin (Joshua); Hebrew check"


def joshua_rows() -> list[dict]:
    raw = JOSHUA_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == JOSHUA_SCRIBA_SHA256, JOSHUA_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == JOSHUA_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Joshua row status: {sorted(unknown)}")
    return rows


def joshua_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = joshua_rows()
    with JOSHUA_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        if row["glossKey"] in JOSHUA_OWN_KEYS:
            gid = own_book_id(row["glossKey"], gloss_ids, scriba_keys, "_josh")
        else:
            gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_josh")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = JOSHUA_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else JOSHUA_SOURCE
            if gid in OWN_BOOK_ENTRIES:
                primary, definition = OWN_BOOK_ENTRIES[gid]
                gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, "Future perfect."), "source": source}
            else:
                gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_joshua(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_JOSHUA, "JOS")
    eng = parse_douay(DOUAY_JOSHUA)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = joshua_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Josh", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Josh.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Josh",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Josh"],
            "scope": "Joshua (Clementine Vulgate)",
            "book": "Josh",
            "title": "Joshua",
            "gaps": gaps,
        },
        "chapters": [{"book": "Josh", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": JOSHUA_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


JUDGES_SCRIBA_FINAL = scriba_v0119.DATA / "judges_scriba_final.json"
JUDGES_SCRIBA_SHA256 = "be6c14c3579e8d6d64cdb1c0450c67af25c554b10888a2ee7a2562b0d16f18ef"
JUDGES_SCRIBA_ROWS = 3890
JUDGES_KEY_REUSE = scriba_v0119.DATA / "judges_key_reuse_map.csv"
JUDGES_SOURCE = "curated Biblical Latin (Judges); reviewed"
JUDGES_HEBREW_SOURCE = "curated Biblical Latin (Judges); Hebrew check"


def judges_rows() -> list[dict]:
    raw = JUDGES_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == JUDGES_SCRIBA_SHA256, JUDGES_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == JUDGES_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Judges row status: {sorted(unknown)}")
    return rows


def judges_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = judges_rows()
    with JUDGES_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        if row["glossKey"] in JUDGES_OWN_KEYS:
            gid = own_book_id(row["glossKey"], gloss_ids, scriba_keys, "_judg")
        else:
            gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_judg")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = JUDGES_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else JUDGES_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_judges(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_JUDGES, "JDG")
    eng = parse_douay(DOUAY_JUDGES)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = judges_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Judg", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Judg.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Judg",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Judg"],
            "scope": "Judges (Clementine Vulgate)",
            "book": "Judg",
            "title": "Judges",
            "gaps": gaps,
        },
        "chapters": [{"book": "Judg", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": JUDGES_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


RUTH_SCRIBA_FINAL = scriba_v0119.DATA / "ruth_scriba_final.json"
RUTH_SCRIBA_SHA256 = "1205dbd9b3ac48fc986e3a2bbe9f97579a35401743aa7eb7ffaef7066510d53f"
RUTH_SCRIBA_ROWS = 950
RUTH_KEY_REUSE = scriba_v0119.DATA / "ruth_key_reuse_map.csv"
RUTH_OWN_IDS = {"curated:marito_rut", "curated:manus_hand_rut", "curated:manus_hands_rut", "curated:viri_ofhusband_rut",
                "curated:ancillae_rut", "curated:familiae_rut", "curated:mulieris_women_rut"}
RUTH_SOURCE = "curated Biblical Latin (Ruth); reviewed"
RUTH_HEBREW_SOURCE = "curated Biblical Latin (Ruth); Hebrew check"


def ruth_rows() -> list[dict]:
    raw = RUTH_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == RUTH_SCRIBA_SHA256, RUTH_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == RUTH_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Ruth row status: {sorted(unknown)}")
    return rows


def ruth_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = ruth_rows()
    with RUTH_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        if row["glossKey"] in RUTH_CLASH_KEYS:
            gid = own_book_id(row["glossKey"], gloss_ids, scriba_keys, "_rut")
        else:
            gid = scriba_row_id(row["glossKey"], None if row["glossKey"] in RUTH_OWN_IDS else older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_rut")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = RUTH_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else RUTH_SOURCE
            if gid in OWN_BOOK_ENTRIES:
                primary, definition = OWN_BOOK_ENTRIES[gid]
                gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, "Future perfect."), "source": source}
            else:
                gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_ruth(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_RUTH, "RUT")
    eng = parse_douay(DOUAY_RUTH)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = ruth_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Ruth", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Ruth.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Ruth",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Ruth"],
            "scope": "Ruth (Clementine Vulgate)",
            "book": "Ruth",
            "title": "Ruth",
            "gaps": gaps,
        },
        "chapters": [{"book": "Ruth", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": RUTH_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


FIRST_KINGS_SCRIBA_FINAL = scriba_v0119.DATA / "1kings_scriba_final.json"
FIRST_KINGS_SCRIBA_SHA256 = "4312863dbdd640be94ab82c943192ad82960157a6206885e7457b7c3dde2f301"
FIRST_KINGS_SCRIBA_ROWS = 4444
FIRST_KINGS_KEY_REUSE = scriba_v0119.DATA / "1kings_key_reuse_map.csv"
FIRST_KINGS_SOURCE = "curated Biblical Latin (1 Kings); reviewed"
FIRST_KINGS_HEBREW_SOURCE = "curated Biblical Latin (1 Kings); Hebrew check"


def first_kings_rows() -> list[dict]:
    raw = FIRST_KINGS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == FIRST_KINGS_SCRIBA_SHA256, FIRST_KINGS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == FIRST_KINGS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown 1 Kings row status: {sorted(unknown)}")
    return rows


def first_kings_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = first_kings_rows()
    with FIRST_KINGS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_1sam")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = FIRST_KINGS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else FIRST_KINGS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_first_kings(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_FIRST_KINGS, "1SA")
    eng = parse_douay(DOUAY_FIRST_KINGS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = first_kings_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("1Sam", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"1Sam.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "1Sam",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["1Sam"],
            "scope": "1 Kings (Clementine Vulgate)",
            "book": "1Sam",
            "title": "1 Kings",
            "gaps": gaps,
        },
        "chapters": [{"book": "1Sam", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": FIRST_KINGS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


SECOND_KINGS_SCRIBA_FINAL = scriba_v0119.DATA / "2kings_scriba_final.json"
SECOND_KINGS_SCRIBA_SHA256 = "dbe1e290e1a50ad918ec86a3796c51130dac57ff64bfc91dd84bb23f191cca05"
SECOND_KINGS_SCRIBA_ROWS = 3704
SECOND_KINGS_KEY_REUSE = scriba_v0119.DATA / "2kings_key_reuse_map.csv"
SECOND_KINGS_IDS = {"curated:scriba_2sam": "curated:scribe_2sam"}
SECOND_KINGS_SOURCE = "curated Biblical Latin (2 Kings); reviewed"
SECOND_KINGS_HEBREW_SOURCE = "curated Biblical Latin (2 Kings); Hebrew check"


def second_kings_rows() -> list[dict]:
    raw = SECOND_KINGS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SECOND_KINGS_SCRIBA_SHA256, SECOND_KINGS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == SECOND_KINGS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown 2 Kings row status: {sorted(unknown)}")
    return rows


def second_kings_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = second_kings_rows()
    with SECOND_KINGS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        key = SECOND_KINGS_IDS.get(row["glossKey"], row["glossKey"])
        gid = scriba_row_id(key, older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_2sam")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = SECOND_KINGS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else SECOND_KINGS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_second_kings(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_SECOND_KINGS, "2SA")
    eng = parse_douay(DOUAY_SECOND_KINGS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = second_kings_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("2Sam", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"2Sam.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "2Sam",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("2Sam", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["2Sam"],
            "scope": "2 Kings (Clementine Vulgate)",
            "book": "2Sam",
            "title": "2 Kings",
            "gaps": gaps,
        },
        "chapters": [{"book": "2Sam", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": SECOND_KINGS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


DEUTERONOMY_SCRIBA_FINAL = scriba_v0119.DATA / "deuteronomy_scriba_final.json"
DEUTERONOMY_SCRIBA_SHA256 = "862731a840dee604bc2f0a05f6292ddf244378c52227961e50f1efb18bd4357a"
DEUTERONOMY_SCRIBA_ROWS = 4789
DEUTERONOMY_KEY_REUSE = scriba_v0119.DATA / "deuteronomy_key_reuse_map.csv"
DEUTERONOMY_SOURCE = "curated Biblical Latin (Deuteronomy); reviewed"
DEUTERONOMY_HEBREW_SOURCE = "curated Biblical Latin (Deuteronomy); Hebrew check"
DEUTERONOMY_GLOSS_FIXES = {"curated:possidendam": ("to possess (as a possession)", "to possess (to be possessed)")}


def deuteronomy_rows() -> list[dict]:
    raw = DEUTERONOMY_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DEUTERONOMY_SCRIBA_SHA256, DEUTERONOMY_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == DEUTERONOMY_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Deuteronomy row status: {sorted(unknown)}")
    return rows


def deuteronomy_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = deuteronomy_rows()
    with DEUTERONOMY_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        if row["glossKey"] in DEUTERONOMY_GLOSS_FIXES:
            wrong, right = DEUTERONOMY_GLOSS_FIXES[row["glossKey"]]
            assert primary == wrong, (row["glossKey"], primary)
            primary = right
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_deut")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = DEUTERONOMY_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else DEUTERONOMY_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_deuteronomy(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_DEUTERONOMY, "DEU")
    eng = parse_douay(DOUAY_DEUTERONOMY)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = deuteronomy_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Deut", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Deut.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Deut",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Deut"],
            "scope": "Deuteronomy (Clementine Vulgate)",
            "book": "Deut",
            "title": "Deuteronomy",
            "gaps": gaps,
        },
        "chapters": [{"book": "Deut", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": DEUTERONOMY_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


THIRD_KINGS_SCRIBA_FINAL = scriba_v0119.DATA / "3kings_scriba_final.json"
THIRD_KINGS_SCRIBA_SHA256 = "e57daf9bea2f505280a2d38ab4c830d23c2e6876c6e1b7a98647c1249c9a1bcb"
THIRD_KINGS_SCRIBA_ROWS = 4074
THIRD_KINGS_KEY_REUSE = scriba_v0119.DATA / "3kings_key_reuse_map.csv"
THIRD_KINGS_SOURCE = "curated Biblical Latin (3 Kings); reviewed"
THIRD_KINGS_HEBREW_SOURCE = "curated Biblical Latin (3 Kings); Hebrew check"


def third_kings_rows() -> list[dict]:
    raw = THIRD_KINGS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == THIRD_KINGS_SCRIBA_SHA256, THIRD_KINGS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == THIRD_KINGS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown 3 Kings row status: {sorted(unknown)}")
    return rows


def third_kings_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = third_kings_rows()
    with THIRD_KINGS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_3kgs")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = THIRD_KINGS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else THIRD_KINGS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_third_kings(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_THIRD_KINGS, "1KI")
    eng = parse_douay(DOUAY_THIRD_KINGS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = third_kings_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("1Kgs", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"1Kgs.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "1Kgs",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["1Kgs"],
            "scope": "3 Kings (Clementine Vulgate)",
            "book": "1Kgs",
            "title": "3 Kings",
            "gaps": gaps,
        },
        "chapters": [{"book": "1Kgs", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": THIRD_KINGS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


FOURTH_KINGS_SCRIBA_FINAL = scriba_v0119.DATA / "4kings_scriba_final.json"
FOURTH_KINGS_SCRIBA_SHA256 = "845445043e8fadcffd75b16faf6f8486eb961d5d75cc48ea5eff82ef87032336"
FOURTH_KINGS_SCRIBA_ROWS = 3706
FOURTH_KINGS_KEY_REUSE = scriba_v0119.DATA / "4kings_key_reuse_map.csv"
FOURTH_KINGS_SOURCE = "curated Biblical Latin (4 Kings); reviewed"
FOURTH_KINGS_HEBREW_SOURCE = "curated Biblical Latin (4 Kings); Hebrew check"


def fourth_kings_rows() -> list[dict]:
    raw = FOURTH_KINGS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == FOURTH_KINGS_SCRIBA_SHA256, FOURTH_KINGS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == FOURTH_KINGS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown 4 Kings row status: {sorted(unknown)}")
    return rows


def fourth_kings_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = fourth_kings_rows()
    with FOURTH_KINGS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_4kgs")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = FOURTH_KINGS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else FOURTH_KINGS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_fourth_kings(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_FOURTH_KINGS, "2KI")
    eng = parse_douay(DOUAY_FOURTH_KINGS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = fourth_kings_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("2Kgs", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"2Kgs.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "2Kgs",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["2Kgs"],
            "scope": "4 Kings (Clementine Vulgate)",
            "book": "2Kgs",
            "title": "4 Kings",
            "gaps": gaps,
        },
        "chapters": [{"book": "2Kgs", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": FOURTH_KINGS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes



FIRST_PAR_SCRIBA_FINAL = scriba_v0119.DATA / "1paralipomenon_scriba_final.json"
FIRST_PAR_SCRIBA_SHA256 = "93a3442fae0e8198a2100353dfa1abad1747ec9062575e051d10617c455997d4"
FIRST_PAR_SCRIBA_ROWS = 3892
FIRST_PAR_KEY_REUSE = scriba_v0119.DATA / "1paralipomenon_key_reuse_map.csv"
FIRST_PAR_SOURCE = "curated Biblical Latin (1 Paralipomenon); reviewed"
FIRST_PAR_HEBREW_SOURCE = "curated Biblical Latin (1 Paralipomenon); Hebrew check"


def first_par_rows() -> list[dict]:
    raw = FIRST_PAR_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == FIRST_PAR_SCRIBA_SHA256, FIRST_PAR_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == FIRST_PAR_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown 1 Paralipomenon row status: {sorted(unknown)}")
    return rows


def first_par_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = first_par_rows()
    with FIRST_PAR_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_1chr")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = FIRST_PAR_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else FIRST_PAR_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_first_par(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_FIRST_PAR, "1CH")
    eng = parse_douay(DOUAY_FIRST_PAR)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = first_par_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("1Chr", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"1Chr.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "1Chr",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["1Chr"],
            "scope": "1 Paralipomenon (Clementine Vulgate)",
            "book": "1Chr",
            "title": "1 Paralipomenon",
            "gaps": gaps,
        },
        "chapters": [{"book": "1Chr", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": FIRST_PAR_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


SECOND_PAR_SCRIBA_FINAL = scriba_v0119.DATA / "2paralipomenon_scriba_final.json"
SECOND_PAR_SCRIBA_SHA256 = "334536a82fcbe74814d31687a76d1cd1afade1dcabe3ab664a0fe4f6e913cb6f"
SECOND_PAR_SCRIBA_ROWS = 4531
SECOND_PAR_KEY_REUSE = scriba_v0119.DATA / "2paralipomenon_key_reuse_map.csv"
SECOND_PAR_SOURCE = "curated Biblical Latin (2 Paralipomenon); reviewed"
SECOND_PAR_HEBREW_SOURCE = "curated Biblical Latin (2 Paralipomenon); Hebrew check"


def second_par_rows() -> list[dict]:
    raw = SECOND_PAR_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SECOND_PAR_SCRIBA_SHA256, SECOND_PAR_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == SECOND_PAR_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown 2 Paralipomenon row status: {sorted(unknown)}")
    return rows


def second_par_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = second_par_rows()
    with SECOND_PAR_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_2chr")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = SECOND_PAR_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else SECOND_PAR_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_second_par(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_SECOND_PAR, "2CH")
    eng = parse_douay(DOUAY_SECOND_PAR)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = second_par_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("2Chr", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"2Chr.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "2Chr",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["2Chr"],
            "scope": "2 Paralipomenon (Clementine Vulgate)",
            "book": "2Chr",
            "title": "2 Paralipomenon",
            "gaps": gaps,
        },
        "chapters": [{"book": "2Chr", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": SECOND_PAR_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes



FIRST_ESDRAS_SCRIBA_FINAL = scriba_v0119.DATA / "1esdras_scriba_final.json"
FIRST_ESDRAS_SCRIBA_SHA256 = "dffd270641d3a755a35c9de92584cea72485b8fdccbc9edb8e36624e469bc116"
FIRST_ESDRAS_SCRIBA_ROWS = 1723
FIRST_ESDRAS_KEY_REUSE = scriba_v0119.DATA / "1esdras_key_reuse_map.csv"
FIRST_ESDRAS_SOURCE = "curated Biblical Latin (1 Esdras); reviewed"
FIRST_ESDRAS_HEBREW_SOURCE = "curated Biblical Latin (1 Esdras); Hebrew check"


def first_esdras_rows() -> list[dict]:
    raw = FIRST_ESDRAS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == FIRST_ESDRAS_SCRIBA_SHA256, FIRST_ESDRAS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == FIRST_ESDRAS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown 1 Esdras row status: {sorted(unknown)}")
    return rows


def first_esdras_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = first_esdras_rows()
    with FIRST_ESDRAS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_ezra")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = FIRST_ESDRAS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else FIRST_ESDRAS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_first_esdras(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_FIRST_ESDRAS, "EZR")
    eng = parse_douay(DOUAY_FIRST_ESDRAS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = first_esdras_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Ezra", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Ezra.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Ezra",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Ezra"],
            "scope": "1 Esdras (Clementine Vulgate)",
            "book": "Ezra",
            "title": "1 Esdras",
            "gaps": gaps,
        },
        "chapters": [{"book": "Ezra", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": FIRST_ESDRAS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes




SECOND_ESDRAS_SCRIBA_FINAL = scriba_v0119.DATA / "2esdras_scriba_final.json"
SECOND_ESDRAS_SCRIBA_SHA256 = "62c3a056671998527405841d982841b139527df94ac0d564b6c1b4b72880aa34"
SECOND_ESDRAS_SCRIBA_ROWS = 2364
SECOND_ESDRAS_KEY_REUSE = scriba_v0119.DATA / "2esdras_key_reuse_map.csv"
SECOND_ESDRAS_SOURCE = "curated Biblical Latin (2 Esdras); reviewed"
SECOND_ESDRAS_HEBREW_SOURCE = "curated Biblical Latin (2 Esdras); Hebrew check"


def second_esdras_rows() -> list[dict]:
    raw = SECOND_ESDRAS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SECOND_ESDRAS_SCRIBA_SHA256, SECOND_ESDRAS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == SECOND_ESDRAS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown 2 Esdras row status: {sorted(unknown)}")
    return rows


def second_esdras_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = second_esdras_rows()
    with SECOND_ESDRAS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_neh")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = SECOND_ESDRAS_HEBREW_SOURCE if row["hebrewCheck"] == "applied" else SECOND_ESDRAS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_second_esdras(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_SECOND_ESDRAS, "NEH")
    eng = parse_douay(DOUAY_SECOND_ESDRAS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = second_esdras_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Neh", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Neh.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Neh",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Neh"],
            "scope": "2 Esdras (Clementine Vulgate)",
            "book": "Neh",
            "title": "2 Esdras",
            "gaps": gaps,
        },
        "chapters": [{"book": "Neh", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": SECOND_ESDRAS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes





TOBIT_SCRIBA_FINAL = scriba_v0119.DATA / "tobit_scriba_final.json"
TOBIT_SCRIBA_SHA256 = "3e053dd7214d7cbb85c0fd48b557cb168f81ab2e0dacef645622f57adb9fe971"
TOBIT_SCRIBA_ROWS = 2100
TOBIT_KEY_REUSE = scriba_v0119.DATA / "tobit_key_reuse_map.csv"
TOBIT_SOURCE = "curated Biblical Latin (Tobias); reviewed"
TOBIT_GREEK_SOURCE = "curated Biblical Latin (Tobias); Greek check"


def tobit_rows() -> list[dict]:
    raw = TOBIT_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == TOBIT_SCRIBA_SHA256, TOBIT_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == TOBIT_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Tobias row status: {sorted(unknown)}")
    return rows


def tobit_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = tobit_rows()
    with TOBIT_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_tob")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = TOBIT_GREEK_SOURCE if row["greekCheck"] == "applied" else TOBIT_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_tobit(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_TOBIT, "TOB")
    eng = parse_douay(DOUAY_TOBIT)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = tobit_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Tob", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Tob.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Tob",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"},
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Tob"],
            "scope": "Tobias (Clementine Vulgate)",
            "book": "Tob",
            "title": "Tobias",
            "gaps": gaps,
        },
        "chapters": [{"book": "Tob", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": TOBIT_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes






JUDITH_SCRIBA_FINAL = scriba_v0119.DATA / "judith_scriba_final.json"
JUDITH_SCRIBA_SHA256 = "4c89230066e17cc6e143ef4cff3ab248a303db55d512a945428fa23614da5c79"
JUDITH_SCRIBA_ROWS = 2587
JUDITH_KEY_REUSE = scriba_v0119.DATA / "judith_key_reuse_map.csv"
JUDITH_SOURCE = "curated Biblical Latin (Judith); reviewed"
JUDITH_GREEK_SOURCE = "curated Biblical Latin (Judith); Greek check"


def judith_rows() -> list[dict]:
    raw = JUDITH_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == JUDITH_SCRIBA_SHA256, JUDITH_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == JUDITH_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Judith row status: {sorted(unknown)}")
    return rows


def judith_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = judith_rows()
    with JUDITH_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_jdt")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = JUDITH_GREEK_SOURCE if row["greekCheck"] == "applied" else JUDITH_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_judith(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_JUDITH, "JDT")
    eng = parse_douay(DOUAY_JUDITH)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = judith_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Jdt", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Jdt.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Jdt",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Jdt", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Jdt"],
            "scope": "Judith (Clementine Vulgate)",
            "book": "Jdt",
            "title": "Judith",
            "gaps": gaps,
        },
        "chapters": [{"book": "Jdt", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": JUDITH_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes







def pack_version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.removesuffix("-poc").split("."))



ESTHER_SCRIBA_FINAL = scriba_v0119.DATA / "esther_scriba_final.json"
ESTHER_SCRIBA_SHA256 = "f28de1a9907c6b1881dcb9d42c90b0d603a4f46829161b60a7c98fcb0d158fbe"
ESTHER_SCRIBA_ROWS = 2396
ESTHER_KEY_REUSE = scriba_v0119.DATA / "esther_key_reuse_map.csv"
ESTHER_SOURCE = "curated Biblical Latin (Esther); reviewed"
ESTHER_HEBREW_SOURCE = "curated Biblical Latin (Esther); Hebrew check"
ESTHER_GREEK_SOURCE = "curated Biblical Latin (Esther); Greek check"


def esther_rows() -> list[dict]:
    raw = ESTHER_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ESTHER_SCRIBA_SHA256, ESTHER_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == ESTHER_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Esther row status: {sorted(unknown)}")
    return rows


def esther_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = esther_rows()
    with ESTHER_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_esth")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            if row.get("hebrewCheck") == "applied":
                source = ESTHER_HEBREW_SOURCE
            elif row.get("greekCheck") == "applied":
                source = ESTHER_GREEK_SOURCE
            else:
                source = ESTHER_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_esther(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_ESTHER, "EST")
    eng = parse_douay(DOUAY_ESTHER)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = esther_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Esth", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Esth.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Esth",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Esth", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Esth"],
            "scope": "Esther (Clementine Vulgate)",
            "book": "Esth",
            "title": "Esther",
            "gaps": gaps,
        },
        "chapters": [{"book": "Esth", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": ESTHER_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes



JOB_SCRIBA_FINAL = scriba_v0119.DATA / "job_scriba_final.json"
JOB_SCRIBA_SHA256 = "3786e37aea966c5fb7e75136bbef035bda5ab942aeeff8168b47df880864721f"
JOB_SCRIBA_ROWS = 4215
JOB_KEY_REUSE = scriba_v0119.DATA / "job_key_reuse_map.csv"
JOB_SOURCE = "curated Biblical Latin (Job); reviewed"
JOB_HEBREW_SOURCE = "curated Biblical Latin (Job); Hebrew check"


def job_rows() -> list[dict]:
    raw = JOB_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == JOB_SCRIBA_SHA256, JOB_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == JOB_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Job row status: {sorted(unknown)}")
    return rows


def job_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = job_rows()
    with JOB_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_job")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = JOB_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else JOB_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            assert (verse, int(index)) not in by_token, ref
            by_token[(verse, int(index))] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_job(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_JOB, "JOB")
    eng = parse_douay(DOUAY_JOB)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = job_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Job", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Job.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Job",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Job", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Job"],
            "scope": "Job (Clementine Vulgate)",
            "book": "Job",
            "title": "Job",
            "gaps": gaps,
        },
        "chapters": [{"book": "Job", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": JOB_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


PSALMS_SCRIBA_FINAL = scriba_v0119.DATA / "psalms_scriba_final.json"
PSALMS_SCRIBA_SHA256 = "27c0ec81959ccd33e3e3b1e0a5ecfc33bc7e521295c45d6cf8348b8257673d2b"
PSALMS_SCRIBA_ROWS = 5813
PSALMS_KEY_REUSE = scriba_v0119.DATA / "psalms_key_reuse_map.csv"
PSALMS_SOURCE = "curated Biblical Latin (Psalms); reviewed"
PSALMS_HEBREW_SOURCE = "curated Biblical Latin (Psalms); Hebrew check"


def psalms_rows() -> list[dict]:
    raw = PSALMS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PSALMS_SCRIBA_SHA256, PSALMS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == PSALMS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Psalms row status: {sorted(unknown)}")
    return rows


def psalms_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = psalms_rows()
    with PSALMS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_ps")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = PSALMS_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else PSALMS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
        notes[gid] = note
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Psalms token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_psalms(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_PSALMS, "PSA")
    eng = parse_douay(DOUAY_PSALMS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = psalms_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Ps", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Ps.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Ps",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Ps", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Ps"],
            "scope": "Psalms (Clementine Vulgate)",
            "book": "Ps",
            "title": "Psalms",
            "gaps": gaps,
        },
        "chapters": [{"book": "Ps", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": PSALMS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


PROVERBS_SCRIBA_FINAL = scriba_v0119.DATA / "proverbs_scriba_final.json"
PROVERBS_SCRIBA_SHA256 = "09c53eec28d3581170fdb5a10ab1fac7d887330b81740cbb5409a15cc9d72dba"
PROVERBS_SCRIBA_ROWS = 3471
PROVERBS_KEY_REUSE = scriba_v0119.DATA / "proverbs_key_reuse_map.csv"
PROVERBS_SOURCE = "curated Biblical Latin (Proverbs); reviewed"
PROVERBS_HEBREW_SOURCE = "curated Biblical Latin (Proverbs); Hebrew check"


def proverbs_rows() -> list[dict]:
    raw = PROVERBS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PROVERBS_SCRIBA_SHA256, PROVERBS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == PROVERBS_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Proverbs row status: {sorted(unknown)}")
    return rows


def proverbs_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = proverbs_rows()
    with PROVERBS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_prov")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = PROVERBS_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else PROVERBS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
        notes[gid] = note
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Proverbs token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_proverbs(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_PROVERBS, "PRO")
    eng = parse_douay(DOUAY_PROVERBS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = proverbs_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Prov", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Prov.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Prov",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Prov", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Prov"],
            "scope": "Proverbs (Clementine Vulgate)",
            "book": "Prov",
            "title": "Proverbs",
            "gaps": gaps,
        },
        "chapters": [{"book": "Prov", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": PROVERBS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


ECCLESIASTES_SCRIBA_FINAL = scriba_v0119.DATA / "ecclesiastes_scriba_final.json"
ECCLESIASTES_SCRIBA_SHA256 = "7b822be48403624ea96a40f718db228d480c1cb3ea0a26e73459ebf34497b8cc"
ECCLESIASTES_SCRIBA_ROWS = 1519
ECCLESIASTES_KEY_REUSE = scriba_v0119.DATA / "ecclesiastes_key_reuse_map.csv"
ECCLESIASTES_SOURCE = "curated Biblical Latin (Ecclesiastes); reviewed"
ECCLESIASTES_HEBREW_SOURCE = "curated Biblical Latin (Ecclesiastes); Hebrew check"


def ecclesiastes_rows() -> list[dict]:
    raw = ECCLESIASTES_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ECCLESIASTES_SCRIBA_SHA256, ECCLESIASTES_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == ECCLESIASTES_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Ecclesiastes row status: {sorted(unknown)}")
    return rows


def ecclesiastes_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = ecclesiastes_rows()
    with ECCLESIASTES_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_eccl")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = ECCLESIASTES_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else ECCLESIASTES_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
        notes[gid] = note
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Ecclesiastes token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_ecclesiastes(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_ECCLESIASTES, "ECC")
    eng = parse_douay(DOUAY_ECCLESIASTES)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = ecclesiastes_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Eccl", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Eccl.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Eccl",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Eccl", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Eccl"],
            "scope": "Ecclesiastes (Clementine Vulgate)",
            "book": "Eccl",
            "title": "Ecclesiastes",
            "gaps": gaps,
        },
        "chapters": [{"book": "Eccl", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": ECCLESIASTES_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


CANTICLE_SCRIBA_FINAL = scriba_v0119.DATA / "canticle_scriba_final.json"
CANTICLE_SCRIBA_SHA256 = "f8f82ce1aec3b05b683e636e356e9cfeaf451f15009b00aa59e0bc91594f41ef"
CANTICLE_SCRIBA_ROWS = 845
CANTICLE_KEY_REUSE = scriba_v0119.DATA / "canticle_key_reuse_map.csv"
CANTICLE_SOURCE = "curated Biblical Latin (Canticle of Canticles); reviewed"
CANTICLE_HEBREW_SOURCE = "curated Biblical Latin (Canticle of Canticles); Hebrew check"


def canticle_rows() -> list[dict]:
    raw = CANTICLE_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CANTICLE_SCRIBA_SHA256, CANTICLE_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == CANTICLE_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Canticle of Canticles row status: {sorted(unknown)}")
    return rows


def canticle_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = canticle_rows()
    with CANTICLE_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_song")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = CANTICLE_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else CANTICLE_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
        notes[gid] = note
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Canticle of Canticles token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_canticle(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_CANTICLE, "SNG")
    eng = parse_douay(DOUAY_CANTICLE)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = canticle_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Song", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Song.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Song",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Song", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Song"],
            "scope": "Canticle of Canticles (Clementine Vulgate)",
            "book": "Song",
            "title": "Canticle of Canticles",
            "gaps": gaps,
        },
        "chapters": [{"book": "Song", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": CANTICLE_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes




WISDOM_SCRIBA_FINAL = scriba_v0119.DATA / "wisdom_scriba_final.json"
WISDOM_SCRIBA_SHA256 = "5c64a411a8ec533fe37ffbb80d5bf97b851f25720d31d377959a1e7ec802f223"
WISDOM_SCRIBA_ROWS = 2916
WISDOM_KEY_REUSE = scriba_v0119.DATA / "wisdom_key_reuse_map.csv"
WISDOM_SOURCE = "curated Biblical Latin (Wisdom); reviewed"
WISDOM_GREEK_SOURCE = "curated Biblical Latin (Wisdom); Greek check"


def wisdom_rows() -> list[dict]:
    raw = WISDOM_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == WISDOM_SCRIBA_SHA256, WISDOM_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == WISDOM_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Wisdom row status: {sorted(unknown)}")
    return rows


def wisdom_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = wisdom_rows()
    with WISDOM_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_wis")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = WISDOM_GREEK_SOURCE if row.get("greekCheck") == "applied" else WISDOM_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Wisdom token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_wisdom(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_WISDOM, "WIS")
    eng = parse_douay(DOUAY_WISDOM)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = wisdom_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Wis", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Wis.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Wis",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Wis", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Wis"],
            "scope": "Wisdom (Clementine Vulgate)",
            "book": "Wis",
            "title": "Wisdom",
            "gaps": gaps,
        },
        "chapters": [{"book": "Wis", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": WISDOM_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


SIRACH_SCRIBA_FINAL = scriba_v0119.DATA / "sirach_scriba_final.json"
SIRACH_SCRIBA_SHA256 = "cd3c89e6e42cd1bd9c51fa9f3ea3826b5d398edf8c483cebc417e2fc483e5b73"
SIRACH_SCRIBA_ROWS = 5992
SIRACH_KEY_REUSE = scriba_v0119.DATA / "sirach_key_reuse_map.csv"
SIRACH_SOURCE = "curated Biblical Latin (Ecclesiasticus); reviewed"
SIRACH_GREEK_SOURCE = "curated Biblical Latin (Ecclesiasticus); Greek check"


def sirach_rows() -> list[dict]:
    raw = SIRACH_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SIRACH_SCRIBA_SHA256, SIRACH_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == SIRACH_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Sirach row status: {sorted(unknown)}")
    return rows


def sirach_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = sirach_rows()
    with SIRACH_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_sir")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = SIRACH_GREEK_SOURCE if row.get("greekCheck") == "applied" else SIRACH_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Sirach token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_sirach(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_SIRACH, "SIR")
    eng = load_drbo_sirach()
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = sirach_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        if (c, v) in DOUAY_JOINED.get("Sir", {}):
            eng_text, eng_source, gap_bits = douay_english("Sir", c, v, eng)
            gaps.extend(gap_bits)
        else:
            src = SIRACH_DOUAY_SOURCE.get((c, v), (c, v))
            eng_text = eng[src]
            eng_source = "Douay-Rheims Challoner (drbo.org)" if src == (c, v) else f"Douay-Rheims Challoner (drbo.org Sir.{src[0]}.{src[1]})"
        vid = f"Sir.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Sir",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Sir", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Sir"],
            "scope": "Ecclesiasticus (Clementine Vulgate)",
            "book": "Sir",
            "title": "Ecclesiasticus",
            "gaps": gaps,
        },
        "chapters": [{"book": "Sir", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": SIRACH_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


ISAIAH_SCRIBA_FINAL = scriba_v0119.DATA / "isaiah_scriba_final.json"
ISAIAH_SCRIBA_SHA256 = "4d5a822b9e3a499f1f5af09baca3a3a230e8dd6899b398bd0ad0c674ec821712"
ISAIAH_SCRIBA_ROWS = 6278
ISAIAH_KEY_REUSE = scriba_v0119.DATA / "isaiah_key_reuse_map.csv"
ISAIAH_SOURCE = "curated Biblical Latin (Isaias); reviewed"
ISAIAH_HEBREW_SOURCE = "curated Biblical Latin (Isaias); Hebrew check"


def isaiah_rows() -> list[dict]:
    raw = ISAIAH_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ISAIAH_SCRIBA_SHA256, ISAIAH_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == ISAIAH_SCRIBA_ROWS, len(rows)
    unknown = {r["status"] for r in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Isaias row status: {sorted(unknown)}")
    return rows


def isaiah_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = isaiah_rows()
    with ISAIAH_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_isa")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = ISAIAH_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else ISAIAH_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Isaias token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_isaiah(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_ISAIAH, "ISA")
    eng = parse_douay(DOUAY_ISAIAH)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = isaiah_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Isa", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Isa.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Isa",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Isa", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Isa"],
            "scope": "Isaias (Clementine Vulgate)",
            "book": "Isa",
            "title": "Isaias",
            "division": "Prophetic books",
            "gaps": gaps,
        },
        "chapters": [{"book": "Isa", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": ISAIAH_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


JEREMIAH_SCRIBA_FINAL = scriba_v0119.DATA / "jeremiah_scriba_final.json"
JEREMIAH_SCRIBA_SHA256 = "a5763939346239c561bbe37c77b01c40b753538f422faf4f68dda5795fd33f42"
JEREMIAH_SCRIBA_ROWS = 5529
JEREMIAH_KEY_REUSE = scriba_v0119.DATA / "jeremiah_key_reuse_map.csv"
JEREMIAH_SOURCE = "curated Biblical Latin (Jeremias); reviewed"
JEREMIAH_HEBREW_SOURCE = "curated Biblical Latin (Jeremias); Hebrew check"


def jeremiah_rows() -> list[dict]:
    raw = JEREMIAH_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == JEREMIAH_SCRIBA_SHA256, JEREMIAH_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == JEREMIAH_SCRIBA_ROWS, len(rows)
    unknown = {r["status"] for r in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Jeremias row status: {sorted(unknown)}")
    return rows


def jeremiah_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = jeremiah_rows()
    with JEREMIAH_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_jer")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = JEREMIAH_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else JEREMIAH_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Jeremias token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_jeremiah(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_JEREMIAH, "JER")
    eng = parse_douay(DOUAY_JEREMIAH)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = jeremiah_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Jer", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Jer.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Jer",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Jer", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Jer"],
            "scope": "Jeremias (Clementine Vulgate)",
            "book": "Jer",
            "title": "Jeremias",
            "division": "Prophetic books",
            "gaps": gaps,
        },
        "chapters": [{"book": "Jer", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": JEREMIAH_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


LAMENTATIONS_SCRIBA_FINAL = scriba_v0119.DATA / "lamentations_scriba_final.json"
LAMENTATIONS_SCRIBA_SHA256 = "fa99908eb90c6c522dc2d82d160857ac4312942919f2b09a09afc1f923f8c503"
LAMENTATIONS_SCRIBA_ROWS = 1100
LAMENTATIONS_KEY_REUSE = scriba_v0119.DATA / "lamentations_key_reuse_map.csv"
LAMENTATIONS_SOURCE = "curated Biblical Latin (Lamentations); reviewed"
LAMENTATIONS_HEBREW_SOURCE = "curated Biblical Latin (Lamentations); Hebrew check"


def lamentations_rows() -> list[dict]:
    raw = LAMENTATIONS_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == LAMENTATIONS_SCRIBA_SHA256, LAMENTATIONS_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == LAMENTATIONS_SCRIBA_ROWS, len(rows)
    unknown = {r["status"] for r in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Lamentations row status: {sorted(unknown)}")
    return rows


def lamentations_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = lamentations_rows()
    with LAMENTATIONS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_lam")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = LAMENTATIONS_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else LAMENTATIONS_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Lamentations token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_lamentations(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_LAMENTATIONS, "LAM")
    eng = parse_douay(DOUAY_LAMENTATIONS)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = lamentations_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Lam", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Lam.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Lam",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Lam", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Lam"],
            "scope": "Lamentations (Clementine Vulgate)",
            "book": "Lam",
            "title": "Lamentations",
            "division": "Prophetic books",
            "gaps": gaps,
        },
        "chapters": [{"book": "Lam", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": LAMENTATIONS_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


BARUCH_SCRIBA_FINAL = scriba_v0119.DATA / "baruch_scriba_final.json"
BARUCH_SCRIBA_SHA256 = "2f97f3cb44c5e8df1529190521d0bd20dbeac0405a3ed9d8e599a5682284a0ad"
BARUCH_SCRIBA_ROWS = 1399
BARUCH_KEY_REUSE = scriba_v0119.DATA / "baruch_key_reuse_map.csv"
BARUCH_SOURCE = "curated Biblical Latin (Baruch); reviewed"
BARUCH_GREEK_SOURCE = "curated Biblical Latin (Baruch); Greek check"


def baruch_rows() -> list[dict]:
    raw = BARUCH_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == BARUCH_SCRIBA_SHA256, BARUCH_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == BARUCH_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Baruch row status: {sorted(unknown)}")
    return rows


def baruch_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = baruch_rows()
    with BARUCH_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_bar")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = BARUCH_GREEK_SOURCE if row.get("greekCheck") == "applied" else BARUCH_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Baruch token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_baruch(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_BARUCH, "BAR")
    eng = parse_douay(DOUAY_BARUCH)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = baruch_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Bar", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Bar.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Bar",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Bar", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Bar"],
            "scope": "Baruch (Clementine Vulgate)",
            "book": "Bar",
            "title": "Baruch",
            "division": "Prophetic books",
            "gaps": gaps,
        },
        "chapters": [{"book": "Bar", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": BARUCH_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


EZEKIEL_SCRIBA_FINAL = scriba_v0119.DATA / "ezekiel_scriba_final.json"
EZEKIEL_SCRIBA_SHA256 = "36c89b07012ab5b5b34b6b195bb83ce5482dabb9639c4982bc98e92e7442d557"
EZEKIEL_SCRIBA_ROWS = 5043
EZEKIEL_KEY_REUSE = scriba_v0119.DATA / "ezekiel_key_reuse_map.csv"
EZEKIEL_SOURCE = "curated Biblical Latin (Ezechiel); reviewed"
EZEKIEL_HEBREW_SOURCE = "curated Biblical Latin (Ezechiel); Hebrew check"


def ezekiel_rows() -> list[dict]:
    raw = EZEKIEL_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EZEKIEL_SCRIBA_SHA256, EZEKIEL_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == EZEKIEL_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Ezechiel row status: {sorted(unknown)}")
    return rows


def ezekiel_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = ezekiel_rows()
    with EZEKIEL_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_ezek")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = EZEKIEL_HEBREW_SOURCE if row.get("hebrewCheck") == "applied" else EZEKIEL_SOURCE
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Ezechiel token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_ezekiel(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_EZEKIEL, "EZK")
    eng = parse_douay(DOUAY_EZEKIEL)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = ezekiel_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Ezek", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Ezek.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Ezek",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Ezek", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Ezek"],
            "scope": "Ezechiel (Clementine Vulgate)",
            "book": "Ezek",
            "title": "Ezechiel",
            "division": "Prophetic books",
            "gaps": gaps,
        },
        "chapters": [{"book": "Ezek", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctForms": len({w["lemmaId"] for w in words_out}),
        "scribaRows": EZEKIEL_SCRIBA_ROWS,
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "newGlossEntries": len(gloss_ids) - entries_before,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
    }
    return pack, stats, notes


DANIEL_SCRIBA_FINAL = Path(__file__).resolve().parent / "data" / "daniel_scriba_final.json"
DANIEL_KEY_REUSE = Path(__file__).resolve().parent / "data" / "daniel_key_reuse_map.csv"
DANIEL_SCRIBA_SHA256 = "3e23de9dde2778a98670ce5c53bf40f3e3e23a3dd4e23c526921ea379839ff18"
DANIEL_SCRIBA_ROWS = 3032
DANIEL_SOURCE = "curated Biblical Latin (Daniel); reviewed"
DANIEL_HEBREW_SOURCE = "curated Biblical Latin (Daniel); Hebrew check"
DANIEL_ARAMAIC_SOURCE = "curated Biblical Latin (Daniel); Aramaic check"
DANIEL_GREEK_SOURCE = "curated Biblical Latin (Daniel); Greek check"


def daniel_rows() -> list[dict]:
    raw = DANIEL_SCRIBA_FINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DANIEL_SCRIBA_SHA256, DANIEL_SCRIBA_FINAL
    rows = json.loads(raw)["rows"]
    assert len(rows) == DANIEL_SCRIBA_ROWS, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown Daniel row status: {sorted(unknown)}")
    return rows


def daniel_scriba_glosses(gloss_ids: dict) -> tuple[dict[tuple[str, int], tuple[str, dict]], dict[str, str], int]:
    rows = daniel_rows()
    with DANIEL_KEY_REUSE.open(encoding="utf-8", newline="") as f:
        older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
    scriba_keys = {r["glossKey"] for r in rows}
    earlier_ids = set(gloss_ids)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    on_earlier_ids = 0
    src_map = {
        "hebrew_applied": DANIEL_HEBREW_SOURCE,
        "aramaic_applied": DANIEL_ARAMAIC_SOURCE,
        "greek_applied": DANIEL_GREEK_SOURCE,
    }
    for row in rows:
        primary, note = scriba_row_text(row)
        gid = scriba_row_id(row["glossKey"], older.get(row["glossKey"]), primary, note, gloss_ids, scriba_keys, "_dan")
        on_earlier_ids += gid in earlier_ids
        if gid not in gloss_ids:
            definition = "; ".join(part for part in (row["lemma"], row["parse"]) if part) or None
            source = src_map.get(row.get("sourceCheck", ""), DANIEL_SOURCE)
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, primary, definition, note or scriba_v0119.NOTE), "source": source}
            notes[gid] = gloss_ids[gid]["note"]
        for tok_ref in row["tokenRefs"].split():
            vref, idx = tok_ref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate Daniel token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def build_daniel(gloss_ids: dict, meta: dict) -> tuple[dict, dict, dict[str, str]]:
    lat = parse_vulgate(VULGATE_DANIEL, "DAN")
    eng = parse_douay(DOUAY_DANIEL)
    entries_before = len(gloss_ids)
    scriba, notes, on_earlier_ids = daniel_scriba_glosses(gloss_ids)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    gaps: list[dict] = []
    phonetic_pending = 0
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english("Dan", c, v, eng)
        gaps.extend(gap_bits)
        vid = f"Dan.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = scriba.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": "Dan",
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined("Dan", c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not scriba, sorted(scriba)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS["Dan"],
            "scope": "Daniel (Clementine Vulgate)",
            "book": "Dan",
            "title": "Daniel",
            "division": "Prophetic books",
            "gaps": gaps,
        },
        "chapters": [{"book": "Dan", "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctWords": len({w["la"].lower() for w in words_out}),
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": sum(w["glossId"].startswith("curated:") for w in words_out),
        "whitakerTokens": sum(w["glossId"].startswith("w:") for w in words_out),
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "newGlossEntries": len(gloss_ids) - entries_before,
    }
    return pack, stats, notes



MINOR_PROPHET_ROWS = {
    "Osee": ("hosea_scriba_final.json", "9875ccfa05cdec288ea4d9c74207bd0fb5148d6a5c92e1f8926905f92e293fb0", 1358),
    "Joel": ("joel_scriba_final.json", "fcfb6bb40117c4e6fb85a8fe5e48af99be4482fad730d5a6be7a0717b56d23a6", 636),
    "Amos": ("amos_scriba_final.json", "d3eeb580a4b6b899ce97a47f1f0af3d6045dd2d3ab1d008186165347c15b53a3", 1094),
    "Abdias": ("obadiah_scriba_final.json", "02e7e27f16719e6ddfc7577779a96966d8badeef8eeec5d7317beee19f0fd4a8", 240),
    "Jonas": ("jonah_scriba_final.json", "6bb30acc4b1a1903ebb4adf99a32d35bdfc1d2a6a44225ce68521cb9c361dad7", 425),
    "Micheas": ("micah_scriba_final.json", "5d0e0c362eda3ad2a2868987b04ae21e944298d9ee3ecb3959abe39de8741632", 962),
    "Nahum": ("nahum_scriba_final.json", "e73310d4fdf50304839532f81aa41aa3d922aaf6af27ee36f2b2561c0400199c", 496),
    "Habacuc": ("habakkuk_scriba_final.json", "f331d6badd415323b76e883514d9fe6ca0571d0e4753b26dbfea54a939c827ef", 571),
    "Sophonias": ("zephaniah_scriba_final.json", "cdbc580b7298ed889f38b8b39878d5baac3e9b263dbe948407c28932b7869ccb", 535),
    "Aggeus": ("haggai_scriba_final.json", "49df193c184f1ebdb2336b66bf629705aca5b72a9dfc86deb8be6722d496a315", 349),
    "Zacharias": ("zechariah_scriba_final.json", "0875f261b2e7e57b9d0252c85b779117275f24ec0d1223fbe331e5b75eac431e", 1393),
    "Malachias": ("malachi_scriba_final.json", "4e29c78a8c47ee13a100840c502a91a6fe76bf5d5772a61dbc2715e0eac8f801", 566),
}


def minor_prophet_scriba_glosses(rows: list[dict], gloss_ids: dict, *, title: str) -> tuple[dict, dict, int]:
    source_reviewed = f"curated Biblical Latin ({title}); reviewed"
    source_hebrew = f"curated Biblical Latin ({title}); Hebrew check"
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    guard_probe = not gloss_ids
    on_earlier_ids = 0
    for row in rows:
        scriba_row_text(row)
        gid = row["glossKey"]
        if row["oldKey"]:
            assert gid in gloss_ids or guard_probe, f"missing earlier gloss {gid} for {title}"
            on_earlier_ids += 1
        else:
            assert gid not in gloss_ids, f"duplicate {title} gloss {gid}"
            definition = "; ".join(p for p in (row["lemma"], row["parse"]) if p) or None
            primary, checked_note = scriba_row_text(row)
            assert primary == row["proposedPrimary"], (title, gid)
            note = checked_note or scriba_v0119.NOTE
            src = source_hebrew if row.get("sourceCheck") else source_reviewed
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, row["proposedPrimary"], definition, note), "source": src}
            notes[gid] = note
        for tref in row["tokenRefs"].split():
            vref, idx = tref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate {title} token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def minor_prophet_rows(path: Path, title: str) -> list[dict]:
    raw = path.read_bytes()
    _, sha, count = MINOR_PROPHET_ROWS[title]
    assert hashlib.sha256(raw).hexdigest() == sha, path
    rows = json.loads(raw)["rows"]
    assert len(rows) == count, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown {title} row status: {sorted(unknown)}")
    return rows


def hosea_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "hosea_scriba_final.json", "Osee")


def hosea_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(hosea_rows(), gloss_ids, title="Osee")


def joel_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "joel_scriba_final.json", "Joel")


def joel_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(joel_rows(), gloss_ids, title="Joel")


def amos_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "amos_scriba_final.json", "Amos")


def amos_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(amos_rows(), gloss_ids, title="Amos")


def obadiah_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "obadiah_scriba_final.json", "Abdias")


def obadiah_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(obadiah_rows(), gloss_ids, title="Abdias")


def jonah_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "jonah_scriba_final.json", "Jonas")


def jonah_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(jonah_rows(), gloss_ids, title="Jonas")


def micah_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "micah_scriba_final.json", "Micheas")


def micah_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(micah_rows(), gloss_ids, title="Micheas")


def nahum_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "nahum_scriba_final.json", "Nahum")


def nahum_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(nahum_rows(), gloss_ids, title="Nahum")


def habakkuk_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "habakkuk_scriba_final.json", "Habacuc")


def habakkuk_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(habakkuk_rows(), gloss_ids, title="Habacuc")


def zephaniah_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "zephaniah_scriba_final.json", "Sophonias")


def zephaniah_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(zephaniah_rows(), gloss_ids, title="Sophonias")


def haggai_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "haggai_scriba_final.json", "Aggeus")


def haggai_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(haggai_rows(), gloss_ids, title="Aggeus")


def zechariah_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "zechariah_scriba_final.json", "Zacharias")


def zechariah_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(zechariah_rows(), gloss_ids, title="Zacharias")


def malachi_rows() -> list[dict]:
    return minor_prophet_rows(Path(__file__).resolve().parent / "data" / "malachi_scriba_final.json", "Malachias")


def malachi_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return minor_prophet_scriba_glosses(malachi_rows(), gloss_ids, title="Malachias")


def _build_minor_prophet(
    gloss_ids: dict[str, dict],
    meta: dict,
    *,
    osis: str,
    title: str,
    usfx_id: str,
    vulgate_path: Path,
    douay_path: Path,
    scriba_path: Path,
) -> tuple[dict, dict, dict[str, str]]:
    source_reviewed = f"curated Biblical Latin ({title}); reviewed"
    source_hebrew = f"curated Biblical Latin ({title}); Hebrew check"
    rows = globals()[f"{scriba_path.name.removesuffix('_scriba_final.json')}_rows"]()
    for row in rows:
        scriba_row_text(row)
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    guard_probe = not gloss_ids
    entries_before = len(gloss_ids)
    on_earlier_ids = 0
    for row in rows:
        gid = row["glossKey"]
        if row["oldKey"]:
            assert gid in gloss_ids or guard_probe, f"missing earlier gloss {gid} for {title}"
            on_earlier_ids += 1
        else:
            assert gid not in gloss_ids, f"duplicate {title} gloss {gid}"
            definition = "; ".join(p for p in (row["lemma"], row["parse"]) if p) or None
            primary, checked_note = scriba_row_text(row)
            assert primary == row["proposedPrimary"], (title, gid)
            note = checked_note or scriba_v0119.NOTE
            src = source_hebrew if row.get("sourceCheck") else source_reviewed
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, row["proposedPrimary"], definition, note), "source": src}
            notes[gid] = note
        for tref in row["tokenRefs"].split():
            vref, idx = tref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate {title} token {key}"
            by_token[key] = (gid, row)

    lat = parse_vulgate(vulgate_path, usfx_id)
    eng = parse_douay(douay_path)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    phonetic_pending = 0
    gaps: list[dict] = []
    seen_gaps: set[str] = set()
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english(osis, c, v, eng)
        for g in gap_bits:
            gk = g.get("vulgate", "") + "|" + g.get("resolution", "")
            if gk not in seen_gaps:
                seen_gaps.add(gk)
                gaps.append(g)
        vid = f"{osis}.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = by_token.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": osis,
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined(osis, c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not by_token, sorted(by_token)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    curated_tokens = sum(1 for w in words_out if not str(w["glossId"]).startswith("w:"))
    whitaker_tokens = len(words_out) - curated_tokens
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS[osis],
            "scope": f"{title} (Clementine Vulgate)",
            "book": osis,
            "title": title,
            "division": "Prophetic books",
            "gaps": gaps,
        },
        "chapters": [{"book": osis, "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctWords": len({w["la"].lower() for w in words_out}),
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": curated_tokens,
        "whitakerTokens": whitaker_tokens,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "newGlossEntries": len(gloss_ids) - entries_before,
    }
    return pack, stats, notes


def build_hosea(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Hos", title="Osee", usfx_id="HOS", vulgate_path=VULGATE_HOSEA, douay_path=DOUAY_HOSEA, scriba_path=(Path(__file__).resolve().parent / "data") / "hosea_scriba_final.json")


def build_joel(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Joel", title="Joel", usfx_id="JOL", vulgate_path=VULGATE_JOEL, douay_path=DOUAY_JOEL, scriba_path=(Path(__file__).resolve().parent / "data") / "joel_scriba_final.json")


def build_amos(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Amos", title="Amos", usfx_id="AMO", vulgate_path=VULGATE_AMOS, douay_path=DOUAY_AMOS, scriba_path=(Path(__file__).resolve().parent / "data") / "amos_scriba_final.json")


def build_obadiah(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Obad", title="Abdias", usfx_id="OBA", vulgate_path=VULGATE_OBADIAH, douay_path=DOUAY_OBADIAH, scriba_path=(Path(__file__).resolve().parent / "data") / "obadiah_scriba_final.json")


def build_jonah(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Jonah", title="Jonas", usfx_id="JON", vulgate_path=VULGATE_JONAH, douay_path=DOUAY_JONAH, scriba_path=(Path(__file__).resolve().parent / "data") / "jonah_scriba_final.json")


def build_micah(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Mic", title="Micheas", usfx_id="MIC", vulgate_path=VULGATE_MICAH, douay_path=DOUAY_MICAH, scriba_path=(Path(__file__).resolve().parent / "data") / "micah_scriba_final.json")


def build_nahum(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Nah", title="Nahum", usfx_id="NAM", vulgate_path=VULGATE_NAHUM, douay_path=DOUAY_NAHUM, scriba_path=(Path(__file__).resolve().parent / "data") / "nahum_scriba_final.json")


def build_habakkuk(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Hab", title="Habacuc", usfx_id="HAB", vulgate_path=VULGATE_HABAKKUK, douay_path=DOUAY_HABAKKUK, scriba_path=(Path(__file__).resolve().parent / "data") / "habakkuk_scriba_final.json")


def build_zephaniah(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Zeph", title="Sophonias", usfx_id="ZEP", vulgate_path=VULGATE_ZEPHANIAH, douay_path=DOUAY_ZEPHANIAH, scriba_path=(Path(__file__).resolve().parent / "data") / "zephaniah_scriba_final.json")


def build_haggai(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Hag", title="Aggeus", usfx_id="HAG", vulgate_path=VULGATE_HAGGAI, douay_path=DOUAY_HAGGAI, scriba_path=(Path(__file__).resolve().parent / "data") / "haggai_scriba_final.json")


def build_zechariah(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Zech", title="Zacharias", usfx_id="ZEC", vulgate_path=VULGATE_ZECHARIAH, douay_path=DOUAY_ZECHARIAH, scriba_path=(Path(__file__).resolve().parent / "data") / "zechariah_scriba_final.json")


def build_malachi(gloss_ids: dict[str, dict], meta: dict):
    return _build_minor_prophet(gloss_ids, meta, osis="Mal", title="Malachias", usfx_id="MAL", vulgate_path=VULGATE_MALACHI, douay_path=DOUAY_MALACHI, scriba_path=(Path(__file__).resolve().parent / "data") / "malachi_scriba_final.json")



MACCABEES_ROWS = {
    "1 Machabees": ("1maccabees_scriba_final.json", "243fe64bec02882c89f99257e95b3b2cdebb9c7cb07b1edf5e90a206f65b62e2", 3706),
    "Matthew": ("matthew_scriba_final.json", "250947934878ad11e0a05477f9fda4ade6fcabb80b5f3c5aa159409c4150b4c4", 4022),
    "Mark": ("mark_scriba_final.json", "9a1b22f8ea851cc9821fe8c83403335f9ddd45c1ff324f62834bcef018748ea2", 2964),
    "2 Machabees": ("2maccabees_scriba_final.json", "2fb620de4d605e610aae1d307e5750989c8af0ee872b2cb750bb0a32a94d8a9d", 4098),
    "Luke": ("luke_scriba_final.json", "f2fe64ab03f857fbfaaf3954fe3a9c1845a45a045ea219eac1a5d632c4b77b95", 4495),
    "John": ("john_scriba_final.json", "270c8edc4251756e38580a9df3a5e3292eb899f3f1d94fe0b134ff786ce53edc", 2622),
    "Acts": ("acts_scriba_final.json", "976a51d2250dd92c9680944e2494d6c485403e5dda1b74922e8943aa9643957f", 4592),
    "Romans": ("romans_scriba_final.json", "6ed5cd64f8821122ab05d3e023e26384ed9e8f917ddef7ba8e19242e0f3a20af", 2048),
    "1 Corinthians": ("1corinthians_scriba_final.json", "ade950fb8dcb094413a8d3442119e5bd5e4092753cb95ca36bf8e8aa6b2b0249", 2008),
    "2 Corinthians": ("2corinthians_scriba_final.json", "6af9ef8dab165d5e97b447c431cb34bb9c3cdedca5241f1e07ea6f0f9f0d06fa", 1478),
    "Galatians": ("galatians_scriba_final.json", "84635e30a143c7c70e23a910fff415fb8a2bc718949ffd8cc263fc5272b99597", 891),
    "Ephesians": ("ephesians_scriba_final.json", "f0398b24f5b0425614fba56de22284e33263fbc9478ea0c8aefaf3a8ca56ac95", 901),
    "Philippians": ("philippians_scriba_final.json", "060c22382e10a7cce5cb8bda528325b2e5ca36fa482bbd8ee671c5ae9482fef7", 700),
    "Colossians": ("colossians_scriba_final.json", "bc4d4265e7b4b16ef4c149411fc4c07b2a96c795a6dc409f52f7efbb0e78eb67", 687),
    "1 Thessalonians": ("1thessalonians_scriba_final.json", "f5a8ae1cc11e10999ad98adf7ef343649338d78b88469d8e83b3abb7e317554d", 563),
    "2 Thessalonians": ("2thessalonians_scriba_final.json", "85276058aab7a14b89e9110424ec080d1d73071180b7a40ffccb98e21e6ca9c7", 382),
    "1 Timothy": ("1timothy_scriba_final.json", "f3fe4f9faf890b0827bedaf90a155ace21b63c30b855025efb0011428e5bd6b0", 824),
    "2 Timothy": ("2timothy_scriba_final.json", "fba5bc05035c2ba245eb7ff8a4f19de5b117174810b325497294f41ad2fe49a6", 657),
    "Titus": ("titus_scriba_final.json", "37b9cec93f6a414f5269e2eef65af88c3af5b82c1acc3bf2bf233c644915ac9b", 401),
    "Philemon": ("philemon_scriba_final.json", "e455aee7e3a756530c9b34bac27e4d0f0787c736509785c9b749afc02692061a", 195),
    "Hebrews": ("hebrews_scriba_final.json", "98899f17554b4af5d5ec37268e3aafd80adcaee23825f1cf180cb3244b2c4320", 1890),
    "James": ("james_scriba_final.json", "3bf4ff39e492916225d81711b33f152671f6b989e93e32659babbbab82f07fff", 835),
    "1 Peter": ("1peter_scriba_final.json", "8b9f0e76ad6d1b9f4710e381eec2f983a0659e3e343aff37e585a3386b33ef3a", 852),
    "2 Peter": ("2peter_scriba_final.json", "ecd3e34a7f9989fd4e77ab0dc6f586adcf92809c8ce2761f45db52f7152085a3", 614),
    "1 John": ("1john_scriba_final.json", "5ece721b7afc5afdd17585f7e911c28b2086bf65bf843e7de9cab9db358e7e5f", 497),
    "2 John": ("2john_scriba_final.json", "3eb5a80f2adf755b6923c56a5c193f1b0c41f04e57af84991b79165f7f49fb5b", 148),
    "3 John": ("3john_scriba_final.json", "7c16f74ca1ba97468a4b1269d2f281b95c67f600203a9dd9e773863095382dd9", 152),
    "Jude": ("jude_scriba_final.json", "8f12abfd35f2fa5200e68f2294ef8e04c2fcb0e3bc562d93f5c350891069e3ae", 299),
    "Revelation": ("revelation_scriba_final.json", "87323ec67cab86d8d3b3f6c9dda1cfb5907df398e5022c317da3592a1dc81728", 2213),
}


def maccabees_rows(path: Path, title: str) -> list[dict]:
    raw = path.read_bytes()
    _, sha, count = MACCABEES_ROWS[title]
    assert hashlib.sha256(raw).hexdigest() == sha, path
    rows = json.loads(raw)["rows"]
    assert len(rows) == count, len(rows)
    unknown = {row["status"] for row in rows} - {"final"}
    if unknown:
        raise ValueError(f"unknown {title} row status: {sorted(unknown)}")
    return rows


def maccabees_scriba_glosses(rows: list[dict], gloss_ids: dict, *, title: str) -> tuple[dict, dict, int]:
    source_reviewed = f"curated Biblical Latin ({title}); reviewed"
    source_greek = f"curated Biblical Latin ({title}); Greek check"
    by_token: dict[tuple[str, int], tuple[str, dict]] = {}
    notes: dict[str, str] = {}
    guard_probe = not gloss_ids
    on_earlier_ids = 0
    for row in rows:
        scriba_row_text(row)
        gid = row["glossKey"]
        if row["oldKey"]:
            assert gid in gloss_ids or guard_probe, f"missing earlier gloss {gid} for {title}"
            on_earlier_ids += 1
        else:
            assert gid not in gloss_ids, f"duplicate {title} gloss {gid}"
            definition = "; ".join(p for p in (row["lemma"], row["parse"]) if p) or None
            primary, checked_note = scriba_row_text(row)
            assert primary == row["proposedPrimary"], (title, gid)
            note = checked_note or scriba_v0119.NOTE
            src = source_greek if row.get("sourceCheck") else source_reviewed
            gloss_ids[gid] = {**scriba_v0119._gloss(gid, row["proposedPrimary"], definition, note), "source": src}
            notes[gid] = note
        for tref in row["tokenRefs"].split():
            vref, idx = tref.split("#")
            key = (vref, int(idx))
            assert key not in by_token, f"duplicate {title} token {key}"
            by_token[key] = (gid, row)
    return by_token, notes, on_earlier_ids


def first_macc_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "1maccabees_scriba_final.json", "1 Machabees")


def first_macc_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(first_macc_rows(), gloss_ids, title="1 Machabees")


def second_macc_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "2maccabees_scriba_final.json", "2 Machabees")


def second_macc_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(second_macc_rows(), gloss_ids, title="2 Machabees")


def _build_maccabees(
    gloss_ids: dict[str, dict],
    meta: dict,
    *,
    osis: str,
    title: str,
    usfx_id: str,
    vulgate_path: Path,
    douay_path: Path,
    scriba_path: Path,
    division: str = "Historical books",
) -> tuple[dict, dict, dict[str, str]]:
    entries_before = len(gloss_ids)
    rows = maccabees_rows(scriba_path, title)
    by_token, notes, on_earlier_ids = maccabees_scriba_glosses(rows, gloss_ids, title=title)
    lat = parse_vulgate(vulgate_path, usfx_id)
    eng = parse_douay(douay_path)
    merged_2macc = {(7, 11): eng[(8, 11)] + " " + eng[(8, 1)], (13, 18): eng[(14, 20)] + " " + eng[(14, 10)]} if osis == "2Macc" else {}
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    phonetic_pending = 0
    gaps: list[dict] = []
    seen_gaps: set[str] = set()
    for (c, v) in sorted(lat):
        eng_text, eng_source, gap_bits = douay_english(osis, c, v, (eng | {(c, v): merged_2macc[(c, v)]}) if (c, v) in merged_2macc else eng)
        for g in gap_bits:
            gk = g.get("vulgate", "") + "|" + g.get("resolution", "")
            if gk not in seen_gaps:
                seen_gaps.add(gk)
                gaps.append(g)
        vid = f"{osis}.{c}.{v}"
        words = []
        for index, surface in enumerate(tokenize_latin(lat[(c, v)])):
            gid, row = by_token.pop((f"{c}.{v}", index))
            assert surface in row["surfaceForms"], (vid, index, surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            words.append({
                "la": surface,
                "lemmaId": lemma_key(surface) or None,
                "phonetic": phonetic,
                "phoneticScheme": "ecclesiastical-italianate-v1",
                "phoneticPending": pending,
                "glossId": gid,
            })
        verses_out.append({
            "id": vid,
            "book": osis,
            "chapter": c,
            "verse": v,
            "latin": lat[(c, v)],
            "english": {"text": eng_text, "source": eng_source, "license": "Public Domain"} | douay_joined(osis, c, v),
            "words": words,
        })
        chapters_map[c].append(vid)
    assert not by_token, sorted(by_token)[:5]
    words_out = [w for verse in verses_out for w in verse["words"]]
    curated_tokens = sum(1 for w in words_out if not str(w["glossId"]).startswith("w:"))
    whitaker_tokens = len(words_out) - curated_tokens
    pack = {
        "meta": {
            **meta,
            "version": BOOK_VERSIONS[osis],
            "scope": f"{title} (Clementine Vulgate)",
            "book": osis,
            "title": title,
            "division": division,
            "gaps": gaps,
        },
        "chapters": [{"book": osis, "chapter": c, "verseIds": chapters_map[c]} for c in sorted(chapters_map)],
        "verses": verses_out,
        "glosses": {},
    }
    stats = {
        "chapters": len(chapters_map),
        "verses": len(verses_out),
        "tokens": len(words_out),
        "distinctWords": len({w["la"].lower() for w in words_out}),
        "glossStubTokens": sum(w["glossId"].startswith("stub:") for w in words_out),
        "curatedTokens": curated_tokens,
        "whitakerTokens": whitaker_tokens,
        "phoneticPending": phonetic_pending,
        "metaGaps": len(gaps),
        "scribaRowsOnEarlierIds": on_earlier_ids,
        "newGlossEntries": len(gloss_ids) - entries_before,
    }
    return pack, stats, notes


def build_1macc(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="1Macc", title="1 Machabees", usfx_id="1MA", vulgate_path=VULGATE_FIRST_MACC, douay_path=DOUAY_FIRST_MACC, scriba_path=(Path(__file__).resolve().parent / "data") / "1maccabees_scriba_final.json")


def build_2macc(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="2Macc", title="2 Machabees", usfx_id="2MA", vulgate_path=VULGATE_SECOND_MACC, douay_path=DOUAY_SECOND_MACC, scriba_path=(Path(__file__).resolve().parent / "data") / "2maccabees_scriba_final.json")


def matt_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "matthew_scriba_final.json", "Matthew")


def matt_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(matt_rows(), gloss_ids, title="Matthew")


def mark_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "mark_scriba_final.json", "Mark")


def mark_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(mark_rows(), gloss_ids, title="Mark")


def build_matt(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Matt", title="Matthew", usfx_id="MAT", vulgate_path=VULGATE_MATTHEW, douay_path=DOUAY_MATTHEW, scriba_path=(Path(__file__).resolve().parent / "data") / "matthew_scriba_final.json", division="Gospels")


def build_mark(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Mark", title="Mark", usfx_id="MRK", vulgate_path=VULGATE_MARK, douay_path=DOUAY_MARK, scriba_path=(Path(__file__).resolve().parent / "data") / "mark_scriba_final.json", division="Gospels")


def luke_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "luke_scriba_final.json", "Luke")


def luke_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(luke_rows(), gloss_ids, title="Luke")


def john_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "john_scriba_final.json", "John")


def john_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(john_rows(), gloss_ids, title="John")


def build_luke(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Luke", title="Luke", usfx_id="LUK", vulgate_path=VULGATE_LUKE, douay_path=DOUAY_LUKE, scriba_path=(Path(__file__).resolve().parent / "data") / "luke_scriba_final.json", division="Gospels")


def build_john(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="John", title="John", usfx_id="JHN", vulgate_path=VULGATE_JOHN, douay_path=DOUAY_JOHN, scriba_path=(Path(__file__).resolve().parent / "data") / "john_scriba_final.json", division="Gospels")

def acts_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "acts_scriba_final.json", "Acts")


def acts_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(acts_rows(), gloss_ids, title="Acts")


def romans_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "romans_scriba_final.json", "Romans")


def romans_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(romans_rows(), gloss_ids, title="Romans")


def build_acts(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Acts", title="Acts", usfx_id="ACT", vulgate_path=VULGATE_ACTS, douay_path=DOUAY_ACTS, scriba_path=(Path(__file__).resolve().parent / "data") / "acts_scriba_final.json", division="Acts")


def build_romans(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Rom", title="Romans", usfx_id="ROM", vulgate_path=VULGATE_ROMANS, douay_path=DOUAY_ROMANS, scriba_path=(Path(__file__).resolve().parent / "data") / "romans_scriba_final.json", division="Pauline Epistles")


def first_cor_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "1corinthians_scriba_final.json", "1 Corinthians")


def first_cor_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(first_cor_rows(), gloss_ids, title="1 Corinthians")


def second_cor_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "2corinthians_scriba_final.json", "2 Corinthians")


def second_cor_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(second_cor_rows(), gloss_ids, title="2 Corinthians")


def galatians_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "galatians_scriba_final.json", "Galatians")


def galatians_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(galatians_rows(), gloss_ids, title="Galatians")


def build_first_cor(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="1Cor", title="1 Corinthians", usfx_id="1CO", vulgate_path=VULGATE_FIRST_COR, douay_path=DOUAY_FIRST_COR, scriba_path=(Path(__file__).resolve().parent / "data") / "1corinthians_scriba_final.json", division="Pauline Epistles")


def build_second_cor(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="2Cor", title="2 Corinthians", usfx_id="2CO", vulgate_path=VULGATE_SECOND_COR, douay_path=DOUAY_SECOND_COR, scriba_path=(Path(__file__).resolve().parent / "data") / "2corinthians_scriba_final.json", division="Pauline Epistles")


def build_galatians(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Gal", title="Galatians", usfx_id="GAL", vulgate_path=VULGATE_GALATIANS, douay_path=DOUAY_GALATIANS, scriba_path=(Path(__file__).resolve().parent / "data") / "galatians_scriba_final.json", division="Pauline Epistles")


def ephesians_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "ephesians_scriba_final.json", "Ephesians")


def ephesians_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(ephesians_rows(), gloss_ids, title="Ephesians")


def philippians_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "philippians_scriba_final.json", "Philippians")


def philippians_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(philippians_rows(), gloss_ids, title="Philippians")


def colossians_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "colossians_scriba_final.json", "Colossians")


def colossians_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(colossians_rows(), gloss_ids, title="Colossians")


def first_thess_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "1thessalonians_scriba_final.json", "1 Thessalonians")


def first_thess_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(first_thess_rows(), gloss_ids, title="1 Thessalonians")


def second_thess_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "2thessalonians_scriba_final.json", "2 Thessalonians")


def second_thess_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(second_thess_rows(), gloss_ids, title="2 Thessalonians")


def first_tim_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "1timothy_scriba_final.json", "1 Timothy")


def first_tim_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(first_tim_rows(), gloss_ids, title="1 Timothy")


def second_tim_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "2timothy_scriba_final.json", "2 Timothy")


def second_tim_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(second_tim_rows(), gloss_ids, title="2 Timothy")


def titus_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "titus_scriba_final.json", "Titus")


def titus_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(titus_rows(), gloss_ids, title="Titus")


def philemon_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "philemon_scriba_final.json", "Philemon")


def philemon_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(philemon_rows(), gloss_ids, title="Philemon")


def hebrews_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "hebrews_scriba_final.json", "Hebrews")


def hebrews_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(hebrews_rows(), gloss_ids, title="Hebrews")


def james_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "james_scriba_final.json", "James")


def james_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(james_rows(), gloss_ids, title="James")


def first_pet_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "1peter_scriba_final.json", "1 Peter")


def first_pet_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(first_pet_rows(), gloss_ids, title="1 Peter")


def second_pet_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "2peter_scriba_final.json", "2 Peter")


def second_pet_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(second_pet_rows(), gloss_ids, title="2 Peter")


def first_john_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "1john_scriba_final.json", "1 John")


def first_john_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(first_john_rows(), gloss_ids, title="1 John")


def second_john_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "2john_scriba_final.json", "2 John")


def second_john_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(second_john_rows(), gloss_ids, title="2 John")


def third_john_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "3john_scriba_final.json", "3 John")


def third_john_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(third_john_rows(), gloss_ids, title="3 John")


def jude_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "jude_scriba_final.json", "Jude")


def jude_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(jude_rows(), gloss_ids, title="Jude")


def revelation_rows() -> list[dict]:
    return maccabees_rows(Path(__file__).resolve().parent / "data" / "revelation_scriba_final.json", "Revelation")


def revelation_scriba_glosses(gloss_ids: dict) -> tuple[dict, dict, int]:
    return maccabees_scriba_glosses(revelation_rows(), gloss_ids, title="Revelation")


def build_ephesians(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Eph", title="Ephesians", usfx_id="EPH", vulgate_path=VULGATE_EPHESIANS, douay_path=DOUAY_EPHESIANS, scriba_path=(Path(__file__).resolve().parent / "data") / "ephesians_scriba_final.json", division="Pauline Epistles")


def build_philippians(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Phil", title="Philippians", usfx_id="PHP", vulgate_path=VULGATE_PHILIPPIANS, douay_path=DOUAY_PHILIPPIANS, scriba_path=(Path(__file__).resolve().parent / "data") / "philippians_scriba_final.json", division="Pauline Epistles")


def build_colossians(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Col", title="Colossians", usfx_id="COL", vulgate_path=VULGATE_COLOSSIANS, douay_path=DOUAY_COLOSSIANS, scriba_path=(Path(__file__).resolve().parent / "data") / "colossians_scriba_final.json", division="Pauline Epistles")


def build_first_thess(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="1Thess", title="1 Thessalonians", usfx_id="1TH", vulgate_path=VULGATE_FIRST_THESS, douay_path=DOUAY_FIRST_THESS, scriba_path=(Path(__file__).resolve().parent / "data") / "1thessalonians_scriba_final.json", division="Pauline Epistles")


def build_second_thess(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="2Thess", title="2 Thessalonians", usfx_id="2TH", vulgate_path=VULGATE_SECOND_THESS, douay_path=DOUAY_SECOND_THESS, scriba_path=(Path(__file__).resolve().parent / "data") / "2thessalonians_scriba_final.json", division="Pauline Epistles")


def build_first_tim(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="1Tim", title="1 Timothy", usfx_id="1TI", vulgate_path=VULGATE_FIRST_TIM, douay_path=DOUAY_FIRST_TIM, scriba_path=(Path(__file__).resolve().parent / "data") / "1timothy_scriba_final.json", division="Pauline Epistles")


def build_second_tim(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="2Tim", title="2 Timothy", usfx_id="2TI", vulgate_path=VULGATE_SECOND_TIM, douay_path=DOUAY_SECOND_TIM, scriba_path=(Path(__file__).resolve().parent / "data") / "2timothy_scriba_final.json", division="Pauline Epistles")


def build_titus(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Titus", title="Titus", usfx_id="TIT", vulgate_path=VULGATE_TITUS, douay_path=DOUAY_TITUS, scriba_path=(Path(__file__).resolve().parent / "data") / "titus_scriba_final.json", division="Pauline Epistles")


def build_philemon(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Phlm", title="Philemon", usfx_id="PHM", vulgate_path=VULGATE_PHILEMON, douay_path=DOUAY_PHILEMON, scriba_path=(Path(__file__).resolve().parent / "data") / "philemon_scriba_final.json", division="Pauline Epistles")


def build_hebrews(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Heb", title="Hebrews", usfx_id="HEB", vulgate_path=VULGATE_HEBREWS, douay_path=DOUAY_HEBREWS, scriba_path=(Path(__file__).resolve().parent / "data") / "hebrews_scriba_final.json", division="Pauline Epistles")


def build_james(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Jas", title="James", usfx_id="JAS", vulgate_path=VULGATE_JAMES, douay_path=DOUAY_JAMES, scriba_path=(Path(__file__).resolve().parent / "data") / "james_scriba_final.json", division="Catholic Epistles")


def build_first_pet(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="1Pet", title="1 Peter", usfx_id="1PE", vulgate_path=VULGATE_FIRST_PET, douay_path=DOUAY_FIRST_PET, scriba_path=(Path(__file__).resolve().parent / "data") / "1peter_scriba_final.json", division="Catholic Epistles")


def build_second_pet(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="2Pet", title="2 Peter", usfx_id="2PE", vulgate_path=VULGATE_SECOND_PET, douay_path=DOUAY_SECOND_PET, scriba_path=(Path(__file__).resolve().parent / "data") / "2peter_scriba_final.json", division="Catholic Epistles")


def build_first_john(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="1John", title="1 John", usfx_id="1JN", vulgate_path=VULGATE_FIRST_JOHN, douay_path=DOUAY_FIRST_JOHN, scriba_path=(Path(__file__).resolve().parent / "data") / "1john_scriba_final.json", division="Catholic Epistles")


def build_second_john(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="2John", title="2 John", usfx_id="2JN", vulgate_path=VULGATE_SECOND_JOHN, douay_path=DOUAY_SECOND_JOHN, scriba_path=(Path(__file__).resolve().parent / "data") / "2john_scriba_final.json", division="Catholic Epistles")


def build_third_john(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="3John", title="3 John", usfx_id="3JN", vulgate_path=VULGATE_THIRD_JOHN, douay_path=DOUAY_THIRD_JOHN, scriba_path=(Path(__file__).resolve().parent / "data") / "3john_scriba_final.json", division="Catholic Epistles")


def build_jude(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Jude", title="Jude", usfx_id="JUD", vulgate_path=VULGATE_JUDE, douay_path=DOUAY_JUDE, scriba_path=(Path(__file__).resolve().parent / "data") / "jude_scriba_final.json", division="Catholic Epistles")


def build_revelation(gloss_ids: dict[str, dict], meta: dict):
    return _build_maccabees(gloss_ids, meta, osis="Rev", title="Revelation", usfx_id="REV", vulgate_path=VULGATE_REVELATION, douay_path=DOUAY_REVELATION, scriba_path=(Path(__file__).resolve().parent / "data") / "revelation_scriba_final.json", division="Apocalypse")



def gloss_control_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from gloss_control_strings(k)
            yield from gloss_control_strings(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from gloss_control_strings(v)


def reject_gloss_control_characters(gloss_ids: dict) -> None:
    for gid, gloss in gloss_ids.items():
        for text in gloss_control_strings(gid):
            if any(ord(c) < 0x20 or ord(c) == 0x7F for c in text):
                raise ValueError(f"gloss id carries a control character: {gid!r}")
        for text in gloss_control_strings(gloss):
            if any(ord(c) < 0x20 or ord(c) == 0x7F for c in text):
                raise ValueError(f"gloss {gid} carries a control character: {text!r}")


def build(out_root: Path = ROOT):
    if not __debug__:
        raise SystemExit("build_genesis_pack.py relies on assert checks; do not run it with python -O")
    ASSETS = out_root / ASSETS_REL
    TEST_RES = out_root / TEST_RES_REL
    REPORTS = out_root / REPORTS_REL
    assert VULGATE.exists(), VULGATE
    assert DOUAY.exists(), DOUAY

    lat = parse_vulgate(VULGATE, "GEN")
    eng = parse_douay(DOUAY)
    print(f"Vulgate verses: {len(lat)}; Douay verses: {len(eng)}")

    whitaker = load_whitaker_index(DICTLINE)

    gloss_ids: dict[str, dict] = {}
    genesis_glosses: dict[str, set[str]] = defaultdict(set)
    verses_out = []
    chapters_map: dict[int, list[str]] = defaultdict(list)
    phonetic_pending = 0
    gloss_hits = 0
    gloss_stubs = 0
    gloss_curated = 0
    meta_gaps: list[dict] = []
    seen_gap_keys: set[str] = set()

    for (c, v) in sorted(lat.keys()):
        latin_text = lat[(c, v)]
        eng_text, eng_source, gap_bits = douay_english("Gen", c, v, eng)
        for g in gap_bits:
            gk = g.get("vulgate", "") + "|" + g.get("resolution", "")
            if gk not in seen_gap_keys:
                seen_gap_keys.add(gk)
                meta_gaps.append(g)
        vid = f"Gen.{c}.{v}"
        words = []
        for surface in tokenize_latin(latin_text):
            key = lemma_key(surface)
            phonetic, pending = token_phonetic(surface)
            phonetic_pending += pending
            # Wave 7+: verse-context curated override (e.g. Gen.4.23 Adæ→Ada)
            scriba = scriba_v0119.resolve(vid, key)
            vkey = VERSE_GLOSS_OVERRIDES.get((vid, key))
            if scriba:
                gid = scriba["id"]
                gloss_ids.setdefault(gid, dict(scriba))
            elif vkey:
                gid = ensure_curated_gloss(vkey, gloss_ids)
            else:
                gid = resolve_gloss(key, whitaker, gloss_ids)
            if gid and gid.startswith("stub:"):
                gloss_stubs += 1
            elif gid and gid.startswith("curated:"):
                gloss_curated += 1
                gloss_hits += 1
            else:
                gloss_hits += 1
            genesis_glosses[key].add(gid)
            words.append(
                {
                    "la": surface,
                    "lemmaId": key or None,
                    "phonetic": phonetic,
                    "phoneticScheme": "ecclesiastical-italianate-v1",
                    "phoneticPending": pending,
                    "glossId": gid,
                }
            )
        verses_out.append(
            {
                "id": vid,
                "book": "Gen",
                "chapter": c,
                "verse": v,
                "latin": latin_text,
                "english": {
                    "text": eng_text,
                    "source": eng_source,
                    "license": "Public Domain",
                },
                "words": words,
            }
        )
        chapters_map[c].append(vid)

    chapters = [
        {"book": "Gen", "chapter": c, "verseIds": chapters_map[c]}
        for c in sorted(chapters_map)
    ]

    genesis_recheck.apply(verses_out, gloss_ids)
    shipped_ids = [w["glossId"] for v in verses_out for w in v["words"]]
    gloss_stubs = sum(1 for gid in shipped_ids if gid and gid.startswith("stub:"))
    gloss_curated = sum(1 for gid in shipped_ids if gid and gid.startswith("curated:"))
    gloss_hits = len(shipped_ids) - gloss_stubs
    genesis_gloss_entries = len(gloss_ids)
    genesis_glosses = defaultdict(set)
    for verse in verses_out:
        for word in verse["words"]:
            genesis_glosses[word["lemmaId"] or ""].add(word["glossId"])

    pack = {
        "meta": {
            "name": "latin-learner",
            "version": BOOK_VERSIONS["Gen"],
            "generatedAt": GENERATED_AT,
            "scope": "Genesis (Clementine Vulgate)",
            "book": "Gen",
            "title": "Genesis",
            "division": "Pentateuch",
            "latin": {
                "text": "Clementine Vulgate",
                "pin": "seven1m/open-bibles lat-clementine.usfx.xml",
                "attribution": "Clementine Vulgate Project / Michael Tweedale",
                "license": "Public Domain",
            },
            "english": {
                "text": "Douay-Rheims Challoner",
                "pin": "seven1m/open-bibles eng-dra.zefania.xml",
                "license": "Public Domain",
            },
            "phonetics": {
                "scheme": "ecclesiastical-italianate-v1",
                "note": "Documented POC scheme: ecclesiastical (Italianate), not classical. Diaeresis words (Noë, Israël, Ismaël) keep both vowels; æ/œ count as front vowels for c/g (cælum = chelum); sc/xc before a front vowel = sh/ksh. Classical toggle later.",
            },
            "glosses": {
                "source": "Whitaker WORDS DICTLINE.GEN + curated Biblical overrides",
                "attribution": "William A. Whitaker (1936-2010); curated Genesis POC",
                "license": "Permissive — see vendor/whitaker/LICENCE.txt",
                "policy": "Possible sense(s); Gloss ≠ verse translation. Curated Biblical Latin overrides take precedence over Whitaker's WORDS; reviewed glosses are applied by key or by verse where the sense depends on context.",
            },
            "gaps": meta_gaps,
        },
        "chapters": chapters,
        "verses": verses_out,
        "glosses": {},
    }

    exodus_pack, exodus_stats, reviewed_notes = build_exodus(whitaker, genesis_glosses, gloss_ids, pack["meta"])
    shipped = defaultdict(set)
    for verse in verses_out + exodus_pack["verses"]:
        for word in verse["words"]:
            shipped[word["lemmaId"] or ""].add(word["glossId"])
    exodus_ids = frozenset(w["glossId"] for verse in exodus_pack["verses"] for w in verse["words"])
    leviticus_pack, leviticus_stats, leviticus_notes = build_leviticus(whitaker, shipped, exodus_ids, gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **leviticus_notes}
    numbers_pack, numbers_stats, numbers_notes = build_numbers(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **numbers_notes}
    deuteronomy_pack, deuteronomy_stats, deuteronomy_notes = build_deuteronomy(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **deuteronomy_notes}
    joshua_pack, joshua_stats, joshua_notes = build_joshua(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **joshua_notes}
    judges_pack, judges_stats, judges_notes = build_judges(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **judges_notes}
    ruth_pack, ruth_stats, ruth_notes = build_ruth(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **ruth_notes}
    second_kings_pack, second_kings_stats, second_kings_notes = build_second_kings(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **second_kings_notes}
    third_kings_pack, third_kings_stats, third_kings_notes = build_third_kings(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **third_kings_notes}
    fourth_kings_pack, fourth_kings_stats, fourth_kings_notes = build_fourth_kings(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **fourth_kings_notes}
    first_par_pack, first_par_stats, first_par_notes = build_first_par(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **first_par_notes}
    first_kings_pack, first_kings_stats, first_kings_notes = build_first_kings(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **first_kings_notes}
    second_par_pack, second_par_stats, second_par_notes = build_second_par(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **second_par_notes}
    first_esdras_pack, first_esdras_stats, first_esdras_notes = build_first_esdras(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **first_esdras_notes}
    second_esdras_pack, second_esdras_stats, second_esdras_notes = build_second_esdras(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **second_esdras_notes}
    tobit_pack, tobit_stats, tobit_notes = build_tobit(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **tobit_notes}
    judith_pack, judith_stats, judith_notes = build_judith(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **judith_notes}
    esther_pack, esther_stats, esther_notes = build_esther(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **esther_notes}
    job_pack, job_stats, job_notes = build_job(gloss_ids, pack["meta"])
    ps_pack, ps_stats, ps_notes = build_psalms(gloss_ids, pack["meta"])
    prov_pack, prov_stats, prov_notes = build_proverbs(gloss_ids, pack["meta"])
    eccl_pack, eccl_stats, eccl_notes = build_ecclesiastes(gloss_ids, pack["meta"])
    song_pack, song_stats, song_notes = build_canticle(gloss_ids, pack["meta"])
    wis_pack, wis_stats, wis_notes = build_wisdom(gloss_ids, pack["meta"])
    sir_pack, sir_stats, sir_notes = build_sirach(gloss_ids, pack["meta"])
    isa_pack, isa_stats, isa_notes = build_isaiah(gloss_ids, pack["meta"])
    jer_pack, jer_stats, jer_notes = build_jeremiah(gloss_ids, pack["meta"])
    lam_pack, lam_stats, lam_notes = build_lamentations(gloss_ids, pack["meta"])
    bar_pack, bar_stats, bar_notes = build_baruch(gloss_ids, pack["meta"])
    ezek_pack, ezek_stats, ezek_notes = build_ezekiel(gloss_ids, pack["meta"])
    dan_pack, dan_stats, dan_notes = build_daniel(gloss_ids, pack["meta"])
    hos_pack, hos_stats, hos_notes = build_hosea(gloss_ids, pack["meta"])
    joel_pack, joel_stats, joel_notes = build_joel(gloss_ids, pack["meta"])
    amos_pack, amos_stats, amos_notes = build_amos(gloss_ids, pack["meta"])
    obad_pack, obad_stats, obad_notes = build_obadiah(gloss_ids, pack["meta"])
    jonah_pack, jonah_stats, jonah_notes = build_jonah(gloss_ids, pack["meta"])
    mic_pack, mic_stats, mic_notes = build_micah(gloss_ids, pack["meta"])
    nah_pack, nah_stats, nah_notes = build_nahum(gloss_ids, pack["meta"])
    hab_pack, hab_stats, hab_notes = build_habakkuk(gloss_ids, pack["meta"])
    zeph_pack, zeph_stats, zeph_notes = build_zephaniah(gloss_ids, pack["meta"])
    hag_pack, hag_stats, hag_notes = build_haggai(gloss_ids, pack["meta"])
    zech_pack, zech_stats, zech_notes = build_zechariah(gloss_ids, pack["meta"])
    mal_pack, mal_stats, mal_notes = build_malachi(gloss_ids, pack["meta"])
    m1_pack, m1_stats, m1_notes = build_1macc(gloss_ids, pack["meta"])
    m2_pack, m2_stats, m2_notes = build_2macc(gloss_ids, pack["meta"])
    matt_pack, matt_stats, matt_notes = build_matt(gloss_ids, pack["meta"])
    mark_pack, mark_stats, mark_notes = build_mark(gloss_ids, pack["meta"])
    luke_pack, luke_stats, luke_notes = build_luke(gloss_ids, pack["meta"])
    john_pack, john_stats, john_notes = build_john(gloss_ids, pack["meta"])
    acts_pack, acts_stats, acts_notes = build_acts(gloss_ids, pack["meta"])
    romans_pack, romans_stats, romans_notes = build_romans(gloss_ids, pack["meta"])
    first_cor_pack, first_cor_stats, first_cor_notes = build_first_cor(gloss_ids, pack["meta"])
    second_cor_pack, second_cor_stats, second_cor_notes = build_second_cor(gloss_ids, pack["meta"])
    galatians_pack, galatians_stats, galatians_notes = build_galatians(gloss_ids, pack["meta"])
    ephesians_pack, ephesians_stats, ephesians_notes = build_ephesians(gloss_ids, pack["meta"])
    philippians_pack, philippians_stats, philippians_notes = build_philippians(gloss_ids, pack["meta"])
    colossians_pack, colossians_stats, colossians_notes = build_colossians(gloss_ids, pack["meta"])
    first_thess_pack, first_thess_stats, first_thess_notes = build_first_thess(gloss_ids, pack["meta"])
    second_thess_pack, second_thess_stats, second_thess_notes = build_second_thess(gloss_ids, pack["meta"])
    first_tim_pack, first_tim_stats, first_tim_notes = build_first_tim(gloss_ids, pack["meta"])
    second_tim_pack, second_tim_stats, second_tim_notes = build_second_tim(gloss_ids, pack["meta"])
    titus_pack, titus_stats, titus_notes = build_titus(gloss_ids, pack["meta"])
    philemon_pack, philemon_stats, philemon_notes = build_philemon(gloss_ids, pack["meta"])
    hebrews_pack, hebrews_stats, hebrews_notes = build_hebrews(gloss_ids, pack["meta"])
    james_pack, james_stats, james_notes = build_james(gloss_ids, pack["meta"])
    first_pet_pack, first_pet_stats, first_pet_notes = build_first_pet(gloss_ids, pack["meta"])
    second_pet_pack, second_pet_stats, second_pet_notes = build_second_pet(gloss_ids, pack["meta"])
    first_john_pack, first_john_stats, first_john_notes = build_first_john(gloss_ids, pack["meta"])
    second_john_pack, second_john_stats, second_john_notes = build_second_john(gloss_ids, pack["meta"])
    third_john_pack, third_john_stats, third_john_notes = build_third_john(gloss_ids, pack["meta"])
    jude_pack, jude_stats, jude_notes = build_jude(gloss_ids, pack["meta"])
    revelation_pack, revelation_stats, revelation_notes = build_revelation(gloss_ids, pack["meta"])
    reviewed_notes = {**reviewed_notes, **job_notes}
    reviewed_notes = {**reviewed_notes, **ps_notes}
    reviewed_notes = {**reviewed_notes, **prov_notes}
    reviewed_notes = {**reviewed_notes, **eccl_notes}
    reviewed_notes = {**reviewed_notes, **song_notes}
    reviewed_notes = {**reviewed_notes, **wis_notes}
    reviewed_notes = {**reviewed_notes, **sir_notes}
    reviewed_notes = {**reviewed_notes, **isa_notes}
    reviewed_notes = {**reviewed_notes, **jer_notes}
    reviewed_notes = {**reviewed_notes, **lam_notes}
    reviewed_notes = {**reviewed_notes, **bar_notes, **ezek_notes, **dan_notes, **hos_notes, **joel_notes, **amos_notes, **obad_notes, **jonah_notes, **mic_notes, **nah_notes, **hab_notes, **zeph_notes, **hag_notes, **zech_notes, **mal_notes, **m1_notes, **m2_notes, **matt_notes, **mark_notes, **luke_notes, **john_notes, **acts_notes, **romans_notes, **first_cor_notes, **second_cor_notes, **galatians_notes}
    later_books = (exodus_stats, leviticus_stats, numbers_stats, deuteronomy_stats, joshua_stats, judges_stats, ruth_stats, first_kings_stats, second_kings_stats, third_kings_stats, fourth_kings_stats, first_par_stats, second_par_stats, first_esdras_stats, second_esdras_stats, tobit_stats, judith_stats, esther_stats, job_stats, ps_stats, prov_stats, eccl_stats, song_stats, wis_stats, sir_stats, isa_stats, jer_stats, lam_stats, bar_stats, ezek_stats, dan_stats, hos_stats, joel_stats, amos_stats, obad_stats, jonah_stats, mic_stats, nah_stats, hab_stats, zeph_stats, hag_stats, zech_stats, mal_stats, m1_stats, m2_stats, matt_stats, mark_stats, luke_stats, john_stats, acts_stats, romans_stats, first_cor_stats, second_cor_stats, galatians_stats, ephesians_stats, philippians_stats, colossians_stats, first_thess_stats, second_thess_stats, first_tim_stats, second_tim_stats, titus_stats, philemon_stats, hebrews_stats, james_stats, first_pet_stats, second_pet_stats, first_john_stats, second_john_stats, third_john_stats, jude_stats, revelation_stats)

    catalog = {
        "name": "latin-learner",
        "version": PACK_VERSION,
        "generatedAt": GENERATED_AT,
        "scope": "Genesis, Exodus, Leviticus, Numbers, Deuteronomy, Joshua, Judges, Ruth, 1 Kings, 2 Kings, 3 Kings, 4 Kings, 1 Paralipomenon, 2 Paralipomenon, 1 Esdras, 2 Esdras, Tobias, Judith, Esther, Job, Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)",
        "navOrder": "Catholic canon (Genesis, Exodus, Leviticus, Numbers, Deuteronomy, Joshua, Judges, Ruth, 1 Kings, 2 Kings, 3 Kings, 4 Kings, 1 Paralipomenon, 2 Paralipomenon, 1 Esdras, 2 Esdras, Tobias, Judith, Esther, Job, Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)",
        "latinPin": "Clementine Vulgate USFX (open-bibles)",
        "books": [
            {
                "osis": "Gen",
                "title": "Genesis",
                "division": "Pentateuch",
                "order": 0,
                "chapters": len(chapters),
                "verses": len(verses_out),
                "asset": "data/books/Gen.json",
                "assetGz": "data/books/Gen.json.gz",
            },
            {
                "osis": "Exo",
                "title": "Exodus",
                "division": "Pentateuch",
                "order": 1,
                "chapters": exodus_stats["chapters"],
                "verses": exodus_stats["verses"],
                "asset": "data/books/Exo.json",
                "assetGz": "data/books/Exo.json.gz",
            },
            {
                "osis": "Lev",
                "title": "Leviticus",
                "division": "Pentateuch",
                "order": 2,
                "chapters": leviticus_stats["chapters"],
                "verses": leviticus_stats["verses"],
                "asset": "data/books/Lev.json",
                "assetGz": "data/books/Lev.json.gz",
            },
            {
                "osis": "Num",
                "title": "Numbers",
                "division": "Pentateuch",
                "order": 3,
                "chapters": numbers_stats["chapters"],
                "verses": numbers_stats["verses"],
                "asset": "data/books/Num.json",
                "assetGz": "data/books/Num.json.gz",
            },
            {
                "osis": "Deut",
                "title": "Deuteronomy",
                "division": "Pentateuch",
                "order": 4,
                "chapters": deuteronomy_stats["chapters"],
                "verses": deuteronomy_stats["verses"],
                "asset": "data/books/Deut.json",
                "assetGz": "data/books/Deut.json.gz",
            },
            {
                "osis": "Josh",
                "title": "Joshua",
                "division": "Historical books",
                "order": 5,
                "chapters": joshua_stats["chapters"],
                "verses": joshua_stats["verses"],
                "asset": "data/books/Josh.json",
                "assetGz": "data/books/Josh.json.gz",
            },
            {
                "osis": "Judg",
                "title": "Judges",
                "division": "Historical books",
                "order": 6,
                "chapters": judges_stats["chapters"],
                "verses": judges_stats["verses"],
                "asset": "data/books/Judg.json",
                "assetGz": "data/books/Judg.json.gz",
            },
            {
                "osis": "Ruth",
                "title": "Ruth",
                "division": "Historical books",
                "order": 7,
                "chapters": ruth_stats["chapters"],
                "verses": ruth_stats["verses"],
                "asset": "data/books/Ruth.json",
                "assetGz": "data/books/Ruth.json.gz",
            },
            {
                "osis": "1Sam",
                "title": "1 Kings",
                "division": "Historical books",
                "order": 8,
                "chapters": first_kings_stats["chapters"],
                "verses": first_kings_stats["verses"],
                "asset": "data/books/1Sam.json",
                "assetGz": "data/books/1Sam.json.gz",
            },
            {
                "osis": "2Sam",
                "title": "2 Kings",
                "division": "Historical books",
                "order": 9,
                "chapters": second_kings_stats["chapters"],
                "verses": second_kings_stats["verses"],
                "asset": "data/books/2Sam.json",
                "assetGz": "data/books/2Sam.json.gz",
            },
            {
                "osis": "1Kgs",
                "title": "3 Kings",
                "division": "Historical books",
                "order": 10,
                "chapters": third_kings_stats["chapters"],
                "verses": third_kings_stats["verses"],
                "asset": "data/books/1Kgs.json",
                "assetGz": "data/books/1Kgs.json.gz",
            },
            {
                "osis": "2Kgs",
                "title": "4 Kings",
                "division": "Historical books",
                "order": 11,
                "chapters": fourth_kings_stats["chapters"],
                "verses": fourth_kings_stats["verses"],
                "asset": "data/books/2Kgs.json",
                "assetGz": "data/books/2Kgs.json.gz",
            },
            {
                "osis": "1Chr",
                "title": "1 Paralipomenon",
                "division": "Historical books",
                "order": 12,
                "chapters": first_par_stats["chapters"],
                "verses": first_par_stats["verses"],
                "asset": "data/books/1Chr.json",
                "assetGz": "data/books/1Chr.json.gz",
            },
            {
                "osis": "2Chr",
                "title": "2 Paralipomenon",
                "division": "Historical books",
                "order": 13,
                "chapters": second_par_stats["chapters"],
                "verses": second_par_stats["verses"],
                "asset": "data/books/2Chr.json",
                "assetGz": "data/books/2Chr.json.gz",
            },
            {
                "osis": "Ezra",
                "title": "1 Esdras",
                "division": "Historical books",
                "order": 14,
                "chapters": first_esdras_stats["chapters"],
                "verses": first_esdras_stats["verses"],
                "asset": "data/books/Ezra.json",
                "assetGz": "data/books/Ezra.json.gz",
            },
            {
                "osis": "Neh",
                "title": "2 Esdras",
                "division": "Historical books",
                "order": 15,
                "chapters": second_esdras_stats["chapters"],
                "verses": second_esdras_stats["verses"],
                "asset": "data/books/Neh.json",
                "assetGz": "data/books/Neh.json.gz",
            },
            {
                "osis": "Tob",
                "title": "Tobias",
                "division": "Historical books",
                "order": 16,
                "chapters": tobit_stats["chapters"],
                "verses": tobit_stats["verses"],
                "asset": "data/books/Tob.json",
                "assetGz": "data/books/Tob.json.gz",
            },
            {
                "osis": "Jdt",
                "title": "Judith",
                "division": "Historical books",
                "order": 17,
                "chapters": judith_stats["chapters"],
                "verses": judith_stats["verses"],
                "asset": "data/books/Jdt.json",
                "assetGz": "data/books/Jdt.json.gz",
            },
            {
                "osis": "Esth",
                "title": "Esther",
                "division": "Historical books",
                "order": 18,
                "chapters": esther_stats["chapters"],
                "verses": esther_stats["verses"],
                "asset": "data/books/Esth.json",
                "assetGz": "data/books/Esth.json.gz",
            },
            {
                "osis": "Job",
                "title": "Job",
                "division": "Wisdom books",
                "order": 19,
                "chapters": job_stats["chapters"],
                "verses": job_stats["verses"],
                "asset": "data/books/Job.json",
                "assetGz": "data/books/Job.json.gz",
            },
            {
                "osis": "Ps",
                "title": "Psalms",
                "division": "Wisdom books",
                "order": 20,
                "chapters": ps_stats["chapters"],
                "verses": ps_stats["verses"],
                "asset": "data/books/Ps.json",
                "assetGz": "data/books/Ps.json.gz",
            },
            {
                "osis": "Prov",
                "title": "Proverbs",
                "division": "Wisdom books",
                "order": 21,
                "chapters": prov_stats["chapters"],
                "verses": prov_stats["verses"],
                "asset": "data/books/Prov.json",
                "assetGz": "data/books/Prov.json.gz",
            },
            {
                "osis": "Eccl",
                "title": "Ecclesiastes",
                "division": "Wisdom books",
                "order": 22,
                "chapters": eccl_stats["chapters"],
                "verses": eccl_stats["verses"],
                "asset": "data/books/Eccl.json",
                "assetGz": "data/books/Eccl.json.gz",
            },
            {
                "osis": "Song",
                "title": "Canticle of Canticles",
                "division": "Wisdom books",
                "order": 23,
                "chapters": song_stats["chapters"],
                "verses": song_stats["verses"],
                "asset": "data/books/Song.json",
                "assetGz": "data/books/Song.json.gz",
            },
            {
                "osis": "Wis",
                "title": "Wisdom",
                "division": "Wisdom books",
                "order": 24,
                "chapters": wis_stats["chapters"],
                "verses": wis_stats["verses"],
                "asset": "data/books/Wis.json",
                "assetGz": "data/books/Wis.json.gz",
            },
            {
                "osis": "Sir",
                "title": "Ecclesiasticus",
                "division": "Wisdom books",
                "order": 25,
                "chapters": sir_stats["chapters"],
                "verses": sir_stats["verses"],
                "asset": "data/books/Sir.json",
                "assetGz": "data/books/Sir.json.gz",
            },
            {
                "osis": "Isa",
                "title": "Isaias",
                "division": "Prophetic books",
                "order": 26,
                "chapters": isa_stats["chapters"],
                "verses": isa_stats["verses"],
                "asset": "data/books/Isa.json",
                "assetGz": "data/books/Isa.json.gz",
            },
            {
                "osis": "Jer",
                "title": "Jeremias",
                "division": "Prophetic books",
                "order": 27,
                "chapters": jer_stats["chapters"],
                "verses": jer_stats["verses"],
                "asset": "data/books/Jer.json",
                "assetGz": "data/books/Jer.json.gz",
            },
            {
                "osis": "Lam",
                "title": "Lamentations",
                "division": "Prophetic books",
                "order": 28,
                "chapters": lam_stats["chapters"],
                "verses": lam_stats["verses"],
                "asset": "data/books/Lam.json",
                "assetGz": "data/books/Lam.json.gz",
            },
            {
                "osis": "Bar",
                "title": "Baruch",
                "division": "Prophetic books",
                "order": 29,
                "chapters": bar_stats["chapters"],
                "verses": bar_stats["verses"],
                "asset": "data/books/Bar.json",
                "assetGz": "data/books/Bar.json.gz",
            },
            {
                "osis": "Ezek",
                "title": "Ezechiel",
                "division": "Prophetic books",
                "order": 30,
                "chapters": ezek_stats["chapters"],
                "verses": ezek_stats["verses"],
                "asset": "data/books/Ezek.json",
                "assetGz": "data/books/Ezek.json.gz",
            },
            {
                "osis": "Dan",
                "title": "Daniel",
                "division": "Prophetic books",
                "order": 31,
                "chapters": dan_stats["chapters"],
                "verses": dan_stats["verses"],
                "asset": "data/books/Dan.json",
                "assetGz": "data/books/Dan.json.gz",
            },
            {
                "osis": "Hos",
                "title": "Osee",
                "division": "Prophetic books",
                "order": 32,
                "chapters": hos_stats["chapters"],
                "verses": hos_stats["verses"],
                "asset": "data/books/Hos.json",
                "assetGz": "data/books/Hos.json.gz",
            },
            {
                "osis": "Joel",
                "title": "Joel",
                "division": "Prophetic books",
                "order": 33,
                "chapters": joel_stats["chapters"],
                "verses": joel_stats["verses"],
                "asset": "data/books/Joel.json",
                "assetGz": "data/books/Joel.json.gz",
            },
            {
                "osis": "Amos",
                "title": "Amos",
                "division": "Prophetic books",
                "order": 34,
                "chapters": amos_stats["chapters"],
                "verses": amos_stats["verses"],
                "asset": "data/books/Amos.json",
                "assetGz": "data/books/Amos.json.gz",
            },
            {
                "osis": "Obad",
                "title": "Abdias",
                "division": "Prophetic books",
                "order": 35,
                "chapters": obad_stats["chapters"],
                "verses": obad_stats["verses"],
                "asset": "data/books/Obad.json",
                "assetGz": "data/books/Obad.json.gz",
            },
            {
                "osis": "Jonah",
                "title": "Jonas",
                "division": "Prophetic books",
                "order": 36,
                "chapters": jonah_stats["chapters"],
                "verses": jonah_stats["verses"],
                "asset": "data/books/Jonah.json",
                "assetGz": "data/books/Jonah.json.gz",
            },
            {
                "osis": "Mic",
                "title": "Micheas",
                "division": "Prophetic books",
                "order": 37,
                "chapters": mic_stats["chapters"],
                "verses": mic_stats["verses"],
                "asset": "data/books/Mic.json",
                "assetGz": "data/books/Mic.json.gz",
            },
            {
                "osis": "Nah",
                "title": "Nahum",
                "division": "Prophetic books",
                "order": 38,
                "chapters": nah_stats["chapters"],
                "verses": nah_stats["verses"],
                "asset": "data/books/Nah.json",
                "assetGz": "data/books/Nah.json.gz",
            },
            {
                "osis": "Hab",
                "title": "Habacuc",
                "division": "Prophetic books",
                "order": 39,
                "chapters": hab_stats["chapters"],
                "verses": hab_stats["verses"],
                "asset": "data/books/Hab.json",
                "assetGz": "data/books/Hab.json.gz",
            },
            {
                "osis": "Zeph",
                "title": "Sophonias",
                "division": "Prophetic books",
                "order": 40,
                "chapters": zeph_stats["chapters"],
                "verses": zeph_stats["verses"],
                "asset": "data/books/Zeph.json",
                "assetGz": "data/books/Zeph.json.gz",
            },
            {
                "osis": "Hag",
                "title": "Aggeus",
                "division": "Prophetic books",
                "order": 41,
                "chapters": hag_stats["chapters"],
                "verses": hag_stats["verses"],
                "asset": "data/books/Hag.json",
                "assetGz": "data/books/Hag.json.gz",
            },
            {
                "osis": "Zech",
                "title": "Zacharias",
                "division": "Prophetic books",
                "order": 42,
                "chapters": zech_stats["chapters"],
                "verses": zech_stats["verses"],
                "asset": "data/books/Zech.json",
                "assetGz": "data/books/Zech.json.gz",
            },
            {
                "osis": "Mal",
                "title": "Malachias",
                "division": "Prophetic books",
                "order": 43,
                "chapters": mal_stats["chapters"],
                "verses": mal_stats["verses"],
                "asset": "data/books/Mal.json",
                "assetGz": "data/books/Mal.json.gz",
            },
            {
                "osis": "1Macc",
                "title": "1 Machabees",
                "division": "Historical books",
                "order": 44,
                "chapters": m1_stats["chapters"],
                "verses": m1_stats["verses"],
                "asset": "data/books/1Macc.json",
                "assetGz": "data/books/1Macc.json.gz",
            },
            {
                "osis": "2Macc",
                "title": "2 Machabees",
                "division": "Historical books",
                "order": 45,
                "chapters": m2_stats["chapters"],
                "verses": m2_stats["verses"],
                "asset": "data/books/2Macc.json",
                "assetGz": "data/books/2Macc.json.gz",
            },
            {
                "osis": "Matt",
                "title": "Matthew",
                "division": "Gospels",
                "order": 46,
                "chapters": matt_stats["chapters"],
                "verses": matt_stats["verses"],
                "asset": "data/books/Matt.json",
                "assetGz": "data/books/Matt.json.gz",
            },
            {
                "osis": "Mark",
                "title": "Mark",
                "division": "Gospels",
                "order": 47,
                "chapters": mark_stats["chapters"],
                "verses": mark_stats["verses"],
                "asset": "data/books/Mark.json",
                "assetGz": "data/books/Mark.json.gz",
            },
            {
                "osis": "Luke",
                "title": "Luke",
                "order": 48,
                "division": "Gospels",
                "chapters": luke_stats["chapters"],
                "verses": luke_stats["verses"],
                "asset": "data/books/Luke.json",
                "assetGz": "data/books/Luke.json.gz",
            },
            {
                "osis": "John",
                "title": "John",
                "order": 49,
                "division": "Gospels",
                "chapters": john_stats["chapters"],
                "verses": john_stats["verses"],
                "asset": "data/books/John.json",
                "assetGz": "data/books/John.json.gz",
            },
            {
                "osis": "Acts",
                "title": "Acts",
                "order": 50,
                "division": "Acts",
                "chapters": acts_stats["chapters"],
                "verses": acts_stats["verses"],
                "asset": "data/books/Acts.json",
                "assetGz": "data/books/Acts.json.gz",
            },
            {
                "osis": "Rom",
                "title": "Romans",
                "order": 51,
                "division": "Pauline Epistles",
                "chapters": romans_stats["chapters"],
                "verses": romans_stats["verses"],
                "asset": "data/books/Rom.json",
                "assetGz": "data/books/Rom.json.gz",
            },
            {
                "osis": "1Cor",
                "title": "1 Corinthians",
                "order": 52,
                "division": "Pauline Epistles",
                "chapters": first_cor_stats["chapters"],
                "verses": first_cor_stats["verses"],
                "asset": "data/books/1Cor.json",
                "assetGz": "data/books/1Cor.json.gz",
            },
            {
                "osis": "2Cor",
                "title": "2 Corinthians",
                "order": 53,
                "division": "Pauline Epistles",
                "chapters": second_cor_stats["chapters"],
                "verses": second_cor_stats["verses"],
                "asset": "data/books/2Cor.json",
                "assetGz": "data/books/2Cor.json.gz",
            },
            {
                "osis": "Gal",
                "title": "Galatians",
                "order": 54,
                "division": "Pauline Epistles",
                "chapters": galatians_stats["chapters"],
                "verses": galatians_stats["verses"],
                "asset": "data/books/Gal.json",
                "assetGz": "data/books/Gal.json.gz",
            },
            {
                "osis": "Eph",
                "title": "Ephesians",
                "division": "Pauline Epistles",
                "order": 55,
                "chapters": ephesians_stats["chapters"],
                "verses": ephesians_stats["verses"],
                "asset": "data/books/Eph.json",
                "assetGz": "data/books/Eph.json.gz",
            },
            {
                "osis": "Phil",
                "title": "Philippians",
                "division": "Pauline Epistles",
                "order": 56,
                "chapters": philippians_stats["chapters"],
                "verses": philippians_stats["verses"],
                "asset": "data/books/Phil.json",
                "assetGz": "data/books/Phil.json.gz",
            },
            {
                "osis": "Col",
                "title": "Colossians",
                "division": "Pauline Epistles",
                "order": 57,
                "chapters": colossians_stats["chapters"],
                "verses": colossians_stats["verses"],
                "asset": "data/books/Col.json",
                "assetGz": "data/books/Col.json.gz",
            },
            {
                "osis": "1Thess",
                "title": "1 Thessalonians",
                "division": "Pauline Epistles",
                "order": 58,
                "chapters": first_thess_stats["chapters"],
                "verses": first_thess_stats["verses"],
                "asset": "data/books/1Thess.json",
                "assetGz": "data/books/1Thess.json.gz",
            },
            {
                "osis": "2Thess",
                "title": "2 Thessalonians",
                "division": "Pauline Epistles",
                "order": 59,
                "chapters": second_thess_stats["chapters"],
                "verses": second_thess_stats["verses"],
                "asset": "data/books/2Thess.json",
                "assetGz": "data/books/2Thess.json.gz",
            },
            {
                "osis": "1Tim",
                "title": "1 Timothy",
                "division": "Pauline Epistles",
                "order": 60,
                "chapters": first_tim_stats["chapters"],
                "verses": first_tim_stats["verses"],
                "asset": "data/books/1Tim.json",
                "assetGz": "data/books/1Tim.json.gz",
            },
            {
                "osis": "2Tim",
                "title": "2 Timothy",
                "division": "Pauline Epistles",
                "order": 61,
                "chapters": second_tim_stats["chapters"],
                "verses": second_tim_stats["verses"],
                "asset": "data/books/2Tim.json",
                "assetGz": "data/books/2Tim.json.gz",
            },
            {
                "osis": "Titus",
                "title": "Titus",
                "division": "Pauline Epistles",
                "order": 62,
                "chapters": titus_stats["chapters"],
                "verses": titus_stats["verses"],
                "asset": "data/books/Titus.json",
                "assetGz": "data/books/Titus.json.gz",
            },
            {
                "osis": "Phlm",
                "title": "Philemon",
                "division": "Pauline Epistles",
                "order": 63,
                "chapters": philemon_stats["chapters"],
                "verses": philemon_stats["verses"],
                "asset": "data/books/Phlm.json",
                "assetGz": "data/books/Phlm.json.gz",
            },
            {
                "osis": "Heb",
                "title": "Hebrews",
                "division": "Pauline Epistles",
                "order": 64,
                "chapters": hebrews_stats["chapters"],
                "verses": hebrews_stats["verses"],
                "asset": "data/books/Heb.json",
                "assetGz": "data/books/Heb.json.gz",
            },
            {
                "osis": "Jas",
                "title": "James",
                "division": "Catholic Epistles",
                "order": 65,
                "chapters": james_stats["chapters"],
                "verses": james_stats["verses"],
                "asset": "data/books/Jas.json",
                "assetGz": "data/books/Jas.json.gz",
            },
            {
                "osis": "1Pet",
                "title": "1 Peter",
                "division": "Catholic Epistles",
                "order": 66,
                "chapters": first_pet_stats["chapters"],
                "verses": first_pet_stats["verses"],
                "asset": "data/books/1Pet.json",
                "assetGz": "data/books/1Pet.json.gz",
            },
            {
                "osis": "2Pet",
                "title": "2 Peter",
                "division": "Catholic Epistles",
                "order": 67,
                "chapters": second_pet_stats["chapters"],
                "verses": second_pet_stats["verses"],
                "asset": "data/books/2Pet.json",
                "assetGz": "data/books/2Pet.json.gz",
            },
            {
                "osis": "1John",
                "title": "1 John",
                "division": "Catholic Epistles",
                "order": 68,
                "chapters": first_john_stats["chapters"],
                "verses": first_john_stats["verses"],
                "asset": "data/books/1John.json",
                "assetGz": "data/books/1John.json.gz",
            },
            {
                "osis": "2John",
                "title": "2 John",
                "division": "Catholic Epistles",
                "order": 69,
                "chapters": second_john_stats["chapters"],
                "verses": second_john_stats["verses"],
                "asset": "data/books/2John.json",
                "assetGz": "data/books/2John.json.gz",
            },
            {
                "osis": "3John",
                "title": "3 John",
                "division": "Catholic Epistles",
                "order": 70,
                "chapters": third_john_stats["chapters"],
                "verses": third_john_stats["verses"],
                "asset": "data/books/3John.json",
                "assetGz": "data/books/3John.json.gz",
            },
            {
                "osis": "Jude",
                "title": "Jude",
                "division": "Catholic Epistles",
                "order": 71,
                "chapters": jude_stats["chapters"],
                "verses": jude_stats["verses"],
                "asset": "data/books/Jude.json",
                "assetGz": "data/books/Jude.json.gz",
            },
            {
                "osis": "Rev",
                "title": "Revelation",
                "division": "Apocalypse",
                "order": 72,
                "chapters": revelation_stats["chapters"],
                "verses": revelation_stats["verses"],
                "asset": "data/books/Rev.json",
                "assetGz": "data/books/Rev.json.gz",
            },
        ],
        "glossesAsset": "data/glosses.json",
        "glossesAssetGz": "data/glosses.json.gz",
        "totals": {
            "books": 1 + len(later_books),
            "verses": len(verses_out) + sum(b["verses"] for b in later_books),
            "glosses": len(gloss_ids),
            "glossHits": gloss_hits + sum(b["tokens"] - b["glossStubTokens"] for b in later_books),
            "glossCurated": gloss_curated + sum(b["curatedTokens"] for b in later_books),
            "glossStubs": gloss_stubs + sum(b["glossStubTokens"] for b in later_books),
            "phoneticPending": phonetic_pending + sum(b["phoneticPending"] for b in later_books),
            "englishGaps": len(meta_gaps) + sum(b["metaGaps"] for b in later_books),
        },
    }

    assert list(BOOK_VERSIONS) == [book["osis"] for book in catalog["books"]], list(BOOK_VERSIONS)
    assert PACK_VERSION == max(BOOK_VERSIONS.values(), key=pack_version_key), BOOK_VERSIONS
    douay_guard({"Gen": pack, "Exo": exodus_pack, "Lev": leviticus_pack, "Num": numbers_pack, "Deut": deuteronomy_pack, "Josh": joshua_pack, "Judg": judges_pack, "Ruth": ruth_pack, "1Sam": first_kings_pack, "2Sam": second_kings_pack, "1Kgs": third_kings_pack, "2Kgs": fourth_kings_pack, "1Chr": first_par_pack, "2Chr": second_par_pack, "Ezra": first_esdras_pack, "Neh": second_esdras_pack, "Tob": tobit_pack, "Jdt": judith_pack, "Esth": esther_pack, "Job": job_pack, "Ps": ps_pack, "Prov": prov_pack, "Eccl": eccl_pack, "Song": song_pack, "Wis": wis_pack, "Sir": sir_pack, "Isa": isa_pack, "Jer": jer_pack, "Lam": lam_pack, "Bar": bar_pack, "Ezek": ezek_pack, "Dan": dan_pack, "Hos": hos_pack, "Joel": joel_pack, "Amos": amos_pack, "Obad": obad_pack, "Jonah": jonah_pack, "Mic": mic_pack, "Nah": nah_pack, "Hab": hab_pack, "Zeph": zeph_pack, "Hag": hag_pack, "Zech": zech_pack, "Mal": mal_pack, "1Macc": m1_pack, "2Macc": m2_pack, "Matt": matt_pack, "Mark": mark_pack, "Luke": luke_pack, "John": john_pack, "Acts": acts_pack, "Rom": romans_pack, "1Cor": first_cor_pack, "2Cor": second_cor_pack, "Gal": galatians_pack, "Eph": ephesians_pack, "Phil": philippians_pack, "Col": colossians_pack, "1Thess": first_thess_pack, "2Thess": second_thess_pack, "1Tim": first_tim_pack, "2Tim": second_tim_pack, "Titus": titus_pack, "Phlm": philemon_pack, "Heb": hebrews_pack, "Jas": james_pack, "1Pet": first_pet_pack, "2Pet": second_pet_pack, "1John": first_john_pack, "2John": second_john_pack, "3John": third_john_pack, "Jude": jude_pack, "Rev": revelation_pack})
    user_notes.sanitize(gloss_ids, reviewed_notes)
    gloss_ids = dict(sorted(gloss_ids.items()))
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "books").mkdir(parents=True, exist_ok=True)
    TEST_RES.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    def write_json_gz(path: Path, obj):
        raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        with open(str(path) + ".gz", "wb") as out, gzip.GzipFile(
            filename="", mode="wb", compresslevel=9, fileobj=out, mtime=0
        ) as gz:
            gz.write(raw)

    write_json_gz(ASSETS / "books" / "Gen.json", pack)
    write_json_gz(ASSETS / "books" / "Exo.json", exodus_pack)
    write_json_gz(ASSETS / "books" / "Lev.json", leviticus_pack)
    write_json_gz(ASSETS / "books" / "Num.json", numbers_pack)
    write_json_gz(ASSETS / "books" / "Deut.json", deuteronomy_pack)
    write_json_gz(ASSETS / "books" / "Josh.json", joshua_pack)
    write_json_gz(ASSETS / "books" / "Judg.json", judges_pack)
    write_json_gz(ASSETS / "books" / "Ruth.json", ruth_pack)
    write_json_gz(ASSETS / "books" / "1Sam.json", first_kings_pack)
    write_json_gz(ASSETS / "books" / "2Sam.json", second_kings_pack)
    write_json_gz(ASSETS / "books" / "1Kgs.json", third_kings_pack)
    write_json_gz(ASSETS / "books" / "2Kgs.json", fourth_kings_pack)
    write_json_gz(ASSETS / "books" / "1Chr.json", first_par_pack)
    write_json_gz(ASSETS / "books" / "2Chr.json", second_par_pack)
    write_json_gz(ASSETS / "books" / "Ezra.json", first_esdras_pack)
    write_json_gz(ASSETS / "books" / "Neh.json", second_esdras_pack)
    write_json_gz(ASSETS / "books" / "Tob.json", tobit_pack)
    write_json_gz(ASSETS / "books" / "Jdt.json", judith_pack)
    write_json_gz(ASSETS / "books" / "Esth.json", esther_pack)
    write_json_gz(ASSETS / "books" / "Job.json", job_pack)
    write_json_gz(ASSETS / "books" / "Ps.json", ps_pack)
    write_json_gz(ASSETS / "books" / "Prov.json", prov_pack)
    write_json_gz(ASSETS / "books" / "Eccl.json", eccl_pack)
    write_json_gz(ASSETS / "books" / "Song.json", song_pack)
    write_json_gz(ASSETS / "books" / "Wis.json", wis_pack)
    write_json_gz(ASSETS / "books" / "Sir.json", sir_pack)
    write_json_gz(ASSETS / "books" / "Isa.json", isa_pack)
    write_json_gz(ASSETS / "books" / "Jer.json", jer_pack)
    write_json_gz(ASSETS / "books" / "Lam.json", lam_pack)
    write_json_gz(ASSETS / "books" / "Bar.json", bar_pack)
    write_json_gz(ASSETS / "books" / "Ezek.json", ezek_pack)
    write_json_gz(ASSETS / "books" / "Dan.json", dan_pack)
    write_json_gz(ASSETS / "books" / "Hos.json", hos_pack)
    write_json_gz(ASSETS / "books" / "Joel.json", joel_pack)
    write_json_gz(ASSETS / "books" / "Amos.json", amos_pack)
    write_json_gz(ASSETS / "books" / "Obad.json", obad_pack)
    write_json_gz(ASSETS / "books" / "Jonah.json", jonah_pack)
    write_json_gz(ASSETS / "books" / "Mic.json", mic_pack)
    write_json_gz(ASSETS / "books" / "Nah.json", nah_pack)
    write_json_gz(ASSETS / "books" / "Hab.json", hab_pack)
    write_json_gz(ASSETS / "books" / "Zeph.json", zeph_pack)
    write_json_gz(ASSETS / "books" / "Hag.json", hag_pack)
    write_json_gz(ASSETS / "books" / "Zech.json", zech_pack)
    write_json_gz(ASSETS / "books" / "Mal.json", mal_pack)
    write_json_gz(ASSETS / "books" / "1Macc.json", m1_pack)
    write_json_gz(ASSETS / "books" / "2Macc.json", m2_pack)
    write_json_gz(ASSETS / "books" / "Matt.json", matt_pack)
    write_json_gz(ASSETS / "books" / "Mark.json", mark_pack)
    write_json_gz(ASSETS / "books" / "Luke.json", luke_pack)
    write_json_gz(ASSETS / "books" / "John.json", john_pack)
    write_json_gz(ASSETS / "books" / "Acts.json", acts_pack)
    write_json_gz(ASSETS / "books" / "Rom.json", romans_pack)
    write_json_gz(ASSETS / "books" / "1Cor.json", first_cor_pack)
    write_json_gz(ASSETS / "books" / "2Cor.json", second_cor_pack)
    write_json_gz(ASSETS / "books" / "Gal.json", galatians_pack)
    write_json_gz(ASSETS / "books" / "Eph.json", ephesians_pack)
    write_json_gz(ASSETS / "books" / "Phil.json", philippians_pack)
    write_json_gz(ASSETS / "books" / "Col.json", colossians_pack)
    write_json_gz(ASSETS / "books" / "1Thess.json", first_thess_pack)
    write_json_gz(ASSETS / "books" / "2Thess.json", second_thess_pack)
    write_json_gz(ASSETS / "books" / "1Tim.json", first_tim_pack)
    write_json_gz(ASSETS / "books" / "2Tim.json", second_tim_pack)
    write_json_gz(ASSETS / "books" / "Titus.json", titus_pack)
    write_json_gz(ASSETS / "books" / "Phlm.json", philemon_pack)
    write_json_gz(ASSETS / "books" / "Heb.json", hebrews_pack)
    write_json_gz(ASSETS / "books" / "Jas.json", james_pack)
    write_json_gz(ASSETS / "books" / "1Pet.json", first_pet_pack)
    write_json_gz(ASSETS / "books" / "2Pet.json", second_pet_pack)
    write_json_gz(ASSETS / "books" / "1John.json", first_john_pack)
    write_json_gz(ASSETS / "books" / "2John.json", second_john_pack)
    write_json_gz(ASSETS / "books" / "3John.json", third_john_pack)
    write_json_gz(ASSETS / "books" / "Jude.json", jude_pack)
    write_json_gz(ASSETS / "books" / "Rev.json", revelation_pack)
    reject_gloss_control_characters(gloss_ids)
    gloss_map = gloss_ids
    write_json_gz(ASSETS / "glosses.json", gloss_map)
    (ASSETS / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    sample_verses = [v for v in verses_out if v["chapter"] <= 3]
    # Gen.4.9: sum / Dominus / mei / num / ubi / qui; Gen.1.3: lux / et
    for extra_id in (
        "Gen.4.9", "Gen.4.14", "Gen.19.18", "Gen.10.20", "Gen.35.12",  # enclitics + Wave4 ero
        # Wave 5 proper-name / false-friend anchors
        "Gen.6.13", "Gen.10.19", "Gen.10.24", "Gen.11.3", "Gen.11.27",
        "Gen.14.2", "Gen.14.18", "Gen.16.16", "Gen.17.15", "Gen.17.17",
        "Gen.25.30", "Gen.30.7", "Gen.38.3",
        # Wave 6 V-over-N mid-pack anchors
        "Gen.4.7", "Gen.4.10", "Gen.7.1", "Gen.9.9", "Gen.9.25",
        "Gen.12.16", "Gen.16.1", "Gen.24.14", "Gen.28.17", "Gen.39.13",
        "Gen.43.34", "Gen.2.20",
        # Wave 7 stub fills + Gen.4.23 Ada verse-context
        "Gen.4.19", "Gen.4.23", "Gen.12.5", "Gen.17.5", "Gen.25.25", "Gen.37.2",
        "Gen.41.45", "Gen.29.16",
        # Wave 8 facies faciō verse-context + Gen1–3 stub anchors
        "Gen.6.14", "Gen.6.15", "Gen.6.16", "Gen.18.25", "Gen.18.29",
        "Gen.20.13", "Gen.21.23", "Gen.47.29", "Gen.40.7",
        "Gen.2.2", "Gen.2.3", "Gen.2.7", "Gen.2.17", "Gen.2.24",
        "Gen.3.4", "Gen.3.5", "Gen.3.13", "Gen.3.15", "Gen.3.21", "Gen.3.24",
        "Gen.1.28", "Gen.4.6", "Gen.35.10", "Gen.6.9",
        # Wave 9 similis/ornatus/qua/Quare anchors (mostly in ch1–3 already)
        "Gen.2.1", "Gen.44.15",
        # Wave 12 os bone @29.14 + cheap Bela/venerit anchors
        "Gen.29.14", "Gen.36.32", "Gen.32.8",
        "Gen.36.2", "Gen.36.4", "Gen.36.10", "Gen.36.12", "Gen.36.16",
    ):
        extra = next((v for v in verses_out if v["id"] == extra_id), None)
        if extra and extra not in sample_verses:
            sample_verses.append(extra)
    sample_gloss_ids = set()
    for v in sample_verses:
        for w in v["words"]:
            if w.get("glossId"):
                sample_gloss_ids.add(w["glossId"])
    # Always ship curated defs into samples for unit-test regressions (even if unused in ch1-4).
    for ckey in CURATED_GLOSS_DEFS:
        sample_gloss_ids.add(f"curated:{ckey}")
        ensure_curated_gloss(ckey, gloss_ids)
    gloss_map = gloss_ids
    user_notes.sanitize(gloss_map, reviewed_notes)
    sample_pack = {
        "meta": pack["meta"],
        "chapters": [ch for ch in chapters if ch["chapter"] <= 4 or ch["chapter"] in (6, 7, 9, 10, 11, 12, 14, 16, 17, 18, 19, 20, 21, 24, 25, 28, 29, 30, 35, 37, 38, 39, 41, 43, 47)],
        "verses": sample_verses,
        "glosses": {gid: gloss_map[gid] for gid in sorted(sample_gloss_ids) if gid in gloss_map},
    }
    (TEST_RES / "pack_genesis_samples.json").write_text(
        json.dumps(sample_pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    must = [
        "est", "ait", "dixit", "dixitque", "genuit", "erat", "sunt", "eum", "te",
        "mihi", "vocavit", "vidit", "fecit", "fuit", "dei", "creavit", "fiat",
        "benedixit", "posuit", "vocavitque", "benedixitque",
        "et", "in", "ad", "de", "super", "qui", "mei", "mi", "ubi", "num",
        "vita", "vitae", "lux",
        "meus", "mea", "meum", "meis", "quis",
        "illud", "ille", "manum", "manus",
        "adam", "adae",
        "terra", "terram", "terrae", "terras", "terris",
        "caeli", "caelum", "dies", "die", "diem", "diei",
        "lucem", "aqua", "aquae", "aquas",
        "tenebrae", "tenebras", "faciem", "facie", "facies",
        "anima", "animam", "imaginem", "species", "speciem", "stellas",
        "tibi", "ei", "eos", "eis", "ea", "eas", "suas", "suum", "eam", "hoc", "vobis",
        "sit", "erunt", "essem", "esses", "esset", "sint",
        "sim", "sis", "simus", "sitis", "essent",
        "ero", "eris", "erit", "erimus", "eritis",
        "fuerit", "fuerint", "fuisset",
        "sara", "saram", "sarae", "sarai", "lot", "edom", "sex",
        "venit", "venite", "adamam", "adamae",
        "bala", "balam", "balae", "her", "sale", "salem",
        "domus", "domum", "domo", "domi", "locus", "locum", "loco",
        "servus", "servum", "servi", "pactum", "peccatum", "peccati",
        "vox", "vocem", "opus", "opere", "opera", "genus", "genere", "generis",
        "boves", "ancilla", "ancillam", "ancillas",
        "vestem", "vestibus", "pars", "partem", "nomen", "nomina", "nominibus",
        "porta", "portam", "potum",
        # Wave 7
        "suo", "suam", "suae", "suis", "sui", "suos", "sua",
        "tuus", "tua", "tuum", "tui", "tuo", "tuam", "tuae", "tuis",
        "quem", "quid", "quibus", "haec", "cui", "nos", "nobis", "se", "sibi", "vos", "his", "eorum",
        "dicens", "respondit", "tulit", "appellavit", "viventem", "unus", "duo",
        "joseph", "abraham", "isaac", "esau", "noe",
        "ada", "sella", "sellae",
        # Wave 8
        "subjicite", "dominamini", "dii", "requievit", "sanctificavit",
        "formavit", "inspiravit", "morieris", "moriemini", "decepit",
        "conteret", "relinquet", "adhaerebit", "induit", "ejecitque", "collocavit",
        "facies_make",
        "deditque", "da", "videns", "praeceperat", "facere", "audisset",
        "aedificavit", "multiplicabo", "concepit", "timere", "adoravit",
        "nolite", "flevit", "viditque", "praecepitque", "accepit", "suus",
        "mambre", "ephron", "simeon", "japheth", "seir", "agar", "abrahae",
        "lia", "liae", "abel", "heber", "thare", "gessen",
        # Wave 9
        "similis", "ornatus", "qua", "quae", "quare",
        # Wave 10
        "luminaria", "luminare", "humo", "comedit", "comedi", "me", "quod", "vero",
        "scientiae", "quartus", "secundum", "jumenta", "firmamentum", "quam",
        # Wave 11
        "maria", "habens", "habent", "tertius", "tertii", "signa", "annos", "grandia",
        "quintus", "sextus", "e", "rem", "uxori", "scientes", "sciens", "amborum",
        "abscondit", "dedit", "conceptus", "paries", "vivat", "flammeum",
        "firmamento", "quo",
        # Wave 12
        "feminam", "caro", "carne", "costam", "costis", "tigris", "vadit", "auram",
        "maledictus", "maledicta", "os_bone", "spiraculum", "divisit", "simile",
        "optimum", "agri", "uni", "una", "aperti", "volatile", "volatilia", "volatilibus",
        "eo", "juxta", "quocumque", "cumque", "omnia", "omnis", "omni",
        "cuncta", "cunctis", "cunctorum", "septimo", "secundus", "secundi",
        "nostram", "vestri", "replete", "factum", "facta", "factus",
        "enim", "adjutor", "pulchrum", "generationes", "pro_inplace", "dedi",
        "nascitur", "formatis", "lignum", "ligni", "ligno", "ligna", "lignorum", "lignis",
        "tunicas", "ne", "mulier", "mulierem", "mulieri", "virago", "bela", "venerit",
    ]
    must_still_stub = []
    for m in must:
        gid_c = f"curated:{m}"
        gid_s = f"stub:{m}"
        if gid_c not in gloss_ids and gid_s in gloss_ids:
            must_still_stub.append(m)

    stats = {
        "version": BOOK_VERSIONS["Gen"],
        "chapters": len(chapters),
        "verses": len(verses_out),
        "tokens": sum(len(v["words"]) for v in verses_out),
        "glossEntries": genesis_gloss_entries,
        "glossHits": gloss_hits,
        "glossCurated": gloss_curated,
        "glossStubs": gloss_stubs,
        "phoneticPending": phonetic_pending,
        "missingEnglish": sum(
            1
            for v in verses_out
            if v["english"]["text"].startswith("[English underlay missing")
        ),
        "metaGaps": len(meta_gaps),
        "mustListStillStub": must_still_stub,
    }
    (REPORTS / "pack_genesis.json").write_text(
        json.dumps(stats, indent=2) + "\n", encoding="utf-8"
    )
    (REPORTS / "pack_exodus.json").write_text(json.dumps(exodus_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_leviticus.json").write_text(json.dumps(leviticus_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_numbers.json").write_text(json.dumps(numbers_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_deuteronomy.json").write_text(json.dumps(deuteronomy_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_joshua.json").write_text(json.dumps(joshua_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_judges.json").write_text(json.dumps(judges_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_ruth.json").write_text(json.dumps(ruth_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_1kings.json").write_text(json.dumps(first_kings_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_2kings.json").write_text(json.dumps(second_kings_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_3kings.json").write_text(json.dumps(third_kings_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_4kings.json").write_text(json.dumps(fourth_kings_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_1paralipomenon.json").write_text(json.dumps(first_par_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_2paralipomenon.json").write_text(json.dumps(second_par_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_1esdras.json").write_text(json.dumps(first_esdras_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_2esdras.json").write_text(json.dumps(second_esdras_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_tobit.json").write_text(json.dumps(tobit_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_judith.json").write_text(json.dumps(judith_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_esther.json").write_text(json.dumps(esther_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_job.json").write_text(json.dumps(job_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_ps.json").write_text(json.dumps(ps_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_prov.json").write_text(json.dumps(prov_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_eccl.json").write_text(json.dumps(eccl_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_song.json").write_text(json.dumps(song_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_wis.json").write_text(json.dumps(wis_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_sir.json").write_text(json.dumps(sir_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_isa.json").write_text(json.dumps(isa_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_jer.json").write_text(json.dumps(jer_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_lam.json").write_text(json.dumps(lam_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_bar.json").write_text(json.dumps(bar_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_ezek.json").write_text(json.dumps(ezek_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_dan.json").write_text(json.dumps(dan_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_hos.json").write_text(json.dumps(hos_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_joel.json").write_text(json.dumps(joel_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_amos.json").write_text(json.dumps(amos_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_obad.json").write_text(json.dumps(obad_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_jonah.json").write_text(json.dumps(jonah_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_mic.json").write_text(json.dumps(mic_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_nah.json").write_text(json.dumps(nah_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_hab.json").write_text(json.dumps(hab_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_zeph.json").write_text(json.dumps(zeph_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_hag.json").write_text(json.dumps(hag_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_zech.json").write_text(json.dumps(zech_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_mal.json").write_text(json.dumps(mal_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_1macc.json").write_text(json.dumps(m1_stats, indent=2) + "\n", encoding="utf-8")
    (REPORTS / "pack_matt.json").write_text(
        json.dumps({"book": "Matt", **matt_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_mark.json").write_text(
        json.dumps({"book": "Mark", **mark_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_luke.json").write_text(
        json.dumps({"book": "Luke", **luke_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_john.json").write_text(
        json.dumps({"book": "John", **john_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_acts.json").write_text(
        json.dumps({"book": "Acts", **acts_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_romans.json").write_text(
        json.dumps({"book": "Rom", **romans_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_1cor.json").write_text(
        json.dumps({"book": "1Cor", **first_cor_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_2cor.json").write_text(
        json.dumps({"book": "2Cor", **second_cor_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_galatians.json").write_text(
        json.dumps({"book": "Gal", **galatians_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_ephesians.json").write_text(
        json.dumps({"book": "Eph", **ephesians_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_philippians.json").write_text(
        json.dumps({"book": "Phil", **philippians_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_colossians.json").write_text(
        json.dumps({"book": "Col", **colossians_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_1thess.json").write_text(
        json.dumps({"book": "1Thess", **first_thess_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_2thess.json").write_text(
        json.dumps({"book": "2Thess", **second_thess_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_1tim.json").write_text(
        json.dumps({"book": "1Tim", **first_tim_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_2tim.json").write_text(
        json.dumps({"book": "2Tim", **second_tim_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_titus.json").write_text(
        json.dumps({"book": "Titus", **titus_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_philemon.json").write_text(
        json.dumps({"book": "Phlm", **philemon_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_hebrews.json").write_text(
        json.dumps({"book": "Heb", **hebrews_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_james.json").write_text(
        json.dumps({"book": "Jas", **james_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_1peter.json").write_text(
        json.dumps({"book": "1Pet", **first_pet_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_2peter.json").write_text(
        json.dumps({"book": "2Pet", **second_pet_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_1john.json").write_text(
        json.dumps({"book": "1John", **first_john_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_2john.json").write_text(
        json.dumps({"book": "2John", **second_john_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_3john.json").write_text(
        json.dumps({"book": "3John", **third_john_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_jude.json").write_text(
        json.dumps({"book": "Jude", **jude_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_revelation.json").write_text(
        json.dumps({"book": "Rev", **revelation_stats, "glossCount": len(gloss_ids)}, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORTS / "pack_2macc.json").write_text(json.dumps(m2_stats, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(stats, indent=2))
    print(json.dumps(exodus_stats, indent=2))
    print(json.dumps(leviticus_stats, indent=2))
    print(json.dumps(numbers_stats, indent=2))
    print(json.dumps(deuteronomy_stats, indent=2))
    print("Assets written under", ASSETS)


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != HASH_SEED and not os.environ.get("PACK_KEEP_HASH_SEED"):
        os.execve(sys.executable, [sys.executable, *["-O"] * sys.flags.optimize, *sys.argv], {**os.environ, "PYTHONHASHSEED": HASH_SEED})
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT, help="repo-shaped directory to write the pack into")
    build(parser.parse_args().out.resolve())


if __name__ == "__main__":
    main()
