#!/usr/bin/env python3
"""results/ にある各方法の出力を、同じ物差しで数える。結果は results/summary.json と results/summary.md。

  python3 evaluate.py

数えるもの:
  headings      … 正解の見出しのうち、「#」で始まる行として出たものの数（空白の違いは無視）
  table_lines   … 「|」で始まる行の数 / table_blocks … 区切りの行（| --- |）の数＝表のかたまりの数
  rows_strict   … 正解の表の行のうち、セルが1つも違わずに Markdown の表の1行として出たものの数
  rows_loose    … 同じく、セルの中の空白の違いを無視したときの数
  values_strict … 正解の値のうち、出力にそのまま含まれるものの数
  values_loose  … 出力と正解の両方から空白と改行を全部取ったときに含まれるものの数
  ja_num_space  … 「日本語 数字」「数字 日本語」のように、日本語と数字の間に空白がある箇所の数
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'results')
S = os.path.join(HERE, 'samples')
KOCR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'kocrwork', 'samples')


def nows(s):
    return re.sub(r'\s+', '', s)


# ---- 正解 ----
o = json.load(open(os.path.join(KOCR, 'truth.json'), encoding='utf-8'))['order_digital']
order_vals = []
for k, v in o.items():       # MarkItDown の記事と同じ36個
    if k == 'items':
        for it in v:
            order_vals += [it['code'], it['name'], str(it['qty']), it['unit'], str(it['price']), f"{it['amount']:,}"]
    elif k in ('subtotal', 'tax', 'total'):
        order_vals.append(f'{v:,}')
    elif k.endswith('_date'):
        order_vals.append(v.replace('-', '/'))
    else:
        order_vals.append(v)
order_rows = [['品番', '品名', '数量', '単位', '単価', '金額']] + [
    [it['code'], it['name'], str(it['qty']), it['unit'], str(it['price']), f"{it['amount']:,}"] for it in o['items']]

h = json.load(open(os.path.join(S, 'truth_hokoku.json'), encoding='utf-8'))
hokoku_rows = [h['inspect_head']] + h['inspect_rows'] + [h['parts_head']] + h['parts_rows']
cells = []
for r in hokoku_rows + h['parts_sum']:
    for c in r:
        if c and c not in cells:
            cells.append(c)
hokoku_vals = [h['title']] + h['headings'] + h['paragraphs'] + h['bullets'] + h['steps'] + cells
TRUTH = {
    'order_digital': {'vals': order_vals, 'rows': order_rows, 'heads': []},
    'order_scan': {'vals': order_vals, 'rows': order_rows, 'heads': []},
    'order_scan_ocr': {'vals': order_vals, 'rows': order_rows, 'heads': []},
    'hokoku': {'vals': hokoku_vals, 'rows': hokoku_rows, 'heads': [h['title']] + h['headings'],
               'special': ['髙', '﨑', '㈱', '①', 'ｳｴｽ']},
}

JA = r'[ぁ-んァ-ヶ一-龥々]'


def evaluate(text, t):
    lines = text.splitlines()
    tl = [l.strip() for l in lines if l.strip().startswith('|')]
    sep = [l for l in tl if re.fullmatch(r'\|[\s\-:|]+\|?', l)]
    rows = [[c.strip().replace('&#124;', '|') for c in l.strip('|').split('|')] for l in tl if l not in sep]
    heads = [l for l in lines if l.startswith('#')]
    hn = [nows(l.lstrip('#')) for l in heads]
    flat = nows(text)
    r = {
        'chars': len(text), 'chars_no_space': len(flat),
        'heading_lines': len(heads), 'heading_levels': sorted({len(l) - len(l.lstrip('#')) for l in heads}),
        'headings': sum(1 for x in t['heads'] if nows(x) in hn), 'headings_total': len(t['heads']),
        'table_lines': len(tl), 'table_blocks': len(sep), 'col_counts': sorted({len(x) for x in rows}),
        'rows_strict': sum(1 for x in t['rows'] if x in rows),
        'rows_loose': sum(1 for x in t['rows'] if [nows(c) for c in x] in [[nows(c) for c in y] for y in rows]),
        'rows_total': len(t['rows']),
        'values_strict': sum(1 for v in t['vals'] if v in text),
        'values_loose': sum(1 for v in t['vals'] if nows(v) in flat),
        'values_total': len(t['vals']),
        'missing_loose': [v[:30] for v in t['vals'] if nows(v) not in flat],
        'missing_strict': [v[:30] for v in t['vals'] if v not in text][:12],
        'replacement_char': '�' in text,
        'ja_num_space': len(re.findall(f'{JA} [0-9]|[0-9] {JA}', text)),
        'ja_ja_space': len(re.findall(f'{JA} (?={JA})', text)),
    }
    if 'special' in t:
        r['special_missing'] = [c for c in t['special'] if c not in text]
    return r


out = {}
texts = {}
for f in sorted(glob.glob(os.path.join(R, '*.*'))):
    b = os.path.basename(f)
    m = re.fullmatch(r'(\w+?)\.(pypdfium2|pdfplumber|markitdown|docling_direct)\.(txt|md)', b)
    k = re.fullmatch(r'(\w+?)\.(\w+)\.kocrwork\.json', b)
    if m:
        name, method, text = m.group(1), m.group(2), open(f, encoding='utf-8').read()
    elif k:
        j = json.load(open(f, encoding='utf-8'))
        name, method, text = k.group(1), k.group(2) + '_kocrwork', j['ocr']['text']
        open(os.path.join(R, f'{name}.{method}.txt'), 'w', encoding='utf-8').write(text)   # 読みやすい形でも残す
        out.setdefault(name, {}).setdefault(method, {})['engine_sec'] = j['ocr']['seconds']
        out[name][method]['error'] = j['error']
    else:
        continue
    if name not in TRUTH:
        continue
    out.setdefault(name, {}).setdefault(method, {}).update(evaluate(text, TRUTH[name]))

# 正解そのものの中にある空白の数（比べるため）
ref = '\n'.join(hokoku_vals)
out['_truth'] = {'hokoku_ja_num_space': len(re.findall(f'{JA} [0-9]|[0-9] {JA}', ref)), 'hokoku_values': len(hokoku_vals),
                 'order_values': len(order_vals)}
json.dump(out, open(os.path.join(R, 'summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

md = []
for name in ('order_digital', 'hokoku', 'order_scan', 'order_scan_ocr'):
    md.append(f'## {name}\n')
    for method, r in out.get(name, {}).items():
        md.append(f"- **{method}**: 見出し {r['headings']}/{r['headings_total']}（#の行 {r['heading_lines']}・段 {r['heading_levels']}）"
                  f"／表の行 {r['table_lines']}・かたまり {r['table_blocks']}・列数 {r['col_counts']}"
                  f"／行の一致 {r['rows_strict']}（空白無視 {r['rows_loose']}）/{r['rows_total']}"
                  f"／値 {r['values_strict']}（空白無視 {r['values_loose']}）/{r['values_total']}"
                  f"／日本語と数字の間の空白 {r['ja_num_space']}・日本語どうしの間の空白 {r['ja_ja_space']}"
                  f"／字数 {r['chars_no_space']}" + (f"／{r['engine_sec']}秒" if 'engine_sec' in r else '')
                  + (f"／無い字 {r['special_missing']}" if r.get('special_missing') else '')
                  + (f"\n  - 空白を無視しても無い値: {r['missing_loose']}" if r['missing_loose'] else ''))
    md.append('')
open(os.path.join(R, 'summary.md'), 'w', encoding='utf-8').write('\n'.join(md))
print('\n'.join(md))
print(out['_truth'])
