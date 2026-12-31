# Word font index

By Quran.ws (https://quran.ws). One index for each mushaf: `hafs-kfgqpc-1441.json` / `.csv` and `hafs-kfgqpc-1405.json` / `.csv`.
The fonts have one file for each page (`hafs-kfgqpc-1441-p001.woff2`), in the weights Thin, ExtraLight, Light, Normal and Bold.

**Every word of quran-text has exactly one code.** `codes` is what you draw: the rows of a page, in reading order, give each word once.

The codes are those of the QPC (QCF) page fonts of the Complex (`code_v1` for 1405, `code_v2` for 1441), with a few added where QPC has one code for two words or two codes for one. Those QPC codes stay in the fonts for QPC text, and are listed apart under `qpc_only`. **Do not draw them from the index:** they would draw a word twice.

| added code | word | in place of the QPC code(s) | mushaf |
|---|---|---|---|
| `E900` | 13:37:8 بَعۡدَ | `FB8F` (both words) | 1405 |
| `E901` | 13:37:9 مَا | `FB8F` | 1405 |
| `E902` | 15:7:1 لَّوۡمَا | `FB84` `FB85` / `FC74` `FC75` | both |
| `E903` | 72:16:1 وَأَن | `FB63` / `FC53` (both words) | both |
| `E904` | 72:16:1 لَّوِ | `FB63` / `FC53` | both |

The range from `E900` is used by no page font of QPC V1, V2 or V4. The added codes set in a row draw the same ink, with the same advance, as the QPC codes they stand for. quran-text has two words at 72:16:1, which Hafs writes joined (وَأَلَّوِ): `E903` draws the first part of the written word and `E904` the second; both rows carry `word` 1.

The 1405 fonts, like V1, give most codes a second code point below U+0100 with the same glyph; the index lists the first codes only.

For every code of `codes` (hexadecimal code point) a row gives:

| field | meaning |
|---|---|
| code | the code point to set in the font of that page |
| kind | `word`; `sign` (a further code of a word: a waqf or saktah sign, or in 1441 the line over the words of a prostration); `rub`; `sajdah`; `ayah` (the ayah number) |
| surah, ayah, word | place of the word in Hafs; `word` counts from 1 in the ayah. `rub` carries the word it opens, `sajdah` the word it follows. Empty for `ayah` |
| number | the number of the word in quran-text (`data/word-index.csv`); one `word` row for each number |
| line | line of the page, 1 to 15 |
| text | the word as quran-text writes it (`rasm_uthmani`); for `ayah`, U+06DD and the number; for `rub` and `sajdah`, the mark |
| drawn | false where the code has an empty glyph: the code list has a code for a sign that this print does not have, or the line over a prostration is drawn whole by another code of the same page |

Surah names and basmalahs are **not** in the fonts and have no code. Each page lists their lines under `headings`.

In JSON each code is an array in the order of `fields`. The schema is `word-font-index.schema.json`. `qpc_only` lists `{"codes": [...], "same_as": [...]}`. In the CSV those codes are rows of kind `qpc_only` with the column `same_as`; the last column names the author.

## Printed lines in one small file

`index/hafs-kfgqpc-1441-lines.json` gives, for each page, the printed lines of the 1441H print and the QCF V2 codes on each: `pages[page - 1]` is a list of `[line, codes]`. An app that keeps `code_v2` takes its line numbers from it ([README.md](../README.md#v2-change-the-font-file-and-the-line-numbers)). `scripts/lines.py` makes it from `hafs-kfgqpc-1441.json`.

## Exact line positions

A page set from the index needs `direction: rtl; unicode-bidi: bidi-override`: the added codes are private-use characters ([LAYOUT.md](LAYOUT.md)).

`hafs-kfgqpc-<year>-layout.json` gives, for each page, the font size and for each line its right edge and baseline, as shares of the page width, and the box of each surah name and basmalah. The fields are in [LAYOUT.md](LAYOUT.md).
The text of the 1405 index is the Hafs text of quran-text; the waqf signs that the 1405 print places differ from it (see `data/print/hafs-1405.json` there).

## Names

One name for family and file, the mushaf id of quran-text and the page: `hafs-kfgqpc-1441-p003` is the family and `hafs-kfgqpc-1441-p003.woff2` the file. The weight is the folder and `font-weight`. PostScript name: the family, a hyphen, the weight. Old applications that read name ID 1 see `... Thin`, `... XLight` and `... Light` as families of their own.
