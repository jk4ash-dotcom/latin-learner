#!/usr/bin/env python3
"""Extract the Douay-Rheims verses of Genesis to 4 Kings from saved drbo.org chapter pages.

Usage: extract_drbo_douay.py PAGES_DIR OUT_JSON
PAGES_DIR holds the pages as https://www.drbo.org/chapter/BBCCC.htm saves them (01001.htm ... 12025.htm).
Chapter notes (<p class=note>) are dropped; verse text is unescaped and its whitespace collapsed."""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

BOOKS = (("Gen", 1, 50), ("Exo", 2, 40), ("Lev", 3, 27), ("Num", 4, 36), ("Deut", 5, 34), ("Josh", 6, 24), ("Judg", 7, 21), ("Ruth", 8, 4), ("1Sam", 9, 31), ("2Sam", 10, 24), ("1Kgs", 11, 22), ("2Kgs", 12, 25), ("1Chr", 13, 29), ("2Chr", 14, 36), ("Ezra", 15, 10), ("Neh", 16, 13), ("Tob", 17, 14), ("Jdt", 18, 16), ("Esth", 19, 16), ("Job", 20, 42), ("Ps", 21, 150), ("Prov", 22, 31), ("Eccl", 23, 12), ("Song", 24, 8), ("Wis", 25, 19), ("Sir", 26, 51), ("Isa", 27, 66), ("Jer", 28, 52), ("Lam", 29, 5), ("Bar", 30, 6), ("Ezek", 31, 48), ("Dan", 32, 14), ("Hos", 33, 14), ("Joel", 34, 3), ("Amos", 35, 9), ("Obad", 36, 1), ("Jonah", 37, 4), ("Mic", 38, 7), ("Nah", 39, 3), ("Hab", 40, 3), ("Zeph", 41, 3), ("Hag", 42, 2), ("Zech", 43, 14), ("Mal", 44, 4), ("1Macc", 45, 16), ("2Macc", 46, 15), ("Matt", 47, 28), ("Mark", 48, 16), ("Luke", 49, 24), ("John", 50, 21), ("Acts", 51, 28), ("Rom", 52, 16), ("1Cor", 53, 16), ("2Cor", 54, 13), ("Gal", 55, 6), ("Eph", 56, 6), ("Phil", 57, 4), ("Col", 58, 4), ("1Thess", 59, 5), ("2Thess", 60, 3), ("1Tim", 61, 6), ("2Tim", 62, 4), ("Titus", 63, 3), ("Phlm", 64, 1), ("Heb", 65, 13), ("Jas", 66, 5), ("1Pet", 67, 5), ("2Pet", 68, 3), ("1John", 69, 5), ("2John", 70, 1), ("3John", 71, 1), ("Jude", 72, 1), ("Rev", 73, 22))
VERSE = re.compile(r'<a class=vn [^>]*l=(\d+)-#x">.*?</a>', re.S)


def url(number: int, chapter: int) -> str:
    return f"https://www.drbo.org/chapter/{number:02d}{chapter:03d}.htm"


def chapter_verses(page: str) -> dict[int, str]:
    page = re.sub(r"<p class=(?:note|k888|k999)>.*?</p>", " ", page, flags=re.S)
    start = page.find("<td class=textarea")
    body = page[start:page.find("</table>", start)]
    parts = VERSE.split(body)
    verses = {}
    for k in range(1, len(parts), 2):
        text = html.unescape(re.sub(r"<[^>]+>", "", parts[k + 1])).replace("\xa0", " ")
        number = int(parts[k])
        assert number not in verses, number
        verses[number] = re.sub(r"\s+", " ", text).strip()
    return verses


PIN_PATH = Path(__file__).resolve().parents[2] / "vendor" / "drbo" / "drbo_douay.json"
PINNED_PAGES: dict[str, str] = json.loads(PIN_PATH.read_text(encoding="utf-8"))["pages"] if PIN_PATH.is_file() else {}


def page_sha256(raw: bytes, pinned: str | None) -> str:
    digest = hashlib.sha256(raw).hexdigest()
    if digest != pinned:
        without_bom = hashlib.sha256(raw.removeprefix(b"\xef\xbb\xbf")).hexdigest()
        if without_bom == pinned:
            return without_bom
    return digest


def extract(pages_dir: Path) -> dict:
    pages, verses = {}, {}
    for book, number, chapters in BOOKS:
        for chapter in range(1, chapters + 1):
            raw = (pages_dir / f"{number:02d}{chapter:03d}.htm").read_bytes()
            pinned = PINNED_PAGES.get(url(number, chapter))
            pages[url(number, chapter)] = page_sha256(raw, pinned)
            found = chapter_verses(raw.decode("utf-8"))
            expected_nums = (
                list(range(1, 22)) + list(range(101, 119)) if (book, chapter) == ("Ps", 9) else
                list(range(10, 20)) if (book, chapter) == ("Ps", 115) else
                list(range(12, 21)) if (book, chapter) == ("Ps", 147) else
                list(range(1, len(found) + 1))
            )
            assert list(found) == expected_nums, (book, chapter)
            for verse, text in found.items():
                assert text, (book, chapter, verse)
                verses[f"{book}.{chapter}.{verse}"] = text
    return {"pages": pages, "verses": verses}


def main() -> None:
    pages_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(extract(pages_dir), ensure_ascii=False, indent=0) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
