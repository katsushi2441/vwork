#!/usr/bin/env python3
"""複数ページで、見出し・段落・箇条書き・表が混ざった日本語の PDF を作る（会社名・人名・設備はすべて架空）。

  ../markitdown-measure/.venv/bin/python make_sample.py

python-docx で samples/hokoku.docx を作り、LibreOffice（headless）で samples/hokoku.pdf にする。
LibreOffice のプロファイルはこのフォルダの中に作り、終わったら消す。
正解（見出し・表のセル・本文の語）は samples/truth_hokoku.json に書く。
あわせて、1ページ目が文字・2ページ目がスキャンの samples/mixed.pdf も作る（文字の層の判定をページごとに確かめるため）。
"""
import json
import os
import shutil
import subprocess

from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Pt

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, 'samples')
KOCR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'kocrwork', 'samples')
os.makedirs(S, exist_ok=True)
FONT = 'Noto Sans CJK JP'

TITLE = '設備点検 月次報告書（2026年11月）'
H = ['1. 今月の概要', '1.1 見つかった不具合', '2. 点検結果の一覧', '3. 交換部品の発注', '4. 来月の予定']
PARAS = [
    '株式会社あおば精工（架空）の第一工場では、11月の定期点検を全24台のうち22台で終えました。残りの2台は、交換部品の入荷を待っています。',
    '点検は、設備保全課の髙橋 一郎と山﨑 恵の2名が、平日の始業前に行いました。記録は紙の点検表に手で書き、月末にまとめて入力しています。',
    '要修理は3台でした。どれも油圧まわりの不具合で、稼働は止めずに監視を続けています。',
    '下の表は、24台すべての結果です。ページをまたいで続きます。',
    '発注先は㈱みなと機材（架空）です。納期は12月10日の予定で、金額は税別です。',
]
BULLETS = ['プレス機 P-03: 油圧ホースににじみ', 'コンベヤ C-05: ベルトの片寄り', '旋盤 L-02: 切削油の漏れ ①']
STEPS = ['12月10日に部品を受け取る', '12月12日までに P-03 と C-05 を修理する', '12月20日に全24台を再点検する']

KINDS = [('プレス機', 'P'), ('コンベヤ', 'C'), ('旋盤', 'L'), ('フライス盤', 'F')]
PEOPLE = ['髙橋 一郎', '山﨑 恵']
BAD = {'P-03': ('要修理', '油圧ホースににじみ'), 'C-05': ('要修理', 'ベルトの片寄り'), 'L-02': ('要修理', '切削油の漏れ'),
       'F-04': ('未点検', '部品の入荷待ち'), 'P-06': ('未点検', '部品の入荷待ち')}
ROWS = []
for i in range(24):
    kind, pre = KINDS[i % 4]
    no = f'{pre}-{i // 4 + 1:02d}'          # P-01, C-01, L-01, F-01, P-02, …
    res, memo = BAD.get(no, ('良好', '異常なし'))
    ROWS.append([kind, no, f'2026/11/{4 + i:02d}', PEOPLE[i % 2], res, memo])
INSPECT_HEAD = ['設備', '番号', '点検日', '担当', '結果', '所見']

PARTS_HEAD = ['品番', '品名', '数量', '単位', '単価', '金額']
PARTS = [
    ['HP-2210', '油圧ホース 1/2インチ 2m', '2', '本', '8,400', '16,800'],
    ['BL-0450', '搬送ベルト 450mm幅', '1', '巻', '38,500', '38,500'],
    ['SL-0033', 'オイルシール 33mm', '4', '個', '1,250', '5,000'],
    ['WS-0010', 'ｳｴｽ（白）10kg', '3', '箱', '3,200', '9,600'],
]
PARTS_SUM = [['', '', '', '', '小計', '69,900'], ['', '', '', '', '消費税（10%）', '6,990'], ['', '', '', '', '合計', '76,890']]


def jp(run, size=None, bold=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def para(doc, text, style=None):
    p = doc.add_paragraph(style=style)
    jp(p.add_run(text), 10.5)
    return p


def heading(doc, text, level):
    h = doc.add_heading(level=level)
    jp(h.add_run(text))
    return h


def table(doc, head, rows):
    t = doc.add_table(rows=1, cols=len(head))
    t.style = 'Table Grid'
    for c, v in zip(t.rows[0].cells, head):
        c.text = ''
        jp(c.paragraphs[0].add_run(v), 9.5, True)
    for r in rows:
        cells = t.add_row().cells
        for c, v in zip(cells, r):
            c.text = ''
            jp(c.paragraphs[0].add_run(v), 9.5)
    return t


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


doc = Document()
st = doc.styles['Normal']
st.font.name = FONT
st.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
t = doc.add_paragraph(style='Title')
jp(t.add_run(TITLE))
heading(doc, H[0], 1)
para(doc, PARAS[0])
para(doc, PARAS[1])
heading(doc, H[1], 2)
para(doc, PARAS[2])
for b in BULLETS:
    para(doc, b, 'List Bullet')
page_break(doc)
heading(doc, H[2], 1)
para(doc, PARAS[3])
# 表を2ページ目の途中から始めて3ページ目へまたがせるため、行の高さを広めにする
tb = table(doc, INSPECT_HEAD, ROWS)
for row in tb.rows:
    row.height = Pt(34)
heading(doc, H[3], 1)
para(doc, PARAS[4])
table(doc, PARTS_HEAD, PARTS + PARTS_SUM)
heading(doc, H[4], 1)
for s in STEPS:
    para(doc, s, 'List Number')
docx = os.path.join(S, 'hokoku.docx')
doc.save(docx)

prof = os.path.join(HERE, 'lo_profile')
p = subprocess.run(['soffice', f'-env:UserInstallation=file://{prof}', '--headless', '--convert-to', 'pdf',
                    '--outdir', S, docx], capture_output=True, timeout=180)
shutil.rmtree(prof, ignore_errors=True)
print(p.stdout.decode('utf-8', 'replace').strip(), p.stderr.decode('utf-8', 'replace').strip()[-300:])

truth = {
    'title': TITLE, 'headings': H, 'paragraphs': PARAS, 'bullets': BULLETS, 'steps': STEPS,
    'inspect_head': INSPECT_HEAD, 'inspect_rows': ROWS,
    'parts_head': PARTS_HEAD, 'parts_rows': PARTS, 'parts_sum': [[r[4], r[5]] for r in PARTS_SUM],
}
json.dump(truth, open(os.path.join(S, 'truth_hokoku.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 見本の写し（Kurage OCR Work の見本は読むだけ）
for n in ('order_digital.pdf', 'order_scan.pdf'):
    shutil.copy(os.path.join(KOCR, n), os.path.join(S, n))

# 1ページ目が文字・2ページ目がスキャンの PDF
import pypdfium2 as pdfium
mixed = pdfium.PdfDocument.new()
a = pdfium.PdfDocument(os.path.join(S, 'hokoku.pdf'))
b = pdfium.PdfDocument(os.path.join(S, 'order_scan.pdf'))
mixed.import_pages(a, [0])
mixed.import_pages(b, [0])
mixed.save(os.path.join(S, 'mixed.pdf'))
print('pages hokoku.pdf =', len(a), ' mixed.pdf =', len(mixed))
