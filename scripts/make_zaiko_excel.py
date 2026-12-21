#!/usr/bin/env python3
"""vibeblog「在庫管理 エクセル」の記事に付ける在庫管理表（.xlsx）を作る。

シートは 使い方・品目マスタ・入出庫記録・在庫一覧・棚卸表 の5枚。
現在庫は入出庫記録から SUMIFS で出す（在庫の数を手で上書きしない作り）。
見本のデータは架空の品目。

  /usr/bin/python3 vwork/scripts/make_zaiko_excel.py
出力: vwork/blog/assets/2026-12-22-zaiko-excel/zaiko-kanri-hyo.xlsx
"""
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parent.parent / "blog/assets/2026-12-22-zaiko-excel/zaiko-kanri-hyo.xlsx"

N = 1000      # 品目マスタ・在庫一覧・棚卸表の行数（2〜1001行）
NLOG = 5000   # 入出庫記録の行数（2〜5001行）

HEAD_FILL = PatternFill("solid", fgColor="0089A1")
HEAD_FONT = Font(bold=True, color="FFFFFF")
CALC_FILL = PatternFill("solid", fgColor="EEF5F7")   # 数式の列（触らない）
INPUT_FILL = PatternFill("solid", fgColor="FFFBE6")  # 入力する列
THIN = Side(style="thin", color="C9D6DB")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

ITEMS = [
    # 品番, 品名, 分類, 単位, 保管場所, 発注点, 発注量, 仕入先
    ("A-001", "六角ボルト M8×30", "部品", "本", "棚A-1", 200, 500, "見本商事"),
    ("A-002", "六角ナット M8", "部品", "個", "棚A-1", 200, 500, "見本商事"),
    ("A-003", "平ワッシャー M8", "部品", "個", "棚A-2", 300, 1000, "見本商事"),
    ("B-001", "結束バンド 200mm", "消耗品", "袋", "棚B-1", 10, 20, "サンプル資材"),
    ("B-002", "養生テープ 50mm", "消耗品", "巻", "棚B-1", 12, 24, "サンプル資材"),
    ("B-003", "軍手（10双組）", "消耗品", "組", "棚B-2", 5, 10, "サンプル資材"),
    ("C-001", "段ボール箱 60サイズ", "梱包材", "枚", "倉庫2", 50, 100, "例示パッケージ"),
    ("C-002", "緩衝材 エアキャップ", "梱包材", "巻", "倉庫2", 3, 5, "例示パッケージ"),
]

LOG = [
    # 日付, 品番, 区分, 数量, 担当, メモ
    (date(2026, 12, 1), "A-001", "入庫", 800, "山田", "期首の在庫"),
    (date(2026, 12, 1), "A-002", "入庫", 800, "山田", "期首の在庫"),
    (date(2026, 12, 1), "A-003", "入庫", 1200, "山田", "期首の在庫"),
    (date(2026, 12, 1), "B-001", "入庫", 30, "山田", "期首の在庫"),
    (date(2026, 12, 1), "B-002", "入庫", 20, "山田", "期首の在庫"),
    (date(2026, 12, 1), "B-003", "入庫", 8, "山田", "期首の在庫"),
    (date(2026, 12, 1), "C-001", "入庫", 150, "山田", "期首の在庫"),
    (date(2026, 12, 1), "C-002", "入庫", 6, "山田", "期首の在庫"),
    (date(2026, 12, 3), "A-001", "出庫", 350, "佐藤", "組立ライン"),
    (date(2026, 12, 3), "A-002", "出庫", 350, "佐藤", "組立ライン"),
    (date(2026, 12, 5), "B-002", "出庫", 9, "鈴木", "出荷場"),
    (date(2026, 12, 8), "A-001", "出庫", 300, "佐藤", "組立ライン"),
    (date(2026, 12, 8), "A-003", "出庫", 600, "佐藤", "組立ライン"),
    (date(2026, 12, 10), "C-001", "出庫", 110, "鈴木", "出荷場"),
    (date(2026, 12, 12), "A-001", "入庫", 500, "山田", "発注分の入荷"),
    (date(2026, 12, 15), "B-003", "出庫", 4, "鈴木", "現場"),
    (date(2026, 12, 18), "C-002", "出庫", 4, "鈴木", "出荷場"),
    (date(2026, 12, 20), "B-001", "調整", -2, "山田", "棚卸の差異"),
]


def header(ws, cols, widths):
    for i, (name, w) in enumerate(zip(cols, widths), start=1):
        c = ws.cell(row=1, column=i, value=name)
        c.fill, c.font, c.border = HEAD_FILL, HEAD_FONT, BORDER
        c.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[c.column_letter].width = w
    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 22


def paint(ws, col_letters, fill, last, first=2):
    for col in col_letters:
        for r in range(first, last + 1):
            ws[f"{col}{r}"].fill = fill


def main():
    wb = Workbook()

    # ---- 使い方 ----
    ws = wb.active
    ws.title = "使い方"
    ws.column_dimensions["A"].width = 100
    lines = [
        "在庫管理表（エクセル）　株式会社エクスブリッジ",
        "",
        "【この表の考え方】在庫の数は手で書き換えず、入庫と出庫を1行ずつ記録して、現在庫は数式で出します。",
        "",
        "1. 品目マスタ … 扱う品目を1行に1つ登録します（品番は重ならないように）。発注点＝この数を下回ったら発注する目安。",
        "2. 入出庫記録 … 入った・出たを1行ずつ足していきます。区分は「入庫」「出庫」「調整」から選びます。",
        "   ・数量はいつもプラスで書きます（出庫も 50 のように）。棚卸の差異を直すときだけ「調整」で、増えたら＋、減ったら－。",
        "   ・品名は品番から自動で出ます。品番が品目マスタに無いと「品番なし」と出ます。",
        "   ・書き間違えたら、その行を消さずに逆の行（入庫の取り消しなら同じ数の出庫）を足すと、あとから経緯が追えます。",
        "3. 在庫一覧 … 品番ごとの 入庫計・出庫計・調整計・現在庫 を数式で出します。現在庫が発注点以下だと「要発注」と出ます。",
        "4. 棚卸表 … 帳簿の在庫が自動で入ります。数えた数を「実在庫」に書くと差異が出ます。",
        "   差異があったら、入出庫記録に「調整」の行を足して帳簿を合わせます（在庫一覧の数字は直接書き換えない）。",
        "",
        "【色の意味】黄色＝入力する欄　水色＝数式の欄（消さない・上書きしない）",
        "【見本のデータ】品目マスタと入出庫記録に架空の見本が入っています。使うときは見本の行を消してください。",
        "【大きさ】品目は1,000行、入出庫記録は5,000行まで数式が入っています。足りなくなったら最終行の数式を下へコピーします。",
        "",
        "エクセルで回らなくなってきたときの目安は、記事「在庫管理 エクセル｜在庫管理表の作り方と数式、システムに替える目安」に書きました。",
        "https://exbridge.jp/vibeblog/2026-12-22-zaiko-kanri-excel-hyo-tsukurikata.html",
    ]
    for i, t in enumerate(lines, start=1):
        c = ws.cell(row=i, column=1, value=t)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws["A1"].font = Font(bold=True, size=14)

    # ---- 品目マスタ ----
    m = wb.create_sheet("品目マスタ")
    header(m, ["品番", "品名", "分類", "単位", "保管場所", "発注点", "発注量（目安）", "仕入先"],
           [10, 26, 10, 7, 11, 9, 13, 16])
    for r, row in enumerate(ITEMS, start=2):
        for cidx, v in enumerate(row, start=1):
            m.cell(row=r, column=cidx, value=v)
    paint(m, "ABCDEFGH", INPUT_FILL, N + 1)

    # ---- 入出庫記録 ----
    lg = wb.create_sheet("入出庫記録")
    header(lg, ["日付", "品番", "品名（自動）", "区分", "数量", "担当", "メモ"],
           [12, 10, 26, 8, 8, 10, 22])
    for r, (d, code, kind, qty, who, memo) in enumerate(LOG, start=2):
        lg.cell(row=r, column=1, value=d).number_format = "yyyy/mm/dd"
        lg.cell(row=r, column=2, value=code)
        lg.cell(row=r, column=4, value=kind)
        lg.cell(row=r, column=5, value=qty)
        lg.cell(row=r, column=6, value=who)
        lg.cell(row=r, column=7, value=memo)
    last = NLOG + 1
    for r in range(2, last + 1):
        lg[f"C{r}"] = (f'=IF(B{r}="","",IFERROR(INDEX(品目マスタ!$B$2:$B${N+1},'
                       f'MATCH(B{r},品目マスタ!$A$2:$A${N+1},0)),"品番なし"))')
        lg[f"A{r}"].number_format = "yyyy/mm/dd"
    paint(lg, "ABDEFG", INPUT_FILL, last)
    paint(lg, "C", CALC_FILL, last)
    for r in range(2, last + 1):
        lg[f"E{r}"].number_format = "#,##0"
        lg[f"D{r}"].alignment = Alignment(horizontal="center")
    dv = DataValidation(type="list", formula1='"入庫,出庫,調整"', allow_blank=True,
                        showErrorMessage=True, errorTitle="区分", error="入庫・出庫・調整から選んでください")
    lg.add_data_validation(dv)
    dv.add(f"D2:D{last}")
    dv2 = DataValidation(type="list", formula1=f"=品目マスタ!$A$2:$A${N+1}", allow_blank=True,
                         showErrorMessage=False)
    lg.add_data_validation(dv2)
    dv2.add(f"B2:B{last}")
    lg.conditional_formatting.add(
        f"C2:C{last}",
        FormulaRule(formula=['$C2="品番なし"'], font=Font(color="C0392B", bold=True)))

    # ---- 在庫一覧 ----
    z = wb.create_sheet("在庫一覧")
    header(z, ["品番", "品名", "単位", "入庫計", "出庫計", "調整計", "現在庫", "発注点", "状態"],
           [10, 26, 7, 9, 9, 9, 9, 9, 10])
    rng_code = f"入出庫記録!$B$2:$B${last}"
    rng_kind = f"入出庫記録!$D$2:$D${last}"
    rng_qty = f"入出庫記録!$E$2:$E${last}"
    for r in range(2, N + 2):
        z[f"A{r}"] = f'=IF(品目マスタ!A{r}="","",品目マスタ!A{r})'
        z[f"B{r}"] = f'=IF(A{r}="","",品目マスタ!B{r})'
        z[f"C{r}"] = f'=IF(A{r}="","",品目マスタ!D{r})'
        z[f"D{r}"] = f'=IF(A{r}="","",SUMIFS({rng_qty},{rng_code},A{r},{rng_kind},"入庫"))'
        z[f"E{r}"] = f'=IF(A{r}="","",SUMIFS({rng_qty},{rng_code},A{r},{rng_kind},"出庫"))'
        z[f"F{r}"] = f'=IF(A{r}="","",SUMIFS({rng_qty},{rng_code},A{r},{rng_kind},"調整"))'
        z[f"G{r}"] = f'=IF(A{r}="","",D{r}-E{r}+F{r})'
        z[f"H{r}"] = f'=IF(A{r}="","",品目マスタ!F{r})'
        z[f"I{r}"] = (f'=IF(A{r}="","",IF(G{r}<0,"マイナス",'
                      f'IF(AND(H{r}<>"",G{r}<=H{r}),"要発注","")))')
    paint(z, "ABCDEFGHI", CALC_FILL, N + 1)
    for r in range(2, N + 2):
        for col in "DEFGH":
            z[f"{col}{r}"].number_format = "#,##0"
        z[f"I{r}"].alignment = Alignment(horizontal="center")
    z.conditional_formatting.add(
        f"A2:I{N+1}",
        FormulaRule(formula=['$I2="要発注"'], fill=PatternFill("solid", fgColor="FFE08A")))
    z.conditional_formatting.add(
        f"A2:I{N+1}",
        FormulaRule(formula=['$I2="マイナス"'], fill=PatternFill("solid", fgColor="F8C9C4")))

    # ---- 棚卸表 ----
    t = wb.create_sheet("棚卸表")
    t["A1"] = "棚卸日"
    t["B1"] = date(2026, 12, 31)
    t["B1"].number_format = "yyyy/mm/dd"
    t["B1"].fill = INPUT_FILL
    t["C1"] = "担当"
    t["D1"].fill = INPUT_FILL
    t["A1"].font = t["C1"].font = Font(bold=True)
    cols = ["品番", "品名", "保管場所", "単位", "帳簿在庫", "実在庫（数えた数）", "差異", "メモ"]
    widths = [10, 26, 11, 7, 10, 16, 9, 22]
    for i, (name, w) in enumerate(zip(cols, widths), start=1):
        c = t.cell(row=3, column=i, value=name)
        c.fill, c.font, c.border = HEAD_FILL, HEAD_FONT, BORDER
        c.alignment = Alignment(horizontal="center")
        t.column_dimensions[c.column_letter].width = w
    t.freeze_panes = "A4"
    for i in range(N):
        r, src = 4 + i, 2 + i
        t[f"A{r}"] = f'=IF(品目マスタ!A{src}="","",品目マスタ!A{src})'
        t[f"B{r}"] = f'=IF(A{r}="","",品目マスタ!B{src})'
        t[f"C{r}"] = f'=IF(A{r}="","",品目マスタ!E{src})'
        t[f"D{r}"] = f'=IF(A{r}="","",品目マスタ!D{src})'
        t[f"E{r}"] = f'=IF(A{r}="","",在庫一覧!G{src})'
        t[f"G{r}"] = f'=IF(OR(A{r}="",F{r}=""),"",F{r}-E{r})'
    paint(t, "ABCDEG", CALC_FILL, N + 3, first=4)
    paint(t, "FH", INPUT_FILL, N + 3, first=4)
    for r in range(4, N + 4):
        for col in "EFG":
            t[f"{col}{r}"].number_format = "#,##0"
    t.conditional_formatting.add(
        f"G4:G{N+3}",
        FormulaRule(formula=['AND($G4<>"",$G4<>0)'], fill=PatternFill("solid", fgColor="F8C9C4")))
    t.print_title_rows = "3:3"
    t.page_setup.orientation = "portrait"
    t.page_setup.fitToWidth = 1
    t.page_setup.fitToHeight = 0
    t.sheet_properties.pageSetUpPr.fitToPage = True

    wb.active = 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
