#!/usr/bin/env python3
"""Docling を直接呼ぶ（Kurage OCR Work と同じ設定・CPU のみ）。kocrwork の後処理を通さない出力を見るため。

  CUDA_VISIBLE_DEVICES= TESSDATA_PREFIX=<kocrwork>/tessdata <kocrwork>/.venv/bin/python docling_direct.py a.pdf …

出力: results/<見本>.docling_direct.md と results/timings_docling_direct.json
1件目はモデルの読み込みを含む。同じプロセスで続けて読む2回目の秒数も取る。
"""
import json
import os
import sys
import time
from importlib.metadata import version

t0 = time.time()
from docling.datamodel.accelerator_options import AcceleratorOptions
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TesseractCliOcrOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
t_import = time.time() - t0

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'results')
po = PdfPipelineOptions()
po.do_ocr = True
po.do_table_structure = True
po.ocr_options = TesseractCliOcrOptions(lang=['jpn', 'eng'], force_full_page_ocr=False)
po.accelerator_options = AcceleratorOptions(device='cpu', num_threads=4)
conv = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=po)})

out = {'docling': version('docling'), 'import_sec': round(t_import, 2), 'files': {}}
for path in sys.argv[1:]:
    name = os.path.splitext(os.path.basename(path))[0]
    secs = []
    for _ in range(2):
        t0 = time.time()
        md = conv.convert(path).document.export_to_markdown()
        secs.append(round(time.time() - t0, 2))
    open(os.path.join(R, f'{name}.docling_direct.md'), 'w', encoding='utf-8').write(md)
    out['files'][name] = {'first_sec': secs[0], 'second_sec': secs[1], 'chars': len(md)}
    print(name, out['files'][name], flush=True)
json.dump(out, open(os.path.join(R, 'timings_docling_direct.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
