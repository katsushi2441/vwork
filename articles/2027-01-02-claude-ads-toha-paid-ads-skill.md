---
title: "claude-ads とは｜Claude Code で広告アカウントを監査するスキル、既定は読むだけで変更は承認のあと"
emoji: "📊"
type: "tech"
topics: ["claudeads", "claudecode", "google広告", "meta広告", "skills"]
description: "claude-ads は、Claude Code などで Google 広告や Meta 広告のアカウントを監査する MIT ライセンスのオープンソースのスキルです。12の広告の場を3段に分けて扱う考え方、/ads audit などのコマンド、入れ方、既定では読むだけで、変更には承認や元に戻す道が要る作り、v3.0.0 で paid-ads に名前が変わった点、同じ名前の別のリポジトリや Anthropic の「Claude に広告は入れない」という話との違いを、GitHub の公式の説明から整理しました。"
seo_title: "claude-ads とは｜Claude Code の広告監査スキルを整理"
head_keyword: "claude-ads"
og_stat: "claude-ads"
og_stat_label: "Claude Code で広告アカウントを監査する"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "claude-ads は広告の設定を勝手に変えない。Claude Code の広告監査スキルが「読むだけ」を既定にしている理由"
title_blogger: "claude-ads claude ads paid-ads Claude Code スキル Google広告 Meta広告 監査 /ads audit 読むだけ 承認 MIT"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「claude ads」という言葉で当社のサイトに来てくださる方がいました。入口は、当社の OSS の一覧にある [claude-ads のページ](https://kurage.exbridge.jp/oss/claude-ads/)です。ただ、調べ直してみると、この名前にはいくつか別のものが重なっていて、探している方が何を知りたいのかによって、答えが違います。

この記事では、その中でいちばん多く使われている [AgriciDaniel/claude-ads](https://github.com/AgriciDaniel/claude-ads) を中心に、GitHub の公式の説明から中身を整理し、最後に同じ名前の別のものとの違いを書きます。当社ではまだ、このスキルを実際の広告アカウントにつないで試していません。

[![Kurage のショート動画「claude-ads とは」。夜の机の上の紙を光が1枚ずつ照らす場面を背景に、大きな見出しと、右下に話す Kurage のサムネイル](https://kurage.exbridge.jp/thumbs/f38aae810569dd85.jpg)](https://kurage.exbridge.jp/kuragev.php?id=f38aae810569dd85#ref=vibeblog-claudeads)

1分弱のショート動画でも、要点を紹介しています。

## claude-ads とは

claude-ads は、Claude Code、Codex、claude.ai など、エージェントのスキルを読み込める環境で使う、有料広告の運用のためのスキル（プラグイン）です。広告アカウントから書き出したデータや API のデータを渡すと、無駄な出費、予算の配分、広告費に対する売上の割合などを、決まった手順で点検します。ライセンスは MIT です。

2026年12月2日の v3.0.0 で、プラグインとしての名前が「Claude Ads」から「paid-ads」に変わりました。リポジトリの名前は claude-ads のままなので、検索では両方の名前が出てきます。

## 12の広告の場を、3段に分けて扱う

対象は、Google、Meta、YouTube、LinkedIn、TikTok、Microsoft、Apple、Amazon、Reddit、Pinterest、Snapchat、X の12です。ただし、全部を同じ深さで見るわけではありません。

- 1段目（点数を付ける）：Google 広告と Meta 広告。点検の項目がそろっていて、点数まで出します
- 2段目（点数は付けない）：TikTok、LinkedIn、Microsoft、YouTube、Reddit、Pinterest、Snapchat、Apple、Amazon。見つかったことと、どこまで調べられたかを示します
- 3段目（点数は付けない）：X 広告。助言と、足りない根拠を示すだけです

点数は、根拠になるデータが6割以上そろったときだけ出す、と書かれています。各項目の結果は「合格」「不合格」「分からない」「当てはまらない」のどれかで返ります。データが足りないところを、それらしい点数で埋めない作りです。広告の管理画面が出す「最適化スコア」は、アカウントの健康の度合いではなく、広告の会社側の都合の数字として扱う、とも書かれています。

## 主なコマンド

プラグインとして入れたときは `/paid-ads:ads`、単体で入れたときは `/ads` で始めます。主なものを挙げます。

| コマンド | すること |
|---|---|
| `/ads setup` | お客様、アカウント、目標、守る線（上限など）を保存する |
| `/ads audit` | 監査する（`/ads google`、`/ads meta` のように場を絞れる） |
| `/ads math` | 広告費に対する売上の割合、獲得の単価、損益分岐などを計算する |
| `/ads plan`・`/ads create` | 計画を立てる、広告の案を作る |
| `/ads launch --draft`・`/ads optimize --draft` | 出稿や改善の案を、下書きとして作る |
| `/ads report` | Markdown、HTML、PDF で報告書を作る |

## 既定は読むだけ、変更は承認のあと

このスキルでいちばん大事だと思ったのは、広告アカウントへの変更の扱いです。既定では読むだけで、実際の設定を変えるには、次の条件が全部そろっていなければなりません。

- その変更の機能が有効になっている
- 変える対象の ID がはっきり指定されている
- 変える前と後の差と、影響が及ぶ範囲が示されている
- 決められた上限の中で、持ち主の承認がある
- 同じ変更が二重にかからないこと、変えたあとの確かめ、記録が用意されている
- 元に戻す道がある

AI に広告を任せるとき、いちばん怖いのは、予算や入札を勝手に大きく変えられることです。claude-ads は、点検と案づくりは AI に任せ、変えるのは人が承認したものだけ、という線を作りの中に入れています。

## 入れ方

公式の説明にある入れ方は次のとおりです。動かすには、Python の 3.11 から 3.13 が使われます。

```bash
# Claude Code の中で
/plugin install paid-ads --marketplace agricidaniel/claude-ads

# ターミナルから
claude plugin install paid-ads --marketplace agricidaniel/claude-ads

# 単体で入れる場合
git clone https://github.com/AgriciDaniel/claude-ads.git
cd claude-ads
bash install.sh --source=local
```

v2 を使っていた人は、先に `claude plugin marketplace update ai-marketing-hub-claude-ads` を実行するように書かれています。Mac で PDF の報告書を作るには、`brew install pango` も要ります。

## 同じ名前の別のもの

「claude ads」で調べたときに混ざりやすいものが、2つあります。

1つ目は、同じ claude-ads という名前の別のリポジトリ（[soyenriquerocha/claude-ads](https://github.com/soyenriquerocha/claude-ads)）です。こちらも Claude Code 向けの広告の監査と最適化のスキルで、Google、Meta、TikTok、LinkedIn、Microsoft、Apple、YouTube を対象にし、直近30日の各社の変更を取り込む `/ads update` を持っています。当社の [OSS の一覧のページ](https://kurage.exbridge.jp/oss/claude-ads/)で紹介しているのは、こちらのほうです。作者も中身も別なので、入れるときはリポジトリの持ち主の名前を確かめてください。

2つ目は、Claude そのものの広告の話です。Anthropic は2026年2月4日の「[Claude is a space to think](https://www.anthropic.com/news/claude-is-a-space-to-think)」で、Claude との会話に広告やスポンサーのリンクは入れず、Claude の答えが広告主に左右されることもない、と表明しました。同じ時期のスーパーボウルのテレビ広告も話題になりました。「claude ads」で、Claude に広告が出るのかを調べている方が探しているのは、こちらの話です。

## 自社で広告を見直すときに

claude-ads のように、AI に点検と案づくりをさせ、変更は人が承認する、という分け方は、中小の会社が自社で広告を見直すときにもそのまま使えます。当社は、Google 広告の検索語句のデータから除外する言葉の候補を出し、人が確かめてから管理画面で変える、という手順を、電子書籍『[AI駆動 Google広告を自社で見直す方法](https://www.exdirect.net/mind/koukoku-minaoshi#ref=vibeblog-claudeads)』と、それを毎朝自動で回す [Kurage 広告AI分析](https://kappstore.exbridge.jp/app.php?id=12ae317340f91d51#ref=vibeblog-claudeads)にまとめています。技術的な中身は「[Google広告の検索語句から除外キーワードを決める](https://exbridge.jp/vibeblog/2026-12-30-koukoku-minaoshi.html)」に書きました。

- [AgriciDaniel/claude-ads（GitHub）](https://github.com/AgriciDaniel/claude-ads)
- [soyenriquerocha/claude-ads（GitHub）](https://github.com/soyenriquerocha/claude-ads)
- [Claude is a space to think（Anthropic）](https://www.anthropic.com/news/claude-is-a-space-to-think)
- [claude-ads の日本語ガイド（Kurage の OSS の一覧）](https://kurage.exbridge.jp/oss/claude-ads/)
