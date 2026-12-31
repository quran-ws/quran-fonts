#!/usr/bin/env python3
"""Writes css/hafs-kfgqpc-1405.css and css/hafs-kfgqpc-1441.css."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEIGHTS = {'Thin': 100, 'ExtraLight': 200, 'Light': 300, 'Normal': 400, 'Bold': 700}


def css(m):
    out = [f'/* QuranWS {m}, by Quran.ws (https://quran.ws). One family for each page: "QuranWS {m} P001" to "QuranWS {m} P604". */']
    for n in range(1, 605):
        for w, v in WEIGHTS.items():
            out.append(f'@font-face{{font-family:"QuranWS {m} P{n:03d}";font-weight:{v};font-display:block;src:url("../hafs-kfgqpc-{m}/{w}/quranws-{m}-p{n:03d}.woff2") format("woff2")}}')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    for m in ('1405', '1441'):
        (ROOT / f'css/hafs-kfgqpc-{m}.css').write_text(css(m))
