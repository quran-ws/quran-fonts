#!/usr/bin/env python3
"""The line check: with our font in place of the QCF font, is every line still within the limit?

    scripts/check-lines.py                      # fetches what it needs into ~/.cache/quran-fonts-check (about 200 MB, once)
    scripts/check-lines.py --fonts dist         # our fonts from the release zips
    scripts/check-lines.py --fonts dist --qcf1 DIR --qcf2 DIR --codes DIR     # your own copies, nothing fetched

Fails (exit 1) when
  1405: a line of QCF V1 text (`code_v1`, `line_v1`) set in hafs-kfgqpc-1405 is more than 3 % wider or narrower than in V1;
  1441: a line of index/hafs-kfgqpc-1441-lines.json set in hafs-kfgqpc-1441 is more than 3 % wider than the page's QCF V2
        line, or a full line of the print is more than 3 % narrower;
  or the code sample of README.md does not run or gives another line than the lines file (needs node).
It also counts, without failing, the lines that leave the limit when V2 text keeps `line_v2`.

A width is the sum of the advances of the codes: what a browser lays out with each word in a box of its own (measured
in Chrome 156 and Firefox 155). It does not look at ink. Needs fonttools and brotli. The QCF fonts and the word data are
those of Quran Foundation; they are read from its public addresses and are never part of this repository.
"""
import argparse, collections, io, json, re, shutil, statistics, subprocess, sys, tempfile, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
LIMIT = 0.03
QCF = 'https://verses.quran.foundation/fonts/quran/hafs/v{v}/woff2/p{n}.woff2'
WORDS = 'https://api.quran.com/api/v4/verses/by_page/{n}?words=true&per_page=50&word_fields=code_v1,code_v2,v1_page,v2_page,line_v1,line_v2'
CDN = 'https://cdn.quran.ws/fonts/quranws/v1.0.1/'


def fetched(url, path):
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'quran-fonts check-lines'}), timeout=60) as r:
            data = r.read()
        part = path.with_suffix(path.suffix + '.part')
        part.write_bytes(data)
        part.replace(path)
    return path


def qcf_font(a, v, n):
    own = a.qcf1 if v == 1 else a.qcf2
    if own:
        return next(p for p in (own / f'p{n:03d}.ttf', own / f'p{n}.ttf', own / f'p{n}.woff2', own / f'p{n:03d}.woff2') if p.is_file())
    return fetched(QCF.format(v=v, n=n), a.cache / f'v{v}/p{n}.woff2')


def our_font(a, m, n):
    name = f'hafs-kfgqpc-{m}-p{n:03d}.woff2'
    if a.fonts:
        with zipfile.ZipFile(a.fonts / f'hafs-kfgqpc-{m}-woff2.zip') as z:
            return io.BytesIO(z.read(f'hafs-kfgqpc-{m}-woff2/{name}'))
    return fetched(f'{CDN}hafs-kfgqpc-{m}/Normal/{name}', a.cache / f'ours/{name}')


def advances(source):
    f = TTFont(source)
    upm = f['head'].unitsPerEm
    return {c: f['hmtx'][g][0] / upm for c, g in f.getBestCmap().items()}


def qcf_lines(a):
    """{'1405' | '1441': {page: {line: codes}}} as QCF text has them, spaces left out."""
    if a.codes:
        files = [a.codes / f'page-{n:03d}.json' for n in range(1, 605)]
    else:
        with ThreadPoolExecutor(4) as p:
            files = list(p.map(lambda n: fetched(WORDS.format(n=n), a.cache / f'words/page-{n:03d}.json'), range(1, 605)))
    words = {1: {}, 2: {}}
    for f in files:                                   # a V2 page can hold words that the answer for a neighbouring page lists
        answer = json.loads(f.read_text(encoding='utf-8'))
        if (answer.get('pagination') or {}).get('next_page'):
            sys.exit(f'{f}: not the whole page')
        for verse in answer['verses']:
            s, ayah = map(int, verse['verse_key'].split(':'))
            for w in verse['words']:
                for v in (1, 2):
                    words[v][s, ayah, w['position']] = (w[f'v{v}_page'], w[f'line_v{v}'], w[f'code_v{v}'].replace(' ', ''))
    out = {}
    for v, m in ((1, '1405'), (2, '1441')):
        pages = collections.defaultdict(dict)
        for _, (page, line, code) in sorted(words[v].items()):
            pages[page][line] = pages[page].get(line, '') + code
        if sorted(pages) != list(range(1, 605)):
            sys.exit(f'{m}: the word data does not give all 604 pages')
        out[m] = pages
    return out


def width(adv, codes):
    return sum(adv[ord(c)] for c in codes)


def sample(printed):
    """Run the code sample of README.md against the lines file and QCF V2 words of page 3."""
    block = re.search(r'<!-- lines-sample -->\n```js\n(.*?)```', (ROOT / 'README.md').read_text(encoding='utf-8'), re.S)
    if not block:
        return ['README.md has no code sample marked <!-- lines-sample -->']
    if not shutil.which('node'):
        return ['node is not here, so the code sample of README.md was not run']
    words = [{'code_v2': c} for _, codes in printed[2] for c in codes]
    want = [line for line, codes in printed[2] for _ in codes]
    js = ("import { readFileSync } from 'node:fs'\n"
          f"globalThis.fetch = async u => ({{ json: async () => JSON.parse(readFileSync({json.dumps(str(ROOT))} + '/' + u, 'utf8')) }})\n"
          f"const page = 3, words = {json.dumps(words)}\n{block[1]}\nconsole.log(JSON.stringify(words.map(w => w.line)))\n")
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 'sample.mjs'
        f.write_text(js, encoding='utf-8')
        r = subprocess.run(['node', str(f)], capture_output=True, text=True, timeout=60)
    if r.returncode or json.loads(r.stdout) != want:
        return ['the code sample of README.md: ' + (r.stderr.strip() or 'wrong lines')]
    return []


def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    for name in ('--fonts', '--qcf1', '--qcf2', '--codes'):
        a.add_argument(name, type=Path)
    a.add_argument('--cache', type=Path, default=Path.home() / '.cache/quran-fonts-check')
    a = a.parse_args()
    qcf = qcf_lines(a)
    printed = [p for p in json.loads((ROOT / 'index/hafs-kfgqpc-1441-lines.json').read_text(encoding='utf-8'))['pages']]
    layout = json.loads((ROOT / 'index/hafs-kfgqpc-1441-layout.json').read_text(encoding='utf-8'))['pages']
    faults, counted = sample(printed), collections.Counter()
    for n in range(1, 605):
        o4, q1 = advances(our_font(a, '1405', n)), advances(qcf_font(a, 1, n))
        for line, codes in qcf['1405'][n].items():
            counted['1405'] += 1
            d = width(o4, codes) / width(q1, codes) - 1
            if abs(d) > LIMIT:
                faults.append(f'1405 page {n} line {line}: {d:+.1%} against V1')
        o2, q2 = advances(our_font(a, '1441', n)), advances(qcf_font(a, 2, n))
        theirs = [width(q2, codes) for codes in qcf['1441'][n].values()]
        page = max(theirs) if n < 3 else statistics.median(theirs)     # pages 1 and 2 have lines of many widths
        share = {line: 2 * right - 1 for line, right, _ in layout[n - 1]['lines']}     # the print's line, in page widths
        for line, codes in printed[n - 1]:
            counted['1441'] += 1
            d = width(o2, codes) / page - 1
            if d > LIMIT or (n > 2 and share[line] > 0.97 * max(share.values()) and d < -LIMIT):
                faults.append(f'1441 page {n} line {line}: {d:+.1%} against the width of the page')
        for line, codes in qcf['1441'][n].items():
            counted['line_v2 outside'] += abs(width(o2, codes) / width(q2, codes) - 1) > LIMIT
    for x in faults[:50]:
        print('FAULT', x)
    print(f"lines checked: 1405 {counted['1405']}, 1441 {counted['1441']}")
    print(f"for information: {counted['line_v2 outside']} lines leave the limit when V2 text keeps line_v2")
    print('faults:', len(faults))
    sys.exit(1 if faults else 0)


if __name__ == '__main__':
    main()
