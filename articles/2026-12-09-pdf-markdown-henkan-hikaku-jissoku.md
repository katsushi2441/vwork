---
title: "PDF to Markdown｜PDF を Markdown に変換する方法を日本語の PDF で比べた（pypdfium2・pdfplumber・MarkItDown・Docling・OCR の使い分け）"
emoji: "📑"
type: "tech"
topics: ["pdf", "markdown", "python", "pdfplumber", "ocr"]
description: "PDF を Markdown に変換する方法を、同じ日本語の PDF に当てて比べた記録です。文字の入った注文書、4ページの報告書、スキャンした注文書を、pypdfium2・pdfplumber・MarkItDown・Docling・OCRmyPDF・PaddleOCR で読み、見出し・表・空白・正解の値の数・秒数を測りました。PDF に文字の層があるかをコードで見分けて、どの PDF にどの方法を当てるかを決めるところまで書いています。"
seo_title: "PDF to Markdown｜PDFをMarkdownに変換する方法の比較と実測"
head_keyword: "pdf markdown 変換"
og_stat: "PDF Markdown 変換"
og_stat_label: "日本語の PDF で5つの方法を比べた"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "PDF を Markdown に変換する前に、文字の層があるかをコードで調べる。pdfplumber・MarkItDown・Docling に同じ報告書を読ませたら、表の割れ方が違った"
title_blogger: "PDF を Markdown に変換する方法の比較。pypdfium2・pdfplumber・MarkItDown・Docling・OCR を、日本語の注文書と報告書で測った"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「pdf to markdown」は Google の検索数で月480回、「pdf markdown 変換」が260回、「pdf マークダウン 変換」が140回、「pdf markdown」が110回あります。部品の名前では「pdfplumber」が880回、「pypdfium2」が210回でした。「pdf テキスト抽出 python」は30回、「pdf markdown 変換 python」は20回です。

PDF には、文字が入っているものと、紙をスキャンしただけの画像のものがあり、Markdown にするのに合う方法がまったく違います。当社の手元には、AI-OCR の製品 **Kurage OCR Work** の部品と、MarkItDown を測ったときの環境があります。そこで、同じ日本語の PDF を5つの方法で読み、どの PDF にどれを当てるかを決めました。その記録です。

## 先に、PDF の種類ごとの早見

測った結果から、当社はこう分けています。

| PDF の種類 | 当てる方法 |
|---|---|
| 文字が入っていて、本文が中心 | MarkItDown か pdfplumber。1秒かからない |
| 文字が入っていて、表を列ごとに使いたい | pdfplumber で表を取り出して自分で Markdown に組む。または Docling |
| 文字が入っていて、見出しの段も欲しい | Docling（見出しが `##` で出る）。pdfplumber なら字の大きさで拾う |
| スキャンした PDF で、項目を取り出したい | PaddleOCR |
| スキャンした PDF を、検索できる形で残したい | OCRmyPDF で文字の層を足す |
| 種類が分からない・混ざっている | まず文字の層があるかをページごとに調べる |

文字の入っていない PDF を、文字を取り出す方法に渡すと、エラーにならず空の文字が返ります。だから、変換の前に種類を調べます。

## まず、文字の層があるかをコードで調べる

Word や Excel から書き出した PDF には、見た目とは別に文字のデータ（文字の層）が入っています。スキャンした PDF には入っていません。pypdfium2 でページごとの文字数を数えれば、どちらかが分かります。

```python
import pypdfium2 as pdfium

MIN_CHARS = 10   # これ未満のページは、文字の層が無いとみなす

def text_chars_per_page(path):
    doc = pdfium.PdfDocument(path)
    try:
        counts = []
        for page in doc:
            textpage = page.get_textpage()
            text = textpage.get_text_range()
            counts.append(len(''.join(text.split())))   # 空白を除いた文字数
            textpage.close()
            page.close()
        return counts
    finally:
        doc.close()

def classify(path):
    counts = text_chars_per_page(path)
    scan_pages = [i + 1 for i, n in enumerate(counts) if n < MIN_CHARS]
    if not scan_pages:
        kind = 'text'      # 全ページに文字がある
    elif len(scan_pages) == len(counts):
        kind = 'scan'      # 全ページがスキャン
    else:
        kind = 'mixed'     # 混ざっている
    return {'kind': kind, 'chars': counts, 'scan_pages': scan_pages}
```

見本に当てた結果です。`mixed.pdf` は報告書の1ページ目とスキャンの注文書をつないだもの、`order_scan_ocr.pdf` はスキャンの注文書を OCRmyPDF に通したものです。

```
hokoku.pdf text [263, 469, 493, 44] OCR に回すページ: なし
mixed.pdf mixed [263, 0] OCR に回すページ: [2]
order_digital.pdf text [330] OCR に回すページ: なし
order_scan.pdf scan [0] OCR に回すページ: [1]
order_scan_ocr.pdf text [348] OCR に回すページ: なし
```

5つとも、中身どおりに判定されました。スキャンのページは0字で、OCRmyPDF を通したあとは348字になり、「文字あり」に変わっています。

しきい値を10字にしたのは、報告書の4ページ目が、前のページからあふれた2行だけで44字しかなかったからです。しきい値を大きく取ると、こういうページがスキャン扱いになります。

この判定で分かるのは「文字があるか」までで、「その文字が正しいか」は分かりません。OCRmyPDF を通した PDF は「文字あり」ですが、あとで書くとおり、中の文字には読み違いが残っています。

## 比べた方法と見本

| 方法 | 中身と、当社の環境の版 |
|---|---|
| (a) pypdfium2 | 文字の層をそのまま取り出す（素の文字）。5.12.1 |
| (b) pdfplumber | 表を取り出して、自分で Markdown の表に組む。0.11.10 |
| (c) MarkItDown | 1行で Markdown にする。0.1.10 |
| (d) Docling | 見出しと表の形を読み取るモデルを使う。2.132.0 |
| (e) OCR | OCRmyPDF 16.13.0（中身は Tesseract 4.1.1）と PaddleOCR 3.7.0 |

(d) と (e) は Kurage OCR Work のコマンドから、製品と同じ設定で呼びました。全部 CPU だけで動かしています。見本は3つで、会社名・人名・品目はすべて架空です。

- **注文書（文字の入った PDF・1ページ）**。Kurage OCR Work の見本で、発注者の欄と6列の明細があります。正解の値は36個です。
- **報告書（文字の入った PDF・4ページ）**。今回、Word の書類から LibreOffice で PDF にしました。題名、5つの見出し、段落、箇条書き、ページをまたぐ24行の表が入っています。正解は、見出し・段落・表のセルを合わせて120個です。
- **注文書（スキャンした PDF）**。上の注文書を、少し傾いたスキャン風の画像にしたものです。

## 文字の入った1ページの注文書では、どれも文字は全部取れた

正解の36個の値は、(a)〜(d) のどの方法でも、36個すべて出力の中にありました。日本語が化けた字は1つもありません。違いは、表の形です。

- **(a) pypdfium2** は、表も見出しもない素の文字です。明細は `A-101 有機しょうゆ 1L 24 本 680 16,320` のように、空白で区切った1行になります。
- **(b) pdfplumber** で組んだ表は、明細が6列に分かれ、見出しの行と明細の4行が、正解と1セルも違わずに出ました。
- **(c) MarkItDown** は、「単位」と「単価」が1つの列にくっつき、5列になりました。
- **(d) Docling** も、明細の5行が正解どおりの6列で出ました。発注者の欄も2列の表になり、いちばん元の形に近い結果です。

(b) は、表の外の行をそのまま並べ、表だけを Markdown に組んでいます。

```python
def md_table(rows):
    def cell(v):
        return (v or '').replace('\n', '').replace('|', '\\|').strip()
    rows = [[cell(v) for v in r] for r in rows]
    out = ['| ' + ' | '.join(rows[0]) + ' |', '|' + ' --- |' * len(rows[0])]
    out += ['| ' + ' | '.join(r) + ' |' for r in rows[1:]]
    return '\n'.join(out)

def page_to_md(page):
    tables = page.find_tables()
    blocks = [(t.bbox[1], md_table(t.extract())) for t in tables]
    rest = page
    for t in tables:                      # 表の外の文字だけを残す
        rest = rest.outside_bbox(t.bbox)
    for line in rest.extract_text_lines():
        blocks.append((line['top'], line['text']))
    return '\n'.join(b for _, b in sorted(blocks, key=lambda x: x[0]))   # 上から順に
```

## 4ページの報告書で、差がはっきり出た

### 見出し

`#` の付いた見出しを返したのは、Docling だけでした。題名と5つの見出しが、6つとも見出しになっています。ただし、題名も「1.」も「1.1」も全部 `##` で、段の違いは出ません。

```
## 設備点検 月次報告書（2026年11 月）

## 1. 今月の概要
…
## 1.1 見つかった不具合
```

Docling の設定と、中で OCR がどう呼ばれるかは、[Docling の使い方と実測の記事](https://exbridge.jp/vibeblog/2026-12-09-docling-nihongo-pdf-hyo-jissoku.html#ref=vibeblog-pdf-markdown)に書いています。

ほかの3つは、見出しをふつうの行として返しました。pdfplumber は字の大きさが取れるので、いちばん多い大きさの1.2倍より大きい行を見出しとみなす処理を試すと、5つの見出しが拾えて、14ポイントが `##`、13ポイントが `###` と段も分かれました。1.2倍は、この見本に合わせた数字です。

### 表

24行の点検結果の表は、2ページ目から3ページ目へまたがっています。

- **(b) pdfplumber** と **(d) Docling** は、ページの切れ目で表が2つに分かれ、3ページ目の最初の行が2つ目の表の見出しの行になりました。列は6列のままで、正解の30行は、空白の違いを除けば全部出ています。
- **(c) MarkItDown** は、セルの中で文字が折り返すたびに表が切れ、表のかたまりが12個になりました。折り返した2行目は、表の外に出ています。正解の30行のうち、そのまま出たのは22行です。

MarkItDown の出力は、こうなりました。

```
| プレス機  | P-03 | 2026/11/12 | 髙橋 一郎 | 要修理 | 油圧ホースに |
にじみ
| コンベヤ  | C-03 | 2026/11/13 | 山﨑 恵  | 良好  | 異常なし |
| ----- | ---- | ---------- | ----- | --- | ---- |
```

同じ行が、pdfplumber で組んだ表では1行に収まっています。

```
| プレス機 | P-03 | 2026/11/12 | 髙橋 一郎 | 要修理 | 油圧ホースににじみ |
```

ページをまたぐ表は、どの方法でも1つになりませんでした。前のページの最後と次のページの最初が同じ列数の表ならつなぐ、という処理を自分で足す必要があります。

### 余計な空白

報告書の元の Word には「11月」「24台」と書いてあり、数字と日本語の間に空白はありません。

- **(a) pypdfium2** は「11 月の定期点検を全 24 台のうち 22 台で」と、数字の前後に空白を入れて返しました。日本語と数字の間の空白は59か所で、正解の文字の中にあるのは7か所です。
- **(d) Docling** も、段落では同じように空白が入り、19か所でした。
- **(b) pdfplumber** と **(c) MarkItDown** は、本文では「11月」「24台」のままで、5か所でした。

空白と改行を全部取って比べれば、pypdfium2・pdfplumber・Docling は120個の値が全部そろっています。文字は合っていて、空白の入り方だけが違います。「24台」を文字で探す処理を書くなら、先に空白をそろえます。

(b) のコードは、セルの中の改行を詰めてつなぎます。「油圧ホースに／にじみ」は正しくつながりましたが、空白のところで折り返していた「油圧ホース 1/2インチ 2m」は、空白が消えて「油圧ホース1/2インチ 2m」になりました。

## スキャンした PDF は、文字を取り出す方法では空で返る

スキャンの注文書を (a)〜(c) に渡すと、3つとも0字が返り、エラーは出ませんでした。OCR を通した結果は、次のとおりです。数字は、正解の36個のうち、空白の違いを除いて出力にあった数です。

| 読み方 | 正解36個のうち |
|---|---|
| PaddleOCR | 36個 |
| OCRmyPDF で文字の層を足す → pypdfium2 | 34個 |
| OCRmyPDF で文字の層を足す → pdfplumber | 33個 |
| OCRmyPDF で文字の層を足す → MarkItDown | 30個 |
| Docling（中の OCR は Tesseract） | 19個 |

PaddleOCR は全部合いましたが、返るのは Markdown の表ではなく、列を空白2つで区切った行です。

```
品番  品名  数量  単位  単価  金額
A-101  有機しょうゆ1L  24  本  680  16,320
```

OCRmyPDF を通した PDF を pypdfium2 で読むと、こうなりました（3行を抜き出しています）。

```
株式会社ラク ゲ食材 (架空) 御中
納品先 愛知県名古屋市 区港 港町1-.2-3 みな と 食品 第二倉庫
A-101 有機しとょう ゆ 1L 24 | 本 680 | 16,320
```

語の途中に空白が入り、読み違いもあります。この PDF を MarkItDown に渡すと、列が9〜11個ある崩れた表になりました。OCRmyPDF は検索できる形で残すための部品で、表を Markdown にする用途には、この見本では向きませんでした。明細を取り出すなら、PaddleOCR で読んで行を列に分けます。その実装は PaddleOCR の記事に書いています。

## かかった秒数

当社のマシン（CPU 16コア）で、GPU を使わずに測りました。Docling と OCR は2回測った幅です。同じマシンでほかの計測も動いていたので、PaddleOCR の記事の数字より遅く出ています。

| 方法と見本 | 秒数 |
|---|---|
| pypdfium2（4ページの報告書） | 0.01秒 |
| pdfplumber・MarkItDown（1ページの注文書） | 0.04秒 |
| pdfplumber・MarkItDown（4ページの報告書） | 0.16秒 |
| Docling（1ページの注文書） | 10〜14秒 |
| Docling（4ページの報告書） | 20〜31秒 |
| OCRmyPDF（スキャン1ページ） | 5〜6秒 |
| PaddleOCR（スキャン1ページ） | 37〜45秒 |

Docling と PaddleOCR は、モデルを読み込む時間を含んでいます。文字の層を使う3つとは、桁が2つ違います。まとめて処理するときは、先に種類を調べて、軽い方法で済むものは軽い方法に回します。

## ライセンス

`pip show` で表示されたライセンスです。

| 部品 | 表示されたライセンス |
|---|---|
| pypdfium2 | BSD-3-Clause, Apache-2.0（ほかに、中に入っている部品のライセンス） |
| pdfplumber | MIT |
| pdfminer.six（pdfplumber と MarkItDown が使う） | MIT |
| MarkItDown | MIT |
| Docling | MIT |
| OCRmyPDF | MPL-2.0 |
| PaddleOCR・PaddlePaddle | Apache 2.0 |

PyMuPDF は使っていません。PyMuPDF は AGPL か有償の商用ライセンスです。お客様にソースごと渡す製品に入れるには条件が重いので、当社は製品に入れていません。性能は測っていません。

OCRmyPDF は、OS に入っている Tesseract と Ghostscript をコマンドとして呼びます。この2つは pip の外にあり、当社の環境の表示では Tesseract が Apache-2.0、Ghostscript が AGPL です。OCRmyPDF を製品に組み込むときは、ここも見ておきます。

## 確かめたこと

- 見本の PDF 3つを5つの方法で読み、見出しの数、表の行と列、正解の値の数、空白の数をスクリプトで数えました。
- 文字の層の判定を、見本3つと、文字とスキャンを混ぜた PDF、OCRmyPDF を通した PDF に当て、5つとも中身どおりに判定されました。
- スキャンの注文書は、pypdfium2・pdfplumber・MarkItDown で0字が返り、エラーが出ませんでした。

## 確かめていないこと

- 報告書は LibreOffice で書き出したものです。Word や Excel の本体で書き出した PDF では測っていません。数字の前後に空白が入るかどうかは、PDF を作ったソフトで変わるはずです。
- 段組み、縦書き、罫線のない表、数百ページの PDF。
- 文字の層はあるのに、取り出すと化ける PDF。今回の判定では「文字あり」になります。
- 複数ページのスキャン。スキャンの見本は1ページだけです。
- Docling の設定を変えたときの結果と、モデルを読み込んだまま続けて処理したときの秒数。
- PyMuPDF や、生成AIにページの画像を見せて Markdown を書かせる方法との比較。

## スキャンや FAX の書類は、Kurage OCR Work で読む

Kurage OCR Work は、スキャンした PDF や FAX の画像を読む AI-OCR の製品です。注文番号・発注者・納期・明細を取り出し、人が画面で確かめてから受注に登録します。この記事で使った PaddleOCR・OCRmyPDF・Docling を画面で切り替えて、同じ書類を読み比べられます。個別の話は、それぞれの記事に書いています。

- [MarkItDown で日本語の Excel・Word・PowerPoint・PDF を Markdown にした実測](https://exbridge.jp/vibeblog/2026-12-09-markitdown-nihongo-excel-pdf-jissoku.html#ref=vibeblog-pdf-markdown)
- [Docling の使い方と実測（日本語の注文書 PDF を表ごと Markdown に）](https://exbridge.jp/vibeblog/2026-12-09-docling-nihongo-pdf-hyo-jissoku.html#ref=vibeblog-pdf-markdown)
- [PaddleOCR で日本語の注文書を読む実装（pypdfium2・Tesseract・Docling との使い分け）](https://exbridge.jp/vibeblog/2026-12-09-paddleocr-nihongo-ocr-kurage-ocr-work.html#ref=vibeblog-pdf-markdown)
- [Kurage OCR Work のデモ（見本の注文書を読み比べられます）](https://proto.exbridge.jp/kocrwork.php/#ref=vibeblog-pdf-markdown)
- [Kurage OCR Work の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=ef52a62e1c6bbe7a#ref=vibeblog-pdf-markdown)
- [AI-OCR を2日で御社の書類に合わせてつくる回（2日シリーズ）](https://kappstore.exbridge.jp/ai-2days-ocr#ref=vibeblog-pdf-markdown)

社内の PDF や FAX を、生成AIや検索で使える形にする業務システムを自社の書類に合わせて作りたい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=pdf%20markdown%20%E5%A4%89%E6%8F%9B&ref=vibeblog-pdf-markdown#form)からどうぞ。
