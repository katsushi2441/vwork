---
title: "Plane を日本語で自社サーバーに入れる｜v1.5.3 の導入・招待制の設定・時刻のずれ・復元を実測"
emoji: "🗂️"
type: "tech"
topics: ["plane", "プロジェクト管理", "docker", "selfhosted", "oss"]
description: "オープンソースのプロジェクト管理 Plane（v1.5.3）を自社サーバーに入れ、日本語で使えるかを確かめた記録です。初期のままだと招待なしで誰でも登録でき、サイクルは日本時間で1日はみ出し、ページの PDF は日本語が読めません。避け方と、v1.4.1 からの更新、データを全部消してからの復元の結果、Leantime・Vikunja・Planka との選び分けをまとめました。"
seo_title: "Plane を日本語でセルフホスト｜導入・招待制・時刻・復元の実測"
head_keyword: "Plane プロジェクト管理"
og_stat: "Plane を日本語で"
og_stat_label: "自社サーバーで動かすプロジェクト管理"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "招待していない人が、そのまま登録できた。Plane を自社サーバーに入れて最初に閉めたところ"
title_blogger: "Excel の工程表の代わりに Plane を自社サーバーで動かす。日本の会社が先に知っておきたいこと"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

だれが何をいつまでにやるのかを、Excel の表とメールで追っている会社は多いと思います。それを1か所にまとめるオープンソースの1つが Plane です。作業を1件ずつ登録し、一覧、カンバン、カレンダー、ガントチャートで見られます。ライセンスは AGPL-3.0 です。

12月21日に公開された v1.5.3 を動かし、日本の会社で使うときに困るところを確かめました。当社の導入キット [plane-jp](https://github.com/katsushi2441/plane-jp) も、この版に合わせて作り直しました。

[![Excelの工程表をやめて Plane を自社サーバーに。Kurage の1分動画](https://kurage.exbridge.jp/thumbs/b6cbb6c8332e4340.jpg)](https://kurage.exbridge.jp/kuragev.php?id=b6cbb6c8332e4340#ref=vibeblog-plane)

1分ほどの動画でも紹介しています（画像を押すと再生のページが開きます）。

## 結論：先に閉めるところと、直すところがある

| 確かめたこと | 結果 |
| --- | --- |
| 画面の日本語 | 3,939件の文言すべてに日本語。ただし英語が残る場所がある |
| 初期のままの登録 | 招待していない人でも登録できた → 止められる |
| サイクルの期間 | 日本時間で1日はみ出す → 先に直す |
| ページの PDF | 日本語が重なって読めない |
| 通知メール | 英語で、時刻は世界標準時 |
| v1.4.1 からの更新 | 2分14秒。データはそのまま |
| 全部消してからの復元 | 50秒。件数もログインも元どおり |

![Plane の作業項目の一覧。状態・優先度・期限・担当者・ラベルが並ぶ](assets/plane-ja-list.png)

## 入れ方

Docker が動くサーバーで、次の順に実行します。

```bash
git clone https://github.com/katsushi2441/plane-jp.git
cd plane-jp
cp .env.example .env   # URL とメールアドレスを書く
./bin/plane-jp install
./bin/plane-jp start
./bin/plane-jp verify --running
```

`install` は、公式の配布物を取ってきて改ざんがないかを照合し、初期の値のままのパスワードや鍵を、推測できない値に取り替えます。Plane の本体は書き換えません。

12個のコンテナが動き、イメージは合わせて約3GB、メモリは16コアのサーバーで合計2GBほどでした。イメージを取り終えてからの最初の起動は2分30秒です。小さいサーバーでの速さは測っていません。

2026年夏に出した v1.4.1 用のキットは、使っていた `minio/minio` のイメージを取れなくなり、いまは新しく入れられません。v1.5.3 用を使ってください。

## 招待していない人が登録できる

入れたままの Plane で、招待していないメールアドレスを使って登録すると、そのまま通りました。

止めるのは、管理者の画面 `/god-mode/` の Authentication です。「Allow anyone to sign up even without an invite」をオフにします。

![管理者の画面の Authentication。いちばん上のスイッチをオフにしたところ](assets/plane-signup-off.png)

ここで1つはまりました。オフにしてから、**招待した人**にサイトを直接開いて登録してもらうと、同じように「Sign up disabled」と断られます。招待メールのリンクに入っている合言葉で本人を確かめる作りになっていて、リンクから開いた人だけが登録できます。社内には「必ずメールのリンクから」と伝えてください。先に、メールを送れるように設定しておく必要もあります。

## サイクルが1日はみ出す

「1月4日〜15日」のサイクルを作り、中に入った時刻を見ると、日本時間の1月4日 9時0分から1月16日 8時59分まででした。

自分の設定を東京にしていても、プロジェクトのタイムゾーンが別にあり、初期値が UTC だからです。プロジェクトのほうも東京にしてから作ると、0時0分から23時59分までになりました。先に作ったサイクルは、あとから直しても動きません。サイクルを作る前に変えます。

新しいプロジェクトの状態の名前も、Backlog、Todo、In Progress のような英語で始まります。キットの `tools/ja_project.py` で、タイムゾーンと状態の名前をまとめて変えられます。

```bash
export PLANE_BASE_URL=https://plane.example.jp
export PLANE_API_KEY=<個人アクセストークン>
python3 tools/ja_project.py <ワークスペースの URL の名前>          # 確認だけ
python3 tools/ja_project.py <ワークスペースの URL の名前> --apply  # 変える
```

## 日本語で残念なところ

**ページの PDF**：打ち合わせのメモを PDF に書き出すと、日本語の文字が重なって読めませんでした。中身だけなら Markdown の書き出しで日本語のまま取れます。

![書き出した PDF。日本語が重なってつぶれている](assets/plane-page-pdf.png)

**CSV**：担当者やラベルの列が `\u5370\u5237` のような記号になりました。Excel 形式なら日本語のまま読めます。

**通知メール**：文面は英語です。日本時間の朝4時41分の変更が「19:41 PM」と届きました。ソースコードを見ても、受け取る人のタイムゾーンに直す処理はありません。

**画面**：日本語のブラウザで開いても英語で始まり、1人ずつ切り替えます。切り替えたあとも、Work Items や Cycles という見出し、日付、ログインの画面、管理者の画面は英語のままです。

## バックアップは、戻せるところまで

公式の起動用プログラムのバックアップは、動いているデータベースのファイルを写す形で、設定ファイルは含まれていませんでした。設定ファイルの中の鍵がないと、画面で入れたメールのパスワードなどを読み戻せません。

キットでは、データベースの書き出し（`pg_dump`）、添付ファイル、設定ファイルをまとめて取るように作り直しました。バックアップを取り、データを全部消し、別のフォルダに入れ直した Plane へ復元すると、作業項目14件、コメント3件、ページ4件、利用者4人、添付ファイル1件が戻りました。

## AI から使う

公式の MCP サーバー `plane-mcp-server` 0.3.7 を Community Edition につなぐと、作業項目の一覧、作成、更新、検索と、コメントができました。ページの一覧と作成、件数を数える口は、Community Edition にはなく404になります。

## Leantime・Vikunja・Planka との選び分け

- 案件ごとに分担し、期間や成果物で進み具合を見て、議事録も同じ場所に置きたい → Plane
- 作業時間を集計したい → Leantime。Plane の Community Edition には時間の記録がありません
- 個人とチームのやること一覧がほしい → Vikunja
- 板とカードだけで始めたい → Planka

どれも、更新とバックアップを自分たちで続けることが前提です。Plane の v1.5 系は、毎回の版に権限まわりの修正が多く入っています。月に1回、更新を確かめる人を決められない会社は、クラウドのサービスのほうが安全です。

## 確かめていないこと

- 独自ドメインと HTTPS での公開（確かめたのは1台の中の http です）
- 4GB や8GB のサーバーでの速さ、同時に使える人数
- iPhone・Android の実機
- ほかのサービスからの大量の移行

## 導入キットと本

導入キットは GitHub で公開しています。非公式のもので、Plane Software, Inc. とは関係ありません。

[Plane JP Deployment Kit](https://github.com/katsushi2441/plane-jp)

これに、Excel の工程表を取り込むプログラムと見本、部署と案件の分け方の型、担当者に渡す使い方、症状から引ける対応表、AI 用の指示書を足したものを、Kurage App Store に出しました。取り込みは、作業名と期限だけの130件の表で2分11秒、もう一度実行しても増えないことを確かめています。

[工程表と課題管理を自社サーバーで — Plane 日本語導入キット](https://kappstore.exbridge.jp/app.php?id=e690895923390ca7#ref=vibeblog-plane)

取り込みのプログラムの作りは、[Excel の工程表を Plane に取り込む記事](2026-12-27-plane-excel-koutei-hyou-import.html)に書きました。

選び分け、公開前の設定、案件の回し方、困ったときの直し方までは、電子書籍『Plane 入門』にまとめました。Claude Code に読ませて、AI と一緒に進められます。

[![電子書籍『Plane 入門』の表紙](https://www.exdirect.net/mind/pub/plane/cover.jpg)](https://www.exdirect.net/mind/plane#ref=vibeblog-plane)

- [『Plane 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/plane#ref=vibeblog-plane)
- [Excel の工程表をやめて、案件の進み具合を1か所で見たい会社へ（X-Direct ブログ）](https://www.exdirect.net/guide/excel-koutei-hyou-yameru-plane-project-kanri#ref=vibeblog-plane)

自社のサーバーに入れてほしい、いまの表から移せるか見てほしいという場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=plane&ref=vibeblog-plane#form)からどうぞ。
