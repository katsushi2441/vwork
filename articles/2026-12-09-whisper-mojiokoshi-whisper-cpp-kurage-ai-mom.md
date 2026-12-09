---
title: "Whisper の文字起こしを自社サーバーで実装｜whisper.cpp と large-v3-turbo で作った AI議事録システム Kurage AI MOM"
emoji: "🎙️"
type: "tech"
topics: ["whisper", "whispercpp", "文字起こし", "ffmpeg", "php"]
description: "Whisper の文字起こしを、自社のサーバーの中だけで動かした実装の記録です。whisper.cpp をビルドし、large-v3-turbo のモデルを置き、ffmpeg で 16kHz モノラルに直して whisper-cli を呼びます。沈黙の区間に実在しない発言が出る穴を VAD でふさいだ話と、文字起こしのあと議事録の下書きを作る部分を、AI議事録システム「Kurage AI MOM」のコード付きで書きました。"
seo_title: "Whisper文字起こしをwhisper.cppで実装｜VADの穴"
head_keyword: "Whisper 文字起こし"
og_stat: "Whisper文字起こし"
og_stat_label: "whisper.cpp で自社サーバーに"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "会議の録音を外に出さずに Whisper で文字起こしする。沈黙の区間に出てくる「言っていない発言」をどう止めたか"
title_blogger: "whisper.cpp と large-v3-turbo を CPU だけで動かし、文字起こしから議事録の下書きまでを PHP で組んだ記録"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「whisper」は Google の検索数で月14,800回、「whisper 文字起こし」が4,400回、「whisper cpp」が1,000回、「whisper large v3 turbo」が320回、「whisper ローカル」が210回あります。Whisper で文字起こしをしたい人、それも自分のマシンで動かしたい人が、これだけいます。

当社は、会議の録音を入れると文字起こしをして、議事録の下書きまで作る AI議事録システム **Kurage AI MOM** を開発しました。文字起こしは、同じサーバーに置いた whisper.cpp で行います。録音を外のサービスへ送りません。この記事では、その文字起こしに使った部品と、組むときに踏んだ穴を書きます。

- [Kurage AI MOM の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=cd1eda3248c87920#ref=vibeblog-whisper)

## 使った部品

| 役目 | 部品 |
|---|---|
| 文字起こし | whisper.cpp の `whisper-cli` |
| モデル | `ggml-large-v3-turbo.bin` |
| 沈黙を除く | silero VAD（`ggml-silero-v5.1.2.bin`） |
| 音声の変換 | ffmpeg（16kHz・モノラルの wav へ） |
| 議事録の下書き | Ollama の gemma4（`gemma4:12b-it-qat`） |
| 画面と保存 | PHP のファイル1本と SQLite |

Python の Whisper や faster-whisper は使っていません。whisper.cpp は C++ で書かれた Whisper の実装で、ビルドすると `whisper-cli` という実行ファイルが1つできます。PHP からは、それをコマンドとして呼ぶだけです。Python の環境をサーバーに作らずに済みます。

## whisper.cpp をビルドして、モデルを置く

ビルドは、whisper.cpp の README にある2行のままです。

```bash
cmake -B build
cmake --build build -j --config Release
```

当社のサーバーのビルド結果（`CMakeCache.txt`）を見ると、Release ビルド、CUDA は切、OpenMP は入、という設定でした。GPU を使わない、CPU だけのビルドです。できた `build/bin/whisper-cli` を使います。

モデルは、whisper.cpp の `models/` にある取得用のスクリプトで落とします。

```bash
bash models/download-ggml-model.sh large-v3-turbo   # ggml-large-v3-turbo.bin（約1.6GB）
bash models/download-vad-model.sh silero-v5.1.2     # ggml-silero-v5.1.2.bin（865KB）
```

モデルは大きいので、当社のサーバーではプログラムとは別のディスクに置いています。置いた場所は、設定ファイルに書きます。Kurage AI MOM の文字起こしの設定は、この4行です（パスは見本です）。

```php
define('KAIMOM_WHISPER_BIN', '/usr/local/bin/whisper-cli');
define('KAIMOM_WHISPER_MODEL', '/usr/local/share/kaimom/ggml-large-v3-turbo.bin');
define('KAIMOM_WHISPER_THREADS', 8);       // CPUコア数に合わせる
define('KAIMOM_WHISPER_VAD_MODEL', '/usr/local/share/kaimom/ggml-silero-v5.1.2.bin');
```

## ffmpeg で 16kHz モノラルの wav に直す

Whisper が受け取る音声は、16kHz・モノラルです。IC レコーダーやスマホの録音は m4a のことが多いので、ffmpeg で直してから渡します。

```php
function km_prepare_wav($audioPath) {
    $ext = strtolower(pathinfo($audioPath, PATHINFO_EXTENSION));
    if (in_array($ext, array('wav','mp3','flac'), true)) { return array($audioPath, false); }
    $wav = $audioPath . '.16k.wav';
    $cmd = escapeshellcmd(KAIMOM_FFMPEG) . ' -y -i ' . escapeshellarg($audioPath)
         . ' -ar 16000 -ac 1 -f wav ' . escapeshellarg($wav) . ' 2>&1';
    exec($cmd, $out, $rc);
    if ($rc !== 0 || !is_file($wav)) {
        throw new RuntimeException('ffmpeg変換に失敗: ' . implode(' / ', array_slice($out, -3)));
    }
    return array($wav, true);
}
```

`-ar 16000` がサンプリング周波数、`-ac 1` がモノラルです。

wav・mp3・flac は、変換せずにそのまま渡しています。`whisper-cli` が自分で読めて、16kHz への変換も中でやるためです。44.1kHz の wav をそのまま渡して、文字起こしが返ることを確かめました。ffmpeg が要るのは、m4a や aac、webm などを受けるときだけです。

受け取る拡張子は、決めたものだけにしています（wav・mp3・m4a・mp4・aac・flac・ogg・oga・webm・wma・amr・3gp）。ファイル名はコマンドに入るので、`escapeshellarg` を必ず通します。

## whisper-cli を呼ぶ

呼び出しは、これだけです。

```php
$of = $audioPath . '.whisper';
$cmd = escapeshellcmd(KAIMOM_WHISPER_BIN)
     . ' -m ' . escapeshellarg(KAIMOM_WHISPER_MODEL)
     . ' -l ja -t ' . (int)KAIMOM_WHISPER_THREADS
     . ' -oj -of ' . escapeshellarg($of);
if (KAIMOM_WHISPER_VAD_MODEL !== '' && is_file(KAIMOM_WHISPER_VAD_MODEL)) {
    $cmd .= ' --vad -vm ' . escapeshellarg(KAIMOM_WHISPER_VAD_MODEL);
}
$cmd .= ' --no-prints ' . escapeshellarg($wav) . ' 2>&1';
exec($cmd, $out, $rc);
```

引数の意味は次のとおりです。

| 引数 | 意味 |
|---|---|
| `-m` | モデルのファイル |
| `-l ja` | 言語を日本語に決める |
| `-t` | 使うスレッドの数 |
| `-oj` `-of` | 結果を JSON のファイルに書く |
| `--vad` `-vm` | 沈黙を除く（次の章） |
| `--no-prints` | 結果のほかは何も出さない |

結果は、画面に出る文字を拾わず、`-oj` で書かせた JSON を読みます。JSON には、区切りごとに開始と終了の時刻（ミリ秒）と文字が入っています。

```php
foreach ($d['transcription'] as $t) {
    $from = isset($t['offsets']['from']) ? $t['offsets']['from'] / 1000.0 : 0;
    $to   = isset($t['offsets']['to'])   ? $t['offsets']['to'] / 1000.0   : 0;
    $txt  = trim(isset($t['text']) ? $t['text'] : '');
    if ($txt === '') { continue; }
    $segs[] = array(round($from, 2), round($to, 2), $txt);
}
```

画面では、全文の各行の頭に、この開始の時刻を「分:秒」で出しています。録音を聞き直すときに、どのあたりかの目安になります。中身が空の区切りは捨てます。

## 踏んだ穴：沈黙の区間に、言っていない発言が出る

いちばん大きい穴は、これでした。

会議の録音は、話している時間より、黙っている時間のほうが長いことがあります。最初の版は、録音をそのまま `whisper-cli` に渡していました。すると、沈黙の区間に、誰も言っていない文が出ました。

24秒の読み上げを4回並べ、間に30秒・45秒・30秒の沈黙を入れた201秒の音声を作って測りました。沈黙は、完全な無音と、小さな雑音を入れたものの2種類です。

完全な無音のほうは、沈黙の区間に「ご視聴ありがとうございました」が2回出ました。これは見ればおかしいと分かります。

困ったのは、雑音を入れたほうです。沈黙の区間に、こう出ました。

```
1つ目、新しい予約システムの開発は10月2日の午前10時からです
```

読み上げた台本は「新しい予約システムの開発は佐藤さんが担当し、9月末までに試作版を作ります」「次回は9月2日の午前10時からです」です。会議に出てきた言葉を組み合わせた、それらしい別の文になっています。日付も変わっています。議事録を読んだ人は、これを誤りだと気づけません。

直し方は、沈黙を Whisper に渡さないことでした。whisper.cpp には、音声のある区間だけを取り出す VAD（音声区間検出）が入っています。モデルを置いて、`--vad -vm <モデル>` を足すだけです。

同じ201秒の音声で、足す前と後を測った結果です。

| | VAD なし → あり |
|---|---|
| 完全な無音・かかった時間 | 320.9秒 → 92.4秒 |
| 雑音入り・かかった時間 | 478.1秒 → 165.2秒 |
| 言っていない発言（無音） | 2件 → 0件 |
| 言っていない発言（雑音入り） | 1件 → 0件 |

言っていない発言は、どちらも消えました。話した部分が削られることもありませんでした（雑音入りでも、4回分の28区切りがすべて残りました）。沈黙を処理しない分、時間も短くなりました。

残った問題もあります。長い沈黙のすぐあとの文は、開始の時刻が前へずれます。正しくは54.07秒のところが、42.1秒と出ました。VAD なしの30.0秒よりは近づきましたが、合ってはいません。

Kurage AI MOM では、VAD のモデルのパスが設定されていて、そのファイルがあるときだけ `--vad` を足します。設定が空でも、パスが間違っていても、VAD なしで動きます。設定の書き間違いで、文字起こしが止まらないようにするためです。

## 長い録音は、画面を待たせない

文字起こしは時間がかかるので、録音を受け取った画面の中では動かしません。録音を保存して「待ち」の状態で登録し、別に動かしておく PHP のプログラム（worker）が、3秒おきに待ちの録音を1本取り出して処理します。

```php
$st = km_db()->query("SELECT id FROM meetings WHERE status='queued' ORDER BY id LIMIT 1");
```

1本ずつ順番です。`whisper-cli` は `-t` で指定した数だけ CPU を使うので、2本を同時に動かすと取り合いになります。

録音を自分で分割することは、していません。1本の録音を、そのまま1回の `whisper-cli` に渡します。

## 文字起こしのあと、議事録の下書きを作る

文字起こしが終わると、全文を LLM に渡して、議事録の下書きを作ります。LLM は、自社のサーバーで動かす Ollama の gemma4 です。

```php
$body = array(
    'model' => KAIMOM_LLM_MODEL,
    'messages' => array(array('role' => 'user', 'content' => $prompt)),
    'stream' => false, 'format' => 'json',
    'options' => array('temperature' => 0.2, 'num_predict' => 1600),
);
/* gemma4系は思考型。think:false を必ず指定(隠れ推論トークン対策) */
if (stripos(KAIMOM_LLM_MODEL, 'gemma') !== false) { $body['think'] = false; }
$ch = curl_init(rtrim(KAIMOM_LLM_URL, '/') . '/api/chat');
```

決めたことは3つです。

**JSON で返させる。** `format` を `json` にし、概要・決定事項・ToDo（内容・担当・期限）・課題・次回、という決まった形で出させます。プロンプトには「文字起こしに無いことを書いてはいけません。推測で人名を作らないこと」と書いています。

**`think` を `false` にする。** gemma4 は、答える前に考える型のモデルです。指定しないと、考えるほうに出力の枠を使い切って、答えが空で返ることがあります。

**壊れた答えに備える。** 返ってきた文字から `{` と `}` の間だけを取り出して読みます。それでも読めないとき、LLM が落ちているときは、文字起こしの冒頭200字を概要の欄に入れただけの下書きにします。作り話で埋めません。

ここで作るのは下書きまでです。人が録音と全文を見比べて直し、承認したものだけが、確定した議事録になります。

## 確かめたこと

この記事を書くために、当社のサーバー（CPU は16スレッド・GPU は使わない）で動かしました。

- **24秒の読み上げ音声を、VAD ありで1回。** 8スレッドで14.7秒でした。8つの文に分かれ、数字と日付（10月15日・30万円・9月末・9月2日の午前10時）は台本どおりでした。「次回は」が「2回は」になった誤りが1か所ありました。
- **44.1kHz の wav をそのまま。** ffmpeg を通さずに渡して、同じ文字起こしが返りました。13.5秒でした。
- **自己テスト。** Kurage AI MOM に付けているテスト（whisper の JSON の読み取り、壊れた LLM の答えの扱いなど39件）は、すべて通りました。

時間は、毎回この数字になるわけではありません。9月に同じ24秒の音声を同じ設定（16スレッド）で6回測ったときは、17.7秒から93.0秒までばらつきました。ほかの処理も動いているサーバーで、ばらつく原因は特定できていません。

モデルの大きさも比べました。台本を読み上げた47秒の音声を small のモデルに渡すと、議題を述べた真ん中の部分がまるごと抜けました。large-v3-turbo では全部の文が出て、「進捗」が「新書」に、「見積書」が「三塚」になる、といった誤りが数か所でした。

## 確かめていないこと

- **実際の会議の録音での正しさ。** 測ったのは、1人が台本を読み上げた音声だけです。複数の人が話す会議、遠いマイク、方言では測っていません。
- **1時間を超える録音。** かかる時間も、途中で止まらないかも、測っていません。
- **GPU でのビルド。** CPU だけで動かしています。
- **VAD のしきい値の調整。** 既定のままです。小さい声の相づちが消えないかは、見ていません。
- **large-v3-turbo と small のほかのモデル。**
- **長い会議の下書き。** LLM に渡す文字起こしは、先頭の24,000字までにしています。それより長い会議では、後ろの部分が下書きに入りません。

話者の区別（誰が話したか）は、付けていません。Whisper は話者を分けないためです。必要なときは、人が全文に名前を書き足します。

## この実装で動いている Kurage AI MOM

Kurage AI MOM は、ここまで書いた部品で動いている AI議事録システムです。IC レコーダーやスマホで録った会議の録音を入れると、文字起こしをして、概要・決定事項・ToDo・課題・次回の下書きを作ります。人が録音と全文を見比べて直し、承認すると、確定した議事録になります。確定した議事録は、印刷と Markdown での書き出しができます。

自社のサーバーに置いて使う形で、Kurage App Store に出しています。録音も文字起こしも、自社のサーバーの外に出ません。ソースが付くので、議事録の項目やプロンプトを自社の会議に合わせて直せます。VAD の設定と、時間のばらつきを測った記録も、資料として付けています。

- [Kurage AI MOM の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=cd1eda3248c87920#ref=vibeblog-whisper)
- [AI議事録を、2日で御社と一緒につくる回（愛知県内の会社さま向け）](https://kappstore.exbridge.jp/ai-2days-aimom#ref=vibeblog-whisper)

Whisper の文字起こしを使う業務システム（議事録、電話の記録、面談の記録、現場の音声メモなど）を自社に合わせて作りたい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=whisper%20%E6%96%87%E5%AD%97%E8%B5%B7%E3%81%93%E3%81%97&ref=vibeblog-whisper#form)からどうぞ。
