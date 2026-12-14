---
title: "PDFMathTranslate 入門｜英語の論文・仕様書の PDF を数式と図表を保ったまま、社外に出さず日本語にする本"
emoji: "📘"
type: "tech"
topics: ["pdfmathtranslate", "電子書籍", "oss", "pdf翻訳", "mcp"]
description: "英語の PDF を数式・図表を保ったまま日本語にする OSS「PDFMathTranslate（pdf2zh）」を、自社のサーバーに入れて社外に出さずに使うまでを書いた電子書籍の紹介です。pdf2zh 1.9.11 で英語の論文15ページを社内のローカルLLM で179秒で訳した実測、起動しない依存の直し方、思考型モデルで81秒かかる1ページを14秒にする修正をまとめました。"
seo_title: "PDFMathTranslate 入門｜社外に出さずPDFを日本語に"
head_keyword: "pdfmathtranslate 入門"
og_stat: "PDFMathTranslate 入門"
og_stat_label: "英語PDFを社外に出さず日本語に"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。『PDFMathTranslate 入門　英語の PDF を社外に出さず日本語で読む（導入・使い方・運用）』という電子書籍を、X-Direct Kurage Mind で出版しました。海外メーカーの仕様書や英語の論文、取引先との契約書を日常的に読む部署があって、でもその文書をクラウドの翻訳サービスには渡したくない、という会社の情報システムの担当の方や、技術部・研究開発のリーダーの方を思い浮かべて書いた本です。

[![『PDFMathTranslate 入門』の表紙](https://www.exdirect.net/mind/pub/pdfmathtranslate/cover.jpg)](https://www.exdirect.net/mind/pdfmathtranslate#ref=vibeblog-pdfmathtranslate)

## PDFMathTranslate とは

PDFMathTranslate は GitHub で公開されているオープンソースで、コマンドの名前は `pdf2zh` です。ライセンスは AGPL-3.0 で、キットを作った2026年9月の時点で GitHub のスターは約36,700でした。PDF のレイアウトを解析して数式・図表・本文の領域を見分け、本文だけを翻訳エンジンに渡し、返ってきた訳文を元の位置に流し込む、という3段の仕組みになっています。そのため、数式や式番号、引用番号を残したまま、日本語だけの PDF と、原文と訳文のページが交互に並ぶ対訳の PDF の2つができます。

大事なのは、PDFMathTranslate そのものは翻訳をしない、という点です。訳すのはつないだ翻訳エンジンのほうで、社内のサーバーで動くローカルLLM（Ollama）や、ネットワークに出ずに動く Argos Translate を選べば、文書は社外に出ません。逆に何も指定しないと Google 翻訳に送られます。本で確かめた版は pdf2zh 1.9.11 で、Linux のサーバーに Python 3.10 の venv で入れた形です。

## この本で書いたこと

本は、何ができて何ができないかの説明から始まり、入れる前に「どの文書を訳すか、社外に出してよいか、どの翻訳エンジンを使うか」を決める章、導入、翻訳エンジンの接続、日本語で使うときの指定と進みます。後半は、用語集・一括翻訳・品質チェックの流れ、社内だけに開く設定と更新・バックアップ、困ったときの逆引き、AI に頼む文の例です。付録にはキットのスクリプトと設定ファイルの全文を載せました。

もとになっているのは、当社が2026年9月に公開の英語の論文（Attention Is All You Need・15ページ）を社内のローカルLLM で訳して確かめた記録です。その中から、知っておいてほしいことを挙げます。

1つ目は、そのまま `pip install pdf2zh` で入れると起動しないことです。pdf2zh が取ってくる部品の `tencentcloud-sdk-python-tmt` が、2026年7月7日に出た 3.1.129 でクラスの名前を変えたため、`ImportError: cannot import name 'TextTranslateRequest'` で止まります。Tencent の翻訳を使わなくても止まります。本では、当社が確かめた 3.1.121 に固定する入れ方を書きました。

2つ目は、思考型のモデルで翻訳が遅くなる問題です。pdf2zh 1.9.11 は Ollama に推論を止める指定を送っていないので、gemma4 のようなモデルでは見えない推論が毎回生成されます。同じページ・同じモデル・同じ GPU で測ると、既定のままでは1ページ81秒、`think=False` を1行足すと14秒で、5.8倍の差がありました。訳の品質は同じ程度でした。この1行を足すスクリプトの使い方と、pdf2zh を更新すると部品の固定とこの修正が両方消えるので当て直す、という手順も書いています。

3つ目は、修正を当てた状態での実測です。GPU 1枚のサーバーで動かした gemma4 12B を並列4でつなぎ、15ページを179秒、1ページあたり11秒で訳しました。訳された日本語は9,783文字で、数式・式番号・節番号・引用番号・図表の位置はそのまま残りました。一方で、縦に1文字ずつ並んだ文字、2段組で段をまたぐ文、参考文献の一覧は崩れやすく、スキャンした画像だけの PDF は先に OCR が要ります。

4つ目は、細かい指定のつまずきです。`-lo ja` を忘れると中国語になる、`-p 3` は「3ページ目だけ」、出力先のフォルダが無いと翻訳を全部終えたあとで止まる、といったことを症状から引ける形にしました。

5つ目は、ネットワークに出ない Argos Translate との比べです。CPU だけで動き、MIT ライセンスですが、同じ英文を訳すと「Transformer」を「トランス」、「state of the art」を「新しい状態」と訳してしまいました。固有名詞と専門用語に弱いことを踏まえて、用語集で補うか、GPU を用意してローカルLLM にするかを決める進め方を書いています。

6つ目は、画面を社内に開くときの注意です。pdf2zh 1.9.11 のブラウザの画面は、コードの中で全てのアドレスの7860番で待ち受けるように決め打ちされていて、そのままでは認証もありません。nginx に認証を付けても7860番に直接来られると素通りなので、ファイアウォールで閉じ、別の端末から開かないことを人の目で確かめる手順にしました。nginx には `client_max_body_size 100M` と `proxy_read_timeout 1800` も要ります。

DeepL や OpenAI の API につなぐ形、Docker の形、Windows や Mac、HTTPS での公開などは当社が確かめていないので、本でもその都度「確かめていない」と書いています。

## AI に読ませて、一緒に導入する

この本は AI が読める電子書籍で、MCP（AI が外の情報や仕組みにつながるための決まった口）に対応しています。購入すると、あなた専用の URL が届くので、Claude Code を使っている方は次の1行でこの本を足せます。

```bash
claude mcp add --transport http pdfmathtranslate-book <あなた専用の URL>
```

足したあとは、たとえば「この本の手順で PDFMathTranslate を入れて、社内の Ollama につないで1ページ訳して」のように頼むと、AI が本の該当する章を読んで、説明しながら進めてくれます。第9章には、場面ごとの頼む文の例を載せました。ChatGPT や Claude のアプリにも足せます。

ただし、訳す PDF の中身や API キーは AI とのやりとりに貼らないこと、訳語や外から画面が開けないことは人が確かめること、も本の中で書いています。

## 日本語導入キット（Kurage App Store）との違い

当社では、この本とは別に、Kurage App Store で「英語PDFを社外に出さず日本語で読む（PDFMathTranslate 日本語導入・運用キット）」を販売しています。本は、なぜそうするのか、どう確かめたのかを説明するためのものです。キットのほうは、pdf2zh 1.9.11 に合わせて確かめた形を、そのまま自社のサーバーに置いて使える一式にしたものです。

キットに入っているのは、全体像とライセンスの線引きからトラブルシューティングまでの手順書8章、翻訳対象の棚卸し表・翻訳エンジン選定表・用語集・品質チェック表・障害記録のテンプレート5点、差し替える箇所を明示した systemd と nginx の設定です。スクリプトは5本で、部品の固定を含む導入、思考型モデルの修正、フォルダごとの一括翻訳、用語集を翻訳エンジンへの指示に差し込む翻訳、ページごとの日本語の文字数や数式・引用番号の残り具合を見る品質チェックです。Docker の設定ファイルも入っています。本を書きながらキットの手順を pdf2zh 1.9.11 のコードと突き合わせ、食い違っていたところはキットの側を直したので、本とキットの中身はそろっています。

キットの中身と動作環境は、キットの紹介ページ「[英語PDFを社外に出さず日本語で読む（PDFMathTranslate 日本語導入・運用キット）](https://kappstore.exbridge.jp/app.php?id=8adb859f30cb8cc5#ref=vibeblog-pdfmathtranslate)」で見られます。導入したときの実測は、以前の記事「[英語PDFを社外に出さずに日本語で読む](https://exbridge.jp/vibeblog/2026-09-04-pdf-translation-selfhosted.html)」でも紹介しています。

## 本を読む・キットを見る

- [『PDFMathTranslate 入門』の紹介ページ（X-Direct Kurage Mind）](https://www.exdirect.net/mind/pdfmathtranslate#ref=vibeblog-pdfmathtranslate)
- [英語PDFを社外に出さず日本語で読む（PDFMathTranslate 日本語導入・運用キット・Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=8adb859f30cb8cc5#ref=vibeblog-pdfmathtranslate)
- [導入の実測と思考型モデルの罠を書いた記事](https://exbridge.jp/vibeblog/2026-09-04-pdf-translation-selfhosted.html)
- [PDFMathTranslate を2日で御社の要件に合わせる記事](https://exbridge.jp/vibeblog/2026-12-06-pdfmathtranslate-nihongo-customize-2days.html)

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-pdfmathtranslate)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

PDFMathTranslate を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-pdfmathtranslate)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
