---
title: "Gemma 4 を Ollama API で使う実装｜think: false を付けないと応答が空になる穴と、AIチャットボット Kurage Light ChatBot での指定"
emoji: "🪼"
type: "tech"
topics: ["gemma4", "ollama", "ローカルllm", "php", "python"]
description: "Gemma 4 を Ollama の API から業務システムで呼ぶときの実装の記録です。Gemma 4 は思考型のモデルなので、think: false を付けないと response が空で done_reason が length になります。当社のサーバーで測った結果と、/api/generate と OpenAI 互換 API のそれぞれでの直し方を、AIチャットボット「Kurage Light ChatBot」と動画生成システムのコード付きで書きました。"
seo_title: "Gemma 4 を Ollama API で使う｜think: false で空応答を直す"
head_keyword: "Gemma4 Ollama API"
og_stat: "Gemma4 Ollama"
og_stat_label: "think: false で空応答を直す"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "Ollama で Gemma 4 を呼んだら応答が空だった。原因は思考で、直すのは1行だった"
title_blogger: "Gemma 4 を Ollama の API から業務システムで使うときに、think: false と reasoning_effort を指定している理由"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「ollama」は Google の検索数で月49,500回、「gemma4」が14,800回、「ollama api」が720回、「gemma4 ollama」が480回、「gemma 4 使い方」が320回あります。自社のサーバーで生成AIを動かし、業務システムから呼びたい人が、これだけいます。

当社は、Gemma 4 を当社のサーバーの Ollama で動かし、複数のシステムから API で呼んでいます。その中で、応答が空で返ってくる穴を踏みました。この記事では、その症状と直し方を、実際に動いているコードと測った結果で書きます。最後に、この指定で公開デモが動いている AIチャットボット **Kurage Light ChatBot** を紹介します。

- [Kurage Light ChatBot のデモ（当社の商品カタログを資料にした実物です）](https://proto.exbridge.jp/klchatbot/#ref=vibeblog-gemma4-ollama)
- [Kurage Light ChatBot の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=224e141f77bd07a8#ref=vibeblog-gemma4-ollama)

## 使った部品

| 役目 | 部品 |
|---|---|
| 生成AIを動かす | Ollama 0.30.9 |
| モデル | `gemma4:12b-it-qat`（11.9B・Q4_0） |
| Ollama の本来の API | `/api/generate` と `/api/chat` |
| OpenAI 互換の API | `/v1/chat/completions` |
| 呼ぶ側（動画生成システム） | Python の requests |
| 呼ぶ側（AIチャットボット） | PHP の curl |

## 症状：エラーにならず、応答だけが空になる

Gemma 4 は、答えを書く前に考える「思考型」のモデルです。Ollama の API では、何も指定しないと思考が入ります。

困るのは、その思考が出力の上限（`num_predict`）を先に使うことです。上限を思考だけで使い切ると、答えは1文字も出ません。HTTP は 200 で、エラーの文もありません。`response` が空で、`done_reason` が `length` になって返ってきます。

Ollama を再起動しても直りません。Ollama が壊れているのではなく、指定が足りないためです。当社の運用メモには「空の応答を、Ollama の故障と見誤らないこと」と書いてあります。

## 当社のサーバーで測った結果

同じ問いを、当社のサーバーの Ollama に4回投げて比べました。問いは「有給休暇の申請の手順を、社内FAQの答えとして3文で書いてください。」、`temperature` は 0、出力の上限は 200 トークンです。回数は、それぞれ1回です。

| 呼び方 | 結果 |
|---|---|
| `/api/generate`・think の指定なし | `response` 0字・`done_reason: length`・4.25秒 |
| `/api/generate`・`"think": false` | `response` 380字・`done_reason: length`・3.47秒 |
| `/v1/chat/completions`・指定なし | `content` 0字・`reasoning` 631字・`finish_reason: length`・3.37秒 |
| `/v1/chat/completions`・`"reasoning_effort": "none"` | `content` 380字・`reasoning` なし・3.35秒 |

分かったことは3つです。

指定なしでは、どちらの API でも答えは0字でした。200 トークンは、すべて思考に使われています。

`/api/generate` では、think を指定しなかったとき、思考の文は応答のどこにも入っていませんでした。`response` も `thinking` も空です。応答だけを見ても、何に 200 トークンを使ったのかが分かりません。OpenAI 互換の API では、`message` に `reasoning` という欄が付き、631字の思考が入っていました。

`done_reason` は、`"think": false` を付けた回も `length` でした。こちらは、答えが 200 トークンの上限で途中で切れたためです。つまり、`done_reason` だけを見ても、空の応答は見分けられません。`response` が空かどうかを見ます。

## /api/generate には "think": false を付ける

直し方は、リクエストの JSON に1行足すだけです。当社の動画生成システムで、テロップを作らせている処理は次のとおりです。

```python
def _call_ollama(prompt: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        # gemma4は思考型: think無効化しないと隠れ推論がnum_predictを食い潰す
        "think": False,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 4000},
    }
    resp = requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=OLLAMA_TIMEOUT)
    resp.raise_for_status()
    return (resp.json().get("response") or "").strip()
```

ここで決めていることが3つあります。

- **`think` は `options` の中ではなく、`model` と同じ階層に書く。** Python では `False`、JSON にすると `false` です。
- **コメントを残す。** この1行は、あとから読む人には何のためのものか分かりません。消されないように、なぜ要るのかをその行の上に書いています。
- **タイムアウトを決めておく。** この処理は 300 秒です。環境変数で変えられるようにしています。

台本を作る・直させる処理も同じ形で、Ollama に渡す指定の5か所すべてに `"think": False` を書いています。台本を直させる処理の `num_predict` は 8192 です。コードのコメントには「think無効化しないと隠れ推論がnum_predictを食い潰しJSONが尻切れになる」と残してあります。

## JSON で返させるときは、受け取る側で確かめる

台本やテロップは、JSON で返させています。指定は、プロンプトの中の「このJSONだけを出力。他の文章・コードフェンス禁止」という文です。受け取る側では、コードフェンス（```）で囲まれて返ってきても読めるように、フェンスを外し、最初の `{` から対応する `}` までを取り出してから `json.loads` に渡しています。

```python
def _extract_json(text: str) -> dict | None:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    if start < 0:
        return None
    ...
```

読めなかったときは、例外で止めません。台本を直させる処理は、失敗したら直す前の台本をそのまま使って先へ進みます。生成AIの応答は、空のことも、形が崩れていることもある、という前提で組んでいます。

## OpenAI 互換の API では reasoning_effort を none にする

Ollama には、OpenAI と同じ形で呼べる `/v1/chat/completions` もあります。OpenAI 向けに書いたシステムを、宛先を変えるだけでつなげます。Kurage Light ChatBot も、この形で生成AIを呼びます。

```php
function klc_payload($msgs, $stream, $tools = null, $tool_choice = null) {
    $p = array(
        'model'       => defined('KLC_MODEL') ? KLC_MODEL : 'deepseek-chat',
        'messages'    => $msgs,
        'stream'      => (bool)$stream,
        'temperature' => defined('KLC_TEMPERATURE') ? (float)KLC_TEMPERATURE : 0.5,
        'max_tokens'  => defined('KLC_MAX_TOKENS') ? (int)KLC_MAX_TOKENS : 1200,
    );
    ...
}
```

この形で Gemma 4 を呼ぶと、上の表の3行目のとおり `content` が空になります。こちらで思考を切る指定は、`reasoning_effort` を `none` にすることでした。

Kurage Light ChatBot の公開デモは、当社のサーバーの Gemma 4 で答えています。デモの PHP はレンタルサーバーにあり、当社のサーバーの Ollama へは直接届きません。間に中継のプログラムを置き、そこでこの指定を足しています。

```python
req["model"] = MODEL                 # 頼まれたモデル名は使わない（gemma4 固定）
req["reasoning_effort"] = "none"     # gemma4 は思考型。切らないと空応答になる
try:
    req["max_tokens"] = min(int(req.get("max_tokens") or PASS_MAX_TOKENS), PASS_MAX_TOKENS)
except (TypeError, ValueError):
    req["max_tokens"] = PASS_MAX_TOKENS
```

中継では、ほかにも歯止めを入れています。モデル名は、頼まれた名前を使わずに Gemma 4 に固定します。`max_tokens` は 2000 までに抑えます。同時に受けるのは2本までで、それを超えた分は 30 秒待って空かなければ「busy」を返します。公開のデモが GPU を詰まらせて、ほかのシステムの処理を止めないようにするためです。

## 空の応答を、利用者に見せない

指定を入れても、接続が切れる、混み合う、といった理由で答えが空になることはあります。Kurage Light ChatBot は、逐次表示で1文字も受け取れなかったとき、空のままにせず、決まった文を出します。

```php
if ($state['full'] === '' && !$state['aborted']) {
    echo "申し訳ありません。AIへの接続でエラーが発生しました。少し時間を置いてお試しください。";
    @ob_flush(); @flush();
    return false;
}
```

タイムアウトは、逐次表示で 180 秒、まとめて受け取る呼び出しで 120 秒です。利用者がページを閉じたら、`connection_aborted()` で気づいて、そこで受信を止めます。

## 確かめたこと

- 当社のサーバーの Ollama（0.30.9・`gemma4:12b-it-qat`）で、上の表の4回を実際に呼び、応答の字数・`done_reason`・かかった時間を記録しました。
- `"think": false` は、当社の動画生成システムの台本・テロップの処理に入っています。
- `reasoning_effort` を `none` にする指定は、Kurage Light ChatBot の公開デモが通る中継に入っています。
- 公開デモ、販売ページ、2日シリーズのページが開くことを確かめました。

## 確かめていないこと

- Gemma 4 のほかの大きさ（`gemma4:e4b`・`gemma4:26b`）で、同じ結果になるか
- 出力の上限を大きくしたとき、思考のあとに答えまで届く境目
- `"think": true` と明示したときの応答の形
- Ollama のほかの版での動き
- 思考を切ったときと切らないときの、答えの質の違い
- Kurage Light ChatBot を、中継を通さずに Ollama の OpenAI 互換の API へ直接つないだときの動き

## この指定で公開デモが動いている Kurage Light ChatBot

Kurage Light ChatBot は、フォルダに置いた Markdown の資料に基づいて答える AIチャットボットです。本体は PHP のファイル1本で、データベースのサーバーは要りません。お客様向けの FAQ にも、合言葉で入る社内向けの窓口にも使えます。答えの下には、参照した資料の名前が出ます。資料に無いことは「資料にありません」と答えるように指示しています。

生成AIは、OpenAI 互換の API で呼びます。製品の既定は DeepSeek で、設定ファイルの `KLC_API_BASE` と `KLC_MODEL` を書き換えると、ほかの生成AIに替えられます。公開デモは、この2つを当社の中継と `gemma4:12b-it-qat` に向けて動かしています。

製品の本体は、`reasoning_effort` を送りません。Gemma 4 のような思考型のモデルを Ollama で直接つなぐ場合は、この記事の指定を足す必要があります。足す場所は、上に載せた `klc_payload` です。ソースコードが付くので、自社で使うモデルに合わせて直せます。

- [Kurage Light ChatBot のデモ](https://proto.exbridge.jp/klchatbot/#ref=vibeblog-gemma4-ollama)
- [Kurage Light ChatBot の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=224e141f77bd07a8#ref=vibeblog-gemma4-ollama)
- [2日（8時間）でエンジニアと一緒につくる AIチャットボットの回](https://kappstore.exbridge.jp/ai-2days-chatbot#ref=vibeblog-gemma4-ollama)
- [AIチャットボットを2日で作る回の内容をまとめた記事](https://exbridge.jp/vibeblog/2026-12-03-ai-chatbot-2days-kurage-light-chatbot.html#ref=vibeblog-gemma4-ollama)

自社のサーバーで動かす生成AIを、業務システム（社内の問い合わせ窓口、文書の要約、帳票の読み取りなど）につなぎたい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=gemma4%20ollama&ref=vibeblog-gemma4-ollama#form)からどうぞ。
