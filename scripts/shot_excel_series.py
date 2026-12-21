#!/usr/bin/env python3
"""2026-12-22 vibeblog「業務のエクセル表 テンプレート」の記事と驚きショートの画像を作る。
/excel/ の一覧ページを 1280 幅で撮り、exbridge_jp/excel/img/ の表の画像から記入例の行を切り出す。
  /usr/bin/python3 vwork/scripts/shot_excel_series.py"""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

W = Path("/home/kojima/work")
BLOG = W / "vwork/blog/assets/2026-12-22-excel-template"
SHORT = W / "kurage/kosatsu/assets/2026-12-22-excelseries"
IMG = W / "exbridge_jp/excel/img"
BLOG.mkdir(parents=True, exist_ok=True); SHORT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto("https://exbridge.jp/excel/", wait_until="networkidle")
    pg.screenshot(path=str(BLOG / "excel-index.png"), full_page=True)
    b.close()

# 表の画像から、記入例のある上の部分を切る（box は元画像の座標）
crops = {
    "shift": (0, 0, 1400, 230),
    "task": (0, 0, 1400, 325),
    "nyukin": (0, 0, 1400, 285),
}
for name, box in crops.items():
    im = Image.open(IMG / f"{name}.png").convert("RGB").crop(box)
    im.save(BLOG / f"{name}.png")
    im.save(SHORT / f"{name}.png")
full = Image.open(BLOG / "excel-index.png")
print("index", full.size)

# 一覧ページは上の部分だけ使う（全体の撮影は消す）
full.crop((0, 0, 1280, 1000)).save(BLOG / "excel-index-top.png")
full.crop((90, 540, 1190, 1000)).save(SHORT / "excel-index-cards.png")
(BLOG / "excel-index.png").unlink()
