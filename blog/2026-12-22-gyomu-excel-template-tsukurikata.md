---
title: "業務のエクセル表 テンプレート｜出勤簿・シフト表・タスク管理表・請求書の作り方と、エクセルで回らなくなる目安"
title_aixsns: "請求書・出勤簿・シフト表・タスク管理表など、中小企業の業務で使うエクセルの表を、1業務1ページでまとめた「業務のエクセル表（テンプレートと作り方）」を exbridge.jp に作りました。どのページにも数式入りの xlsx と、列の決め方・使っている数式・法令で決まっていること（出典つき）・エクセルからシステムに替える目安を書いています。紹介の記事です。"
title_hatena: "エクセルの業務の表は、どこで回らなくなるのか（請求書・出勤簿・シフト表のテンプレートと作り方をまとめた話）"
title_blogger: "エクセル テンプレート 業務 請求書 出勤簿 シフト表 タスク管理 見積書 勤怠管理 給与計算 有給管理 顧客管理 日報 入金管理 作り方 中小企業 システム化"
seo_title: "業務のエクセル表 テンプレート｜出勤簿・シフト表・請求書の作り方とシステムに替える目安"
head_keyword: "エクセル テンプレート"
description: "請求書・出勤簿・シフト表・タスク管理表など、中小企業の業務で使うエクセルの表のテンプレート（数式入りの xlsx）と作り方を、1業務1ページでまとめた区画「業務のエクセル表」の紹介です。お金・帳票、勤怠・人、仕事の管理、モノ・台帳の区分ごとに中身を紹介し、エクセルで崩れやすいところ（数式の上書き・複数人の編集・転記・履歴）と、システムに替える目安を書きました。"
tags: [エクセル テンプレート, 出勤簿 テンプレート, シフト表 テンプレート, タスク管理 エクセル, 請求書 テンプレート エクセル, スケジュール表 エクセル, 勤怠管理 エクセル, エクセル管理 限界, 業務システム]
date: 2026-12-22
layout: default
permalink: /blog/2026-12-22-gyomu-excel-template-tsukurikata.html
pickup: [AI経営]
og_stat: "エクセル テンプレート"
og_stat_label: "出勤簿・シフト表・請求書・タスク管理表の作り方"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

業務システムの相談を受けると、ほとんどの会社で、今の仕事はエクセルの表で回っています。請求書、出勤簿、シフト表、売上の台帳。どれも最初は1枚の表で十分に回り、困るのは人や件数が増えてきてからです。

そこで、中小企業の業務でよく使うエクセルの表を、1業務1ページにまとめた区画を exbridge.jp に作りました。

- [業務のエクセル表（テンプレートと作り方）](https://exbridge.jp/excel/#ref=vibeblog-excel-top)

どのページにも、そのまま使える数式入りのエクセル（.xlsx）があり、ダウンロードできます。あわせて、列の決め方、表の中で使っている数式、法令で決まっていること（出典つき）、そしてエクセルで回らなくなってきたときにシステムに替える目安を書いています。この記事では、区画の中身を区分ごとに紹介し、後半でエクセルの表が崩れやすいところと、替えどきの考え方をまとめます。

エクセルの表で崩れやすいところを、Kurage が40秒ほどで話すショート動画でもご覧いただけます。

[![Kurage の驚きのショート動画「合計を手で直さない」。明るい事務所でノートパソコンのエクセルの表と紙の書類を見る担当者の背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/96532ee47534b4e8.jpg)](https://kurage.exbridge.jp/kuragev.php?id=96532ee47534b4e8#ref=vibeblog-excel-short)

![業務のエクセル表（テンプレートと作り方）の一覧ページ。お金・帳票の区分に請求書・見積書・発注書・納品書の表の画像と説明が並んでいる](assets/2026-12-22-excel-template/excel-index-top.png)

## どのページにも同じことを書いています

ページの作りはどの業務も同じです。

- **答え**：どんな表で、何を入れると何が自動で出るのかを最初の2〜3文で
- **表の中身と列の決め方**：シートの構成と、列ごとに何を入れるか
- **使っている数式**：シートに入っている式を、そのまま載せています
- **法令で決まっていること**：法令が関わる業務だけ。e-Gov 法令検索の条文と、国税庁・厚生労働省などの公的な資料だけを出典にしています
- **エクセルで崩れやすいところ**と**システムに替える目安**
- **よくある質問**

表はどれもマクロを使わず、数式だけで動きます。入力する欄は薄い黄色、数式の欄は薄い水色に塗り分け、記入例の行を入れてあります。数式は LibreOffice で再計算して、記入例の値が手で計算した値と合うことを確かめてから置いています。

## お金・帳票

請求書・見積書・発注書・納品書の4つの帳票と、売上・入金・経費・原価を集計する表です。

- [請求書](https://exbridge.jp/excel/seikyusho.html#ref=vibeblog-excel-seikyusho)：明細の行ごとに税率（10%か8%）を入れると、税率ごとの合計と消費税、請求金額が出ます。インボイスに要る登録番号の欄と、軽減税率の対象に付く「※」の印があります
- [見積書](https://exbridge.jp/excel/mitsumorisho.html#ref=vibeblog-excel-mitsumorisho)：計算は請求書と同じなので、受注したら明細をそのまま請求書に写せます。見積日と有効期間から有効期限も出ます
- [発注書（注文書）](https://exbridge.jp/excel/hacchusho.html#ref=vibeblog-excel-hacchusho)：納期・納入場所・検査完了日・支払期日・支払方法の欄があり、取適法（旧 下請法）の対象の取引で、発注のときに示す事項を埋められる並びです
- [納品書](https://exbridge.jp/excel/nouhinsho.html#ref=vibeblog-excel-nouhinsho)：月末にまとめて出す請求書に納品番号を書けば、納品書と請求書を合わせてインボイスの記載事項を満たす使い方ができます
- [売上管理表](https://exbridge.jp/excel/uriage.html#ref=vibeblog-excel-uriage)：売上を1件1行で台帳に入れると、月別と取引先別・区分別の集計が別のシートに出ます
- [入金管理表](https://exbridge.jp/excel/nyukin.html#ref=vibeblog-excel-nyukin)：請求ごとに支払期限と入金を入れると、残高と「入金済・一部入金・未入金・期限超過」の状態が出ます
- [経費精算書](https://exbridge.jp/excel/keihi.html#ref=vibeblog-excel-keihi)：勘定科目ごと・税率ごとの合計と、仮払金を引いた精算額が出ます。登録番号が空いている行には「番号を確認」の印が出ます
- [原価計算表](https://exbridge.jp/excel/genka.html#ref=vibeblog-excel-genka)：材料費・労務費・経費と配賦率から、1個あたりの原価と粗利、目標の粗利率に必要な販売単価が出ます

![入金管理表のシート。請求番号ごとに請求額・支払期限・入金日・入金額が並び、期限を過ぎた2件の行が赤く「期限超過」と出ている](assets/2026-12-22-excel-template/nyukin.png)

## 勤怠・人

出勤簿・シフト表・勤怠管理表・給与計算・有給管理です。労働基準法とその施行規則で決まっていることが多い区分なので、各ページの「法令で決まっていること」に条文の番号と出典を付けています。

- [出勤簿](https://exbridge.jp/excel/shukkinbo.html#ref=vibeblog-excel-shukkinbo)：年と月を入れると日付と曜日が並び、始業・終業・休憩から、労働時間と1日8時間を超えた時間、深夜（22時〜5時）の時間が出ます
- [シフト表](https://exbridge.jp/excel/shift.html#ref=vibeblog-excel-shift)：人ごと・日ごとに早番・中番・遅番などの記号を選ぶと、人ごとの出勤日数と労働時間、日ごとの人数と必要人数との過不足が出ます
- [勤怠管理表](https://exbridge.jp/excel/kintai.html#ref=vibeblog-excel-kintai)：出勤簿との違いは、週40時間を超えた分と、法定休日に働いた分を分けて数えるところです
- [給与計算](https://exbridge.jp/excel/kyuyo.html#ref=vibeblog-excel-kyuyo)：時間外・休日・深夜の割増賃金、総支給額、控除、差引支給額が出て、2枚目で氏名を選ぶとその人の給与明細になります。保険料率や税額のように毎年変わるものは、表に固定で書き込まず入力欄にしています
- [有給管理表](https://exbridge.jp/excel/yukyu.html#ref=vibeblog-excel-yukyu)：残りの日数と、基準日から1年以内に取った日数、年5日まであと何日かが出ます。年次有給休暇管理簿に書く時季・日数・基準日がそろいます

![シフト表のシート。人ごと・日ごとに早・中・遅・休の記号が並び、右に出勤日数と労働時間、下に日ごとの人数が出ている](assets/2026-12-22-excel-template/shift.png)

## 仕事の管理

予定・タスク・進捗・案件・日報・工程・工事の原価です。

- [スケジュール表](https://exbridge.jp/excel/schedule.html#ref=vibeblog-excel-schedule)：月間のカレンダーと、開始時刻と所要時間から各項目の時刻が並ぶタイムスケジュールの2つが入っています
- [タスク管理表](https://exbridge.jp/excel/task.html#ref=vibeblog-excel-task)：期限と完了日から、残り日数と「期限切れ」「今日が期限」の印、担当ごとのまだ完了していない件数が出ます
- [進捗管理表](https://exbridge.jp/excel/shinchoku.html#ref=vibeblog-excel-shinchoku)：基準日の時点で予定ならどこまで進んでいるはずかと遅れを出し、右の線表（ガントチャート）を塗ります
- [案件管理表](https://exbridge.jp/excel/anken.html#ref=vibeblog-excel-anken)：段階を選ぶと確度と加重金額、期日切れ、止まっている日数が出ます
- [日報](https://exbridge.jp/excel/nippo.html#ref=vibeblog-excel-nippo)：作業ごとの開始・終了から、作業時間と案件ごとの時間が出ます
- [工程表](https://exbridge.jp/excel/koutei.html#ref=vibeblog-excel-koutei)：開始日・日数・進捗から、予定の期間と進んだ分の帯が日付の欄に塗られます
- [工事台帳](https://exbridge.jp/excel/kouji-daicho.html#ref=vibeblog-excel-kouji-daicho)：1つの工事を1枚にまとめ、材料費・労務費・外注費・経費の区分ごとの実績と実行予算との差、粗利が出ます

![タスク管理表のシート。タスクごとに担当・優先度・状態・期限が並び、期限を過ぎた2件の行が赤く「期限切れ」と出て、上に状態ごとの件数が出ている](assets/2026-12-22-excel-template/task.png)

## モノ・台帳

棚卸・生産・備品・点検・顧客・名刺の台帳です。

- [棚卸表](https://exbridge.jp/excel/tanaoroshi.html#ref=vibeblog-excel-tanaoroshi)：帳簿の数と数えた数から、差異と「一致」「差異あり」「要再カウント」の判定が出ます。入出庫の記録から現在庫を出す在庫管理表の作り方は、[別の記事](https://exbridge.jp/vibeblog/2026-12-22-zaiko-kanri-excel-hyo-tsukurikata.html#ref=vibeblog-excel-zaiko)に書きました
- [生産管理表](https://exbridge.jp/excel/seisan.html#ref=vibeblog-excel-seisan)：計画数と毎日の良品・不良・作業時間から、達成率・不良率と、残りの稼働日で割った1日の必要数が出ます
- [備品管理表](https://exbridge.jp/excel/bihin.html#ref=vibeblog-excel-bihin)：返却が遅れている備品、現物確認が空いている備品、番号の重複が「注意」の列に出ます
- [始業前点検表](https://exbridge.jp/excel/tenken.html#ref=vibeblog-excel-tenken)：点検項目ごとに ○・×・ー を選ぶと、日ごとの判定と記入漏れ、項目ごとの不良の回数が出ます
- [顧客管理](https://exbridge.jp/excel/kokyaku.html#ref=vibeblog-excel-kokyaku)：顧客台帳と対応履歴から、顧客ごとの最終の対応日と、電話番号やメールが重なっている行が分かります
- [名刺管理](https://exbridge.jp/excel/meishi.html#ref=vibeblog-excel-meishi)：同じ人の名刺の重複と、肩書が変わったときの新しい名刺と古い名刺が分かります

## エクセルの表が崩れやすいところ

ページごとに「エクセルで崩れやすいところ」を書いていますが、並べてみると、業務が違っても崩れ方は似ています。

- **数式の欄を数字で上書きする**：合計が合わないので、その場で正しい数を打ち込んでしまう。見た目は合っていても、そのセルはもう計算されません。請求書なら、明細と合計がずれたまま送ってしまうことがあります
- **複数人が同じファイルを触る**：共有のフォルダに置いたファイルを2人が開くと、片方の保存でもう片方の直しが消えることがあります。担当者ごとに自分のファイルを持つようになると、同じ顧客が別々の台帳に別の表記で載ります
- **前の月のコピーから作る**：請求書や出勤簿を前の月のファイルから作ると、番号の重複や、前の月の値が残ったまま集計することが起きます
- **同じ内容を何度も打つ**：見積書・納品書・請求書を同じ内容で打ち直す、請求書の内容を売上台帳にもう一度打つ、出勤簿の合計を給与計算のソフトに写す。転記のたびに打ち忘れと写し間違いが入ります
- **履歴が残らない**：本人が打つ出勤簿は、あとから書き換えても跡が残りません。工事の追加・変更の金額を請負金額に足して上書きすると、当初の契約からいくら増えたかが分からなくなります
- **ファイルが増える**：人ごと・月ごと・工事ごと・機械ごとにファイルが増え、全体を見るたびにファイルを開いて集計することになります

表の作りで防げるものもあります。区画の表は、数式の欄の色を分け、区分や状態は入力規則の一覧から選ぶようにし、記録は1件1行で足していく作りにしています。それでも、複数人での編集、転記、履歴は、表の作りだけでは解決しきれないところです。どこで崩れやすいかの全体の話は、[エクセル管理の限界](https://exbridge.jp/helpdesk/excel-genkai.html#ref=vibeblog-excel-genkai)にもまとめています。

## システムに替える目安

各ページの最後に「システムに替える目安」を書いています。何人・何件という線は引かず、こういうことが起きていたら考える時期、という書き方にしました。業務をまたいで多いのは次のような状況です。

- 同じ内容を、見積書・納品書・請求書や、売上台帳・給与計算のソフトに何度も打ち直しているとき
- 担当者や拠点が増え、ファイルを集めて確かめるだけで月末の作業が重くなったとき
- いつ誰が何を直したかを残す必要が出てきたとき
- 申請と承認、予定と実績、請求と入金のように、2つの表を突き合わせる作業が毎月あるとき
- その場（現場・倉庫・外出先）で記録できず、入力が後回しになっているとき

1つ当てはまったら必ずシステム、ということではありません。表を少し直すだけで済む場合もあります。ただ、いくつも当てはまるのに表を直し続けているなら、表を直す時間そのものが負担になっていることが多いです。

## システムにするとき

各ページの「◯◯をシステムにするとき」には、その業務に合う当社のシステムを、Kurage App Store に出しているものだけ載せています。たとえば次のようなものです。

- 出勤簿・勤怠管理・シフト表：[勤怠管理システム（顔打刻つき Kurage Kintai）](https://kappstore.exbridge.jp/app.php?id=f0f56c6e4da881be#ref=vibeblog-excel-kintai-kapp)
- 請求書・納品書・入金管理：[請求書ソフトをオンプレミスで・発行から集金まで（kbilling）](https://kappstore.exbridge.jp/app.php?id=15abb025dc2ee4f6#ref=vibeblog-excel-kbilling)
- 見積書・案件管理：[見積り管理システムをオンプレミスで（Kurage Order Desk）](https://kappstore.exbridge.jp/app.php?id=ab68ca1cf490658b#ref=vibeblog-excel-orderdesk)
- 発注書・納品書：[受発注システムをオンプレミスで（Kurage Web Order）](https://kappstore.exbridge.jp/app.php?id=88acc4be142bd444#ref=vibeblog-excel-weborder)
- 経費精算：[経費精算システムをオンプレミスで（Kurage 経費精算）](https://kappstore.exbridge.jp/app.php?id=451bb918b086a41f#ref=vibeblog-excel-keihi-kapp)
- 始業前点検表：[設備点検アプリをオンプレミスで（Kurage 点検）](https://kappstore.exbridge.jp/app.php?id=5fa4d3eefd3be9c8#ref=vibeblog-excel-tenken-kapp)
- 顧客管理・備品管理：[Excel の台帳を社内のWebデータベースに（NocoDB 日本語導入キット）](https://kappstore.exbridge.jp/app.php?id=105556250f6cfa8d#ref=vibeblog-excel-nocodb)

原価計算のように、業務に合う製品がいまの店に無いときは、そう書いています。今のエクセルの表の項目や運用をそのまま引き継いで、自社の業務に合わせたシステムにすることもできます。

- [業務システム開発](https://exbridge.jp/gyomu-system-kaihatsu.html#ref=vibeblog-excel-gyomu)
- [システムのご相談（お問い合わせ）](https://exbridge.jp/contact.php?topic=system#ref=vibeblog-excel-contact)

今お使いのエクセルのファイルをお持ちいただければ、そこから話を始められます。まずは、近い業務のページから表をダウンロードして、今の表と比べてみてください。

- [業務のエクセル表（テンプレートと作り方）の一覧](https://exbridge.jp/excel/#ref=vibeblog-excel-bottom)
