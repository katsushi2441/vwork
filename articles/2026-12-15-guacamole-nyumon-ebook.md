---
title: "Apache Guacamole 入門｜VPN を配らずにブラウザから社内の PC・サーバーへ SSH・RDP・VNC でつなぐ本（日本語・2段階認証・総当たり対策）"
emoji: "📘"
type: "tech"
topics: ["guacamole", "電子書籍", "oss", "リモート接続", "mcp"]
description: "ブラウザだけで社内の PC・サーバーに SSH・RDP・VNC でつなぐオープンソース Apache Guacamole を、自社のサーバーに Docker で立てて社員に使ってもらうまでを書いた電子書籍『Apache Guacamole 入門』の紹介です。画面の日本語は本体の64.1%、SSH はフォントを指定しないと日本語が崩れること、中継の IP を書かないと偽の X-Forwarded-For で総当たり対策をすり抜けられることを、1.6.0 で実際に確かめて書いています。"
seo_title: "Apache Guacamole 入門｜ブラウザで社内PCへ日本語で"
head_keyword: "guacamole 入門"
og_stat: "Apache Guacamole 入門"
og_stat_label: "SSHの日本語と総当たり対策の穴"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。ブラウザだけで社内の PC・サーバーにつなぐオープンソースの Apache Guacamole（アパッチ・ワカモレ）を、自社のサーバーに立てて社員に使ってもらうまでを書いた『Apache Guacamole 入門』を、当社の電子書籍の販売サイト X-Direct Kurage Mind で出版しました。在宅や外出先から社内の機械を使う社員のために、VPN やリモート接続のソフトを端末に1台ずつ入れていて、その手間と管理が追いつかなくなっている会社の、情報システムの担当や総務の方に向けて書いた本です。立て方と同じくらいの分量を、日本語で使うときの落とし穴と、入口としての守り方に割いています。

[![『Apache Guacamole 入門』の表紙](https://www.exdirect.net/mind/pub/guacamole/cover.jpg)](https://www.exdirect.net/mind/guacamole#ref=vibeblog-guacamole)

## Apache Guacamole とは

Apache Guacamole は、ブラウザから社内の PC・サーバーに SSH・RDP・VNC でつなぐためのゲートウェイです。社員はブラウザで自社の Guacamole にログインし、一覧に並んだ接続先のうち、管理者が許したものだけをクリックしてつなぎます。社内の PC・サーバーから見ると、つないでくるのは中継の guacd が動くサーバー1台だけなので、社員の端末から社内の機械への直接の通り道はできません。

ライセンスは Apache License 2.0 で、本では、2026年12月3日に公式の Docker イメージ 1.6.0 と PostgreSQL 16 を Ubuntu 22.04 の上で立てて確かめた記録をもとにしています。1.6.0 は、そのとき Docker Hub にあった最新のリリースです。

## この本で書いたこと

本は、入れる前の決めごとから始まります。第2章で、置くサーバー、誰が・どの機械に・どこからつないでよいか、接続先のパスワードを保存するか、録画するか、社外に開くかを決め、第3章でキットの設定ファイルを置いてデータベースの初期化の SQL を作り、起動して最初に管理者のパスワードを変えます。そのあと、日本語の表示と入力、接続先の登録、権限と2段階認証、HTTPS の中継と総当たり対策、バックアップと復元、困ったときの逆引き、AI に頼む文の例と続きます。

本の中で、当社が実際に確かめて書いたことをいくつか挙げます。

1つ目は、画面の日本語がどこまで入っているかです。ブラウザの言語が日本語なら、設定をしなくてもログイン画面から日本語で出ます。ただ、公式イメージの中の言語ファイルを数えると、本体の文言で日本語があるのは782項目中501項目、64.1%でした。利用者がふだん触る画面は日本語ですが、CSV の取り込み、録画の再生、2段階認証の管理欄、接続の細かい設定は英語のまま残り、その一覧を付録に載せています。

2つ目は、SSH で日本語が崩れる問題です。SSH の文字はブラウザではなく guacd がサーバーの側で描いて送ってくるので、guacd の中のフォントで出方が決まります。guacd 1.6.0 のイメージには日本語のフォントが入っているのに、接続先の「フォント名」を空のままにすると、日本語の字の間が空き、行の先頭の字が消えました。「今日の作業メモ」が「 日の作業メモ」になる、という崩れ方です。フォント名に Noto Sans Mono CJK JP と書くと、同じファイルが正しく出ました。

3つ目は、日本語の入力とキーボード配列です。手元で変換・確定した日本語は、SSH にはそのまま届きましたが、Linux の xrdp への RDP では英数字だけが届き、日本語は消えました。本物の IME ではなく、ブラウザの開発者向けの仕組みで試した結果だと本に書いています。RDP のキーボード配列は ja-jp-qwerty で、xrdp に記号21文字を打って全部一致することを確かめました。

4つ目が、この本でいちばん伝えたかったことです。前に nginx や Caddy の中継を置くとき、X-Forwarded-For を信じてよい中継の IP（REMOTE_IP_VALVE_INTERNAL_PROXIES）を空のままにすると、Guacamole の中の Tomcat の既定で、プライベートの IP アドレスから来た X-Forwarded-For をすべて信じます。当社が社内の別の端末から、中継を通さずに X-Forwarded-For を毎回変えて間違ったパスワードを7回送ったところ、7回とも締め出されませんでした。中継の IP だけを書くと、5回目から 429 で締め出されました。社内のネットワークに入れる人なら、ヘッダーを1つ偽るだけで何度でもパスワードを試せてしまうので、社員に使わせる前に必ず中継の IP を書く手順にしています。

5つ目は、データの扱いです。接続先に保存したパスワードは、データベースに平文で入り、管理者は API でその値を読めました。バックアップのファイルにも平文で入ります。社員がそれぞれ自分のアカウントで入る使い方なら、接続先にパスワードを保存しない方が無難だと書いています。

6つ目は、2段階認証とバックアップです。TOTP は、間違った6桁では入れず、同じ6桁は2回使えません。スマートフォンをなくした人は、管理者が利用者の編集画面で2つの印を外せば、次のログインで登録からやり直しになりました。バックアップのあとに接続先を1件消し、利用者を1人足してから戻すと、消した接続先が戻り、足した利用者は消え、2段階認証の鍵まで戻って同じ認証アプリの6桁で入れました。復元を始めてから画面が返るまでは7秒でした。

一方で、Windows の PC への RDP、本物の IME での入力、本物の名前と証明書での HTTPS、接続している最中のメモリ、版を上げる作業、空のサーバーへの復元は、当社は確かめていません。本の中でもその都度「確かめていない」と書き、Windows につなぐなら導入の前に実際の Windows で試すよう勧めています。

## AI に読ませて、一緒に導入する

この本は、AI が読める電子書籍です（MCP 対応）。購入すると、あなた専用の URL が届きます。Claude Code を使っている方は、次の1行でこの本を AI に読める形で足せます。

```bash
claude mcp add --transport http guacamole-book <あなた専用の URL>
```

足したあとは、「この本の手順で Apache Guacamole を立てて、総当たり対策の中継の IP と、毎日のバックアップも設定して」のように頼めば、AI が本の該当する章を読み、説明しながら、Docker での起動から HTTPS の中継、総当たり対策の設定、毎日のバックアップの登録まで一緒に進めます。ブラウザでの操作や、誰にどの機械を許すかという決めごとは人が行い、パスワードや2段階認証の6桁は AI に貼らないように、とも書いています。ChatGPT や Claude のアプリにも足せて、本の中を探して読み、要約や解説をしてくれます。

## 日本語導入キット（Kurage App Store）との違い

本は、なぜそうするのか、どう確かめたのかを説明する解説です。これとは別に、当社は Kurage App Store で導入キットを出しています。キットは、全体像からトラブルまでの手順書8章、版を 1.6.0 に固定した docker compose の設定と .env の見本、データベースの初期化・健全性の確認・バックアップ・復元・録画の整理・管理 API・訳の数え方のスクリプト、社員向けの使い方・接続先の台帳・取り込み用 CSV の見本・Caddy と nginx の設定例のひな形、それに検証の記録と画面写真をまとめた一式です。本を読んで中身を分かったうえで、手を動かすときはキットのファイルをそのまま使う、という分け方です。

キットの中身は [ブラウザから社内のPC・サーバーに接続 — Apache Guacamole 日本語導入キット（SSH・RDP・VNC・2段階認証・録画）](https://kappstore.exbridge.jp/app.php?id=29d68e2c8bef5701#ref=vibeblog-guacamole) のページで見られます。当社が Guacamole を立てて確かめたときの記録は、[Apache Guacamole を自社に立てる（ブラウザだけで社内のPC・サーバーに SSH・RDP・VNC でつなぐまでに確かめたこと）](https://exbridge.jp/vibeblog/2026-12-03-apache-guacamole-nihongo-dounyu-kit.html) という記事に書いています。

## 本を読む・キットを見る

- 本の紹介ページと目次: [『Apache Guacamole 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/guacamole#ref=vibeblog-guacamole)
- 導入キットの中身: [Apache Guacamole 日本語導入キット（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=29d68e2c8bef5701#ref=vibeblog-guacamole)
- 当社が立てて確かめたときの記録: [Apache Guacamole を自社に立てる（ブラウザだけで社内のPC・サーバーに SSH・RDP・VNC でつなぐまでに確かめたこと）](https://exbridge.jp/vibeblog/2026-12-03-apache-guacamole-nihongo-dounyu-kit.html)
- 御社の要件に合わせる相談: [Apache Guacamole を日本語で導入・カスタマイズ（御社の要件に合わせて2日で）](https://exbridge.jp/vibeblog/2026-12-06-guacamole-nihongo-customize-2days.html)

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-guacamole)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

Apache Guacamole を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-guacamole)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
