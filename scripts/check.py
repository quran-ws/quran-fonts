#!/usr/bin/env python3
"""The quick checks.  check.py                 the index and the style sheets (no dependency)
                      check.py --fonts DIR     also the release zips in DIR (needs fonttools and brotli)"""
import io, sys, json, csv, hashlib, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import css as style

ROOT = Path(__file__).resolve().parent.parent
FAULTS = []


def fail(*what):
    FAULTS.append(' '.join(map(str, what)))


def primary(c):
    return c >= 0xFB00 or 0xE000 <= c < 0xF900


def index(m):
    I = json.loads((ROOT / f'index/hafs-kfgqpc-{m}.json').read_text(encoding='utf-8'))
    if I['mushaf'] != f'hafs-kfgqpc-{m}' or I['family'] != f'QuranWS {m} P{{page:03d}}' or I['file'] != f'quranws-{m}-p{{page:03d}}.woff2' or I['author'] != 'Quran.ws':
        fail(m, 'index: family, file name or author')
    if [p['page'] for p in I['pages']] != list(range(1, 605)):
        fail(m, 'index: pages')
    words = []
    for p in I['pages']:
        codes = [r[0] for r in p['codes']]
        if len(codes) != len(set(codes)):
            fail(m, p['page'], 'a code twice')
        for v in p.get('v1', []):
            if v['code'] in codes or not all(c in codes for c in v['covers']):
                fail(m, p['page'], 'the V1 code and the codes it covers')
        for code, kind, s, a, w, *_, joined in p['codes']:
            if kind in ('word', 'half', 'sign'):
                for k in [(s, a, w)] + [tuple(map(int, q.split(':'))) for q in joined or []]:
                    if not words or words[-1] != k:
                        words.append(k)
    if len(words) != 77432 or words != sorted(set(words)):
        fail(m, 'index: the words are not each once and in order', len(words))
    rows = list(csv.reader((ROOT / f'index/hafs-kfgqpc-{m}.csv').open(encoding='utf-8')))[1:]
    in_json = sum(len(p['codes']) + len(p['headings']) + len(p.get('v1', [])) for p in I['pages'])
    if len(rows) != in_json:
        fail(m, 'csv and json differ', len(rows), in_json)
    if (ROOT / f'css/hafs-kfgqpc-{m}.css').read_text() != style.css(m):
        fail(m, 'css is not the one scripts/css.py writes')
    return I


def outlines(gs, name):
    from fontTools.pens.recordingPen import RecordingPen
    pen = RecordingPen()
    gs[name].draw(pen)
    out = []
    for op, args in pen.value:
        if op == 'moveTo':
            out.append([])
        out[-1] += list(args)
    return out


def fonts(folder, indexes):
    from fontTools.ttLib import TTFont
    sums = dict(reversed(line.split()) for line in (folder / 'SHA256SUMS').read_text().splitlines())
    for m, I in indexes.items():
        advances = {}
        for w, klass in (('Normal', 400), ('Light', 300), ('Bold', 700)):
            name = f'hafs-kfgqpc-{m}' + ('' if w == 'Normal' else '-' + w.lower()) + '-woff2'
            path = folder / f'{name}.zip'
            if hashlib.sha256(path.read_bytes()).hexdigest() != sums.get(path.name):
                fail(path.name, 'checksum')
            z = zipfile.ZipFile(path)
            if len([n for n in z.namelist() if n.endswith('.woff2')]) != 604:
                fail(path.name, 'not 604 fonts')
            for p in I['pages']:
                n = p['page']
                f = TTFont(io.BytesIO(z.read(f'{name}/quranws-{m}-p{n:03d}.woff2')))
                cmap = f.getBestCmap()
                family = f'QuranWS {m} P{n:03d}'
                full = family + ('' if w == 'Normal' else f' {w}')
                got = [f['name'].getDebugName(i) for i in (1, 4, 16, 8, 5)]
                if got != [full, full, family, 'Quran.ws', 'Version 1.000'] or f['OS/2'].usWeightClass != klass:
                    fail(name, n, 'names', got)
                if f['head'].yMax > f['OS/2'].usWinAscent or -f['head'].yMin > f['OS/2'].usWinDescent:
                    fail(name, n, 'outside the Windows ascent and descent')
                want = {int(r[0], 16) for r in p['codes']} | {int(v['code'], 16) for v in p.get('v1', [])}
                if {c for c in cmap if primary(c)} != want:
                    fail(name, n, 'codes are not those of the index')
                if set(f.getGlyphOrder()) - set(cmap.values()) - {'.notdef'}:
                    fail(name, n, 'a glyph with no code')
                adv = {c: f['hmtx'][cmap[c]][0] for c in want if c in cmap}
                if advances.setdefault(n, adv) != adv:
                    fail(name, n, 'advances differ from Normal')
                gs = f.getGlyphSet()
                for v in p.get('v1', []):
                    both = outlines(gs, cmap[int(v['code'], 16)])
                    a, b = (outlines(gs, cmap[int(c, 16)]) for c in v['covers'])
                    ok = len(both) == len(a) + len(b)
                    if ok:
                        dx = both[len(b)][0][0] - a[0][0][0]
                        want_ = b + [[(x + dx, y) for x, y in k] for k in a]
                        ok = all(len(i) == len(j) and all(abs(q[0] - r[0]) <= 1.01 and abs(q[1] - r[1]) <= 1.01 for q, r in zip(i, j)) for i, j in zip(both, want_))
                    if not ok:
                        fail(name, n, 'the V1 code is not the ink of the two codes')
            print('checked', path.name, flush=True)


if __name__ == '__main__':
    indexes = {m: index(m) for m in ('1405', '1441')}
    if sys.argv[1:2] == ['--fonts']:
        fonts(Path(sys.argv[2]), indexes)
    for x in FAULTS[:50]:
        print('FAULT', x)
    print('faults:', len(FAULTS))
    sys.exit(1 if FAULTS else 0)
