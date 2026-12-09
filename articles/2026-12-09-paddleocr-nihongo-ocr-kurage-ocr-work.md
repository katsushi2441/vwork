---
title: "PaddleOCR で日本語の注文書を読む実装｜pypdfium2・Tesseract・Docling と使い分けた AI-OCR の Kurage OCR Work"
emoji: "🧾"
type: "tech"
topics: ["paddleocr", "ocr", "python", "pypdfium2", "docling"]
description: "PaddleOCR で日本語の注文書を読む実装の記録です。PDF は pypdfium2 で画像にし、PaddleOCR 3.7 を CPU で動かし、読んだ文字を行にまとめ直して項目を拾います。Tesseract・OCRmyPDF・Docling との使い分け、oneDNN を切った理由、lang の指定がモデル名の指定で無視される話まで、AI-OCR の製品「Kurage OCR Work」のコードと実測で書きました。"
seo_title: "PaddleOCRで日本語の注文書を読む実装と設定"
head_keyword: "PaddleOCR 日本語"
og_stat: "PaddleOCR"
og_stat_label: "日本語の注文書を読む実装と設定"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "PaddleOCR を CPU だけで動かして日本語の注文書を読む。設定と、行のまとめ直しと、踏んだ穴"
title_blogger: "PaddleOCR・Tesseract・Docling に同じ注文書を読ませて比べた。PDF を画像にするのは pypdfium2"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「paddleocr」は Google の検索数で月3,600回あります。「tesseract ocr」が2,400回、「docling」が1,600回、「ocrmypdf」が590回、「pypdfium2」が210回です。「paddleocr 日本語」「paddleocr 使い方」は、それぞれ70回でした。

当社は、注文書や手書きの FAX を読んで受注に登録する AI-OCR の製品 **Kurage OCR Work** を開発しました。OCR の部品を切り替えて、同じ書類を読み比べられます。その中で PaddleOCR をどう呼んでいるか、ほかの部品とどう分けているかを、コードと実測で書きます。

- [Kurage OCR Work のデモ（見本の注文書を読み比べられます）](https://proto.exbridge.jp/kocrwork.php/#ref=vibeblog-paddleocr)
- [Kurage OCR Work の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=ef52a62e1c6bbe7a#ref=vibeblog-paddleocr)

## 使った部品

| 役目 | 部品（当社の環境に入っている版） |
|---|---|
| PDF を画像にする | pypdfium2 5.12.1 |
| 文字を読む（主役） | PaddleOCR 3.7.0（PaddlePaddle 3.3.1・CPU） |
| 軽く読む | Tesseract 4.1.1（jpn＋eng） |
| スキャン PDF に文字の層を足す | OCRmyPDF 16.13.0（中身は Tesseract） |
| 文字の入った PDF を表ごと読む | Docling 2.132.0 |
| 項目を取り出す | 見出しの語で拾う規則、または生成AI |

Python は 3.10 です。どの部品も、同じ形（全文・行ごとの文字と位置・かかった秒数）で結果を返すようにそろえてあります。部品を1つ足すときは、クラスを1つ書いて一覧に1行足すだけです。

## PDF は pypdfium2 で画像にする

PaddleOCR に渡す前に、PDF を1ページずつ画像にします。ここは pypdfium2 を使っています。

```python
import pypdfium2 as pdfium

def load_pages(path):
    doc = pdfium.PdfDocument(path)
    pages = []
    try:
        for i in range(min(len(doc), MAX_PAGES)):
            pages.append(doc[i].render(scale=DPI / 72).to_pil().convert('RGB'))
    finally:
        doc.close()
    return pages
```

`render` の `scale` は、72dpi を1とした倍率です。200dpi にしたいので `200 / 72` を渡しています。A4 が 1654×2339 ピクセルほどの画像になります。

はじめは PyMuPDF を使っていました。PyMuPDF は AGPL か有償の商用ライセンスです。お客様にソースごと渡す製品に入れるには条件が重いので、2026年11月25日に外して pypdfium2（Apache-2.0 / BSD-3-Clause）に替えました。替えたあとも、見本の読み取りの一致率は前と同じでした。

## PaddleOCR の呼び方

PaddleOCR を作るところは、これだけです。

```python
from paddleocr import PaddleOCR

ocr = PaddleOCR(
    device='cpu', enable_mkldnn=False,
    text_detection_model_name='PP-OCRv5_mobile_det',
    text_recognition_model_name='PP-OCRv6_medium_rec',
    cpu_threads=12,
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
)
```

決めたことを順に書きます。

**CPU で動かす。** `device='cpu'` を明示しています。下の秒数は、すべて CPU だけで動かしたものです。

**`enable_mkldnn=False`。** PaddlePaddle 3.3 では、oneDNN を有効にしたままだと落ちました。切ると動きます。

**文字の場所を探すモデルを軽いものにする。** 既定の検出モデルでは、A4・200dpi の1ページに約40秒かかりました（CPU 16コア・2026年10月3日の計測）。`PP-OCRv5_mobile_det` に替えて12スレッドにすると、約17秒になりました。文字そのものを読むモデルは、既定で選ばれるものと同じ `PP-OCRv6_medium_rec` です。

**向きの判定と歪みの補正を切る。** 書類の向きの判定、紙の歪みの補正、行の向きの判定の3つは、どれも切っています。見本の注文書は、正しい向きか、少し傾いた程度の A4 です。

モデルは一度作ったらプロセスの中で使い回し、読み取りは鍵（`threading.Lock`）で1件ずつにしています。初回だけ、モデルの読み込みで時間がかかります。

## lang='japan' は、モデルを名前で指定すると無視される

はじめは `lang='japan'` と検出モデルの名前の両方を書いていました。この記事を書くために動かし直して、気付いたことがあります。起動のときに、PaddleOCR がこう警告していました。

```
UserWarning: `lang` and `ocr_version` will be ignored when model names or model directories are not `None`.
```

モデルを名前で指定すると、`lang` の指定は無視される、という意味です。実際に読み込まれたモデルは、ログではこの2つでした。

```
Creating model: ('PP-OCRv5_mobile_det', None, None)
Creating model: ('PP-OCRv6_medium_rec', None, None)
```

PaddleOCR 3.7 のコードを読むと、`lang='japan'` だけを書いたときに選ばれる読み取りのモデルも、同じ `PP-OCRv6_medium_rec` でした。日本語・中国語・英語などをまとめて読むモデルです。読む結果は変わりませんが、効いていない指定を残すと、あとで読む人が「日本語用のモデルを選んでいる」と思い込みます。そこで `lang` を外し、読み取りのモデルも名前で書く形に直しました。直したあと、警告は出なくなり、見本の一致率は前と同じでした。モデルを替えたいときは、`lang` ではなく名前で指定します。

## 読んだ文字を行にまとめ直す

`predict` の結果からは、文字（`rec_texts`）、位置（`rec_boxes`）、確からしさ（`rec_scores`）を取り出します。

```python
for res in ocr.predict(png_path):
    j = res.json.get('res', res.json)
    for t, b, s in zip(j['rec_texts'], j['rec_boxes'], j['rec_scores']):
        lines.append({'text': t, 'box': [int(v) for v in list(b)[:4]], 'score': round(float(s), 3)})
```

PaddleOCR は、文字のかたまりごとに結果を返します。注文書の明細は「品番・品名・数量・単位・単価・金額」が横に並ぶ表なので、このままでは1行が6つに分かれています。そこで、縦の位置が近いものを同じ行にまとめ、左から順に並べ、間を空白2つでつなぎます。

```python
def _reading_order(lines):
    rows = []
    for l in sorted(lines, key=lambda l: (l['box'][1] + l['box'][3]) / 2):
        cy = (l['box'][1] + l['box'][3]) / 2
        h = max(8, l['box'][3] - l['box'][1])
        if rows and abs(rows[-1]['cy'] - cy) < h * 0.6:
            rows[-1]['items'].append(l)
        else:
            rows.append({'cy': cy, 'items': [l]})
    return ['  '.join(x['text'] for x in sorted(r['items'], key=lambda l: l['box'][0])) for r in rows]
```

「近い」の基準は、文字の高さの0.6倍です。これで、表の1行が1行の文字列になります。

```
品番  品名  数量  単位  単価  金額
A-101  有機しょうゆ1L  24  本  680  16,320
```

空白2つを列の区切りにしておくと、あとの処理が楽になります。見出しの行を探し、その下の行を空白2つで分け、列の数が見出しとそろう行だけを明細として拾います。そろわない行は拾わず、人が画面で足します。

## 読み違いを吸収する後処理

項目を拾う前に、文字を NFKC でそろえます。全角の数字や記号が半角になります。

PaddleOCR は、「消費税」を「消費稅」と読むことがありました。今回の見本でも、そう出ています。そこで「稅」を「税」に直す1行を入れています。こうしないと「消費税」の見出しが見つからず、税額が拾えません。

金額は、カンマと「円」を取ってから数字にします。日付は「2026/10/01」でも「2026年10月1日」でも、`2026-10-01` の形にそろえます。

## Tesseract・OCRmyPDF・Docling との使い分け

同じ見本を、部品を替えて読みました。項目は規則で拾い、生成AIは使っていません。数字は、見本の正解（項目と明細のセル）と一致した割合です。今日、当社のマシン（CPU 16コア）で動かした結果です。

| 書類と部品 | 正解との一致 |
|---|---|
| 印刷の注文書 × PaddleOCR | 100% |
| 印刷の注文書 × Tesseract | 69% |
| スキャンした PDF × PaddleOCR | 100% |
| スキャンした PDF × OCRmyPDF | 81% |
| 文字の入った PDF × Docling | 100% |
| 手書き風の FAX × PaddleOCR | 33% |

かかった時間は、PaddleOCR が1ページ16〜34秒（毎回、モデルの読み込みを含む）、Tesseract が0.6秒、OCRmyPDF が2.5秒、Docling が10〜21秒でした。

ここから決めた使い分けは、次のとおりです。

**注文書の項目を取り出すなら PaddleOCR。** 印刷でもスキャンでも、見本では全部の項目が合いました。

**Tesseract は速さが要るとき。** 1秒かからず終わりますが、日本語を1文字ずつ区切って返すので、文字の間の空白を詰める処理が要ります。表の列も崩れやすく、明細は24セルのうち14しか合いませんでした。

**OCRmyPDF は、検索できる PDF が欲しいとき。** スキャンした PDF に文字の層を足して返します。項目を取り出す用途ではなく、書類を保管して全文で探したいときに使います。

**Docling は、Excel などから書き出した PDF のとき。** 文字が入っている PDF なら、表を Markdown の表として返します。明細がそのまま列に分かれて出てくるので、規則で拾うのが簡単です。

## 手書きは PaddleOCR だけでは足りない

手書き風の FAX は、PaddleOCR と規則だけでは33%でした。読んだ結果を見ると、理由が分かります。

```
担当  中
納品先  名古屋市中区关9-8-7くら食堂
A-101  有機しょうゅ1  本
6  680  4.080
```

正解は「田中」「栄9-8-7 さくら食堂」です。文字が抜け、明細の1行が2行に割れ、カンマが点になっています。行が割れると列の数がそろわないので、明細は1行も拾えませんでした。

Kurage OCR Work は、ここで生成AIを足せるようにしてあります。PaddleOCR の文字を生成AIに渡して項目にする使い方と、画像を生成AIに直接見せて項目にする使い方です。10月3日に同じ見本で測った記録では、前者が73%、後者が93〜97%でした。生成AIは、既定ではローカルで動かす gemma4 です。書類を社外に出さずに読めます。

## 確かめたこと

- 見本の4つの書類を、上の表の組み合わせで今日動かし、一致率と秒数を取りました。
- スキャンした PDF は、pypdfium2 で画像にしてから PaddleOCR に渡す経路で、全部の項目が合いました。
- 起動のログで、読み込まれたモデルの名前と、`lang` が無視される警告を見ました。`lang` を外して読み取りのモデルを名前で指定したあと、警告が出ないこと、印刷・スキャン・手書き風の見本の一致率が変わらないことを確かめました。
- 販売ページ、デモ、2日シリーズのページが開くことを確かめました。

## 確かめていないこと

- 見本の手書きは、手書き風のフォントで作ったものです。本物の手書きでは測っていません。会社名と品目は架空です。
- 見本は書類の種類ごとに1枚ずつです。上の数字は、その1枚の結果です。
- 生成AIを足したときの数字（73%、93〜97%）は10月3日の記録で、今日は動かし直していません。
- 読み取りのモデルをほかのもの（`PP-OCRv5_server_rec` など）に替えたときに、結果がどう変わるか。
- 既定の検出モデルと軽い検出モデルで、読み取りの結果に差が出る書類があるか。40秒と17秒の計測は、10月3日にコードへ残したものです。
- GPU で動かしたときの速さ。
- 縦書き、横倒し、大きく傾いた書類。向きの判定を切っているので、そのままでは読めないはずですが、試していません。

## この実装で動いている Kurage OCR Work

Kurage OCR Work は、ここまで書いた部品で動いている AI-OCR の製品です。注文書の画像や PDF を読み、注文番号・発注者・納期・明細を取り出し、人が画面で確かめてから受注に登録します。登録した受注は、CSV で書き出すか、JSON でほかのシステムへ送れます。

OCR の部品と生成AIの使い方を画面で切り替えて、同じ書類を読み比べられます。正解を用意すれば、一致率も出ます。どの読み方が合うかは書類によって変わるので、その会社の本物の書類で比べて決める、という使い方を想定しています。請求書や納品書など、ほかの書類を足すときは、取り出す項目を書いた設定ファイルを1つ足します。

自社のマシンに置いて使う形で、Kurage App Store に出しています。ソースが付くので、項目や画面を自社の書類に合わせて直せます。

- [Kurage OCR Work のデモ（見本の注文書が4種類入っています）](https://proto.exbridge.jp/kocrwork.php/#ref=vibeblog-paddleocr)
- [Kurage OCR Work の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=ef52a62e1c6bbe7a#ref=vibeblog-paddleocr)
- [AI-OCR を2日で御社の書類に合わせてつくる回（2日シリーズ）](https://kappstore.exbridge.jp/ai-2days-ocr#ref=vibeblog-paddleocr)

PaddleOCR や生成AIを使って、FAX・注文書・伝票を読む業務システムを自社に合わせて作りたい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=paddleocr&ref=vibeblog-paddleocr#form)からどうぞ。
