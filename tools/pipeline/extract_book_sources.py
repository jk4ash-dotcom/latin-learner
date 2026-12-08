#!/usr/bin/env python3
"""Cut one book out of the pinned full open-bibles files into vendor/open-bibles/.

Usage: extract_book_sources.py LATIN_USFX DOUAY_ZEFANIA BOOK_ID ZEFANIA_BNUMBER BOOK_NAME
The full files are checked against their pinned sha256 before anything is written.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VENDOR = ROOT / "vendor" / "open-bibles"
LATIN_SHA256 = "5da5f3c07fa6896d4a2b45f5f309c3ece43e554fd059b31b8ae3688bbd182baf"
DOUAY_SHA256 = "01f54dbf2e626071324df220320cc19339a249fc7edd11b1567971ca90553e43"


def pinned_bytes(path: Path, sha256: str) -> bytes:
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != sha256:
        sys.exit(f"{path}: sha256 {actual} is not the pinned {sha256}")
    return data


def latin_extract(full: bytes, book_id: str) -> bytes:
    start = full.index(f'<book id="{book_id}">'.encode())
    end = full.index(b"</book>", start) + len(b"</book>")
    return b'<?xml version="1.0" encoding="UTF-8"?>\n<usfx>\n' + full[start:end] + b"\n</usfx>\n"


def douay_extract(full: bytes, bnumber: int, name: str) -> bytes:
    full = full.replace(b"\r\n", b"\n")
    info_start = full.index(b"<INFORMATION>")
    info_end = full.index(b"</INFORMATION>") + len(b"</INFORMATION>")
    start = full.index(f'<BIBLEBOOK bnumber="{bnumber}"'.encode())
    end = full.index(b"</BIBLEBOOK>", start) + len(b"</BIBLEBOOK>")
    head = f'<?xml version="1.0" encoding="utf-8"?>\n<XMLBIBLE biblename="Douay Rheims ({name} extract)">\n'.encode()
    return head + full[info_start:info_end] + b"\n" + full[start:end] + b"\n</XMLBIBLE>\n"


def main() -> None:
    latin_path, douay_path, book_id, bnumber, name = sys.argv[1:6]
    latin = pinned_bytes(Path(latin_path), LATIN_SHA256)
    douay = pinned_bytes(Path(douay_path), DOUAY_SHA256)
    slug = name.lower()
    (VENDOR / f"lat-clementine-{slug}.usfx.xml").write_bytes(latin_extract(latin, book_id))
    (VENDOR / f"eng-dra-{slug}.zefania.xml").write_bytes(douay_extract(douay, int(bnumber), name))


if __name__ == "__main__":
    main()
