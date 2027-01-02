---
title: "GPT-Ada とは｜OpenAI が Voyager で協力企業だけに出した未公開のモデルと、昔の ada との違い"
emoji: "🚪"
type: "tech"
topics: ["gptada", "openai", "voyager", "llm", "codex"]
description: "GPT-Ada は、OpenAI が2026年12月に始めた協力企業向けの Voyager で、最初に出したまだ一般には公開していないモデルです。誰が、どこから使えるのか、OpenAI が発表した半導体の設計や GDPx の数字、安全性の評価の書き方、報道が指摘した点、そして2024年に終わった昔の ada や Ada という会社との違いを、OpenAI の公式の発表から整理しました。"
seo_title: "GPT-Ada とは｜OpenAI Voyager の未公開モデルを整理"
head_keyword: "GPT-Ada"
og_stat: "GPT-Ada"
og_stat_label: "OpenAI が協力企業だけに出した未公開モデル"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "GPT-Ada はまだ誰でも使えるモデルではない。OpenAI の Voyager の発表で、分かっていることと分からないこと"
title_blogger: "GPT-Ada GPT Ada OpenAI Voyager 未公開モデル Codex API 協力企業 AMD Shopify GDPx 安全性 ada 違い"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「GPT-Ada」という名前は、2026年12月の終わりに急に検索されるようになった言葉です。Kurage のニュース動画でも名前を出しましたが、動画は何本かのニュースをまとめたもので、中身までは話せていませんでした。この言葉で探して来てくださる方がいたので、公式に発表されたことだけで整理します。

もとにした資料は、OpenAI の公式の発表「[OpenAI Voyager](https://openai.com/index/voyager/)」と、それを報じた [TechCrunch の記事](https://techcrunch.com/2026/12/21/openai-wants-partners-for-gpt-ada-a-powerful-unreleased-ai-model/)（2026年12月21日）です。当社は GPT-Ada を使える立場になく、触ってもいません。

もとの Kurage のニュース動画は[こちら](https://kurage.exbridge.jp/kuragev.php?id=79363cab227742d4#ref=vibeblog-gptada)です。

[![Kurage のショート動画「GPT-Ada とは」。金色の光がもれる少しだけ開いた重い扉を背景に、大きな見出しと、右下に話す Kurage のサムネイル](https://kurage.exbridge.jp/thumbs/b5bbe357e359595a.jpg)](https://kurage.exbridge.jp/kuragev.php?id=b5bbe357e359595a#ref=vibeblog-gptada)

1分弱のショート動画でも、要点を紹介しています。

## GPT-Ada とは

GPT-Ada は、OpenAI が新しく始めた「Voyager」という仕組みで、最初に出したモデルです。OpenAI の発表では、Voyager は「企業と研究機関を AI の最前線に近づける新しいプログラム」と書かれていて、選ばれた少数の協力企業が、まだ一般に出していない力を先に使い、OpenAI と一緒に新しい使い方を作る、という形です。

つまり GPT-Ada は、ChatGPT の画面から誰でも選べるモデルではありません。発表には、参加したい組織は問い合わせてほしいと書かれ、関心を登録する窓口が置かれています。どういう会社なら選ばれるのかという条件は書かれていません。TechCrunch は、費用や時間がかかりすぎて手が出なかった複雑な課題を持ち、ほかに無いデータを持つ会社や研究機関を対象にしている、と伝えています。

## どこから使えるのか

OpenAI の発表では、協力企業は Codex、OpenAI の API、協力先の会社のサービスを通して使える、とされています。協力企業が自分で使う場合のほかに、OpenAI の研究者が協力企業の代わりに、開発中のモデルで試験をする場合もある、と書かれています。

料金は発表には書かれていません。今後について OpenAI は、Voyager の協力企業には新しいモデルと力を順に出していくこと、そして多くの力は誰でも使えるモデルにも持ってくる予定であることを書いています。GPT-Ada そのものを一般に出す日付は書かれていません。

## OpenAI が発表した数字

発表には、協力企業の声と一緒に、いくつかの数字が載っています。どれも OpenAI か、OpenAI と一緒に試した相手が出した数字で、外の人が同じ条件で測り直したものではありません。その前提で、主なものを並べます。

- 半導体の設計：推論の量を最大にしたとき、設計の90%が3つの条件をすべて満たし、合格した設計の処理量は基準のコアの平均5.0倍だった（GPT-6.3 Astra は2.1倍）
- GDPx：続けて取り組む形で37.1点。Claude Fable 5.2 の15.6点の2倍を超える、と OpenAI は書いています
- GPU の計算の部品の最適化：GPT-Ada を使ったエージェントで、Codex の中の GPT-6.3 Astra の処理量を、同じくらいの待ち時間のまま30%より多く上げた
- ソフトウェアの開発：1人のエンジニアがエージェントを使って、2日で JavaScript のエンジンを作った

協力企業としては、AMD、Shopify、Higgsfield、Epic Games、Diode Computers などの名前が挙がっています。

## 安全性はどう書かれているか

OpenAI の発表では、GPT-Ada は、外部の相手も含めた安全性・セキュリティ・整合性（アライメント）の試験を一通り受けた、と書かれています。そのうえで、OpenAI 自身の危険性の評価の枠組みで、サイバーセキュリティでは最も高い「Critical」の水準に、生物・化学と AI の自己改良では「High」の水準に達している、とも書いています。使わせる相手は、解きたい課題ごとに決める、という書き方です。

一方、TechCrunch は、OpenAI の社内の整合性の試験では良い結果だったものの、外の評価者が整合性やはぐらかしについて試すことを許された様子は見えない、と指摘しています。協力企業との知的財産の取り決めがはっきりしない点も挙げています。

強いモデルを、最初から誰にでも出すのではなく、選んだ相手に用途を決めて出す。GPT-Ada は、そういう出し方の最初の例として読むのがよいと思います。

## 昔の「ada」や、Ada という会社とは別のもの

「gpt ada」で調べると、別のものが混ざって出てきます。混同しやすいものを3つ挙げておきます。

1つ目は、GPT-3 の時代の `ada` というモデルです。OpenAI の[提供終了の一覧](https://developers.openai.com/api/docs/deprecations)によると、`ada` と `text-ada-001` は2024年1月4日に提供を終えていて、代わりは `babbage-002` と `gpt-3.5-turbo-instruct` とされています。

2つ目は、文章を数値の並びに変える埋め込みのモデル `text-embedding-ada-002` です。名前に ada が入っていますが、GPT-Ada とは関係がありません。

3つ目は、カスタマーサポートの自動化をしている Ada という会社です。OpenAI のサイトには、この会社が OpenAI の API をどう使っているかの[事例のページ](https://openai.com/index/ada/)があり、URL も似ているので間違えやすいところです。

2026年12月からの「GPT-Ada」は、このどれでもなく、Voyager の最初のモデルのことです。

## 中小の会社にとっての意味

GPT-Ada そのものを中小の会社がすぐに使うことは、今のところありません。ただ、OpenAI が「多くの力を、誰でも使えるモデルにも持ってくる」と書いている以上、半導体や GPU の計算の部品の最適化のような、これまで大きな会社の専門の部署がしていた仕事の一部は、いずれ手の届く道具に降りてくるはずです。

そのときに慌てないように、今のうちに、自社の業務のどこを AI に読ませ、どこを人が決めるのかを分けておくのがよいと考えています。当社はその土台の作り方を、電子書籍『[AIシステム基盤の作り方](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-gptada)』にまとめています。

- [OpenAI Voyager（OpenAI の公式の発表）](https://openai.com/index/voyager/)
- [TechCrunch：OpenAI wants partners for GPT-Ada](https://techcrunch.com/2026/12/21/openai-wants-partners-for-gpt-ada-a-powerful-unreleased-ai-model/)
- [もとになった Kurage のニュース動画](https://kurage.exbridge.jp/kuragev.php?id=79363cab227742d4#ref=vibeblog-gptada)
