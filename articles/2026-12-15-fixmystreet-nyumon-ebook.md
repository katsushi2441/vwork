---
title: "FixMyStreet 入門｜道路の穴・不法投棄を住民が地図で通報する仕組みを、日本語と日本の市区町村の境界で立てる本"
emoji: "📘"
type: "tech"
topics: ["fixmystreet", "電子書籍", "oss", "住民通報", "mcp"]
description: "道路の穴や不法投棄、切れた街灯を住民が地図と写真で通報するオープンソース「FixMyStreet」を、Docker で立て、日本語の画面と日本の市区町村・区の境界で受け付けられるようにするまでを解説した電子書籍『FixMyStreet 入門』の紹介です。画面の文言1,456件のうち1,409件を訳し、名古屋市の地図で通報フォームが動くところまで確かめて書いています。"
seo_title: "FixMyStreet 入門｜住民通報を日本語と市区町村で"
head_keyword: "fixmystreet 入門"
og_stat: "FixMyStreet 入門"
og_stat_label: "地図で受ける困りごと通報"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。『FixMyStreet 入門 道路の穴・不法投棄を住民が地図で通報する仕組み（導入・日本語・市区町村の境界）』を、当社の電子書籍の販売サイト X-Direct Kurage Mind で出版しました。市区町村の担当の方のほか、議員事務所や政党支部、自治会や団体で、住民の困りごとを受け付けて役所につなぐ仕事をしている方に向けて書いた本です。道路の穴や不法投棄の連絡が電話やメール、SNS のメッセージにばらばらに届き、どこの話なのか、誰が対応したのかが追えなくなっている、という悩みに向けたものです。

[![『FixMyStreet 入門』の表紙](https://www.exdirect.net/mind/pub/fixmystreet/cover.jpg)](https://www.exdirect.net/mind/fixmystreet#ref=vibeblog-fixmystreet)

## FixMyStreet とは

FixMyStreet は、住民が地図にピンを置き、分類を選んで写真つきで通報し、その通報が場所を受け持つ対応機関の分類ごとのメールへ回り、対応の状況が地図と一覧で公開される仕組みです。英国の mySociety という団体が2007年から開発・運営していて、ライセンスは AGPL-3.0 です。千葉市の「ちばレポ」で知られるような仕組みを、自前で持つための土台になります。対応機関を事務所にして通報先を事務所のメールにすれば、議員事務所や団体が自分の名前で運営する「困りごと受付」としても使えます。

本に書いたことは、当社が2026年9月7日に Ubuntu 22.04、Docker 28.4、Docker Compose v2.39、公式イメージ `fixmystreet/fixmystreet:stable` で立てて確かめた記録と、10月4日に背景の地図を国土地理院の淡色地図に替えた記録、12月15日にキットの設定とコードを読み直して確かめたことにもとづいています。

## この本で書いたこと

第1章で FixMyStreet の組み立て（nginx・本体・PostgreSQL・memcached の4つのコンテナ）と画面の見方を説明し、第2章で運営する名前、受け付ける地域、分類と通報先、背景の地図を決めます。第3章でリポジトリを取ってきて設定を書き換えて起動し、第4章で日本語にし、第5章で区域・対応機関・分類を登録して通報フォームで確かめます。第6章が公開とメールの送信、第7章が運用、第8章が困ったときの逆引き、第9章が AI に頼む方法です。

本の中で確かめたことのうち、とくに知っておいてほしいものを挙げます。

- FixMyStreet には日本語がありませんでした。当社は画面の文言1,456件のうち1,409件（96.8%）を、当社のサーバーで動かしている言語モデルで訳し、値の差し込み口やタグが原文と1つでも違う訳は採らない形で確かめてから、本家の mySociety に Pull Request で送りました。残る47件は、管理画面のヘルプの文が中心です。
- 日本語にするには、コンテナの中で日本語のロケールを作る、訳のファイルを `.mo` に変える、起動し直す、の3つが要ります。どれか1つでも抜けると画面は英語のままでした。
- 日本語のロケールはコンテナの中にだけ作られるので、`docker compose down` のあとの `up` や、設定を書き換えたあとの `up -d` でコンテナが作り直されると消えます。当社も、地図を国土地理院のものに替えて立て直したときに、画面が英語に戻っていました。
- 公式の Docker の設定は、境界のサービスが試験用の偽物（`fakemapit`）になっていて、日本の区域は何も引けません。キットでは MapIt Global に切り替え、名古屋市役所の位置で名古屋市 `989637` と中区 `871979` の区域の番号が引けることを確かめました。市全体を1つの対応機関にするか、区ごとに分けるかを選べます。
- 公開の前に必ず変えることが2つあります。試験用の設定（`STAGING_SITE: 1`）のままだと、通報のメールは担当ではなく通報した本人に送られ、住民から見れば送れているのに担当には1通も届きません。もう1つは、公式の設定で一度でも起動していた場合に、見本の管理者が誰でも読める見本のパスワードのまま残っていないかを確かめることです。
- 背景の地図は、公式の既定では OpenStreetMap 本家のタイルで、自社のサーバーで公開する用途には向きません。キットでは、出典を表示すれば申請なしで使える国土地理院の淡色地図に替えています。
- 本体のコンテナの中では systemd が動くので、`cgroup: host` と `/sys/fs/cgroup` の行を消すと起動しません。Perl と PostgreSQL で動く形のため、共有のレンタルサーバーでは動かない、ということも書いています。

当社が確かめたのは、通報フォームを開いて登録した分類3件が日本語で並び、「次へ」で詳細の入力に進めるところまでです。通報を最後まで送って担当にメールが届くところ、Open311 での連携、スマホのアプリからの通報は確かめていない、と本に書き分けています。

## AI に読ませて、一緒に導入する

この本は、AI が読める電子書籍です（MCP 対応）。購入すると、あなた専用の URL が届きます。Claude Code を使っている方は、次の1行でこの本を足せます。

```bash
claude mcp add --transport http fixmystreet-book <あなた専用の URL>
```

足したあとは、たとえば「この本の手順で FixMyStreet を日本語で立てて、うちの市を対応機関にして分類を3つ登録して」と頼めば、AI が本の該当する章を読み、説明しながら作業を進めます。ただし、通報フォームに分類が日本語で並ぶか、公開の前に試験用の設定を外したかは、人の目で見て確かめてください。管理者やメールサーバーのパスワードは、AI とのやりとりに貼らないようにしてください。

ChatGPT や Claude のアプリにも足せます。その場合は、本の中を探して読み、要約や解説をしてくれます。

## 日本語導入キット（Kurage App Store）との違い

当社では、この本とは別に、Kurage App Store で日本語導入キットも出しています。本は、なぜそうするのか、どう確かめたのかを説明する解説です。キットは、すぐ使える形にまとめた一式で、次のものが入っています。

- 起動から日本語化、区域と分類の登録、通報フォームの確かめまでの構築手順書と、落とし穴8個
- 日本向けの設定（`conf/general.yml-jp`・`docker-compose.override.yml`）
- 日本語訳と、国土地理院の地図を使うためのファイル
- 対応機関と分類をデータベースに登録する SQL と、緯度経度から区域の番号を引くツール
- AI に最初に読ませる指示書 `AI-START-HERE.md` と、設置後の作業を頼む指示文3本

キットのページはこちらです。

[FixMyStreet 日本語導入キット（道路の穴・不法投棄の通報プラットフォームを自前で・Docker/VPS編）](https://kappstore.exbridge.jp/app.php?id=b34e36cfaad27a14#ref=vibeblog-fixmystreet)

日本語化して名古屋の地図で動かしたときの記録も、記事にしています。

- [FixMyStreet を日本語化して名古屋の地図で動かし、本家に Pull Request を出すまで](https://exbridge.jp/vibeblog/2026-09-07-fixmystreet-japanese-guide.html)
- [FixMyStreet を日本語で導入・カスタマイズ（地域の困りごとの受付を2日で御社の要件に）](https://exbridge.jp/vibeblog/2026-12-06-fixmystreet-nihongo-customize-2days.html)

## 本を読む・キットを見る

- 本の紹介と目次は、X-Direct Kurage Mind の[『FixMyStreet 入門』のページ](https://www.exdirect.net/mind/fixmystreet#ref=vibeblog-fixmystreet)にあります。
- すぐ使える一式は、Kurage App Store の[FixMyStreet 日本語導入キット（Docker/VPS編）](https://kappstore.exbridge.jp/app.php?id=b34e36cfaad27a14#ref=vibeblog-fixmystreet)です。
- 日本語化したときの記録は、[FixMyStreet を日本語化して名古屋の地図で動かし、本家に Pull Request を出すまで](https://exbridge.jp/vibeblog/2026-09-07-fixmystreet-japanese-guide.html)に書きました。

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-fixmystreet)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

FixMyStreet を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-fixmystreet)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
