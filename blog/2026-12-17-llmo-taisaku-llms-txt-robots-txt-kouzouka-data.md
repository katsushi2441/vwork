---
title: "LLMO 対策・AI検索 対策を自社サイトのコードで｜llms.txt、AI のクローラーを許可する robots.txt、構造化データ、5万件を超えたサイトマップの分け方"
title_aixsns: "ChatGPT や Perplexity などの AI 検索に会社のサイトを読んでもらうために、当社の電子書籍ストアと通販サイトで入れている対策を、コードに沿って書きました。llms.txt を本の一覧から毎回作る理由、名前を挙げた節に * の節の Disallow も写す robots.txt の書き方、画面の FAQ と同じ文から作る構造化データ、URL が 51,090件になったサイトマップを目次と 25,000件ずつのファイルに分けた作り、AI のクローラーの訪問をサーバーの側で記録する方法までです。"
title_hatena: "LLMO 対策をコードで説明する（llms.txt・robots.txt・JSON-LD の @graph・サイトマップの分割・AI のクローラーの記録）"
title_blogger: "LLMO 対策 AI検索 対策 llms.txt robots.txt GPTBot OAI-SearchBot 構造化データ JSON-LD FAQPage サイトマップ 分割 IndexNow GEO AEO SEO Kurage Track & GEO & SEO"
seo_title: "LLMO対策・AI検索対策をコードで（llms.txt・robots.txt・構造化データ）"
head_keyword: "LLMO 対策"
description: "ChatGPT・Perplexity・Copilot などの AI 検索に会社のサイトを読んでもらうための LLMO 対策を、当社の電子書籍ストア X-Direct Kurage Mind と通販サイト X-Direct のコードで説明します。llms.txt をデータベースから毎回作る理由、GPTBot・OAI-SearchBot を許可する robots.txt で名前を挙げた節に * の節の Disallow も写す理由、画面の FAQ と同じ文から作る JSON-LD の @graph、51,090件になったサイトマップを目次と 25,000件ずつのファイルに分けた作り、AI のクローラーの訪問をサーバーの側で記録する方法と、それぞれの確かめ方です。"
tags: [LLMO 対策, AI検索 対策, llms.txt, robots.txt, GPTBot, 構造化データ, JSON-LD, サイトマップ 分割, IndexNow, GEO, AEO, Kurage Track & GEO & SEO]
date: 2026-12-17
layout: default
permalink: /blog/2026-12-17-llmo-taisaku-llms-txt-robots-txt-kouzouka-data.html
pickup: [AIシステム基盤・AI導入]
og_stat: "LLMO 対策・AI検索 対策"
og_stat_label: "llms.txt と robots.txt をコードで"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

ChatGPT や Perplexity に調べものを頼む人が増えて、答えの中に名前が出てくる会社と、出てこない会社が分かれるようになりました。LLMO 対策、GEO、AI検索 対策といった言葉で語られることが多いのですが、中身を見ると、特別な裏技があるわけではありません。検索エンジンの索引に正しく入っていることが土台で、その上に、答えとして引用されやすい書き方と、AI のクローラーへの案内を足していく、という順番になります。

当社は、この順番で自社の電子書籍ストア X-Direct Kurage Mind と、通販サイト X-Direct に対策を入れてきました。その内容を、電子書籍[『AI検索に載るサイトの作り方 ― SEO・AEO・GEO（LLMO）で ChatGPT の答えに出る』](https://www.exdirect.net/mind/ai-search#ref=vibeblog-ai-search)にまとめています。この記事では、本の第2部と第3部から、コードの形と、なぜその形にしたのか、どう確かめているのかを書きます。

AI検索に載るサイトの作り方を、Kurage が1分ほどで話すショート動画でもご覧いただけます。

[![Kurage の驚きのショート動画「AI検索に裏技なし」。夕方の事務所でノートパソコンに向かう人の背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/8e58ddb5c6f57255.jpg)](https://kurage.exbridge.jp/kuragev.php?id=8e58ddb5c6f57255#ref=vibeblog-ai-search)

## 3つの言葉と、入れる順番

最初に言葉をそろえておきます。SEO は、Google や Bing の検索にページが見つけられ、索引に入り、正しい題名と説明で出るようにすることです。AEO（回答エンジン最適化）は、AI や検索の答えの中で、そのページの文が答えとして引用されやすい書き方と構造にすることです。GEO（生成エンジン最適化）と LLMO は、ChatGPT・Perplexity・Gemini などの AI 検索に、サイトが読まれ、引用元として出るようにすることで、本ではこの2つを同じものとして「GEO（LLMO）」と書いています。

順番は SEO が先です。AI 検索の多くは検索エンジンの索引を使って答えの材料を集めるので、検索に載っていないページは AI の答えにも出にくくなります。Google は、AI による概要や AI モードの引用元に出るには、ページが Google の索引に入っていることが条件で、そのための新しいファイルは要らない、と説明しています。ChatGPT の検索の機能は OAI-SearchBot というクローラーでページを集め、Copilot と Bing の AI による要約は Bing の索引を材料にしています。どの経路でも、まず読まれて索引に入ることが入口です。

## robots.txt：名前を挙げた節には、* の節の Disallow も写す

AI の答えに出るための作業でいちばん手前にあるのは、AI のクローラーを止めていないかどうかです。X-Direct の robots.txt は PHP で組み立てて返していて、OpenAI の3つのクローラー（学習用の GPTBot、検索の答えのための OAI-SearchBot、利用者の指示でページを読む ChatGPT-User）を名前で挙げて許可しています。ChatGPT の答えに商品を出したい、という当社の判断です。

```php
function kv_robots(): void {
    header('Content-Type: text/plain; charset=utf-8');
    $deny = "Disallow: /admin.php\nDisallow: /cart\nDisallow: /search\n";
    echo "User-agent: GPTBot\nUser-agent: OAI-SearchBot\nUser-agent: ChatGPT-User\n" . $deny . "\n"
       . "User-agent: Bytespider\nUser-Agent: TikTokSpider\nUser-agent: meta-externalagent\nDisallow: /\n\n"
       . "User-agent: *\n" . $deny . "\n"
       . 'Sitemap: ' . kv_origin() . "/sitemap.xml\n";
}
```

この書き方で気を付けているのは、名前を挙げた節にも、* の節と同じ Disallow を書いていることです。Google の説明では、クローラーは自分の名前に最も合う節を1つだけ使い、* の節とは合わせません。名前だけを並べて Disallow を書かないと、そのクローラーには何も止めていないことになり、管理画面やカートの URL まで読みに行ってよいことになります。同じ決まりを複数のクローラーに当てたいときは、User-agent の行を続けて並べ、その下に Disallow を書きます。

学習には使ってほしくないが ChatGPT の検索の答えには出たい、という会社は、GPTBot だけを別の節にして Disallow: / を書けば、OAI-SearchBot は許可したまま学習用だけを止められます。確かめ方は単純で、ブラウザで https://自社のドメイン/robots.txt を開き、* の節に Disallow: / が残っていないこと、答えに出たい AI のクローラーの名前が止める側の節に入っていないことを見ます。サーバーやセキュリティの製品の設定で、クローラーの名前を見て拒否していることもあるので、robots.txt だけで安心しないようにしています。

## llms.txt：手で書かず、本の一覧から毎回作る

llms.txt は、サイトの要点と主なページへのリンクを、AI が読みやすい Markdown の形でまとめたテキストのファイルです。2024年9月に提案されたもので、提案のページ自身が「標準にするための提案」と書いており、AI の会社が読むと約束しているものではありません。それでも置いているのは、何のサイトで何がどこにあるかを、会社の側が書いた短い文でまとめて渡せるからです。

Mind の /mind/llms.txt は、静的なファイルではなく PHP で返しています。開かれるたびに、データベースの公開中の本から一覧を作ります。見本として縮めた形です。

```php
function mind_page_llms(): void {
    header('Content-Type: text/plain; charset=utf-8');
    header('Cache-Control: public, max-age=3600');
    $o = '# ' . MIND_NAME . "\n\n> " . MIND_PUBLISHER . '（名古屋市）が運営する、…' . "\n\n";
    foreach (mind_sort_books(mind_books(true)) as $b) {
        $o .= '- [' . $b['title'] . '](' . mind_abs($b['slug']) . ')：' . $b['subtitle']
            . '（税込 ' . number_format((int)$b['price_yen']) . '円）' . "\n";
    }
    echo $o;
}
```

手で書いたファイルにしなかったのは、本を足したときに書き足すのを忘れるからです。もう1つの理由は、画面と llms.txt の言っていることをそろえるためです。llms.txt の「考え方」の欄は、トップの「考え方」の欄やよくある質問と同じ中身にしています。画面と llms.txt で言っていることが違うと、AI がどちらを読んだかで答えが変わってしまいます。古い数字が残るのも同じ理由で避けたいので、本の冊数や価格は毎回データベースから出しています。

Content-Type は text/plain にして文字コードを UTF-8 と明示し、1時間はキャッシュしてよいと返しています。検索に出すページの head には `<link rel="alternate" type="text/markdown" title="llms.txt" href="/mind/llms.txt">` を出し、ページを読んだ AI が要約の場所を見つけられるようにしています。/mind/llms.txt は X-Direct のサイトマップにも入れました。確かめるときは、ブラウザで llms.txt を開いて文字化けしていないことと、リンクが全部開けることを見ます。

## 構造化データ：@graph にまとめ、画面の FAQ と同じ文から作る

Mind のページには、会社（Organization）、サイト（WebSite）、ページの中身（トップは CollectionPage と ItemList、本の紹介ページは Book）、パンくず（BreadcrumbList）、よくある質問（FAQPage）を、1つの script の @graph に入れています。会社には `https://exbridge.jp/#org`、サイトには `https://www.exdirect.net/mind/#site` という @id を付け、本の publisher やサイトの publisher からは @id で指します。どのページでも会社の @id が同じなので、検索エンジンや AI から見て同じ1つの会社だと分かり、会社の情報を何度も書かずに済みます。

構造化データでいちばん大事な決まりは、画面に見えていることだけを書くことです。Google も、利用者に見えていない情報を構造化データに書かないように、と説明しています。そこで Mind では、よくある質問の文を本ごとの設定の1か所に置き、そこから画面の HTML と FAQPage の両方を作っています。見本として縮めた形です。

```php
function mind_faq(string $slug): array {
    $html = '<h2>よくある質問</h2>'; $ent = [];
    foreach (mind_faq_of($slug) as [$q, $a]) {
        $html .= '<h3>' . h($q) . '</h3><p>' . h($a) . '</p>';
        $ent[] = ['@type' => 'Question', 'name' => $q,
                  'acceptedAnswer' => ['@type' => 'Answer', 'text' => $a]];
    }
    return [$html, ['@type' => 'FAQPage', 'mainEntity' => $ent]];
}
```

同じ文から両方を作るので、画面の質問を直したのに構造化データだけ古い、ということが起きません。本の価格と在庫の状態も、データベースの値から毎回作ります。購入した方の評価が公開されている本にだけ評価の平均を足すのも、画面に無いものを書かないためです。JSON は配列から json_encode で出すので、引用符の付け忘れや余分なカンマは起きません。出したあとは、Google のリッチリザルト テストと schema.org の Schema Markup Validator にページの URL を入れて読めることを確かめます。

## サイトマップ：51,090件になったので、目次と 25,000件ずつのファイルに分けた

1つのサイトマップのファイルに入れられる URL は 50,000件までです。X-Direct は商品の数が多く、2026年12月16日にサイトマップの URL が 51,090件になって上限を超えました。そこで、件数が多いときは /sitemap.xml を目次（sitemapindex）にし、URL を 25,000件ずつのファイルに分ける作りにしました。見本として縮めた形です。

```php
$per = 25000;
if ($part === 0 && count($u) > 45000) {          // 多いときは /sitemap.xml を目次にする
    echo '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">';
    foreach (array_chunk($u, $per) as $i => $ch) {
        $mod = max(array_map(fn($r) => substr($r[1], 0, 10), $ch));
        echo '<sitemap><loc>' . $origin . '/sitemap-' . ($i + 1) . '.xml</loc>'
           . '<lastmod>' . $mod . '</lastmod></sitemap>';
    }
    echo '</sitemapindex>'; return;
}
```

切り替えを 50,000件ちょうどでなく 45,000件にしたのは、商品が少し増えたくらいで上限に届かないようにするためです。1つのファイルを上限の半分の 25,000件にしたのは、ファイルが大きくなりすぎず、商品が増えてもファイルが1つ増えるだけで済むからです。目次の lastmod には、そのファイルに入っている URL のいちばん新しい lastmod を入れています。目次の URL は /sitemap.xml のまま変えなかったので、robots.txt の Sitemap の行も、Search Console と Bing Webmaster Tools に登録したサイトマップの URL も、そのまま使えます。

lastmod には、サイトマップを作った日ではなく、ページの中身を変えた日を入れます。商品のページは商品の更新日、Mind の本の紹介ページはその本のいちばん新しい版を公開した日、案内や規約のような固定のページは中身を直した日をコードに書いています。開くたびに今日の日付を入れると、全部のページがいつも変わっているように見えて、lastmod が信用されなくなるからです。Google は IndexNow に参加していないので、Bing などへは IndexNow で URL を知らせ、Google へはサイトマップを Search Console に登録して、読まれた日を Search Console のサイトマップの画面で確かめる、という3つを1組にしています。

## AI のクローラーが来たかは、サーバーの側で記録する

robots.txt で許可して llms.txt を置いても、AI のクローラーが実際に読みに来たかは、それだけでは分かりません。ページに貼る JavaScript の計測タグは、ブラウザがそれを動かしたときに記録する作りなので、HTML を読むだけで JavaScript を動かさない AI のクローラーは記録に残りません。これを取り違えると、AI に読まれていないと誤って判断してしまいます。

当社の Kurage Track & GEO & SEO は、ページを返すサーバーの側で User-Agent を見て、人・検索エンジンのクローラー・AI のクローラー・それ以外のボットの4つに分けて記録します。HTML のファイルを置いているだけのサイトでは、Apache の .htaccess の書き換えで、クローラーが .html を開いたときだけ記録のためのプログラムに回し、1件記録してから元の HTML をそのまま返します。人のアクセスはこの書き換えを通らないので、表示の速さは変わりません。PHP で作ったサイトでは、auto_prepend_file の設定で、すべての PHP のページの最初に記録のためのファイルを読み込ませます。

User-Agent は名乗るだけなら誰でも名乗れるので、厳密に見たいときは、各社が公開しているクローラーの IP アドレスの範囲と照らし合わせます。また、クローラーが来たことと、AI の答えに引用されたことは別のことです。引用されたかどうかは、Bing Webmaster Tools の AI Performance のように、AI の会社の側が出している数字で見ます。

## 判定に生成 AI を使わない診断で、直す前と後を比べる

直したことが効いているかを、毎回 head を開いて確かめるのは手間がかかります。Kurage Track & GEO & SEO は、URL を1回入れると、SEO を10の分類、AEO を7つの観点、GEO を8つの観点で続けて診断し、1枚の結果にまとめます。GEO のいちばん重い観点は AI のクローラーの許可で、ここで止めていると、ほかの観点が満点でも引用されないからです。

この診断の判定には、生成 AI を使っていません。タグがあるか、許可されているか、字数がいくつか、決まった言い回しがいくつあるか、という実測と数え上げだけで点を付けています。生成 AI に「このページは引用されやすいか」を判定させると、同じページでも聞くたびに点が変わることがあり、直したから上がったのか、たまたま上がったのかが分からなくなります。同じページなら何度測っても同じ点になるように作ったのは、直す前と直した後を比べるためです。点は直す順番を決めるための目安で、AI 検索で実際に何番目に出ているかを測ったものではありません。

## キットと本

この記事のコードと考え方は、次の本とシステムにまとめています。

- [電子書籍『AI検索に載るサイトの作り方』の紹介ページ（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-search#ref=vibeblog-ai-search)：SEO・AEO・GEO（LLMO）の定義から、当社のサイトで入れた対策のコード、自社のサイトで始める順番、12項目の点検表と Claude Code に渡せる指示書までをまとめた本です。
- [本の中身と、どんな会社に向けた本かの紹介（X-Direct ブログ）](https://www.exdirect.net/guide/ai-kensaku-ni-noru-site-no-tsukurikata-llmo-taisaku#ref=vibeblog-ai-search)：ネットで集客している会社が、この本をどう使えばよいかを紹介した記事です。
- [Kurage Track & GEO & SEO の商品ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=85d96326308722b1#ref=vibeblog-ai-search)：SEO・AEO・GEO の診断と、AI のクローラーの訪問の記録を、自社のサーバーに置いて使うシステムです。
- [Kurage Track & GEO & SEO のデモ](https://proto.exbridge.jp/ktrackgeoseo/#ref=vibeblog-ai-search)：自社のサイトの URL を入れると、3つの点と観点ごとの点を見られます。
