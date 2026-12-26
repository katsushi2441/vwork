---
title: "Copilot Studio と Copilot エージェントで、業務はどこまで自動化できるか｜クレジットの料金と、社内のデータに届くかどうか"
title_aixsns: "Copilot Studio と Copilot のエージェントで業務を自動化したいとき、先に確かめておきたいのは2つです。1つは料金で、社外向けや使用量の多い使い方はクレジットで課金され、社内データを踏まえた1回の回答が12クレジット、という公式の例があります。もう1つは、自動化したい業務のデータに届くかどうかです。Microsoft 365 の外にある基幹システムや Excel の台帳には、MCP の窓口を作るところから始まります"
title_hatena: "Copilot Studio で業務を自動化する前に。クレジットの料金と、データに届くかどうか"
title_blogger: "Copilot Studio Copilot エージェント Agent 365 Copilot Cowork 料金 クレジット MCP 業務自動化 AIエージェント 中小企業"
seo_title: "Copilot Studio と Copilot エージェントで業務はどこまで自動化できるか"
head_keyword: "Copilot Studio"
description: "Microsoft の Copilot Studio と Copilot のエージェントで業務を自動化するときに、先に確かめることをまとめました。エージェントの種類（出来合い・自分で作る・動き続ける・管理する）、Copilot クレジットの料金のしくみと公式の料率、MCP で社外のシステムにつなぐ方法と注意書き、エージェントの試みが止まる理由を、2026年12月の公式の資料で確かめた時点つきで書いています。"
tags: [Copilot Studio, Copilot エージェント, Microsoft 365 Copilot, Agent 365, Copilot Cowork, MCP, AIエージェント, 業務自動化]
date: 2026-12-27
layout: default
permalink: /blog/2026-12-27-copilot-studio-agent-doko-made-jidouka.html
pickup: [AIシステム基盤・AI導入]
og_stat: "Copilot Studio"
og_stat_label: "エージェントで、どこまで自動化できるか"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

Microsoft 365 Copilot を入れた会社で、次に話に出るのが「エージェント」です。Copilot Studio で自社のエージェントを作れば、問い合わせの受け答えや社内の手続きまで AI に任せられるのではないか、という期待です。

当社は自社の業務を AI に任せる形にしていて、その経験からいうと、エージェントで業務を自動化できるかどうかは、エージェントを作る道具よりも、業務のデータに届くかどうかで決まります。この記事では、Copilot のエージェントの種類、Copilot Studio の料金のしくみ、社内のデータへのつなぎ方を、Microsoft の公式の資料で確かめながら書きます。

料金や機能の話は、2026年12月22日に Microsoft の公式ページで確かめた時点のものです。この分野は数か月ごとに名前も料金も変わっているので、最新は Microsoft の公式ページで確かめてください。

この記事の内容を、Kurage が1分ほどで話すショート動画にしました。

[![Copilot Studio で業務はどこまで自動化できるか｜エージェントはデータに届かないと動けない](https://kurage.exbridge.jp/thumbs/396af74fc1fd8ef2.jpg)](https://kurage.exbridge.jp/kuragev.php?id=396af74fc1fd8ef2#ref=vibeblog-copilot-studio)

- [Kurage の解説ショート「Copilot Studio で業務はどこまで自動化できるか」（1分）](https://kurage.exbridge.jp/kuragev.php?id=396af74fc1fd8ef2#ref=vibeblog-copilot-studio)

## Copilot の「エージェント」は4種類ある

Microsoft は2024年9月に、エージェントを「人と一緒に、または人の代わりに、業務プロセスを自動化し実行する AI アシスタント」と説明しています。そのあと製品がいくつも出たので、2026年12月の時点では、次の4つに分けて考えると分かりやすいと思います。

1. **出来合いのエージェント**：Microsoft 365 Copilot に入っている Researcher（社内のデータと Web を使って何段階も調べる）や Analyst（Python を動かしてデータを分析する）など
2. **自分で作るエージェント**：Copilot Studio（ローコードでエージェントを作る道具）や、Copilot の中の agent builder で作るもの
3. **動き続けるエージェント**：2026年6月に一般提供になった Copilot Cowork（長い時間をかけて何段階もの仕事を進める）と、2026年9月に発表された Autopilot（名前・役割・目標を与えると、指示を待たずに働き続けるクラウド上のエージェント）
4. **エージェントを管理するもの**：2026年5月に一般提供になった Agent 365。Microsoft 製でも他社製でも、エージェントを登録し、権限を管理し、見えるようにする基盤

Copilot Cowork は、Microsoft が「Anthropic と密に協力して作り、Claude Cowork を動かす技術を Microsoft 365 Copilot に持ち込む」と書いているもので、一般提供の時点で Anthropic のモデルで動いています。Copilot は1社のモデルに縛られない、というのが今の Microsoft の売り方です。

業務の自動化の話でいちばん出てくるのは、2の Copilot Studio です。

## Copilot Studio の料金：社内で使う分と、クレジットで払う分

Copilot Studio の料金は、少し分かりにくい形になっています。

Microsoft の料率表の注記によると、Microsoft 365 Copilot のライセンスを持つ人が、社内で作ったエージェントを使う分はライセンスに含まれます。一方で、社外向けのチャネルにエージェントを公開する場合や、ライセンスを持たない人に使わせる場合は、Copilot クレジットという単位で課金されます。

2026年12月22日に料金のページで見た表示では、クレジットの買い方は3つでした。

- パック：25,000 クレジットで月 $200.00。日本のページでは1パック月 29,985円（税別）。テナント全体で共有する
- 従量課金：使った分を月末に払う。Azure のサブスクリプションが要る。単価は1クレジット $0.01
- 事前購入のプラン：最大20%引き

エージェントが1回答える・1つ動くたびに、内容に応じた数のクレジットが減ります。Copilot Studio の公式の料率表（2026年11月24日更新）では、定型の回答が1、生成の回答が2、エージェントのアクションが5、社内のデータ（テナント グラフ）を踏まえるのが10クレジットで、例として「社内データを踏まえた1回の回答が12クレジット」と書かれています。推論モデルを使うと、さらに別にクレジットが乗ります。

この例で計算すると、1パックの25,000 クレジットで、社内データを踏まえた回答は月に約2,000回です。社外のお客様の問い合わせに答えるエージェントを置く場合は、問い合わせの数とこの回数を比べておくと、費用の見当がつきます。

もう一つ、Microsoft は料金の形を「席ごとの月額」から「席＋使用量」へ広げています。料金のページのよくある質問には、チャットやアプリの中の Copilot などの日常の AI はライセンスに含み、より高度な AI は使用量で課金する、いまの対象は Copilot Cowork・Code・Autopilot・Work IQ API で、今後増える可能性がある、と書かれています。Microsoft Learn には、新しく対象になったサービスに支出のポリシーを自動で当てる設定が既定でオンになっている、という注意書きもあります。エージェントを試す前に、管理センターで支出の上限を決めておいてください。

## エージェントは、業務のデータに届かないと動けない

エージェントで業務を自動化するとき、いちばん先に確かめたいのは、その業務のデータにエージェントが届くかどうかです。

Microsoft 365 の中にあるデータ、つまりメール・Teams・SharePoint や OneDrive のファイル・予定表には、Copilot は最初から届きます。会議の日程を調整する、社内の規程から答える、SharePoint の資料をまとめる、といった仕事は、Copilot Studio で作りやすい部類です。

難しいのは、時間を取られている業務のデータが Microsoft 365 の外にある場合です。受発注や在庫の基幹システム、各部署の Excel の台帳、社内のファイルサーバーです。日本の中小企業では、むしろこちらのほうが多いと思います。

ここで出てくるのが MCP（Model Context Protocol）です。AI と業務のシステムをつなぐ共通の決まりで、Anthropic が2024年11月に公開し、その後 OpenAI・Google・Microsoft も加わっています。Microsoft の公式ブログは2025年5月に、Copilot Studio で MCP が一般提供になったと書いています。Copilot Studio のエージェントは、MCP の窓口（MCP サーバー）につないで、そのシステムの道具やデータを使えます。

つまり、基幹システムや台帳に MCP の窓口があれば、Copilot Studio のエージェントからも、ほかの AI からも、そのデータを読み書きできます。窓口が無ければ、エージェントを作る前に、窓口を作るところから始まります。Microsoft Learn には、信頼できる MCP サーバーにだけつなぐこと、Microsoft 以外の製品につないだ場合の責任は利用者にある、という注意書きがあります。

## エージェントの試みが止まりやすい理由

エージェントの試みは、うまくいかないことも多いと見られています。調査会社 Gartner は2025年6月に、費用の膨らみ、事業上の価値のあいまいさ、リスク管理の不足のため、エージェント型 AI のプロジェクトの40%超が2027年末までに中止されると予測したと報道されています（SD Times・RCR Wireless の報道による）。同じ発表では、今ある AI アシスタントやチャットボットを「エージェント」と呼び替えるだけのものが広がっている、とも指摘しています。

当社が自社の業務を AI に任せる形にしてきた経験からいうと、止まりやすい所は次の3つです。

- **業務の手順が決まっていない**：人が毎回その場で判断している業務は、エージェントに渡しても同じように揺れる。先に手順を書き出す
- **データがばらばら**：同じ取引先の情報が、基幹システム・Excel・メールに別々にある。エージェントはどれが正しいか分からない
- **誰が承認するかが決まっていない**：エージェントにお客様へのメールを送らせる、売価を変えさせる、といった所まで任せると、間違えたときに取り返しがつかない。AI は下書きまで、送る・変えるのは人が承認してから、という形を先に決めておく

この3つは、Copilot Studio でも、ほかの AI でも同じです。エージェントを作る道具を選ぶより先に、手順・データ・承認の形を決めることが、自動化の本体だと考えています。

## 当社のやり方：業務のシステムに窓口を作り、AI は下書きまで

当社（エクスブリッジ）は、工具と機械のネット通販 X-Direct を運営していて、注文・見積・価格・メール・会計まで、作業を進めるのは AI（Claude Code）です。経営者は指示と判断と確認をします。

業務のシステムには、どれも AI の窓口（MCP）を付けています。注文を受けるカート、メーカーの価格表と売価を点検するシステム、見積依頼から出荷までを追うシステム、データベースの窓口、メールの看板などです。AI はそこから業務のデータを読み、見積書や仕入先への注文書をデータから作り、メールの返信の下書きを作ります。売価を直接変えることや帳簿を直接書き換えることは AI にはできない作りにしていて、AI が出した案や下書きを人が承認します。

このやり方では、人が Word や Excel を開く場面がほとんどありません。Copilot Studio のエージェントは、Microsoft 365 の中の仕事を自動化するには近道です。一方で、業務のデータが Microsoft 365 の外にある会社では、エージェントの前に、業務のシステムと窓口を作るほうが先になると考えています。

## まとめ

- Copilot のエージェントは、出来合い（Researcher・Analyst）、自分で作る（Copilot Studio）、動き続ける（Cowork・Autopilot）、管理する（Agent 365）の4つに分けると分かりやすい
- Copilot Studio は、ライセンスを持つ人が社内で使う分はライセンスに含まれ、社外向けやライセンスの無い人の分はクレジットで課金される。社内データを踏まえた1回の回答は12クレジットという公式の例がある
- 使用量で課金される範囲は広がっている。試す前に支出の上限を決めておく
- エージェントは業務のデータに届かないと動けない。Microsoft 365 の外のデータには、MCP の窓口を作るところから始まる
- 自動化の本体は、手順・データ・承認の形を決めること。AI は下書きまで、送る・変えるのは人が承認してから

## Copilot の先を考えたい方へ

Copilot を入れる前に何を決めておくか、業務を自動化すると Copilot の強みはどうなるか、Microsoft 自身がエージェントへ向かっていることをどう読むかを、電子書籍『Copilot を入れる前に読む本』に書きました。Claude Code などの AI に読ませて、自社の業務に当てはめて一緒に考えることもできます。

[![電子書籍『Copilot を入れる前に読む本 ― AIで業務を自動化すると、Office は開かなくなる』の表紙](assets/2026-12-22-copilot-mae/book.png)](https://www.exdirect.net/mind/copilot-mae#ref=vibeblog-copilot-studio)

- [電子書籍『Copilot を入れる前に読む本』の紹介ページ（X-Direct Kurage Mind）](https://www.exdirect.net/mind/copilot-mae#ref=vibeblog-copilot-studio)

Microsoft 365 の外にある業務のデータに AI の窓口を作りたい場合は、当社のエンジニアと2日（8時間）で業務システムを作るサービスがあります。Kurage App Store の業務システム1つのソースコードを土台に、御社の業務とデータに合わせて、AI から使える業務システムを目の前で開発します。作ったものはソースコードごと御社に残ります（愛知県内の会社が対象で、名古屋市外は Zoom が中心です）。

- [2日(8時間)でエンジニアと一緒につくる AI業務システム（一覧）](https://kappstore.exbridge.jp/ai-2days#ref=vibeblog-copilot-studio)
- [会員管理システムを2日で御社に（Excel の台帳を、AI にも安全に任せられる画面に）](https://kappstore.exbridge.jp/ai-2days-dbagent#ref=vibeblog-copilot-studio)
- [見積管理システムを2日で御社に（見積から出荷まで「いま誰待ちか」が分かる）](https://kappstore.exbridge.jp/ai-2days-orderdesk#ref=vibeblog-copilot-studio)
- [AIチャットボットを2日で御社に（社内の規程やお客様のよくある質問に、御社の資料から答える）](https://kappstore.exbridge.jp/ai-2days-chatbot#ref=vibeblog-copilot-studio)

関連する記事です。

- [Copilot 活用事例｜Excel・Teams・Outlook・PowerPoint で、できることと向かないこと](https://exbridge.jp/vibeblog/2026-12-27-copilot-katsuyou-jirei-excel-teams-outlook.html#ref=vibeblog-copilot-studio)
- [Copilot 研修で社員に何を教えるか｜配っただけで定着しない会社に共通すること](https://exbridge.jp/vibeblog/2026-12-27-copilot-kenshu-shain-ni-oshieru-koto.html#ref=vibeblog-copilot-studio)
- [AIで業務自動化するには「AIシステム基盤」が要る](https://exbridge.jp/vibeblog/2026-11-28-ai-system-kiban-gyomu-jidoka.html#ref=vibeblog-copilot-studio)

## この記事の出典

- Microsoft Copilot Blog「Microsoft 365 Copilot Wave 2: Pages, Python in Excel, and agents」（2024年）、「Introducing Researcher and Analyst in Microsoft 365 Copilot」（2025年）、「Copilot Cowork is now generally available」（2026年）、「Multi-agent orchestration and more: Copilot Studio announcements」（2025年）
- The Official Microsoft Blog「Introducing the First Frontier Suite built on Intelligence + Trust」「Introducing the new Copilot with Home, Code and Autopilot」（2026年）
- Microsoft「Copilot Studio の料金」「Microsoft 365 Copilot Business の料金」のページ（2026年12月22日に閲覧）
- Microsoft Learn「Billing rates and management - Microsoft Copilot Studio」「Usage-Based Billing and Cost Management for Copilot Credits」「Extend your agent with Model Context Protocol」（2026年）
- SD Times「Gartner: More than 40% of agentic AI projects will be canceled in the next few years」、RCR Wireless「Gartner: More than 40% of agentic AI projects will fail by 2027」（2025年）

## よくある質問

### Copilot Studio は追加の費用がかかりますか？

Microsoft の料率表の注記によると、Microsoft 365 Copilot のライセンスを持つ人が社内で作ったエージェントを使う分はライセンスに含まれます。社外向けに公開する場合や、ライセンスを持たない人に使わせる場合は、Copilot クレジットで課金されます。2026年12月22日の表示では、25,000 クレジットのパックが月 29,985円（税別）でした。

### Copilot Studio のエージェントは、基幹システムのデータを使えますか？

使える場合があります。Copilot Studio のエージェントは MCP の窓口につないで、そのシステムのデータや道具を使えます。基幹システムに MCP の窓口が無ければ、先に窓口を作る必要があります。Microsoft は、信頼できる MCP サーバーにだけつなぐよう注意書きを出しています。

### エージェントに、お客様へのメールの送信まで任せてよいですか？

当社は勧めていません。AI が下書きを作り、人が全文を読んで承認してから送る形にしています。間違えたときに取り返しのつかない操作（送信・価格の変更・帳簿の書き換え）は、人の承認を通す作りにしておくのが安全だと考えています。

### Copilot Studio とほかの AI エージェントは、どちらがよいですか？

業務のデータがどこにあるかで変わります。データが Microsoft 365 の中にあり、社内の仕事を自動化したいなら、Copilot Studio は近道です。データが基幹システムや Excel の台帳にあるなら、どの AI を使うにしても、先に業務のシステムと窓口を作ることになります。
