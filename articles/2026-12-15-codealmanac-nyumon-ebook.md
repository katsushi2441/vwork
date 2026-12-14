---
title: "CodeAlmanac 入門｜Claude Code に社内の判断と経緯を覚えさせる wiki を Linux で動かす本"
emoji: "📘"
type: "tech"
topics: ["codealmanac", "電子書籍", "oss", "claudecode", "mcp"]
description: "Claude Code に「コードには書けない社内の判断と文脈」を覚えさせるオープンソース CodeAlmanac を、Linux に入れてチームで使い続けるまでを書いた電子書籍の紹介です。当社が本家に送った systemd 対応（PR #73）の入れ方、日本語 wiki の書式と雛形5点、Sync が何も収穫しないときの調べ方を載せています。"
seo_title: "CodeAlmanac 入門｜Linux 導入と日本語 wiki の書式"
head_keyword: "codealmanac 入門"
og_stat: "CodeAlmanac 入門"
og_stat_label: "Linux導入と日本語wikiの書式"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。『CodeAlmanac 入門』（副題は「Claude Code に社内の判断と文脈を覚えさせる（Linux での導入・運用）」）を、X-Direct Kurage Mind で出版しました。Claude Code や Codex で業務のシステムを開発していて、「なぜこの設計なのか」「前に何が壊れたのか」を毎回 AI に説明し直している会社の、開発チームのリーダーや情報システムの担当の方に向けて書いた本です。担当者が辞めたり異動したりすると消えてしまう設計の判断や障害対応の経緯を、人にも AI にも引き継げる形で残したい会社にも向いています。

[![『CodeAlmanac 入門』の表紙](https://www.exdirect.net/mind/pub/codealmanac/cover.jpg)](https://www.exdirect.net/mind/codealmanac#ref=vibeblog-codealmanac)

## CodeAlmanac とは

CodeAlmanac は、リポジトリの中の `almanac/` というフォルダに markdown で「生きた wiki」を持ち、Claude Code や Codex との会話から知識を集めて書き足していくオープンソースです。開発元は Y Combinator S26 の AlmanacCode で、ライセンスは Apache-2.0 です。裏では3つの定期ジョブが動いていて、Sync が5時間ごとに会話の記録から知識を集め、Garden が24時間ごとに古くなったり重なったりした知識を整理し、Update が24時間ごとにコマンドを更新します。wiki はただの markdown なので、Git でコードと一緒に管理して、ふつうのプルリクエストでレビューできます。

公式は macOS だけに対応していて、Linux ではコマンドは動いても定期ジョブを登録できませんでした。当社の開発機は Linux なので、systemd のユーザータイマーで動く仕組みを実装し、本家に PR #73 として送りました。Linux ではテスト568件がすべて通り、実機で入れてから定期ジョブを動かし、取り除くところまでを確かめています。

## この本で書いたこと

本は、第1章で CodeAlmanac が何をして何をしないのかを説明し、第2章で入れる前に決めること（どのマシンで動かすか、どのリポジトリから始めるか、誰がレビューするか）を整理します。第3章が Linux と macOS への導入で、第4章で Claude Code とつなぎ、CLAUDE.md に足す指示文を説明します。第5章が、この本でいちばん大事な「日本語 wiki の書式」です。第6章で毎日の操作とチームでの運用、第7章で困ったときの逆引き、第8章で AI に頼む文の例を書き、付録に雛形5点の全文とコマンドの一覧を載せました。

本の中で実際に確かめたことや、つまずきやすいところをいくつか挙げます。

まず、Linux での入れ方は PR #73 が本家に取り込まれているかどうかで変わります。取り込まれる前は、本家のリポジトリにある `refs/pull/73/head` を指定して uv で入れます。取り込まれたあとでも、それを含む版が公開されるまでには時間がずれることがあるので、公式の版を入れてもジョブが登録されないときは PR のブランチで入れ直す、という順番を書いています。

次に、サーバーで使うときの落とし穴です。systemd のユーザータイマーは、ふつうはそのユーザーがログインしている間だけ動きます。SSH でつないで設定し、切断したとたんにタイマーが止まってしまうので、`loginctl enable-linger $USER` を入れておく必要があります。サーバーのユーザーの設定を変えるものなので、AI に実行させる前に人が判断してください、とも書いています。

三つ目に、何もしなければ wiki は英語で書かれます。CLAUDE.md に「almanac への記録は日本語で書くこと。」の1行を足すのが直し方です。キットが勧める3行の指示文（作業前に almanac/ を検索する、判断をしたら templates/decision.md の書式で記録する、障害を解決したら templates/incident.md の書式で記録する）とあわせて、本に全文を載せています。この `templates/` は CodeAlmanac が作るものではなくキットのフォルダなので、リポジトリの直下に写さないと「雛形が見つからない」と AI に言われます。

四つ目に、Sync が何も収穫しないときの調べ方です。本家のコードを読むと、Sync は「会話を始めたフォルダ」が `codealmanac init` をしたリポジトリの直下と同じ会話だけを拾います。リポジトリの中のサブフォルダに移ってから Claude Code を起動すると、その会話は見送られます。`codealmanac sync status --json` を実行すると、拾われる会話と見送られる会話、その理由（`unregistered-cwd` や `inactive` など）が出るので、本ではその読み方を表にまとめました。

五つ目が書式です。1ページに1つの事実、「なぜ」を書く、実際に測った数字を書く、禁止することは理由とセットで書く、言葉をそろえる、という原則と、判断記録・障害記録・不変条件・ワークフロー・用語集の5種類の雛形を説明しています。たとえば障害記録には「誤診しやすい別候補」の欄があり、同じ症状が出たときについ疑ってしまう無関係の原因を書いておきます。次の障害のときに、前回と同じ遠回りをしないための欄です。

最後に、チームで続けるための仕掛けです。`almanac/` の変更をふつうのレビューに含めること、Garden が整理した差分を週に1回人が見ること、プルリクエストのテンプレートに「almanac 更新の要否」の欄を足すこと、障害対応を閉じる条件に「障害記録を書いた」を入れること、定例で「今週 AI に2回以上説明したこと」を挙げて wiki に移すこと、を書いています。

確かめていないこともそのまま書いています。どのディストリビューションで確かめたか、macOS で当社が動かした記録、Codex と組み合わせたときの動きは、本の中で「確かめていない」としています。

## AI に読ませて、一緒に導入する

この本は AI が読める電子書籍です（MCP 対応）。購入すると、あなた専用の URL が届きます。Claude Code を使っているなら、次の1行で本を足せます。

```bash
claude mcp add --transport http codealmanac-book <あなた専用の URL>
```

足したあとは、たとえば「この本の手順で CodeAlmanac を入れて、定期ジョブが動いているか確かめて」と頼めば、AI が本の該当する章を読み、Linux への導入から定期ジョブの確認、CLAUDE.md への指示の追加、日本語の書式での記録まで、説明しながら一緒に進めます。本の第8章には、PR #73 の状態を先に確かめてから入れ方を選ばせる頼み方や、Sync が収穫しないときに原因を調べさせる頼み方の例も載せました。AI が「入れました」と言ったら、`codealmanac automation status` と `systemctl --user list-timers` の結果を人も一緒に見てください。ChatGPT や Claude のアプリにも足せて、本の中を探して読み、要約や解説をしてくれます。

## 日本語導入キット（Kurage App Store）との違い

本は、なぜそうするのか、どう確かめたのかを説明する解説です。キットのほうは、すぐ使える形にまとめた一式で、macOS と Linux（systemd のユーザータイマー）の導入手順書、Claude Code とつなぐ手順と CLAUDE.md に足す指示文の見本、日常の操作の手順書、日本語 wiki の書式の手順書、チームでの運用の手順書、つまずきと対処、そして判断記録・障害記録・不変条件・ワークフロー・用語集の雛形5点が入っています。雛形はリポジトリの直下にそのまま写して使える形です。

キットの中身は、Kurage App Store の [CodeAlmanac日本語導入・運用キット](https://kappstore.exbridge.jp/app.php?id=b81d730eb535b454#ref=vibeblog-codealmanac) のページで見られます。Linux 対応を本家に送ったいきさつは、以前に書いた記事「[CodeAlmanacとは？使い方と、macOS 専用だったので Linux 対応を本家に送った話](https://exbridge.jp/vibeblog/2026-09-03-codealmanac-linux-guide.html)」にまとめています。

## 本を読む・キットを見る

- 本の紹介ページ（目次と、よくある質問）: [『CodeAlmanac 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/codealmanac#ref=vibeblog-codealmanac)
- 導入手順と雛形の一式: [CodeAlmanac日本語導入・運用キット（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=b81d730eb535b454#ref=vibeblog-codealmanac)
- Linux 対応を本家に送ったときの記事: [CodeAlmanacとは？使い方と、macOS 専用だったので Linux 対応を本家に送った話](https://exbridge.jp/vibeblog/2026-09-03-codealmanac-linux-guide.html)

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-codealmanac)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

CodeAlmanac を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-codealmanac)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
