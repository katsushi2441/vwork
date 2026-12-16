---
title: "ONLYOFFICE の編集画面を自社システムに組み込む｜JWT の署名・保存の受け取り（callbackUrl）・同じ key で古い版が出る罠（10.0.0.1 で実測）"
emoji: "📘"
type: "tech"
topics: ["onlyoffice", "jwt", "docker", "nginx", "mcp"]
description: "Word・Excel・PowerPoint をブラウザで編集できる ONLYOFFICE Docs（10.0.0.1）の編集画面を、社内の Web システムや文書管理に組み込むときのやりとりを確かめた記録です。JWT で署名する設定のいちばん小さい形、保存の知らせ（callbackUrl）で届いた status と返し方、同じ key で別のファイルを開くと中身が前の版になる罠、nginx の X-Forwarded-Host を $host にすると文書が読み込まれない罠をまとめました。電子書籍『ONLYOFFICE 入門』の第5章と第7章から抜き出した内容です。"
seo_title: "ONLYOFFICE の組み込み｜JWT・保存・key の罠を実測"
head_keyword: "ONLYOFFICE 組み込み"
og_stat: "ONLYOFFICE の組み込み"
og_stat_label: "編集画面を自社のシステムに"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "ONLYOFFICE の編集画面を組み込んだら、保存した版を開いたのに中身が前の版だった話（document.key の決まり）"
title_blogger: "社内の文書管理に Word・Excel のブラウザ編集を足したい会社向けに、ONLYOFFICE Docs 10.0.0.1 の組み込みのやりとりを確かめた記録"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

ONLYOFFICE Docs は、Word・Excel・PowerPoint の文書をブラウザで開いて編集できるオープンソースです。単体で使うというより、社内の Web システムや文書管理の画面の中に編集画面を出して使うものなので、導入の山場は組み込みのやりとりです。

当社は ONLYOFFICE Docs 10.0.0.1 を自社のサーバーに立てて確かめた結果を、電子書籍『ONLYOFFICE 入門』にまとめて X-Direct Kurage Mind で出版しました。この記事では、本の第5章と第7章から、組み込みのやりとりと、そこで2回つまずいたところを抜き出して書きます。游明朝やメイリオの文書が韓国語や中国語のフォントで描かれる問題と直し方は、前に書いた[ONLYOFFICE の日本語フォントの記事](https://exbridge.jp/vibeblog/2026-12-16-onlyoffice-nihongo-font-dounyu-kit.html)にあります。

[![『ONLYOFFICE 入門』の表紙。Word・Excel を自社のサーバーで日本語のまま編集する](https://www.exdirect.net/mind/pub/onlyoffice/cover.jpg)](https://www.exdirect.net/mind/onlyoffice#ref=vibeblog-onlyoffice-kumikomi)

同じ key の罠と nginx の罠を、Kurage が1分で話すショート動画にしました。

[![Kurage の驚きのショート動画「保存したのに前の版」。机の上の本と、モニターの前でほっとする人の背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/509a969ace81d042.jpg)](https://kurage.exbridge.jp/kuragev.php?id=509a969ace81d042#ref=vibeblog-onlyoffice-kumikomi)

## やりとりは3つだけ

組み込みのやりとりは、次の3つです。

1. 組み込む側のページが、ONLYOFFICE の `api.js` を読み、文書の URL などの設定を JWT で署名して渡す
2. ONLYOFFICE が、その URL から文書を取りに来る
3. 皆が画面を閉じると、ONLYOFFICE が callbackUrl へ「保存して」と知らせ、保存した版の URL を渡す。組み込む側がそれを取りに行って、自分の置き場に入れる

組み込む側のサーバーで作る設定の、いちばん小さい形は次のとおりです。

```python
cfg = {
    'documentType': 'word',                       # word・cell（Excel）・slide（PowerPoint）・pdf
    'document': {
        'fileType': 'docx',
        'key': '版ごとに変える札',
        'title': '就業規則.docx',
        'url': 'https://社内のシステム/files/123', # ONLYOFFICE のサーバーから取りに行ける URL
    },
    'editorConfig': {
        'lang': 'ja',                              # 画面の言語
        'region': 'ja-JP',                         # 日付・数字・単位の書き方
        'mode': 'edit',                            # 見るだけなら 'view'
        'callbackUrl': 'https://社内のシステム/onlyoffice/callback?file=123',
        'user': {'id': 'u1', 'name': '山田 太郎'},  # 共同編集で出る名前
    },
}
cfg['token'] = jwt.encode(cfg, JWT_SECRET, algorithm='HS256')   # 署名はサーバーの側で
```

ページの側は、`api.js` を読んで、この設定を渡すだけです。

```html
<script src="https://ONLYOFFICE の URL/web-apps/apps/api/documents/api.js"></script>
<div id="editor"></div>
<script>new DocsAPI.DocEditor("editor", 上の cfg を JSON で);</script>
```

署名は必ずサーバーの側で行い、合言葉（JWT の秘密）をブラウザに出さないでください。合言葉が ONLYOFFICE と組み込む側で違うと、設定を受け付けず、文書が開けません（変換の API では `{"error": -8}` が返ります）。

文書の URL と callbackUrl は、ONLYOFFICE のコンテナから届くアドレスにします。`127.0.0.1` や `localhost` は、コンテナの中では ONLYOFFICE 自身のことです。

`lang: ja` にすると、メニューや見出しのスタイル名まで日本語になりました。画面の右下の「English – United States」は文書の文章の言語の表示で、`lang: ja` にしても変わりませんでした。

## 保存の知らせで届いた status

ONLYOFFICE は、編集の状態が変わるたびに、callbackUrl へ JSON を POST します。当社の確かめで届いたのは次の3つでした。

| status | 意味 |
|---|---|
| 1 | 編集を始めた（users に編集中の人） |
| 2 | 皆が閉じた・保存して（url に保存した版の URL）。閉じてから数秒で届いた |
| 4 | 何も変えずに閉じた（保存するものは無い） |

組み込む側は、status 2 のときに `url` から文書を取って自分の置き場に入れ、`{"error":0}` を返します。返さないと、ONLYOFFICE は保存が終わっていないと見なします。

知らせの JWT も必ず確かめます。JWT は本文の `token` か、`Authorization: Bearer` のヘッダーで届き、ヘッダーのときは中身が `payload` の中に入っています。両方を受けるようにして、JWT が無い知らせや合言葉が違う知らせは断ります。当社は、どちらも断れることを確かめました。

先頭に1行打って画面を閉じると、status 1、続いて status 2 が閉じてから数秒で届き、URL から保存版（41,206バイト）を取れました。

![nginx を前に置いた形で、先頭に1行打って保存したところ。画面下に「全ての変更点が保存されました」と出ている](assets/onlyoffice-book-editor-saved.png)

## つまずき1：同じ key で開くと、中身が前の版になる

組み込みでいちばん間違えやすいのが `document.key` です。ONLYOFFICE は key ごとに文書を覚えておき、同じ key で開くと、覚えている版を使います。

当社の確かめでは、同じ key で元の見本を開いて閉じ、15秒後に別のファイル（フォントを置き換えて先頭に1行打って保存した版）を開くと、題名だけ新しく、中身は前に開いた古い版が出ました。フォントは游ゴシックのまま、打った1行も無く、4ページのままです。PDF への変換も、同じ key だと前の結果が返りました。

![同じ key で保存版を開いたのに、題名だけ新しく、中身は前の版（游ゴシック・4ページ）が出たところ](assets/onlyoffice-book-same-key-old-version.png)

決まりは2つです。文書が保存されて中身が変わったら key を変える（文書の番号と保存した日時を組み合わせる、など）。同じ文書を複数の人で同時に編集するときは、皆に同じ key を渡す。2つ目は ONLYOFFICE の仕組みの説明で、複数の人での同時の編集は当社では確かめていません。

## つまずき2：nginx の X-Forwarded-Host を $host にすると、文書が読み込まれない

社内で使うときは、前に nginx を置いて ONLYOFFICE へ転送します。このとき `X-Forwarded-Host` に `$host` を渡したら、ポート番号が落ちて、編集画面の枠は開くのに、文書が灰色の線のまま読み込まれませんでした。callbackUrl には、status 1 のあと status 4（変更なしで閉じた）が届いています。

ポート番号まで含めた `$http_host` に直すと（キットの設定例では下の map で決めています）、開く、打つ、閉じて保存する（status 2、保存版に打った1行）まで通りました。

```nginx
map $http_x_forwarded_host $the_host { default $http_x_forwarded_host; "" $http_host; }  # ポート番号まで含める
map $http_upgrade $proxy_connection { default upgrade; "" close; }

server {
    listen 80;
    client_max_body_size 100m;          # 開ける文書の大きさの上限
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;          # 共同編集は WebSocket を使う
        proxy_set_header Connection $proxy_connection;
        proxy_set_header Host $http_host;
        proxy_set_header X-Forwarded-Host $the_host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

WebSocket の `Upgrade` と `Connection` も通します。共同編集と保存はこれでやりとりします。`proxy_pass` の 8080 は、キットの例で ONLYOFFICE を受けている番号です。当社が確かめたのは HTTP（listen 80）の形で、HTTPS の証明書を付けた形は確かめていません。

## 組み込む側で決めておくこと

ONLYOFFICE は利用者のログインを持っていません。誰が編集でき、誰が見るだけかは、組み込む側が `editorConfig.mode` と `document.permissions` に書きます。`user` に渡した名前が、共同編集の画面に出ます。文書の URL は ONLYOFFICE のサーバーからだけ取れるようにして（社内の網、期限つきの URL など）、誰でも取れる URL にはしません。保存した版の置き場と、古い版を残すかどうかも、組み込む側で決めます。

キットの `scripts/editor_page.py` は、Python と HTML 1枚でこのやりとりを全部やってみせる、いちばん小さな見本です。開くたびに新しい key を作り、保存版を「元の名前_saved_時刻.拡張子」で置きます。自社のシステムの言語（PHP・Java・C# など）に書き移すときの見本にしてください。

## 本を AI に読ませて、一緒に作る

『ONLYOFFICE 入門』は、AI が読める電子書籍です（MCP 対応）。購入すると専用の URL が届き、Claude Code に次の1行で足せます。

```bash
claude mcp add --transport http onlyoffice-book <あなた専用の URL>
```

足したあとは、「この本の手順で ONLYOFFICE を立てて、日本語のフォントを入れて、見本の文書を BIZ UD に置き換えて PDF のフォントを確かめて」のように頼めば、AI が本の該当する章を読んで作業を進めます。ChatGPT や Claude のアプリにも足せます。

本には、組み込みのほかに、日本語のフォントを入れても游明朝が直らない理由と、Windows 10 以降に入っている BIZ UD に文書のフォント名を置き換える直し方、PDF やテキストへの変換、社内の生成AI（gemma4）に文書を読ませる方法、AGPL v3 と Community Edition の範囲も書いています。スクリプトと設定の例は、Kurage App Store の [ONLYOFFICE 日本語導入キット](https://kappstore.exbridge.jp/app.php?id=4f7c71e530006ec5#ref=vibeblog-onlyoffice-kumikomi) にまとめています。

## 本を読む・キットを見る

- 本の紹介ページと目次: [『ONLYOFFICE 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/onlyoffice#ref=vibeblog-onlyoffice-kumikomi)
- 本の中身と、誰に向けた本かの紹介: [ONLYOFFICE 入門（X-Direct ブログ）](https://www.exdirect.net/guide/onlyoffice-nyumon-ebook-word-excel-jisha-server#ref=vibeblog-onlyoffice-kumikomi)
- 導入キットの中身: [ONLYOFFICE 日本語導入キット（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=4f7c71e530006ec5#ref=vibeblog-onlyoffice-kumikomi)
- キットを作るときに確かめたこと: [ONLYOFFICE の日本語フォントの罠と直し方の記録](https://exbridge.jp/vibeblog/2026-12-16-onlyoffice-nihongo-font-dounyu-kit.html)

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-onlyoffice)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

ONLYOFFICE を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-onlyoffice)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
