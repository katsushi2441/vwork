---
title: "AIで業務自動化するには「AIシステム基盤」が要る｜Copilot や Claude Code を入れるだけでは業務は変わらない。化学分析会社で約40の業務システムを120時間で作ってわかったこと"
title_aixsns: "Copilot や Claude Code を入れれば業務が自動化されるわけではありません。文を書く・調べるといった業務支援は生成AIでもできますが、業務をAIに任せるには、AIが業務システムを直接操作できる土台が要ります。化学分析会社で約40の業務システムを4か月・120時間で作り、自社の業務もすべてAIと回すようにしてわかったことを「AIシステム基盤」としてまとめました"
title_hatena: "AIで業務自動化するには「AIシステム基盤」が要る"
title_blogger: "AI 業務自動化 AIシステム基盤 AI顧問 AI導入支援 Linux"
tags: [AI業務自動化, AIシステム基盤, AI導入支援, AI顧問, 業務システム, 生成AI, Claude Code]
description: "Copilot や Claude Code を導入しただけでは、業務の自動化はできません。業務支援は生成AIでもできますが、AIに業務を任せるには、AIが業務システムを読み書きできる土台、AIシステム基盤が必要です。化学分析会社で約40の業務システムを4か月・120時間で開発した経験と、自社の業務をすべてAIと回している実例からまとめました。"
seo_title: "AIで業務自動化するには「AIシステム基盤」が要る"
head_keyword: "AI 業務自動化"
og_stat: "AIシステム基盤"
og_stat_label: "AIで業務を自動化するための土台"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
date: 2026-11-28
layout: default
permalink: /blog/2026-11-28-ai-system-kiban-gyomu-jidoka.html
pickup: [AIシステム基盤・AI導入]
---

名古屋でシステム開発をしている小嶋です。

AIで業務を効率化したい、自動化したいという相談が増えました。よく聞くのが、「Copilot や Claude Code を入れてみたけれど、業務そのものはあまり変わらない」という声です。

この1年、お客様の会社と自社で、AIと一緒に仕事をする仕組みを作ってきました。そこでわかったのは、AIで業務を自動化するには、AIの道具を入れるだけでは足りず、AIが業務システムを直接扱える土台が要るということです。この記事では、その土台を「AIシステム基盤」と呼んで、考えをまとめます。

## 1分で見る：Kurage の考察ショート動画

この記事の要点を、Kurage が1分ほどで話すショート動画にしました。

[![Kurage の考察ショート動画「AIシステム基盤」。Copilot を入れるだけでは業務は変わらない理由](https://kurage.exbridge.jp/thumbs/eb826d1a98b550a7.jpg)](https://kurage.exbridge.jp/kuragev.php?id=eb826d1a98b550a7#ref=vibeblog-ai-system-kiban)

- [Kurage の考察ショート「AIシステム基盤」（1分ほど）](https://kurage.exbridge.jp/kuragev.php?id=eb826d1a98b550a7#ref=vibeblog-ai-system-kiban)
- [AIシステム基盤を1枚の資料で（PDF・A4）](https://exbridge.jp/pdf/ai-system-kiban.pdf#ref=vibeblog-ai-system-kiban)

## 業務支援と業務自動化は違う

生成AIを入れてすぐにできるのは、業務支援です。

- 文章の下書きを作る
- 調べものをまとめる
- プログラムを書く
- 表やメールの文面を整える

どれも、人の作業をAIが手伝う形です。AIが作ったものを、人が業務システムに貼り付けたり、送ったりします。

業務自動化は、その先です。受注を受け付けて仕入先に発注する、メールを読んで返事を出し、片付ける、会計に記帳する。業務そのものをAIに任せるには、AIが受注の記録、メール、会計といった業務システムを、直接読んで書けなければなりません。

Copilot や Claude Code は、AIの側の道具です。AIが触れる業務システムが無ければ、AIは手伝うことしかできません。

## 化学分析会社で約40の業務システムを作った

このことに気づいたのは、ある化学分析会社での仕事でした。

4か月、1か月30時間、合わせて120時間で、約40の業務システムを開発しました。基幹業務を除いた、技術部門・営業部門・総務部門のほぼすべての業務を支える仕組みです。

- グループウェア
- 文書管理システム
- 全文検索エンジン
- 企業内のAIチャットボット
- 報告書の作成アシスト
- 報告書のチェック
- 測定器が出したグラフを表に変えるシステム
- 見積書の作成アシスト
- 入札情報や官報のチェック
- 障害の分析
- 障害の検知システム
- ネットワークの運用支援
- 人事管理システム
- X投稿の支援、ブログ、CMS

120時間で40の業務システムを作れたのは、開発そのものをAIと一緒に進めたからです。そして作っていくうちに、作ったシステムどうしがつながり、AIがその上で仕事をできるようになっていきました。報告書の作成アシストが文書管理システムの過去の報告書を読み、チャットボットが全文検索エンジンで社内の資料を探す、という具合です。

一つひとつのシステムより、AIが業務のデータに触れられる土台がそろったことのほうが、効いていると感じました。

## 自社の業務も、すべてAIと回している

当社でも、自分が行う業務のシステムを、すべてAIが操作できる形にしました。

- **会計・基幹業務**（kverp）
- **メール**（kmail）：受信箱を読み、返事を作り、送ったあとに振り分ける
- **ネットショップ**（kvcart で動かしている X-Direct）：受注、仕入先への発注書、納期と振込先の案内、出荷の連絡、商品の登録
- **データベースの窓口**（kdbagent）：決められた表だけを、AIが読み書きする
- **Google 広告と Merchant Center**：日別の費用の確認、入札の調整、不承認の商品の手直し
- **ブログ（vibeblog）と Kurage の動画**：記事の公開、ショート動画、YouTube への投稿

今は、受注から仕入先への発注、お客様へのご案内、出荷の連絡、広告の調整、記事と動画の公開まで、ほぼすべての業務をAIと一緒にしています。人がするのは、判断と確認、そして「送って」「直して」の指示です。

## AIシステム基盤とは

ここまでの経験から、AIで業務を自動化するための土台を「AIシステム基盤」と呼ぶことにしました。中身は次のようなものです。

1. **業務システムがそろっている**：業務のデータが、紙や個人のパソコンではなく、システムの中にある
2. **AIが操作できる入口がある**：業務システムごとに、AIが読み書きできる入口（APIやMCP）がある。触れてよい範囲も決めておく
3. **記録が残る**：AIがいつ何をしたかが残り、人があとから確かめられる
4. **止まらずに動く**：受注の取り込みや定期の処理が、夜も休日も動き続ける

AIの道具（Copilot や Claude Code）は、この上に乗るものです。土台があれば、使うAIを替えても業務は回り続けます。

## AIシステム基盤を1枚の資料で

ここまでの話を、A4 1枚の資料にまとめました。左が「AIを入れただけの会社」、右が「AIシステム基盤がある会社」です。画像を押すと PDF が開きます。

<div style="display:flex;flex-wrap:wrap;gap:20px;align-items:flex-start;margin:16px 0 8px">
<a href="https://exbridge.jp/pdf/ai-system-kiban.pdf#ref=vibeblog-ai-system-kiban" target="_blank" rel="noopener" style="flex:1 1 320px;max-width:520px;display:block;border:1px solid #d5dee8;border-radius:14px;overflow:hidden;background:#fff;box-shadow:0 6px 20px rgba(16,36,43,.08)"><img src="https://exbridge.jp/pdf/ai-system-kiban.png" alt="AIシステム基盤の説明資料（A4）。AIを入れただけの会社と、AIシステム基盤がある会社の違い、5つの層、めざす4段階、化学分析会社の実績、進め方" width="992" height="1404" style="width:100%;height:auto;display:block"></a>
<div style="flex:1 1 260px;min-width:0">
<ul style="margin:0 0 14px;padding-left:1.2em;line-height:1.85">
<li><b>違いはAIの道具ではなく、AIが業務システムに届くかどうか。</b>AIは Copilot・Gemini・ChatGPT・Claude Code のどれでも構いません。</li>
<li><b>つくるもの</b>：業務システム、AIの入口（API・MCP）、記録と承認、止まらない置き場所（Linux サーバー）。</li>
<li><b>めざす姿</b>：① 業務支援 → ② 業務自動化 → ③ AI駆動経営 → ④ 完全自動の収益化。</li>
<li><b>実績</b>：ある化学分析会社で、4か月・120時間で約40の業務システム（1つ平均3時間）。</li>
</ul>
<p style="margin:0"><a href="https://exbridge.jp/pdf/ai-system-kiban.pdf#ref=vibeblog-ai-system-kiban" target="_blank" rel="noopener" style="display:inline-block;border-radius:10px;padding:10px 14px;font-weight:700;text-decoration:none;background:#0a8f85;color:#fff;margin:0 8px 8px 0">資料をPDFで開く（A4・1枚）</a><a href="https://exbridge.jp/ai-it-komon.html#ref=vibeblog-ai-system-kiban" style="display:inline-block;border-radius:10px;padding:8px 12px;font-weight:700;text-decoration:none;border:2px solid #0a8f85;color:#0a8f85;background:#fff">AI-IT顧問を見る</a></p>
</div>
</div>

## 置き場所は Linux がよい

AIシステム基盤を動かす場所は、Linux を標準にしています。当社も、化学分析会社でも Linux で動かしています。

- 夜も休日も止まらずに動かせる
- すべてコマンドで扱えるので、AIが自分で状態を調べて、直して、また確かめられる
- 業務システムの部品（Python、PHP、データベース、MCP のサーバーなど）が、そのまま動く
- 遠くから保守できるので、改修を続けやすい

社員の方が使うパソコンは、Windows のままで構いません。ブラウザから業務システムを開くだけです。

## AI-IT顧問契約の中で、AIシステム基盤を作りませんか

AIシステム基盤は、業務を次々にAIが扱える形にしていくことで、できあがっていきます。化学分析会社では、1か月30時間で毎月約10、4か月で約40の業務システムを作りました。1つの業務システムにかかったのは、平均で約3時間です。

そこで当社では、AI-IT顧問契約の中で、お客様の会社のAIシステム基盤を作っていくことを提案しています。困っている業務を次々にシステムにし、毎月いくつもの業務をAIが扱えるようにしていきます。

「Copilot を入れたけれど、業務が変わらない」という会社ほど、AIの道具ではなく、AIが触れる業務システムの側に手を入れると、変わり始めると考えています。

- [AI-IT顧問](https://exbridge.jp/ai-it-komon.html#ref=vibeblog-ai-system-kiban)

## よくある質問

### Copilot や Claude Code を入れれば、業務は自動化できますか？

文章を書く、調べる、プログラムを書くといった業務支援はできます。ただ、受注や発注、メールの処理、会計のように業務そのものをAIに任せるには、AIが業務システムを直接読み書きできる土台（AIシステム基盤）が要ります。

### AIシステム基盤とは何ですか？

AIで業務を自動化するための土台です。業務のデータがシステムの中にあり、AIが読み書きできる入口があり、AIのしたことが記録に残り、止まらずに動く。この4つがそろった状態を指しています。

### どのくらいの期間で作れますか？

ある化学分析会社では、4か月、1か月30時間、合わせて120時間で約40の業務システムを作りました。1つの業務システムにかかったのは、平均で約3時間です。

### Windows のパソコンでも動きますか？

社員の方が使うパソコンは Windows のままで構いません。AIシステム基盤を動かす場所は、止まらずに動き、AIが操作しやすい Linux をおすすめしています。
