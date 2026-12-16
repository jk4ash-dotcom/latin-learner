# Source pins

| Artifact | URL / path | Notes |
|----------|------------|-------|
| Vulgate USFX | https://raw.githubusercontent.com/seven1m/open-bibles/master/lat-clementine.usfx.xml | sha256 5da5f3c07fa6896d4a2b45f5f309c3ece43e554fd059b31b8ae3688bbd182baf. Genesis, Exodus, Leviticus, Numbers, Deuteronomy, Joshua and Judges extracts committed |
| Douay eng-dra | https://raw.githubusercontent.com/seven1m/open-bibles/579eaba256c674beb652991bd04ad941af829532/eng-dra.zefania.xml | sha256 01f54dbf2e626071324df220320cc19339a249fc7edd11b1567971ca90553e43. Upstream deleted this file on 2026-11-04 (commit 2a528f83); the pin is the commit before. Genesis, Exodus, Leviticus, Numbers, Deuteronomy, Joshua and Judges extracts committed |
| Douay drbo.org | https://www.drbo.org/chapter/01001.htm to 07021.htm (232 pages) | `vendor/drbo/drbo_douay.json`, sha256 733b88e6793cc82281c7e17ca7eee398b31a4d8bed9e475a1ea0bc76563d9ddb; page hashes in `docs/SOURCES.md` |
| Whitaker DICTLINE | https://raw.githubusercontent.com/mk270/whitakers-words/master/DICTLINE.GEN | Committed under `vendor/whitaker/` |

`tools/pipeline/extract_book_sources.py LATIN DOUAY BOOK_ID BNUMBER NAME` checks both full files against these sha256 values and writes the extracts. It reproduces the Genesis extracts byte for byte (`GEN 1 Genesis`); the Exodus extracts come from `EXO 2 Exodus` , the Leviticus extracts from `LEV 3 Leviticus` the Numbers extracts from `NUM 4 Numbers` the Deuteronomy extracts from `DEU 5 Deuteronomy` the Joshua extracts from `JOS 6 Joshua` and the Judges extracts from `JDG 7 Judges`.
