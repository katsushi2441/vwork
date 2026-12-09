#!/usr/bin/env python3
"""pdfplumber で、字の大きさから見出しを拾えるかを試す。

  ../markitdown-measure/.venv/bin/python headings_by_size.py samples/hokoku.pdf

本文でいちばん多い字の大きさを「本文」とし、その1.2倍より大きい行を見出しとみなす。大きい順に #, ##, ### を付ける。
出力: results/<見本>.headings_by_size.txt
"""
import collections
import os
import sys

import pdfplumber

HERE = os.path.dirname(os.path.abspath(__file__))


def heading_lines(path):
    lines = []
    with pdfplumber.open(path) as pdf:
        sizes = collections.Counter(round(c['size'], 1) for p in pdf.pages for c in p.chars if c['text'].strip())
        body = sizes.most_common(1)[0][0]
        for no, page in enumerate(pdf.pages, 1):
            for line in page.extract_text_lines():
                size = max(round(c['size'], 1) for c in line['chars'])
                if size > body * 1.2:
                    lines.append((no, size, line['text']))
    levels = {s: i + 1 for i, s in enumerate(sorted({s for _, s, _ in lines}, reverse=True))}
    return body, sizes, [(no, size, '#' * levels[size] + ' ' + text) for no, size, text in lines]


if __name__ == '__main__':
    for path in sys.argv[1:]:
        body, sizes, lines = heading_lines(path)
        out = [f'本文の字の大きさ {body}  大きさごとの字数 {dict(sizes.most_common(6))}'] + [f'p{no} {size} {text}' for no, size, text in lines]
        print('\n'.join(out))
        name = os.path.splitext(os.path.basename(path))[0]
        open(os.path.join(HERE, 'results', name + '.headings_by_size.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
