---
title: "Excalidraw 入門｜手書き風ホワイトボードを自社サーバーに立て、共同編集と共有リンクを社外に出さずに使う本"
emoji: "📘"
type: "tech"
topics: ["excalidraw", "電子書籍", "oss", "ホワイトボード", "mcp"]
description: "手書き風のホワイトボード「Excalidraw」を自社のサーバーに Docker で立て、会議や設計の図を社外のクラウドに出さずに、共同編集と共有リンクを社内で使えるようにするまでを解説した電子書籍『Excalidraw 入門』の紹介です。通信193件のうち社外へ届くものを0件にし、日本語の訳を598項目すべてにした手順を確かめて書いています。"
seo_title: "Excalidraw 入門｜自社サーバーで共同編集と日本語"
head_keyword: "excalidraw 入門"
og_stat: "Excalidraw 入門"
og_stat_label: "社外への通信0件・日本語100%"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。『Excalidraw 入門 ホワイトボードを自社サーバーで（導入・共同編集・共有リンクを社内に）』を、当社の電子書籍の販売サイト X-Direct Kurage Mind で出版しました。会議のメモや設計の図、業務の流れの図を、社外のクラウドに出さずに社内で描いて共有したい会社の、情報システムの担当、総務、開発や現場のリーダーの方に向けて書いた本です。

[![『Excalidraw 入門』の表紙](https://www.exdirect.net/mind/pub/excalidraw/cover.jpg)](https://www.exdirect.net/mind/excalidraw#ref=vibeblog-excalidraw)

## Excalidraw とは

Excalidraw は、ブラウザで開くとすぐに四角や矢印や文字を描ける、手書き風のホワイトボードのオープンソースです。線が少し揺れた見た目になるので、打ち合わせの途中で構成図や業務の流れをさっと描き、皆で直しながら話を進める場面に向いています。2人以上で同時に描いたり、読み取り用のリンクで見せたりもできます。ライセンスは MIT です。

本に書いたことは、当社が2026年12月3日に Ubuntu 22.04・Docker Compose v2.39 のサーバーで Excalidraw を立てて確かめた記録と、それをもとに作った導入キットの手順書にもとづいています。画面は公式の `excalidraw/excalidraw:latest`、共同編集の中継は `excalidraw/excalidraw-room:latest`、共有リンクの保存先は有志の `alswl/excalidraw-storage-backend:v2023.11.11` と `redis:7-alpine` で、4つ合わせて待機中のメモリは約125MB でした。

## この本で書いたこと

第1章で、公式のイメージのまま立てると何が起きるかと、自社に立てると何が変わり何ができなくなるかを説明します。第2章でサーバー、社員が開く URL と HTTPS、図をどこに残すかを決め、第3章でキットの設定を置いて起動し、健全性チェックを流します。この本でいちばん大事なのが第4章の社外に出さない設定と HTTPS で、第5章が日本語、第6章が共同編集と共有リンク、第7章が社内での使い方の決まり、第8章が運用、第9章が困ったときの逆引き、第10章が AI に頼む方法です。

本の中で確かめたことのうち、とくに知っておいてほしいものを挙げます。

- 公式のイメージのまま立てると、共有リンクの図は `json.excalidraw.com` へ、共同編集は Excalidraw 社の中継と Firebase へ向かい、画面を開いただけでも書体の配信元7件と解析1件に通信しようとしていました。宛先は画面に埋め込まれていて、環境変数では変えられません。
- キットでは、起動のたびに宛先を自社の URL に書き換える、Content-Security-Policy でブラウザに画面と同じ URL 以外への通信を止めさせる、社内のネットワークと VPN からだけ開く、の3段で止めています。日本語の入力・書き出し・2人での共同編集・画像・共有リンクまで一通り操作して記録した通信193件のうち、社外へ届いたものは0件で、Firebase へ送ろうとした19件はすべて CSP で止まりました。
- 公式の日本語の訳は598項目中471項目（78.8%）で、言語の一覧に出る基準の85%に届かず、日本語のブラウザでも英語で開きます。足りない127項目の訳を足すと、598項目すべてが日本語になり、最初から日本語で開くようになりました。
- 共同編集と共有リンクはブラウザの暗号機能を使うので、HTTPS か localhost でないと動きません。`http://IP` で開くと、「セッションを開始する」を押しても何も起きず、エラーも出ませんでした。当社は Caddy（`tls internal`）を前に置いて動くことを確かめています。
- 社外に出さないために Firebase を止めているので、共同編集の最中に貼った画像は相手に灰色の仮の絵で届き、全員が部屋を出ると部屋の図はサーバーに残りません。本では、残す図をファイルで共有フォルダに置く決まりと、名前の付け方、部品集の配り方を説明しています。
- バックアップの確かめでは、共有リンクの図4件を取ったあと redis を全部消して開けなくなることを見てから戻し、同じリンクが開いて中身の SHA-256 も消す前と同じになることを確かめました。
- キットを作る途中で、書体の予備の配信元の URL を相対の URL に書き換えたために、画像の書き出しの画面を開いた瞬間に画面ごと止まる穴も踏みました。絶対の URL にして直した経緯を、イメージの更新で書き換えを足すときの注意として書いています。

ブラウザでの確かめは、日本語に設定したヘッドレスの Chromium で行いました。実際の Windows や macOS の日本語入力、Chrome 以外のブラウザ、スマホ、nginx の例、Basic 認証は確かめていない、と本に書き分けています。

## AI に読ませて、一緒に導入する

この本は、AI が読める電子書籍です（MCP 対応）。購入すると、あなた専用の URL が届きます。Claude Code を使っている方は、次の1行でこの本を足せます。

```bash
claude mcp add --transport http excalidraw-book <あなた専用の URL>
```

足したあとは、たとえば「この本の手順で Excalidraw を立てて、HTTPS を付けて、毎日のバックアップも登録して」と頼めば、AI が本の該当する章を読み、説明しながら作業を進めます。ただし、Chrome の開発者ツールで社外への通信が無いこと、2台のパソコンで共同編集が始まること、バックアップから共有リンクが戻ることは、人の目で見て確かめてください。本では、その見方も説明しています。

ChatGPT や Claude のアプリにも足せます。その場合は、本の中を探して読み、要約や解説をしてくれます。

## 日本語導入キット（Kurage App Store）との違い

当社では、この本とは別に、Kurage App Store で日本語導入キットも出しています。本は、なぜそうするのか、どう確かめたのかを説明する解説です。キットは、すぐ使える形にまとめた一式で、次のものが入っています。

- 全体像からトラブルまでの手順書8章
- 4つのコンテナの compose と設定の見本
- 宛先を書き換えて日本語の訳を足す起動スクリプトと、足した訳127項目、中継と CSP の設定
- 健全性チェック・バックアップ・復元・訳の割合を数える・画面写真の QR とリンクを塗るスクリプト
- Caddy と nginx の設定例、社内向けの使い方のひな形、見本の図2枚と部品集
- 検証の記録と画面写真

キットのページはこちらです。

[ホワイトボードを自社サーバーで — Excalidraw 日本語導入キット（共同編集・共有リンクを社内に・日本語100%）](https://kappstore.exbridge.jp/app.php?id=29a282d66103f2b6#ref=vibeblog-excalidraw)

社外への通信を0件にしたときの記録も、記事にしています。

- [Excalidraw を自社サーバーで使う（公式のままだと社外へ通信するホワイトボードを、社外0件・日本語100%にした記録）](https://exbridge.jp/vibeblog/2026-12-03-excalidraw-nihongo-dounyu-kit.html)
- [Excalidraw を日本語で導入・カスタマイズ（御社の使い方に合わせて2日で）](https://exbridge.jp/vibeblog/2026-12-06-excalidraw-nihongo-customize-2days.html)

## 本を読む・キットを見る

- 本の紹介と目次は、X-Direct Kurage Mind の[『Excalidraw 入門』のページ](https://www.exdirect.net/mind/excalidraw#ref=vibeblog-excalidraw)にあります。
- すぐ使える一式は、Kurage App Store の[ホワイトボードを自社サーバーで — Excalidraw 日本語導入キット](https://kappstore.exbridge.jp/app.php?id=29a282d66103f2b6#ref=vibeblog-excalidraw)です。
- 社外への通信を0件にしたときの記録は、[Excalidraw を自社サーバーで使う](https://exbridge.jp/vibeblog/2026-12-03-excalidraw-nihongo-dounyu-kit.html)に書きました。

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-excalidraw)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

Excalidraw を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-excalidraw)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
