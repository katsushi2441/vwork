---
title: "Replica Skill とは｜Claudeの11個のスキルを最後まで動かした結果と、日本語で使うときの注意"
title_aixsns: "アプリを手本に自分のシステムを作る Claude 用の11個のスキル「Replica Skill」を、当社の予約システムのデモを手本に最後まで動かしました。23分で70件の試験が通るところまで進みましたが、配置の点は24.5点、日本語の名前の見落としもありました。入れ方と結果、日本語で使うときの注意を書いています。電子書籍『Replica Skillとは』も公開しました。"
title_hatena: "Replica Skill とは｜Claudeの11個のスキルを最後まで動かした結果と日本語での注意"
title_blogger: "Replica Skill Claude Code スキル 使い方 日本語 アプリ 手本 業務システム 内製 電子書籍"
seo_title: "Replica Skill とは｜Claudeのスキル11個の使い方と動かした結果"
head_keyword: "Replica Skill"
description: "Replica Skill は、いまあるアプリを手本に自分のシステムを作る Claude 用の11個のスキルです。入れ方、11個の順番、当社の予約システムのデモを手本に最後まで動かした結果（機能の点98.2・試験70件・不具合11件）、sweep.py や listing.py が日本語の名前を見落とす場面と渡し方を、日本語で説明します。"
tags: [Replica Skill, Claude, Claude Code, スキル, OSS, 業務システム, 内製, 電子書籍]
date: 2026-12-25
layout: default
permalink: /blog/2026-12-25-replica-skill-claude-tsukaikata.html
pickup: [AI開発の進め方]
og_stat: "Replica Skill"
og_stat_label: "Claudeの11個のスキルを最後まで動かした"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

「claude replica skill」と検索して、当社の AI エージェント開発トラッカーに来る方が、12月に入ってから増えています。Replica Skill の説明書は英語だけで、日本語で動かした結果を書いたページは見当たりませんでした。そこで、付属のプログラムまで全部読み、最後まで動かしてみました。

結果を先に書くと、手本を調べてから試験が通るまで23分で進みました。ただし、そのまま仕事に使えるものではなく、付属の確認用のプログラムは、日本語の名前を見落とすことがあります。この記事では、入れ方と順番、動かした結果、日本語で使うときの注意を書きます。

[![予約システムを23分で作ったら名前の漢字が消えた Kurage の1分動画](https://kurage.exbridge.jp/thumbs/f3a8e80ecd5edaa3.jpg)](https://kurage.exbridge.jp/kuragev.php?id=f3a8e80ecd5edaa3#ref=vibeblog-replica-skill)

1分ほどの動画でも紹介しています（画像を押すと再生のページが開きます）。

## Replica Skill とは

[Replica Skill](https://github.com/Jakeschincariol/replica-skill) は、いまあるアプリを手本にして、自分のシステムを作るための Claude 用のスキル集です。スキルというのは、Claude に読ませる作業の手順書のことです。作者は Jake Schincariol で、2026年10月3日に GitHub で公開されました。MITライセンスで、商用でも使えます。当社と作者に関係はありません。

説明書は「どんなアプリでも複製する」という意味の言葉で始まりますが、作り直すのは機能と操作の流れまでです。相手のプログラム、ロゴ、文章、データは使わない決まりになっています。

ここで許されているのは、手順書を使うことです。手本にするアプリをまねてよいという許しではありません。相手の利用規約や、画面のデザインの権利は、別に確かめる必要があります。

## 入れ方

Claude Code なら、次の2行で入ります。Claude Code 2.1.357 で試し、11個とも入ることを確かめました。

<!-- ai-steps -->

```
/plugin marketplace add Jakeschincariol/replica-skill
/plugin install replica-skill@replica-skill
```

この方法だと、呼び出しの名前は `/replica-skill:replica-recon` のように、頭にプラグインの名前が付きます。短い `/replica-recon` で呼びたいときは、フォルダを写します。

```bash
git clone https://github.com/Jakeschincariol/replica-skill.git
mkdir -p ~/.claude/skills
cp -r replica-skill/replica-* ~/.claude/skills/
```

確認用のプログラムを動かすには、Python 3.8 以上が要ります。追加で入れる部品はありません。

<!-- /ai-steps -->

付属のプログラムは6本で、全部読んだ範囲では、外へ通信する命令はありませんでした。付属の試験57件も通っています。ただ、Claude に渡した画面や文章は Anthropic のサービスに送られます。お客様の名前が写った画面は渡さないでください。

## 11個の順番

11個は、前のスキルが書いたファイルを、次のスキルが読む形でつながっています。

| 段階 | スキル |
|---|---|
| 調べて設計する | recon、architect |
| 作る | design、build、backend |
| 確かめて直す | test、diff、entrepreneur |
| 自分のものにして出す | brand、launch、deploy |

中心になるのは、最初の recon が作る `features.csv` という機能の表です。手本の機能を1行ずつ書き、must、should、could の3段階を付けます。要らない機能は `skip` にして理由を残します。作ったあとで足りない機能を数えるのも、この表です。

社内で使うシステムなら、売り出すための launch は要りません。recon だけを使い、いまのアプリのうち自社が使っている機能を書き出すだけでも役に立ちます。

## 動かした結果

手本は、当社の製品 [Kurage 予約の公開デモ](https://proto.exbridge.jp/kreserve/kreserve.php)です。自社の製品なら、規約や権利で迷いません。Claude には自分たちのソースコードを見せず、公開されている画面だけから作らせました。使う技術は、レンタルサーバーで動く PHP と SQLite に変えています。

![日と時刻を選ぶ画面。左が手本の Kurage 予約のデモ、右が Replica Skill で作ったもの](assets/2026-12-25-replica-cmp-time.jpg)

左が手本、右が作ったものです。

| 項目 | 結果 |
|---|---|
| 調べ始めから最後まで | 23分（Claude が動いた時間） |
| 機能の点（parity.py） | 98.2点。必ず要る14機能は全部できた |
| 配置の点（imgdiff.py） | 16枚の平均で24.5点 |
| 試験 | 70件。4回目で全部通った |
| 見つけて直した不具合 | 11件 |

機能の点が98.2でも、配置の点は24.5です。並べると部品の順番はよく似ているのに、点は低く出ました。手本のデモにだけ案内の帯と注意書きがあり、画面全体が下へずれていたためです。見出しの高さをそろえて切り出すと、最初の画面は12.5点から81.4点に上がりました。imgdiff.py は、上下のずれに弱いと分かります。

機能の点のほうも、そのまま信じないほうがよい数字です。「できた」の印を付けるのは、作った Claude 自身です。parity.py は表の印を数えるだけで、アプリは見ていません。

二重の予約は、よくできていました。15人が同時に同じ時刻を押す試験で、通ったのは1件だけです。architect の説明書に「二重予約は画面でなくデータベースの問題」という一文があり、それが設計に入っていました。SQLite には、説明書の例にある排他の決まりが無いので、10分ごとのますの表を作り、主キーで重なりを止めています。

## 名前の漢字が、黙って消えていた

見つかった不具合のうち、日本の会社にいちばん関わるのがこれです。外字や新しく決まった漢字を名前に入れて予約すると、その字だけが何の知らせもなく消えていました。見えない制御文字を取り除く処理が、漢字まで消していたのです。

test のスキルの確認の一覧は、「絵文字とアクセント」までしか挙げていません。名前に外字や旧字を入れる試験と、電話番号に全角の数字を入れる試験は、こちらから頼んで足してください。

## 確認用のプログラムは、日本語を見落とす

6本に日本語を渡してみると、英語なら見つかるものが見つからない場面がありました。

### sweep.py：「、」で区切ると合格になる

`sweep.py` は、手本の名前や色が自分のプログラムに残っていないかを探します。ここで名前を日本語の読点で区切ると、こうなりました。

```
$ python3 replica-brand/sweep.py samples/sweep --avoid くらげ予約、Kurage
Clean. Nothing of the original's name, domain or colours found.
[exit 0]
```

本当は残っています。「くらげ予約、Kurage」という1つの長い名前として探すので、見つからないだけです。終了の値も0、つまり合格になります。

区切りは半角のコンマにします。名前は「くらげ 予約」のように空白を入れて渡すと、空白のあるものも無いものも見つかりました。カタカナ、半角カタカナ、英字は別の名前として並べます。

<!-- ai-steps -->

```bash
python3 replica-brand/sweep.py . --avoid "くらげ 予約,クラゲ 予約,ｸﾗｹﾞ 予約,Kurage"
```

<!-- /ai-steps -->

それでも、Shift_JIS のファイルや「くらげ・予約」のような中黒は見つかりません。

### listing.py：名前のすぐ後に日本語が続くと通る

`listing.py` は、アプリストアに載せる文を調べます。「新しいKurageの予約」という題名は、手本の名前が入っているのに誤り0で通りました。「新しい Kurage の予約」と空白で囲むと見つかります。前後が文字でないことを条件にしていて、かなと漢字も文字に数えるからです。「日本一」「最安」にも注意は出ません。

### parity.py と reviews.py

`parity.py` は、表の印を英語で読みます。「済」と書くと、できていないものとして数えられます。機能の名前に半角のコンマを入れると、列がずれてエラーで止まりました。CSV は UTF-8 で保存します。

`reviews.py` は口コミを不満の種類ごとに分けますが、分類の言葉が英語だけです。日本語の見本12件は1件も分類されませんでした。`themes.json` に日本語の言葉を8つ足すと、9件が分類されています。

## 仕事に使えるか

スキルの基準では「出してよい」に当たる結果でした。それでも、このまま店には出せません。本物のメールを送っていませんし、借りるサーバーでも、スマートフォンの実機でも試していないからです。何時間前まで取り消せるかといった決まりも、Claude が仮の値を入れたままになっています。

似すぎる、という心配も残ります。相手のプログラムも文章も使わず、色と名前を変えても、画面の並び方はよく似ていました。自社の製品が手本だから問題が無いのであって、他社のアプリなら、並べ方から考え直すところです。

役に立つのは、作る前と作ったあとに残る資料だと思います。25行の機能の表と70件の試験は、作ったものを捨てても、買うシステムを選ぶときや、開発会社に頼むときに使えます。

## キットと本

この記事に書いたことを含めて、11個のスキルの中身を日本語で説明し、動かした記録と、まねてよいもの・いけないものの線引き、そのまま貼れる日本語の指示文6本を、電子書籍にまとめました。

![電子書籍『Replica Skillとは』の表紙。題名と4つの柱と、くらげのマスコット](https://www.exdirect.net/mind/pub/replica-skill/cover.jpg)

- [電子書籍『Replica Skillとは』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/replica-skill#ref=vibeblog-replica-skill)：電子版は税込1,100円です。下書きの版から公開しています。MCP に対応していて、Claude Code に読ませると、この本の順番で機能の表を一緒に作れます。
- [紙の本『Replica Skillとは』（X-Direct・受注生産）](https://www.exdirect.net/product/315617#ref=vibeblog-replica-skill)：注文を受けてから作ります。
- [Kurage App Store](https://kappstore.exbridge.jp/#ref=vibeblog-replica-skill)：買い切りでソースコードの付いた業務システムです。一から作るより、買って直すほうが早い場合もあります。
- [AI-IT顧問](https://exbridge.jp/ai-it-komon.html#ref=vibeblog-replica-skill)：何を作り、何を買うかから相談したい愛知県内の会社向けです。
- [Kurage AIエージェント開発トラッカー](https://exbridge.jp/agent/#ref=vibeblog-replica-skill)：GitHub で話題の OSS を毎日集めています。
