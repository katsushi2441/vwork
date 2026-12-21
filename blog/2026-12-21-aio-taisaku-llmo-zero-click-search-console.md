---
title: "AIO 対策・LLMO を自社6サイトでやってみた｜ゼロクリック検索を Search Console で測り、1件1ページの作りを直し、Bing にも出す"
title_aixsns: "Google の検索が AI による概要や AI モードの答えで終わり、サイトがクリックされない「ゼロクリック」への備えを、自社の6サイトでやった記録を書きました。Search Console の API に scope=GENERATIVE_AI を付けて AI の機能だけの表示とクリックを毎日取る方法、1件1ページのページの作りを全件まとめて AI に引用されやすい形に直したこと、Google に頼りきらないよう Bing にもサイトマップを出し直したことを、実際の数字とコードで書いています。"
title_hatena: "AIO 対策・LLMO を自社6サイトで（Search Console の scope=GENERATIVE_AI でゼロクリックを測る・1件1ページの要約と構造化データ・Bing の索引）"
title_blogger: "AIO 対策 LLMO ゼロクリック検索 AI による概要 AI モード Search Console API scope GENERATIVE_AI 構造化データ Dataset FAQPage llms.txt Bing Webmaster ChatGPT 検索"
seo_title: "AIO 対策・LLMO を自社6サイトで｜ゼロクリック検索を測って直す"
head_keyword: "AIO 対策"
description: "Google のゼロクリック検索（AI による概要・AI モードで検索が終わり、サイトがクリックされない）への備えを、自社6サイトでやった記録です。Search Console の API の scope=GENERATIVE_AI で AI の機能だけの表示・クリックを毎日取って週ごとに見張る方法、1件1ページの7区画のテンプレートに要約・出典・更新日・構造化データを入れて全件まとめて直したこと、Bing Webmaster にサイトマップを出し直したことを、実際の数字とコードで書きました。"
tags: [AIO 対策, LLMO, ゼロクリック, AI による概要, AI モード, Search Console, 構造化データ, Bing, SEO, Kurage]
date: 2026-12-21
layout: default
permalink: /blog/2026-12-21-aio-taisaku-llmo-zero-click-search-console.html
pickup: [業務システムの事例]
og_stat: "AIO 対策"
og_stat_label: "ゼロクリック検索を測って、ページの作りを全件まとめて直す"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

Google で調べものをすると、いちばん上に「AI による概要」が出て、そこを読んだだけで済んでしまうことが増えました。AI モードで聞けば、なおさらサイトを開かずに終わります。検索はされているのにクリックされない、いわゆる「ゼロクリック」の話が最近よくニュースになっています。調べる言葉としても、2026年12月21日に Google 広告のキーワードプランナーで月平均の検索数を測ると、「AIO 対策」が 5,400 回、「LLMO」が 9,900 回、「LLMO 対策」が 2,900 回、「ゼロクリック」が 720 回検索されていて、気にしている会社は多いようです。

当社も、自社のサイトへの来訪のかなりの部分を Google の検索に頼っています。そこで今日、やることを3つに絞って手を動かしました。まず、ゼロクリックが自社のサイトで本当に起きているのかを数字で見られるようにすること。次に、AI の答えに引用されやすいページの作りに直すこと。最後に、Google だけに頼らないように、Bing にもきちんと出すことです。この記事は、その3つを、実際の数字とコードに沿って書いたものです。

AI の機能に出たページがむしろ開かれていたことと、3つの備えを、Kurage が1分半ほどで話すショート動画でもご覧いただけます。

[![Kurage の驚きのショート動画「AIに出ると開かれた」。明るい事務所でスマホの検索の答えを読む人の背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/b02afc5043720d7e.jpg)](https://kurage.exbridge.jp/kuragev.php?id=b02afc5043720d7e#ref=vibeblog-aio)

## まず測る：Search Console の API で「AI の機能」だけを取る

ゼロクリックの話でいちばん困るのは、自社のサイトでどれくらい起きているのかが分からないことです。AI による概要にサイトが出たのか、出てもクリックされなかったのか、ふつうの検索の数字を眺めているだけでは見分けられません。

調べてみると、Search Console の API（searchAnalytics）には `scope` という条件があり、`GENERATIVE_AI` を付けると、AI による概要や AI モードなど生成 AI の機能でサイトが出た回数とクリックだけを返してくれます。API で試したところ、数字は 2026年5月18日の分から取れました。当社の BI のシステム（[Kurage BI Base](https://kappstore.exbridge.jp/app.php?id=c96057eb101e86e2#ref=vibeblog-aio)）に毎日取り込んでいるコードは、ふつうの検索・画像検索と並べて、この条件を1つ足しただけのものです。

```python
for t, name, extra in (("web", "検索", {}), ("image", "画像検索", {}), ("web", "AI の機能", {"scope": "GENERATIVE_AI"})):
    f = max(day_from, GSC_AI_FROM) if extra else day_from      # AI の機能は 2026-05-18 から
    body = {"startDate": f, "endDate": day_to, "type": t, "dimensions": ["date"], "dataState": "all",
            "rowLimit": 25000, **extra}
    # POST https://searchconsole.googleapis.com/webmasters/v3/sites/<サイト>/searchAnalytics/query
```

試して分かった制限もあります。順位（position）は返ってきません。検索語句（query）や検索での見え方（searchAppearance）で分けようとすると 400 が返り、「どの言葉で AI による概要に出たか」までは分かりません。`type` も `web` だけで、画像やニュースを指定すると 400 でした。それらしい名前の `type=aiOverview` なども試しましたが、これも 400 です。分かるのは「サイトごと・日ごとに、AI の機能で何回出て、何回クリックされたか」までですが、ゼロクリックを見張るにはそれで足ります。

自社の6サイト（exbridge.jp、kurage.exbridge.jp、X-Direct の exdirect.net、kappstore、xb4g.com、proto.exbridge.jp）を毎日取り込み、週ごとに、ふつうの検索と AI の機能の表示・クリック・クリック率を並べる集計を作りました。社内では「ゼロクリックの見張り」と呼んでいます。12月14日〜20日の週の主なサイトはこうなりました（日付は Search Console の区切りの米国太平洋時間です）。

- kurage.exbridge.jp：検索の表示 201,200 回・クリック率 1.76%。そのうち AI の機能の表示 9,299 回・クリック率 4.8%
- exbridge.jp：検索の表示 18,187 回・クリック率 2.94%。AI の機能の表示 1,228 回・クリック率 4.0%
- X-Direct（exdirect.net）：検索の表示 15,906 回・クリック率 3.27%。AI の機能の表示 3,188 回・クリック率 3.5%

AI の機能の数字は、ふつうの検索の数字の内数です。足し合わせてはいけません。

見て意外だったのは、この週の表示の多い3サイトとも、AI の機能に出たときのクリック率が、ふつうの検索全体より高かったことです。AI による概要に出ると読まれて終わる、とよく言われますが、当社のサイトに限っていえば、出典として載ったときは、むしろ開いてもらえていました。そして、AI の機能に出る回数そのものが増えていました。kurage.exbridge.jp では、10月初めの週は約 1,100 回だったのが、12月14日の週は 9,299 回でした。

一方で、気になる数字もあります。kurage.exbridge.jp の検索全体のクリック率は、12月7日の週の 2.4% から、14日の週は 1.76% に下がりました。表示は 169,912 回から 201,200 回に増えたのに、クリックは 4,083 回から 3,535 回に減っています。これがゼロクリックのせいなのか、新しく表示されるようになった言葉の順位が低いだけなのかは、いまの数字ではまだ判断できません。上で書いたとおり、AI の機能の数字は検索語句で分けられないからです。見張りを始めたばかりなので、何週か続けて見ていきます。

## AI に引用されるページにする：1件1ページの作りを全件まとめて直す

当社には、データから1件1ページを作っている区画がいくつもあります。悪用が確認された脆弱性の [/vuln/](https://exbridge.jp/vuln/#ref=vibeblog-aio)、化学物質の [/busshitsu/](https://kappstore.exbridge.jp/busshitsu/#ref=vibeblog-aio)、X-Direct の品名ごとの [/hinmei/](https://www.exdirect.net/hinmei/#ref=vibeblog-aio)、AI エージェントの話題を集めた [/agent/](https://exbridge.jp/agent/#ref=vibeblog-aio)、それに kurage.exbridge.jp の障害者グループホーム・介護施設・ハザードマップの区画です。今日はこの7区画のテンプレートだけを直しました。

AI が答えを作るときに引用しやすいのは、何について、いつの、どこから取った数字なのかが、ページの冒頭ですぐ分かるページだと考えました。そこで、どの区画も次の3つをそろえています。

- 見出し（h1）のすぐ下に、そのページのデータから自動で組み立てる1〜2文の要約。数字・出どころ・更新日を入れる
- その下に、出典・最終更新日・件数を1行で
- 構造化データに Dataset を入れ、dateModified（更新日）・isBasedOn（元のデータ）・citation（出典）を書く

たとえば脆弱性のページ [CVE-2025-55182](https://exbridge.jp/vuln/cve/CVE-2025-55182.html#ref=vibeblog-aio) の冒頭は、12月21日に見たときはこう出ていました。

> CVE-2025-55182 は Meta React Server Components のリモートでコードを実行される脆弱性です。米国 CISA が2025年12月5日に「実際の攻撃で悪用が確認された脆弱性（KEV）」に登録しました。深刻度は CVSS 10.0（緊急・報告元の評価）。ランサムウェアでの利用も確認されています。米国の連邦政府機関に求められている対応の期限は2025年12月12日です。
> 出典: CISA KEV（版 2026.12.18）・NVD ／最終更新日: 2026年12月21日 ／KEV 全1,861件

この文は人が1件ずつ書いたものではありません。テンプレートが、そのページのデータ（CVE 番号・製品・登録日・深刻度・期限）から組み立てています。脆弱性のページも化学物質のページも、何千ページあっても、テンプレートを1か所直しただけで全部が同じ形になります。1件ずつ手で書き足すやり方は、件数が多いと続きませんし、データが毎日入れ替わる区画では、書いた文がすぐ古くなります。直すのは作りのほうにしました。

直している途中で、構造化データの間違いも見つかりました。FAQPage（よくある質問）の構造化データが、本文に質問と答えが書かれていないページにまで入っていたのです。Google の決まりでは、FAQPage は、ページに見えている質問と答えにだけ付けることになっています。本文に無い質問を構造化データにだけ書くのは決まり違反なので、本文に質問があるページにだけ出すように直しました。

あわせて、AI のクローラーを止めていないかも12月21日に確かめました。GPTBot・OAI-SearchBot（ChatGPT の検索）・ClaudeBot・PerplexityBot・Google-Extended は、どのサイトの robots.txt でも止めていませんでした。AI にサイトの中身を案内する llms.txt も、exbridge.jp、kurage.exbridge.jp、X-Direct（exdirect.net）、kappstore の4サイトとも置いてありました。

## Google に頼る割合を減らす：Bing にもきちんと出す

ゼロクリックが進むほど、Google の検索だけに頼るのは危うくなります。そこで目を向けたのが Bing です。ChatGPT の検索は Bing の索引を使っているので、Bing にきちんと載っていることは、そのまま ChatGPT の答えに出る前提にもなります。

今日やったのは、Bing Webmaster Tools への proto.exbridge.jp の登録と、サイトマップの送信です。それから、exbridge.jp の /solution/ のサイトマップが Bing で「Failed（取得できない）」のままになっていたので、送り直しました。

Bing Webmaster の API で数字を取ってみると、Bing から来ている人は思っていたより多くいました。10月8日〜12月20日の74日間のクリックは、こうです。

- exbridge.jp：Bing 16,771 回。同じ期間の Google の検索は 4,109 回
- kurage.exbridge.jp：Bing 12,178 回。同じ期間の Google の検索は 26,930 回

exbridge.jp では、Bing からのクリックが Google の約4倍ありました。X-Direct（exdirect.net）でも、12月14日の週に Bing の検索から来た人は 349 人いて、Google から来た人（検索のほか、商品の無料掲載の印が付いたクリックを含めて 737 人）の半分ほどになります。Google の数字だけを見て一喜一憂していると、この人たちを見落とします。

## やってみて分かったこと

3つをやってみて、ゼロクリックの備えは、特別な技というより、測ることと、ページの作りを地道に整えることなのだと感じました。

測れるようになったことで、「AI による概要に出るとクリックされない」という話を、自社については「出る回数は増えていて、出たときのクリック率はむしろ高い。ただし検索全体のクリック率が下がった週があり、原因はまだ分からない」と、数字で言えるようになりました。ページの作りは、1件ずつ手で直すのではなく、データから文を組み立てるテンプレートを直したので、これから増えるページにも同じ形が付きます。そして Bing は、すでに無視できない入り口になっていました。

この先は、ゼロクリックの見張りを毎週見て、検索全体のクリック率の動きと、AI の機能に出る回数の動きを並べていきます。何か分かったら、またここに書きます。

## システムと本

- [Kurage BI Base](https://kappstore.exbridge.jp/app.php?id=c96057eb101e86e2#ref=vibeblog-aio)：今回の「ゼロクリックの見張り」を載せている、AI が集計を作って人が確かめる BI のシステムです。MCP に対応していて、Claude などの AI から集計を頼めます
- [Kurage 悪用された脆弱性トラッカー](https://exbridge.jp/vuln/#ref=vibeblog-aio)：今回、冒頭の要約と構造化データを入れた1件1ページの区画の一つです。米国 CISA の KEV カタログを、CVE・製品・メーカーごとに日本語で引けます
- [AI業務システムを、エンジニアと2日でつくる](https://kappstore.exbridge.jp/ai-2days#ref=vibeblog-aio)：自社のデータから1件1ページのページや集計の仕組みを作る、当社の2日間の開発です
