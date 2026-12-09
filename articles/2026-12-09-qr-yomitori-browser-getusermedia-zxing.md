---
title: "QRコード読み取りをブラウザで実装｜getUserMedia と ZXing で iPhone・Android 両対応にした設備点検アプリ Kurage 点検"
emoji: "📷"
type: "tech"
topics: ["getusermedia", "zxing", "qrコード", "php", "javascript"]
description: "スマホのブラウザだけで QRコードを読み取る実装の記録です。getUserMedia でカメラの映像を出し、使えない端末では input の capture で写真入力へ切り替え、読み取りはサーバー側の ZXing（PHP）で行います。iPhone と Android のどちらでもアプリを入れずに動く設備点検アプリ「Kurage 点検」で使った部品と、踏んだ穴をコード付きで書きました。"
seo_title: "QRコード読み取りをブラウザで実装｜getUserMedia と ZXing"
head_keyword: "QRコード読み取り ブラウザ"
og_stat: "QRコード読み取り"
og_stat_label: "getUserMedia と ZXing で両対応"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "アプリを入れずにスマホのカメラで QRコードを読む。getUserMedia が使えない端末をどう救うか"
title_blogger: "iPhone と Android の両方で動く QRコード読み取りを、ネイティブアプリを作らずにブラウザと PHP だけで組んだ記録"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「zxing」は Google の検索数で月590回、「qrコード 読み取り ブラウザ」が480回、「html5 qrcode」が210回、「getusermedia」が140回あります。スマホのカメラで QRコードを読む画面を、アプリを作らずにブラウザだけで組みたい人が、これだけいます。

当社は、設備に貼った QRコードをスマホで撮ると点検表が開く設備点検アプリ **Kurage 点検** を開発しました。iPhone でも Android でも、アプリを入れずにブラウザで動きます。この記事では、その QRコード読み取りに使った部品と、組むときに決めたことを書きます。

- [Kurage 点検のデモ（スマホで開くと QRコードの撮影から試せます）](https://proto.exbridge.jp/ktenken/#ref=vibeblog-qr-getusermedia)
- [Kurage 点検の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=5fa4d3eefd3be9c8#ref=vibeblog-qr-getusermedia)

## 使った部品

| 役目 | 部品 |
|---|---|
| カメラの映像を画面に出す | `navigator.mediaDevices.getUserMedia` |
| 映像を出せない端末の逃げ道 | `<input type="file" accept="image/*" capture="environment">` |
| 1コマを画像にして送る | `canvas` の `drawImage` と `toBlob`、`fetch` |
| QRコードを読む | ZXing の PHP 移植（php-qrcode-detector-decoder）と PHP の GD |
| QRラベルを作る | qrcode-generator（JavaScript・SVG で出力） |
| データの保存 | SQLite |

ネイティブアプリは作っていません。Flutter や React Native も使っていません。PHP のファイル1本と、同じフォルダに置いたライブラリ2つだけです。App Store と Google Play の審査も、端末への配布もありません。設備に貼った QRコードを標準のカメラアプリで読めば、そのまま点検表の URL が開きます。

## 読み取りをブラウザ側でやらず、サーバーに任せた

ブラウザで QRコードを読む方法は、大きく3つあります。

1. **BarcodeDetector**（ブラウザに入っている読み取りの機能）
2. **jsQR や html5-qrcode、ZXing の JavaScript 版**（映像のコマを JavaScript で解析する）
3. **1枚撮ってサーバーへ送り、サーバーで読む**

Kurage 点検は3番目にしました。理由は3つです。

- BarcodeDetector は、使えるブラウザと使えないブラウザがあります。使えない端末のために、結局もう1つの読み方を持つことになります。
- JavaScript で毎コマ解析する方法は、古い端末で重くなります。現場で使う端末は、新しいとは限りません。
- 次の章で書く「写真入力への切り替え」をすると、どのみち写真1枚から読む処理が要ります。それなら、映像のときも1コマを写真として送れば、読み取りの処理は1つで済みます。

サーバーで読むので、連続して自動で読み取る動きにはなりません。利用者が「撮影する」を押した1コマを読みます。設備の前で立ち止まって1台ずつ撮る点検の使い方には、これで足ります。

## getUserMedia でカメラの映像を出す

背面のカメラを指定して映像をもらい、`video` に流します。

```html
<video id="video" playsinline muted autoplay></video>
```

```javascript
navigator.mediaDevices.getUserMedia({
  audio: false,
  video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1080 } }
}).then(function (stream) {
  video.srcObject = stream;
  return video.play();
}).catch(function () {
  // カメラを使えなかった → 写真入力へ切り替える
});
```

ここで決めたことが3つあります。

- **`facingMode` は `ideal` で頼む。** `exact` にすると、背面カメラの無い端末（パソコンなど）で失敗します。`ideal` なら、あれば背面、無ければ使えるカメラになります。
- **`video` に `playsinline` と `muted` を付ける。** iPhone では、これが無いと映像が全画面の再生に切り替わったり、自動で再生が始まらなかったりします。
- **HTTPS で出す。** getUserMedia は、HTTPS のページでしか使えません。社内に置くときも、証明書を入れた HTTPS が必要です。

![Kurage 点検の「QRを撮る」画面。カメラの映像の中に設備の QRコードが写り、下に「撮影する」のボタンがある](assets/ktenken-qr-scan-camera.png)

## 使えない端末は input の capture で救う

getUserMedia は、いつでも使えるわけではありません。カメラの許可を断った人、アプリの中で開くブラウザ、古い端末では、映像をもらえません。ここで「この端末では使えません」と出して終わると、現場では点検が止まります。

Kurage 点検は、映像をもらえなかったら写真入力に切り替えます。

```html
<input type="file" id="file" accept="image/*" capture="environment" hidden>
<button id="b-file">カメラを起動する</button>
```

`capture="environment"` を付けた `input` は、スマホでは端末のカメラがそのまま起動します。撮った写真が `input` に入るので、それを画像として読み込み、映像のときと同じ処理に渡します。

```javascript
file.onchange = function () {
  var f = this.files && this.files[0];
  if (!f) return;
  var im = new Image();
  im.onload = function () { send(im, im.naturalWidth, im.naturalHeight); };
  im.src = URL.createObjectURL(f);
};
```

切り替えの判断は1か所にまとめています。`navigator.mediaDevices` が無い、getUserMedia が失敗した、のどちらでも写真入力の画面を出します。一度切り替わったら、その画面の間は写真入力のままにします。断った許可を何度も聞き直すと、利用者が先へ進めなくなるためです。

![カメラの映像を出せない端末での画面。「設備の QRコードを撮影してください」の案内と「カメラを起動する」のボタンが出ている](assets/ktenken-qr-scan-file.png)

## 1コマを縮めて送る

映像でも写真でも、`canvas` に描いて JPEG にし、`fetch` でサーバーへ送ります。

```javascript
function send(src, w, h) {
  var k = Math.min(1, 1600 / Math.max(w, h));       // 長い辺を 1600px までに縮める
  cv.width = Math.round(w * k); cv.height = Math.round(h * k);
  cv.getContext("2d").drawImage(src, 0, 0, cv.width, cv.height);
  stopCamera();                                       // カメラを止める
  cv.toBlob(function (blob) {
    var fd = new FormData(); fd.append("image", blob, "qr.jpg");
    fetch("ktenken.php?p=scan_api", { method: "POST", body: fd })
      .then(function (r) { return r.json(); })
      .then(function (j) { if (j.ok) location.href = j.url; else showError(j.error); });
  }, "image/jpeg", 0.9);
}
```

スマホの写真は、そのままだと1枚で数MBあります。現場は電波が弱いこともあるので、送る前に長い辺を 1600px まで縮めます。QRコードを読むには、これで十分でした。

送ったあとは、`getTracks()` の `stop()` でカメラを止めます。止めないと、点検表の画面に移ってもカメラの印が点いたままになり、電池も減ります。

## サーバー側は ZXing（PHP）で読む

サーバーでは、ZXing を PHP に移植したライブラリ（php-qrcode-detector-decoder・MIT と Apache 2.0）で読みます。Composer を使わず、ライブラリのフォルダを置いて `spl_autoload_register` で読み込んでいます。PHP の GD が入っていれば動きます。

1回で読めないことがあるので、大きさと濃さを変えて、読めるまで試します。

```php
function kt_qr_read(string $file): ?string
{
    $im = @imagecreatefromstring((string)file_get_contents($file));
    if (!$im) return null;
    foreach ([800, 1200, 500] as $long) {                 // 長い辺をこの大きさにして試す
        $w = imagesx($im); $h = imagesy($im); $k = $long / max($w, $h);
        $s = $k >= 1 ? $im : imagescale($im, (int)round($w * $k), (int)round($h * $k), IMG_BICUBIC);
        foreach ([false, true] as $contrast) {            // そのまま → 白黒にして濃淡を強める
            $t = $s;
            if ($contrast) {
                $t = imagecreatetruecolor(imagesx($s), imagesy($s));
                imagecopy($t, $s, 0, 0, 0, 0, imagesx($s), imagesy($s));
                imagefilter($t, IMG_FILTER_GRAYSCALE);
                imagefilter($t, IMG_FILTER_CONTRAST, -40);
            }
            try {
                $r = (new Zxing\QrReader($t, Zxing\QrReader::SOURCE_TYPE_RESOURCE, false))->text();
                if (is_string($r) && $r !== '') return $r;
            } catch (Throwable $e) {}
        }
    }
    return null;
}
```

大きい画像をそのまま渡すと、PHP 版の ZXing は時間がかかり、かえって読めないことがありました。800px に縮めたものを最初に試すと、ほとんどがそこで読めます。読めなければ 1200px、500px、それぞれ濃淡を強めたもの、と順に試します。

読めた文字は、そのまま信用しません。QRコードの中身（URL）から設備の記号だけを取り出し、登録のある設備かどうかをデータベースで確かめてから、点検表の URL を返します。登録の無い QRコードを撮ったときは「この QRコードは、登録されている設備のものではありません」と返します。

![QRコードを読み取って開いた点検表。「消火器 1階 倉庫東」の点検項目が並び、良・不良を選べる](assets/ktenken-qr-check.png)

## QRラベルは JavaScript で SVG にする

設備に貼る QRラベルも、同じ画面の中で作ります。qrcode-generator（MIT）で、設備ごとの URL を SVG の QRコードにして並べ、ブラウザの印刷で紙に出します。

```javascript
document.querySelectorAll("[data-u]").forEach(function (el) {
  var q = qrcode(0, "M");          // 大きさは自動・誤り訂正は M
  q.addData(el.dataset.u);
  q.make();
  el.innerHTML = q.createSvgTag({ cellSize: 5, margin: 0 });
});
```

SVG なので、拡大して印刷してもぼやけません。QRコードの中身は、設備ごとの推測しにくい記号を付けた URL です。標準のカメラアプリで読んでも、Kurage 点検の「QRを撮る」画面で読んでも、同じ設備の点検表が開きます。

![QRラベルの画面。設備ごとの QRコードと設備の名前が並び、そのまま印刷できる](assets/ktenken-qr-labels.png)

## スマホの画面で気を付けたこと

- **点検の写真にも `capture="environment"`。** 不良の箇所を撮る写真の欄も同じ `input` です。ギャラリーを開かずに、すぐカメラが起動します。
- **写真の向きはサーバーで直す。** スマホの写真は、向きが EXIF に書いてあり、絵そのものは横倒しのことがあります。保存するときに EXIF の向きを読み、回してから長い辺 1000px に縮めて JPEG で残します。
- **`viewport-fit=cover`。** 画面の端まで使う端末でも、ボタンが切れ込みや下の線に隠れないようにしています。
- **ボタンは大きく。** 現場で片手で持ったまま押せるように、「撮影する」「保存する」は画面の幅いっぱいにしています。

## 確かめたこと

デモの環境で、次の2つの経路を通しました。

- スマホの画面の大きさにした Chrome に、カメラの映像の代わりに QRラベルの動画を流す。映像が出る → 「撮影する」 → 点検表が開く → 不良を1つ付けて保存 → 記録の一覧に出る、まで動きました。登録の無い QRコードの動画では、エラーの文が出ました。
- カメラの無いブラウザを iPhone の画面の大きさで開く。写真入力の画面に切り替わり、QRラベルの写真を渡すと、同じ設備の点検表が開きました。

どの画面でも、横へのはみ出しはありませんでした。

## 確かめていないこと

- 実物の iPhone・Android の機種ごとの動き
- 汚れた QRラベル、斜めから撮った QRラベル、暗い場所での読み取りの率
- 電波の弱い場所で、写真を送るのにかかる時間

## この実装で動いている Kurage 点検

Kurage 点検は、ここまで書いた部品で動いている設備点検アプリです。消火器、AED、フォークリフト、社用車といった設備に QRラベルを貼り、スマホで撮って、良・不良と写真を記録します。点検を忘れている設備と、不良の付いた設備が、一覧の上に出ます。

自社のサーバーに置いて使う形で、Kurage App Store に出しています。PHP と SQLite が動くサーバーがあれば、ファイルを置くだけで始められます。ソースが付くので、点検項目や画面を自社の設備に合わせて直せます。

- [Kurage 点検のデモ（見本の設備が11台入っています）](https://proto.exbridge.jp/ktenken/#ref=vibeblog-qr-getusermedia)
- [Kurage 点検の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=5fa4d3eefd3be9c8#ref=vibeblog-qr-getusermedia)
- [設備点検アプリとしての使い方をまとめた記事](https://exbridge.jp/vibeblog/2026-12-08-setsubi-tenken-app-qr-kurage-tenken.html)

QRコードとスマホのカメラを使う業務システム（在庫、入出庫、備品の貸し出し、巡回の記録など）を自社に合わせて作りたい場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=qr%E3%82%B3%E3%83%BC%E3%83%89%20%E8%AA%AD%E3%81%BF%E5%8F%96%E3%82%8A%20%E3%83%96%E3%83%A9%E3%82%A6%E3%82%B6&ref=vibeblog-qr-getusermedia#form)からどうぞ。
