---
title: "Muse AI とは｜Meta の個人の AI エージェント Muse と、Muse 同士で予定を決める Muse Network"
emoji: "🗓️"
type: "tech"
topics: ["muse", "meta", "aiエージェント", "musespark", "llm"]
description: "Muse は、Meta が2026年9月に米国で始めた個人向けの AI エージェントで、中では Meta Superintelligence Labs のモデル Muse Spark が動いています。12月に始まった Muse Network は、信頼する相手の Muse と直接やりとりして、予定の調整や連絡を代わりにする仕組みです。何ができるのか、送る前に確かめる仕組み、日本での扱い、同じ名前の別の AI との違いを、Meta の公式の発表から整理しました。"
seo_title: "Muse AI とは｜Meta の AI エージェントと Muse Network"
head_keyword: "Muse AI"
og_stat: "Muse AI"
og_stat_label: "Meta の AI エージェント同士が予定を決める"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "「あなたの Muse と私の Muse で予定を決めておいて」。Meta の Muse Network が、エージェント同士に任せる範囲"
title_blogger: "Muse AI とは Meta Muse AI エージェント Muse Network Muse Spark 予定 調整 エージェント同士 WhatsApp 暗号化 日本"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「muse ai」という言葉で、当社のサイトに来てくださる方がいました。入口になっていたのは、Meta の AI エージェント「Muse」を取り上げた Kurage のニュース動画です。ただ、その動画は1日のニュースを何本かまとめたもので、Muse が何なのかを説明するには足りませんでした。

この記事では、Meta の公式の発表だけを使って、Muse とは何か、12月に始まった Muse Network で何ができるのかを整理します。当社は Muse を使っていません（始まったのは米国からです）。

もとの Kurage のニュース動画は[こちら](https://kurage.exbridge.jp/kuragev.php?id=4f09d45b59784a12#ref=vibeblog-museai)です。

[![Kurage のショート動画「Muse AI とは」。夕方の台所で2つの光の玉が糸を行き来させる場面を背景に、大きな見出しと、右下に話す Kurage のサムネイル](https://kurage.exbridge.jp/thumbs/0b3286e4626126e3.jpg)](https://kurage.exbridge.jp/kuragev.php?id=0b3286e4626126e3#ref=vibeblog-museai)

1分弱のショート動画でも、要点を紹介しています。

## Muse とは

Muse は、Meta が2026年9月8日に発表した、個人向けの AI エージェントです。Meta の[発表](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)では、Muse は質問に答えるだけでなく、実際に仕事をする、と書かれています。メールを送る、旅行を予約する、目標を計画に分ける、アプリを閉じたあとも作業を続ける、一度話したことを覚えておいて、頼まれる前に提案する、といったことです。

使える場所は、iOS と Android のアプリ、ウェブの muse.ai で、WhatsApp からも直接話しかけられる、とされています。発表の時点では、米国から順に始める、という書き方でした。

中で動いているのは、Meta のモデル「Muse Spark」です。Muse Spark は、Meta Superintelligence Labs が作った Muse の系列の最初のモデルとして、2026年4月8日に[発表](https://about.fb.com/news/2026/04/introducing-muse-spark-meta-superintelligence-labs/)されました。重みは公開されていません。発表では、選んだ相手に API で限定公開し、将来の版はオープンソースにしたい、と書かれています。Meta の Llama のように、誰でも重みを落として自分のサーバーで動かせるモデルではない、という点は押さえておくとよいと思います。

## Muse Network：Muse 同士で予定を決める

2026年12月21日に Meta が[発表](https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/)したのが、Muse Network です。自分の Muse を、パートナー、家族、親しい友人、同僚など、信頼する相手の Muse とつなぎ、エージェント同士で予定を合わせたり、伝言を渡したり、あとの段取りを進めたりする仕組みです。

発表に挙がっている例は、子どもの送り迎えの分担、誕生日の食事や旅行の計画、お客様への連絡の下書きを用意して承認を待つ、といったものです。それぞれの人が自分の Muse と、自分の好みや事情を持ったままで、エージェントの側で調整が進みます。

使い始め方は、Muse のアプリの横のメニューにある Network のタブを開くか、Muse に招待を送るように頼むだけです。相手が受け入れると、相手の Muse と「会う」ことになります。買い物のリストや旅行の計画など、Muse で作った共有のスペースも、つながった相手と分け合えます。

## 送る前に確かめる仕組み

エージェント同士が勝手に話すとなると、どこまで相手に伝わるのかが気になります。Meta の発表には、そこについて次のように書かれています。

- Muse 同士は、暗号化された通信路で直接やりとりする
- つながりごとのページで、Muse 同士の会話の全部を、その場で追える
- 誰とつながるか、Muse が何を伝えてよいかは、自分で決める
- 何も変えなければ、Muse は共有の予定を調整し、許した範囲を超える内容を伝える前には本人に確かめる
- 伝える範囲は、相手ごとにいつでも変えられる

もとの Muse の発表でも、メールを送る、ものを買う、といった大事な操作の前には本人に確かめること、ネットに出ていくものは Sentinel という別のエージェントが承認すること、保存されたパスワードや支払いの方法は Muse から見えないこと、してきたことの記録が残ることが書かれています。

AI に人の代わりをさせるときに、どこで人が確かめるのかを先に決めておく。これは当社が会社の業務システムに AI を入れるときにも、いちばん先に決めるところです。Meta がこの部分を発表の中心に置いているのは、同じ悩みを持っているからだと思います。

## 日本で使えるのか

Muse Network の発表には、Muse が使えるところならどこでも使える、と書かれていますが、使える国の一覧は載っていません。Muse そのものは米国から始めると発表されていて、日本で使えるようになったという Meta の発表は、この記事を書いた時点で当社は確かめられていません。使えるかどうかは、Meta の公式の案内で確かめてください。

## 同じ「Muse」という名前の別の AI

「muse ai」で調べると、別のものも出てきます。よく混ざるのは、Microsoft Research が2025年2月19日に[発表](https://www.microsoft.com/en-us/research/blog/introducing-muse-our-first-generative-ai-model-designed-for-gameplay-ideation/)した Muse です。こちらは、Xbox のゲーム『Bleeding Edge』の遊びの記録で学習した、ゲームの画面と操作を作る生成 AI のモデルで、Meta の Muse とは関係がありません。2026年の「Muse AI」の話題の多くは Meta のほうですが、検索の結果を読むときは、どちらの Muse の話かを先に見分けると迷いません。

## 関連する資料

- [Introducing Muse（Meta の発表・2026年9月）](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)
- [Muse Network（Meta の発表・2026年12月）](https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/)
- [Muse Spark（Meta の発表・2026年4月）](https://about.fb.com/news/2026/04/introducing-muse-spark-meta-superintelligence-labs/)
- [TechCrunch：Have your Muse talk to my Muse](https://techcrunch.com/2026/12/22/have-your-muse-talk-to-my-muse-and-well-get-something-on-the-calendar/)
- [もとになった Kurage のニュース動画](https://kurage.exbridge.jp/kuragev.php?id=4f09d45b59784a12#ref=vibeblog-museai)
