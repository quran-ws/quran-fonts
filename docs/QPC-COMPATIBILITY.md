# Replacing the QCF page fonts

Each mushaf of this repository takes the place of one set of page fonts of the King Fahd Complex (QCF, also called QPC fonts). Your text stays as it is. You change the font file.

| fonts here | replace | your text |
|---|---|---|
| `hafs-kfgqpc-1405` | QCF V1 | `code_v1` |
| `hafs-kfgqpc-1441` | QCF V2 | `code_v2` (V4 uses the same text) |

These fonts are not made, reviewed or endorsed by the Complex.

To set a page so that it matches the print: [LAYOUT.md](LAYOUT.md).

The font files of the Complex do not name the year of their print. [Quranic Universal Library](https://qul.tarteel.ai/resources/mushaf-layout) gives V1 as the 1405H print, V2 as the 1421H print and V4 as the 1441H print. `hafs-kfgqpc-1441` draws the 1441H print with the codes of V2: the pages are those of V2, some line breaks are not (below).

## Change the font file

```css
/* before: your copy of the V1 font of page 3 */
@font-face { font-family: "p003"; src: url("QCF/p003.woff2"); }

/* after */
@font-face { font-family: "p003"; src: url("https://cdn.quran.ws/fonts/quranws/v1.0.0/hafs-kfgqpc-1405/Normal/hafs-kfgqpc-1405-p003.woff2"); }
```

For V2 text use `hafs-kfgqpc-1441` and `hafs-kfgqpc-1441-p003.woff2`. Keep your own family names: the name inside the file does not matter to `@font-face`. A working example: [example/swap.html](../example/swap.html).

## One code for each word

The fonts keep every QPC code, so QPC text draws as before. They also add a few codes, from `E900`, where a QPC code holds two words of quran-text or two QPC codes hold one (13:37, 15:7, 72:16). A page set from `index/` uses the added codes; a page set from QPC text uses the old ones; both draw the same. See [INDEX.md](INDEX.md).

## What we measured

Against the 604 page fonts of V1 and of V2 as `static.qurancdn.com` serves them, and the word codes of `api.quran.com` (December 2026). `scripts/check-qpc.py` repeats the test on your copies.

| | 1405 against V1 | 1441 against V2 |
|---|---|---|
| codes of the text found | 88,246 of 88,246 | 88,186 of 88,186 |
| second codes below U+0100 | 88,233, same glyph as in V1 | V2 text does not use them |
| codes with an empty glyph here and a drawing there | none | 12: 11 pieces of the line over a prostration (another code of the page draws the whole line) and 19:38 |
| same page as the QCF text | 77,431 words (3 on another line) | every word (2,847 words on another line, on 125 pages) |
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

## What differs

- File size. A page of 1405 is 115 KB as woff2 on average (165 KB in Bold); V1 packed the same way is about 80 KB. A page of 1441 is 76 KB (77 KB in Bold); V2 packed the same way is about 200 KB. The outlines keep all their points.
- The drawing. These are other digital editions of the writing, so outlines, spacing inside a word and the design of the ayah marker differ.
- Line breaks. 1405: 3 words of 77,431 are on another line than in V1. 1441: every word is on the page V2 puts it on, but 2,847 words on 125 pages are on another line than in V2. A text laid out by `line_v2` keeps the lines of V2; `index/` gives the lines of the 1441H print.
- 19:38 (1441): V2 has one code (`FCD9`) for a sign that the 1441H print does not have. The code is here and its glyph is empty.
- Codes that the text of a page does not use are not here. These include the 16 ornaments `FC6A`-`FC79` and the placeholder boxes of V1.
- Surah names and basmalahs are in neither set of page fonts.
- V4 colours the letters for tajweed. These fonts have one colour. All codes of the V4 text are present, but the widths of V4 are not those of V2 or of these fonts.
- The vertical metrics of each page are copied from V1 or V2, scaled to our units per em. As in V1, some marks reach outside the Windows ascent and descent on many pages; do not clip a line to its box.
