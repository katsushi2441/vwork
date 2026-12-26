---
title: "預かった書類を電子化して検索するシステム設計｜OCRmyPDFとpaperless-ngxをGhostscriptなしで組み、お客様ごとに分けて、消去まで"
title_aixsns: "文書保管会社が、預かっている箱の書類を読み取って検索できるようにする仕事を始めるとき、土台のシステムをどう組むかを技術の側から書きました。OCRmyPDFとpaperless-ngxを、AGPLのGhostscriptを入れずに動かす設定、取り込みフォルダから入れた書類が利用者全員に見える動き、ごみ箱を空にすると履歴も消えること、写しが残る場所の一覧までです。シリーズ「AI時代に挑戦すべき新規事業」の36冊目の本のもとになっています。"
title_hatena: "預かった書類の電子化：OCRmyPDFとpaperless-ngxをGhostscriptなしで組む設定・お客様ごとの分離・消去の証明"
title_blogger: "書類 電子化 システム OCRmyPDF paperless-ngx 日本語 OCR Ghostscript AGPL Docker 文書保管 スキャナ保存 検索 新規事業 Kurage"
seo_title: "書類の電子化と検索のシステム設計｜OCRmyPDF・paperless-ngxをGhostscriptなしで"
head_keyword: "書類 電子化 検索 システム"
description: "お客様から預かった紙の書類を読み取り、文字で探せるようにするシステムの組み方です。OCRmyPDFとpaperless-ngxをAGPLのGhostscriptなしで動かすDockerの設定、お客様ごとに1式を分ける理由、ごみ箱を空にすると履歴も消える動き、消去の証明に要る写しの一覧を、見本の書類で動かして確かめたことだけで書いています。"
tags: [書類の電子化, OCR, OCRmyPDF, paperless-ngx, 日本語OCR, Ghostscript, AGPL, Docker, 文書保管, 文書保管会社が始める紙の書類の電子化と検索サービス, スキャナ保存, 新規事業, Kurage]
date: 2026-12-26
layout: default
permalink: /blog/2026-12-26-bunsho-hokan-denshika-ocr-kensaku-sekkei.html
pickup: [業務システムの事例]
og_stat: "書類の電子化と検索"
og_stat_label: "OCRmyPDFとpaperless-ngxの設計"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

シリーズ「AI時代に挑戦すべき新規事業」の36冊目として、『文書保管会社が始める紙の書類の電子化と検索サービス』という電子書籍を書きました。箱を預かっている会社が、中の書類を読み取り、文字で探せるようにする仕事を、新しい商品にするための本です。

土台は、オープンソースの OCRmyPDF と paperless-ngx です。どちらも当社の製品ではありません。当社が作っているのは、日本語の書類で使うための導入キットです。

自社の書類を自社で探すだけなら、キットの手順どおりに置けば動きます。ところが「よその会社の書類を預かって探せるようにする」となると、考えることが増えました。この記事では、見本の書類で動かして分かったことを4つ書きます。

- AGPL の部品を入れずに組めるか
- お客様どうしを、どう分けるか
- 読み取りを間違えても困らないようにするには
- 消したことを、どう証明するか

電子化した紙を捨ててよいのか、画面で消した写しはどこに残るのか。Kurage が1分ほどで話すショート動画でもご覧いただけます。

[![Kurage の驚きのショート動画「電子化＝捨ててよい？」。書類の箱が並ぶ倉庫を背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/32ebe71899cad883.jpg)](https://kurage.exbridge.jp/kuragev.php?id=32ebe71899cad883#ref=vibeblog-bunsho-hokan)

## AGPL の Ghostscript が、標準の構成に入っている

部品のライセンスを1つずつ調べました。OCRmyPDF は MPL-2.0、中で動く文字認識の tesseract は Apache-2.0、paperless-ngx は GPL-3.0。ここまでは、よく知られています。

見落としやすいのが Ghostscript です。PDF を変換するソフトウェアで、AGPL-3.0 と、開発元の商用ライセンスの2本立てです。OCRmyPDF の公式イメージにも、paperless-ngx の公式イメージにも入っていました。

AGPL は、手を入れたものをネットワーク越しに使わせる場合に、利用者へのソースコードの提供を求めます。手を入れずに呼び出すだけなら、すぐ困るものではありません。それでも、お客様に画面を使ってもらうサービスで、将来だれかが手を入れるところまで見張り続けるのは大変です。だったら、はじめから入れない。試してみました。

## OCRmyPDF を Ghostscript なしで動かす

OCRmyPDF は新しい版で、Ghostscript を使わずに PDF/A（長く残すための PDF の形式）を作れるようになっています。版17.13.0では `gs` が見つからないと止まりましたが、17.16.0では通りました。

イメージは、Python の公式イメージから自分で組みます。

<!-- ai-steps -->
```dockerfile
# ocr/Dockerfile
FROM python:3.12-slim-trixie
RUN apt-get update \
 && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-osd tesseract-ocr-jpn tesseract-ocr-jpn-vert pngquant \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "ocrmypdf==17.16.0"
RUN useradd -m app
USER app
WORKDIR /data
ENTRYPOINT ["ocrmypdf"]
```

イメージを作り、スキャンした PDF（scan.pdf）を1つ通します。

```bash
docker build -t ocr-hokan ocr/
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/data" ocr-hokan \
  -l jpn --rotate-pages --rotate-pages-threshold 2 --deskew \
  --skip-text --optimize 1 --output-type pdfa --pdfa-backend internal \
  scan.pdf out.pdf
```

Ghostscript が入っていないことを確かめます。「ありません」と出れば、入っていません。

```bash
docker run --rm --entrypoint sh ocr-hokan -c "command -v gs || echo ありません"
```
<!-- /ai-steps -->

`--pdfa-backend internal` が、Ghostscript を使わないという指定です。キットに付いている横書きの見本4種で試すと、読み取りの正しさは、キットの実測の範囲と変わりませんでした。

縦書きは `-l jpn_vert --tesseract-pagesegmode 5` にします。このとき、傾きを直す `--deskew` は付けません。付けると、縦書きの見本の読み取りが悪くなりました。

パソコンで作った PDF（もともと文字の入っているもの）は、この指定で失敗することがありました。`--output-type auto` にすると通ります。紙を読み取った PDF だけを扱うなら、出番はほとんどありません。

## paperless-ngx は、小さな絵を作る所でつまずく

paperless-ngx のほうは、公式イメージから Ghostscript を外しました。確かめたのは版3.1.3です。起動はします。ところが、書類を入れると取り込みに失敗しました。一覧に出す小さな絵を作るときに、Ghostscript を使っていたからです。

paperless-ngx には、この絵を作る命令を差し替える設定（`PAPERLESS_CONVERT_BINARY`）があります。PDF だけを別の部品（pypdfium2）で描く、20行ほどの短いプログラムを書いて差し替えると、取り込めるようになりました。本体には手を入れていません。プログラムの全文は、本の付録に載せています。

1つ、制限が残ります。**文字の入っていない PDF を直接入れると、取り込みで止まります。** 必ず OCRmyPDF を先に通す形になります。

これは、よい決まりになりました。読み取りの済んでいない書類が、検索の場所に入り込まないからです。検索に出ないのに、入ってはいる書類。いちばん見つけにくいものが、作りの上で起きなくなります。

## お客様ごとに、1式を分ける

![paperless-ngx で「業務委託」を検索した画面。架空の見本の契約書が1件出ている](assets/2026-12-26-bunsho-hokan-paperless-search.png)

paperless-ngx には、利用者ごとに見られる書類を分ける機能があります。1つ立てて、権限で分ければ、サーバーも手間も少なくて済みそうです。

確かめると、そうはいきませんでした。取り込み用のフォルダーから入った書類は、持ち主が空のまま入ります。そして、閲覧の権限を持つ利用者なら、全員が見られました。閲覧だけの利用者で入ると、入れた5件が全部見えます。消したり変えたりはできませんが、見えることに変わりはありません。

1件ずつ持ち主を付ければ分けられます。取り込むときに自動で付ける仕組みもあります。しかし、設定を1つ付け忘れれば、A社の契約書がB社の画面に出ます。そこに守りを置くのは怖い。

そこで、お客様ごとに画面も、データベースも、書類の置き場所も、鍵も分けて、1式ずつ立てることにしました。Word などを取り込む部品（Tika と Gotenberg）は、紙の読み取りには要らないので外します。1式で使うメモリーは、見本を入れた状態で800MB ほどでした。

何式も立てると、Docker が内部で使うネットワークの範囲が足りなくなり、起動できないことがあります。構成のファイルに、範囲を自分で書いておくと避けられます。

```yaml
networks:
  default:
    ipam:
      config: [{subnet: 10.90.1.0/28}]
```

## 読み取りは間違える。だから、大事な所は人が入れる

![paperless-ngx の書類の画面。架空の請求書の種類が「納品書」になっていて、箱番号・取引金額・取引年月日の欄がある](assets/2026-12-26-bunsho-hokan-paperless-detail.png)

印刷された文字でも、読み取りには間違いが残ります。それ以上に気をつけたいのは、自動で付く情報でした。

上の画面は、架空の請求書です。種類の欄を見てください。「納品書」になっています。備考に「納品書 No.」と書いてあったからです。言葉で種類を当てる決まりは、書いてある言葉しか見ていません。

作成日も、書類に書いてある日付でなく、取り込んだ日が入りました。請求書の日付だと思って期間で絞ると、出てきません。

金額の検索にも癖があります。「1,089,000」では1件、「1089000」では0件。カンマまで、書いてあるとおりに探します。

そこで、箱番号・取引年月日・取引金額の3つを項目として作り、人が入れます。機械は書類の全体を広く、人は大事な所を確かに。箱番号があれば、画面で見つけた書類の原本を、棚からすぐ出せます。

## 消した記録が、消える

この仕事で最後に待っているのが、消去です。契約が終わったら、預かった書類の写しを消し、消したことを示します。

paperless-ngx で書類を削除すると、まずごみ箱に移ります。はじめの設定では30日残ります。ごみ箱を空にすると、元の PDF も小さな絵も消えました。

ここまではよいのですが、**その書類の履歴も一緒に消えました。** いつ、だれが、何を消したのか。それを後から paperless-ngx の中で見ることはできません。個人情報の扱いを任せた会社は、消したことを証明書などで確かめたいのに、出せるものが無い。記録は、外に作る必要があります。

そして、消えていない所を数えると、こうなりました。

| 場所 | 残るもの |
|---|---|
| スキャナーや複合機の本体 | 機種により、画像 |
| 読み取りの済み・失敗のフォルダー | 元の画像 |
| paperless-ngx のごみ箱 | 削除した書類 |
| 記録（ログ） | ファイルの名前 |
| バックアップ | 何世代分もの写し |
| 渡した USB など | 写し |

ファイルの名前は、ログに残ります。名前に人の名前を入れていれば、書類を消しても名前だけが残る。箱番号と通し番号だけの名前にしておけば、この心配は無くなります。設計の最初に決めておくと、最後の日が楽になります。

## この構成で、紙を捨ててよいとは言えない

電子化の話では、必ず「紙はもう捨てていいですか」と聞かれます。

税の書類を画像で残すスキャナ保存には、細かい条件があります。この構成には、タイムスタンプを付ける機能がありません。履歴は残りますが、上で書いたとおり、ごみ箱を空にすると履歴ごと消えます。要件を満たすとは言えません。

だから本では、税の書類は紙を残し、電子の写しは探すために使う形にしました。会社の議事録、契約書、社員の書類にも、それぞれ違う決まりがあります。条文と、確かめる先を、1章にまとめています。

（出典：[国税庁 電子帳簿保存法一問一答【スキャナ保存関係】](https://www.nta.go.jp/law/joho-zeikaishaku/sonota/jirei/r0807scan/index.htm)）

棚を持っている会社だから、「残したまま、すぐ見つかる」を売り物にできます。捨てられないことは、弱みではありません。

## キットと本

- [電子書籍『文書保管会社が始める紙の書類の電子化と検索サービス』の紹介ページ（X-Direct Kurage Mind）](https://www.exdirect.net/mind/bunsho-hokan-denshika-shinjigyou#ref=vibeblog-bunsho-hokan)：シリーズ「AI時代に挑戦すべき新規事業」の36冊目です。事業計画、箱を開ける前の承諾と契約、紙の原本の扱い、個人情報の分離と消去、導入の手順、見本の1箱を通す練習までをまとめました。AI（MCP）にこの本を読ませて、計画の下書きや設置を一緒に進められます。
- OCRmyPDF 日本語導入キット：[商品ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=38cdb7bf9e3504b9#ref=vibeblog-bunsho-hokan)・[自社の書類で使うための本](https://www.exdirect.net/mind/ocrmypdf#ref=vibeblog-bunsho-hokan)
- paperless-ngx 日本語導入・運用キット：[商品ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=2c8193abe130c90c#ref=vibeblog-bunsho-hokan)・[自社の書類で使うための本](https://www.exdirect.net/mind/paperless-ngx#ref=vibeblog-bunsho-hokan)
- 本の中身の紹介は X-Direct のブログに：[文書保管会社が始める紙の書類の電子化と検索サービス（X-Direct ブログ）](https://www.exdirect.net/guide/bunsho-hokan-denshika-shinjigyou)

導入キットは、購入した会社の中で使うためのものです。お客様の書類を処理するサービスに使うときは、[お問い合わせ](https://exbridge.jp/contact.php#ref=vibeblog-bunsho-hokan)から先にご相談ください。
