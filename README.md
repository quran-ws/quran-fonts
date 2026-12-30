# quran-fonts

Word fonts of the Madinah Mushaf, Hafs from Asim, by [Quran.ws](https://quran.ws): one font file for each of the 604 pages, one character for each word, so a page shows exactly the printed lines.

> خطوط كلمات لمصحف المدينة برواية حفص عن عاصم: خطٌّ لكل صفحة، ورمزٌ لكل كلمة، فتظهر الصفحة بأسطرها كما في المصحف المطبوع.

## Mushafs

| id | family (page N) | writing | pages | weights |
|---|---|---|---|---|
| `hafs-kfgqpc-1405` | `QuranWS 1405 P00N` | Madinah Mushaf, 1405H writing, Hafs from Asim | 604 | Light (300), Normal (400), Bold (700) |
| `hafs-kfgqpc-1441` | `QuranWS 1441 P00N` | Madinah Mushaf, 1441H, Hafs from Asim | 604 | Light (300), Normal (400), Bold (700) |

The format is WOFF2. What Quran.ws made is CC BY 4.0, and `scripts/` is MIT; the writing belongs to the King Fahd Complex ([NOTICE.md](NOTICE.md)).

## Get the fonts

**The first release, v1.0.0, is being prepared: the zips and the CDN links below do not work yet.**

The fonts are release assets, not files of this repository. Each zip holds one mushaf in one weight.

| id | Normal | Light | Bold |
|---|---|---|---|
| `hafs-kfgqpc-1405` | `hafs-kfgqpc-1405-woff2.zip` | `hafs-kfgqpc-1405-light-woff2.zip` | `hafs-kfgqpc-1405-bold-woff2.zip` |
| `hafs-kfgqpc-1441` | `hafs-kfgqpc-1441-woff2.zip` | `hafs-kfgqpc-1441-light-woff2.zip` | `hafs-kfgqpc-1441-bold-woff2.zip` |

`SHA256SUMS` gives the digest of each.

On the CDN, under immutable versioned folders (`https://cdn.quran.ws/fonts/quranws/latest.json` names the current one):

```
https://cdn.quran.ws/fonts/quranws/v1.0.0/<id>/<weight>/quranws-<year>-p001.woff2
https://cdn.quran.ws/fonts/quranws/v1.0.0/css/<id>.css
https://cdn.quran.ws/fonts/quranws/v1.0.0/index/<id>.json
```

## Use

```html
<link rel="stylesheet" href="https://cdn.quran.ws/fonts/quranws/v1.0.0/css/hafs-kfgqpc-1441.css">
<div dir="rtl" style="font-family: 'QuranWS 1441 P003'">&#xFB51;&#xFB52;&#xFB53;</div>
```

[`index/`](index) says, for every page and code, which word it is, its line and its text ([docs/INDEX.md](docs/INDEX.md)). A working page is in [`example/`](example/index.html).

The codes follow the V1 word fonts of the Complex: `FB51` onwards in reading order, with the second codes below `U+0100`. Surah names and basmalahs are not in the fonts.

## Checks

```sh
python3 scripts/check.py                      # the index and the style sheets
python3 scripts/check.py --fonts dist         # and the release zips: checksums, names, codes, weights (needs fonttools, brotli)
```

Errors: open an issue, or write to corrections@quran.ws.
