# QuranWS word font index

By Quran.ws (https://quran.ws). One index for each mushaf: `hafs-kfgqpc-1441.json` / `.csv` and `hafs-kfgqpc-1405.json` / `.csv`.
The fonts have one file for each page (`quranws-1441-p001.woff2`, family `QuranWS 1441 P001`; `QuranWS 1405` likewise), in the weights Light, Normal and Bold, and one character for each word.
As in the V1 fonts of the Complex, most codes also have a second code point below U+0100 that gives the same glyph; the index lists the first codes only.

For every page and every code (hexadecimal code point, `FB51` onwards, in reading order) a row gives:

| field | meaning |
|---|---|
| code | the code point to set in the font of that page |
| kind | `word`; `half` (15:7:1 has two codes); `sign` (the second or third code of a word: a waqf or saktah sign); `rub`; `sajdah`; `ayah` (the ayah number) |
| surah, ayah, word | place of the word in Hafs; `word` counts from 1 in the ayah. `rub` carries the word it opens, `sajdah` the word it follows. Empty for `ayah` |
| number | the number of the word in quran-text |
| line | line of the page, 1 to 15 |
| text | the word as quran-text writes it (`data/word-index.csv`, `rasm_uthmani`; for 72:16:1, two words written joined, `form_hafs`, and `number` is that of the first); for `ayah`, U+06DD and the number; for `rub` and `sajdah`, the mark |
| drawn | false where the code has an empty glyph: the code list has a code for a sign that this print does not have |
| joined | further words drawn by the same glyph |

**One V1 code for two words on two lines (1441, page 254).** The V1 code `FB8F` draws 13:37:8 and 13:37:9, which this print puts on two different lines.
The fonts keep it for text set in V1 codes, and it draws the two words side by side. To set the page as printed use instead `E000` (13:37:8, line 6) and
`E001` (13:37:9, line 7); their rows are in `codes`. The page's `v1` list (CSV: the row of kind `v1`) says that `FB8F` covers both. The same holds in every weight.

Surah names and basmalahs are **not** in the fonts and have no code. Each page lists their lines under `headings`.

In JSON each code is an array in the order of `fields`. The schema is `word-font-index.schema.json`.
The text of the 1405 index is the Hafs text of quran-text; the waqf signs that the 1405 print places differ from it (see `data/print/hafs-1405.json` there).
