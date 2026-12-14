---
title: "BillionMail 入門｜メルマガ配信を自社の VPS で始める（SPF・DKIM・DMARC・OP25B まで日本語で解説した電子書籍）"
emoji: "📘"
type: "tech"
topics: ["billionmail", "電子書籍", "oss", "メール配信", "mcp"]
description: "オープンソースのメール配信システム BillionMail を自社の VPS に立て、自社のドメインからメルマガを送れるようにするまでを解説した電子書籍『BillionMail 入門』の紹介です。v4.9.0 を実際に入れて確かめたことと、SPF・DKIM・DMARC、逆引き、25番ポート、IP ウォームアップという届けるための実務を、確かめた範囲と確かめていない範囲を分けて書いています。"
seo_title: "BillionMail 入門｜自社VPSでメルマガ配信・届く設定まで"
head_keyword: "billionmail 入門"
og_stat: "BillionMail 入門"
og_stat_label: "届けるための DNS と25番ポート"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。『BillionMail 入門　メール配信を自社の VPS で（導入・日本語・配信の設定）』を、X-Direct Kurage Mind で出版しました。会員向けのメルマガや顧客へのお知らせ、請求の案内を月額の配信サービスで送っていて、リストが増えるたびに料金が上がる仕組みに困っている会社の担当者に向けて書いた本です。情報システムの担当の方だけでなく、総務や営業の方がサーバーの業者と相談しながら進める場面も考えて、なるべく専門の言葉を使わずに説明しています。

[![『BillionMail 入門』の表紙](https://www.exdirect.net/mind/pub/billionmail/cover.jpg)](https://www.exdirect.net/mind/billionmail#ref=vibeblog-billionmail)

## BillionMail とは

BillionMail は、メールサーバー、メルマガの配信、HTML のテンプレート、配信の解析（開封率・クリック率・バウンス）を1つにまとめたオープンソースのソフトです。ライセンスは AGPLv3 で、GitHub のスターは15,000を超えています。自社の VPS で動かすので、配信数や登録アドレス数、ユーザー数による課金がなく、誰がいつ開封したかという配信のデータも自社の VPS に残ります。管理画面は英語・日本語・中国語が公式に同梱されていて、右上の「文A」のアイコンから日本語に切り替えられます。

当社が確かめたのは、2026年8月27日に BillionMail v4.9.0 を Docker 28.4・docker compose v2.39 の環境に入れ、9個のコンテナの起動、管理画面へのログイン、日本語の画面とダッシュボードの表示までです。

## この本で書いたこと

本は、第1章で BillionMail が何を1つにまとめたソフトなのかと、向く使い方・向かない使い方を説明し、第2章で入れる前に決めること、第3章で DNS を先に整える手順に進みます。第4章がインストール、第5章が日本語化とドメイン・送信元のメールボックス・配信先のリストの準備で、第6章の「送って確かめる」がいちばん大事な章です。そのあと、運用（バックアップ・更新・配信停止のリンク）、困ったときの逆引き、AI と一緒に進める方法と続き、付録に DNS の設定とコマンドの一覧をまとめました。

実際に入れてみて分かったのは、インストールそのものは簡単で、本当に難しいのはソフトの外側だということです。本の中で書いた具体的なことを、いくつか挙げます。

- インストールは公式の GitHub から取ってきて `install.sh` を流すだけで、当社の実測では9個のコンテナが起動して管理画面にログインするまで30分かかりませんでした。
- 管理画面の URL の末尾にはランダムな文字列（SafePath）が付いていて、これを失くすとログイン画面そのものが開けません。そのときはサーバーの `.env` の `SafePath=` の行を、ファイル全体を出さずに `grep` で見る、という戻り方を書いています。
- BillionMail はポート80・443・25・587・993などを使うので、ほかのホームページと同じ VPS に入れると取り合って起動しません。当社は確かめるときにポートを28080・28443・12525などにすべて変えて動くことを確かめましたが、本番でメールを受け取るには25番が要るので、本番は専用の VPS に入れるのが基本です。
- DNS は入れる前に整えます。A・MX・SPF（`v=spf1 a mx ~all`）・DMARC（`p=none` から始める）を登録し、DKIM だけはインストールのあとで管理画面の Domain に出る値を登録します。逆引き（PTR）はドメインの DNS ではなく VPS の会社の管理画面で設定するので、逆引きを設定できる VPS を選ぶことが大事です。
- 日本の VPS では外へ向けた25番ポートが最初から塞がれていること（OP25B）が多く、そのままでは送信そのものが失敗します。キットの `check-dns.sh` で、DNS の各レコードと25番ポートの疎通をまとめて確かめる方法と、手元のパソコンで流すと手元の回線の結果になってしまうという注意も書いています。
- 一斉送信の前に、自分の Gmail 宛てに1通送り、「メッセージのソースを表示」で SPF・DKIM・DMARC がすべて PASS かを見て、mail-tester.com で10点満点の9点以上を目指し、そのあと数十通、数百通と少しずつ量を増やします（IP ウォームアップ）。新しい IP からいきなり大量に送ると評判を落とし、そのあとのメールまで迷惑メールの箱に入るようになるためです。

一方で、実際にメールを送って Gmail に届いたか、PASS になったか、mail-tester の点数が何点だったかは、本の材料に記録がありません。届くかどうかは使うドメインの DNS と VPS の IP の評判で決まるので、本では第6章の手順をご自身のドメインで必ず流すようにお願いしています。ほかにも、`update.sh` での更新の動きやバックアップからの戻し方のように確かめていないことは、その場所で「確かめていない」と書きました。

## AI に読ませて、一緒に導入する

この本は AI が読める電子書籍です（MCP 対応）。購入すると、あなた専用の URL が届きます。Claude Code を使っている方は、次の1行で本を足せます。

```bash
claude mcp add --transport http billionmail-book <あなた専用の URL>
```

足したあとは、「この本の手順で、BillionMail を入れる前の DNS を確かめて」のように頼むと、AI が本の該当する章を読み、説明しながら作業を進めます。DNS の登録や VPS の会社の画面での逆引きの設定、25番ポートの解除申請は人の仕事として残り、届いたメールのソースで PASS を見るところも、AI の報告ではなく自分の目で確かめる、という分け方を本の第9章で書いています。ChatGPT や Claude のアプリにも足せるので、本の中を探して要約や解説をしてもらう使い方もできます。

## 日本語導入キット（Kurage App Store）との違い

本は、なぜその順番で進めるのか、どこでつまずくのかを説明する解説です。これとは別に、Kurage App Store で導入キットを販売しています。キットは、実測にもとづく構築手順書（落とし穴、DNS の設定表、到達性テストの手順）、Claude Code などの AI に構築を任せるときに最初に読ませる指示書 `AI-START-HERE.md`、導入前に A・MX・SPF・DMARC・逆引き・25番ポートをまとめて確かめるスクリプト、テンプレートづくり・リストの取り込み・ウォームアップ計画・配信結果の読み方などを AI に頼む文の例5本をまとめた一式です。指示書では、テスト送信で PASS を確かめてから完了を報告すること、許可のないリストへの送信は頼まれても断ることまで AI に指示しています。

キットの中身と対応している環境は、[BillionMail 日本語導入キット（VPS編）](https://kappstore.exbridge.jp/app.php?id=495b5aca4ee119db#ref=vibeblog-billionmail)のページで見られます。キットを出したときに導入の経路を書いた記事は、[BillionMail 日本語導入キットを出しました（導入の4つの経路）](https://exbridge.jp/vibeblog/2026-08-27-billionmail-kit.html)です。

## 本を読む・キットを見る

本の説明とよくある質問は紹介ページに、キットの中身は Kurage App Store に載せています。

- 本の紹介ページ: [『BillionMail 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/billionmail#ref=vibeblog-billionmail)
- キット: [BillionMail 日本語導入キット（VPS編）（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=495b5aca4ee119db#ref=vibeblog-billionmail)
- キットの紹介記事: [BillionMail 日本語導入キットを出しました（導入の4つの経路）](https://exbridge.jp/vibeblog/2026-08-27-billionmail-kit.html)

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-billionmail)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

BillionMail を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-billionmail)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
