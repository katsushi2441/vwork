---
title: "Docling の使い方と実測｜日本語の注文書 PDF を表ごと Markdown にする実装と、スキャン PDF で OCR に回ったときの結果"
emoji: "📑"
type: "tech"
topics: ["docling", "pdf", "python", "ocr", "markdown"]
description: "Docling（PDF や Office の書類を、表ごと構造化して Markdown などにする Python のライブラリ）を、AI-OCR の製品「Kurage OCR Work」の中でどう呼んでいるかの記録です。変換の設定、Tesseract を OCR に指定する書き方、Markdown の表から明細を拾う規則、文字の入った PDF とスキャンした PDF での動きの違い、初回と2回目以降の秒数、force_full_page_ocr が古い書き方になっていた話までを、コードと実測で書きました。"
seo_title: "Doclingの使い方と実測｜日本語PDFの表をMarkdownに"
head_keyword: "Docling 使い方"
og_stat: "Docling"
og_stat_label: "日本語の PDF を表ごと Markdown に"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "Docling に日本語の注文書を読ませた。文字の入った PDF は表ごと取れて、スキャンした PDF は Tesseract に回って崩れた"
title_blogger: "Docling を CPU だけで動かして、日本語の PDF の表を Markdown にする。設定と秒数と、OCR に回る範囲を確かめた記録"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「docling」は Google の検索数で月1,600回あります。「pdf markdown 変換」が260回、「docling 使い方」が140回、「docling ocr」が70回、「docling 日本語」「docling python」「docling pdf」がそれぞれ30回、「docling mcp」が20回でした。

Docling は、PDF や Office の書類を、見出しや表の構造ごと読み取って Markdown などにする Python のライブラリです。当社の AI-OCR の製品 **Kurage OCR Work** は、OCR の部品の1つとして Docling を呼んでいます。この記事では、その呼び方と、見本の注文書を今日読ませ直した結果を書きます。

先に結果を書くと、文字の入った PDF は表が列ごとに分かれて出てきて、見本の項目は全部合いました。スキャンした PDF と画像は Tesseract に回り、当社の設定では項目がほとんど拾えませんでした。Docling は、文字の入った PDF を表ごと読む係として使っています。

- [Kurage OCR Work のデモ（見本の注文書を読み比べられます）](https://proto.exbridge.jp/kocrwork.php/#ref=vibeblog-docling)
- [Kurage OCR Work の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=ef52a62e1c6bbe7a#ref=vibeblog-docling)

## 入っている版

| 部品 | 当社の環境に入っている版 |
|---|---|
| Docling | 2.132.0 |
| docling-core | 2.99.0 |
| docling-parse（PDF の文字の層を読む） | 7.22.1 |
| docling-ibm-models（レイアウトと表のモデル） | 4.0.3 |
| PyTorch | 2.14.1（CPU で使用） |
| Tesseract（Docling から OCR として呼ぶ） | 4.1.1（jpn＋eng） |
| Python | 3.10.12 |

パッケージの情報に書かれているライセンスは、Docling の4つとも MIT でした。お客様にソースごと渡す製品なので、部品のライセンスは先に見ています。

Docling は、Kurage OCR Work の最初の版（2026年10月3日）から入っています。Excel などから書き出した注文書の PDF には文字がそのまま入っているので、その文字と表の形をそのまま取る部品として入れました。

## Docling の呼び方

変換器を作るところは、これで全部です。

```python
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TesseractCliOcrOptions
from docling.datamodel.accelerator_options import AcceleratorOptions
from docling.document_converter import DocumentConverter, PdfFormatOption, ImageFormatOption

po = PdfPipelineOptions()
po.do_ocr = True
po.do_table_structure = True
po.ocr_options = TesseractCliOcrOptions(lang=['jpn', 'eng'], force_full_page_ocr=False)
po.accelerator_options = AcceleratorOptions(device='cpu', num_threads=4)

conv = DocumentConverter(format_options={
    InputFormat.PDF: PdfFormatOption(pipeline_options=po),
    InputFormat.IMAGE: ImageFormatOption(pipeline_options=po),
})
```

読むところは2行です。

```python
doc = conv.convert(path).document
md = doc.export_to_markdown()
```

決めたことを順に書きます。

**CPU で動かす。** `device='cpu'` と4スレッドを明示しています。下の秒数は、すべて CPU だけで測ったものです。

**表の構造を読む。** `do_table_structure = True` で、表を行と列に分けるモデルが動きます。実際に使われていた設定を出力させると、レイアウトのモデルは `layout_heron`、表のモードは `ACCURATE` でした。どちらも Docling の既定のままです。

**OCR は Tesseract をコマンドで呼ぶ。** `TesseractCliOcrOptions` は、マシンに入っている `tesseract` コマンドを Docling が呼ぶ指定です。`lang` には、Tesseract の言語データの名前をそのまま書きます。日本語のデータは製品のフォルダに置いてあるので、変換器を作る前に環境変数 `TESSDATA_PREFIX` でその場所を教えています。

**変換器は1つを使い回す。** 一度作ったらプロセスの中で持ち続け、読み取りは鍵（`threading.Lock`）で1件ずつにしています。

## force_full_page_ocr は古い書き方になっていた

この記事を書くために Docling 2.132 のコードを読んで、気付いたことがあります。`force_full_page_ocr` は、今の版では古い書き方として残されているだけでした。OCR をどの範囲にかけるかは `mode` という設定に移っていて、`force_full_page_ocr=True` と書くと `mode` が「ページ全体」に読み替えられます。`False` と書いた場合は、何も変わりません。

当社のコードは `False` を渡しているので、動きは既定のままです。その既定が何かを出力させると、こうでした。

```
ocr_options: TesseractCliOcrOptions lang= ['jpn', 'eng'] mode= OcrMode.DEFAULT psm= None scale= 3.0
```

コードの説明によると、既定は「レイアウトのモデルが見つけた範囲のうち、PDF の文字だけでできている範囲を除いたものを OCR に回す」という動きです。`scale= 3.0` は、OCR に渡す画像を 216dpi で作るという意味です。

## 文字の入った PDF は、文字の層がそのまま使われる

Excel などから書き出した形の注文書（1ページ）を読ませた結果です。見本の会社名と品目は、すべて架空です。

```
注文番号 PO-2026-1017 注文日 2026/10/01

| 発注者   | 株式会社みなと食品                              |
|----------|-------------------------------------------------|
| ご担当   | 佐藤花子                                       |
| 電話     | 052-000-1234                                    |

| 品番   | 品名            |   数量 | 単位   | 単価         |   金額 |
|--------|-----------------|--------|--------|--------------|--------|
| A-101  | 有機しょうゆ 1L |     24 | 本     | 680          | 16,320 |
| A-205  | 米みそ 750g     |     12 | 個     | 540          |  6,480 |
|        |                 |        |        | 小計         | 41,760 |
|        |                 |        |        | 消費税（8%） |  3,340 |
```

途中の行を省いています。発注者の欄は6行×2列の表、明細は8行×6列の表として、別々に出ました。明細は、品番・品名・数量・単位・単価・金額がそれぞれの列に入っています。見本の正解（項目12個と明細の24セル）とは、36個すべてが一致しました。

このとき Docling の中で何が起きているかを、計測用のスクリプトで数えました。

| 数えたもの | 結果 |
|---|---|
| PDF の文字の層から取れた文字のかたまり | 43個 |
| OCR に回った範囲 | 1か所（表のあるあたり） |
| Tesseract が返した文字のかたまり | 54個 |
| 最後に残った文字のかたまり | 45個（うち OCR 由来は2個） |

文字の入った PDF でも、Tesseract は呼ばれていました。Docling のコードでは、PDF の文字のほかに図形や画像が重なっている範囲は OCR に回す、となっています。罫線のある表の範囲が、これに当たったと見ています。ただし、文字の層と重なる OCR の結果は捨てられます。試しに `do_ocr = False` にして同じ PDF を読ませたところ、出てきた Markdown は1文字も違いませんでした。この見本では、OCR は結果に影響していません。

Docling の結果では、表や段落の1つずつに、ページ番号と四角の座標も付いていました。今の Kurage OCR Work は Markdown の文字だけを使い、この座標は使っていません。

## Markdown の表から明細を拾う

Kurage OCR Work には、生成AIを使わずに、見出しの語を手がかりに項目を拾う規則があります。Docling の Markdown は、そのままこの規則に通ります。

```python
toks = [t for t in re.split(r'\s{2,}|\t|\|', line) if t.strip()]
```

行を「空白2つ以上」「タブ」「縦線」のどれかで分けます。PaddleOCR の結果は列の間が空白2つ、Docling の結果は縦線なので、同じ1行で両方を扱えます。品番・品名・数量などの見出しが3つ以上並ぶ行を明細の見出しとみなし、その下の行のうち、列の数が見出しと同じ行だけを明細として拾います。

```python
if re.fullmatch(r'[\s|:\-]+', row):   # Markdown の区切り行
    continue
cells = [t for t in re.split(r'\s{2,}|\t|\|', row) if t.strip()]
if len(cells) != len(order):
    continue
```

`|--------|` のような区切りの行は飛ばします。小計や消費税の行は、空のセルを除くと2つしか残らないので、列の数が合わず、明細には入りません。小計・消費税・合計は、行の頭の縦線と空白を取ってから見出しの語を探す別の規則で拾います。

## 日本語の間の空白を詰める後処理

Markdown にしたあと、当社のコードは正規表現を1つかけています。

```python
md = re.sub(r'(?<=[^\x00-\x7f]) (?=[^\x00-\x7f])', '', md)
```

日本語の文字と文字の間にある空白を消す処理です。Tesseract は日本語を細かく区切って返すので、OCR に回った書類では、Docling の Markdown がこうなります。

```
下記 の と お り 注 文 い た し ます 。
```

これを詰めるために入れました。文字の入った PDF にも同じ処理がかかるので、Docling が返した Markdown では「佐藤 花子」だった名前が、後処理のあとは「佐藤花子」になります。[MarkItDown の実測の記事](https://exbridge.jp/vibeblog/2026-12-09-markitdown-nihongo-excel-pdf-jissoku.html#ref=vibeblog-docling)で触れた、姓と名の間の空白が消える件は、この後処理によるものです。Docling を直接呼べば、空白は残ります。

## スキャンした PDF と画像は、Tesseract に回る

同じ注文書をスキャンした風の PDF にしたものを読ませました。文字の層は0個で、Docling はレイアウトのモデルが見つけた4か所を切り出し、1か所ずつ Tesseract に渡していました。呼ばれたコマンドは、この2種類です。

```
tesseract --psm 0 -l osd <切り出した画像> stdout
tesseract -l jpn+eng <切り出した画像> stdout tsv
```

1つ目は文字の向きを調べる呼び出し、2つ目が読み取りです。`lang` に書いた `jpn` と `eng` が、`-l jpn+eng` になって渡っています。

結果は、こうでした。

```
| 有機しょうゆ 1L   | 16,320        |
|-----------------------|---------------|
| 米みそ 750g         | 6,480         |
| 本みりん 500ml      | 7,560         |
```

明細は2列の表になり、品番・数量・単位・単価が抜けました。正解と合ったのは、36個のうち担当者と電話番号の2個です。

| 見本 | 正解との一致（Docling＋規則） |
|---|---|
| 文字の入った PDF | 100%（36個中36個） |
| スキャンした PDF | 5.6%（36個中2個） |
| 印刷の注文書の画像 | 0% |
| 手書き風の FAX の画像 | 0% |

画像の2枚は、OCR に回った範囲が8か所と6か所でした。向きを調べる呼び出しは、文字の少ない小さな範囲では失敗し、Docling のログに `OSD failed` と出ます。言語を指定しているときは、失敗しても読み取りに進む作りでした。

設定で良くなるかも、計測用のスクリプトの中だけで試しました。OCR の範囲をページ全体にしても、スキャンした PDF は5.6%、画像は0%のままでした。ここは Docling の表の読み方というより、Tesseract 4.1.1 が日本語のスキャンをどこまで読めるかで決まっている、と見ています。同じスキャンの PDF は、PaddleOCR で読むと見本の項目が全部合います。そちらは [PaddleOCR で日本語の注文書を読む実装の記事](https://exbridge.jp/vibeblog/2026-12-09-paddleocr-nihongo-ocr-kurage-ocr-work.html#ref=vibeblog-docling)に書きました。

## かかった秒数

当社のマシン（CPU 16コア）で、GPU を使わずに測りました。同じプロセスの中で、同じ書類を5回ずつ読ませています。

| 測ったもの | 秒数 |
|---|---|
| Docling の import | 3.9〜15.9秒 |
| レイアウトと表のモデルの読み込み | 2.6〜8.3秒 |
| 文字の入った PDF・1回目 | 11.0秒 |
| 文字の入った PDF・2回目以降 | 4.0〜4.2秒 |
| スキャンした PDF | 6.0〜6.2秒 |
| 印刷の注文書の画像 | 9.5〜9.8秒 |
| 手書き風の FAX の画像 | 8.9〜9.6秒 |

モデルを読み込んだあとでも、最初の1件は11秒かかり、2件目からは4秒ほどに落ち着きました。コマンドで1件ずつ呼ぶと、毎回 import とモデルの読み込みからやり直すので、読み取りの部分だけで10〜25秒でした。画面や API から続けて読ませるなら、変換器を持ち続ける作りにしておく意味があります。

import とモデルの読み込みの幅は、2回測った値です。同じマシンでほかの処理が動いていた時間帯には、2回目以降でも5〜19秒までばらつきました。メモリは、コマンドで1件読んだときの最大で約1.8〜2.0GBでした。モデルはすでにマシンに保存されているものを使い、新しく取りに行かない設定で測っています。

## 確かめたこと

- 見本の4つの書類を、Kurage OCR Work のコマンドから Docling で読ませ、一致率と秒数と Markdown を取りました。生成AIは使っていません。
- 実際に使われている設定と、書類ごとに Tesseract が呼ばれた回数と引数を、製品と同じ変換器で出力させました。
- 文字の入った PDF は、OCR を切っても Markdown が変わらないこと、後処理の前の Markdown には姓と名の間の空白があることを確かめました。
- OCR の範囲をページ全体にしたときの一致率を、スキャンと画像の3つで取りました。
- 入っている版とライセンスの表記を、パッケージの情報から読みました。

## 確かめていないこと

- 見本は書類の種類ごとに1枚で、どれも1ページです。上の数字は、その1枚の結果です。手書きは手書き風のフォントで作ったものです。
- 複数ページの PDF、段組み、罫線のない表、セルを結合した表、縦書き。
- OCR を Tesseract 以外にしたときの結果と、Tesseract を 5 系にしたときの違い。
- 表のモードを速いほうにしたときの、秒数と結果の違い。
- Word・Excel・PowerPoint・HTML を Docling で読むこと。当社の製品が渡しているのは PDF と画像だけです。
- RAG 向けに文書を小分けにする機能、MCP サーバー、画像に説明を付ける機能、画像と言葉を一緒に扱うモデルで読むパイプライン。どれも動かしていません。
- GPU で動かしたときの速さ。
- 文字の入った PDF で、OCR 由来のまま残った2個の文字のかたまりの中身。

## この実装で動いている Kurage OCR Work

Kurage OCR Work は、注文書の画像や PDF を読み、注文番号・発注者・納期・明細を取り出し、人が画面で確かめてから受注に登録する AI-OCR の製品です。OCR の部品（PaddleOCR・Tesseract・OCRmyPDF・Docling）と生成AIの使い方を画面で切り替えて、同じ書類を読み比べられます。正解を用意すれば、一致率も出ます。

どの部品が合うかは書類で変わります。Excel から書き出した PDF は Docling、スキャンや FAX は PaddleOCR や生成AI、というように、その会社に届く本物の書類で比べて決める使い方を想定しています。自社のマシンに置いて使う形で、ソースが付きます。

- [Kurage OCR Work のデモ（見本の注文書が4種類入っています）](https://proto.exbridge.jp/kocrwork.php/#ref=vibeblog-docling)
- [Kurage OCR Work の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=ef52a62e1c6bbe7a#ref=vibeblog-docling)
- [AI-OCR を2日で御社の書類に合わせてつくる回（2日シリーズ）](https://kappstore.exbridge.jp/ai-2days-ocr#ref=vibeblog-docling)
- [PaddleOCR で日本語の注文書を読む実装（Tesseract・Docling との使い分け）](https://exbridge.jp/vibeblog/2026-12-09-paddleocr-nihongo-ocr-kurage-ocr-work.html#ref=vibeblog-docling)
- [PDF を Markdown に変換する方法を日本語の PDF で比べた記事（pypdfium2・pdfplumber・MarkItDown・Docling・OCR）](https://exbridge.jp/vibeblog/2026-12-09-pdf-markdown-henkan-hikaku-jissoku.html#ref=vibeblog-docling)
- [MarkItDown の使い方と実測（日本語の Excel・PDF を Markdown に）](https://exbridge.jp/vibeblog/2026-12-09-markitdown-nihongo-excel-pdf-jissoku.html#ref=vibeblog-docling)

Docling や OCR、生成AIを使って、PDF・FAX・注文書を読む業務システムを自社に合わせて作りたい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=docling&ref=vibeblog-docling#form)からどうぞ。
