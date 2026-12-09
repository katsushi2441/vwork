#!/usr/bin/env python3
"""文字の層を使う3つの方法で PDF を読み、出力と秒数を results/ に残す。

  ../markitdown-measure/.venv/bin/python measure.py [pdf …]

 (a) pypdfium2  … 文字の層をそのまま取り出す（素の文字）
 (b) pdfplumber … 表を extract して自分で Markdown の表に組み、表の外の行はそのまま並べる
 (c) MarkItDown … convert().text_content
出力: results/<見本>.pypdfium2.txt / .pdfplumber.md / .markitdown.md と results/timings_light.json
"""
import json
import os
import sys
import time
from importlib.metadata import version

import pdfplumber
import pypdfium2 as pdfium
from markitdown import MarkItDown

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, 'samples')
R = os.path.join(HERE, 'results')
os.makedirs(R, exist_ok=True)


# ---- (a) pypdfium2 ----
def by_pypdfium2(path):
    doc = pdfium.PdfDocument(path)
    try:
        pages = []
        for page in doc:
            tp = page.get_textpage()
            pages.append(tp.get_text_range())
            tp.close()
            page.close()
        return '\n\n'.join(pages)
    finally:
        doc.close()


# ---- (b) pdfplumber ----
def md_table(rows):
    """extract() の結果（行のリスト）を Markdown の表にする。セルの中の改行は詰め、縦線は逃がす。"""
    def cell(v):
        return (v or '').replace('\n', '').replace('|', '\\|').strip()
    rows = [[cell(v) for v in r] for r in rows]
    out = ['| ' + ' | '.join(rows[0]) + ' |', '|' + ' --- |' * len(rows[0])]
    out += ['| ' + ' | '.join(r) + ' |' for r in rows[1:]]
    return '\n'.join(out)


def by_pdfplumber(path):
    parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            tables = page.find_tables()
            blocks = [(t.bbox[1], md_table(t.extract())) for t in tables]
            rest = page
            for t in tables:                       # 表の外の文字だけを残す
                rest = rest.outside_bbox(t.bbox)
            for line in rest.extract_text_lines():
                blocks.append((line['top'], line['text']))
            body, prev_table = [], False
            for _, b in sorted(blocks, key=lambda x: x[0]):   # 上から順に並べる
                is_table = b.startswith('| ')
                if body and (is_table or prev_table):
                    body.append('')
                body.append(b)
                prev_table = is_table
            parts.append('\n'.join(body))
    return '\n\n'.join(parts)


# ---- (c) MarkItDown ----
_md = MarkItDown()


def by_markitdown(path):
    return _md.convert(path).text_content


METHODS = [('pypdfium2', by_pypdfium2, 'txt'), ('pdfplumber', by_pdfplumber, 'md'), ('markitdown', by_markitdown, 'md')]

if __name__ == '__main__':
    files = sys.argv[1:] or [os.path.join(S, n) for n in ('order_digital.pdf', 'hokoku.pdf', 'order_scan.pdf', 'mixed.pdf')]
    tpath = os.path.join(R, 'timings_light.json')
    out = json.load(open(tpath, encoding='utf-8')) if os.path.exists(tpath) else {}
    out['versions'] = {k: version(k) for k in ('pypdfium2', 'pdfplumber', 'pdfminer.six', 'markitdown')}
    out['python'] = sys.version.split()[0]
    out.setdefault('files', {})
    for path in files:
        name = os.path.splitext(os.path.basename(path))[0]
        rec = {}
        for key, fn, ext in METHODS:
            secs, text, err = [], '', None
            for _ in range(5):
                t0 = time.time()
                try:
                    text = fn(path)
                except Exception as e:
                    err = f'{type(e).__name__}: {e}'[:300]
                secs.append(round(time.time() - t0, 4))
            rec[key] = {'first_sec': secs[0], 'median_sec': sorted(secs[1:])[2], 'error': err,
                        'chars': len(text), 'chars_stripped': len(''.join(text.split()))}
            open(os.path.join(R, f'{name}.{key}.{ext}'), 'w', encoding='utf-8').write(text)
            print(name, key, rec[key])
        out['files'][name] = rec
    json.dump(out, open(tpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
