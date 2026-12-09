---
title: "HyperFrames で HTML から動画をレンダリング｜spec の JSON 1枚から製品PVを組み立てる kpvgen の実装（縦長 1080×1920・GSAP）"
emoji: "🎬"
type: "tech"
topics: ["hyperframes", "gsap", "python", "ffmpeg", "動画生成"]
description: "HyperFrames で HTML から動画をレンダリングする実装の記録です。場面・テロップ・ナレーションを書いた JSON 1枚から、Python で HTML と GSAP のタイムラインを組み立て、npx hyperframes render で mp4 にします。当社の PV 生成システム kpvgen のコードと、アニメが動かない・音が二重になる・メモリ不足で Chrome が止まる、といった踏んだ穴を書きました。"
seo_title: "HyperFrames で HTML から動画を作る｜製品PVの自動生成"
head_keyword: "HyperFrames 動画"
og_stat: "HyperFrames"
og_stat_label: "HTML から製品PVを自動で組み立て"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "HTML と GSAP で書いた画面を、そのまま mp4 にする。HyperFrames で製品PVを JSON から組み立てた記録"
title_blogger: "動画編集ソフトを開かずに、JSON 1枚から 40秒の製品PVを作る。HyperFrames を Python から呼ぶ実装と踏んだ穴"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「hyperframes」は Google の検索数で月2,400回、「remotion」が6,600回、「動画生成 ローカル」が480回、「remotion 使い方」が320回、「hyperframes 使い方」が40回あります。コードから動画を作りたい人が、これだけいます。

当社は、製品の紹介動画（PV）を作るシステム **kpvgen** と、ブログ記事から解説動画を作るシステム **Kurage** の両方で、HyperFrames を使っています。HyperFrames は、HTML で書いた画面をコマごとに撮って動画にする仕組みです。この記事では、kpvgen のコードをもとに、JSON 1枚から PV ができるまでの流れと、踏んだ穴を書きます。

- [この仕組みで作った PV の例（縦長・約41秒）](https://kurage.exbridge.jp/kpv/ai-2days-adcheck#ref=vibeblog-hyperframes)
- [当社の PV の一覧](https://kurage.exbridge.jp/kpv/#ref=vibeblog-hyperframes)

## 使った部品

| 役目 | 部品 |
|---|---|
| HTML を動画にする | HyperFrames 0.4.44（`npx hyperframes render`・Node 22） |
| 画面の動き | GSAP 3.14.2 のタイムライン |
| HTML を組み立てる | Python（kpvgen.py 1本） |
| 音声と映像の下ごしらえ・確認 | ffmpeg、ffprobe |
| ナレーションの聞き取り確認 | whisper.cpp |
| サムネイル | headless Chrome のスクリーンショット |

動画編集ソフトは使っていません。React も使っていません。Python が HTML を1枚書き出し、HyperFrames がそれを mp4 にします。

## 流れは5つ

kpvgen は、次のコマンド1つで PV を作ります。

```bash
python3 kpvgen.py build specs/kshoken.json
```

中でやっていることは5つです。

1. **capture**　製品の実際の画面を headless Chrome で撮る
2. **narration**　ナレーションの音声を作る（または用意した音声を使う）
3. **compose**　HTML と GSAP で HyperFrames のプロジェクトを作る
4. **render**　`npx hyperframes render` で mp4 にする
5. **verify**　長さ・大きさ・ナレーションの中身を確かめる

HyperFrames が関わるのは 3 と 4 です。順に書きます。

## spec の JSON に書くこと

PV の中身は、spec と呼んでいる JSON に全部書きます。縦長の PV の例です（ファイルのパスは短くし、場面は一部だけにしています）。

```json
{
  "id": "ai-2days-adcheck-pv-40s",
  "width": 1080,
  "height": 1920,
  "narration": {
    "file": "narration.wav",
    "delay": 1.0,
    "must_hear": ["景品表示法", "根拠"]
  },
  "scenes": [
    { "type": "clip", "file": "clips/a-8s.mp4", "duration": 6.5, "fit": "blur",
      "telop": { "main": "「No.1」「最安」の根拠、説明できますか", "sub": "注記が無いと不当表示を問われることも", "at": 0.5 } },
    { "type": "image", "file": "caps/sp-result.png", "duration": 6.5,
      "zoom_from": 1.0, "zoom_to": 1.04, "origin": ["50%", "40%"],
      "telop": { "main": "URL を入れるだけで点検", "sub": "Kurage 広告表現チェック" } },
    { "type": "endcard", "duration": 6,
      "title": "広告表現チェックを\n2日で — 第39弾",
      "url1": "kappstore.exbridge.jp/ai-2days-adcheck" }
  ],
  "poster": { "time": 7.0, "main": "「No.1」「最安」の根拠、\n説明できますか",
              "sub": "広告表現チェックを2日で", "badge": "2日シリーズ 第39弾" }
}
```

場面の種類は5つあります。`clip`（動画の素材）、`image`（用意した画像をゆっくり拡大）、`capture`（URL を撮ってから拡大）、`stats`（数字が0から数え上がる）、`endcard`（終わりの画面）です。`telop` は場面ごとの字幕、`poster` はサムネイルに載せる文字です。`width` と `height` を入れ替えるだけで、横長（1920×1080）と縦長（1080×1920）を切り替えられます。

clip に使う実写の素材は、別の動画生成 AI で先に作っておきます。この記事では触れません。

## 場面を HTML にする

compose は、場面を1つずつ `<section>` にして重ねます。HyperFrames には、`data-start`（始まる秒）と `data-duration`（長さ）で「いつ出るか」を伝えます。

```python
body.append(f'<section class="scene" id="scene{i}" data-start="{t0:.2f}" '
            f'data-duration="{dur:.2f}" style="z-index:{10+i};{fade}">'
            f'{inner}{telop_html(sc.get("telop"), hero=(kind == "clip"))}</section>')
```

全体は、大きさと総尺を書いた1つの入れ物に入れます。

```html
<div id="composition" data-composition-id="main" data-start="0"
     data-duration="40.50" data-width="1080" data-height="1920">
  <!-- ここに section と audio が並ぶ -->
</div>
```

動画の素材は `<video>`、ナレーションは `<audio>` で置きます。こちらも `data-start` と `data-duration` を付けます。

```html
<audio src="assets/narration.mp3" data-start="1.00"
       data-duration="39.50" data-track-index="5" data-volume="1"></audio>
```

## 動きは「止めたタイムライン」に全部載せる

ここが最初に踏んだ穴です。

HyperFrames は、ページを普通に再生して録画するのではありません。`window.__timelines["main"]` に登録した GSAP のタイムラインを、コマごとにその時刻へ移して（seek して）撮ります。そのため、`gsap.to(..., {delay: 2})` のように自分で走り出す書き方は、1つも実行されません。当社では、場面が真っ白のまま書き出されました。

動きは、止めた（paused）タイムラインに、秒の位置を指定して載せます。

```javascript
const tl = gsap.timeline({ paused: true });
// 画像をゆっくり拡大（6.5秒目から 6.5秒かけて）
tl.fromTo('#bg1', {scale: 1.0}, {scale: 1.04, duration: 6.5, ease: 'none'}, 6.50);
// 場面の切り替え（フェードイン）
tl.to('#scene1', {opacity: 1, duration: 0.35}, 6.50);
// テロップを下から出す
tl.to('#scene1 .telop', {y: 0, opacity: 1, duration: 0.5, ease: 'power2.out'}, 6.90);
window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;
```

Python の側では、場面を回しながらこの行を文字列で足していくだけです。テロップは CSS で最初は見えなくしておき、タイムラインで決まった秒に出します。

## 縦長（1080×1920）のときだけ足す CSS

横長向けの文字の大きさのまま縦長にすると、スマホで見たときに文字が小さくなります。また、ショート動画は画面の下のほうに操作ボタンや説明文が重なります。そこで、縦長のときだけ CSS を足しています。

```python
PORTRAIT_CSS = """
.telop { left:40px; right:40px; bottom:300px; }
.telop b { font-size:56px; line-height:1.35; }
.endcard h1 { font-size:92px; line-height:1.25; }
"""
# ...
{TELOP_CSS}{STATS_CSS}{ENDCARD_CSS}{PORTRAIT_CSS if H > W else ""}
```

テロップは左右いっぱいに広げ、下を 300px 空けます。終わりの画面の題名は、長い行が1行に収まるように、文字数から大きさを計算して縮めています。HTML と CSS なので、こうした直しは Web の画面を直すのと同じやり方でできます。

## HyperFrames の呼び出し方

プロジェクトのフォルダには、`index.html` と素材のほかに、`hyperframes.json`・`package.json`・`meta.json` を置きます。あとはそのフォルダでコマンドを1つ実行します。

```python
def render(proj: Path, out: Path) -> None:
    # 並列数（1つにつき Chrome 1つ）。未指定なら hyperframes の auto のまま
    workers = os.environ.get("KPVGEN_RENDER_WORKERS", "").strip()
    wopt = f' --workers {int(workers)}' if workers.isdigit() and int(workers) > 0 else ''
    cmd = (f'source "{NVM_SH}" 2>/dev/null; nvm use 22 >/dev/null 2>&1; '
           f'cd "{proj}" && npx --yes hyperframes@{HYPERFRAMES_VERSION} render{wopt} --output "{out}"')
    r = run(["bash", "-c", cmd], timeout=900 if not wopt else 2700)
```

決めたことは3つです。

- **バージョンを固定する。** `hyperframes@0.4.44` と番号を付けて呼びます。下に書く穴はこの版で確かめたものなので、勝手に版が上がると前提が崩れます。
- **Node は 22 に切り替えてから呼ぶ。**
- **並列数を外から変えられるようにする。** `--workers` は、同時に動かす Chrome の数です。環境変数 `KPVGEN_RENDER_WORKERS` で指定できます。指定したときは、待つ時間の上限を 900秒から 2,700秒に延ばしています。

## 踏んだ穴

**音が二重になる。** `<video>` に `muted` を付けても、HyperFrames は動画の音をそのままの大きさで混ぜました。背景用と前面用に同じ動画を2つ置いていたので、音が二重になりました。いまは、素材を置く前に ffmpeg で音を外しています（`-c:v copy -an`）。

**`data-volume` が効かない。** 音量を下げる指定は、0.4.44 では反映されませんでした。音を使うときは、ffmpeg の `volume` で小さくした mp3 を別に作って置きます。

**ナレーションが最後で切れる。** `<audio>` は `data-duration` で打ち切られます。始まりの遅れとナレーションの長さを足して総尺を超えると、最後が切れたまま動画になり、聞くまで分かりません。compose の中で ffprobe で長さを測り、収まらなければ、そこで止めます。

**メモリが足りないと Chrome が止まる。** 当社のサーバーには、メモリが減ると重いプロセスを止める仕組み（earlyoom）を入れています。空きが少ないままレンダリングを始めると、Chrome が途中で止められました。原因が何であれ、レンダリング中に Chrome が落ちると、ログは次のようになります。

```text
Streaming frame 121/1215
Failed: Protocol error (Runtime.callFunctionOn): Target closed
✗  Render failed
```

空き 5GB から1並列で始めたときは、Chrome ではなく、同じサーバーで動いていた別のサービスが止められました。いまは、次の決まりで組み立てています。

```bash
memwait() { until [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 8 ]; do sleep 30; done; }
cd kpvgen; export KPVGEN_RENDER_WORKERS=1
for try in 1 2; do
  ( flock 9; memwait; /usr/bin/python3 kpvgen.py build $D/pv.json > $D/build.log 2>&1; echo "rc=$?" >> $D/build.log ) 9>$LOCK
  tail -1 $D/build.log | grep -q '^rc=0$' && break
done
```

空きメモリが 8GB 以上になるまで待つ。Chrome は1つだけ。`flock` で、同時に組み立てるのは1本だけ。失敗したら、空きを待ってもう1回だけやり直す。この4つです。

## できた動画を機械で確かめる

レンダリングが終わっても、すぐ完成にはしません。verify で3つ確かめます。

- ffprobe で長さを測り、spec の総尺と 1.5秒以上ずれていたら失敗にする。
- 縦と横の大きさを出す。
- 動画から音を取り出して whisper.cpp で聞き取り、spec の `must_hear` に書いた語が入っているかを見る。入っていなければ、できた動画を消して失敗にする。

聞き取りの確認では、数字の書き方の違いをそろえてから比べます。「十五分」と読ませたものを、Whisper は「15分」と書くためです。そろえる前は、ナレーションが正しいのに不合格になりました。

作る前の点検（lint）もあります。サムネイルの文字が欠けている、テロップの無い場面がある、といった spec は、レンダリングの前に止めます。

## ブログ動画の Kurage と同じところ

ブログ記事から解説動画を作る Kurage（video_gen.py）も、同じ形で HyperFrames を呼んでいます。

- HyperFrames の版は同じ 0.4.44。呼ぶコマンドも同じ `npx --yes hyperframes@0.4.44 render --output …`。
- プロジェクトに置くファイルは同じ（`index.html`・`hyperframes.json`・`package.json`・`meta.json`・`assets`）。
- `data-composition-id="main"` の入れ物と、`window.__timelines["main"]` に登録した止めたタイムライン。

違うのは、HTML の中身（テロップの型、右下のアバター）と、待つ時間の上限、並列数の指定の有無です。HTML を組み立てる部分だけを取り替えれば、別の種類の動画に使い回せます。

## 確かめたこと

- 縦長の例（上の spec）の組み立てのログ。ナレーション 24.2秒が総尺 40.5秒に収まり、7場面で compose、render、verify（40.5秒・1080×1920、`must_hear` の2語の聞き取り）、poster まで通っています。
- できた mp4 を ffprobe で見ると、映像は H.264・1080×1920・毎秒30コマ、音声は AAC、長さは 40.5秒でした。失敗したログのコマ数 1,215 は、40.5秒×30コマと合います。
- 失敗した1回目のログが残っている回のうち、2本は「Target closed」で途中まで（121コマ目、591コマ目）で止まり、どちらもやり直しで完成しています。
- 2日シリーズの spec のうち、縦長（1080×1920）のものは55本あります。
- 下で紹介するページが開き、動画が入っていること。

## 確かめていないこと

- 1本のレンダリングにかかる時間と、使うメモリの量。ログに時刻を残していません。
- 並列数を変えたときの速さの違い。
- 0.4.44 より新しい版で、`muted` と `data-volume` の動きが変わっているか。
- 「Target closed」で止まった2本について、止めたのが earlyoom だったかどうか。この記事を書くときには、その時刻の記録までは読み返していません。メモリ不足で止められたという実測は、別の回のもので、組み立てのスクリプトに書き残してあります。
- Remotion との比較。当社は Remotion を使っていません。

## この仕組みで作った PV の例

当社は、Kurage App Store に出している製品と、「2日でエンジニアと一緒につくる AI業務システム」の各回の PV を、この仕組みで作っています。

上の spec から作ったのが、「広告表現チェックを2日で」の回の PV です。縦長・約41秒で、実写の場面2つ、製品の画面4つ、終わりの画面1つでできています。

- [PV のページ（Kurage PV）](https://kurage.exbridge.jp/kpv/ai-2days-adcheck#ref=vibeblog-hyperframes)
- [PV を載せている回のページ（Kurage App Store・広告表現チェックを2日で）](https://kappstore.exbridge.jp/ai-2days-adcheck#ref=vibeblog-hyperframes)
- [当社の PV の一覧](https://kurage.exbridge.jp/kpv/#ref=vibeblog-hyperframes)

PV を1本ずつ人が編集するのではなく、文と画面と素材を spec に書いて組み立てます。テロップを1か所直したいときは、JSON を直してもう一度組み立てます。

製品の紹介動画や、記事・マニュアルからの解説動画を、自社のサーバーで自動で作る仕組みを作りたい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=hyperframes&ref=vibeblog-hyperframes#form)からどうぞ。
