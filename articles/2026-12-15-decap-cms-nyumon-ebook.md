---
title: "Decap CMS 入門｜GitHub Pages のサイトに日本語の管理画面を付け、担当者が自分でお知らせを更新する本"
emoji: "📘"
type: "tech"
topics: ["decapcms", "電子書籍", "oss", "cms", "mcp"]
description: "オープンソースの Decap CMS で、静的なホームページに日本語の管理画面を付け、GitHub ログインの中継を PHP 1枚で置くまでを解説した電子書籍『Decap CMS 入門』の紹介です。当社の xb4g.com で踏んだログインの不具合2つと直し方、確かめていないことの線引きまで書いています。"
seo_title: "Decap CMS 入門｜日本語の管理画面とPHP 1枚の中継"
head_keyword: "decap cms 入門"
og_stat: "Decap CMS 入門"
og_stat_label: "PHP 1枚でGitHubログイン"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。『Decap CMS 入門 GitHub Pages のサイトを管理画面から更新する（導入・日本語・WordPress から移る）』を、当社の電子書籍の販売サイト X-Direct Kurage Mind で出版しました。会社のホームページはお知らせや実績を時々足すくらいなのに、WordPress の本体やプラグインの更新と保守の契約が続き、お知らせを1件足すたびに制作会社へ頼んでいる、という会社の総務・広報の担当の方や、お客様のサイトを納めている制作会社の方に向けて書いた本です。

[![『Decap CMS 入門』の表紙](https://www.exdirect.net/mind/pub/decap-cms/cover.jpg)](https://www.exdirect.net/mind/decap-cms#ref=vibeblog-decap-cms)

## Decap CMS とは

Decap CMS は、記事を GitHub のリポジトリの中の Markdown のファイルとして持ち、それをブラウザの編集画面から書けるようにするオープンソースです。ライセンスは MIT で、GitHub で19,000を超えるスターが付いています。サイトの本体は静的な HTML のままなので、データベースも動くプログラムも無く、WordPress のような本体の更新作業がそもそもありません。

管理画面の日本語の表示は Decap CMS に公式に入っていて、設定ファイルに `locale: 'ja'` と1行書くだけで日本語になります。本に書いたことは、当社が2026年8月27日に Decap CMS 3系と decap-server で動かして確かめた記録と、同じ日に自社のサイト xb4g.com で使った記録、2026年12月6日に見本のサイトを立てて画面を撮った記録をもとにしています。

## この本で書いたこと

第1章で、サイトが「静的な HTML」「リポジトリの Markdown」「Decap CMS の管理画面」「GitHub のログイン」の4つの部品でできていることと、向くサイト・向かないサイトを説明しています。第2章でサイトと中継の置き場所を決め、第3章で GitHub Pages にサイトを作ってから、管理画面にログインしてお知らせを1件公開するところまで進めます。第4章は中継の PHP が中で何をしているか、第5章は日本語の管理画面の使い方、第6章は施工実績のようなコレクションの追加・トップページへの新着の表示・下書きを確かめてから公開する運用・WordPress からの移行です。そのあと運用、うまくいかないときの逆引き、当社のサイトでの例、AI に頼む方法と続きます。

本の中で実際に確かめたことのうち、読む前に知っておいてほしいものをいくつか挙げます。

- いちばんの難所は、GitHub でログインするための OAuth の中継です。GitHub から渡される一時的な合図を鍵に取り替えるには Client Secret が要り、誰でも中身を読める GitHub Pages には置けません。本では、その中継を共有レンタルサーバーに置ける約100行の PHP 1枚で済ませる形を説明しています。
- 導入で多くの人が止まる落とし穴を3つ書きました。`base_url` にはオリジンまでを書き、`decap-oauth.php` から先は `auth_endpoint` に書くこと（パスまで書くとログインの窓が 404 になります）。OAuth App の callback URL は `?action=callback` まで完全に合わせること（1文字違うと `redirect_uri_mismatch` になります）。Client Secret は中継のサーバーの設定ファイルにだけ置くことです。
- 当社が xb4g.com で踏んだ1つ目の不具合は、Decap CMS が認証の URL の後ろに `?provider=github&…` を継ぎ足して呼ぶため、古い中継が「usage: ?action=auth」と出して止まるものでした。`$action = explode('?', $action)[0];` の1行で、継ぎ足された分を捨てて直しました。
- 2つ目は、ブラウザが小さな窓と元の画面のつながり（`window.opener`）を切り、ログインが「認証処理中です…」のまま固まるものでした。BroadcastChannel という別の道で結果を0.5秒ごとに送り直す形にして直しています。ただし BroadcastChannel は同じオリジンの間でしか届かないので、管理画面を GitHub Pages に、中継を別のドメインに置いた構成でこの道が働くかは確かめていない、と本に書いています。
- xb4g.com は、41件のサイトとプロダクトを載せたリンク集で、構築からデータを入れて公開するまで、AI と一緒に約1時間強でした。中身が「ただのファイルと Git」なので、41件分のデータは AI がスクリプトでまとめて作り、日々の更新は人が管理画面で行う、という分け方ができます。
- できないことも先に書いています。お問い合わせのフォーム、会員の機能、ネットショップ、予約投稿、コメントはこの構成に入っていません。WordPress から記事を自動で移す仕組みも無く、記事を書き出して Markdown に変える作業を AI に頼む文面を用意している形です。

管理画面の日本語の表示と編集の流れを確かめたのは、GitHub を通さずに手元のファイルを読み書きする `npx decap-server` の方法で、GitHub Pages に置いた構成でログインから公開までを通した記録は無い、ということも本文にそのまま書いています。確かめていないことは「確かめていない」と書くようにしました。

## AI に読ませて、一緒に導入する

この本は、AI が読める電子書籍です（MCP 対応）。購入すると、あなた専用の URL が届きます。Claude Code を使っている方は、次の1行でこの本を足せます。

```bash
claude mcp add --transport http decap-cms-book <あなた専用の URL>
```

足したあとは、たとえば「この本の手順で Decap CMS を入れて、お知らせを1件公開するところまで進めて」と頼めば、AI が本の該当する章を読み、説明しながら手順を進めます。本の中の設定ファイルと頼む文は、AI がそのまま使える形で載せています。ただし、GitHub の OAuth App を作る画面の操作は、あなたの GitHub のアカウントで行う必要があります。また、AI が「できました」と言っても、お知らせを1件公開して、リポジトリにコミットが残り、サイトに出るところまでは、ご自身の目でも確かめてください。

ChatGPT や Claude のアプリにも足せます。その場合は、本の中を探して読み、要約や解説をしてくれます。

## 日本語導入キット（Kurage App Store）との違い

当社では、この本とは別に、Kurage App Store で導入キットも出しています。本は、なぜそうするのか、どう確かめたのかを説明する解説です。キットは、すぐに使える形にまとめた一式で、次のものが入っています。

- 実測をもとにした構築手順書と、落とし穴・逆引き表
- GitHub の OAuth の中継 `decap-oauth.php`（state の検証と、許可するオリジンの制限つき）
- 日本語の設定とお知らせのコレクションを定義済みの `admin/config.yml` を含むサイトの雛形
- AI に構築を任せる指示書 `AI-START-HERE.md`（お知らせ1件の公開とサイトへの反映を確かめるまでを完了の条件にしています）
- コレクションの追加、トップページへの記事の表示、下書きの確認の運用、WordPress からの記事の移行を AI に頼む文面5本

本には設定ファイルの中身を全文載せていますが、中継の PHP は働きと要所の説明だけで、全文は載せていません。本だけで進める場合は、中継の部分を自分で用意することになります。キットのページはこちらです。

[Decap CMS 日本語導入キット（GitHub Pages＋PHP中継編）](https://kappstore.exbridge.jp/app.php?id=a3b60acb11b65f47#ref=vibeblog-decap-cms)

キットを出したときの記事と、xb4g.com を作った記録も、あわせて読んでいただけます。

- [WordPressの保守から卒業する4つの方法——Decap CMS日本語導入キットを出しました](https://exbridge.jp/vibeblog/2026-08-27-decap-kit.html)
- [Decap CMSで自社サイトを1時間で公開した実例——xb4g.comの構築記録](https://exbridge.jp/vibeblog/2026-08-27-decap-xb4g-case.html)
- [Decap CMSを日本語で導入・カスタマイズ｜担当者が自分で更新できるサイトを2日で](https://exbridge.jp/vibeblog/2026-12-06-decap-nihongo-customize-2days.html)

## 本を読む・キットを見る

- 本の紹介と目次は、X-Direct Kurage Mind の[『Decap CMS 入門』のページ](https://www.exdirect.net/mind/decap-cms#ref=vibeblog-decap-cms)にあります。
- すぐ使える一式は、Kurage App Store の[Decap CMS 日本語導入キット（GitHub Pages＋PHP中継編）](https://kappstore.exbridge.jp/app.php?id=a3b60acb11b65f47#ref=vibeblog-decap-cms)です。
- キットを出したときの紹介は、[WordPressの保守から卒業する4つの方法——Decap CMS日本語導入キットを出しました](https://exbridge.jp/vibeblog/2026-08-27-decap-kit.html)に書きました。

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-decap-cms)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

Decap CMS を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-decap-cms)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
