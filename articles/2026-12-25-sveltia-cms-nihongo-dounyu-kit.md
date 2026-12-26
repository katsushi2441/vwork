---
title: "Sveltia CMS を日本語のサイトで使う｜日付が1日ずれる原因と直し方・GitHub ログインの中継・Decap CMS からの移行を実測"
emoji: "📝"
type: "tech"
topics: ["sveltiacms", "cms", "githubpages", "jekyll", "oss"]
description: "Netlify CMS・Decap CMS の後継にあたるオープンソース Sveltia CMS（5.22.0）を、日本語のサイトで使えるかを確かめた記録です。画面は初めから日本語。ただし朝の記事はファイル名が前日に、夜の記事は公開ページで翌日になります。原因と設定、GitHub ログインの中継を PHP で置く方法、Decap CMS の記事を開いたときの差分をまとめました。"
seo_title: "Sveltia CMS を日本語で使う｜日付のずれ・ログイン・Decap から移行"
head_keyword: "Sveltia CMS"
og_stat: "Sveltia CMS"
og_stat_label: "日本語のサイトで使う設定と移行"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "朝8時半に書いたお知らせが、前の日の日付になった。Sveltia CMS を日本のサイトで使って分かったこと"
title_blogger: "会社のお知らせを担当者がスマホで更新する。Sveltia CMS と GitHub Pages で作るときの注意点"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

会社のホームページのお知らせを、担当者が自分で載せられるようにしたい。でも、そのためだけに WordPress を動かし続けるのは重い。そういうときの選択肢が、記事をファイルのまま Git に置き、ブラウザの画面から書く形の管理画面です。

Sveltia CMS はその1つで、Netlify CMS と Decap CMS の後継として作られています。ライセンスは MIT。5.22.0 が昨日（2026年12月24日）公開されたばかりです。これを日本語のサイトで使えるか、手元で動かして確かめました。

[![朝書いたお知らせが前の日の日付に？ Kurage の1分動画](https://kurage.exbridge.jp/thumbs/aab748eaf1d3bf91.jpg)](https://kurage.exbridge.jp/kuragev.php?id=aab748eaf1d3bf91#ref=vibeblog-sveltia-kit)

1分ほどの動画でも紹介しています（画像を押すと再生のページが開きます）。

## 結論：画面は初めから日本語。直すのは日付と改行

| 確かめたこと | 結果 |
| --- | --- |
| 画面の日本語 | 2,195件のうち2,186件。設定なしで日本語 |
| スマホの幅（390ピクセル） | 一覧も編集も横にはみ出さない |
| 朝8時半に書いた記事 | ファイル名が前の日になる → 設定で直る |
| 夜8時の記事 | 公開ページで次の日になる → 設定で直る |
| 本文の改行 | サイトでは消える → 設定で直る |
| Decap CMS の設定 | そのまま読めた |
| 本体の大きさ（圧縮後） | 約0.93MB。Decap CMS 3.20.0 は約1.44MB |

![Sveltia CMS の編集画面。左に題名・公開日・本文の欄、右にプレビュー](assets/sveltia-cms-edit.png)

日本語にするための設定はありません。画面の言葉はブラウザの言語で決まります。Decap CMS で書いていた `locale: 'ja'` は無視され、開発者ツールに注意が出ます。

## 朝9時前に書くと、ファイル名が前の日になる

ブラウザの時計を日本時間の1月5日 8時30分に合わせ、記事を保存しました。できたファイルは `2027-01-04-新年のごあいさつ.md` です。

ファイル名に付く日付が、既定では世界標準時だからです。`config.yml` に2行足すと `2027-01-05-…` になりました。

```yaml
slug:
  timezone: local
```

午後に試しているあいだは出ません。始業前にお知らせを載せる会社で、初めて分かる種類の問題です。

## 夜に書くと、公開ページが次の日になる

こちらは逆向きで、Jekyll と組み合わせたときに起きます。Sveltia CMS は公開日を `2027-01-05T20:00:00` と、時差を付けずに書きます。GitHub Pages の Jekyll はこれを世界標準時として読み、日本時間に直して1月6日と表示しました。URL も1月6日になりました。

公開日の項目に `input_timezone` を足すと、`+09:00` まで書かれます。

```yaml
- {label: 公開日, name: date, widget: datetime, default: "{{now}}", input_timezone: Asia/Tokyo}
```

GitHub Pages と同じ Jekyll 3.10.0 でビルドし、朝8時30分と夜8時の記事が、ファイル名・URL・表示とも当日になるのを確かめました。

`default: "{{now}}"` は、公開日の欄に今の日時を入れておくためのものです。これがないと必須の欄が空で始まり、保存が止まります。

## 改行・写真・ファイル名

**改行**：編集画面で Shift+Enter を押すと、Markdown には改行が1つ入るだけです。Jekyll なら `kramdown` の `hard_wrap: true` を入れないと、サイトでは1行につながります。Decap CMS は行末に `\` を付けていたので、移ったあとは新しい記事だけ改行が消えます。

**写真**：何もしないと、横3000ピクセルの写真が `会社の写真 1.jpg` という空白入りの名前のまま入りました。`slugify_filename` と `transformations` を設定すると、`会社の写真-1.webp`（横1600ピクセル）になりました。

**ファイル名**：題名から作ると日本語のまま入ります。`encoding: ascii` にすると `d068383bda89` のような意味のない文字になるので、日付と時刻だけにするのが扱いやすいです。

![スマホの幅で開いた編集画面](assets/sveltia-cms-phone.png)

## GitHub ログインの中継を PHP で

担当者が GitHub でログインするには、秘密の文字列を持つ小さな中継が要ります。公式のものは Cloudflare Workers で動きます。いま借りているレンタルサーバーに置きたい会社のために、PHP 1ファイルで書きました。

- GitHub App を使うので、許可の範囲をサイトのリポジトリ1つに絞れる
- 8時間で切れる鍵を、裏で自動的に取り替える
- 鍵を渡すのは、登録したサイトにだけ

2026年12月27日に、本物の GitHub と GitHub App で通しました。ログインして写真入りのお知らせを1件保存し、GitHub Pages のページに出るところまで見ました。そのあと手元の鍵を無効な値に替えて開き直すと、鍵は自動で取り替わり、記事を直して保存できました。

このとき分かったことが2つあります。

- 古いブラウザでは管理画面が開きません。5.22.0 では、Chrome と Edge は140以降、Firefox は133以降、Safari は18.2以降が要ります。当社の Chrome 137 は「お使いのブラウザーはサポートされていません」と出たので、足りない機能を1つ補って確かめました
- 公開のリポジトリでは、保存した人の名前とメールアドレスが変更の履歴に残ります

更新するのが自分だけなら、中継は要りません。ログイン画面の「アクセストークンを使用してログイン」で入れます。

## Decap CMS から移る

`admin/index.html` の読み込みを1行差し替えると、当社の Decap CMS 用の設定のまま画面が開き、記事を作れました。

古い記事を壊さないかも見ました。Decap CMS の形の記事を開き、題名だけ直して保存したときの差分は、題名の行、本文の前の空行、空の `image: ''` だけです。最後の1つは `omit_empty_optional_fields: true` で出なくなりました。

公式の文書によると、Git Gateway でログインしているサイト、Azure DevOps や Bitbucket に記事を置いているサイトは、そのままでは移れません。

## 向いていないこと

- 問い合わせフォーム、会員機能、ネット通販。別に用意します
- 更新する人に GitHub アカウントを作ってもらえない場合。公式に別の仕組みがありますが、当社では確かめていません
- 「保存」が下書きだと思って使うこと。既定では、保存すると公開されます

## 確かめていないこと

- 招待された別の人のアカウントでのログイン（確かめたのは持ち主のアカウント）
- iPhone・Android の実機
- 確認してから公開する流れ（Editorial Workflow）
- Jekyll 以外（Hugo・Astro など）での表示

## 導入キットと本を出しました

上の設定が入ったサイトのひな形、PHP の中継、担当者に渡す説明書、施工実績を足す見本、Decap CMS からの移行手順、AI に構築を任せる指示書をまとめて、Kurage App Store に出しました。

[会社のお知らせを自分で更新 — Sveltia CMS 日本語導入キット](https://kappstore.exbridge.jp/app.php?id=399997940451403d#ref=vibeblog-sveltia-kit)

仕組みと理由から読みたい方には、電子書籍『Sveltia CMS 入門』があります。Claude Code に読ませて、AI と一緒に進められます。

[![電子書籍『Sveltia CMS 入門』の表紙](https://www.exdirect.net/mind/pub/sveltia-cms/cover.jpg)](https://www.exdirect.net/mind/sveltia-cms#ref=vibeblog-sveltia-kit)

- [『Sveltia CMS 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/sveltia-cms#ref=vibeblog-sveltia-kit)
- [ホームページのお知らせを自分で更新したい会社へ（X-Direct ブログ）](https://www.exdirect.net/guide/homepage-oshirase-jibun-de-koushin-sveltia-cms#ref=vibeblog-sveltia-kit)

Sveltia CMS は Kohei Yoshino さんが開発しているオープンソースで、キットも本も公式の製品ではありません。

自社のサイトに合わせて作ってほしい、いまの WordPress から移せるか見てほしいという場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=sveltia%20cms&ref=vibeblog-sveltia-kit#form)からどうぞ。
