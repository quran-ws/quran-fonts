#!/usr/bin/env python3
"""Does text written for the Complex's page fonts (QCF) show the same words with these fonts, at the same size?
hafs-kfgqpc-1405 is tested against V1 (code_v1), hafs-kfgqpc-1441 against V2 (code_v2, also the text of V4).

  check-qpc.py --v1 DIR --v2 DIR --codes DIR --fonts DIR [--report FILE] [--only 1405|1441]

  --v1, --v2  the page fonts of the Complex: p001.ttf ... p604.ttf
  --codes     the published code of every word: page-001.json ... page-604.json, as api.quran.com answers for
              verses/by_page/N?words=true&per_page=50&word_fields=code_v1,code_v2,v1_page,v2_page,line_v1,line_v2
  --fonts     the release zips, or a tree <id>/<Weight>/<id>-p001.woff2
Needs fonttools, brotli and Pillow. Nothing of --v1, --v2 or --codes is part of this repository.
"""
import argparse, io, json, re, statistics, sys, zipfile, collections
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parent.parent
WEIGHTS = ('Normal', 'Thin', 'ExtraLight', 'Light', 'Bold')
ZIPS = {}


def ours(folder, m, w, n):
    name = f'hafs-kfgqpc-{m}-p{n:03d}.woff2'
    path = folder / f'hafs-kfgqpc-{m}' / w / name
    if path.exists():
        return TTFont(path)
    z = f'hafs-kfgqpc-{m}' + ('' if w == 'Normal' else '-' + w.lower()) + '-woff2'
    ZIPS.setdefault(z, zipfile.ZipFile(folder / f'{z}.zip'))
    return TTFont(io.BytesIO(ZIPS[z].read(f'{z}/{name}')))


def theirs(folder, n):
    for name in (f'p{n:03d}.ttf', f'QCF_P{n:03d}.TTF'):
        if (folder / name).exists():
            return TTFont(folder / name)
    raise SystemExit(f'no QCF font of page {n} in {folder}')


def published(folder, k_):
    """page of the V1 or V2 text -> [(surah, ayah, position, kind, codes, line)] in reading order"""
    pages = collections.defaultdict(dict)
    for k in range(1, 605):
        for v in json.loads((folder / f'page-{k:03d}.json').read_text(encoding='utf-8'))['verses']:
            s, a = map(int, v['verse_key'].split(':'))
            for w in v['words']:
                pages[w[f'v{k_}_page']][s, a, w['position']] = (s, a, w['position'], w['char_type_name'], w[f'code_v{k_}'], w[f'line_v{k_}'])
    return {n: [p[k] for k in sorted(p)] for n, p in pages.items()}


# the ayahs where api.quran.com counts words other than quran-text: (surah, ayah) -> (its word number, words it holds here)
COUNTED = {(2, 181): (3, 2), (8, 6): (4, 2), (13, 37): (8, 2), (37, 130): (3, 2), (15, 7): (1, 0.5)}


def words_of(s, a, pos):
    """the word numbers of quran-text for one word number of api.quran.com"""
    at, n = COUNTED.get((s, a), (0, 1))
    if not at or pos < at:
        return {pos}
    if n == 2:
        return {at, at + 1} if pos == at else {pos + 1}
    return {at} if pos <= at + 1 else {pos - 1}


def raster(f):
    """code -> the drawing of its glyph, brought to one square: the same word looks alike, whatever its size and place."""
    f.flavor = None
    b = io.BytesIO()
    f.save(b)
    font = ImageFont.truetype(io.BytesIO(b.getvalue()), 160, layout_engine=ImageFont.Layout.BASIC)

    def one(c):
        x0, y0, x1, y1 = font.getbbox(chr(c))             # where the text goes, not where the ink is: draw with room around it
        im = Image.new('L', (max(x1 - x0, 1) + 640, max(y1 - y0, 1) + 640), 0)
        ImageDraw.Draw(im).text((320 - x0, 320 - y0), chr(c), font=font, fill=255)
        ink = im.getbbox()
        if not ink:
            return None
        im = im.crop(ink)
        ink = im.filter(ImageFilter.MinFilter(3)).getbbox()   # some V1 glyphs carry stray points far from the word
        if not ink:
            return None
        x0, y0, x1, y1 = ink
        return im.crop(ink).resize((64, 64), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)), (x1 - x0) / (y1 - y0)
    return one


def alike(a, b):
    """0 ... 1: shared ink over all ink, and the proportions of the two boxes."""
    if not a or not b:
        return 1.0 if not a and not b else 0.0
    both, any_ = ImageStat.Stat(ImageChops.darker(a[0], b[0])).sum[0], ImageStat.Stat(ImageChops.lighter(a[0], b[0])).sum[0]
    return both / any_ * min(a[1], b[1]) / max(a[1], b[1])


def glyph_box(f, name):
    g = f['glyf'][name]
    if g.numberOfContours == 0:
        return None
    g.recalcBounds(f['glyf'])
    return g.xMin, g.yMin, g.xMax, g.yMax


def middle(x):
    return statistics.median(x) if x else None


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--v1', type=Path, required=True)
    a.add_argument('--v2', type=Path, required=True)
    a.add_argument('--codes', type=Path, required=True)
    a.add_argument('--fonts', type=Path, required=True)
    a.add_argument('--report', type=Path)
    a.add_argument('--only', choices=('1405', '1441'), help='one mushaf only')
    a = a.parse_args()
    report = {}
    for m, k_ in (('1405', 1), ('1441', 2)):
        if a.only and m != a.only:
            continue
        text, qpc = published(a.codes, k_), a.v1 if k_ == 1 else a.v2
        index = json.loads((ROOT / f'index/hafs-kfgqpc-{m}.json').read_text(encoding='utf-8'))
        found = collections.defaultdict(list)
        counts = collections.Counter()
        per_page = collections.defaultdict(list)
        metrics = {}
        likeness = []
        for p in index['pages']:
            n = p['page']
            f, q = ours(a.fonts, m, 'Normal', n), theirs(qpc, n)
            cm, qm = f.getBestCmap(), q.getBestCmap()
            for w in WEIGHTS[1:]:
                o = ours(a.fonts, m, w, n)
                if set(o.getBestCmap()) != set(cm):
                    found['a weight has other codes'].append([n, w])
                for c, g in o.getBestCmap().items():
                    if g in o.getGlyphOrder() and o['hmtx'][g][0] != f['hmtx'][cm[c]][0]:
                        found['a weight has other advances'].append([n, w, f'{c:04X}'])
                        break
            row = {int(r[0], 16): r for r in p['codes']}
            holds = {c: [r] for c, r in row.items()}
            for x in p.get('qpc_only', []):                       # the QPC codes that the index draws with codes of its own
                for c in x['codes']:
                    holds[int(c, 16)] = [row[int(d, 16)] for d in x['same_as']]
                    row[int(c, 16)] = holds[int(c, 16)][0]
            used, lines = set(), collections.defaultdict(list)
            h, o, q2 = f['hhea'], f['OS/2'], q['OS/2']
            scale = f['head'].unitsPerEm / q['head'].unitsPerEm
            mine = [h.ascent, h.descent, h.lineGap, o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap, o.usWinAscent, o.usWinDescent]
            want = [q['hhea'].ascent, q['hhea'].descent, q['hhea'].lineGap, q2.sTypoAscender, q2.sTypoDescender, q2.sTypoLineGap, q2.usWinAscent, q2.usWinDescent]
            if max(abs(x - y * scale) for x, y in zip(mine, want)) > 1 or (o.fsSelection & 128) != (q2.fsSelection & 128):
                found['vertical metrics differ'].append([n, mine, want])
            counts['pages with metrics compared'] += 1
            for s, ay, pos, kind, codes, line in text.get(n, []):
                counts['words and ayah marks of the text'] += 1
                for c in map(ord, codes):
                    if c == 0x20:
                        continue                                # the space between two codes
                    counts['codes of the text'] += 1
                    used.add(c)
                    lines[line].append(c)
                    if c not in qm:
                        found['the QCF font itself lacks the code'].append([n, f'{c:04X}', s, ay, pos])
                    if c not in cm:
                        found['missing in ours'].append([n, f'{c:04X}', s, ay, pos, kind])
                        continue
                    if c in qm and (glyph_box(f, cm[c]) is None) != (glyph_box(q, qm[c]) is None):
                        found['one draws and the other is empty'].append([n, f'{c:04X}', s, ay, pos, 'ours empty' if glyph_box(f, cm[c]) is None else 'theirs empty'])
                    r = row.get(c)
                    words = [(x[2], x[3], x[4]) for x in holds.get(c, [])]
                    if r is None:
                        found['not in the index'].append([n, f'{c:04X}', s, ay, pos])
                    elif (r[1] == 'ayah') != (kind == 'end') or (r[2], r[3]) != (s, ay) or (kind != 'end' and not words_of(s, ay, pos) & {x[2] for x in words}):
                        found['another word or sign'].append([n, f'{c:04X}', [s, ay, pos, kind], [r[2], r[3], r[4], r[1]]])
            for c in sorted(c for c in set(row) - used if not 0xE900 <= c <= 0xE904):
                found['code of ours that the QCF text does not use'].append([n, f'{c:04X}', row[c][1], *row[c][2:5]])
            # the second code points below U+0100: the same glyph as a code the text uses
            by_glyph = {qm[c]: c for c in used if c in qm}
            for c, g in qm.items():
                if k_ == 1 and c < 0x100 and g in by_glyph:
                    counts['second codes of the V1 font'] += 1
                    want = by_glyph[g]
                    if c not in cm or cm.get(want) != cm[c]:
                        found['second code differs'].append([n, f'{c:02X}', f'{want:04X}'])
            # the drawing itself: the glyph of every code must show the word the QCF glyph shows
            here, there = raster(ours(a.fonts, m, 'Normal', n)), raster(theirs(qpc, n))
            order = sorted(c for c in used if c in cm and c in qm)
            want_ = {c: there(c) for c in order}
            for i, c in enumerate(order):
                mine = here(c)
                x = alike(mine, want_[c])
                other = max(((alike(mine, want_[d]), d) for d in order[max(i - 2, 0):i + 3] if d != c), default=(0, 0))
                counts['codes compared by drawing'] += 1
                if other[0] > x:
                    found['our glyph is more like a neighbouring QCF glyph than like its own'].append([n, f'{c:04X}', f'{other[1]:04X}', round(x, 2), round(other[0], 2)])
                likeness.append((round(x, 3), n, f'{c:04X}'))
            # size and place: in ems, ours over V1
            upm, qupm = f['head'].unitsPerEm, q['head'].unitsPerEm
            adv, high, base = [], [], []
            for c in used:
                if c in cm and c in qm:
                    b, d = glyph_box(f, cm[c]), glyph_box(q, qm[c])
                    x, y = f['hmtx'][cm[c]][0] / upm, q['hmtx'][qm[c]][0] / qupm
                    if y:
                        adv.append(x / y)
                    if b and d and row.get(c, [0, ''])[1] == 'word':
                        high.append((b[3] - b[1]) / upm / ((d[3] - d[1]) / qupm))
                        base.append(b[1] / upm - d[1] / qupm)
            widths = [sum(f['hmtx'][cm[c]][0] for c in cs) / upm / (sum(q['hmtx'][qm[c]][0] for c in cs) / qupm)
                      for cs in lines.values() if all(c in cm and c in qm for c in cs)]
            per_page['advance of a code'].append((n, middle(adv)))
            per_page['width of a line'] += [(n, x) for x in widths]
            per_page['height of a word'].append((n, middle(high)))
            per_page['bottom of a word, ems above QCF'].append((n, middle(base)))
            if n in (1, 3, 254):
                for name, t in (('ours', f), ('QCF', q)):
                    h, o = t['hhea'], t['OS/2']
                    metrics.setdefault(name, {})[n] = dict(unitsPerEm=t['head'].unitsPerEm, hhea=[h.ascent, h.descent, h.lineGap], typo=[o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap],
                                                           win=[o.usWinAscent, o.usWinDescent], useTypoMetrics=bool(o.fsSelection & 128))
        ratios = {}
        for k, v in per_page.items():
            v = [(n, x) for n, x in v if x is not None]
            flat = 0 if 'bottom' in k else 1
            worst = max(v, key=lambda t: abs(t[1] - flat))
            ratios[k] = dict(median=round(middle([x for _, x in v]), 4), lowest=round(min(x for _, x in v), 4), highest=round(max(x for _, x in v), 4), worst_page=worst[0], values=len(v))
        likeness.sort()
        report[m] = dict(likeness=likeness[:1500], likeness_at={str(q): likeness[int(q * (len(likeness) - 1))][0] for q in (0, .001, .01, .1, .5)}, counts=counts, differences={k: dict(number=len(v), first=v[:40]) for k, v in found.items()}, ratios=ratios, metrics=metrics, all=found)
    if a.report:
        a.report.write_text(json.dumps(report, ensure_ascii=False, indent=1))
    for m, r in report.items():
        print(f'== hafs-kfgqpc-{m}', dict(r['counts']))
        for k, v in r['differences'].items():
            print(f'   {k}: {v["number"]}  e.g. {v["first"][:3]}')
        print('   likeness of the two glyphs of a code, at quantiles:', r['likeness_at'])
        for k, v in r['ratios'].items():
            print(f'   {k}: {v}')


if __name__ == '__main__':
    main()
