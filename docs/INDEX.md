# QuranWS word font index

By Quran.ws (https://quran.ws). One index for each mushaf: `hafs-kfgqpc-1441.json` / `.csv` and `hafs-kfgqpc-1405.json` / `.csv`.
The fonts have one file for each page (`quranws-1441-p001.woff2`, family `QuranWS 1441 P001`; `QuranWS 1405` likewise), in the weights Thin, ExtraLight, Light, Normal and Bold, and one character for each word.
The codes are those of the QCF page fonts of the Complex: `hafs-kfgqpc-1405` has the V1 codes (`code_v1`), `hafs-kfgqpc-1441` the V2 codes (`code_v2`, also the text of V4). See [QPC-COMPATIBILITY.md](QPC-COMPATIBILITY.md).
The 1405 fonts, like V1, give most codes a second code point below U+0100 with the same glyph; the index lists the first codes only.

For every page and every code (hexadecimal code point, in reading order) a row gives:

| field | meaning |
|---|---|
| code | the code point to set in the font of that page |
| kind | `word`; `half` (15:7:1 has two codes); `sign` (the second or third code of a word: a waqf or saktah sign, or in 1441 the line over the words of a prostration); `rub`; `sajdah`; `ayah` (the ayah number) |
| surah, ayah, word | place of the word in Hafs; `word` counts from 1 in the ayah. `rub` carries the word it opens, `sajdah` the word it follows. Empty for `ayah` |
| number | the number of the word in quran-text |
| line | line of the page, 1 to 15 |
| text | the word as quran-text writes it (`data/word-index.csv`, `rasm_uthmani`; for 72:16:1, two words written joined, `form_hafs`, and `number` is that of the first); for `ayah`, U+06DD and the number; for `rub` and `sajdah`, the mark |
| drawn | false where the code has an empty glyph: the code list has a code for a sign that this print does not have, or the line over a prostration is drawn whole by another code of the same page |
| joined | further words drawn by the same glyph |

Surah names and basmalahs are **not** in the fonts and have no code. Each page lists their lines under `headings`.

In JSON each code is an array in the order of `fields`. The schema is `word-font-index.schema.json`.
The text of the 1405 index is the Hafs text of quran-text; the waqf signs that the 1405 print places differ from it (see `data/print/hafs-1405.json` there).
