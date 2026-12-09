"""Kurage OCR Work の Docling エンジンを、同じプロセスの中で続けて呼んで測る。

使い方（kocrwork の venv の python で。kocrwork のコードは import するだけで変えない）:
  cd <kocrwork> && CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1 .venv/bin/python <このファイル> > result_measure.txt 2> result_measure.stderr

測るもの:
  1. import と、1回目・2回目の読み取りの秒数（pipeline.run をそのまま呼ぶ）
  2. 書類ごとに、tesseract のコマンドが何回・どんな引数で呼ばれたか（subprocess.run を包んで数える）
  3. Docling が返した文字のセルのうち、OCR 由来（from_ocr）がいくつか
  4. 表の数と形、正規表現で空白を詰める前の Markdown
  5. 参考: OCR の範囲をページ全体（OcrMode.FULL_PAGE）にしたとき（製品の設定ではない。このスクリプトの中だけ）
"""
import json
import os
import subprocess
import sys
import time

os.environ.setdefault('CUDA_VISIBLE_DEVICES', '')
os.environ.setdefault('HF_HUB_OFFLINE', '1')

KOCR = os.environ.get('KOCRWORK_ROOT', os.getcwd())
sys.path.insert(0, KOCR)
OUT = os.path.dirname(os.path.abspath(__file__))

CALLS = []
_orig_run = subprocess.run


def _run(cmd, *a, **k):
    t = time.time()
    try:
        r = _orig_run(cmd, *a, **k)
        rc = r.returncode
        return r
    except subprocess.CalledProcessError as e:
        rc = e.returncode
        raise
    finally:
        if isinstance(cmd, (list, tuple)) and cmd and 'tesseract' in str(cmd[0]):
            args = [c if not str(c).startswith('/tmp') else '<png>' for c in cmd]
            CALLS.append({'args': ' '.join(map(str, args)), 'rc': rc, 'sec': round(time.time() - t, 2)})


subprocess.run = _run

t0 = time.time()
from kocrwork import pipeline, engines  # noqa: E402
t_import_kocr = time.time() - t0

t0 = time.time()
import docling  # noqa: E402,F401
from docling.document_converter import DocumentConverter  # noqa: E402,F401
t_import_docling = time.time() - t0

import torch  # noqa: E402
print('torch.cuda.is_available =', torch.cuda.is_available())
print(f'import kocrwork {t_import_kocr:.2f}s / import docling {t_import_docling:.2f}s')

SAMPLES = ['order_digital.pdf', 'order_scan.pdf', 'order_print.png', 'order_fax_hand.png']


def summarize_calls(calls):
    kinds = {}
    for c in calls:
        a = c['args']
        if '--version' in a:
            k = 'version'
        elif '--list-langs' in a:
            k = 'list-langs'
        elif '--psm 0 -l osd' in a:
            k = 'osd(rc=%d)' % c['rc']
        else:
            k = 'ocr'
        kinds.setdefault(k, []).append(c)
    return {k: (len(v), round(sum(x['sec'] for x in v), 2)) for k, v in kinds.items()}, kinds


print('\n===== 1. 同じプロセスで続けて読む（pipeline.run・--llm none と同じ） =====')
rows = []
for rnd in (1, 2, 3):
    for name in SAMPLES:
        CALLS.clear()
        r = pipeline.run(os.path.join(KOCR, 'samples', name), 'docling', 'none')
        s, kinds = summarize_calls(CALLS)
        sc = r['score'] or {}
        rows.append((rnd, name, r['ocr']['seconds'], sc.get('rate'), sc.get('items_ok'), sc.get('items_total'), s))
        print(f"round{rnd} {name:20s} ocr={r['ocr']['seconds']:6.2f}s 一致={sc.get('rate')} 明細={sc.get('items_ok')}/{sc.get('items_total')} tesseract={s} err={r['error']!r}")
        if rnd == 1:
            ex = kinds.get('ocr', [])[:1] + [c for k, v in kinds.items() if k.startswith('osd') for c in v[:1]]
            for c in ex:
                print('     例:', c['args'], 'rc=', c['rc'])
            json.dump(r, open(os.path.join(OUT, f'run_{os.path.splitext(name)[0]}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print('\n===== 2. Docling の結果の中身（製品と同じ変換器 Docling._conv をそのまま使う） =====')
conv = engines.Docling._conv
fmt = conv.format_to_options
_k = [k for k in fmt if str(k).lower().endswith("pdf")][0]
po = fmt[_k].pipeline_options
print('ocr_options:', type(po.ocr_options).__name__, 'lang=', po.ocr_options.lang, 'mode=', po.ocr_options.mode,
      'psm=', po.ocr_options.psm, 'scale=', po.ocr_options.scale)
print('do_ocr=', po.do_ocr, 'do_table_structure=', po.do_table_structure,
      'table mode=', getattr(po.table_structure_options, 'mode', None),
      'do_cell_matching=', getattr(po.table_structure_options, 'do_cell_matching', None))
print('accelerator:', po.accelerator_options.device, po.accelerator_options.num_threads)
try:
    print('layout model:', po.layout_options.model_spec.name if hasattr(po.layout_options, 'model_spec') else po.layout_options)
except Exception as e:
    print('layout model: ?', e)
for k, fo in fmt.items():
    if str(k).lower().endswith(('pdf', 'image')):
        print(' ', k, 'pipeline=', fo.pipeline_cls.__name__, 'backend=', fo.backend.__name__)

from PIL import Image  # noqa: E402
import tempfile  # noqa: E402


def inspect(conv, name, tag):
    src = os.path.join(KOCR, 'samples', name)
    if not name.endswith('.pdf'):     # 製品と同じく、画像は RGB の PNG にして渡す
        tmp = os.path.join(tempfile.mkdtemp(prefix='docling-measure-'), 'docling.png')
        Image.open(src).convert('RGB').save(tmp)
        src = tmp
    CALLS.clear()
    t = time.time()
    res = conv.convert(src)
    sec = time.time() - t
    s, _ = summarize_calls(CALLS)
    doc = res.document
    md = doc.export_to_markdown()
    base = os.path.splitext(name)[0]
    open(os.path.join(OUT, f'md_{tag}_{base}.md'), 'w', encoding='utf-8').write(md)
    print(f'--- [{tag}] {name}: {sec:.2f}s status={res.status} tesseract={s}')
    try:
        for p in res.pages:
            cells = list(getattr(p, 'cells', None) or [])
            n_ocr = sum(1 for c in cells if getattr(c, 'from_ocr', False))
            print(f'    page{p.page_no}: 文字のセル {len(cells)} 個（うち OCR 由来 {n_ocr}）size={p.size}')
    except Exception as e:
        print('    pages を読めない:', e.__class__.__name__, e)
    labels = {}
    for it, _lv in doc.iterate_items():
        labels[str(getattr(it, 'label', '?'))] = labels.get(str(getattr(it, 'label', '?')), 0) + 1
    print('    要素:', labels)
    for i, tb in enumerate(doc.tables):
        d = tb.data
        prov = tb.prov[0] if tb.prov else None
        bb = [round(v) for v in prov.bbox.as_tuple()] if prov else None
        print(f'    表{i}: {d.num_rows}行×{d.num_cols}列 page={prov.page_no if prov else None} bbox={bb}')
    for it in list(doc.texts)[:3]:
        prov = it.prov[0] if it.prov else None
        print('    文字の例:', repr(it.text[:30]), str(it.label), [round(v) for v in prov.bbox.as_tuple()] if prov else None)
    return md, sec, res


for name in SAMPLES:
    md, sec, res = inspect(conv, name, 'product')
    if name == 'order_digital.pdf':
        print('    「佐藤 花子」（空白あり）が Docling の Markdown にあるか:', '佐藤 花子' in md, '／「佐藤花子」:', '佐藤花子' in md)
        try:
            df = res.document.tables[1].export_to_dataframe(doc=res.document)
        except TypeError:
            df = res.document.tables[1].export_to_dataframe()
        print('    明細の表を pandas に:', df.shape, list(df.columns))
        print(df.to_string())

print('\n===== 3. 参考（製品の設定ではない）: OCR の範囲をページ全体にする・OCR を切る =====')
from docling.datamodel.base_models import InputFormat  # noqa: E402
from docling.datamodel.pipeline_options import PdfPipelineOptions, TesseractCliOcrOptions, OcrMode  # noqa: E402
from docling.datamodel.accelerator_options import AcceleratorOptions  # noqa: E402
from docling.document_converter import PdfFormatOption, ImageFormatOption  # noqa: E402
from kocrwork import rules  # noqa: E402
import re  # noqa: E402


def make(do_ocr=True, mode=None, psm=None):
    p = PdfPipelineOptions()
    p.do_ocr = do_ocr
    p.do_table_structure = True
    kw = {'lang': ['jpn', 'eng']}
    if mode is not None:
        kw['mode'] = mode
    if psm is not None:
        kw['psm'] = psm
    p.ocr_options = TesseractCliOcrOptions(**kw)
    p.accelerator_options = AcceleratorOptions(device='cpu', num_threads=4)
    return DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=p),
                                             InputFormat.IMAGE: ImageFormatOption(pipeline_options=p)})


def rate(name, md):
    md2 = re.sub(r'(?<=[^\x00-\x7f]) (?=[^\x00-\x7f])', '', md)      # 製品と同じ後処理
    prof = pipeline.profiles()['order']
    got = pipeline.clean(prof, rules.extract(prof, md2))
    tr = pipeline.truth_for(os.path.join(KOCR, 'samples', name))
    sc = pipeline.score(prof, got, tr)
    return sc['rate'], sc['items_ok'], sc['items_total']


for tag, kw, names in (('noocr', dict(do_ocr=False), ['order_digital.pdf', 'order_scan.pdf']),
                       ('fullpage', dict(mode=OcrMode.FULL_PAGE), ['order_scan.pdf', 'order_print.png', 'order_fax_hand.png']),
                       ('fullpage_psm4', dict(mode=OcrMode.FULL_PAGE, psm=4), ['order_scan.pdf', 'order_print.png'])):
    c = make(**kw)
    for name in names:
        md, sec, _ = inspect(c, name, tag)
        print(f'    [{tag}] {name}: 一致={rate(name, md)} 文字数={len(md)}')
