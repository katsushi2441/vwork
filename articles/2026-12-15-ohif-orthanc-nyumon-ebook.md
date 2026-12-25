---
title: "OHIF Viewer＋Orthanc 入門｜研究・教育用の DICOM ビューアを自社サーバーに立て、日本語の画面で CT・MRI を開く本"
emoji: "📘"
type: "tech"
topics: ["ohif", "電子書籍", "oss", "医療画像", "mcp"]
description: "ブラウザで動く DICOM ビューア OHIF Viewer と画像サーバー Orthanc を、自社のサーバー1台に Docker Compose で立てる電子書籍『OHIF Viewer＋Orthanc 入門』の紹介です。v3.13.15 で本家の日本語が665語中63語だったこと、日本語にした仕組み、公開データの CT・MRI で3断面と長さの計測を確かめたこと、バックアップを空の Orthanc に戻して385枚が戻ったことを、当社が確かめた範囲で書いています。"
seo_title: "OHIF Viewer 入門｜研究・教育用の DICOM ビューアを日本語で"
head_keyword: "ohif viewer 入門"
og_stat: "OHIF Viewer＋Orthanc 入門"
og_stat_label: "665語の訳・CTとMRIで確認"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。ブラウザで動く医療画像（DICOM）のビューア OHIF Viewer と、画像をためておくサーバー Orthanc を、研究室や社内のサーバー1台に入れて、日本語の画面で CT・MRI を開けるようにするまでを書いた『OHIF Viewer＋Orthanc 入門』を、当社の電子書籍の販売サイト X-Direct Kurage Mind で出版しました。研究や教育で使う公開データや匿名化した画像を見るソフトが決まったパソコンにしか入っておらず、別の部屋から画像を見たいときに困っている研究室・教育機関・医療機関の研究や教育の部門の情報システムの担当の方や、導入を頼まれたシステム会社の方に向けた本です。

[![『OHIF Viewer＋Orthanc 入門』の表紙](https://www.exdirect.net/mind/pub/ohif-orthanc/cover.jpg)](https://www.exdirect.net/mind/ohif-orthanc#ref=vibeblog-ohif-orthanc)

## OHIF Viewer＋Orthanc とは

OHIF Viewer は、パソコンにソフトを入れずに、Chrome や Edge で検査一覧から画像を開き、アキシャル・サジタル・コロナルの3断面（MPR）に切り替えたり、長さや角度を mm で測ったりできるオープンソースです。ライセンスは MIT で、画像を描く部品の cornerstone3D も MIT です。OHIF Viewer はそれ自体では画像をためないので、画像は Orthanc という軽い画像サーバーに置き、そこから DICOMweb という決まった形で読み出して表示します。Orthanc 本体は GPLv3、DICOMweb のプラグインは AGPLv3 です。

本で使っているのは、当社が2026年11月23日に Ubuntu 22.04・Docker 28.4.0 のサーバーで立てて確かめた、OHIF Viewer v3.13.15 と Orthanc（Docker イメージ 26.11.1、Orthanc 1.13.1）の組み合わせです。

本の「はじめに」に書いたとおり、このキットとこの本は、参考閲覧用の環境を作るためのものです。診断（読影）には使わないでください。キットの手順書は、診断に使う場合はプログラム医療機器としての承認が必要になる場合がある、と書いています。本の著者紹介にも書いたとおり、当社は診断に使えるかどうかや、医療機器としての扱いについては判断していません。キットは、公開データや匿名化した画像を、研究・教育・操作の練習のために見る環境を作るもので、実際の患者の画像を診療に使うことは想定していません。CT・MRI の装置（モダリティ）や既存の PACS とつなぐこと、実際の患者の画像を登録・保管・転送する運用も、キットの範囲の外です。

## この本で書いたこと

本は、2つのオープンソースが何をするもので何ができないかの説明から始まり、第2章でサーバー、番号（ポート）、誰がどこから見るか、入れる画像の扱いを先に決めます。第3章で Docker Compose で起動してサンプルを入れ、第4章で日本語にした仕組みと訳の直し方、第5章で CT と MRI を開くところ、第6章で入口の認証やバックアップなどの運用を説明し、困ったときの逆引きと AI に頼む文の例を最後に載せています。

本の中で、当社が実際に確かめて書いたことをいくつか挙げます。

1つ目は、本家の日本語がどこまであったかです。OHIF Viewer の画面の文言は英語で36区分・665語あり、本家の日本語は v3.13.15 で数えると5区分・63語（9.5%）だけでした。「About」が「につい」になっている誤りもあり、v3.13 の新しい検査一覧は見出しの英語がプログラムに直接書き込まれていて、言語を切り替えても英語のままでした。キットでは665語の訳と、直接書き込まれた英語22語の置き換えを入れています。キーの名前や MPR・SUV などの略語、メーカー名の42語は英語のまま残しています。

2つ目は、日本語を差し込むときに踏んだ落とし穴です。OHIF は翻訳を外から足す口を公開していないので、キットは本体に1行だけ差し込みます。ところが `app.bundle.*.js` を書き換えても画面は変わりませんでした。nginx が圧縮済みの `.js.gz` の方を返す設定で、`.js` そのものは0バイトだったためで、キットは `.gz` の方を書き換えています。差し込む目印の行が見つからない版では、ビルドを止める作りです。

3つ目は、画面での確かめです。米国 NCI の TCIA が公開している胸部CT 133枚と頭部MRI 192枚・60枚を入れ、検査一覧の見出しが「患者」「患者ID」「検査日」と日本語で出ること、CT を3断面に切り替えられること、長さを測ると「54.1 mm」のように出ることを画面写真で確かめています。サンプルの MRI の T1 造影は頭の外の真っ黒な断面から表示されるので、断面を送ってください、ということも書きました。

4つ目は、使い続けるための守りです。OHIF の画面には既定で認証がないので、入口に ID とパスワードをかけ、認証なしで 401、正しい組で 200 になることを確かめました。Orthanc への中継は読むだけにし、画像の登録（POST）が 403 で断られることも確かめています。

5つ目は、バックアップと戻し方です。2026年12月15日に、サンプル385枚を入れた Orthanc のバックアップを、ボリュームごと消して立て直した空の Orthanc に戻したところ、検査3・シリーズ3・画像385枚に戻り、DICOMweb の検査の検索も 200 で返りました。

HTTPS をかけて外に出す形、Ubuntu 22.04 以外の OS、別の版への更新は、本の中で「確かめていない」と書いています。

## AI に読ませて、一緒に導入する

この本は、AI が読める電子書籍です（MCP 対応）。購入すると、あなた専用の URL が届きます。Claude Code を使っている方は、次の1行でこの本を AI に読める形で足せます。

```bash
claude mcp add --transport http ohif-orthanc-book <あなた専用の URL>
```

足したあとは、「この本の手順で OHIF Viewer と Orthanc を立てて、サンプルを入れて、入口に ID とパスワードもかけて」のように頼めば、AI が本の該当する章を読み、解説しながら起動からサンプルの登録、入口の認証、バックアップまで一緒に進めます。ChatGPT や Claude のアプリにも足せて、本の中を探して読み、要約や解説をしてくれます。

ただし本の第8章では、パスワードを AI に貼らないこと、患者の画像や患者の情報を AI に渡さないこと、画像を見て判断することを AI に任せないことをお願いしています。

## 日本語導入キット（Kurage App Store）との違い

本は、なぜそうするのか、どう確かめたのかを説明する解説です。これとは別に、当社は Kurage App Store で導入キットを出しています。キットは、手順書6章、OHIF の日本語版を作る Dockerfile を含む Docker Compose の一式、日本語の文言（36区分・665語）と置き換え表、比べる用の本家の原文、サンプルの取得・登録などのスクリプト、実機の画面写真8枚をまとめた一式です。画像そのものは入っていません。

キットの商品説明にも「参考閲覧用です。診断には使わないでください。」と書いています。利用の範囲は、商品説明では「本キットは手順書・訳文・設定一式の購入です。購入者の社内利用に限ります（再配布不可）」、本の第1章と第6章では「キットそのもの（手順書・訳文・設定一式）は、購入した会社の社内での利用に限られ、再配布はできません」と書いています。

キットの中身は [研究・教育用の DICOM ビューアを自社サーバーに — OHIF Viewer＋Orthanc 日本語導入キット（公開データの CT・MRI のサンプル付き）](https://kappstore.exbridge.jp/app.php?id=0bb3640c5a9b243d#ref=vibeblog-ohif-orthanc) のページで見られます。キットを作ったときの記録は [研究・教育用の DICOM ビューアを自社サーバーに（OHIF Viewer＋Orthanc を日本語にして、CT・MRI の3断面と計測まで確かめた記録）](https://exbridge.jp/vibeblog/2026-11-23-ohif-viewer-orthanc-nihongo-dounyu-kit.html) という記事に、エンジニアと一緒に2日で設置と設定を進める案内は [OHIF Viewer を日本語で導入（研究・教育用に、自社のサーバーに2日で）](https://exbridge.jp/vibeblog/2026-12-06-ohif-nihongo-customize-2days.html) という記事に書いています。

## 本を読む・キットを見る

- 本の紹介ページ（X-Direct Kurage Mind）: [『OHIF Viewer＋Orthanc 入門』](https://www.exdirect.net/mind/ohif-orthanc#ref=vibeblog-ohif-orthanc)
- 導入キット（Kurage App Store）: [研究・教育用の DICOM ビューアを自社サーバーに — OHIF Viewer＋Orthanc 日本語導入キット（公開データの CT・MRI のサンプル付き）](https://kappstore.exbridge.jp/app.php?id=0bb3640c5a9b243d#ref=vibeblog-ohif-orthanc)
- キットを作ったときの記録（記事）: [研究・教育用の DICOM ビューアを自社サーバーに（OHIF Viewer＋Orthanc を日本語にして、CT・MRI の3断面と計測まで確かめた記録）](https://exbridge.jp/vibeblog/2026-11-23-ohif-viewer-orthanc-nihongo-dounyu-kit.html)

## 『AIシステム基盤の作り方』も出版しています

[![『AIシステム基盤の作り方』の表紙](https://www.exdirect.net/mind/pub/ai-kiban/cover.jpg)](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-ohif-orthanc)

同じ X-Direct Kurage Mind で、当社は『AIシステム基盤の作り方』という本も出版しています。会社の業務を AI で自動化するための土台を、業務システム、AI の入口（MCP）、AI 手順書、記録と人の確認、止まらない置き場所の5つの層に分けて説明した本です。Copilot や ChatGPT を入れただけでは、AI は業務システムに手が届かないので、業務は自動化されません。

付録Eには、当社が GitHub で公開している15のシステム（経費精算・勤怠・請求書・グループウェア・AI メール・通販・受発注・価格表・BI・AI 手順書など）と、その入れ方の入口をまとめました。この本も AI が読める形なので、Claude Code に読ませれば、解説を聞きながら、これらのシステムを御社のサーバーに入れていけます。

OHIF Viewer＋Orthanc を入れたあと、ほかの業務も AI に任せていきたい会社は、あわせて読んでみてください。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-ohif-orthanc)
- [この本の紹介と目次（記事）](https://exbridge.jp/vibeblog/2026-12-11-ai-system-kiban-ebook.html)
