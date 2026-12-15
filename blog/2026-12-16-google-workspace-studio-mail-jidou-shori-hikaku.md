---
title: "Google Workspace Studio（旧 Flows）のメール自動処理と、自社サーバーで回す AI駆動メールを比べる｜業務システムとのつなぎ方は MCP か Webhook か"
title_aixsns: "Google Workspace Studio（旧 Workspace Flows）のメール自動処理を、公式の案内で確かめて、当社の Kurage AI Mail と比べました。Studio は業務システムと Webhook・Apps Script・用意された連携でつなぎ、MCP ではつなぎません。送る前の確かめ方の違いも書きました。"
title_hatena: "Google Workspace Studio のメール自動処理と AI駆動メールを比べる｜MCP と Webhook"
title_blogger: "Google Workspace Studio Flows Gmail メール 自動処理 Gemini MCP Webhook Apps Script AI駆動メール 比較"
seo_title: "Google Workspace Studio のメール自動処理と AI駆動メールの比較"
head_keyword: "Workspace Studio メール"
description: "Google Workspace Studio（旧 Workspace Flows）のメール自動処理でできることを、Google の公式の案内に沿って整理し、自社のメールサーバーと Roundcube のまま AI と回す Kurage AI Mail と比べます。Studio が業務システムとつながる経路（用意された連携・Webhook・Apps Script のカスタムステップ）と MCP の違い、自動返信と人の確かめの扱い、どちらが合う会社かまで書きました。"
tags: [Google Workspace Studio, Workspace Flows, Gmail, メール 自動化, MCP, Webhook, AI駆動メール, Kurage AI Mail]
date: 2026-12-16
layout: default
permalink: /blog/2026-12-16-google-workspace-studio-mail-jidou-shori-hikaku.html
pickup: [AIシステム基盤・AI導入]
og_stat: "Workspace Studio メール"
og_stat_label: "メールの自動処理を、MCP の AI駆動メールと比べる"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

AI でメールの仕事を回すやり方を調べていたら、「Google Workspace Flows のメール自動処理が最強」という記事を見かけました。当社は、自社のメールサーバーのまま AI にメールの仕事を任せる Kurage AI Mail を作り、その考え方を電子書籍[『AI駆動メールの始め方』](https://www.exdirect.net/mind/kaimail#ref=vibeblog-workspace-studio)にまとめたばかりなので、気になって Google の公式の案内を読みました。この記事では、Workspace Studio のメール自動処理でできることと、業務システムとのつなぎ方を整理し、当社のやり方と比べます。Studio の中身は、2026年12月16日に Google の公式のページで確かめた範囲で書いています。

この記事の中身は、Kurage が1分あまりで話すショート動画にもしました。

[![Kurage の驚きのショート動画「Gmail自動処理は最強？」。光る封筒が舞う夜の机の背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/49e40fdf33b66125.jpg)](https://kurage.exbridge.jp/kuragev.php?id=49e40fdf33b66125#ref=vibeblog-workspace-studio)

## Workspace Flows は、いまは Workspace Studio

Workspace Flows は名前が変わり、いまは Google Workspace Studio として出ています。2025年12月に一般に使えるようになり、Google Workspace の Business と Enterprise の契約で使えます。

作り方は3通りあります。やりたいことを文で書いて Gemini に流れを組ませる、テンプレートから作る、きっかけと処理を自分で並べる、の3つです。メールの自動処理なら、きっかけは「メールが届いたとき」（差出人などで絞れます）か、決まった時刻です。そのあとの処理には、Gemini にメールを読ませて判断させる、要点をまとめる、項目を取り出して表やドキュメントに足す、返信の下書きを作る、添付を Drive に保存して Chat で知らせる、といったものがあります。

「質問が書いてあるメールにラベルを付けて、Chat で知らせて」のような判断を、決まった条件の組み合わせではなく Gemini が文を読んで決めるところが、これまでのメールの振り分けと違うところです。Gmail と Drive と Chat の中で仕事が回っている会社なら、たしかに手軽で強い仕組みです。

## メールを送る処理と、人の確かめ

送る側の処理も増えています。2026年9月の Google の告知で、既にあるやりとりに自動で返信する「Reply to email」の処理が加わりました。返信の下書きを作る処理は Gmail の下書きフォルダに入るだけで、送るのは人ですが、「Reply to email」は流れの中でそのまま送ります。

人の確かめをどう挟むかは、管理者の設定で決めます。告知には、管理者が処理ごとに止められること、組織の外とデータを共有するおそれがある処理では利用者の承認を求められることが書かれています。メールが届いたときのきっかけは、既定では流れが送ったメールを拾わないようになっていて、流れどうしが返信し合って止まらなくなるのを防いでいます。

## 業務システムとのつなぎ方は、MCP ではない

当社のように、メールの仕事が受注・出荷・見積といった業務システムとつながっている会社では、ここがいちばん気になるところです。Studio から業務システムを動かせるか、MCP でつなげるのか、という点です。

2026年9月の告知と開発者向けの案内を読んだかぎり、Studio が外のシステムとつながる経路は次の3つです。1つ目は用意された連携（ベータ）で、Asana・Confluence・HubSpot・Jira・Mailchimp・QuickBooks・Salesforce・Slack の8つが挙がっています。2つ目は Webhook で、流れの中から外の URL に HTTP のリクエストを送れます。外のシステムからの呼び出しをきっかけにすることもできます。3つ目はカスタムのきっかけと処理で、Apps Script か HTTP のアドオンで自分で作ります。どれも初めは止まっていて、管理者が Workspace Studio の設定で有効にします。

MCP（Model Context Protocol）の言葉は、これらの公式の案内には出てきません。MCP は、AI が業務システムを使うための決まった口のことです。Studio は Gemini が流れの中で判断しますが、外のシステムを動かすのは、Webhook や Apps Script で人が作った処理です。自社の受注システムを動かしたければ、受注システムに HTTP の受け口を作り、Studio の側にそれを呼ぶ処理を作ることになります。

逆向きのつなぎ方はあります。Claude などの AI から Gmail や Drive を操作する、Google Workspace 用の MCP サーバーがオープンソースで出ています。この場合、メールを読んで判断するのは Studio ではなく、MCP でつないだ AI の側です。「Studio から MCP で」ではなく「MCP の AI から Gmail を」という形になります。

## 当社のやり方：メールも業務システムも、同じ AI が MCP で触る

当社の Kurage AI Mail は、自社のメールサーバー（IMAP）と Roundcube のままで使う一式です。届いたメールを「要対応・相手待ち・完了」の看板に並べ、Claude などの AI が MCP の窓口（kaimail_mcp.py）から、受信箱を読む、返信の下書きを作る、看板の列を変える、フォルダへ振り分ける、を行います。

違いが大きいのは、業務システムとのつながり方です。当社では、受注のシステム（Kurage Vibe-Cart）、見積から出荷までの案件のシステム（Kurage Order Desk）、価格表のシステム（Kurage Price Book）も、それぞれ MCP の窓口を持っています。AI は同じ会話の中で、メールを読み、受注を確かめ、案件に記録を足し、返信の下書きを作ります。業務システムの側で「AI にできる操作」と「できない操作」を決めてあるので、受け口の作り込みは要りません。

たとえば、工具と機械のネット通販 X-Direct の出荷の連絡は、仕入先から送り状番号が届いたら「出荷の連絡をして」と頼むだけです。AI は手順書を引き、受注を確かめ、カード払いなら売上を確定し、出荷のお知らせの下書きを作り、受注と案件に送り状番号を記録します。1行ずつ記録を残しながら進め、お客様へのメールは人が全文を読んで「送って」と言ってから送ります。

送る前の確かめは、設定ではなく作りで決めています。AI が送ろうとすると、まず下書きの全文と「確認の合言葉」が返り、人が読んだあと、同じ内容に合言葉を付けたときだけ送られます。1字でも変わると送られません。手順書の作り方と合言葉のしくみは、[AIにメールを送らせるときの誤送信対策](https://exbridge.jp/vibeblog/2026-12-15-ai-mail-gosoushin-boushi-kurage-ai-mail.html#ref=vibeblog-workspace-studio) に書きました。

## どちらが合うか

Google Workspace を契約していて、メールの仕事が Gmail・Drive・Chat の中で終わる会社なら、Workspace Studio が手軽です。仕分け・要約・下書きのような「読んで整える」処理は、文で頼めば Gemini が流れを組んでくれます。用意された8つの連携先を使っている会社なら、つなぎ込みもすぐです。

Kurage AI Mail が合うのは、メールを自社のサーバーやレンタルサーバーに置いている会社、自社の受注や販売管理など用意された連携先に無い業務システムとメールをつなぎたい会社、送る前には必ず人が全文を読む決まりにしたい会社です。メールは届いたサーバーから動かさず、業務システムには MCP の窓口を1つずつ足していきます。

同じ「AI でメールを回す」でも、Studio は Google の中で流れを組む形、当社のやり方は AI が手順書を持ってメールと業務システムを行き来する形です。どちらが最強というより、メールと業務システムがどこにあるかで選ぶものだと思います。

## キットと本

- [電子書籍『AI駆動メールの始め方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/kaimail#ref=vibeblog-workspace-studio)：メールで来た仕事を、手順書どおりに AI と進める考え方と入れ方をまとめた本です。
- [Kurage AI Mail（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=aab2d76b795ae2f3#ref=vibeblog-workspace-studio)：自社のメールサーバーと Roundcube に入れる一式です。
- [Kurage AI Mail のデモ](https://proto.exbridge.jp/kaimail/#ref=vibeblog-workspace-studio)：架空の会社の受信箱で、看板を動かせます。
- [AI駆動メールとは](https://exbridge.jp/vibeblog/2026-12-08-ai-kudo-mail-kurage-ai-mail.html#ref=vibeblog-workspace-studio)：メール・タスク管理・AI をひとつにする考え方の記事です。

## 参考にした Google の案内

Workspace Studio の中身は、次の Google の公式の案内で確かめました（2026年12月16日に確認）。Google Workspace Studio の製品ページとヘルプの「きっかけと処理の一覧」、Google Workspace Updates の2026年9月2日の告知（Drive・Gmail・Chat の処理の追加）と9月17日の告知（カスタムのきっかけと処理・外部連携・Webhook）、開発者向けの「Extend Google Workspace Studio」です。
