---
title: "Dify で社内規程に答えるチャットボットを作る｜規程に無いことを断らせるプロンプトと API の呼び方（Dify 1.21.0・gemma4）"
emoji: "📘"
type: "tech"
topics: ["dify", "chatbot", "rag", "ollama", "mcp"]
description: "Dify 1.21.0 と社内の Ollama（gemma4）で、就業規則や経費精算規程に日本語で答える社内チャットボットを作るときの、答え方の決まり（規程に無いことを作らせないプロンプト）、実際の答えと秒数、自社の質問で当たりを数える方法、社内のシステムから API で呼ぶときの返事の中身とコンソール API の 401 の罠をまとめました。電子書籍『Dify 入門』の第5章と第6章から抜き出した内容です。"
seo_title: "Dify チャットボットを社内規程で作る｜プロンプトと API"
head_keyword: "Dify チャットボット"
og_stat: "Dify チャットボット"
og_stat_label: "社内規程に答え、無いことは断る"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "Dify で就業規則や経費規程に答える社内チャットボットを作るときに、規程に無いことを答えさせないために入れた一文"
title_blogger: "Dify の社内チャットボットを社内のシステムから API で呼ぶときに見る返事の中身と、コンソール API のログインで 401 になる理由"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

Dify で社内のチャットボットを作りたいという相談の多くは、就業規則や経費精算規程のような社内規程に、社員の質問で答えさせたいというものです。Google の検索数でも、「dify チャットボット」は月260回、「dify api」は月320回ありました（2026年12月の Google 広告のキーワードプランナーで測った値です）。

当社はこの使い方を、Dify 1.21.0 と社内の Ollama で動かす gemma4 で確かめ、電子書籍『Dify 入門』にまとめて X-Direct Kurage Mind で出版しました。この記事では、本の第5章と第6章から、チャットボットとして社員に使ってもらう前に決めておくことと、社内のシステムから呼ぶときの API の話を抜き出して書きます。Dify の立て方、gemma4 の考えごとの止め方、埋め込みモデルの選び方は、前に書いた[Dify をローカルLLMで使う記事](https://exbridge.jp/vibeblog/2026-12-15-dify-local-llm-rag-nihongo-dounyu-kit.html)にあります。

[![『Dify 入門』の表紙。社内文書に日本語で答える AI を自社で](https://www.exdirect.net/mind/pub/dify/cover.jpg)](https://www.exdirect.net/mind/dify#ref=vibeblog-dify-chatbot)

規程に無いことを断らせる一文と、実際の答えを、Kurage が1分で話すショート動画にしました。

[![Kurage の驚きのショート動画「規程に無いことは断る」。本と規程の綴じから光の糸がノートPCへ流れる背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/e892f28e754978f2.jpg)](https://kurage.exbridge.jp/kuragev.php?id=e892f28e754978f2#ref=vibeblog-dify-chatbot)

## 規程に無いことは「書かれていません」と答えさせる

社内のチャットボットでいちばん困るのは、規程に書いていないことを、それらしく答えてしまうことです。社員はチャットボットの答えを会社の決まりだと受け取ります。

そこで、アプリのプロンプト（手順）に次の一文を入れました。当社が実際に使ったものです。

```text
あなたはサンプル商事の社内ヘルプデスクです。社内規程（コンテキスト）に書いてあることだけを根拠に、日本語で短く答えてください。
規程に無いことは「規程に書かれていません。総務課に確認してください」と答えてください。
```

会社名と問い合わせ先の部署は、自社のものに置き換えます。規程に無いことは推し量らせず、どこに聞けばよいかを答えさせる、というのが社内で使うときにいちばん大事なところだと考えています。

## 実際にどう答えたか

架空の会社「株式会社サンプル商事」の社内規程6本（就業・経費・情報セキュリティ・購買・テレワーク・慶弔）をナレッジに入れ、埋め込みモデルは bge-m3、答えるモデルは gemma4:12b（think false・num_ctx 8192・temperature 0.2）で聞きました。

「終電を逃したときのタクシー代は会社に請求できますか」には、「はい、請求できます。ただし、精算時には領収書と利用理由を添える必要があります。」と答えました。6.9秒で、経費精算規程の第5条のとおりです。

「15万円のプリンターを買いたい。何をすればいい？」には、5万円以上50万円未満なので部長の承認を得ること、10万円以上なので2社以上から見積りを取って比較表を稟議に添えること、の2つを答えました。12.5秒で、購買規程の第4条と第5条を両方引いています。

規程に答えの無い「社員旅行の積立金はいくらですか」には、「規程に書かれていません。総務課に確認してください。」と答えました（10.5秒）。

![見本の規程を入れたチャットに「終電を逃したときのタクシー代は出ますか？」と聞いた画面。経費規程どおりに答え、下の「引用」に根拠の規程が並ぶ](assets/dify-kit-rag-chat.png)

答えを確かめたのはこの3問で、質問集の10問すべてをチャットで聞き直してはいません。秒数は、同じ Ollama で別の処理を同時に動かしていたときのものです。

## 社員に使ってもらう前に、自社の質問で当たりを数える

チャットボットの答えは、ナレッジの検索で拾った文書をもとに書かれます。検索が見当違いの規程を拾っても、画面にエラーは出ません。もっともらしい間違いが返ってくるだけです。

当社は規程の言葉を使わずに言い換えた質問10問で、正しい規程が何番目に出るかを数えました。1番目に正しい規程が出たのは、nomic-embed-text で10問中5問、bge-m3 で10問中10問でした。nomic-embed-text は「結婚したらお祝いはもらえますか」を就業規則と、「終電を逃したときのタクシー代は会社に請求できますか」をテレワーク規程と取り違えています。

キットの `scripts/rag_compare.py` は、質問と正しい文書のファイル名を組にした JSON を読み、埋め込みモデルごとにナレッジを作って、1番目と3番目までに正解が出たかを数えます。

```json
[
 ["新幹線でグリーン車に乗ってもいいですか", "02_keihi.md"],
 ["親が亡くなったら何日休めますか", "06_keicho.md"]
]
```

見本の規程は1本600〜900字ほどで、実際の会社の規程よりずっと短いものです。長い規程を自動で分けたときにどう当たるかは確かめていないので、本では、自社の規程とよく聞かれる質問に差し替えて、導入の前と、社員に使ってもらう前にもう一度測ることを勧めています。

## 社内のシステムから API で呼ぶ

作ったチャットボットは、アプリの画面の「API アクセス」でキーを作れば、社内のシステムから呼べます。

```bash
curl -s -X POST http://127.0.0.1:18345/v1/chat-messages \
  -H 'Authorization: Bearer app-xxxxxxxx' -H 'Content-Type: application/json' \
  -d '{"inputs":{},"query":"終電を逃したときのタクシー代は会社に請求できますか","response_mode":"blocking","user":"soumu-01"}'
```

返事の `answer` に答え、`metadata.retriever_resources` に根拠の文書名、`metadata.usage` にトークン数と時間が入ります。続けて質問するときは、返ってきた `conversation_id` を次の依頼に入れます。`user` には社員番号などを入れておくと、ログで誰の質問かが分かります。

規程を改定したときは、ナレッジ用の別の API キーで `POST /v1/datasets/<ナレッジのID>/document/create-by-text` を呼び、`indexing-status` が `completed` になるのを待てば、社内のシステムから入れ替えられます。

## コンソール API のログインは、パスワードを base64 にしないと 401

アプリの作成やモデルの登録を、導入のときにスクリプトで済ませたいことがあります。これは画面の裏で動いているコンソール API でできますが、1つ罠がありました。ログインのパスワードをそのまま送ると、401「Invalid encrypted data」で断られます（1.21.0 で実測）。パスワードは base64 にして送る決まりになっています。

```python
requests.post(B + '/console/api/login', json={'email': ..., 'password': base64.b64encode(pw.encode()).decode(), 'remember_me': True})
```

ログインのあとは、Cookie の `csrf_token` の値を `X-CSRF-Token` のヘッダーに入れて呼びます。コンソール API は公式に公開されている API ではなく、版によって変わることがあるので、業務で毎日使うのはアプリの API とナレッジの API にして、コンソール API は導入のときの自動化だけにするのが安全です。

なお、Dify 1.21.0 のアプリを MCP サーバーとして公開する機能は、当社では確かめていません。

## 本を AI に読ませて、一緒に作る

『Dify 入門』は、AI が読める電子書籍です（MCP 対応）。購入すると専用の URL が届き、Claude Code に次の1行で足せます。

```bash
claude mcp add --transport http dify-book <あなた専用の URL>
```

足したあとは、「この本の手順で Dify を立てて、見本の規程で検索の当たりを数えて、毎日のバックアップも登録して」のように頼めば、AI が本の該当する章を読んで作業を進めます。ChatGPT や Claude のアプリにも足せます。答えに英語の考えごとが混ざっていないか、規程に無い質問で断っているか、バックアップから戻せるかは、人が見て確かめてください。

本の手順書・スクリプト・見本の規程と質問は、Kurage App Store の [Dify 日本語導入キット](https://kappstore.exbridge.jp/app.php?id=7b586877e1095a2c#ref=vibeblog-dify-chatbot) にまとめています。本は、なぜその設定にするのか、どう測ったのかを説明する解説です。

## 本を読む・キットを見る

- 本の紹介ページと目次: [『Dify 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/dify#ref=vibeblog-dify-chatbot)
- 本の中身と、誰に向けた本かの紹介: [Dify 入門（X-Direct ブログ）](https://www.exdirect.net/guide/dify-nyumon-ebook-shanai-kitei-ai#ref=vibeblog-dify-chatbot)
- 導入キットの中身: [Dify 日本語導入キット（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=7b586877e1095a2c#ref=vibeblog-dify-chatbot)
- キットを作るときに確かめたこと: [Dify をローカルLLMで使う｜Ollama の gemma4 と日本語の RAG を Docker で実測](https://exbridge.jp/vibeblog/2026-12-15-dify-local-llm-rag-nihongo-dounyu-kit.html)

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-dify)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

Dify を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-dify)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
