---
title: "Copilot 活用事例｜Excel・Teams・Outlook・PowerPoint で、できることと向かないこと（公的機関の試験と日本の声から）"
title_aixsns: "Microsoft 365 Copilot の活用事例を、アプリごとに整理しました。いちばん使われているのは Teams の会議の要約で、Outlook のメール、社内の文書探しが続きます。一方で、英国政府の2万人の試験では Excel と PowerPoint の利用率は最高でも2割台でした。中野区の検証、日本の利用者の声、Microsoft の注意書きを並べて、どこで効き、どこで止まるかを書いています"
title_hatena: "Copilot はどこで効くか。Excel・Teams・Outlook・PowerPoint の活用事例を、公的機関の試験で確かめる"
title_blogger: "Copilot 活用 活用事例 Microsoft 365 Copilot Excel Teams Outlook PowerPoint 使い方 業務効率化 プロンプト"
seo_title: "Copilot 活用事例｜Excel・Teams・Outlook・PowerPoint でできること"
head_keyword: "Copilot 活用"
description: "Microsoft 365 Copilot の活用事例を、Teams・Outlook・Word・Excel・PowerPoint のアプリごとにまとめました。英国政府や東京都中野区の検証、日本の利用者の公開記事、Microsoft の公式の注意書きから、会議の要約・メール・社内の文書探しで効いていること、Excel の分析と PowerPoint の仕上がりでは期待どおりにならないことが多いことを、時点つきで整理しています。"
tags: [Copilot, Microsoft 365 Copilot, Copilot 活用, Copilot 活用事例, Excel, Teams, Outlook, PowerPoint, 業務効率化]
date: 2026-12-27
layout: default
permalink: /blog/2026-12-27-copilot-katsuyou-jirei-excel-teams-outlook.html
pickup: [AIシステム基盤・AI導入]
og_stat: "Copilot 活用事例"
og_stat_label: "Excel・Teams・Outlook・PowerPoint"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

「Copilot をどう活用すればいいか」を調べると、機能の紹介はたくさん出てきます。ただ、実際に入れた会社でどの機能が使われ、どこで止まっているかを、アプリごとに並べたものはあまり見かけません。

この記事では、Microsoft の公式の資料、英国政府や東京都中野区などの公的機関の検証、日本の利用者が公開している記事を読み、Teams・Outlook・Word・Excel・PowerPoint の順に、効いている使い方と向かない使い方を書きます。料金や機能の話は、2026年12月に Microsoft の公式ページで確かめた時点のものです。最新は Microsoft の公式ページで確かめてください。

当社は Copilot を売る会社でも研修の会社でもなく、業務を AI で自動化するシステムを作っている会社です。良い声と悪い声の両方を引くようにしました。

この記事の内容を、Kurage が1分ほどで話すショート動画にしました。

[![Copilot はどこで効くか｜Excel・Teams・Outlook・PowerPoint の活用事例](https://kurage.exbridge.jp/thumbs/d344bd34b8602dde.jpg)](https://kurage.exbridge.jp/kuragev.php?id=d344bd34b8602dde#ref=vibeblog-copilot-katsuyou)

- [Kurage の解説ショート「Copilot はどこで効くか」（1分）](https://kurage.exbridge.jp/kuragev.php?id=d344bd34b8602dde#ref=vibeblog-copilot-katsuyou)

## まず全体の傾向：いちばん使われているのは Teams

英国政府は2024年の秋から冬にかけて、12の政府機関の約2万人に3か月 Copilot を使ってもらい、その結果を公表しています。節約できた時間は利用者の自己申告で1日平均26分でした。いちばん使われたのは Teams で、Excel と PowerPoint の利用率は最高でもそれぞれ23%と24%にとどまったと書かれています。複雑な仕事やデータの多い仕事では限界があった、とも書いています。

東京都中野区の検証（2025年10月の区議会の委員会資料）でも、自分から手を挙げて使った職員の1人あたり1か月の削減時間は、Teams の会議が301分、内部文書の参照が228分、Outlook が182分でした（いずれも自己申告）。

総務省の情報通信白書（令和8年版）でも、日本企業の生成AIの活用でいちばん多いのは「議事録・メール作成補助」で、効果を実感した割合もこの使い方がいちばん高いとされています。こちらは Copilot に限らない生成AI全体の数字です。

活用の入口は、会議・メール・社内の文書探しの3つ、と考えてよさそうです。

## Teams：会議の要約と、欠席した会議への追いつき

Microsoft の説明では、Teams の Copilot は会議の要約と文字起こし、宿題（アクション アイテム）の抜き出しができます。

効いている使い方として多く挙がるのは、会議中にメモを取らなくてよくなった、という声です。中野区の資料にも、会議中にメモを取らなくてよくなったことが良かった使い方として挙がっています。欠席した会議の要約も評判がよく、Microsoft 自身の早い時期の調査では、欠席した会議の要約を作る作業が約4倍速くなったとしています。オーストラリア財務省の試験では、欠席した会議の自動の要約が、短時間勤務の人や病気で休みがちな人の助けになった、という思わぬ良い点が報告されています。

向かないこと、気をつけることもあります。

- 会議の要約は、会議中の文字起こしから作られる。会議室のマイクの音が悪い、発言が重なる、という会議では要約も悪くなる。情シス向けの連載記事（@IT・2026年）は、雑音を拾いにくいマイク、話す人の声の事前登録、発言を重ねない話し方を対策に挙げている
- 発言した人の取り違えや、経緯やニュアンスの抜けが起きる。議事録として社外に出すなら人が確かめる
- 社外の人が主催した会議では使えない場面がある。Teams で会議をしない部署では、そもそも出番が少ない

## Outlook：長いやりとりの要約と、メールの下書き

Outlook の Copilot は、メールの下書き、長いやりとりの要約、分かりやすさや口調を直す助言ができます。

中野区の資料では、国や都から届く長いメールや、返信が長く続いたやりとりの要約、苦情への対応や外部の重役あてのメールの下書き・添削が、良かった使い方として挙がっています。元インフラエンジニアの企画職の方が営業チームの勉強会で取ったアンケート（2025年11月）では、メールの作成・返信に使う人は100%だったそうです。

一方で、英国ビジネス・通商省の試験では、メールの質は上がったものの、時間の短縮は「ごくわずか」だったと報道されています（The Register・2025年）。下書きを直す時間がかかるので、メールの本数が多くない人には効果が見えにくいのだと思います。

## Word と社内の文書探し

Word の Copilot は、文書の下書き・書き直し・要約ができます。英国政府の試験では、作業別の節約で文書の下書きが1日24分と、いちばん大きい部類でした。

有料の Microsoft 365 Copilot には、もう一つ大きな使い道があります。社内の文書を探すことです。有料版は Microsoft Graph という仕組みで、その人のメール・ファイル・会議を踏まえて答えます。英国の労働年金省の試験（使った人と使わなかった人を比べたもの）では、作業ごとの節約がいちばん大きかったのは「既存の情報を探す」で1日26分でした。

営業事務の会社員の方（2026年）は、有料版で Outlook・Teams・SharePoint・OneNote の社内情報を横断して探せて、参照元も出ると書き、10個以上の資料から工程ごとの論点を一覧にして Excel に書き込ませた例を挙げています。「資料を読んで整理するのは Copilot、判断して仕上げるのは人」と分けたら楽になった、という書き方でした。

ただし、届くのは Microsoft 365 の中にある文書だけです。中野区の資料では、社内のファイルサーバーに置いた文書を検索・要約できないことが課題として挙がっています。また、追加費用なしで付く Copilot Chat は社内のファイルを自動では見ないので、この使い方ができるのは有料のライセンスを持つ人だけです。

もう一つ、社内の文書が探しやすくなると、権限が広すぎて置かれていたファイルも見つかりやすくなります。Microsoft はこれを「過剰共有」と呼び、Copilot の導入の手引きの最初の柱にしています。文書探しで活用するなら、先に SharePoint などの共有の権限を見直しておいてください。

## Excel：分析は、データが整っているときだけ

Excel の Copilot は、データの分析、気づきの抽出、数式やグラフの作成ができる、と Microsoft は説明しています。会社員の方の公開記事（2025年）には、Excel のデータ分析が2時間から15分程度になったという例もあります。

ただ、公的機関の試験と日本の声を並べると、Excel は期待どおりにならないことが多いアプリです。

- 英国政府の2万人の試験で、Excel の利用率は最高でも23%だった
- 英国ビジネス・通商省の試験では、Excel のデータ分析は、使わない人より時間がかかり正確さも低かったと報道されている（The Register・2025年）
- IT 業界で提案を担当してきた方（2026年）は、結合したセルや注釈のある実務のファイルでは動きが鈍く、数式や集計に誤りが出るので全件の検算が要る、と書いている
- Microsoft の Excel の Copilot のよくある質問には、提案は間違うことがある、変更は個別の承認の手順なしにブックへ直接入る、と書いてある

分析に使うなら、見出しが1行で結合セルの無い表のように、データが整っていることが前提です。会社の Excel の台帳は、長年の手入力でそうなっていないことが多いので、まず表を整える手間がかかります。

## PowerPoint：仕上がりより、章立てのたたき台

PowerPoint の Copilot は、指示や既存の資料からスライドを作る、要約する、画像を足す、書式をそろえる、ができます。英国政府の試験では、プレゼンの作成で1日19分の節約が報告されています。

ただ、利用率は最高でも24%でした。英国ビジネス・通商省の試験では、平均7分以上速くなったものの、質と正確さは下がったと報道されています。先ほどの提案担当の方は、出来上がりは30〜40点で、社内のデザインの決まりを守らず、比較表や工程表や構成図はほぼ作れないので、直すより自分で作るほうが早い、と書いています。

PowerPoint では、そのまま使える資料を期待するより、章立てや話の順番のたたき台として使うほうが、がっかりせずに済むと思います。

## 新しく足されたもの：Agent Mode と「Office in Copilot」

2025年から2026年にかけて、Microsoft は Office の中の Copilot を大きく変えています。

2025年11月には、Word・Excel・PowerPoint の中で Copilot が何手も続けて作業する Agent Mode を発表しました。この時点で Word は一般提供、Excel は Anthropic と OpenAI の推論モデルを選べる、PowerPoint は先行利用のプログラムで、と書かれています。2026年9月には、Copilot アプリの中に Word・Excel・PowerPoint を入れ、Copilot に頼むと編集できる文書・ブック・スライドができる形を発表しています。

上に書いた公的機関の試験はこれより前の時期のものなので、Excel や PowerPoint の出来は、今はもう少し良くなっているかもしれません。活用を考えるときは、試験の時期と今の機能の差も見ておいてください。

## 活用が止まるところ

アプリごとに並べると、Copilot の活用が効いているのは、人が Teams・Outlook・Word を開いて、会議・メール・文書を扱っている時間です。ここは Copilot の得意なところで、入れた意味があります。

止まりやすいのは、時間を取られている業務のデータが Microsoft 365 の外にあるときです。受発注や在庫の基幹システム、各部署の Excel の台帳、社内のファイルサーバーの資料です。売上の分析をしたいのに、売上のデータは基幹システムにあり、毎月 Excel に書き出して整えている、という会社では、Copilot の Excel を覚えても、書き出して整える手間は残ります。

当社は自社の業務を、AI が業務のデータを直接読み書きし、人が確かめて承認する形にしています。売上の数字は集計のシステムに AI が聞いて答え、見積書や仕入先への注文書は、人が Word や Excel を開かずにシステムがデータから作っています。Copilot の活用で今の仕事を速くするのと、業務そのものを作り直すのは、別の仕事だと考えています。

## まとめ

- Copilot の活用でいちばん使われているのは Teams の会議の要約。Outlook のメール、社内の文書探しが続く
- 会議の要約は、マイクの音と話し方で出来が変わる。社外に出すなら人が確かめる
- Outlook は長いやりとりの要約に向く。下書きは直す時間がかかる
- 社内の文書探しは有料版だけ。届くのは Microsoft 365 の中の文書で、ファイルサーバーには届かない。先に共有の権限を見直す
- Excel の分析と PowerPoint の仕上がりは、公的機関の試験でも利用率が低く、期待どおりにならないことが多い
- 業務のデータが Microsoft 365 の外にあるところは、Copilot の活用では埋まらない

## Copilot の先を考えたい方へ

Copilot を入れる前に何を決めておくか、業務を自動化すると Copilot の強みはどうなるかを、電子書籍『Copilot を入れる前に読む本』に書きました。この記事で引いた公的機関の試験や利用者の声も、もっとくわしく載せています。Claude Code などの AI に読ませて、自社に当てはめて一緒に考えることもできます。

[![電子書籍『Copilot を入れる前に読む本 ― AIで業務を自動化すると、Office は開かなくなる』の表紙](assets/2026-12-22-copilot-mae/book.png)](https://www.exdirect.net/mind/copilot-mae#ref=vibeblog-copilot-katsuyou)

- [電子書籍『Copilot を入れる前に読む本』の紹介ページ（X-Direct Kurage Mind）](https://www.exdirect.net/mind/copilot-mae#ref=vibeblog-copilot-katsuyou)

Microsoft 365 の外にある業務のデータを AI から使えるようにしたい場合は、当社のエンジニアと2日（8時間）で業務システムを作るサービスがあります。Kurage App Store の業務システム1つのソースコードを土台に、御社の業務とデータに合わせて、目の前で開発します。作ったものはソースコードごと御社に残ります（愛知県内の会社が対象で、名古屋市外は Zoom が中心です）。

- [2日(8時間)でエンジニアと一緒につくる AI業務システム（一覧）](https://kappstore.exbridge.jp/ai-2days#ref=vibeblog-copilot-katsuyou)
- [BIツールを2日で御社に（売上の数字に AI が答える分析の画面）](https://kappstore.exbridge.jp/ai-2days-bi#ref=vibeblog-copilot-katsuyou)
- [AI議事録を2日で御社に（会議の録音を社外に出さずに、文字起こしと議事録の下書きまで）](https://kappstore.exbridge.jp/ai-2days-aimom#ref=vibeblog-copilot-katsuyou)
- [会員管理システムを2日で御社に（Excel の台帳を、AI にも安全に任せられる画面に）](https://kappstore.exbridge.jp/ai-2days-dbagent#ref=vibeblog-copilot-katsuyou)

関連する記事です。

- [Copilot 研修で社員に何を教えるか｜配っただけで定着しない会社に共通すること](https://exbridge.jp/vibeblog/2026-12-27-copilot-kenshu-shain-ni-oshieru-koto.html#ref=vibeblog-copilot-katsuyou)
- [Copilot は必要か｜優位性は「もう会社に入っている」こと](https://exbridge.jp/vibeblog/2026-12-22-copilot-hitsuyou-ka-yuuisei-gyomu-jidouka.html#ref=vibeblog-copilot-katsuyou)

## この記事の出典

- Microsoft Learn「Microsoft Copilot overview」「Secure and govern Microsoft Copilot: Foundational deployment guidance」（2026年）
- Microsoft サポート「Excel の Copilot に関してよく寄せられる質問」（2026年12月に閲覧）
- Microsoft Copilot Blog「Microsoft Ignite 2025: Copilot and agents built to power the Frontier Firm」（2025年）、The Official Microsoft Blog「Introducing the new Copilot with Home, Code and Autopilot」（2026年）
- Microsoft WorkLab「What Can Copilot's Earliest Users Teach Us About Generative AI at Work?」（2023年）
- GOV.UK「Microsoft 365 Copilot Experiment: Cross-Government Findings Report」（2025年）
- GOV.UK「An Evaluation of DWP's Microsoft 365 Copilot Trial」（2026年）
- The Register「UK government trial of M365 Copilot finds no clear productivity boost」（2025年）
- Treasury（オーストラリア財務省）「Evaluation of a trial of generative AI (Copilot) in The Treasury」（2025年）
- 中野区議会 総務委員会資料「Microsoft 365 利用者アンケート及び Microsoft 365 Copilot 効果再検証の結果について」（2025年）
- 総務省「令和8年版 情報通信白書」（2026年）
- @IT「Teams会議のCopilot議事メモが微妙……その"笑えない原因"と改善策とは？」（2026年）
- 営業事務の会社員、会社員、IT 業界の提案担当、元インフラエンジニアの企画職の方の公開記事（2025〜2026年）

## よくある質問

### Copilot はどのアプリでいちばん活用されていますか？

公的機関の試験では Teams です。英国政府の約2万人の試験でも、東京都中野区の検証でも、会議の要約がいちばん使われ、削減時間も大きく出ています。Outlook のメールと、社内の文書探しが続きます。

### Excel の Copilot は使えませんか？

データが整っていれば分析やグラフ作りに使えます。ただ、英国政府の試験では Excel の利用率は最高でも23%で、結合したセルや注釈の多い実務のファイルでは誤りが出るという声もあります。Microsoft の注意書きにも、提案は間違うことがあり、変更は承認なしにブックへ直接入ると書いてあるので、検算してから使ってください。

### 追加費用なしの Copilot Chat でも、同じ活用ができますか？

一部はできます。メールの文案や一般的な調べものは Copilot Chat でもできますが、社内のメールやファイルを自動で踏まえて答えるのは有料の Microsoft 365 Copilot だけです。社内の文書探しや、会議の内容を踏まえた要約を活用したいなら、有料のライセンスが要ります。

### Copilot の活用で、業務の自動化までできますか？

人が Office を開いて作業する時間を短くするところまでが、Copilot の得意なところだと考えています。業務のデータが基幹システムや Excel の台帳にある業務は、データを AI が読み書きできる形にする作り直しが別に要ります。
