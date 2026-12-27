---
title: "Excel の工程表を Plane に取り込む｜API で作業項目を登録するときの、二重登録・日付・1分60回の上限"
emoji: "📅"
type: "tech"
topics: ["plane", "excel", "csv", "python", "プロジェクト管理"]
description: "Excel の工程表を CSV にして、オープンソースのプロジェクト管理 Plane（v1.5.3）へ API で取り込むプログラムを作った記録です。登録する前に全部の行を調べること、管理番号で二重登録を防ぐこと、1分に60回の上限を待って続けること、モジュールが別の呼び出しになること、タイムラインの並び順を説明します。"
seo_title: "Excel の工程表を Plane に取り込む｜CSV と API の使い方"
head_keyword: "工程表 エクセル 取り込み"
og_stat: "Excel工程表を Plane へ"
og_stat_label: "CSV から API で取り込む"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "工程表の「1/4」は、何年の1月4日か。Excel から Plane へ移すプログラムで先に止めたこと"
title_blogger: "Excel の工程表を Plane へ移すプログラムを作った。同じ表を2回実行しても増えないようにする"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

[Plane を日本語で自社サーバーに入れる記事](2026-12-27-plane-nihongo-self-host.html)を書いたあと、次に困るのは、いま使っている Excel の工程表をどう移すかだと考えました。数件なら画面から打てます。何十件もあると、途中でいやになります。

そこで、工程表を CSV で保存して Plane に登録するプログラムを作りました。Plane の Community Edition v1.5.3 で動かし、公式の API だけを使っています。作るときに決めたことと、動かして分かったことを書きます。

[![Excelの工程表をプロジェクト管理へ移す。Kurage の1分動画](https://kurage.exbridge.jp/thumbs/700801ec95f8018b.jpg)](https://kurage.exbridge.jp/kuragev.php?id=700801ec95f8018b#ref=vibeblog-plane-import)

1分ほどの動画でも紹介しています（画像を押すと再生のページが開きます）。

## どの列が、Plane のどこに入るか

![取り込む工程表の見本。管理番号・作業名・状態・担当者・開始日・期限・優先度・分類・区切りの列がある](assets/plane-import-sheet.png)

| Excel の列 | Plane | API の項目 |
| --- | --- | --- |
| 作業名 | 作業項目の名前 | `name` |
| 状態 | 状態 | `state`（ID で渡す） |
| 担当者 | 担当者 | `assignees`（ID の配列） |
| 開始日・期限 | 開始日・期限 | `start_date`・`target_date` |
| 優先度 | 優先度 | `priority`（urgent・high・medium・low・none） |
| 分類 | ラベル | `labels`（ID の配列） |
| 区切り（大工程） | モジュール | 登録したあとに別の呼び出しで入れる |
| 管理番号 | 画面には出ない | `external_id`・`external_source` |

状態も担当者もラベルも、名前ではなく ID で渡します。先に一覧を取り、名前から ID を引く表を作っておきます。

進み具合の％は、入れる欄がありません。0％は未着手、100％は完了、そのあいだは作業中に置き換えることにしました。

## 1件を登録する

プロフィールの画面で個人アクセストークンを作り、`X-API-Key` に付けて送ります。

```python
import json, os, urllib.request

base = os.environ["PLANE_BASE_URL"] + "/api/v1/workspaces/<ワークスペース>/projects/<プロジェクトの ID>/"
item = {
    "name": "材料の手配",
    "start_date": "2027-01-07",
    "target_date": "2027-01-13",
    "priority": "urgent",
    "external_id": "K-002",        # Excel の管理番号
    "external_source": "excel-csv",
}
req = urllib.request.Request(base + "work-items/", method="POST", data=json.dumps(item).encode(),
    headers={"X-API-Key": os.environ["PLANE_API_KEY"], "Content-Type": "application/json"})
print(json.load(urllib.request.urlopen(req))["sequence_id"])
```

これを行の数だけ繰り返せば入ります。ただ、本物の工程表でそのまま流すと、あとの片付けが大変になります。

## 1件でもおかしければ、何も登録しない

50行目で止まると、49件だけが入った状態になります。どこまで入ったかを調べ、消すか続きから入れるかを考えることになります。

それを避けるため、登録の前に全部の行を調べ、直すところが1つでもあれば、何も登録せずに終わるようにしました。わざと間違えた表で、確認だけを実行した画面です。

![確認だけの実行の結果。3行目は状態の名前が無い、4行目は年のない日付、5行目は開始日が期限より後、と行の番号と理由が出ている](assets/plane-import-check.png)

とくに気を付けたのは、「1/7」のような年のない日付です。工程表では見慣れた書き方ですが、年をまたぐ案件だと、どちらの年か分かりません。今年とみなして入れることもできます。しかし間違っていても気づきにくいので、止めて人に直してもらうことにしました。

状態の名前も、表に「進行中」、Plane に「作業中」とあれば止めます。似た名前に当てはめることはしません。

## 同じ表を2回実行しても増えないようにする

作業項目には、外部の番号を付けられます。ここに Excel の管理番号を入れておき、登録の前に、入っている番号の一覧を取って飛ばします。

```text
GET .../work-items/?fields=id,external_id,external_source&per_page=100
```

管理番号のない表では、作業名・開始日・期限から作った値を番号の代わりにしました。3つのうちどれかを変えると、別の作業として入ります。できれば管理番号の列を作ってください。

見本の10件を、先に3件、次に残りの7件と分けて入れました。そのあと同じ命令をもう一度実行しても、1件も増えませんでした。途中で切れたときも、同じ命令で続きから入れられます。

割り切ったところもあります。入れ終わった行は飛ばすだけで、Excel を直して再実行しても Plane は変わりません。両方で直せるようにすると、どちらが正しいか分からなくなるからです。

## 1分に60回で止められる

Plane の API は、1つのトークンにつき1分60回までが初期値です。超えると HTTP 429 が返ります。プログラムは15秒待って同じ操作をやり直します。

作業名と期限だけの130件の表で、2分11秒かかりました。もう一度実行すると、0件の登録で終わりました。

モジュールを使う表は、もっとかかります。モジュールに入れるのは別の呼び出しで、1件につき2回になるためです。モジュール付きの大きな表の時間は測っていません。

## 入れたあと、タイムラインがばらばらに見える

取り込んでタイムラインを開くと、棒の順番がばらばらでした。日付が間違っているのではなく、並び順の初期値が日付ではないためです。「表示」の「並び順」を「開始日」にすると、上から順に並びます。

![Plane のタイムライン。受注内容の確認、加工図の作成、材料の手配、部品の加工、溶接と組み立てが開始日の順に並ぶ](assets/plane-import-timeline.png)

棒を出すには、開始日と期限の両方が要ります。期限だけの作業は、棒になりません。

## 文字コード

Excel の「CSV UTF-8」と、ふつうの「CSV」（Shift_JIS）の両方を読めるようにしました。Shift_JIS のほうは Python では `cp932` で読みます。「①」の入った作業名も、そのまま入りました。

## 確かめていないこと

- Windows と Mac の Excel で保存した CSV（見本の Excel は LibreOffice で CSV にして確かめました）
- Windows でのプログラムの実行（確かめたのは Linux です）
- 130件を超える取り込み

## プログラムと見本

ここで説明したプログラムと、入力の選択肢を付けた Excel の見本は、Plane 日本語導入キットに入っています。部署と案件の分け方、担当者に渡す使い方、困ったときの対応表、AI に頼むときの文面も付けました。

- [工程表と課題管理を自社サーバーで — Plane 日本語導入キット（Kurage App Store・税込5,500円）](https://kappstore.exbridge.jp/app.php?id=e690895923390ca7#ref=vibeblog-plane-import)
- [Excel の工程表を、プロジェクト管理のシステムへ移す手順（X-Direct ブログ）](https://www.exdirect.net/guide/excel-koutei-hyou-ikou-tejun#ref=vibeblog-plane-import)：表の直し方と、社内での切り替え方はこちらに書きました。
- [電子書籍『Plane 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/plane#ref=vibeblog-plane-import)：導入から毎日の使い方、バックアップまで。

キットは非公式のもので、Plane Software, Inc. とは関係ありません。Plane の本体は入っておらず、公式の配布元から取得します。

いまの工程表を移せるか見てほしいという場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=plane&ref=vibeblog-plane-import#form)からどうぞ。
