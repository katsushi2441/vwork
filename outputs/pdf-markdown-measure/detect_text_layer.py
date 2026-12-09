#!/usr/bin/env python3
"""PDF に文字の層があるかを、ページごとに調べる（pypdfium2 だけを使う）。

  python detect_text_layer.py a.pdf b.pdf …        # 結果を表示
  python detect_text_layer.py --json a.pdf …       # JSON で出す

各ページの、空白を除いた文字数を数える。MIN_CHARS 未満のページは「文字なし（スキャン）」とみなす。
"""
import json
import sys

import pypdfium2 as pdfium

MIN_CHARS = 10   # これ未満なら文字の層が無いとみなす（ページ番号だけ、のようなページを拾わないため 0 ではなく 10）


def text_chars_per_page(path):
    """ページごとの、空白を除いた文字数。"""
    doc = pdfium.PdfDocument(path)
    try:
        counts = []
        for page in doc:
            textpage = page.get_textpage()
            text = textpage.get_text_range()
            counts.append(len(''.join(text.split())))
            textpage.close()
            page.close()
        return counts
    finally:
        doc.close()


def classify(path):
    counts = text_chars_per_page(path)
    scan_pages = [i + 1 for i, n in enumerate(counts) if n < MIN_CHARS]
    if not scan_pages:
        kind = 'text'       # 全ページに文字の層がある
    elif len(scan_pages) == len(counts):
        kind = 'scan'       # 全ページがスキャン
    else:
        kind = 'mixed'      # 混ざっている。ページごとに分ける
    return {'kind': kind, 'chars': counts, 'scan_pages': scan_pages}


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--json']
    out = {a: classify(a) for a in args}
    if '--json' in sys.argv:
        print(json.dumps({'pypdfium2': pdfium.PYPDFIUM_INFO.version, 'min_chars': MIN_CHARS, 'files': out}, ensure_ascii=False, indent=1))
    else:
        for a, r in out.items():
            print(a.split('/')[-1], r['kind'], r['chars'], 'OCR に回すページ:', r['scan_pages'] or 'なし')
