---
title: "Docmost 入門｜社内 Wiki を自社サーバーに立て、日本語の検索で見つかる書き方まで決める本"
emoji: "📘"
type: "tech"
topics: ["docmost", "電子書籍", "oss", "社内wiki", "mcp"]
description: "Notion・Confluence の代わりに、オープンソースの社内 Wiki「Docmost」を自社のサーバーに docker で立て、日本語で社内に広げるまでを解説した電子書籍『Docmost 入門』の紹介です。v0.95.0 で確かめた日本語の検索の穴（「議事録」で0件）と、書き方の決まりで塞ぐ方法、バックアップの戻し方まで書いています。"
seo_title: "Docmost 入門｜日本語の検索の穴と社内展開"
head_keyword: "docmost 入門"
og_stat: "Docmost 入門"
og_stat_label: "日本語検索の穴を塞ぐ書き方"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。『Docmost 入門 社内 Wiki を自社サーバーで（導入・日本語・社内展開）』を、当社の電子書籍の販売サイト X-Direct Kurage Mind で出版しました。手順書・議事録・顧客メモを Notion や Confluence に置いていて、使う人が増えるたびに費用が積み上がることや、社外のクラウドに社内の文書を置くことに悩んでいる会社の、情報システムの担当や総務、部署のリーダーの方に向けて書いた本です。

[![『Docmost 入門』の表紙](https://www.exdirect.net/mind/pub/docmost/cover.jpg)](https://www.exdirect.net/mind/docmost#ref=vibeblog-docmost)

## Docmost とは

Docmost は、TypeScript で書かれたオープンソースの Wiki・文書共有のシステムです。部署ごとの「スペース」に文書を分け、ページを階層で整理し、複数の人が同じページを同時に編集できます。Notion や Confluence の使い勝手を、自社のサーバーの上で実現することを狙っています。ライセンスは AGPL-3.0 で、`ee/` の下にある有料版の機能だけが別のライセンスです。

本に書いたことは、当社が2026年9月3日に Docmost v0.95.0 を実際に立てて確かめた記録と、2026年12月に同じ v0.95.0 でバックアップの戻し方や有料版の機能の境目を確かめ直した記録をもとにしています。それより新しい版、Linux と docker 以外の動かし方、有料版の機能は確かめていない、と本の最初に書いています。

## この本で書いたこと

第1章で、Docmost にできることと、ライセンスキーを入れない Community 版と有料版（Business・Enterprise）の境目を説明します。第2章でサーバー・社員が開く URL・招待メールのアドレス・添付の置き場所を決め、第3章で docker の3つのコンテナ（本体・PostgreSQL・Redis）を立てて、HTTPS と SMTP を設定し、最初の管理者を作ります。第4章が日本語の設定と検索の穴、第5章が部署ごとのスペースと階層の設計、第6章が Notion・Confluence・Markdown からの移行、第7章が招待・バックアップ・更新・監視、第8章が困ったときの逆引き、第9章が AI に頼む方法です。付録には設定ファイル、バックアップのスクリプト、テンプレートの全文を載せています。

本の中で確かめたことのうち、とくに知っておいてほしいものを挙げます。

- 画面の日本語訳は、英語の `en-US/translation.json` の1,339項目に対して日本語も1,339項目がそろっていました。ユーザーごとの設定で「日本語 (Japanese)」を選ぶだけで画面が日本語になります。
- いちばん大事なのは検索です。営業部のスペースに3ページを入れて試したところ、「見積」「A社」「業務手順」は当たったのに、タイトルにある「議事録」と本文にある「契約更新」は0件でした。PostgreSQL の全文検索の仕組みが空白や記号で言葉を区切るため、日本語が続いた所の途中の言葉が当たらないことがあります。
- 穴を塞ぐ書き方の決まりを5つにまとめました。タイトルの言葉の間に空白を入れる、本文の先頭に「関連: 議事録 / 営業部 / A社」のようなキーワードの行を置く、固有名詞を【 】で囲む、日付は YYYY-MM-DD を先頭に置く、テンプレートから作ってキーワードの行を消さない、の5つです。2026年12月に、「【A社】の【契約更新】」と書いたページは「契約更新」で当たり、囲まずに書いたページは当たらないことを確かめました。
- テンプレート、API キー、AI の機能は有料版でした。Docmost に使える機能を問い合わせる口は `"tier":"free"` と空の一覧を返し、テンプレートの登録も API キーの発行も `403 This feature requires a valid license.` で断られました。本では、テンプレートの代わりにページを複製するやり方と、ログインの Cookie で API を使う方法を説明しています。
- 見本のまま起動すると、`APP_SECRET` が32文字に足りずに docmost のコンテナが再起動を繰り返しました。`openssl rand -hex 32` の出力に置き換えて直します。API でページを新しく足すときは `format` を付けないと 400 になることも、確かめた結果として載せています。
- バックアップのスクリプトは、PostgreSQL のダンプと添付のボリュームを毎日取り、30日より古いものを消します。正常なとき、フォルダを間違えたとき、docmost を止めたとき、db を止めたときに、それぞれ 0・2・1・1 で終わることを確かめました。戻すときは、本体より先にデータベースを戻すのが要点です。

Notion や Confluence の実際の書き出しを使った移行は確かめておらず、確かめたのは Markdown のファイルの取り込みまでだ、ということも本にそのまま書いています。

## AI に読ませて、一緒に導入する

この本は、AI が読める電子書籍です（MCP 対応）。購入すると、あなた専用の URL が届きます。Claude Code を使っている方は、次の1行でこの本を足せます。

```bash
claude mcp add --transport http docmost-book <あなた専用の URL>
```

足したあとは、たとえば「この本の手順で Docmost を立てて、/api/health とバックアップのファイルまで確かめて」と頼めば、AI が本の該当する章を読み、説明しながら作業を進めます。本の中のコマンドと設定は、キットに入っている形のまま載せています。ただし、ブラウザで画面が開くか、ほかの人のカーソルが見えるか、検索で文書が見つかるかは、人が画面で見て確かめてください。データベースのパスワードや秘密鍵は、AI とのやりとりに貼らないようにしてください。

ChatGPT や Claude のアプリにも足せます。その場合は、本の中を探して読み、要約や解説をしてくれます。

## 日本語導入キット（Kurage App Store）との違い

当社では、この本とは別に、Kurage App Store で導入・運用のキットも出しています。本は、なぜそうするのか、どう確かめたのかを説明する解説です。キットは、すぐ使える形にまとめた一式で、次のものが入っています。

- 全体像からトラブルシューティングまでの手順書7章（`docs/00`〜`docs/06`）
- テンプレート7点（議事録・手順書・顧客メモ・スペース設計表・書き方の規約・移行チェック・障害記録）
- 差し替える場所を示した docker compose の設定
- PostgreSQL と添付を毎日取るバックアップのスクリプト
- AI に最初に読ませる指示書 `AI-START-HERE.md`

設定ファイル・スクリプト・テンプレートは短いので、本の付録にも全文を載せています。本だけで進める場合は、付録のとおりに自分でファイルにして使えます。キットのページはこちらです。

[Docmost日本語導入・運用キット](https://kappstore.exbridge.jp/app.php?id=7495b31ca104b483#ref=vibeblog-docmost)

日本語の検索の穴を見つけたときの記録と、御社の書き方に合わせて直す話も、記事にしています。

- [Docmost を日本語で立てて分かった、日本語検索の穴と対策（Notion・Confluence の代替を自社サーバーに）](https://exbridge.jp/vibeblog/2026-09-03-docmost-japanese-guide.html)
- [Docmost を日本語で導入・カスタマイズ（社内 Wiki を御社の書き方に合わせて2日で）](https://exbridge.jp/vibeblog/2026-12-06-docmost-nihongo-customize-2days.html)

## 本を読む・キットを見る

- 本の紹介と目次は、X-Direct Kurage Mind の[『Docmost 入門』のページ](https://www.exdirect.net/mind/docmost#ref=vibeblog-docmost)にあります。
- すぐ使える一式は、Kurage App Store の[Docmost日本語導入・運用キット](https://kappstore.exbridge.jp/app.php?id=7495b31ca104b483#ref=vibeblog-docmost)です。
- 検索の穴を確かめたときの記録は、[Docmost を日本語で立てて分かった、日本語検索の穴と対策](https://exbridge.jp/vibeblog/2026-09-03-docmost-japanese-guide.html)に書きました。

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-docmost)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

Docmost を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-docmost)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
