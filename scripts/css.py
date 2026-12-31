#!/usr/bin/env python3
"""Writes css/hafs-kfgqpc-1405.css and css/hafs-kfgqpc-1441.css."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEIGHTS = {'Thin': 100, 'ExtraLight': 200, 'Light': 300, 'Normal': 400, 'Bold': 700}


def css(m):
    out = [f'/* Fonts by Quran.ws (https://quran.ws). One family for each page: "hafs-kfgqpc-{m}-p001" to "hafs-kfgqpc-{m}-p604", the name of the file without its extension. */']
    for n in range(1, 605):
        for w, v in WEIGHTS.items():
            name = f'hafs-kfgqpc-{m}-p{n:03d}'
            out.append(f'@font-face{{font-family:"{name}";font-weight:{v};font-display:block;src:url("../hafs-kfgqpc-{m}/{w}/{name}.woff2") format("woff2")}}')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    for m in ('1405', '1441'):
        (ROOT / f'css/hafs-kfgqpc-{m}.css').write_text(css(m))
