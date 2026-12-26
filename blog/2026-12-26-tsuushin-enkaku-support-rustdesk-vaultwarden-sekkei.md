---
title: "遠隔サポートを仕事にするシステム設計｜RustDeskは相手が承諾するまで映らない形に、Vaultwardenは支援する会社から中身が見えない形に"
title_aixsns: "電話・通信工事会社が、お客様のパソコンの遠隔サポートと、パスワード管理の支援を仕事にするときの土台を、技術の側から書きました。RustDeskで承諾を押すまで画面が映らない設定と、その確かめ方。Vaultwardenの管理画面とバックアップから、支援する会社に何が見えて何が見えないか。毎日の控えと、別の場所に戻す手順までです。シリーズ「AI時代に挑戦すべき新規事業」の49冊目の本のもとになっています。"
title_hatena: "遠隔サポートのシステム設計：RustDeskの承諾の設定と、Vaultwardenで支援する会社に見えるもの・見えないもの"
title_blogger: "遠隔サポート リモートサポート RustDesk 承諾 自社サーバー Vaultwarden パスワード管理 会社 バックアップ 復元 電話工事 LAN工事 サポート詐欺 新規事業 Kurage"
seo_title: "遠隔サポートのシステム設計｜RustDeskの承諾とVaultwardenの見える範囲"
head_keyword: "遠隔サポート RustDesk 承諾"
description: "お客様のパソコンの遠隔サポートと、パスワード管理の支援を仕事にするときのシステムの組み方です。RustDeskで相手が承諾を押すまで画面が映らない設定、窓を閉じてもつながったままになる場面、Vaultwardenの管理画面とバックアップに何が出るか、控えと復元の手順を、閉じたネットワークで動かして確かめたことだけで書いています。"
tags: [遠隔サポート, リモートデスクトップ, RustDesk, Vaultwarden, パスワード管理, バックアップ, AGPL, Docker, 電話・通信工事会社が始める遠隔サポートとパスワード管理の支援, サポート詐欺, 新規事業, Kurage]
date: 2026-12-26
layout: default
permalink: /blog/2026-12-26-tsuushin-enkaku-support-rustdesk-vaultwarden-sekkei.html
pickup: [業務システムの事例]
og_stat: "遠隔サポート"
og_stat_label: "RustDeskとVaultwardenの設計"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

シリーズ「AI時代に挑戦すべき新規事業」の49冊目として、『電話・通信工事会社が始める遠隔サポートとパスワード管理の支援』という電子書籍を書きました。ビジネスフォンや LAN の工事をしている会社が、工事のあとに来る「パソコンのことも聞いていいですか」という電話を、仕事に変えるための本です。

土台は、オープンソースの RustDesk と Vaultwarden です。どちらも当社の製品ではなく、当社が作っているのは日本語で使うための導入キットです。Vaultwarden は Bitwarden のアプリからつながる作りですが、Bitwarden 社とは関係のない別のプロジェクトです。

自社の中で使うだけなら、つながれば終わりです。人の会社に入る仕事にすると、聞かれることが変わります。

- 勝手に見られないのか
- いやになったら、どうやって切るのか
- うちのパスワードは、そちらから見えるのか
- 壊れたとき、戻せるのか

「大丈夫です」と答える前に、動かして確かめました。試験は、外に出られない閉じたネットワークの中で、Linux の RustDesk（クライアント 1.5.3・サーバー 1.1.16）と、Vaultwarden（1.37.5 と 1.38.0）で行っています。Windows・Mac・スマートフォン、本物のインターネット越しは確かめていません。

遠隔サポートの窓を閉じたのに、まだつながっていた。Kurage が1分ほどで話すショート動画でもご覧いただけます。

[![Kurage の驚きのショート動画「閉じても切れてない？」。ガラスのドアの前で待つ作業服の人を背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/4d2d04ff1b3a81fb.jpg)](https://kurage.exbridge.jp/kuragev.php?id=4d2d04ff1b3a81fb#ref=vibeblog-tsuushin-enkaku)

## 承諾を押すまで、映らない

![RustDesk の承諾の窓。つなごうとしている名前「Koujigaisha」と、操作・クリップボード・音などの許可、承諾とキャンセルのボタンが並ぶ。架空の見本](assets/2026-12-26-tsuushin-rustdesk-shoudaku.png)

RustDesk には、つなぐことを許す方法を選ぶ設定（`approve-mode`）があります。パスワード、クリック、そのどちらでもよい、の3つです。ここをクリックだけにします。

```text
[options]
custom-rendezvous-server = 'rd.example.co.jp'
relay-server = 'rd.example.co.jp'
key = '〔配ってよいほうの公開鍵〕'
approve-mode = 'click'
verification-method = 'use-temporary-password'
```

この設定で、お客様役と自社役の2台をつなぎました。画面が映ったかどうかは、お客様役の背景を青く塗って、自社役の画面に青が出たかをプログラムで数えています。

| 試したこと | 結果 |
|---|---|
| つなぎに行っただけ | 自社の側に画面は出ない |
| 承諾を押さずに20秒待つ | 出ない |
| パスワードを付けてつなぐ | 承諾まで出ない |
| キャンセルを押す | つながらない |
| 承諾を押す | 画面が出て、マウスが動く |

3行目を確かめたかったのです。「パスワードを知っていれば承諾を飛ばせる」のなら、相手への説明が変わってしまいます。

![つなぐ側の画面。「リモートコンピューターがあなたのセッション要求を受け入れるまでお待ちください」と出て、背景は真っ黒](assets/2026-12-26-tsuushin-rustdesk-machi.png)

承諾の窓には、キーボードとマウス、クリップボード、音、ファイルなどの印が並びます。キーボードとマウスの許可を外してから承諾すると、見えるけれど動かせない状態になりました。「最初は見るだけにして」と言われたら、この印です。

## 「窓を閉じれば切れます」は、正しくなかった

お客様に渡す紙に、終わり方を書くことになります。はじめは「窓を閉じれば切れます」でよいと思っていました。

閉じられる窓は2つあります。承諾の窓と、RustDesk の本体の窓です。両方を試しました。

- 承諾の窓を×で閉じる：切れた
- 本体の窓を閉じる：**つながったまま**だった

電話の向こうで「閉じました」と言われても、どちらを閉じたのかは分かりません。だから紙には「承諾の窓の『切断』を押してください」とだけ書くことにしました。

もう1つ、つなぐ側の話です。お客様が切断を押すと、自社の画面には「リモートホストによって切断されました」と出ます。操作はできなくなりますが、**最後の絵が、止まったまま残っていました**。映っていたのが給与の一覧なら、切ったあとも見えています。つなぐ側もすぐ窓を閉じる。これは人の決まりにしました。

困ったときだけ RustDesk を開いてもらう形にしたいなら、`allow-only-conn-window-open = 'Y'` があります。これを入れて窓を開けずにおくと、つなぎに行っても承諾の窓すら出ませんでした。

## 中継サーバーは、用途を1つに絞る

中継のサーバーは自社で持てます。気をつける所が2つありました。

1つは、鍵の確かめです。RustDesk のサーバーは、番号を案内する hbbs と、映像を中継する hbbr に分かれています。hbbr は、起動のときに `-k _` を付けないと鍵を確かめません。ログに `Key:` の行が両方から出るかを見てください。

もう1つは、何を通すかです。自社の担当者がお客様を助けるためだけに使うのか、お客様の社員が家から会社に入るのにも使わせるのか。後のほうは、お客様どうしの通信を自社が取り次ぐ形になりそうで、電気通信事業法の届出を考える話になります。総務省のマニュアルに遠隔サポートそのものの例は見つからなかったので、結論は書けません。用途を最初のほうだけに絞り、広げる前に総合通信局へ聞く、という形にしました。

（出典：[総務省 電気通信事業参入マニュアル［追補版］](https://www.soumu.go.jp/main_content/000477428.pdf)）

直近にだれがどこへつなごうとしたかは、サーバーの上で見られます。ただし、再起動すると消えました。正式な記録は人が書き、サーバーのほうは回数を突き合わせるために使います。

## 保管庫は、支援する会社から何が見えるのか

パスワード管理の支援では、Vaultwarden をお客様のサーバーに置き、お客様の社長が組織を作ってオーナーになります。支援する会社が持つのは、管理画面の鍵と、更新や控えのためにサーバーに入る鍵だけです。

この形で、社長役が「ルーターの管理画面（本社）」という項目を1件入れました。そのあと支援する会社の立場で、管理画面とバックアップの中を文字で探しました。

| 探したもの | 管理画面 | バックアップ |
|---|---|---|
| 項目の名前・パスワード・メモ | 出ない | 出ない |
| 利用者の名前 | 見える | そのまま読める |
| 組織の名前・項目の件数 | 見える | 調べていない |

「だれが使っていて、何件あるかは分かります。何が入っているかは分かりません」。お客様への答えは、これになりました。

![Vaultwarden の画面。項目「ルーターの管理画面（本社）」が1件入っている。値は架空](assets/2026-12-26-tsuushin-vaultwarden-hokanko.png)

「絶対に見えない」とは言えません。保管庫の画面はサーバーから届くので、サーバーに入れる人が悪意で画面を差し替えれば、打ち込まれたマスターパスワードを盗む道がありえます。だから、サーバーに入った日としたことを毎回渡す、公式の配布物に手を加えない、お客様がいつでも鍵を止められるようにする、という約束を足しました。

管理画面を使わない時期は、`ADMIN_TOKEN` の行を消して起動し直すと、`/admin` が404になります。鍵を作り直したときは、古い鍵では入れなくなりました。ただし、作り直す前から開いていた管理画面は、時間切れ（初期値20分）まで使えます。担当者が辞めた日に急ぐなら、先に行を消して閉じ、20分たってから新しい鍵で開けるのが確かです。

## 毎日の控えと、戻す手順

控えは、戻せて初めて控えです。次の手順は、Vaultwarden 1.38.0 を動かしたまま控えを取り、別の空の場所に戻して、社長役が自分のパスワードで入り、項目を読めるところまで通しました。

前提は、1つのフォルダーに `docker-compose.yml`・`Caddyfile`・`vaultwarden.env`・`.env` があり、サービスの名前が `vaultwarden`、データの場所が `/data` であることです。

<!-- ai-steps -->
控えを取るスクリプトを、`backup-vw.sh` という名前で置きます。

```bash
#!/bin/sh
# Vaultwarden の毎日の控え（この本の見本）
# 使い方: sh backup-vw.sh <docker-compose.yml のある場所> <控えの置き場所>
set -eu
umask 077
cd "$1"
to="$2/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$to"
# 動いたまま、壊れない写しを作らせる
snap=$(docker compose exec -T vaultwarden /vaultwarden backup 2>&1 | grep -oE 'db_[0-9_]+\.sqlite3' | tail -1)
[ -n "$snap" ] || { echo "写しを作れませんでした"; exit 1; }
docker compose cp vaultwarden:/data "$to/data" >/dev/null
mv "$to/data/$snap" "$to/data/db.sqlite3"
[ ! -e "$to/data/db.sqlite3-wal" ] || mv "$to/data/db.sqlite3-wal" "$to/tsukawanai-wal"
[ ! -e "$to/data/db.sqlite3-shm" ] || mv "$to/data/db.sqlite3-shm" "$to/tsukawanai-shm"
docker compose exec -T vaultwarden rm -f "/data/$snap"
# 設定のファイルも一緒に置く（鍵が入っているので、控えの置き場所を開けられる人を限る）
cp docker-compose.yml Caddyfile vaultwarden.env .env "$to/"
echo "控えを取りました: $to"
```

控えを取ります。1つ目が置いてある場所、2つ目が控えの置き場所です。「控えを取りました」と出れば成功です。

```bash
sh backup-vw.sh /opt/vaultwarden /backup/vaultwarden
```

戻すときは、**別の機械**に、控えの中の設定ファイル4つを置きます。空の入れ物を作り、データを写してから起動します。

```bash
mkdir -p /opt/vaultwarden && cd /opt/vaultwarden
B=/backup/vaultwarden/〔控えの日時〕
cp "$B/docker-compose.yml" "$B/Caddyfile" "$B/vaultwarden.env" "$B/.env" .
docker compose create
docker compose cp "$B/data/." vaultwarden:/data
docker compose up -d
docker compose ps
```

最後に、利用者がブラウザで入り、項目を1つ開きます。ここまで見て終わりです。確かめたら、戻した先のデータは消します。
<!-- /ai-steps -->

動いているデータベースのファイルをそのまま写すと、書きかけの形が写ることがあります。Vaultwarden 自身の `backup` 命令に正しい写しを作らせ、それを `db.sqlite3` の名前にしているのは、そのためです。

`.env` も忘れないでください。保管庫の名前と、管理画面を開いてよい場所が書いてあり、これがないと、データが無事でも起動でつまずきます。

復元の確かめは、支援する会社だけではできません。利用者のパスワードを知らないからです。四半期に1度、お客様と一緒にやる行事にしました。

## 版は、いま新しいものを

Vaultwarden は 2026年12月20日に 1.38.0 が出ています。安全に関わる直しが2件入り、12月からの新しいアプリを使うにもこの版が要ると書かれています。1.37.5 で始めて 1.38.0 に上げ、項目が読めることを確かめました。パスワードの保管庫だけは、置いたままにできません。公開ページを見る担当を決めてください。

（出典：[Vaultwarden 1.38.0 の公開ページ](https://github.com/dani-garcia/vaultwarden/releases/tag/1.38.0)）

## 詐欺と同じ言葉になる仕事

「ソフトを入れてください」「番号を読み上げてください」。本物の遠隔サポートの電話は、サポート詐欺の電話とそっくりです。どんなに設定を固めても、ここは技術では解けません。

本では、**つなぐための電話は、必ずお客様からかけてもらう**と決めました。電話機の横に貼る紙に、担当者の名前と「こちらから『いまからつなぎます』と電話することはありません」と書いておく。名前を騙る人が現れても、お客様が自分で断れます。設定ファイルより、この1枚のほうが効くかもしれません。

（出典：[警察庁 サポート詐欺対策](https://www.npa.go.jp/bureau/cyber/countermeasures/support-fraud.html)・[IPA 遠隔操作を他人に安易に許可しないで](https://www.ipa.go.jp/security/anshin/attention/2020/mgdayori20201125.html)）

## キットと本

- [電子書籍『電話・通信工事会社が始める遠隔サポートとパスワード管理の支援』の紹介ページ（X-Direct Kurage Mind）](https://www.exdirect.net/mind/tsuushin-enkaku-support-shinjigyou#ref=vibeblog-tsuushin-enkaku)：シリーズ「AI時代に挑戦すべき新規事業」の49冊目です。事業計画、承諾と記録の決まり、パスワードを預からない形、確かめておく法律、導入の手順、契約の終わりに外す手順までをまとめました。AI（MCP）にこの本を読ませて、計画の下書きや設置を一緒に進められます。
- RustDesk 日本語導入キット：[商品ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=698fb3cb191d531d#ref=vibeblog-tsuushin-enkaku)・[自社で使うための本](https://www.exdirect.net/mind/rustdesk#ref=vibeblog-tsuushin-enkaku)
- Vaultwarden 日本語導入キット：[商品ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=df2772d5a2620760#ref=vibeblog-tsuushin-enkaku)・[自社で使うための本](https://www.exdirect.net/mind/vaultwarden#ref=vibeblog-tsuushin-enkaku)
- 本の中身の紹介は X-Direct のブログに：[電話・通信工事会社が始める遠隔サポートとパスワード管理の支援（X-Direct ブログ）](https://www.exdirect.net/guide/tsuushin-enkaku-support-shinjigyou)

導入キットは、買った会社の中で使うほか、自社のお客様の会社に設置して運用を支援する仕事にも使えます。キットそのもの（手順書・スクリプト・ひな形・設定）を渡す・売ることはできません。設置を頼みたいときは、[お問い合わせ](https://exbridge.jp/contact.php#ref=vibeblog-tsuushin-enkaku)からご相談ください。
