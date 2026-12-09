---
title: "Chrome DevTools MCP を入れずに、CDP に websocket で直接つなぐ Python を Claude Code に書かせる｜スマホ幅は window-size では出ない（実測）"
emoji: "🔌"
type: "tech"
topics: ["chrome", "cdp", "claudecode", "python", "e2e"]
description: "当社は Chrome DevTools MCP を入れていません。Chrome DevTools Protocol（CDP）に websocket で直接つなぐ短い Python のスクリプトを Claude Code に書かせ、走らせて結果を読ませています。Chrome の起動、つなぎ方、命令を送る関数、スマホ幅の出し方、ページ全体の撮り方を、設備点検アプリ「Kurage 点検」の通し試験のコードと今日の実測で書きました。"
seo_title: "Chrome DevTools MCP を入れず CDP に Python で直接つなぐ"
head_keyword: "Chrome DevTools"
og_stat: "Chrome DevTools Protocol"
og_stat_label: "CDP に Python で直接つなぐ"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "Chrome を Python から websocket で直接動かす。関数2つで足りた、Chrome DevTools Protocol の通し試験の中身"
title_blogger: "headless Chrome の window-size を 390 にしても、ページの幅は 500 だった。スマホ幅の画面確認を CDP でやり直した記録"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「chrome devtools mcp」は Google の検索数で月2,400回あります。近い言葉では「puppeteer」が2,900回、「chrome devtools protocol python」が390回、「chrome devtools protocol」が210回、「chrome devtools mcp claude code」が90回でした。

先に書いておくと、当社は Chrome DevTools MCP を入れていません。この記事を書く前にも Claude Code の設定を見直しましたが、Chrome DevTools の MCP サーバーは登録がありませんでした。使っていないので、その使い方や、どちらが良いかの比較は、この記事には書きません。

当社がやっているのは、Chrome DevTools Protocol（以下 CDP）に websocket で直接つなぐ短い Python のスクリプトを Claude Code に書かせて、走らせて、結果を読ませる形です。設備点検アプリ **Kurage 点検** の通し試験で動いているコードを使って、CDP につなぐところだけを順に書きます。

- [Kurage 点検のデモ（見本の設備が入っています）](https://proto.exbridge.jp/ktenken/#ref=vibeblog-chrome-devtools)
- [同じ製品の確認を Playwright でやっている部分は、こちらの記事に書きました](https://exbridge.jp/vibeblog/2026-12-09-playwright-claude-code-gamen-kakunin-kurage-tenken.html#ref=vibeblog-chrome-devtools)

## 使った部品

| 役目 | 部品 |
|---|---|
| ブラウザ | Google Chrome 137（`--headless=new`） |
| CDP につなぐ | Python の websocket-client 1.8.0（`import websocket`） |
| それ以外 | Python の標準ライブラリ（json、subprocess、tempfile、urllib、base64 など） |
| 対象 | Kurage 点検の公開デモ |

通し試験のスクリプト `tests/e2e.py` は80行足らずです。外から入れているライブラリは websocket-client の1つだけです。

## MCP を足さず、スクリプトを書かせる形にしている理由

当社の事実として言えることを2つ書きます。

1つ目は、操作の手順がファイルに残ることです。一覧を開く、QRコードを撮る画面へ進む、点検表を保存する、という手順は `e2e.py` に書いてあり、製品のリポジトリの中に置いてあります。別の日の、別の会話の Claude Code でも、同じコマンドを1つ走らせれば同じ確認になります。

2つ目は、結果が文字で返ってくることです。スクリプトは画面ごとに1行ずつ結果を出し、問題があれば終了コードを1にします。Claude Code はその出力を読んで、直すところを決めます。

MCP サーバーを使う形と比べてどうかは、当社には言えません。足さなくても用が足りている、というところまでが事実です。

## Chrome を起動して、websocket の URL を手に入れる

まず Chrome を起動します。カメラの代わりに動画を流す引数は Playwright の記事に書いたので、ここでは省いています。

```python
prof = tempfile.mkdtemp(prefix='ktenken-e2e-')
proc = subprocess.Popen(['google-chrome', '--headless=new', '--no-sandbox', '--hide-scrollbars',
                         f'--user-data-dir={prof}', '--remote-debugging-port=0', 'about:blank'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
```

`--remote-debugging-port=0` と書くと、空いているポートを Chrome が自分で選びます。番号を決め打ちにしないので、ほかの Chrome やほかの試験とぶつかりません。選ばれた番号は、プロファイルのフォルダにできる `DevToolsActivePort` というファイルに書かれます。

```python
for _ in range(100):
    f = os.path.join(prof, 'DevToolsActivePort')
    if os.path.exists(f): port = open(f).read().split()[0]; break
    time.sleep(0.1)
tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json'))
ws = websocket.create_connection([t for t in tabs if t['type'] == 'page'][0]['webSocketDebuggerUrl'],
                                 timeout=60, suppress_origin=True)
```

今日見たところ、このファイルの中身は2行で、1行目がポート番号でした。スクリプトが使うのは1行目だけです。

その番号の `/json` を HTTP で読むと、開いているタブの一覧が JSON で返ります。今日の一覧には、`type` が `background_page` のものと `page` のものが1つずつ入っていました。`type == 'page'` で絞っているのはそのためで、先頭の1件をそのまま使うと、画面ではないほうにつながります。

`suppress_origin=True` も外せません。これを付けずにつないでみたところ、Chrome は「403 Forbidden」を返して接続を断りました。エラーの文は、その Origin からの websocket の接続を断った、という内容でした。当社は、ライブラリの側で Origin のヘッダーを付けない形にしています。

## 命令を送る関数は cmd と js の2つ

つないだあとに使う関数は2つです。

```python
n = [0]
def cmd(m, **p):
    n[0] += 1; ws.send(json.dumps({'id': n[0], 'method': m, 'params': p}))
    while True:
        r = json.loads(ws.recv())
        if r.get('id') == n[0]: return r.get('result', {})
def js(e): return cmd('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True).get('result', {}).get('value')
```

CDP のやりとりは JSON です。こちらから `id`・`method`・`params` を送ると、同じ `id` の付いた返事が1つ返ります。`cmd()` は番号を1つ進めて送り、同じ番号の返事が来るまで読み続けます。

読み続ける形にしているのは、返事のあいだに、頼んでいない通知が混ざるからです。`Page.enable` を送ったあとでページを開くと、読み込みが終わるまでに `Page.frameNavigated` や `Page.loadEventFired` など、`id` の無い通知が今日は6通届きました。`cmd()` はそれを読み飛ばしています。

`js()` は、ページの中で JavaScript を実行して値を受け取る関数です。`Runtime.evaluate` に付けている2つの指定は、どちらも今日、有り無しで比べました。

- **`returnByValue=True`。** 配列を返す式で比べると、付けたときは `value` に中身の配列が入って返りました。付けないときは `objectId` や `description` が返り、`value` はありませんでした。
- **`awaitPromise=True`。** 0.3秒後に題名を返す Promise で比べると、付けたときは題名の文字列が返り、付けないときは空のオブジェクトが返りました。

ボタンを押すのも、入力欄に文字を入れるのも、`js()` で済ませています。

```python
js("document.getElementById('allok').click(); document.getElementById('who').value='試験 太郎'")
js("document.querySelector('form button.btn.big').click()")
```

自社で作った画面なので、要素の id が分かっていて、`click()` で足りています。

気を付ける点が1つあります。存在しないメソッドを送ると、Chrome は `result` の代わりに `error` の入った返事を返します。`error` を見ずに `result` だけを取り出す書き方だと、メソッド名を打ち間違えても、空の結果のまま先へ進んでしまいます。そこで `cmd()` には、`error` があったらその場で止める2行を足しました。足したあとも、通し試験は前と同じく12画面を通っています。

```python
if r.get('id') == n[0]:
    if 'error' in r: raise SystemExit(f'CDP の命令が失敗: {m} / {r["error"]}')
    return r.get('result', {})
```

## スマホ幅は window-size ではなく setDeviceMetricsOverride で出す（今日の実測）

当社には「headless の Chrome で `--window-size=390,844` と書いても、スマホの幅で描いた画面にはならない」という経験則がありました。今日、Kurage 点検のデモの紹介ページで測り直しました。

| 撮り方 | 結果 |
|---|---|
| `--screenshot` と `--window-size=390,844` | 画像は 390×844 |
| `--window-size=390,844` で起動し、CDP で幅を読むだけ | `innerWidth` 500、`scrollWidth` 500、倍率1。画像は 500×705 |
| CDP で `setDeviceMetricsOverride`（390×844・倍率2・`mobile=True`） | `innerWidth` 390、`scrollWidth` 390、倍率2。画像は 780×1688 |

1行目だけを見ると、390×844 の画像ができているので、スマホの幅で撮れたように見えます。ところが、同じ引数で起動した Chrome に CDP でつないで幅を読むと、ページが見ている幅は 500 でした。

画像を開くと違いが分かります。1行目の画像は、ヘッダーに3つ並ぶボタンのうち右端の1つが写っておらず、見出しも右の端で文字が切れていました。幅 500 で描いた画面の、左から 390 だけを切り取った絵です。経験則のとおり、`--window-size` が決めていたのは画像の切り取りの幅で、ページの幅ではありませんでした。この画像を見て「スマホで右が切れている」と直し始めると、無い不具合を追うことになります。

`e2e.py` は、ページを開く前に次の1行を送っています。

```python
cmd('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=2, mobile=True); cmd('Page.enable')
```

これで `innerWidth` は 390 になり、見出しは幅 390 の位置で折り返しました。ページ全体の高さ（`scrollHeight`）も、幅 500 のときの 4826 から 5248 に変わっています。

PC の幅に切り替えるときは、同じ命令を値を変えて送り直します。`e2e.py` は Chrome を起動し直さずに、続けて PC 幅の画面を撮っています。

```python
cmd('Emulation.setDeviceMetricsOverride', width=1280, height=900, deviceScaleFactor=1, mobile=False)
```

500 という数がどこから来るのかは、調べていません。

## ページ全体を1枚に撮る

画面を撮るのは `Page.captureScreenshot` です。

```python
d = cmd('Page.captureScreenshot', format='png', captureBeyondViewport=full)
open(p, 'wb').write(base64.b64decode(d['data']))
```

返事の `data` に、PNG が base64 の文字列で入ってきます。

`captureBeyondViewport` は、画面に見えている範囲の外まで撮るかどうかの指定です。今日の紹介ページでは、`False` だと 780×1688、`True` だと 780×10496 の画像になりました。10496 は、ページ全体の高さ 5248 に倍率の2を掛けた数です。スクロールしながら何枚も撮ってつなぐ処理は書いていません。

## ページの移動は、状態を自分で見に行って待つ

```python
def go(u): cmd('Page.navigate', url=u); time.sleep(0.4); wait("document.readyState==='complete'")
```

`Page.navigate` の返事は、読み込みが終わる前に返ってきます。今日の返事に入っていたのは `frameId` と `loaderId` だけでした。そこで、`js()` で `document.readyState` を0.3秒おきに見て、`complete` になるまで待っています。

ボタンを押したあとも同じ形です。「エラーの文が出た」「保存の結果が出た」といった条件を JavaScript の式で書き、真になるまで見に行きます。通知を受け取って待つ作りにはしていません。見に行く形なら `cmd()` と `js()` のままで書けます。

待ち切れたときに画面の文を一緒に出す工夫は、[Playwright の記事](https://exbridge.jp/vibeblog/2026-12-09-playwright-claude-code-gamen-kakunin-kurage-tenken.html#ref=vibeblog-chrome-devtools)に書きました。

## ログイン済みの Chrome のプロファイルを開かない

当社には、ふだん人が使っているログイン済みの Chrome のプロファイルを、試験のスクリプトで開かないという決まりがあります。

プロファイルは `tempfile.mkdtemp` で毎回新しく作り、`--user-data-dir` に渡します。ポートは0を指定して Chrome に選ばせ、番号は自分で作ったフォルダの中のファイルから読みます。こうしておくと、スクリプトがつなぐ先は、自分で起動した Chrome になります。

終わったら `finally` の中で Chrome を止め、フォルダを消します。

## 確かめたこと

2026年12月9日に、Chrome 137 と websocket-client 1.8.0 で確かめたことです。

- **通し試験。** `e2e.py` を1回走らせ、スマホ幅の10画面と PC 幅の2画面のすべてで「はみ出し=False」「PHPエラー=False」、最後の行は「問題のあった画面: なし」、終了コードは0でした。スマホ幅の画像の横は、すべて 780 でした。
- **幅の違い。** 上の表のとおりです。`--headless` と `--headless=new` のどちらで `--screenshot` を使っても、画像は 390×844 でした。
- **つなぎ方と返事の形。** `suppress_origin` を付けない接続が 403 で断られること、`id` の無い通知が混ざること、存在しないメソッドには `error` が返ること、`returnByValue` と `awaitPromise` の有り無しで返る値が変わることを、計測用のスクリプトで見ました。
- **後始末。** 計測と通し試験のあとに、Chrome のプロセスと使い捨てのフォルダは残っていませんでした。

## 確かめていないこと

- Chrome DevTools MCP を使った場合のこと。入れていないので、使い方も、速さや手間の比較も書けません。
- 137 以外の Chrome、ほかの OS、Chrome 以外のブラウザでの動き。幅が 500 になることも含めて、当社の1台での結果です。
- 実物のスマホでの表示。`setDeviceMetricsOverride` は、パソコンの Chrome の画面の大きさと倍率を変えているだけです。
- CDP のうち、ここに出てこないメソッド。使っているのは `Page.enable`、`Page.navigate`、`Page.captureScreenshot`、`Emulation.setDeviceMetricsOverride`、`Runtime.evaluate` の5つです。マウスやキーボードの操作を送ること、通知を受け取って待つ作りは、やっていません。
- タブを何枚も開く試験。通し試験が使うのは1つのタブです。

## この確認のやり方で作った Kurage 点検

Kurage 点検は、消火器、AED、フォークリフト、社用車といった設備に QRラベルを貼り、スマホで撮って、良・不良と写真を記録する設備点検アプリです。アプリを入れずにブラウザで動くので、スマホの幅で画面が横にはみ出さないことを、ここに書いたスクリプトで確かめながら作りました。

自社のサーバーに置いて使う形で、Kurage App Store に出しています。ソースが付くので、点検項目や画面を自社の設備に合わせて直せます。

- [Kurage 点検のデモ（スマホで開くと QRコードの撮影から試せます）](https://proto.exbridge.jp/ktenken/#ref=vibeblog-chrome-devtools)
- [Kurage 点検の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=5fa4d3eefd3be9c8#ref=vibeblog-chrome-devtools)
- [2日でエンジニアと一緒につくる AI業務システム：Kurage 点検の回](https://kappstore.exbridge.jp/ai-2days-tenken#ref=vibeblog-chrome-devtools)
- [QRコード読み取りの実装（getUserMedia と ZXing）を書いた記事](https://exbridge.jp/vibeblog/2026-12-09-qr-yomitori-browser-getusermedia-zxing.html#ref=vibeblog-chrome-devtools)

AI に作らせた画面を、スマホの幅まで含めて確かめながら進める業務システムの開発を相談したい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=chrome%20devtools%20mcp&ref=vibeblog-chrome-devtools#form)からどうぞ。
