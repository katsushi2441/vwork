---
title: "MCPサーバーの作り方｜PHP 1ファイル・依存ライブラリなしで自作した stdio ブリッジと、認証つきの窓口（設備点検アプリ Kurage 点検の実装）"
emoji: "🔌"
type: "tech"
topics: ["mcp", "php", "claudecode", "jsonrpc", "ai"]
description: "MCPサーバーを PHP 1ファイル・依存ライブラリなしで自作した記録です。手元のパソコンに置く stdio のブリッジと、製品側に開ける HTTP の窓口（?api=mcp）の2つに分け、合言葉での認証、間違いが続いた接続元を止める仕組み、読むだけに絞った道具の決め方を、設備点検アプリ「Kurage 点検」の実際のコードで書きました。同じ型で MCP の窓口を入れた当社の製品の一覧も載せています。"
seo_title: "MCPサーバーの作り方｜PHP 1ファイルで自作する"
head_keyword: "MCPサーバー 作り方"
og_stat: "MCPサーバー 作り方"
og_stat_label: "PHP 1ファイルで自作・認証つき"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "MCPサーバーを PHP 1ファイルで自作する。SDK を入れずに、stdio のブリッジと HTTP の窓口に分けた"
title_blogger: "業務システムを Claude などの AI から読めるようにする MCPサーバーを、PHP だけで書いた記録（合言葉の認証つき）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「mcp とは」は Google の検索数で月18,100回、「mcp サーバー」が14,800回、「claude code mcp」が1,900回、「mcpサーバー 作り方」が880回、「mcp サーバー 一覧」が390回、「mcp サーバー 自作」が210回、「mcp 認証」が140回あります。自社のシステムを AI から使えるようにしたい人が、作り方と認証のやり方を探しています。

当社は、設備に貼った QRコードをスマホで撮ると点検表が開く設備点検アプリ **Kurage 点検** に、MCP の窓口を入れました。Claude などの AI に「点検を忘れている設備はどれ？」と聞くと、AI が設備と記録を調べて答えます。この記事では、その MCPサーバーの作りを、実際のコードで書きます。

- [Kurage 点検のデモ（見本の設備が入っています）](https://proto.exbridge.jp/ktenken/#ref=vibeblog-mcp-server)
- [Kurage 点検の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=5fa4d3eefd3be9c8#ref=vibeblog-mcp-server)

## 使った部品

| 役目 | 部品 |
|---|---|
| AI とのやりとり | MCP の stdio transport（JSON-RPC 2.0・1行に1メッセージ） |
| ブリッジ（手元のパソコンに置く） | PHP 1ファイル（`ktenken_mcp.php`）。`fgets(STDIN)` と `fwrite(STDOUT)` |
| ブリッジからサーバーへ | PHP の curl。HTTPS の POST |
| 窓口（サーバー側） | 製品本体 `ktenken.php` の中の関数1つ（`?api=mcp`） |
| 認証 | サーバーの設定に入れた合言葉と `hash_equals` |
| データ | 製品がもともと使っている SQLite |

MCP の SDK も、Composer も、Node.js も使っていません。ブリッジは PHP の標準の関数だけで書いてあり、PHP と curl の拡張が入ったパソコンなら動きます。

## ブリッジと窓口の2つに分けた

MCP（Model Context Protocol）は、AI に外のシステムの「道具（tools）」を呼ばせるための決まりです。AI のアプリは、MCPサーバーを子プロセスとして起動し、標準入力と標準出力で JSON をやりとりします。

Kurage 点検のデータはサーバーの上にあり、AI のアプリが動くのは手元のパソコンです。そこで、役目を2つに分けました。

手元のパソコンには、ブリッジ（`ktenken_mcp.php`）を置きます。AI から来た JSON-RPC を読み、サーバーへ HTTPS で取り次いで、結果を AI に返すだけのファイルです。データベースには触りません。

サーバーには、窓口を開けます。製品本体の URL に `?api=mcp` を付けて POST する入口で、合言葉を確かめ、頼まれた読み出しをして JSON を返します。何を返してよいかは、窓口の側で決めます。

この分け方なら、手元のパソコンにデータの写しを置かずに済みます。ブリッジを書き換えても、窓口が出さないものは出ません。

## ブリッジ: 1行読んで、1行返す

ブリッジの芯は、次のループです。

```php
while (($line = fgets(STDIN)) !== false) {
    $line = trim($line);
    if ($line === '') { continue; }
    $m = json_decode($line, true);
    if (!is_array($m)) { reply_err(null, -32700, 'Parse error'); continue; }
    $id = $m['id'] ?? null;
    $method = (string)($m['method'] ?? '');
    if ($id === null) { continue; }   // 通知（notifications/initialized など）には返事をしない
    switch ($method) {
        case 'initialize':  /* 名前と、道具を持っていることを返す */ break;
        case 'ping':        reply($id, []); break;
        case 'tools/list':  reply($id, ['tools' => $TOOLS]); break;
        case 'tools/call':  /* 窓口へ取り次ぐ */ break;
        default:            reply_err($id, -32601, 'Method not found: ' . $method);
    }
}
```

受けるメソッドは4つだけです。`id` の無いメッセージは通知なので、返事をしません。返事は、JSON を1行にして標準出力へ書き、すぐ `fflush` します。

```php
function reply($id, array $result): void {
    fwrite(STDOUT, json_encode(['jsonrpc' => '2.0', 'id' => $id, 'result' => $result], JSON_UNESCAPED_UNICODE) . "\n");
    fflush(STDOUT);
}
```

`initialize` には、相手が送ってきた `protocolVersion` をそのまま返し、`tools` を持っていること、名前と版、この窓口で何ができて何ができないかの説明文を付けます。

道具は、名前・説明・引数の形（JSON Schema）の配列で持ちます。説明は AI が読む文なので、「最初にこれを読む」「良好な設備は入らない」のように、使いどころまで書いています。

```php
$TOOLS = [
    ['name' => 'kt_summary', 'description' => '全体の数（設備の台数・状態ごとの台数・今月の点検の件数と不良ありの件数）。最初にこれを読む。', 'inputSchema' => $S([])],
    ['name' => 'kt_due', 'description' => '点検が要る設備（不良あり・期限切れ・未点検・今日が期限・まもなく期限）。良好な設備は入らない。', 'inputSchema' => $S([])],
    // ほかに kt_equipment（設備の一覧）と kt_records（月の点検の記録）
];
$MAP = ['kt_summary' => 'summary', 'kt_equipment' => 'equipment', 'kt_due' => 'due', 'kt_records' => 'records'];
```

`tools/call` が来たら、`$MAP` に名前がある道具だけを窓口へ取り次ぎます。窓口がエラーを返したときは、JSON-RPC のエラーにせず、`isError` を立てた結果として文を返します。AI がその文を読んで、利用者に理由を伝えられるためです。

```php
[$ok, $text] = kt_api($MAP[$name], $args);
reply($id, ['content' => [['type' => 'text', 'text' => $text]], 'isError' => !$ok]);
```

`kt_api()` は curl の POST です。本文は `{"cmd": …, "args": …}` の JSON、合言葉は専用のヘッダー（`X-KTENKEN-Token`）で送ります。

ブリッジの先頭には、守りを2つ入れています。1つは `PHP_SAPI !== 'cli'` なら 404 を返して終わること。まちがえてサーバーの公開フォルダに置いても、ブラウザからは動きません。もう1つは、URL が `https://` で始まらなければ起動しないことです（手元で試すための `http://127.0.0.1` と `http://localhost` だけは通します）。合言葉が平文で流れるのを防ぎます。

## 窓口: MCP の認証は、合言葉とヘッダーで

窓口の入口は、製品本体の1行です。

```php
if (($_GET['api'] ?? '') === 'mcp') { kt_api_mcp(); exit; }
```

`kt_api_mcp()` は、読み出しに入る前に4つのことを順に確かめます。

```php
$tok = (string)KT_API_TOKEN;
if ($tok === '' || KT_DEMO) { $out(404, …'AI の窓口は閉じています'…); return; }
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { $out(405, …); return; }

// 合言葉の間違いが10分に10回を超えた接続元は、しばらく止める
$mine = array_values(array_filter($fails[$ip] ?? array(), function ($t) use ($now) { return $t > $now - 600; }));
if (count($mine) >= 10) { $out(429, …); return; }

$sent = (string)($_SERVER['HTTP_X_KTENKEN_TOKEN'] ?? '');
if ($sent === '' || !hash_equals($tok, $sent)) {
    $mine[] = $now; $fails[$ip] = $mine; @file_put_contents($ff, json_encode($fails), LOCK_EX);
    $out(401, …'合言葉（トークン）が違います'…); return;
}
```

1つ目。合言葉が空なら、窓口は閉じています。置いただけでは開きません。設定ファイルに合言葉を入れたときだけ開きます。デモの設定（`KT_DEMO`）のときは、合言葉があっても開きません。

2つ目。POST 以外は 405 で断ります。

3つ目。合言葉を間違えた時刻を接続元ごとにファイルへ残し、直近10分に10回たまっていたら 429 を返します。合言葉を順に試す相手を止めるためです。

4つ目。合言葉は `===` でなく `hash_equals` で比べます。どこまで合っていたかが、返事の時間の差に出ない比べ方です。

合言葉は、サーバーで次のように作った64文字です。

```
php -r "echo bin2hex(random_bytes(32));"
```

これを設定ファイルに入れます。

```php
define('KT_API_TOKEN', '（作った文字列）');
```

## AI に渡す範囲は、窓口で決める

窓口が受ける `cmd` は、`summary`・`equipment`・`due`・`records` の4つです。どれも SELECT だけで、書き込む SQL は窓口の中にありません。知らない `cmd` には 400 を返します。

返す項目も、窓口で選んでいます。点検の写真は渡さず、写真があるかどうか（`has_photo`）だけを返します。設備の QRコードに入っている記号も返しません。

引数は、窓口の側で確かめます。たとえば `records` の `month` は、`YYYY-MM` の形でなければ 400 です。

```php
if (!preg_match('/^\d{4}-\d{2}$/', $ym)) throw new InvalidArgumentException('month は YYYY-MM');
```

Kurage 点検で AI を読むだけにしたのは、点検の記録が「現場で設備を見た人が付けるもの」だからです。AI が記録を足せると、見ていない設備に「良好」が付きます。

## AI のアプリへの登録

Claude Code には、次のように登録します。URL と合言葉は、環境変数で渡します。

```
claude mcp add ktenken \
  -e KTENKEN_URL=https://（置いた場所）/ktenken.php \
  -e KTENKEN_TOKEN=（サーバーに入れた合言葉） \
  -- php /path/to/ktenken_mcp.php
```

ブリッジは標準入力から読むだけなので、AI のアプリが無くても、手で1行流して動きを見られます。

```
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' \
  | KTENKEN_URL=http://127.0.0.1:（ポート）/ktenken.php KTENKEN_TOKEN=（合言葉） php ktenken_mcp.php
```

## 同じ型をほかの製品にも入れている

顔打刻の勤怠システム Kurage Kintai のブリッジ（`kkintai_mcp.php`）は、Kurage 点検と同じ型です。起動時の確認、curl で取り次ぐ関数、`reply()`、メッセージのループは同じ作りで、違うのは、環境変数とヘッダーの名前、道具の配列 `$TOOLS` と `$MAP`、`initialize` で返す名前と説明文だけです。

窓口の側も、合言葉が空なら 404、違えば 401、間違いが続けば 429、という並びは同じです。Kurage Kintai では、これに加えて、AI からの呼び出しを監査ログに残しています。

新しい製品に MCP を足すときは、ブリッジを写して名前と道具を書き換え、製品本体に窓口の関数を1つ足します。

## MCPサーバーの一覧: 窓口が入っている当社の製品

Kurage App Store に出している製品のうち、PHP の MCPサーバーのファイルを読んで確かめたものを並べます。ブリッジと窓口に分けた型のほかに、製品と同じサーバーに置いて直接動かす型のものもあります。Python で書いた MCPサーバーの製品は、この表に入れていません。

| 製品 | AI ができること |
|---|---|
| Kurage 点検 | 読むだけ（設備の状態・点検の記録） |
| Kurage Kintai | 読むだけ（打刻・月の集計・打刻漏れ） |
| Kurage 勤怠 保育園版 | 読むだけ（勤怠・配置基準の判定） |
| Kurage AI MOM | 読むだけ（確定した議事録） |
| Kurage Vibe Groupware | 読むだけ（メッセージ・掲示・予約など） |
| Kurage ファイル共有 | 読むだけ（ファイル名・リンクの状態・記録） |
| Kurage 予約・受付 | 読むだけ（予約・空いている枠・集計） |
| Kurage HR Post | 読むだけ（職の一覧・引き継ぎの記録） |
| Kurage Architect | 読むだけ（要件・未決事項） |
| Kurage お客様アンケート | 読むだけ（集計・低い評価の回答） |
| Kurage Security Check | 読むだけ（保存した診断の結果） |
| Kurage Track & GEO & SEO | 読むだけ（診断の結果・訪問の集計） |
| Kurage 建設業許可 期限管理 | 読むだけ（許可の期限） |
| Kurage 陳情・名簿 | 読むだけ（陳情・名簿の集計・行事の出欠） |
| Kurage 入札情報ナビ | 読むだけ（入札公告の検索） |
| Kurage 経営者の制度カレンダー | 読むだけ（関係する制度の変更） |
| Kurage 取引先チェック | 画面と同じ照合を呼ぶ |
| Kurage 取適法チェック | 画面と同じ判定を呼ぶ |
| Kurage 最低賃金・賃上げ助成金チェック | 画面と同じ計算を呼ぶ |
| Kurage 法令チェックシートAI | 画面と同じ質問でチェックシートを作る |
| Kurage 広告表現チェック | 画面と同じ点検を呼ぶ |
| Kurage NISA 枠計算・試算 | 枠の計算を呼ぶ |
| Kurage Light ChatBot | 資料を読む。資料の下書きを置くまで |
| Kurage CRM Agent | 台帳を読む。日報を出す（下書きになる） |
| Kurage Deal Desk | 商談を読む。記録の下書きを出すまで |
| Kurage テレアポCRM・SFA | 読むことと、架電の結果の記録まで |
| Kurage Web Order | 受注を読む。状態と出荷の情報を入れる |
| Kurage LINE CRM | 相談を読む。ノートと連絡先を書く |
| Kurage Memo | メモを読む・作る・書き足す・書き換える |
| Kurage Vibe-Cart | 商品の登録と更新、受注の確認と印付け |
| Kurage DB Agent | 宣言した表・列・操作の範囲で読み書き |

下書きまでの製品では、承認するのは人です。Kurage LINE CRM の LINE の送信と、Kurage Memo の削除は、設定で許したときだけ道具に出ます。

## 確かめたこと

手元で Kurage 点検の窓口を立て、次のことを通しました。

- 合言葉の違う呼び出しは、401 になる
- 10分のうちに10回間違えると、429 で止まる
- GET は断る
- 読み出しの4種（`kt_summary`・`kt_equipment`・`kt_due`・`kt_records`）が返る
- ブリッジを通して、`initialize`・`tools/list`・`tools/call` が通る
- デモでは、窓口が閉じている

## 確かめていないこと

- 実際の Claude Code・Claude Desktop に登録しての動き。確かめたのは、ブリッジに JSON-RPC を直接流すところまでです
- Codex など、ほかの AI のアプリからの動き
- 設備や記録の数が多いときの、返事の大きさと時間
- 間違いの回数を残すファイルに、多くの接続元から同時に書き込みが来たときの動き

## この実装で動いている Kurage 点検

Kurage 点検は、消火器、AED、フォークリフト、社用車といった設備に QRラベルを貼り、スマホで撮って、良・不良と写真を記録する設備点検アプリです。合言葉を設定すれば、Claude などの AI から設備の状態と点検の記録を読めます。AI は読むだけで、設備の登録も、記録の追加・修正・削除もできません。

デモでは、AI の窓口は閉じています。窓口が開くのは、自社のサーバーに置いて、設定ファイルに合言葉を入れたときだけです。デモでは、QRコードの撮影から点検の記録までの画面を試せます。

自社のサーバーに置いて使う形で、Kurage App Store に出しています。ソースが付くので、AI に渡す道具や返す項目を、自社の決まりに合わせて直せます。

- [Kurage 点検のデモ](https://proto.exbridge.jp/ktenken/#ref=vibeblog-mcp-server)
- [Kurage 点検の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=5fa4d3eefd3be9c8#ref=vibeblog-mcp-server)
- [QRコード読み取りの実装をまとめた記事（getUserMedia と ZXing）](https://exbridge.jp/vibeblog/2026-12-09-qr-yomitori-browser-getusermedia-zxing.html)
- [Kurage 点検を御社の設備に合わせて2日でつくる回（2日シリーズ 第82弾）](https://kappstore.exbridge.jp/ai-2days-tenken#ref=vibeblog-mcp-server)

いま使っている業務システムに MCP の窓口を足したい、AI に渡す範囲を決めたうえで社内のデータを読ませたい、という場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=mcp%E3%82%B5%E3%83%BC%E3%83%90%E3%83%BC%20%E4%BD%9C%E3%82%8A%E6%96%B9&ref=vibeblog-mcp-server#form)からどうぞ。
