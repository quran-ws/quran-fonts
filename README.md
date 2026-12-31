# quran-fonts

**These fonts are compatible with the QPC (QCF) page fonts V1 and V2: same codes, sharper drawing. Change the font file, keep your text.**

> **متوافقة مع خطوط صفحات QPC (QCF) الإصدارين V1 وV2: الرموز نفسها برسمٍ أوضح. غيّر ملف الخط وأبقِ النص.**

Word fonts of the Madinah Mushaf, Hafs from Asim, by [Quran.ws](https://quran.ws): one font file for each of the 604 pages, one character for each word, so a page shows exactly the printed words.

> خطوط كلمات لمصحف المدينة برواية حفص عن عاصم: خطٌّ لكل صفحة، ورمزٌ لكل كلمة، وتحل محل خطوط QCF دون تغيير النص.

![One line of page 3 in five weights, hafs-kfgqpc-1405 and hafs-kfgqpc-1441](docs/preview.png)

| id | family (page N) | writing | replaces |
|---|---|---|---|
| `hafs-kfgqpc-1405` | `hafs-kfgqpc-1405-p001` to `-p604` | Madinah Mushaf, 1405H writing | QCF V1 (`code_v1`) |
| `hafs-kfgqpc-1441` | `hafs-kfgqpc-1441-p001` to `-p604` | Madinah Mushaf, 1441H | QCF V2 (`code_v2`, also the text of V4) |

Each has 604 pages in five weights: Thin (100), ExtraLight (200), Light (300), Normal (400), Bold (700). In lighter weights, dots and hamzas that touch in Normal may stand apart.

![The same words enlarged: hafs-kfgqpc-1405 beside QPC V1, hafs-kfgqpc-1441 beside QPC V2](docs/qpc-comparison.png)

## Replace the QPC (QCF) fonts

Your text stays. Change only the address of each page font:

```css
/* before */
@font-face { font-family: "p003"; src: url("QCF/p003.woff2"); }
/* after */
@font-face { font-family: "p003"; src: url("https://cdn.quran.ws/fonts/quranws/v1.0.0/hafs-kfgqpc-1405/Normal/hafs-kfgqpc-1405-p003.woff2"); }
```

The drawing, the ayah marker and some line breaks differ, and the fonts have no tajweed colours. What we measured, and every difference: [docs/QPC-COMPATIBILITY.md](docs/QPC-COMPATIBILITY.md).

## Set a page

Put the codes of a printed line one after another with no white space, one line per block, centred, with `direction: rtl; unicode-bidi: bidi-override`. [docs/LAYOUT.md](docs/LAYOUT.md) gives the rule, the font size and line pitch, and the common mistakes. To match the print exactly, `index/` also gives the font size of each page and the right edge and baseline of each line.

The family of a page is the name of its file without the extension: `hafs-kfgqpc-1441-p003`. Every word of quran-text has one code in `index/` ([docs/INDEX.md](docs/INDEX.md)).

## Get the fonts

The fonts are the assets of the [releases](https://github.com/quran-ws/quran-fonts/releases), one zip for each mushaf, weight and format: `<id>-woff2.zip` and `<id>-ttf.zip` for Normal, `<id>-<weight>-woff2.zip` and `<id>-<weight>-ttf.zip` for the others (`thin`, `extralight`, `light`, `bold`). `SHA256SUMS` gives their digests.

The CDN serves the woff2 files under immutable versioned folders:

```
https://cdn.quran.ws/fonts/quranws/v1.0.0/<id>/<Weight>/<id>-p001.woff2
https://cdn.quran.ws/fonts/quranws/v1.0.0/css/<id>.css
https://cdn.quran.ws/fonts/quranws/v1.0.0/index/<id>.json
```

## Use

```html
<link rel="stylesheet" href="https://cdn.quran.ws/fonts/quranws/v1.0.0/css/hafs-kfgqpc-1441.css">
<div dir="rtl" style="unicode-bidi: bidi-override; font-family: 'hafs-kfgqpc-1441-p003'">&#xFC41;&#xFC42;&#xFC43;</div>
```

The style sheet names every page, but a browser downloads a font only when text on the screen uses its family. The family changes with the page: give each page element the family of its own number (`hafs-kfgqpc-1441-p003` for page 3).

[`index/`](index) says, for every page and code, which word it is, its line and its text ([docs/INDEX.md](docs/INDEX.md)). A working page is in [`example/`](example/index.html). Surah names and basmalahs are not in the fonts.

## Checks

```sh
python3 scripts/check.py                 # the index and the style sheets
python3 scripts/check.py --fonts dist    # and the release zips (needs fonttools, brotli)
```

## Terms

What Quran.ws made is CC BY 4.0, and `scripts/` is MIT. The writing belongs to the King Fahd Complex ([NOTICE.md](NOTICE.md)). Where it came from: [docs/PROVENANCE.md](docs/PROVENANCE.md). Errors: open an issue, or write to corrections@quran.ws.
