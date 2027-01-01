# Set a page so that it matches the print

The fonts hold the spacing of the print: put the codes of a line one after another and the words stand where the print has them. This is the same method as with the QCF (QPC) page fonts.

There are two ways. The simple rule below is good for most uses. To match the print exactly, use the positions of [each line](#exact-lines).

## The rule

1. One block for each printed line. `index/` gives the line of each code.
2. Join the codes of a line with **no white space** between them.
3. Do not let the line wrap (`white-space: nowrap`).
4. Centre each line. Do not justify it.
5. Set no `letter-spacing` and no `word-spacing`.
6. Get the font size from the width of the page, not the page from the font size.
7. Keep one line pitch: **1.714 em** for 1441, **1.50 em** for 1405 (page 3 of 1405: 1.44 em).

| | 1405 | 1441 |
|---|---|---|
| font size = page width ÷ | 15.4 | 16.5 |
| widest line, in em (a column must hold it) | 15.1 | 15.8 |
| line pitch, in em | 1.50 | 1.714 |

"Page width" is the width of the page box of the vector page (345 × 550 units), margins included.

## Minimal example

```html
<!doctype html>
<meta charset="utf-8">
<style>
  @font-face { font-family: "hafs-kfgqpc-1441-p003"; src: url("https://cdn.quran.ws/fonts/quranws/v1.0.1/hafs-kfgqpc-1441/Normal/hafs-kfgqpc-1441-p003.woff2"); }
  .page { --w: min(100vw, 600px); width: var(--w); font-family: "hafs-kfgqpc-1441-p003"; font-size: calc(var(--w) / 16.5); }
  .line { height: 1.714em; line-height: 1.714em; white-space: nowrap; text-align: center; direction: rtl; unicode-bidi: bidi-override; }
</style>
<div class="page">
  <div class="line">&#xFC41;&#xFC42;&#xFC43;&#xFC44;&#xFC45;&#xFC46;&#xFC47;&#xFC48;&#xFC49;</div>
  <!-- one div for each of the 15 lines; an empty div holds the place of a surah name or a basmalah -->
</div>
```

`unicode-bidi: bidi-override` is needed: the codes that Quran.ws added (U+E900 to U+E904) are private-use characters, which a browser would otherwise set from left to right, so two of them in a row would change places. QPC text is not affected.

For 1405 use its font, `/ 15.4` and `1.5em`. You can put each code in its own `<span>` (to colour or select a word), but write the spans with no white space between them.

A full page from `index/`: [`example/`](../example/index.html).

## Exact lines

In the print, the lines of 1405 do not stand on an even grid, a few short lines are off the centre, and the font size that fits the page box changes from page to page. `index/hafs-kfgqpc-<year>-layout.json` gives what the simple rule leaves out:

```json
{"page": 50, "font_size": 0.060514,
 "lines": [[3, 0.973712, 0.300364], ...],
 "headings": [[1, "surah-name", 3, 0.3787, 0.02981, 0.23453, 0.08071], ...]}
```

All numbers are shares of the page width. The page is 1 wide and `page_height` (1.594203) high.

- `font_size`: the size for this page.
- `lines`: line number, right edge of the line, baseline.
- `dy` (1405 only, and only where needed): ayah marker code to the distance, downwards, at which the print sets that marker from where the glyph puts it. Shift the marker by it.
- `headings`: line, `surah-name` or `basmalah`, surah, then left, top, width and height of its box in the print. They are not in the fonts: draw your own in the box.

Set this way, the centre of every word is within 0.13% of the page width of its place in the published vector page (all 604 pages of both, compared by the box of each word). In 1405 the glyph of an ayah marker stands at one height above the baseline and the print varies it, by up to 0.9% of the page width: apply `dy` to match the print. Use the layout file and the fonts of the same version: `dy` is measured from where the glyph of that version puts the marker.

SVG places text by its baseline, so the result does not depend on how a platform reads the vertical metrics:

```html
<svg id="page" viewBox="0 0 1000 1594.203" style="width: 100%"></svg>
<script>
const base = "https://cdn.quran.ws/fonts/quranws/v1.0.1/", id = "hafs-kfgqpc-1441", n = 3;
const family = `${id}-p${String(n).padStart(3, "0")}`;
Promise.all(["", "-layout"].map(k => fetch(`${base}index/${id}${k}.json`).then(r => r.json()))).then(([index, layout]) => {
  const page = index.pages[n - 1], at = layout.pages[n - 1], svg = document.getElementById("page");
  for (const [line, right, baseline] of at.lines) {
    const t = document.createElementNS("http://www.w3.org/2000/svg", "text");
    t.setAttribute("x", right * 1000);
    t.setAttribute("y", baseline * 1000);
    t.setAttribute("direction", "rtl");
    t.setAttribute("unicode-bidi", "bidi-override");
    t.setAttribute("font-family", family);
    t.setAttribute("font-size", at.font_size * 1000);
    let shift = 0;
    for (const r of page.codes.filter(r => r[6] === line)) {      // one tspan a code; dy places an ayah marker (1405)
      const s = document.createElementNS("http://www.w3.org/2000/svg", "tspan"), dy = ((at.dy || {})[r[0]] || 0) * 1000;
      s.setAttribute("dy", dy - shift);
      s.textContent = String.fromCodePoint(parseInt(r[0], 16));
      shift = dy;
      t.appendChild(s);
    }
    svg.appendChild(t);
  }
});
</script>
```

The page needs the style sheet `css/hafs-kfgqpc-1441.css`, which declares the families. A working page: [`example/exact.html`](../example/exact.html).

## Surah names and basmalahs

They are not in the fonts. Each takes one line of the page. `index/` gives the line of each in `headings`. Keep that line empty and draw the name or the basmalah there.

## Pages 1 and 2, and short lines

Pages 1 and 2 have fewer lines, each with its own width. Set them the same way: one block for each line, centred. We did not compare their vertical place on the page.

A few lines at the ends of surahs are shorter than the column. The print centres them too:

- 1441, 17 lines (page:line): 255:2, 528:9, 534:6, 545:6, 586:1, 593:2, 594:5, 600:10, 602:5, 602:11, 602:15, 603:10, 603:15, 604:4, 604:9, 604:14, 604:15.
- 1405: 600:9, 602:5, 602:15, 603:10, 604:9, 604:14, 604:15.

## Common mistakes

Widths measured on the first line of page 122, the same in Chrome 156 and Firefox 155.

| mistake | effect |
|---|---|
| spans on separate lines of the HTML, or a space between codes | the line grows: 1405 from 14.03 em to 14.39 em, 1441 from 15.55 em to 17.33 em |
| `text-align: justify`, or `flex` with `space-between`, in a wider box | the gaps between words stretch: not the print |
| lines aligned to one side | short lines stand in the wrong place; lines of 1405 differ a little in width, so their ends do not meet either |
| wrapping left to the browser | the lines are not the lines of the print |
| a fixed font size in a narrower box | the line overflows |
| `line-height: normal` | the line pitch is not that of the print |

Kerning and ligature settings change nothing: the fonts have no kerning and no ligature tables.

## Words that cross: do not clip a word

In the print, the end of one word can reach over the start of the next. The fonts keep this. About one pair of neighbouring codes in five overlaps in its boxes. The ink of two codes crosses in this many of the 79,426 pairs:

| | Thin | ExtraLight | Light | Normal | Bold |
|---|---|---|---|---|---|
| 1405 | 67 | 69 | 71 | 81 | 85 |
| 1441 | 0 | 0 | 0 | 0 | 0 |

So:

- Do not clip a word to its box: no `overflow: hidden` on a word, no clipped `inline-block`, no separate canvas for each word at the width of its advance.
- Do not clip a line to its box either: some marks reach above the ascent or below the descent.
- To highlight words, draw the highlight behind the whole line of text. A background on one word paints over the ink of its neighbour.
- Colour words with solid colours. With `opacity` or a transparent colour, the place where two words cross shows darker.
- Take the hit area of a word from its advance (the box of its `<span>`), not from its ink.

## Where V2 text differs

Do not lay out 1441 by `line_v2`: 1,641 of its 8,820 lines differ from the 1441H print (2,848 words on 126 pages, and 736 ayah marks). Take the lines from `index/`; `index/hafs-kfgqpc-1441-lines.json` is the small file for this. See [QPC-COMPATIBILITY.md](QPC-COMPATIBILITY.md).

## Other platforms

The rule is the same: one text object for each line, no spaces, no wrap, centred, no added spacing, size from the page width. **We did not test these.**

- Android: one `TextView` per line, `maxLines = 1`, `letterSpacing = 0`, no justification, `includeFontPadding = false`.
- iOS: one `UILabel` or `CTLine` per line, one line only, no kern attribute.
- Flutter: one `Text` per line, `softWrap: false`, `textAlign: TextAlign.center`, `textDirection: TextDirection.rtl`, and `height` for the pitch.

## What we measured

Against the vector pages of [quran-svg-elements](https://github.com/quran-ws/quran-svg-elements) and its word boxes (December 2026).

- Word positions, 38 pages of each mushaf, about 4,600 words each: the centre of a word is within 0.002% of the line width of the print at the 99th percentile. One code of 1405, on page 254, draws two words (بَعۡدَ مَا) and is left out of this count.
- Line width: 1405, median 14.17 em, pages from 13.45 em to 15.04 em; lines of one page differ (99th percentile 0.92%). 1441, median 15.57 em, pages from 15.35 em to 15.79 em; the full lines of one page are equal.
- Centring: the full lines of a page share one centre (1405: within 0.92% of the line width at the 99th percentile; 1441: equal).
- Line pitch: the mean pitch of a page is 1.49 to 1.51 em for 1405 (90% of pages; page 3 is 1.44) and 1.69 to 1.73 em for 1441. Single lines of 1405 stand off an even grid by up to 0.22 em (95%: 0.06 em).
