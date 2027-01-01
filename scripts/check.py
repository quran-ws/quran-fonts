#!/usr/bin/env python3
"""The quick checks.  check.py                 the index and the style sheets (no dependency)
                      check.py --fonts DIR     also the release zips in DIR (needs fonttools and brotli)"""
import io, sys, json, csv, hashlib, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import css as style
import lines

ROOT = Path(__file__).resolve().parent.parent
FAULTS = []
SITE = 'https://quran.ws'
VERSIONS = {'1405': ('1.0.1', '1.001'), '1441': ('1.0.0', '1.000')}     # the fonts of a mushaf carry the version in which their glyphs last changed


def fail(*what):
    FAULTS.append(' '.join(map(str, what)))


def primary(c):
    return c >= 0xFB00 or 0xE000 <= c < 0xF900


def index(m):
    I = json.loads((ROOT / f'index/hafs-kfgqpc-{m}.json').read_text(encoding='utf-8'))
    if I['mushaf'] != f'hafs-kfgqpc-{m}' or I['family'] != f'hafs-kfgqpc-{m}-p{{page:03d}}' or I['file'] != f'hafs-kfgqpc-{m}-p{{page:03d}}.woff2' or I['author'] != 'Quran.ws':
        fail(m, 'index: family, file name or author')
    if [p['page'] for p in I['pages']] != list(range(1, 605)):
        fail(m, 'index: pages')
    words = []                                             # the numbers of the words of quran-text, in the order of the codes
    for p in I['pages']:
        codes = [r[0] for r in p['codes']]
        old = [c for q in p.get('qpc_only', []) for c in q['codes']]
        if len(codes) != len(set(codes)) or set(old) & set(codes):
            fail(m, p['page'], 'a code twice')
        for q in p.get('qpc_only', []):
            if not set(q['same_as']) <= set(codes):
                fail(m, p['page'], 'qpc_only stands for a code the page does not have')
        words += [r[5] for r in p['codes'] if r[1] == 'word']
    if len(words) != 77433 or words != sorted(set(words)):
        fail(m, 'index: the words of quran-text are not each once and in order', len(words))
    rows = list(csv.reader((ROOT / f'index/hafs-kfgqpc-{m}.csv').open(encoding='utf-8')))[1:]
    in_json = sum(len(p['codes']) + len(p['headings']) + sum(len(q['codes']) for q in p.get('qpc_only', [])) for p in I['pages'])
    if len(rows) != in_json:
        fail(m, 'csv and json differ', len(rows), in_json)
    if (ROOT / f'css/hafs-kfgqpc-{m}.css').read_text() != style.css(m):
        fail(m, 'css is not the one scripts/css.py writes')
    layout(m, I)
    return I


def layout(m, I):
    L = json.loads((ROOT / f'index/hafs-kfgqpc-{m}-layout.json').read_text(encoding='utf-8'))
    if (L['mushaf'], L['format'], L['author'], L['url']) != (f'hafs-kfgqpc-{m}', 'word-font-layout', 'Quran.ws', SITE) or [p['page'] for p in L['pages']] != list(range(1, 605)):
        fail(m, 'layout: mushaf, format, author or pages')
    for p, q in zip(I['pages'], L['pages']):
        if [x[0] for x in q['lines']] != sorted({r[6] for r in p['codes']}):
            fail(m, p['page'], 'layout: not the lines of the index')
        if [x[:3] for x in q['headings']] != sorted([[h['line'], h['kind'], h['surah']] for h in p['headings']]):
            fail(m, p['page'], 'layout: not the headings of the index')
        if not (0 < q['font_size'] < .2 and all(0 < x < 1.01 and 0 < y < L['page_height'] for _, x, y in q['lines'])):
            fail(m, p['page'], 'layout: a number outside the page')
        ayahs = {r[0] for r in p['codes'] if r[1] == 'ayah'}
        if not all(c in ayahs and 0 < abs(v) < .01 for c, v in q.get('dy', {}).items()):
            fail(m, p['page'], 'layout: dy of a code that is no ayah marker, or too large')


def fonts(folder, indexes):
    sums = dict(reversed(line.split()) for line in (folder / 'SHA256SUMS').read_text().splitlines())
    for m, I in indexes.items():
        advances = {}
        seen = {'woff2': set(), 'ttf': set()}
        for w, klass in (('Normal', 400), ('Thin', 100), ('ExtraLight', 200), ('Light', 300), ('Bold', 700)):
            for kind in ('woff2', 'ttf'):
                name = f'hafs-kfgqpc-{m}' + ('' if w == 'Normal' else '-' + w.lower()) + f'-{kind}'
                path = folder / f'{name}.zip'
                if not path.exists():
                    fail(path.name, 'missing: the set is incomplete')
                    continue
                if hashlib.sha256(path.read_bytes()).hexdigest() != sums.get(path.name):
                    fail(path.name, 'checksum')
                z = zipfile.ZipFile(path)
                about = z.read(f'{name}/ABOUT.txt').decode()
                if 'Quran.ws' not in about or SITE not in about:
                    fail(name, 'ABOUT.txt without the author and the address')
                one(z, name, kind, m, w, klass, I, advances, seen[kind])
                print('checked', path.name, flush=True)


def drawing(f, cmap, codes):
    """the advance of these codes set in a row, right to left, and every contour where it then stands"""
    glyf, hm = f['glyf'], f['hmtx']
    total = pen = sum(hm[cmap[c]][0] for c in codes)
    out = []
    for c in codes:
        pen -= hm[cmap[c]][0]
        g = glyf[cmap[c]]
        if g.numberOfContours > 0:
            points, ends, flags = g.getCoordinates(glyf)
            at = 0
            for e in ends:
                out.append(tuple((x + pen, y, v & 1) for (x, y), v in zip(points[at:e + 1], flags[at:e + 1])))
                at = e + 1
    return total, sorted(out)


def one(z, name, kind, m, w, klass, I, advances, seen):
    from fontTools.ttLib import TTFont
    if len([n for n in z.namelist() if n.endswith('.' + kind)]) != 604:
        fail(name, 'not 604 fonts')
    for p in I['pages']:
        n = p['page']
        f = TTFont(io.BytesIO(z.read(f'{name}/hafs-kfgqpc-{m}-p{n:03d}.{kind}')))
        cmap = f.getBestCmap()
        family = f'hafs-kfgqpc-{m}-p{n:03d}'
        full = family if w == 'Normal' else f'{family} {w}'
        script = f'{family}-{"Regular" if w == "Normal" else w}'
        legacy = {'Thin': f'{family} Thin', 'ExtraLight': f'{family} XLight', 'Light': f'{family} Light'}.get(w, family)
        style = 'Bold' if w == 'Bold' else 'Regular'
        name_of = f['name'].getDebugName
        got = {i: name_of(i) for i in (1, 2, 3, 4, 5, 6, 8, 11, 12, 16, 17)}
        right = {1: legacy, 2: style, 3: f'Quran.ws;{script};{VERSIONS[str(m)][0]}', 4: full, 5: f'Version {VERSIONS[str(m)][1]}; Quran.ws', 6: script, 8: 'Quran.ws', 11: SITE, 12: SITE,
                 16: family, 17: 'Regular' if w == 'Normal' else w}
        if got != right or len(legacy) > 31:
            fail(name, n, 'names', {i: v for i, v in got.items() if v != right[i]})
        for i in (0, 10):
            if 'Quran.ws' not in (name_of(i) or '') or SITE not in name_of(i):
                fail(name, n, 'name', i, 'without the author and the address')
        if not all(name_of(i) for i in (9, 13, 14)) or 'Uthman Taha' not in name_of(0):
            fail(name, n, 'designer, licence, repository or the credit of the writing')
        bits = (f['OS/2'].fsSelection & (64 | 32 | 1), f['head'].macStyle & 1)
        if f['OS/2'].usWeightClass != klass or f['OS/2'].achVendID != 'QWS ' or bits != ((32, 1) if w == 'Bold' else (64, 0)):
            fail(name, n, 'weight class, vendor or style bits', bits)
        for key in (('unique', got[3]), ('full', got[4]), ('postscript', got[6]), ('legacy', got[1], got[2])):
            if key in seen:
                fail(name, n, 'two fonts of this name', key)
            seen.add(key)
        if kind == 'woff2':
            about = (f.flavorData.metaData or b'').decode()
            for part in (f'<vendor name="Quran.ws" url="{SITE}"/>', '<credit name="Uthman Taha"', 'King Fahd Glorious Quran Printing Complex', '<license ', '<copyright>', '<description>'):
                if part not in about:
                    fail(name, n, 'metadata block without', part)
        want = {int(r[0], 16) for r in p['codes']} | {int(c, 16) for q in p.get('qpc_only', []) for c in q['codes']}
        if {c for c in cmap if primary(c)} != want:
            fail(name, n, 'codes are not those of the index')
        if set(f.getGlyphOrder()) - set(cmap.values()) - {'.notdef', 'space'}:
            fail(name, n, 'a glyph with no code')
        for q in p.get('qpc_only', []):                     # text set in QPC codes and a page set from the index draw the same
            old, new = ([int(c, 16) for c in q[k]] for k in ('codes', 'same_as'))
            if all(c in cmap for c in old + new) and drawing(f, cmap, old) != drawing(f, cmap, new):
                fail(name, n, 'not the same drawing', q['codes'], q['same_as'])
        for r in p['codes']:
            c = int(r[0], 16)
            if c in cmap and r[8] != (f['glyf'][cmap[c]].numberOfContours != 0):
                fail(name, n, 'drawn does not say what the font holds', r[0])
        adv = {c: f['hmtx'][cmap[c]][0] for c in want if c in cmap}
        if advances.setdefault(n, adv) != adv:
            fail(name, n, 'advances differ from Normal')


if __name__ == '__main__':
    indexes = {m: index(m) for m in ('1405', '1441')}
    listed = ROOT / f'index/{lines.NAME}-lines.json'
    if not listed.is_file() or listed.read_text(encoding='utf-8') != lines.made():
        fail('1441', 'the lines file is not the one scripts/lines.py writes')
    if sys.argv[1:2] == ['--fonts']:
        fonts(Path(sys.argv[2]), indexes)
    for x in FAULTS[:50]:
        print('FAULT', x)
    print('faults:', len(FAULTS))
    sys.exit(1 if FAULTS else 0)
