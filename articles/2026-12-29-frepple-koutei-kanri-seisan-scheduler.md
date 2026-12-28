---
title: "frePPLe で工程管理・生産スケジューラを作る｜オープンソースの生産計画を API でつないで材料の手配まで出す"
emoji: "🏭"
type: "tech"
topics: ["frepple", "生産管理", "生産スケジューラ", "docker", "oss"]
description: "オープンソースの生産計画 frePPLe（Community Edition 10.0）を Docker で動かし、自社の工程管理システムから REST API でつないだ記録です。受注・工程・機械・材料の入れ方、計画の走らせ方、発注の案の読み方と、1回 66 秒かかった組み直しを 15 秒にした手順、交替勤務の入れ方でつまずいた所をまとめました。"
seo_title: "frePPLe で工程管理・生産スケジューラ｜API でつなぐ手順と実測"
head_keyword: "frePPLe 工程管理"
og_stat: "frePPLe で工程管理"
og_stat_label: "オープンソースの生産スケジューラを API でつなぐ"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "組み直しに 66 秒。オープンソースの生産計画 frePPLe を自社のシステムからつないで、15 秒にするまで"
title_blogger: "材料が足りない受注を、いつ・いくつ発注すれば間に合うか。frePPLe に見立てさせる"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

受注生産の工場の計画は、機械が空いているかだけでは決まりません。紙が入るのは来週の火曜、という受注を月曜に印刷機へ置いても、刷れないからです。

「いつ、どの材料が、どの受注の分として入るか」を計算してくれるオープンソースが frePPLe です。当社の工程管理システム Kurage Factory Desk から、frePPLe Community Edition 10.0 を API でつなぎました。その手順と、つまずいた所を書きます。

[![Kurage のショート動画「Excelの工程表を手で組み直さない」。工場で計画の札を動かす場面を背景に、大きな見出しと、右下に話す Kurage のサムネイル](https://kurage.exbridge.jp/thumbs/572392215185788a.jpg)](https://kurage.exbridge.jp/kuragev.php?id=572392215185788a#ref=vibeblog-frepple)

1分ほどの動画でも紹介しています（画像を押すと再生のページが開きます）。

## frePPLe が出してくれるもの

frePPLe は、受注・工程・機械・材料を入れると、次のものを計算します。

- 工程ごとの、始まりと終わりの時刻
- 足りない材料の発注の案（いつ発注して、いつ入るか、いくつか）
- その発注が、どの受注の分か
- 遅れる受注と、遅れる理由（材料か、製造の時間か）

Community Edition は MIT ライセンスで配られています。Web の画面もありますが、今回は画面を使わず、計算だけを API で呼んでいます。現場の人が見るのは当社のシステムの画面です。

![Kurage Factory Desk の「材料の手配」の画面。材料の過不足、frePPLe が出した発注の案、入荷の予定が並ぶ](assets/kfactorydesk-procurement.png)

上の「発注の案」が frePPLe の計算の結果です。コートボール 350g が 12,100 枚足りないので、発注の最小の単位に丸めて 13,000 枚、1月8日に発注すれば 12日に入る、どの受注の分か、までが出ています（データは架空の紙器の工場のものです）。

## Docker で動かす

frePPLe と PostgreSQL の2つを動かします。入口は自分のサーバーの中（127.0.0.1）だけに出します。

```yaml
services:
  db:
    image: postgres:17
    command: postgres -c max_connections=300
    environment:
      POSTGRES_USER: frepple
      POSTGRES_PASSWORD: ${FREPPLE_DB_PASSWORD}
  frepple:
    image: ghcr.io/frepple/frepple-community:latest
    depends_on: [db]
    environment:
      POSTGRES_HOST: db
      POSTGRES_USER: frepple
      POSTGRES_PASSWORD: ${FREPPLE_DB_PASSWORD}
      FREPPLE_TIME_ZONE: Asia/Tokyo
    ports:
      - "127.0.0.1:18410:80"
```

動かしたら、先に2つ直します。

- 管理者のはじめのパスワードを変える
- `/etc/frepple/djangosettings.py` の SECRET_KEY を、自分で作った乱数に変える（配られているイメージの既定の値のままにしない）

`max_connections=300` は、あとで書く失敗から足したものです。

## 言葉の対応

frePPLe の言葉は、工場の言葉と次のように対応します。

| 工場の言葉 | frePPLe |
| --- | --- |
| 受注 | demand |
| 工程 | operation（並びは routing） |
| 機械 | resource |
| 稼働の時間・休み | calendar と calendarbucket |
| 材料の在庫 | buffer |
| 仕入先と入るまでの日数 | itemsupplier |
| 入荷の予定・発注の案 | purchaseorder |

当社のシステムは、表の呼び方をはじめから frePPLe にそろえて作りました。あとでつなぐときに、読みかえが要りません。

## API で入れて、計画を走らせて、受け取る

流れは3つです。

```
POST /api/input/<種類>/           … 受注・工程・機械・材料を入れる
POST /execute/api/runplan/?constraint=capa,mfg_lt,po_lt&plantype=1&env=supply
                                  … 計画を走らせる（タスクの番号が返る）
GET  /execute/api/status/?id=<番号> … 終わるまで聞く
GET  /api/input/workorder/?format=json     … 工程ごとの計画を読む
GET  /api/input/purchaseorder/?format=json … 発注の案を読む
```

`constraint` の `capa` は機械の能力、`mfg_lt` は製造にかかる時間、`po_lt` は仕入先の日数を守らせる指定です。

発注の案は、`status` が `proposed` の purchaseorder として返ります。`plan.pegging` に、どの受注の分かが入っています。

受け取った計画は、本体の側で前の計画と比べ、動いた工程を記録に残します。どのエンジンで組んだかも残ります。

![組み直しの記録の画面。いつ・だれが・理由・エンジン（frePPLe、OR-Tools、frePPLe＋OR-Tools）・動いた工程の数・遅れる受注の数が並ぶ](assets/kfactorydesk-plan-runs.png)

## 実際に詰まった所

説明書どおりにいかなかった所を、実測のまま並べます。frePPLe 10.0 での話です。

**工程の並びを先に入れないと、工程が入らない。** 受注ごとに routing（並び）を作り、その子として operation を入れます。順番が逆だと受け付けません。

**機械の割り当ては、まとめて送ると重複と判定される。** operationresource は1件ずつ送りました。

**まとめての PUT は、あるものの上書きだけ。** 無いものは作りません。新しく作るのは POST です。

**入荷の予定は、API の POST では作れなかった。** `status=confirmed` の purchaseorder を POST すると 500 が返ります。CSV を `/execute/uploadtofolder/0/` に上げ、`/execute/api/importfromfolder/` のタスクで入れました。この道だと時刻は落ちて日付だけになります。

**在庫は上書きできない。** buffer は PATCH が 500、PUT が 404 でした。消して作り直します。

**「この時刻より前に始めさせない」は、稼働の時間で数える。** 工程の fence を暦の時間で渡すと、夜と休みの分だけ遅くなりました。

**同じ calendar に、priority が同じ区切りは2つ入らない。** 日勤だけなら気づきません。日勤と夕勤の2交替を入れたときに、2つ目が重複のエラーで落ちました。交替ごとに priority を 10、11、12 と変えると入ります。夜勤（22時から翌朝6時）は、22時〜24時と0時〜6時の2つに分けて入れます。

![打抜機に3交替の稼働を付けた計画ボード。横軸が24時間に広がり、ほかの機械が動いていない時間は灰色になっている](assets/kfactorydesk-shift.png)

**接続が足りなくなる。** 全部を送り直す処理が続いたときに、PostgreSQL が「too many clients already」を返しました。既定の 100 を 300 に上げています。

**時刻に秒の端数が付く。** 返ってくる工程の時刻に、数十秒の端数が付くことがあります。分で管理している側とそのまま混ぜると、前の工程の終わりより次の工程の始まりが 21 秒早い、という計画になりました。受け取るときに、始まりは切り捨て、終わりは切り上げで分にそろえています。

## 66 秒を 15 秒にする

見本の受注 16 件（工程 69 件）で、はじめは1回の組み直しに 66 秒かかりました。内訳を測ると、39 秒はデータを送る 86 回の要求でした。1回 0.44 秒です。

原因は、frePPLe がユーザー名とパスワードを要求のたびに確かめ直すことでした。

frePPLe の SECRET_KEY で署名したトークン（JWT・HS256）を付けると、1回 0.01 秒になります。

```php
$b = fn (string $v) => rtrim(strtr(base64_encode($v), '+/', '-_'), '=');
$head = $b(json_encode(['alg' => 'HS256', 'typ' => 'JWT']))
    .'.'.$b(json_encode(['exp' => time() + 600, 'user' => $user]));
$jwt = $head.'.'.$b(hash_hmac('sha256', $head, $secret, true));

Http::withToken($jwt)->withHeaders([
    'Cookie' => 'csrftoken='.$csrf,
    'X-CSRFToken' => $csrf,
]);
```

トークンで通すと、書き込みに CSRF の印が要ります（無いと「CSRF cookie not set」で断られます）。同じ値をクッキーとヘッダーの両方に付けます。

SECRET_KEY を持つ者は、frePPLe のどのユーザーにもなれます。置くのは本体の設定ファイルだけにして、読める人をしぼります。

次に、毎回ぜんぶ空にして入れ直すのをやめました。前に送った中身の控えを持ち、違う所だけを消して入れ直します。空にするタスク（6 秒）と、入荷の予定の取り込み（5 秒）が、変わっていなければ要らなくなります。

もう1つ、設定の `plan.webservice` を false にしました。計画を frePPLe の中に常駐させない指定で、計画のタスクが 17 秒から 11 秒になります。

| 段階 | 1回の組み直し |
| --- | --- |
| はじめ | 66 秒 |
| トークンで通す | 約 30 秒 |
| 変わった分だけ送る・常駐させない | 約 15 秒 |

残りの 15 秒は、ほぼ frePPLe がタスクごとにプログラムを起動する時間です。計画の計算そのものは 3 秒でした。

## frePPLe に向いていること、ほかに任せたこと

つないでみて、frePPLe にいちばん向いているのは材料でした。在庫、入荷の予定、仕入先の日数、発注の最小の数と単位から、「どの受注が、どの在庫・入荷・発注を使うか」を出すところです。

一方で、ガントの帯を1本つかんで動かし、まわりをすぐ組み直す、という使い方には、1回 15 秒は長すぎます。段取り替えを減らす並べかえや、代わりの機械への振り分けも、当社のつなぎ方では frePPLe に渡していません。

そこで、材料の見立ては frePPLe、機械の上の順番は OR-Tools、と分けました。材料に関わる中身が前と同じなら frePPLe を呼ばず、前の見立てを使います。手直しのあとの組み直しは、見本で 0.6 秒ほどです。

![Kurage Factory Desk の計画ボード。機械ごとの行に工程の帯が並び、下に人・金型の行がある](assets/kfactorydesk-plan-board.png)

OR-Tools の側の式は、[OR-Tools（CP-SAT）で工程管理・生産スケジューラを作る記事](2026-12-29-or-tools-cp-sat-koutei-kanri-scheduler.html)に書きました。

## できないこと・確かめていないこと

- 実測は見本の受注 16 件です。受注が千件を超える規模では、まだ測っていません
- 入荷の予定は日付までです。午前に入るか午後に入るかは渡せていません
- frePPLe だけで組むと、休みの日は丸ごと止まります。休みの日の朝まで続く夜勤は、当社の本体の稼働と少し違う計画になります
- 空にした直後の計画が「Sanity check on the database」で失敗することがありました。もう一度走らせると通ります

## ソースコードとデモ

つなぐ部分のコード（`app/app/Services/FreppleEngine.php`）と、動かすための `frepple/docker-compose.yml` は、GitHub で公開しています。非公式のもので、frePPLe の開発元とは関係ありません。

- [Kurage Factory Desk（GitHub・MIT）](https://github.com/katsushi2441/kfactorydesk)
- [Kurage Factory Desk のデモ](https://proto.exbridge.jp/kfactorydesk/#ref=vibeblog-frepple)（架空の紙器の工場。「材料の手配」で発注の案が見られます）
- [Kurage Factory Desk（Kurage App Store・導入の手順書つき）](https://kappstore.exbridge.jp/app.php?id=510d8b6ef7d9ed68#ref=vibeblog-frepple)
- [何ができるか・どんな工場に向くか（X-Direct ブログ）](https://www.exdirect.net/guide/seisan-kanri-system-jisha-server-kurage-factory-desk#ref=vibeblog-frepple)

自社の工場の計画に使えるか見てほしい、いまの生産管理のデータからつなげるか知りたい、という場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=frepple&ref=vibeblog-frepple#form)からどうぞ。
