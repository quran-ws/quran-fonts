# Replacing the QCF page fonts

Each mushaf of this repository takes the place of one set of page fonts of the King Fahd Complex (QCF, also called QPC fonts). The codes of your text stay as they are.

- **In place of V1** you change the font file only.
- **In place of V2** you change the font file and take the line numbers of the 1441H print ([Lines](#lines)).

[See both fonts side by side](https://quran-ws.github.io/quran-fonts/example/compare.html).

| fonts here | replace | your text |
|---|---|---|
| `hafs-kfgqpc-1405` | QCF V1 | `code_v1` |
| `hafs-kfgqpc-1441` | QCF V2 | `code_v2` (V4 uses the same text) |

These fonts are not made, reviewed or endorsed by the Complex.

To set a page so that it matches the print: [LAYOUT.md](LAYOUT.md).

The font files of the Complex do not name the year of their print. [Quranic Universal Library](https://qul.tarteel.ai/resources/mushaf-layout) gives V1 as the 1405H print, V2 as the 1421H print and V4 as the 1441H print. `hafs-kfgqpc-1441` draws the 1441H print with the codes of V2: the pages are those of V2, many line ends are not ([Lines](#lines)).

## Change the font file

```css
/* before: your copy of the V1 font of page 3 */
@font-face { font-family: "p003"; src: url("QCF/p003.woff2"); }

/* after */
@font-face { font-family: "p003"; src: url("https://cdn.quran.ws/fonts/quranws/v1.0.0/hafs-kfgqpc-1405/Normal/hafs-kfgqpc-1405-p003.woff2"); }
```

For V2 text use `hafs-kfgqpc-1441` and `hafs-kfgqpc-1441-p003.woff2`, and take the line numbers as [Lines](#lines) says. Keep your own family names: the name inside the file does not matter to `@font-face`. A working example: [example/swap.html](../example/swap.html).

## One code for each word

The fonts keep every QPC code, so QPC text draws as before. They also add a few codes, from `E900`, where a QPC code holds two words of quran-text or two QPC codes hold one (13:37, 15:7, 72:16). A page set from `index/` uses the added codes; a page set from QPC text uses the old ones; both draw the same. See [INDEX.md](INDEX.md).

## What we measured

Against the 604 page fonts of V1 and of V2 as `static.qurancdn.com` serves them, and the word codes of `api.quran.com` (December 2026). `scripts/check-qpc.py` repeats the test on your copies.

| | 1405 against V1 | 1441 against V2 |
|---|---|---|
| codes of the text found | 88,246 of 88,246 | 88,186 of 88,186 |
| second codes below U+0100 | 88,233, same glyph as in V1 | V2 text does not use them |
| codes with an empty glyph here and a drawing there | none | 12: 11 pieces of the line over a prostration (another code of the page draws the whole line) and 19:38 |
| same page as the QCF text | every word | every word |
| width of a line, ours over QCF (median) | 1.000 (0.985 to 1.011) | 1.000; the 7,196 lines that hold the same words as ours: 7,194 within 3% |
| advance of a code (median of a page) | 0.982 | 1.001 |
| height of a word (median of a page) | 1.027 | 0.985 |
| bottom of a word, in ems above QCF | -0.014 | -0.066 |

### Every code shows its word

For each code, we compared the word that `api.quran.com` gives it with the word our glyph was cut from, as `index/` names it (surah, ayah, word, and ayah mark or word).

| | codes compared | surah, ayah and kind equal | word number differs | of these, not explained by the way words are counted |
|---|---|---|---|---|
| 1405 | 88,246 | 88,246 | 39 | 0 |
| 1441 | 88,186 | 88,186 | 41 | 1 |

The numbers differ in five ayahs, because the two sources count one pair of words differently. The numbers of the later words of the ayah then move by one. Every such code is listed in [QPC-word-keys.tsv](QPC-word-keys.tsv).

| ayah | words | in `api.quran.com` | in quran-text |
|---|---|---|---|
| 2:181, 8:6, 13:37 | بعد ما | one | two |
| 37:130 | إل ياسين | one | two |
| 15:7 | لو ما | two | one |

The one other case is in 1441, 40:77 (`FCCA`): `api.quran.com` gives the waqf sign to ٱللَّهِ (word 4), and it stands after حَقٌّ (word 5). The glyph draws the sign that V2 draws at this code.

The vertical metrics of all 604 pages equal those of the QCF font in ems (to one font unit), and all five weights have the same codes and advances.

Each page of 1441 has 1,859 units per em, so that a line is as wide as in V2. Pages 1 and 2, which V2 sets larger, have 1,597 and 1,600. No outline is rounded or moved.

## Set words apart, or turn kerning off

All 604 V2 fonts have a kerning table. On 554 pages it moves the first glyph of the page (`FC41`) 0.246 em onto the next word, so two words overlap (page 122, «وما لنا»). One `<span>` for each word does not stop it: Chrome and Firefox shape across spans. Give each word its own box, or turn kerning off:

```css
.word { display: inline-block; }   /* one box for each word */
.line { font-kerning: none; }      /* or no kerning at all */
```

Our fonts have no kerning, and V1 has none. Set the two fonts the same way when you compare them.

## Lines

Measured on 31 December 2026 in Chrome 156 and Firefox 155 (headless, on Linux): all 604 pages, the same HTML and CSS with only the font address changed, with one run of text for each line, one box for each word, and the space shared between words. A line "leaves the limit" when it is more than 3 % wider or narrower. The row for `index/` is computed by `scripts/check-lines.py` from the advances of the fonts, which give the widths that the browsers lay out.

| text | font | lines | lines that leave the limit |
|---|---|---|---|
| `code_v1` on `line_v1` | `hafs-kfgqpc-1405` | 8,820 | 0 (98.5 % to 101.1 % of the V1 line) |
| `code_v2` on `line_v2` | `hafs-kfgqpc-1441` | 8,820 | 1,384 (80 % to 138 % of the V2 line) |
| `code_v2` on the lines of `index/` | `hafs-kfgqpc-1441` | 8,820 | 0 |
| `code_v2` on the lines of V4 | `hafs-kfgqpc-1441` | 8,820 | 4 (at most 4.1 %) |

For the last two rows a line is compared with the width of its page (the median line of V2 on that page).

`line_v2` differs from the lines of the 1441H print in 1,641 of 8,820 lines: 2,848 words on 126 pages, and 736 ayah marks (together 3,584 on 378 pages). The pages are the same. With `line_v2`, the ink of a word meets the line below more than in V2 in one place (page 140); with the lines of V4 it does so nowhere, and nowhere does it meet the next word more than in V2.

The V4 lines differ from the print at two words:

| word | page | 1441H print and `index/` | V4 data |
|---|---|---|---|
| 4:91:9 مَا | 92 | end of line 12 | start of line 13 |
| 13:37:8 بَعۡدَ مَا (one QPC word, two codes) | 254 | بَعۡدَ ends line 6, مَا starts line 7 | both on line 6 |

To get the V4 line numbers, ask `api.qurancdn.com/api/qdc/verses/by_page/N?words=true&mushaf=19`. `api.quran.com/api/v4` ignores `mushaf` and gives the lines of V2.

`scripts/check-lines.py` repeats the widths of the first three rows from the advances of the fonts, and fails when a line leaves the limit. It fetches the QCF fonts from the public addresses of Quran Foundation; this repository holds none of them. It does not look at ink.

## What differs

- File size. A page of 1405 is 115 KB as woff2 on average (165 KB in Bold); V1 packed the same way is about 80 KB. A page of 1441 is 76 KB (77 KB in Bold); V2 packed the same way is about 200 KB. The outlines keep all their points.
- The drawing. These are other digital editions of the writing, so outlines, spacing inside a word and the design of the ayah marker differ.
- Line ends. 1405: 3 words are on another line than in V1. 1441: see [Lines](#lines).
- 19:38 (1441): V2 has one code (`FCD9`) for a sign that the 1441H print does not have. The code is here and its glyph is empty.
- Codes that the text of a page does not use are not here. These include the 16 ornaments `FC6A`-`FC79` and the placeholder boxes of V1.
- Surah names and basmalahs are in neither set of page fonts.
- V4 colours the letters for tajweed. These fonts have one colour. All codes of the V4 text are present, but the widths of V4 are not those of V2 or of these fonts.
- The vertical metrics of each page are copied from V1 or V2, scaled to our units per em. As in V1, some marks reach outside the Windows ascent and descent on many pages; do not clip a line to its box.
