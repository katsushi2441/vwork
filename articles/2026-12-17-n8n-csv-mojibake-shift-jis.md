---
title: "n8n で CSV が文字化けする｜Shift_JIS の CSV を読む・書き出す Code ノードの見本（n8n 3.5.6 で実測）"
emoji: "📘"
type: "tech"
topics: ["n8n", "csv", "shiftjis", "automation", "mcp"]
description: "業務の自動化の n8n（3.5.6）で、基幹システムや会計ソフトの Shift_JIS の CSV を扱うと、読むと文字化けし、Shift_JIS を指定して書き出しても BOM 付きの UTF-8 で出ます。髙・﨑・㈱・①・～ と引用符の中のカンマを含む CSV で4つのやり方を確かめた結果と、テキストとして読み書きして Code ノードで行と列を扱う見本をまとめました。電子書籍『n8n 入門』の第6章から抜き出した内容です。"
seo_title: "n8n の CSV 文字化け｜Shift_JIS を読む・書き出す見本"
head_keyword: "n8n CSV 文字化け"
og_stat: "n8n の CSV 文字化け"
og_stat_label: "Shift_JIS を読む・書き出す"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "n8n の CSV の操作は Shift_JIS を読めず、Shift_JIS を指定して書き出しても UTF-8 で出たので、テキストとして読み書きする形にした話"
title_blogger: "基幹システムや会計ソフトと Shift_JIS の CSV をやりとりする n8n のワークフローを、文字化けさせずに組む方法"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

基幹システムや会計ソフト、Excel とやりとりする CSV は、今も Shift_JIS のものが多くあります。業務の自動化を画面で組み立てる n8n でこれを扱おうとすると、読めば文字化けし、Shift_JIS を指定して書き出しても相手のシステムで化けます。「csv 文字化け」は Google で月6,600回検索されていて（2026年12月に Google 広告のキーワードプランナーで測った値です）、n8n に限らず多くの人が困っているところです。

当社は n8n 3.5.6 を自社のサーバーに立てて確かめ、その結果を電子書籍『n8n 入門』にまとめて X-Direct Kurage Mind で出版しました。この記事では、本の第6章から、Shift_JIS の CSV を読む・書き出すところを抜き出して書きます。日本語の画面にする方法や、社内の生成 AI で問い合わせを振り分ける話は、前に書いた[n8n を日本語で使う記事](https://exbridge.jp/vibeblog/2026-12-15-n8n-nihongo-local-ai-dounyu-kit.html)にあります。

[![『n8n 入門』の表紙。業務の自動化を日本語の画面と社内の AI で](https://www.exdirect.net/mind/pub/n8n/cover.jpg)](https://www.exdirect.net/mind/n8n#ref=vibeblog-n8n-csv)

Shift_JIS の CSV で起きたことと直し方を、Kurage が1分で話すショート動画にしました。

[![Kurage の驚きのショート動画「CSVが読めない」。本から光のノードの鎖が伸び、封筒が棚に仕分けられる事務所の背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/3a8f6f02454744e7.jpg)](https://kurage.exbridge.jp/kuragev.php?id=3a8f6f02454744e7#ref=vibeblog-n8n-csv)

## 4つのやり方で確かめた

髙・﨑・㈱・①・～ と、引用符の中のカンマを含む Shift_JIS の CSV を作り、4つのやり方で確かめました。

| やり方 | 結果 |
|---|---|
| 「Extract from File」の CSV で読む | 文字化けした。文字コードの選択肢が ASCII・Latin1・UCS-2・UTF-8・UTF16LE だけで、Shift_JIS が無い |
| 「Extract from File」の Text で File Encoding を shiftjis にして読み、Code ノードで行と列に分ける | 全部正しく読めた |
| 「Convert to File」の CSV で Encoding を shiftjis にして書き出す | BOM 付きの UTF-8 で出た。ノードの版 1.1・1.2 とも指定が効かない |
| Code ノードで CSV の文字列を作り、「Convert to File」の Text で Encoding を shiftjis にして書き出す | 正しい Shift_JIS（改行 CRLF）で出た |

読むほうは、CSV の操作に Shift_JIS の選択肢がそもそもありません。項目名の「受注番号」が、読めない記号の並びに化けます。

書き出すほうは、選択肢に shiftjis があるのに、出てきたファイルの頭は BOM（ef bb bf）の付いた UTF-8 でした。画面ではちゃんと指定できているので気づきにくく、相手のシステムが Shift_JIS しか受けない場合は「n8n から出した CSV が取り込めない」という形で表に出ます。

どちらも、CSV の操作を使わずにテキストとして Shift_JIS で読み書きし、行と列の扱いを Code ノードで行うと、正しく扱えました。

## 読む：テキストで読んで、Code ノードで行と列に分ける

読むワークフローは、4つのノードでできています。

1. 受ける（Webhook・Raw Body）。メールの添付やファイルの置き場から読むときは、ここを差し替えます
2. Shift_JIS のテキストとして読む（Extract from File・Text・File Encoding = shiftjis）
3. CSV を分ける（Code）。1行目を項目名にして、1行を1つのアイテムにします
4. 返す

3つ目の Code ノードは次のとおりです。CSV の引用符の決まり（`""` は引用符そのもの）に沿って1文字ずつ読むので、引用符の中のカンマや改行、CRLF の改行にも対応しています。

```javascript
// Shift_JIS から読んだ文字列（$json.data）を、引用符つきの CSV として行と列に分ける
const raw = $input.first().json.data;
const text = raw.charCodeAt(0) === 0xFEFF ? raw.slice(1) : raw;   // 頭の BOM を取り除く
const rows = []; let row = [], cell = '', q = false;
for (let i = 0; i < text.length; i++) {
  const c = text[i];
  if (q) {
    if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; }
    else if (c === '"') q = false;
    else cell += c;
  } else if (c === '"') q = true;
  else if (c === ',') { row.push(cell); cell = ''; }
  else if (c === '\n' || c === '\r') {
    if (c === '\r' && text[i + 1] === '\n') i++;
    row.push(cell); cell = ''; if (row.some(v => v !== '')) rows.push(row); row = [];
  } else cell += c;
}
if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
const head = rows.shift();
return rows.map(r => ({ json: Object.fromEntries(head.map((h, i) => [h, r[i] ?? ''])) }));
```

頭の BOM を取り除くところは、キットのファイルでは正規表現に BOM の文字そのものを書いています。記事では見えない文字を避けて、文字の番号（0xFEFF）で比べる形にしました。

Webhook で受ける形にしておくと、次のようにファイルを送って試せます。

```bash
curl -s -X POST http://127.0.0.1:5678/webhook/sjis-yomu -H 'Content-Type: text/csv' --data-binary @juchu_sjis.csv
```

## 書き出す：CSV の文字列を自分で作って、Text で shiftjis にする

書き出すワークフローは、5つのノードでできています。

1. 受ける（Webhook・JSON の `rows` に行の配列）
2. 行に分ける（Split Out）
3. CSV の文字列を作る（Code）
4. Shift_JIS のファイルにする（Convert to File・Text・Encoding = shiftjis）
5. 返す（ファイルとして返す）

3つ目の Code ノードは、1行目に項目名を置き、引用符が要る値だけを囲み、改行は Excel 向けに CRLF にします。

```javascript
// 行（各アイテム）を、引用符の要る列だけ囲んだ CSV の文字列にする（Excel 向けに改行は CRLF）
const items = $input.all().map(i => i.json);
const head = Object.keys(items[0]);
const q = v => { v = String(v ?? ''); return /[",\r\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
const lines = [head.map(q).join(','), ...items.map(r => head.map(h => q(r[h])).join(','))];
return [{ json: { csv: lines.join('\r\n') + '\r\n' } }];
```

試すときは、㈱・髙・① のような文字を入れて送り、出てきたファイルの文字コードを `nkf -g` で見ます。Shift_JIS と出れば、正しく書き出せています。

```bash
curl -s -X POST http://127.0.0.1:5678/webhook/sjis-kaku -H 'Content-Type: application/json' \
  -d '{"rows":[{"受注番号":"1001","会社名":"㈱髙橋製作所","品名":"ボルト①","数量":"10"}]}' -o juchu_sjis.csv
nkf -g juchu_sjis.csv
```

## 気をつけること

Shift_JIS に無い文字（絵文字や一部の旧字体など）は書き出せません。入ってくる値に混ざるなら、書き出す前に置き換えてください。この点は当社では確かめていません。

Excel で開くだけなら、BOM 付きの UTF-8（Convert to File の CSV の操作が出すもの）でも足りることがありますが、これも確かめていません。相手のシステムが Shift_JIS を求めるときに、この形を使ってください。

n8n の版を上げると、ノードの振る舞いが変わることがあります。キットの `scripts/test_sjis_csv.py` は、上の4つのやり方を n8n に作って確かめるスクリプトで、版を上げたときに流し直せば、同じことが起きるかを確かめられます。

## 本を AI に読ませて、一緒に作る

『n8n 入門』は、AI が読める電子書籍です（MCP 対応）。購入すると専用の URL が届き、Claude Code に次の1行で足せます。

```bash
claude mcp add --transport http n8n-book <あなた専用の URL>
```

足したあとは、「この本の手順で n8n を日本語の画面で立てて、見本の問い合わせで当たりを数えて、毎日のバックアップも登録して」のように頼めば、AI が本の該当する章を読んで作業を進めます。ChatGPT や Claude のアプリにも足せます。

本には、この記事の CSV のほかに、メニューやボタンを日本語にした画面で立てる手順、社内の Ollama の gemma4 をつないで問い合わせを振り分ける見本（既定のままの1件9.8秒が、考えごとを止めると1.7秒）、認証情報がデータベースの中の鍵で暗号化されていて普通の書き出しでは別のサーバーに移せない罠と、戻せるバックアップの取り方も書いています。見本のワークフローとスクリプトは、Kurage App Store の [n8n 日本語導入キット](https://kappstore.exbridge.jp/app.php?id=76e4ae7b9b67a1e8#ref=vibeblog-n8n-csv) にまとめています。

## 本を読む・キットを見る

- 本の紹介ページと目次: [『n8n 入門』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/n8n#ref=vibeblog-n8n-csv)
- 本の中身と、誰に向けた本かの紹介: [n8n 入門（X-Direct ブログ）](https://www.exdirect.net/guide/n8n-nyumon-ebook-gyomu-jidouka#ref=vibeblog-n8n-csv)
- 導入キットの中身: [n8n 日本語導入キット（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=76e4ae7b9b67a1e8#ref=vibeblog-n8n-csv)
- キットを作るときに確かめたこと: [n8n を日本語で使う｜Docker で立てて社内のAIで問い合わせを振り分け、Shift_JIS の CSV とバックアップの罠を実測](https://exbridge.jp/vibeblog/2026-12-15-n8n-nihongo-local-ai-dounyu-kit.html)

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-n8n)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

n8n を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-n8n)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
