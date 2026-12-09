"""Docling の初回と2回目以降の秒数、OCR に回った範囲と、OCR の文字が最後に残った数を測る。

使い方（kocrwork の venv の python で。kocrwork のコードは import するだけで変えない）:
  cd <kocrwork> && CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1 .venv/bin/python <このファイル> > result_timing.txt 2> result_timing.stderr

OCR の範囲と残った数は、Docling のクラスのメソッドをこのプロセスの中だけで包んで数える（ファイルは変えない）。
"""
import os
import statistics
import sys
import time

os.environ.setdefault('CUDA_VISIBLE_DEVICES', '')
os.environ.setdefault('HF_HUB_OFFLINE', '1')
KOCR = os.environ.get('KOCRWORK_ROOT', os.getcwd())
sys.path.insert(0, KOCR)

T = time.time()
from kocrwork import engines  # noqa: E402
t_kocr = time.time() - T

T = time.time()
from docling.datamodel.base_models import InputFormat  # noqa: E402
from docling.document_converter import DocumentConverter  # noqa: E402,F401
from docling.models.stages.ocr.tesseract_ocr_cli_model import TesseractOcrCliModel  # noqa: E402
t_docling = time.time() - T

LOG = {}
_rects = TesseractOcrCliModel.get_ocr_rects
_post = TesseractOcrCliModel.post_process_cells


def get_ocr_rects(self, page):
    r = _rects(self, page)
    LOG['page'] = (round(page.size.width), round(page.size.height))
    LOG['rects'] = [[round(v) for v in b.as_tuple()] for b in r]
    return r


def post_process_cells(self, ocr_cells, page, conv_res, priority=None):
    LOG['pdf_cells'] = len(list(page.cells))
    LOG['ocr_cells'] = len(ocr_cells)
    _post(self, ocr_cells, page, conv_res, priority)
    final = list(page.parsed_page.textline_cells)
    LOG['final_cells'] = len(final)
    LOG['final_from_ocr'] = sum(1 for c in final if c.from_ocr)


TesseractOcrCliModel.get_ocr_rects = get_ocr_rects
TesseractOcrCliModel.post_process_cells = post_process_cells

print(f'import kocrwork {t_kocr:.2f}s / import docling {t_docling:.2f}s')

eng = engines.ENGINES['docling']
T = time.time()
conv = eng._get()                      # 製品と同じ設定の変換器
print(f'変換器を作る（DocumentConverter）: {time.time() - T:.2f}s')

T = time.time()
conv.initialize_pipeline(InputFormat.PDF)   # レイアウトと表のモデルを読み込む
print(f'モデルの読み込み（initialize_pipeline）: {time.time() - T:.2f}s')

from PIL import Image  # noqa: E402
import tempfile  # noqa: E402


def src_of(name):
    p = os.path.join(KOCR, 'samples', name)
    if name.endswith('.pdf'):
        return p
    tmp = os.path.join(tempfile.mkdtemp(prefix='docling-measure-'), 'docling.png')
    Image.open(p).convert('RGB').save(tmp)
    return tmp


N = 5
for name in ['order_digital.pdf', 'order_scan.pdf', 'order_print.png', 'order_fax_hand.png']:
    src = src_of(name)
    secs = []
    for i in range(N):
        LOG.clear()
        T = time.time()
        res = conv.convert(src)
        secs.append(time.time() - T)
    print(f'{name}: ' + ' '.join(f'{s:.2f}' for s in secs) + f'  → 1回目 {secs[0]:.2f}s・2回目以降の中央値 {statistics.median(secs[1:]):.2f}s・最小 {min(secs):.2f}s')
    print(f'   ページ {LOG.get("page")}  OCR に回した範囲 {len(LOG.get("rects", []))} か所: {LOG.get("rects")}')
    print(f'   PDF の文字の層のセル {LOG.get("pdf_cells")}・OCR が返したセル {LOG.get("ocr_cells")}・最後に残ったセル {LOG.get("final_cells")}（うち OCR 由来 {LOG.get("final_from_ocr")}）')
print('load average:', os.getloadavg())
