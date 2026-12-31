#!/usr/bin/env python3
"""index/hafs-kfgqpc-1441-lines.json: for each page, the printed lines and the QCF V2 codes on each, in reading order.

An app that keeps QCF V2 text takes its line numbers from this file in place of `line_v2`. Made from
index/hafs-kfgqpc-1441.json; where the index draws two QCF codes with one of its own (and the reverse), the QCF codes
are written. `lines.py` writes the file, `lines.py --check` says whether it is the one the index gives.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = 'hafs-kfgqpc-1441'


def made():
    index = json.loads((ROOT / f'index/{NAME}.json').read_text(encoding='utf-8'))
    pages = []
    for page in index['pages']:
        stands_for = {}
        for x in page.get('qpc_only', []):
            first, *rest = x['same_as']
            stands_for[first] = x['codes']
            stands_for.update({c: [] for c in rest})
        lines = {}
        for row in page['codes']:
            code, line = row[0], row[6]
            lines[line] = lines.get(line, '') + ''.join(chr(int(c, 16)) for c in stands_for.get(code, [code]))
        pages.append([[n, lines[n]] for n in sorted(lines)])
    head = {'format': 'quran.ws word-font lines', 'format_version': 1, 'author': 'Quran.ws', 'url': 'https://quran.ws', 'identifier': NAME,
            'line_fields': ['line', 'codes'], 'pages': pages}
    return json.dumps(head, ensure_ascii=False, separators=(',', ':')) + '\n'


if __name__ == '__main__':
    out, text = ROOT / f'index/{NAME}-lines.json', made()
    if '--check' in sys.argv:
        sys.exit(0 if out.is_file() and out.read_text(encoding='utf-8') == text else f'{out.name} is not the file that the index gives: run scripts/lines.py')
    out.write_text(text, encoding='utf-8')
    print(out, len(text.encode()), 'bytes')
