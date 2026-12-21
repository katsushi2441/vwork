#!/usr/bin/env python3
"""make_zaiko_excel.py で作った在庫管理表を LibreOffice（headless）で再計算して、数式の値を確かめる。
あわせて記事用のシートの画像（在庫一覧・入出庫記録・棚卸表）を blog/assets/2026-12-22-zaiko-excel/ に書き出す。

  /usr/bin/python3 vwork/scripts/check_zaiko_excel.py
作業フォルダ: vwork/outputs/zaiko_excel_check/（commit しない）
"""
import shutil
import subprocess
import sys
from pathlib import Path

from openpyxl import load_workbook
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
ASSET = ROOT / "blog/assets/2026-12-22-zaiko-excel"
SRC = ASSET / "zaiko-kanri-hyo.xlsx"
W = ROOT / "outputs/zaiko_excel_check"


def recalc(path: Path, outdir: Path, fmt="xlsx") -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{W}/lo",
                    "--convert-to", fmt, "--outdir", str(outdir), str(path)],
                   check=True, capture_output=True, timeout=300)
    return outdir / (path.stem + "." + fmt)


def main():
    if W.exists():
        shutil.rmtree(W)
    W.mkdir(parents=True)
    shutil.copy(SRC, W / "in.xlsx")
    out = recalc(W / "in.xlsx", W / "out")
    wb = load_workbook(out, data_only=True)
    z = wb["在庫一覧"]
    got = {z[f"A{r}"].value: (z[f"G{r}"].value, z[f"I{r}"].value) for r in range(2, 10)}
    # 見本の入出庫記録から手で足し引きした値
    want = {"A-001": (650, None), "A-002": (450, None), "A-003": (600, None), "B-001": (28, None),
            "B-002": (11, "要発注"), "B-003": (4, "要発注"), "C-001": (40, "要発注"), "C-002": (2, "要発注")}
    ng = [k for k in want if (got.get(k)[0], got.get(k)[1] or None) != want[k]]
    print("在庫一覧:", got)

    # 品番なし・マイナス・棚卸の差異
    wb2 = load_workbook(W / "in.xlsx")
    wb2["棚卸表"]["F4"] = 640
    wb2["棚卸表"]["F5"] = 450
    lg = wb2["入出庫記録"]
    lg["B20"], lg["D20"], lg["E20"] = "Z-999", "入庫", 5
    lg["B21"], lg["D21"], lg["E21"] = "C-002", "出庫", 5
    wb2.save(W / "t2.xlsx")
    out2 = recalc(W / "t2.xlsx", W / "out2")
    # 記事の棚卸表の画像は、見本のまま実在庫を2行だけ入れたもの
    wb4 = load_workbook(W / "in.xlsx")
    wb4["棚卸表"]["F4"] = 640
    wb4["棚卸表"]["F5"] = 450
    wb4.save(W / "t3.xlsx")
    out3 = recalc(W / "t3.xlsx", W / "out3")
    wb3 = load_workbook(out2, data_only=True)
    checks = {
        "品番なし": wb3["入出庫記録"]["C20"].value == "品番なし",
        "マイナス": (wb3["在庫一覧"]["G9"].value, wb3["在庫一覧"]["I9"].value) == (-3, "マイナス"),
        "棚卸差異-10": wb3["棚卸表"]["G4"].value == -10,
        "棚卸差異0": wb3["棚卸表"]["G5"].value == 0,
        "棚卸 未入力は空": wb3["棚卸表"]["G6"].value in (None, ""),
    }
    print("追加の確かめ:", checks)

    # 記事用の画像
    for name, area, src in [("zaiko-ichiran", "A1:I9", out), ("nyushukko", "A1:G19", out),
                            ("tanaoroshi", "A1:H11", out3)]:
        sheet = {"zaiko-ichiran": "在庫一覧", "nyushukko": "入出庫記録", "tanaoroshi": "棚卸表"}[name]
        wb = load_workbook(src)
        for ws in wb.worksheets:
            if ws.title != sheet:
                ws.sheet_state = "hidden"
        ws = wb[sheet]
        wb.active = wb.worksheets.index(ws)
        ws.print_area = area
        ws.page_setup.orientation = "landscape"
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = ws.page_setup.fitToHeight = 1
        ws.print_options.gridLines = True
        x = W / f"shot_{name}.xlsx"
        wb.save(x)
        pdf = recalc(x, W / "pdf", "pdf")
        subprocess.run(["pdftoppm", "-r", "130", "-png", "-singlefile", str(pdf), str(W / "pdf" / name)], check=True)
        im = Image.open(W / "pdf" / f"{name}.png").convert("RGB")
        bbox = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
        im = im.crop((max(bbox[0] - 16, 0), max(bbox[1] - 16, 0), bbox[2] + 16, bbox[3] + 16))
        im.save(ASSET / f"{name}.png")
        print("画像:", ASSET / f"{name}.png", im.size)

    if ng or not all(checks.values()):
        print("NG:", ng, checks)
        sys.exit(1)
    print("OK: 数式の値はすべて手計算と一致")


if __name__ == "__main__":
    main()
