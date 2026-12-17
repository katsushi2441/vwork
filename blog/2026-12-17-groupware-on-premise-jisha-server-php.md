---
title: "グループウェアをオンプレミスで構築する｜データベースなしの PHP で自社サーバーに置く設計"
title_aixsns: "月額のグループウェア（SaaS）をやめて、自社サーバーにグループウェアを置くときの設計を書きました。データベースを使わず JSON の台帳に flock の鍵をかけて書く理由、読めない台帳を空で上書きしない作り、Google Workspace と Microsoft 365 のログインで自社の組織だけを通す確かめ方、AI に読むだけの窓口を渡す作りまで、Kurage Vibe Groupware のコードに沿って説明しています。"
title_hatena: "グループウェアをオンプレミスで構築する設計（PHP・JSON・flock・Google Workspace・Microsoft 365・MCP）"
title_blogger: "グループウェア オンプレミス 自社サーバー 構築 PHP データベースなし JSON flock Google Workspace Microsoft 365 テナントID MCP Claude Code Kurage Vibe Groupware"
seo_title: "グループウェアをオンプレミスで構築する（自社サーバー・PHP・データベースなし）"
head_keyword: "グループウェア オンプレミス"
description: "月額のグループウェア（SaaS）をやめて、自社サーバーにグループウェアを構築するときの設計と確かめ方です。置き換えたい会社と自社に合う業務アプリを作りたい会社の2つの入口、データベースを使わず JSON の台帳に flock で書く作りと「確かめるのも鍵の中」、読めない台帳を空で上書きしない理由、ログインの3方式と KVGWC_HD・Microsoft 365 のテナントID、発行したパスワードを URL に載せない作り、AI の窓口（MCP）を読むだけにする理由、Claude Code で作り変えるときに守らせることまで、Kurage Vibe Groupware のコードに沿って書きました。"
tags: [グループウェア オンプレミス, グループウェア 自社サーバー, グループウェア 構築, PHP, データベースなし, Google Workspace, Microsoft 365, MCP, Kurage Vibe Groupware, AI駆動グループウェア]
date: 2026-12-17
layout: default
permalink: /blog/2026-12-17-groupware-on-premise-jisha-server-php.html
pickup: [業務システムの事例]
og_stat: "グループウェア オンプレミス"
og_stat_label: "データベースなしの PHP で、自社サーバーに置く"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

社内の連絡・掲示・施設予約・ToDo・申請と承認を、月額のグループウェア（SaaS）ではなく自社のサーバーに置いて使う、オンプレミスのグループウェアは、昔ほど大がかりなものではなくなりました。PHP が動くレンタルサーバーか社内のサーバーがあれば、ファイルを置くだけで動く形に作れます。その作り方を、当社の Kurage Vibe Groupware のコードを例に、電子書籍[『AI駆動グループウェアの始め方 ― 月額のSaaSをやめて、自社サーバーにグループウェアを構築する』](https://www.exdirect.net/mind/groupware#ref=vibeblog-groupware)にまとめています。

この記事では、なぜその形にしたのかと、どう確かめればよいのかを、データの持ち方・ログイン・AI の窓口を中心に書きます。

グループウェアを自社サーバーに置く話を、Kurage が1分ほどで話すショート動画でもご覧いただけます。

[![Kurage の驚きのショート動画「月額はやめられる」。朝の事務所で小さなサーバーの扉を開ける人の背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/7f92987a9eca56a1.jpg)](https://kurage.exbridge.jp/kuragev.php?id=7f92987a9eca56a1#ref=vibeblog-groupware)

## 月額のグループウェアと自社サーバーのグループウェア

月額のグループウェアには、申し込んだ日から使えて、サーバーの保守や更新、バックアップを提供する会社に任せられるという良さがあります。

自社サーバーに置くと、事情が3つ変わります。

| 変わること | 中身 |
|---|---|
| 月額の利用料がない | 人数が増えても、使い続けても利用料はかからない |
| データが自社に残る | 置き場所を自社で決め、そのまま写して持っておける |
| ソースコードがある | 画面や決まりを自社の仕事に合わせて直せる |

利用料が人数で決まらないので、掲示だけ見てほしい現場の人にもアカウントを渡しやすくなります。その代わり、サーバーの用意・バックアップ・更新と点検は自社で引き受けます。誰が受け持つかを決められないなら、いまは月額のグループウェアを続けるほうが安全です。

## 入口は2つ：置き換えるか、自社に合う形を作るか

1つは、いまのグループウェアでやっていることを、そのまま自社サーバーに移したい会社です。こちらは Kurage Vibe Groupware（kvgw）で、メッセージ・掲示板・施設予約・ToDo・ワークフロー（申請と承認）・共有スケジュールが1つの画面に入っています。

もう1つは、決まった形のグループウェアが自社の業務に合わず、自社に合う機能を作りたい会社です。こちらは土台だけの Kurage Vibe Groupware Core（kvgwc）で、入っているのはログイン・社員マスタ・権限・共有スケジュールです。日報や点検記録のような業務アプリは、`apps/` というフォルダに定義ファイルを1枚ずつ置いて足します。画面を開くたびに `apps/*.php` を読み込むので、登録もサーバーの再起動も要りません。見本として縮めた形です。

```php
<?php   // apps/toiawase.php
return array(
    'key' => 'toiawase', 'name' => '問い合わせ記録', 'order' => 30,
    'fields' => array(
        array('key' => 'date', 'label' => '受付日', 'type' => 'date', 'required' => true),
        array('key' => 'client', 'label' => 'お客様', 'type' => 'text', 'required' => true),
    ),
    'permissions' => array(
        'staff' => array('create' => true, 'read' => 'dept', 'update' => 'own'),
        'chief' => array('create' => true, 'read' => 'dept', 'update' => 'dept'),
        'admin' => array('*' => 'all'),
    ),
    'list_columns' => array('date', 'client', '_owner'),
);
```

書くのは「どんな項目があり、誰が何をできるか」だけで、入力の画面・一覧・CSV・入力の検証・権限の判定は Core がこの配列から作ります。権限は担当・責任者・管理者ごとに、自分の分（own）・同じ部署の分（dept）・全部（all）のどこまで扱えるかで書きます。kvgw は Core を同梱しているので、置き換えから始めた会社も、あとから同じやり方で業務アプリを足せます。

## データベースを使わず、JSON の台帳に書く

kvgw も kvgwc も、データベースを使いません。記録は `kvgwc_data` というフォルダに、台帳ごとに1つの JSON ファイルとして置きます。社員マスタは `employees.json`、アカウントは `users.json`、業務アプリの記録は `app_<アプリのキー>.json` という具合です。常駐するプログラムもポートも使わないので、置く作業は FTP でファイルを上げるだけで済み、バックアップはこのフォルダを写すだけです。

データベースを使わないときに気をつけるのは、2人が同時に保存したときです。A さんが読んだあとに B さんが書き、A さんが古い中身に足して書くと、B さんの分が消えます。kvgwc は、書くときは必ず `kv_update()` という1つの関数を通し、ファイルに `flock` で鍵をかけてから、読む・確かめて書き換える・書く・鍵を外す、までを1つの流れで行います。見本として縮めた形です。

```php
function kv_update($name, $key, $fn) {
    $fp = fopen(kv_path($name), 'c+b');
    if (!flock($fp, LOCK_EX)) { fclose($fp); return array(false, '台帳をロックできません'); }
    $json = stream_get_contents($fp);          // 鍵の中で読む
    $data = json_decode($json, true);
    $result = $fn($data[$key]);                // 鍵の中で確かめて、書き換える
    if (is_string($result)) {                  // 断る理由が返ったら1バイトも書かない
        flock($fp, LOCK_UN); fclose($fp); return array(false, $result);
    }
    $out = json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
    rewind($fp); ftruncate($fp, 0); fwrite($fp, $out);
    fflush($fp); flock($fp, LOCK_UN); fclose($fp);
    return array(true, $result);
}
```

この設計でいちばん大事なのは、書くことだけでなく「確かめる」ことも鍵の中で行う点です。施設予約の重なりの確認は、この `$fn` の中で動きます。同じ会議室の同じ時間を2人が同時に押しても、2人目は鍵が外れてから最新の台帳を読むので、重なっていると断られます。ワークフローの承認も、いまの段の承認者かどうかを鍵の中で確かめます。

## 読めない台帳を、空の台帳で上書きしない

実物の `kv_update()` には、読んだ直後にもう1つ確かめがあります。中身があるのに JSON として読めない台帳には書かず、「台帳を読めません。バックアップから戻してください」と返して止まります。

ファイルを空にしてから書き直す作りなので、書いている途中でサーバーが止まれば、書きかけの台帳が残ることはありえます。そこで「読めないので空の台帳から始める」と動くと、次の1件の保存で台帳がその1件だけになり、それまでの記録が消えます。止まっておけば、バックアップから戻すだけで済みます。ディスクの空きが足りずに書き切れなかったときも、元の中身を書き戻してから失敗を返します。データのフォルダを決まった曜日に写し、戻し方を一度試しておくことは、この作りでは欠かせません。

データのフォルダには `.htaccess` を書いてブラウザからの読み出しを断りますが、Apache の仕組みなので効かないサーバーもあります。置いたあとに `kvgwc_data/` の URL を開き、403 になることを必ず確かめてください。見えるなら `KVGWC_DATA_DIR` の設定で公開フォルダの外へ移します。

## ログインは3つの方式から選ぶ

社員がグループウェアに入る方式は、設定ファイルの `KVGWC_AUTH` の1語で、社員番号とパスワード（`password`）、自社の Google Workspace（`google`）、自社の Microsoft 365（`microsoft`）から選びます。

Google Workspace と Microsoft 365 は OpenID Connect で、受け取った ID トークンの署名・宛先・期限・使い回しでないことを、外部のライブラリを使わずに PHP の openssl で確かめ、そのうえで自社の組織の人だけを通します。

Google Workspace では、`KVGWC_HD` に自社のドメインを書きます。トークンの `hd` がそのドメインと違えば断り、`hd` の無い個人のアカウントはメールアドレスのドメインで確かめます。`KVGWC_HD` を空にすると、どの Google アカウントでも入れてしまいます。初めて入った人のアカウントは自動で作られるので、空のまま公開しないでください。

Microsoft 365 では、`KVGWC_MS_TENANT` に自社のテナントID を書きます。見本として縮めた形です。

```php
$tenant = defined('KVGWC_MS_TENANT') ? strtolower(trim(KVGWC_MS_TENANT)) : '';
if (!preg_match('/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/', $tenant)) {
    return array(false, '設定に Microsoft 365 のテナントID（KVGWC_MS_TENANT）がありません');
}
$tid = isset($claims['tid']) ? strtolower((string)$claims['tid']) : '';
if ($tid !== $tenant) { return array(false, '許可された組織のアカウントではありません'); }
```

トークンの中の組織の ID（`tid`）がこのテナントID と同じかを確かめ、さらに発行者も `https://login.microsoftonline.com/（テナントID）/v2.0` だけを受け付けます。テナントID が無い、または形が違うときは、だれもログインできません。設定を忘れたときは開かない側に倒してあります。

## 発行したパスワードは URL に載せない

社員番号とパスワードの方式では、パスワードは台帳にハッシュで持ちます。管理者がアカウントを作ると初期パスワードが作られ、画面に1回だけ出ます。読み違えやすい i・l・o・0・1 を除いた12文字で、初期パスワードで入った人は自分のパスワードに変えるまでほかの画面に進めません。

発行したパスワードは、次の画面へ移るときに URL に載せず、セッションに入れて渡し、表示した時点でセッションから消しています。URL に載せると、ブラウザの履歴やサーバーのアクセスログに残るからです。

ログインに失敗したときの文言は「ログインIDまたはパスワードが違います」の1つにそろえ、存在しない社員番号でも同じだけ時間をかけます。文言や速さの違いから、どの社員番号が実在するかを探られないようにするためです。

## AI の窓口は読むだけにする

kvgw には、AI がメッセージ・掲示・ToDo・施設予約・ワークフローを読むための窓口（MCP）が付いています。設定ファイルの `kvgw_api_tokens()` に、32文字以上の合言葉と「どの社員として読むか」を書いたときだけ開き、書いていなければ閉じたままです。手元のパソコンには `kvgw_mcp.php` を置いて Claude Code に登録します。

```bash
claude mcp add kvgw \
  -e KVGW_URL=https://（自社のドメイン）/（置いたフォルダ）/kvgwc.php \
  -e KVGW_TOKEN=（サーバーに書いた合言葉） \
  -- php /（置いた場所）/kvgw_mcp.php
```

URL が `https://` でないと、合言葉が暗号にならずに流れるので、このプログラムは動きません。AI が使える読み方は、`gw_me`・`gw_messages`・`gw_message`・`gw_bulletins`・`gw_todos`・`gw_reservations`・`gw_workflow` の7つで、送信・掲示・予約・承認・ToDo の追加や完了はできません。「今日の予定と承認待ちをまとめて」と頼むなら読むだけで足り、書く操作を渡さなければ、AI が読み違えても誤った連絡や承認は出ません。

読めるのは、合言葉に結びつけた社員が画面で見られるものだけです。判定は画面と同じ関数を通り、メッセージは差出人か宛先の人しか読めないので、管理者の合言葉でも他人どうしのメッセージは返りません。呼び出しは、日時・社員・読み方・AI の名前が `gw_api_log.json` に新しい2000件まで残ります。合言葉は使う人ごとに作ってください。共用にすると、誰が読ませたのかが記録から分からなくなります。

## Claude Code で作り変えるときに守らせること

定義ファイルは配列を1枚書くだけなので、Claude Code などの AI に書かせるのに向いています。そのときは `apps/` の定義ファイル1枚だけを書かせ、`kvgwc` で始まるファイルは変えさせません。AI が出した定義は、置く前に人が `read` の範囲を自社の決めごとと照らし合わせます。

施設予約の時間の刻みを変えるような、プログラムそのものの直しでは、崩してはいけない作りを先に渡します。権限の判定を `kv_can()` と `kv_scope()`（kvgw では機能ごとの判定の関数）だけで行うこと、読んでから書くまでを `kv_update()` の鍵の中に収めること、`kv_oidc_verify()` の確かめを1つも外さないことです。画面の側に条件を書き足すと、判定の場所が増えて抜けが出ます。

ソースコードには検証のプログラムが入っていて、Core は `php scripts/check_kvgwc.php`、kvgw はそれに加えて `php scripts/check_kvgw.php` で流します。他人のメッセージを読めない、同じ時間の予約が入らない、自分の番でない人は承認できない、といった確かめが入っています。AI には、直したあとに両方を流して最後の行を見せ、1件でも落ちたら直るまで終わりにしないよう頼みます。

置いたあとは、違う部署の担当と責任者で入り直して見えてはいけない記録が見えないかを人が確かめます。どれくらいの速さで開くかは自社のサーバーと人数で違うので、試しのサーバーに置き、何人かで実際の連絡や予約を回してから決めてください。

## キットと本

この記事のコードは、公開しているソースコードで全体を読めます。

- [電子書籍『AI駆動グループウェアの始め方』の紹介ページ（X-Direct Kurage Mind）](https://www.exdirect.net/mind/groupware#ref=vibeblog-groupware)：月額のグループウェアとの違いから、置き方、業務アプリの足し方、AI と一緒に作り変える進め方までをまとめた本です。
- [Kurage Vibe Groupware の商品ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=fe433e5061769cba#ref=vibeblog-groupware)：月額のグループウェアを置き換えるグループウェアの商品ページです。
- [Kurage Vibe Groupware のデモ](https://proto.exbridge.jp/kvgw/#ref=vibeblog-groupware)：ホーム・メッセージ・掲示板・施設予約・ToDo・ワークフローを、ブラウザで試せます。
- [Kurage Vibe Groupware Core の商品ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=c1864cba4ab726b0#ref=vibeblog-groupware)：土台に定義ファイルで業務アプリを足していくシステムの商品ページです。
- [Kurage Vibe Groupware Core のデモ](https://proto.exbridge.jp/kvgwc/#ref=vibeblog-groupware)：定義ファイルで足した業務アプリの見本を、ブラウザで試せます。
- [Kurage Vibe Groupware のソースコード（GitHub）](https://github.com/katsushi2441/kvgw)・[Kurage Vibe Groupware Core のソースコード（GitHub）](https://github.com/katsushi2441/kvgwc)：MIT ライセンスで公開しています。
