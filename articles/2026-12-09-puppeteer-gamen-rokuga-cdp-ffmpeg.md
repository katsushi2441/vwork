---
title: "Puppeteer で Web アプリの操作を録画して mp4 にする｜page.screencast() が動かず、CDP の Page.startScreencast と ffmpeg で束ねた実装"
emoji: "🎥"
type: "tech"
topics: ["puppeteer", "chrome", "ffmpeg", "nodejs", "cdp"]
description: "Puppeteer（puppeteer-core）でブラウザのゲームを自動で操作し、その画面を録画して mp4 にする実装の記録です。組み込みの page.screencast() が当社の環境で動かなかったので、CDP の Page.startScreencast で JPEG のコマを受け取り、コマの時刻から ffmpeg の concat の一覧を作って束ねています。今日走らせ直した実測（4本・約117秒ぶん・2分20秒）と、コマが間引かれていた件も書きました。"
seo_title: "Puppeteer で画面を録画して mp4 にする｜CDP と ffmpeg"
head_keyword: "Puppeteer 画面録画"
og_stat: "Puppeteer"
og_stat_label: "Web アプリの操作を録画して mp4 に"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "ブラウザで動くゲームを Puppeteer に自動で遊ばせて、その画面を mp4 に録る。page.screencast() が動かなかったので CDP から自分で束ねた話"
title_blogger: "Puppeteer と ffmpeg で、動いている Web アプリの操作を録画する。Page.startScreencast のコマの時刻から動画を組み立てた記録"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「puppeteer」は Google の検索数で月2,900回、「puppeteer mcp」が110回、「puppeteer 使い方」が40回あります。「puppeteer スクリーンショット」「puppeteer screencast」「puppeteer playwright 違い」はそれぞれ10回で、「puppeteer 録画」「puppeteer 動画」は0回でした。録画まで調べる人は、数字の上ではほとんどいません。

当社で Puppeteer を使っているスクリプトは、実は1本しかありません。ブラウザの操作はほとんどを Playwright の Python 版か、Chrome DevTools Protocol（以下 CDP）への直結で書いていて、そちらの話は[Playwright で Claude Code に画面を確かめさせている記事](https://exbridge.jp/vibeblog/2026-12-09-playwright-claude-code-gamen-kakunin-kurage-tenken.html#ref=vibeblog-puppeteer)に書きました。Puppeteer MCP も使っていません。

その1本が、タロット占いのブラウザゲーム「Kurageちゃんタロット占い」（ktarot）を自動で遊ばせて、画面を録画するスクリプト `record_fortunes.mjs` です。恋愛・仕事・金運・総合の4つのテーマを順に遊ばせ、テーマごとに1本ずつ mp4 を作ります。2026年7月8日に、ゲームの画面を素材にした縦長の動画を作るために書きました。この記事では、その録画の部分を、今日走らせ直した結果と一緒に書きます。

- [録画の対象にしているゲーム（Kurageちゃんタロット占い）](https://kurage.exbridge.jp/ktarot/#ref=vibeblog-puppeteer)
- [この録画を素材にして作った動画の例（7月8日・約66秒）](https://kurage.exbridge.jp/kuragev.php?id=2f23352618d5403d#ref=vibeblog-puppeteer)

HTML から動画を作る話は、[HyperFrames で製品PVを組み立てる記事](https://exbridge.jp/vibeblog/2026-12-09-hyperframes-html-douga-pv-jidou-seisei.html#ref=vibeblog-puppeteer)に書いています。あちらは動画にするための HTML を用意して、それをコマごとに撮っていく方法です。こちらは、すでに公開して動いている Web アプリを人の代わりに操作し、そのとき画面に出たものをそのまま録る方法です。

## 使った部品

| 役目 | 部品 |
|---|---|
| ブラウザを起動して操作する | puppeteer-core 24.43.1（Node 20.20.2） |
| ブラウザ | Google Chrome 137（headless） |
| 画面のコマを受け取る | CDP の `Page.startScreencast` と `Page.screencastFrame` |
| コマを動画に束ねる | ffmpeg 5.1.3（concat と libx264） |
| 録る対象 | Phaser 3 で書いた縦長（540×960）のゲーム |

版は、今日走らせたときのものです。7月に書いたときの puppeteer-core の版は記録が残っていません。

## puppeteer-core を別の場所から読み込む

ktarot のフォルダには `package.json` も `node_modules` もありません。ゲームは HTML と JavaScript のファイルを置くだけで動く作りで、Node の部品は入れていません。そこでスクリプトは、puppeteer-core が入っているフォルダを環境変数 `KTAROT_PPTR_DIR` で受け取り、`createRequire` でそこを起点に読み込みます。

```js
import { createRequire } from 'module';

const PPTR_DIR = process.env.KTAROT_PPTR_DIR || '';
const require_ = createRequire(PPTR_DIR ? path.join(PPTR_DIR, 'package.json') : import.meta.url);
const puppeteer = require_('puppeteer-core');
```

`createRequire` に渡したファイルの場所から `node_modules` を探してくれるので、スクリプトの置き場所と部品の置き場所が別でも読めます。今日は、HyperFrames を npx で動かしたときに一緒に入った puppeteer-core を指して走らせました。なぜゲームのフォルダに入れずにこの形にしたのかは、コメントにも README にも書き残していないので、ここでは書きません。

puppeteer-core はブラウザを自分ではダウンロードしないので、Chrome はすでに入っているものを `executablePath` で指します。

## ブラウザの起動と画面の大きさ

```js
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_BIN || '/usr/bin/google-chrome',
  headless: 'new',
  args: ['--no-sandbox', '--force-device-scale-factor=1'],
  defaultViewport: { width: 540, height: 960 },
});
```

画面は 540×960 です。ゲームの中の座標が 540×960 で作ってあるので、同じ大きさで開いています。`--force-device-scale-factor=1` は画面の倍率を1に固定する引数で、録れるコマも 540×960 になります。

ブラウザはスクリプトが自分で起動して、最後に閉じます。ふだん人が使っている、ログイン済みの Chrome にはつなぎません。

テーマごとに新しいタブを開きますが、開いた直後に1行入れています。

```js
const page = await browser.newPage();
await page.bringToFront();  // 背面タブ扱いだとrAFが止まりゲームが進まない
await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 60000 });
```

コメントのとおりで、裏に回ったタブでは `requestAnimationFrame` が止まり、ゲームが先へ進みませんでした。

## Page.startScreencast でコマを受け取る

Puppeteer には `page.screencast()` という録画の命令が組み込まれています。ただ、スクリプトの先頭に「ffmpeg へのパイプがこの環境で動かない」と書いてあり、使っていません。今日あらためて試した結果は、あとの章に書きます。

代わりに、`page.createCDPSession()` で CDP のセッションを作り、`Page.startScreencast` を直接送っています。

```js
async start() {
  this.client = await this.page.createCDPSession();
  this.client.on('Page.screencastFrame', ({ data, metadata, sessionId }) => {
    const file = path.join(this.dir, `f${String(this.frames.length).padStart(5, '0')}.jpg`);
    fs.writeFileSync(file, Buffer.from(data, 'base64'));
    this.frames.push({ file, t: metadata.timestamp });
    this.client.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
  });
  await this.client.send('Page.startScreencast', {
    format: 'jpeg', quality: 82, maxWidth: 540, maxHeight: 960, everyNthFrame: 1,
  });
}
```

`Page.startScreencast` を送ると、Chrome は画面が描き変わるたびに `Page.screencastFrame` のイベントを返してきます。中身は base64 にした JPEG が1枚と、そのコマの情報（`metadata`）です。受け取ったら、連番の名前でファイルに書き、`metadata.timestamp`（秒の単位の時刻）を一緒に覚えておきます。

もう1つ送っているのが `Page.screencastFrameAck` です。CDP では、コマを受け取ったことを、イベントに入っている `sessionId` を付けて Chrome に知らせる決まりになっています。スクリプトでは、コマをファイルに書き出したらすぐに返しています。

`everyNthFrame: 1` は、間引かずに全部のコマを送ってもらう指定です。`quality: 82` は JPEG の品質です。別に10秒だけ測ったときは、1コマが平均で約38KB でした。

## コマの時刻から ffmpeg の一覧を作る

コマは、決まった間隔では届きません。届く速さは、そのときのマシンの忙しさでも変わります。今日の実行では1秒あたり28〜40コマでしたが、別の重い処理が同時に動いていた時間帯に測ったときは、1秒あたり約10コマまで落ちました。

そこで、「1秒に何コマ」と固定して束ねるのではなく、コマごとの長さを時刻の差から決めています。

```js
// フレーム実時刻から可変長のconcatリストを作る
const lines = [];
for (let i = 0; i < this.frames.length; i++) {
  const dur = i + 1 < this.frames.length
    ? Math.max(0.01, this.frames[i + 1].t - this.frames[i].t) : 0.5;
  lines.push(`file '${this.frames[i].file}'`);
  lines.push(`duration ${dur.toFixed(4)}`);
}
lines.push(`file '${this.frames[this.frames.length - 1].file}'`);
fs.writeFileSync(listFile, lines.join('\n') + '\n');
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
  '-i', listFile, '-fps_mode', 'passthrough', '-pix_fmt', 'yuv420p',
  '-c:v', 'libx264', '-preset', 'veryfast', outMp4]);
```

あるコマを画面に出しておく長さは、「次のコマの時刻 − そのコマの時刻」です。最後のコマには次が無いので、0.5秒にしています。これを ffmpeg の concat の一覧（`file` と `duration` を交互に並べた文のファイル）に書き出します。最後のコマをもう一度 `file` だけで書いているのは、concat の一覧で最後の `duration` が効かないことがあるための、よく使われる書き方です。

固定のコマ数で束ねると、コマが少なかった区間が早送りになります。時刻の差で長さを決めておけば、動画の中の時間の進み方は実際の画面と同じになります。

ffmpeg には `-fps_mode passthrough`（コマを足しも引きもせず、時刻をそのまま通す）を付け、`-pix_fmt yuv420p` と libx264 で mp4 にします。ここは、はじめ `vfr` と書いていました。それだと届いたコマの一部が落ちることが今日の計測で分かったので、直しています（下の「確かめたこと」に書きます）。束ね終わったら JPEG のフォルダは消します。コマが10枚に満たないときは、エラーで止めます。

## ゲームを操作する

操作は3つの段階に分かれます。

まず、テーマのボタンです。これは HTML のボタンなので、セレクタで押せます。

```js
await page.waitForSelector(`.theme-btn[data-theme="${theme}"]`);
const rec = new CdpRecorder(page, path.join(OUT, `frames_${theme}`));
await rec.start();
await page.click(`.theme-btn[data-theme="${theme}"]`);
```

録画は、ボタンを押す直前に始めています。

次に、カードを3枚選びます。カードは canvas の中に描かれた絵なので、セレクタでは押せません。ゲームは `window.__game` を外から見えるようにしてあるので、`page.evaluate` でゲームの中のカードの位置を読み、画面の座標に直して `page.mouse.click` で押します。

```js
const pos = await page.evaluate((k) => {
  const sc = window.__game.scene.keys.tarot;
  const c = sc.fanCards.filter(f => !sc.picked.includes(f))[k];
  const r = window.__game.canvas.getBoundingClientRect();
  return { x: r.x + c.x / 540 * r.width, y: r.y + c.y / 960 * r.height };
}, base);
await page.mouse.click(pos.x, pos.y);
await new Promise(r => setTimeout(r, 900));
```

`base` はテーマごとに変えてあり、4本の映像で選ぶカードの位置が同じにならないようにしています。カードを選べるようになったかどうかは、ゲームの状態を表す変数が `pick` になるまで5秒おきに読んで待ち、60秒たっても変わらなければ、そのときの状態を付けてエラーにします。

最後に、せりふを送ります。せりふが出終わって「タップでつぎへ」の印が出ていたら画面を押す、というのを0.4秒おきに繰り返し、結果の画面が出たら抜けます。

```js
const ready = await page.evaluate(() =>
  !window.__talking && document.getElementById('speechNext').classList.contains('show'));
if (ready) await page.mouse.click(270, 500);
```

結果の画面が出てから2.5秒待って、録画を止めます。

## 結果とシェア用の画像を取り出す

録画を止めたあと、引いたカードとお告げの文を `page.evaluate` で取り出し、`results.json` に書きます。

```js
results[theme] = await page.evaluate(() => ({
  cards: drawnCards.slice(0, 3).map((d, i) => ({
    pos: TAROT_POSITIONS[i], name: d.card.name, reversed: d.reversed,
    kw: d.reversed ? d.card.kw.rev : d.card.kw.up,
  })),
  summary: window.__game.scene.keys.tarot.lastSummary || document.getElementById('fortuneText').textContent,
}));
```

`drawnCards` は、ゲームのスクリプトの先頭で `let` で宣言してある変数です。`window` には載っていませんが、`page.evaluate` の中からは名前でそのまま読めます。テーマごとに、過去・現在・未来の3枚の名前、正位置か逆位置か、キーワード、まとめの文が入ります。あとでナレーションの台本を作るときに使います。

ゲームは、結果を1枚の画像にしたシェア用のカードも作っています。これも変数（data URL）に入っているので、取り出して PNG で保存します。

```js
const dataUrl = await page.evaluate(() => snapshotDataUrl);
if (dataUrl) fs.writeFileSync(path.join(OUT, `share_${theme}.png`), Buffer.from(dataUrl.split(',')[1], 'base64'));
```

## 確かめたこと

2026年12月9日に、公開中のゲームに対して1回走らせた結果です。

- **4本とも録れました。** 始めから終わりまで約2分20秒で、エラーなく終わりました。
- **できた mp4。** 4本とも 540×960・H.264（High）・yuv420p です。長さは恋愛が約26.2秒、仕事が約30.2秒、金運が約29.6秒、総合が約31.1秒で、合わせて約117秒。大きさは1本あたり 0.8〜0.9MB でした。
- **届いたコマ。** 恋愛 1,023枚、仕事 989枚、金運 904枚、総合 869枚で、合わせて 3,785枚です。
- **はじめの書き方では、コマが落ちていました。** `-fps_mode vfr` のままだと、mp4 に入ったコマは 2,815枚（4本それぞれ 643・741・712・719枚）で、届いた数より少なくなりました。調べると、ffmpeg は concat で読んだ JPEG の並びを毎秒25コマの入力として扱っていて、0.04秒より短い間隔で届いたコマが落ちていました。試しに 200枚の絵を 0.025秒ずつの一覧で通すと、長さは約5秒のまま 127枚になりました。動画の長さは保たれ、毎秒25コマを超えるぶんだけが間引かれます。
- **`passthrough` に直すと、全部入りました。** 同じ200枚の絵は 201枚（最後の1枚を重ねて書くぶん）になりました。直したスクリプトでもう一度4本を録ると、届いたコマ 632・709・812・851枚に対して、mp4 のコマは 633・710・813・852枚でした。
- **結果とシェア用の画像。** `results.json` に4テーマぶんのカード3枚とまとめの文が入り、シェア用の画像は4枚とも 540×960 の PNG（1枚 約280KB）で保存できました。
- **組み込みの `page.screencast()`。** 同じ puppeteer-core 24.43.1・Node 20.20.2・ffmpeg 5.1.3 で、5秒だけ録る小さなスクリプトを1回走らせました。`ffmpeg failed to write: Cannot call write after a stream was destroyed.` が繰り返し出て（止めるまでに113行）、出力のファイルは0バイトのまま、`stop()` が戻ってきませんでした。120秒で打ち切っています。7月のコメントに書いてあった「動かない」は、今日も同じでした。

## 確かめていないこと

- `page.screencast()` が動かない原因。エラーの文までは見ましたが、ffmpeg の版のせいなのか、引数のせいなのかは調べていません。ほかの版の puppeteer-core や ffmpeg でどうなるかも試していません。
- 7月に書いたときに使った puppeteer-core の版。記録がありません。
- 裏に回ったタブでゲームが止まる件。今日 `bringToFront()` を外して試してはいません。
- 音。`Page.startScreencast` で届くのは絵だけで、ゲームの音は録っていません。
- もっと大きい画面や長い時間の録画と、Chrome 以外のブラウザ。試したのは 540×960 で、1本あたり30秒前後です。
- せりふ送りの待ちが180秒を過ぎた場合の動き。いまのコードは、エラーにせずそのまま録画を止めます。

## この録画の仕組みで作った動画

録った4本の mp4 と `results.json` は、別のスクリプトでナレーションとテロップを付けて、1本の縦長の動画にしています。7月8日に作った最初の1本が、冒頭に載せた[4つのテーマを続けて録画した動画](https://kurage.exbridge.jp/kuragev.php?id=2f23352618d5403d#ref=vibeblog-puppeteer)です。

録画の部分（コマを受け取って ffmpeg で束ねるクラス）は、ゲームの中身には触れていません。タブを1つ渡せば動く作りなので、ブラウザで動く業務システムの操作を録るのにも同じ形で書けます。ただ、当社で実際に録ったのはこのゲームだけです。

Web アプリの操作を自動で録画して、紹介の動画や手順の説明に使いたい、といった業務システムの開発を相談したい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=puppeteer&ref=vibeblog-puppeteer#form)からどうぞ。
