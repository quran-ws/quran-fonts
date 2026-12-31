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
        for code, kind, s, a, w, *_, joined in p['codes']:
            if kind in ('word', 'half', 'sign'):
                for k in [(s, a, w)] + [tuple(map(int, q.split(':'))) for q in joined or []]:
                    if not words or words[-1] != k:
                        words.append(k)
    if len(words) != 77432 or words != sorted(set(words)):
        fail(m, 'index: the words are not each once and in order', len(words))
    rows = list(csv.reader((ROOT / f'index/hafs-kfgqpc-{m}.csv').open(encoding='utf-8')))[1:]
    in_json = sum(len(p['codes']) + len(p['headings']) for p in I['pages'])
    if len(rows) != in_json:
        fail(m, 'csv and json differ', len(rows), in_json)
    if (ROOT / f'css/hafs-kfgqpc-{m}.css').read_text() != style.css(m):
        fail(m, 'css is not the one scripts/css.py writes')
    return I


def fonts(folder, indexes):
    sums = dict(reversed(line.split()) for line in (folder / 'SHA256SUMS').read_text().splitlines())
    for m, I in indexes.items():
        advances = {}
        for w, klass in (('Normal', 400), ('Thin', 100), ('ExtraLight', 200), ('Light', 300), ('Bold', 700)):
            for kind in ('woff2', 'ttf'):
                name = f'hafs-kfgqpc-{m}' + ('' if w == 'Normal' else '-' + w.lower()) + f'-{kind}'
                path = folder / f'{name}.zip'
                if not path.exists():
                    fail(path.name, 'missing: the set is incomplete')
                    continue
                if hashlib.sha256(path.read_bytes()).hexdigest() != sums.get(path.name):
                    fail(path.name, 'checksum')
                one(zipfile.ZipFile(path), name, kind, m, w, klass, I, advances)
                print('checked', path.name, flush=True)


def one(z, name, kind, m, w, klass, I, advances):
    from fontTools.ttLib import TTFont
    if len([n for n in z.namelist() if n.endswith('.' + kind)]) != 604:
        fail(name, 'not 604 fonts')
    for p in I['pages']:
        n = p['page']
        f = TTFont(io.BytesIO(z.read(f'{name}/quranws-{m}-p{n:03d}.{kind}')))
        cmap = f.getBestCmap()
        family = f'QuranWS {m} P{n:03d}'
        full = family + ('' if w == 'Normal' else f' {w}')
        got = [f['name'].getDebugName(i) for i in (1, 4, 16, 8, 5)]
        if got != [full, full, family, 'Quran.ws', 'Version 1.000'] or f['OS/2'].usWeightClass != klass:
            fail(name, n, 'names', got)
        want = {int(r[0], 16) for r in p['codes']}
        if {c for c in cmap if primary(c)} != want:
            fail(name, n, 'codes are not those of the index')
        if set(f.getGlyphOrder()) - set(cmap.values()) - {'.notdef', 'space'}:
            fail(name, n, 'a glyph with no code')
        adv = {c: f['hmtx'][cmap[c]][0] for c in want if c in cmap}
        if advances.setdefault(n, adv) != adv:
            fail(name, n, 'advances differ from Normal')


if __name__ == '__main__':
    indexes = {m: index(m) for m in ('1405', '1441')}
    if sys.argv[1:2] == ['--fonts']:
        fonts(Path(sys.argv[2]), indexes)
    for x in FAULTS[:50]:
        print('FAULT', x)
    print('faults:', len(FAULTS))
    sys.exit(1 if FAULTS else 0)
