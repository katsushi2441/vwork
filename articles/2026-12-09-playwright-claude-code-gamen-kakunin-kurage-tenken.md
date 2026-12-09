---
title: "Playwright MCP を入れずに、Claude Code に Playwright のスクリプトで画面を確かめさせる｜スマホ幅・偽カメラ・横はみ出しを Kurage 点検で確認"
emoji: "🎭"
type: "tech"
topics: ["playwright", "claudecode", "e2e", "python", "chrome"]
description: "Claude Code に作らせた画面を、実際のブラウザで確かめさせている方法の記録です。当社は Playwright MCP を入れていません。Playwright（Python）と Chrome のスクリプトを AI に書かせて走らせ、スマホ幅での横はみ出し、PHP のエラー、カメラを使う画面の通し操作を見ています。設備点検アプリ「Kurage 点検」で実際に使っているコードを載せました。"
seo_title: "Playwright で Claude Code に画面を確かめさせる｜MCP なし"
head_keyword: "Playwright Claude Code"
og_stat: "Playwright"
og_stat_label: "Claude Code で画面を確認"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "AI が作った画面を AI 自身にブラウザで確かめさせる。Playwright MCP を使わず、スクリプトを書かせて走らせている話"
title_blogger: "スマホのカメラを使う画面を、偽のカメラ映像と Playwright で最後まで通して確かめた記録（Claude Code と Kurage 点検）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「playwright」は Google の検索数で月27,100回、「playwright mcp」が5,400回、「e2eテスト」が2,900回、「chrome devtools mcp」が2,400回、「playwright 使い方」が1,000回、「playwright python」が720回、「claude code playwright」が260回あります。AI にブラウザを触らせて、作った画面を確かめさせたい人が増えています。

先に書いておくと、当社は Playwright MCP を入れていません。Claude Code の設定を見直しましたが、Playwright の MCP サーバーも Chrome DevTools の MCP サーバーも登録がありませんでした。当社がやっているのは、Claude Code に Playwright（Python）や Chrome を動かすスクリプトを書かせ、それを走らせて結果を読ませる形です。Playwright MCP は使っていないので、その使い方や、どちらが良いかの比較は、この記事には書きません。

この記事では、設備点検アプリ **Kurage 点検** の画面を確かめるのに実際に使っているスクリプトを載せます。設備に貼った QRコードをスマホで撮ると点検表が開くシステムなので、カメラを使う画面の確認が要りました。

- [Kurage 点検のデモ（スマホで開くと QRコードの撮影から試せます）](https://proto.exbridge.jp/ktenken/#ref=vibeblog-playwright)
- [Kurage 点検の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=5fa4d3eefd3be9c8#ref=vibeblog-playwright)

## 使った部品

| 役目 | 部品 |
|---|---|
| ブラウザを動かす | Playwright の Python 版（1.60.0）と Google Chrome（137） |
| カメラの代わり | Chrome の `--use-fake-device-for-media-stream` と `--use-file-for-fake-video-capture` |
| 偽のカメラ映像を作る | Python の qrcode と Pillow、ffmpeg（y4m で書き出す） |
| 画面の合否を数える | `scrollWidth` と `innerWidth` の比較、PHP のエラー文の検索、壊れた画像の数 |
| 通しの操作 | Chrome DevTools Protocol（websocket で直接つなぐ）と Playwright |

スクリプトは4本あります。Kurage 点検の通し試験が2本、販売ページ用の画面写真を撮るものが1本、ページを PC 幅とスマホ幅で撮るものが1本です。通し試験の1本は Playwright を通さず、Chrome に websocket で直接つないでいます。残りの3本が Playwright です。

## Claude Code にやらせている流れ

1. Claude Code が画面を作る、または直す。
2. Claude Code が確認のスクリプトを書く。すでにあれば、それを走らせる。
3. スクリプトは、画面ごとに1行ずつ結果を出す。問題があれば終了コードを1にする。
4. Claude Code がその出力を読み、問題のあった画面を直して、もう一度走らせる。

MCP のように AI が1操作ずつブラウザに指示を出す形ではありません。操作の手順はスクリプトのファイルに残ります。次の日でも、別の会話でも、同じコマンド1つで同じ確認をやり直せます。

## 横はみ出しと PHP のエラーを画面ごとに数える

画面写真を撮るだけだと、AI は「撮れた」で終わらせてしまいます。そこで、撮るたびに合否を数字で出させています。通し試験 `e2e.py` の中の、画面を撮る部分です。

```python
def shot(name, full=True):
    time.sleep(0.4)
    over = js('document.documentElement.scrollWidth > window.innerWidth')
    err = js("/Fatal error|Warning<\\/b>|Notice<\\/b>|Deprecated<\\/b>/.test(document.body.innerHTML)")
    if over or err: bad.append(name)
    d = cmd('Page.captureScreenshot', format='png', captureBeyondViewport=full)
    p = os.path.join(ROOT, 'outputs', f'e2e_{name}.png')
    open(p, 'wb').write(base64.b64decode(d['data']))
    print(f'{name}: はみ出し={over} PHPエラー={err} 題名={js("document.title")}')
```

見ているのは2つです。

- **横はみ出し。** ページの `scrollWidth` が画面の幅 `innerWidth` より大きければ、スマホで横にずれる画面です。
- **PHP のエラー。** 画面の HTML の中に `Fatal error` や `Warning` の文が出ていないかを見ます。PHP は、エラーの文を画面に出したまま HTTP 200 を返すことがあります。ステータスだけ見ても分かりません。

スクリプトの最後で、問題のあった画面の名前をまとめて出し、終了コードにも反映します。

```python
print('問題のあった画面:', bad or 'なし')
sys.exit(1 if bad else 0)
```

画面の大きさは、Chrome DevTools Protocol の `Emulation.setDeviceMetricsOverride` で 390×844・倍率2・`mobile=True` にしています。最後に 1280×900 に切り替えて、PC の幅でも一覧と紹介ページを撮ります。

待つところにも1つ工夫があります。待ち切れたときに、いまの URL と画面の文の先頭300字を出して止まります。

```python
def wait(expr, sec=40):
    t = time.time()
    while time.time() - t < sec:
        if js(expr): return True
        time.sleep(0.3)
    raise SystemExit(f'待ち切れ: {expr} / いまの画面: {js("location.href")} / {js("document.body.innerText.slice(0,300)")}')
```

「タイムアウトしました」だけでは、AI は原因を推測で直し始めます。どの画面で何が出ていたかを一緒に出すと、読んで直せます。

## 偽のカメラ映像で「QRを撮る」画面を通す

カメラを使う画面は、ふつうのヘッドレスのブラウザでは先へ進めません。Chrome には、カメラの映像の代わりに動画のファイルを流す引数があります。

```python
prof = tempfile.mkdtemp(prefix='ktenken-e2e-')
proc = subprocess.Popen(['google-chrome', '--headless=new', '--no-sandbox', '--hide-scrollbars',
    f'--user-data-dir={prof}', '--remote-debugging-port=0',
    '--use-fake-ui-for-media-stream',                    # カメラの許可を聞く画面を出さずに許可する
    '--use-fake-device-for-media-stream',                # 本物のカメラの代わりに偽のカメラを使う
    f'--use-file-for-fake-video-capture={ROOT}/tests/fake_cam_{kind}.y4m',   # 偽のカメラに流す動画
    'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
```

流す動画は、設備の QRラベルをカメラで撮っている絵です。`make_fake_cam.py` で作ります。

```python
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=4)
q.add_data(text); q.make(fit=True)
qr = q.make_image().convert('RGB').resize((420, 420), Image.NEAREST).rotate(6, expand=True, fillcolor=(200, 196, 188))
im = Image.new('RGB', (1280, 720), (200, 196, 188))
im.paste(qr, ((1280 - qr.width) // 2, (720 - qr.height) // 2))
im.save(png)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', png, '-t', '1', '-r', '10',
                '-pix_fmt', 'yuv420p', y4m], check=True)
```

決めたことを書きます。

- **形式は y4m。** 1枚の絵を ffmpeg で1秒・毎秒10コマの y4m にしています。圧縮しない形式なので、1280×720 の1秒で約13.8MB になります。
- **QRコードを6度傾け、背景を灰色にする。** 真正面の白黒の絵ではなく、手で撮った写真に少し寄せています。
- **2種類作る。** 見本の設備の QRコードと、登録の無い QRコードです。スクリプトの引数 `ok` と `unknown` で流す動画を切り替え、点検表が開く場合と、エラーの文が出る場合の両方を通せます。

映像が出たかどうかは、`video` の `videoWidth` が0より大きくなるのを待って判断します。そのあと「撮影する」のボタンを押し、点検表が開くのを待ちます。

```python
go(app + '?p=scan')
wait("!document.getElementById('s-cam').hidden && document.getElementById('video').videoWidth>0")
time.sleep(1); shot('2_scan', False)
js("document.getElementById('b-shot').click()")
```

そこから先は、何も選ばずに保存してエラーの文が出ること、不良を付けてメモを書かないと止められること、止められても選んだ内容が残っていること、保存したあと一覧の数が変わること、記録の先頭に出ること、まで操作して1行ずつ出します。画面が出るかどうかだけでなく、入力の決まりが効いているかも同じ流れで見ています。

## Playwright でも同じ引数が使える

販売ページと動画に使う画面写真は、Playwright で撮っています（`caps.py`）。偽のカメラの引数は、`launch` の `args` にそのまま渡せます。

```python
ARGS = ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
        f"--use-file-for-fake-video-capture={CAM}"]

b = p.chromium.launch(channel="chrome", args=ARGS)
ctx = b.new_context(viewport={"width": 432, "height": 768}, device_scale_factor=2.5,
                    locale="ja-JP", is_mobile=True, has_touch=True, permissions=["camera"])
pg = ctx.new_page()
pg.goto(APP + "?p=scan")
pg.wait_for_function("document.getElementById('video').videoWidth>0", timeout=30000)
pg.click("#b-shot"); pg.wait_for_selector("#allok", timeout=40000)
```

`channel="chrome"` で、Playwright に付いてくる Chromium ではなく、入れてある Google Chrome を使います。コンテキストには `permissions=["camera"]` を付けています。画面は 432×768 の倍率2.5 なので、撮れる画面写真は 1080×1920 の縦長になります。

## カメラの無いブラウザで、写真入力への切り替えを確かめる

Kurage 点検は、カメラの映像をもらえない端末では、写真入力（`input` の `capture`）に切り替わります。この切り替えは、逆に「カメラの無いブラウザ」で開けば確かめられます。偽のカメラの引数を付けずに Playwright の Chromium を開くだけです（`e2e_file.py`）。

```python
b = await p.chromium.launch()
ctx = await b.new_context(**p.devices['iPhone 14'])
pg = await ctx.new_page()
await pg.goto(app + '?p=scan')
await pg.wait_for_selector('#s-file:not([hidden])', timeout=20000)
print('写真入力へ切り替え:', await pg.inner_text('#s-file h1'), '/ capture =', await pg.get_attribute('#file', 'capture'))
await pg.set_input_files('#file', os.path.join(ROOT, 'outputs', 'fake_cam_ok.png'))
await pg.wait_for_selector('#allok', timeout=40000)
```

`p.devices['iPhone 14']` で、iPhone 14 の画面の大きさになります。写真は `set_input_files` で渡します。渡しているのは、偽のカメラ映像を作るときにできた QRラベルの絵です。これで、写真から点検表が開くところまで通せます。

これは iPhone の画面の大きさにした Chromium です。iPhone の Safari そのものではありません。スクリプトの先頭にも、そう書いてあります。

## PC 幅とスマホ幅で撮って、幅と壊れた画像を出す

紹介ページのような静的なページには、もっと短いスクリプトを使っています（`shot_page.py`）。

```python
for n, w, h in [("pc", 1366, 900), ("sp", 390, 844)]:
    pg = b.new_page(viewport={"width": w, "height": h})
    pg.goto(url); pg.wait_for_timeout(1200)
    pg.screenshot(path=f"{D}/{n}.png", full_page=True)
    print(n, "scrollW", pg.evaluate("document.documentElement.scrollWidth"),
          "img broken", pg.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.src)"))
```

`scrollW` が画面の幅と同じ数なら、横はみ出しはありません。`img broken` には、読み込めなかった画像の URL が並びます。空なら、壊れた画像はありません。

## ログイン済みの Chrome のプロファイルを開かない

当社には決まりが1つあります。ふだん使っている、ログイン済みの共有の Chrome のプロファイルを、Playwright や試験のスクリプトで開きません。試験は、使い捨てのプロファイルで開きます。

`e2e.py` は、`tempfile.mkdtemp` で作ったフォルダを `--user-data-dir` に渡し、終わったら `finally` の中で Chrome を止めてフォルダを消します。

```python
finally:
    proc.terminate(); time.sleep(0.5); shutil.rmtree(prof, ignore_errors=True)
```

Playwright の `new_context` も、毎回まっさらな状態で始まります。AI に走らせるスクリプトが、人のログインの状態に触らないようにしています。

## 確かめたこと

2026年12月9日に、Kurage 点検のデモに対して走らせた結果です。

- **通し試験（偽のカメラ・`ok` の動画）。** スマホ幅で、紹介ページ、一覧、QRを撮る、点検表、保存、保存後の一覧、記録、設備の登録、QRラベル、設備の画面の10画面と、PC 幅の2画面を撮りました。12画面すべてで「はみ出し=False」「PHPエラー=False」、最後の行は「問題のあった画面: なし」でした。開いた設備は「消火器 1階 倉庫東」。未入力の保存と、不良でメモなしの保存は、どちらもエラーの文が出て止まりました。保存の前後で、一覧の数（不良/期限切れ/まもなく/良好）は 1/3/4/3 から 2/3/3/3 に変わりました。
- **写真入力への切り替え。** カメラの無い Chromium を iPhone 14 の画面の大きさで開くと、写真入力の画面に切り替わりました。`capture` の値は `environment`。QRラベルの絵を渡すと、同じ「消火器 1階 倉庫東」の点検表が開き、横はみ出しはありませんでした。
- **画面写真。** Playwright と Google Chrome、偽のカメラの引数の組み合わせで、スマホの縦長の画面写真が撮れました。
- **紹介ページ。** 2日シリーズの Kurage 点検の回のページは、PC 幅で `scrollW` が1366、スマホ幅で390、壊れた画像はありませんでした。

## 確かめていないこと

- 実物の iPhone・Android での動き。ここに書いたのは、すべてパソコンの上の Chrome と Chromium での確認です。
- iPhone の Safari、Firefox での動き。Playwright には WebKit と Firefox もありますが、走らせていません。
- Playwright MCP、Chrome DevTools MCP を使った場合との比較。使っていないので、速さも手間も比べていません。
- 登録の無い QRコードの動画（`unknown`）での通し試験は、この記事のために走らせ直してはいません。
- 見た目の良し悪し。スクリプトが数えるのは、横はみ出し、PHP のエラー、壊れた画像だけです。文字の重なりや色の見やすさは、撮った画面写真を開いて見ています。

## この確認のやり方で作って確かめた Kurage 点検

Kurage 点検は、ここまで書いたスクリプトで画面を確かめながら作った設備点検アプリです。消火器、AED、フォークリフト、社用車といった設備に QRラベルを貼り、スマホで撮って、良・不良と写真を記録します。iPhone でも Android でも、アプリを入れずにブラウザで動きます。

自社のサーバーに置いて使う形で、Kurage App Store に出しています。ソースが付くので、点検項目や画面を自社の設備に合わせて直せます。

- [Kurage 点検のデモ（見本の設備が入っています）](https://proto.exbridge.jp/ktenken/#ref=vibeblog-playwright)
- [Kurage 点検の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=5fa4d3eefd3be9c8#ref=vibeblog-playwright)
- [2日でエンジニアと一緒につくる AI業務システム：Kurage 点検の回](https://kappstore.exbridge.jp/ai-2days-tenken#ref=vibeblog-playwright)
- [QRコード読み取りの実装（getUserMedia と ZXing）を書いた記事](https://exbridge.jp/vibeblog/2026-12-09-qr-yomitori-browser-getusermedia-zxing.html#ref=vibeblog-playwright)

AI に作らせた画面を、スマホの幅やカメラの操作まで含めて確かめながら進める業務システムの開発を相談したい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=claude%20code%20playwright&ref=vibeblog-playwright#form)からどうぞ。
