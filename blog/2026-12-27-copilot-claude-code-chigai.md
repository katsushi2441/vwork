---
title: "Copilot と Claude Code の違い｜Office の中で手伝う AI と、ファイルをまたいで作業を進める AI"
title_aixsns: "会社で Microsoft 365 Copilot を入れたあと、「Claude Code というのもあるらしい」と聞いて、違いを調べている方へ。Copilot は Word や Teams の中で人の作業を手伝い、Claude Code はパソコンのフォルダを相手に、ファイルをまたいだ作業を最後まで進めます。動く場所、得意な仕事、社内データへの届き方、教え方、権限、料金の考え方を順に並べ、使い分けを書きました"
title_hatena: "Microsoft 365 Copilot を入れた会社が、Claude Code を知ったときに読む比較。競合ではなく、働く場所が違う"
title_blogger: "Copilot Claude Code 違い 比較 Microsoft 365 Copilot 使い分け Skill CLAUDE.md MCP 業務効率化 情シス 中小企業"
seo_title: "Copilot と Claude Code の違い｜動く場所・得意な仕事・使い分け"
head_keyword: "Copilot Claude Code 違い"
description: "Microsoft 365 Copilot と Claude Code の違いを、情シス・総務・経営者の方に向けてまとめました。Copilot は Word・Excel・Teams・Outlook の中で人の作業を手伝い、Claude Code はパソコンのフォルダを相手にファイルをまたいだ作業を進めます。動く場所、得意な仕事、社内データへの届き方、教え方（プロンプトとエージェント／CLAUDE.md と Skill）、権限、料金の考え方を順に並べ、Office の中は Copilot、ファイルをまたぐ定型作業は Claude Code、基幹のデータは業務システムと MCP、という使い分けを書いています。"
tags: [Copilot, Claude Code, Microsoft 365 Copilot, Copilot Claude Code 違い, 生成AI 比較, 業務効率化, AI導入, 情シス, 中小企業]
date: 2026-12-27
layout: default
permalink: /blog/2026-12-27-copilot-claude-code-chigai.html
pickup: [AIシステム基盤・AI導入]
og_stat: "Copilot と Claude Code"
og_stat_label: "違いと使い分け"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

会社で Microsoft 365 Copilot を入れた、あるいは入れようとしているときに、「Claude Code というのも業務に使えるらしい」と聞くことが増えてきたと思います。どちらも AI ですが、何が違うのか、両方要るのか、名前だけでは分かりにくいところです。

最初に2つ断っておきます。

1つ目。この記事で Copilot と書くのは、法人向けの Microsoft 365 Copilot のことです。プログラマー向けの GitHub Copilot のことではありません。プログラムを書く道具どうしの比較を探している方には、この記事は合いません。

2つ目。当社は自社の業務を Linux のサーバーの上で、Claude Code と業務システムを使って回しています。Windows のパソコンで Claude Code を業務に使った記録は、当社にはありません。Claude Code の Windows での入れ方や機能は、2026年12月27日に Anthropic の公式ドキュメントを読んで確かめた内容です。Copilot については、当社がこれまでの記事で、Microsoft の公式の資料と公的機関の試験の報告を読んで書いたことをもとにしています。どちらも最新は公式のページで確かめてください。

この記事の内容を、Kurage が1分ほどで話すショート動画にしました。

[![Copilot と Claude Code の違い｜Office の中で手伝う AI と、ファイルをまたいで作業を進める AI](https://kurage.exbridge.jp/thumbs/1ca3f2347ec0dab1.jpg)](https://kurage.exbridge.jp/kuragev.php?id=1ca3f2347ec0dab1#ref=vibeblog-claude-code-copilot)

- [Kurage の解説ショート「Copilot と Claude Code の違い」（1分）](https://kurage.exbridge.jp/kuragev.php?id=1ca3f2347ec0dab1#ref=vibeblog-claude-code-copilot)

## 先に結論：競合というより、働く場所が違う

2つは同じ仕事を取り合う関係ではない、と私は考えています。

- **Copilot** は、人が Word・Excel・Teams・Outlook を開いて作業している、その画面の中で手伝う AI です
- **Claude Code** は、パソコンのフォルダを相手に、ファイルをまたいだ作業を自分で最後まで進める AI です

人が Office を開いている時間を速くしたいなら Copilot、人が Office を開いてやっている定型の作業そのものを任せたいなら Claude Code、という分かれ方です。以下、項目ごとに並べます。

## 違い1：動く場所

**Copilot** は、Word、Excel、PowerPoint、Outlook、Teams の中にボタンがあります。社員は新しい画面を覚えなくて済みます。会社が Microsoft 365 を使っていれば、契約も管理も今の延長です。

**Claude Code** は、パソコンの中のフォルダを作業場所にします。もともとはターミナル（黒い画面）で使う道具ですが、公式ドキュメントによると、いまは次の入口があります。

- ターミナル。Windows 10（1809 以降）にそのまま入り、管理者権限は要りません。WSL でも動きます
- Claude のデスクトップアプリの「Code」タブ。Windows 版があり、作業するフォルダを選んで使います
- VS Code の拡張

ターミナルを使わない人向けには、同じ基盤で動く Cowork というものもデスクトップアプリにあります。

## 違い2：得意な仕事

**Copilot** が効いているのは、会議・メール・社内の文書探しです。英国政府が約2万人で行った試験でも、東京都中野区の検証でも、よく使われて時間が減ったのは Teams の会議の要約、Outlook の長いやりとりの要約と下書き、社内の文書の参照でした。くわしくは次の記事に書きました。

- [Copilot 活用事例｜Excel・Teams・Outlook・PowerPoint で、できることと向かないこと](https://exbridge.jp/vibeblog/2026-12-27-copilot-katsuyou-jirei-excel-teams-outlook.html#ref=vibeblog-copilot-claude-code)

**Claude Code** が得意なのは、複数のファイルをまたぐ作業です。フォルダの中の Excel・CSV・PDF を読み、必要ならその場でプログラムを書いて動かし、集計して、別のファイルに書き出すところまで進めます。たとえば「このフォルダの請求書の PDF を全部読んで、取引先ごとの一覧を Excel にして」という頼み方ができます。Anthropic が用意しているスキルには、xlsx・docx・pptx・pdf を扱うものがあります。

違いをひとことで言うと、Copilot は開いているファイルや会議について人を手伝い、Claude Code は頼まれた作業を、ファイルを自分で開け閉めしながら進めます。

なお、Microsoft も Office の中の Copilot に、何手も続けて作業する Agent Mode や、長い仕事を進める Copilot Cowork を足しています。「Copilot は手伝うだけ」と言い切れる状況ではなくなってきているので、ここは今の機能を公式のページで見てください。

### Copilot を入れているお客様のところで見た使い方

私が実際に見た例も書いておきます。会社で Copilot を導入しているお客様のところで、社員の方が使っているところを見せてもらいました。使われていたのは、Word・Excel・PowerPoint・SharePoint での文章や資料の生成と、社内の文書の検索でした。プログラムを書かせて業務を自動化する、という使い方は見かけませんでした。

これは、そのお客様の使い方が浅いという話ではないと思います。公的な試験の結果とも合っていて、Copilot を入れた会社のごく普通の姿です。Copilot は Office の中で「書く・まとめる・探す」を手伝うように作られているので、自然にそういう使い方になります。

ここで、言葉で頼んで AI にプログラムを作らせる「バイブコーディング」と比べると、違いがはっきりします。

- Copilot で Office を使う：言葉で頼むと、文書や資料ができます。次に同じ仕事が来たら、また人が頼みます。1回の作業が速くなります。
- Claude Code に頼む：言葉で頼むと、プログラムができて動きます。うまくいったものを残しておけば、次からは同じ仕事を仕組みが進めます。作業そのものが減っていきます。

Windows のパソコンで Claude Code を使う事務の方は、Python を知らないまま、このバイブコーディングの入口に立つことになります。そのあたりは次の記事に書きました。

- [Claude Code の業務効率化は Windows だけでどこまでできるか](https://exbridge.jp/vibeblog/2026-12-27-claude-code-gyomu-koritsuka-windows-doko-made.html#ref=vibeblog-copilot-claude-code)

## 違い3：社内のデータへの届き方

ここがいちばん大きな違いです。

**Copilot** は、Microsoft 365 の中のデータに最初から届きます。Outlook のメール、Teams の会議と会話、SharePoint や OneDrive のファイルです。その人が見られるものだけを読むので、AI のために権限を設計し直さなくて済みます。これは Copilot の大きな強みです。逆に、社内のファイルサーバーや基幹システムのデータには、そのままでは届きません。

**Claude Code** が届くのは、作業場所に選んだフォルダのファイルと、あとからつないだ先です。つなぎ方は2つあります。

- **コネクタ**：Claude のアカウントで Gmail・Google カレンダー・Microsoft 365 などをつなぐと、Claude Code からも使えます
- **MCP**：AI と業務のシステムをつなぐ共通の決まりです。業務システムに MCP の窓口があれば、Claude Code はそこからデータを読み書きできます

つまり、Copilot は「Microsoft 365 の中なら何もしなくても届く」、Claude Code は「フォルダの中は届く。それ以外は、つないだ分だけ届く」です。

MCP は Copilot Studio のエージェントからも使えます。業務システムに窓口を作っておけば、どちらの AI からも同じデータに届きます。

- [Copilot Studio と Copilot エージェントで、業務はどこまで自動化できるか](https://exbridge.jp/vibeblog/2026-12-27-copilot-studio-agent-doko-made-jidouka.html#ref=vibeblog-copilot-claude-code)

## 違い4：仕事の教え方

**Copilot** には、その都度プロンプト（頼む文）を書いて伝えます。決まった仕事をさせたいときは、Copilot Studio などでエージェントを作ります。

**Claude Code** には、文書を2種類置いて教えます。

- **CLAUDE.md**：会社やそのフォルダの決まりを書いておく文書です。作業を始めるたびに毎回読まれます
- **Skill**：仕事ごとの手順を書いた文書（SKILL.md）です。決まった場所のフォルダに置くと、Claude が説明文を見て、当てはまる仕事のときに自分で使います。名前を打って呼ぶこともできます

どちらも中身はふつうの文章です。プログラムではありません。「AI 社員を育てる」と言われているのは、この Skill を書いて、間違えたら直していくことです。当社の手順書の実物と、Skill の作り方は次の記事に書きました。

- [Claude Code の Skill の作り方｜AI社員を「育てる」とは、手順書を書いて直し続けること](https://exbridge.jp/vibeblog/2026-12-27-claude-code-skill-tsukurikata-ai-shain-tejunsho.html#ref=vibeblog-copilot-claude-code)

## 違い5：決まりの守らせ方と権限

**Copilot** は、Microsoft 365 の権限の中で動きます。その人が見られないファイルは読みません。管理者が気をつけるのは、もともとの共有が広すぎないかどうかです。Microsoft はこれを「過剰共有」と呼び、導入の手引きの最初の柱にしています。

**Claude Code** は、ファイルを書き換え、コマンドを動かせます。できることが広い分、間違えたときの影響も大きくなります。守りの仕組みは用意されています。

- 操作のたびに人に確認を求めるモード、読むだけのモードなどを選べる
- 設定ファイルに、許可する操作と禁止する操作を書ける（禁止が先に効く）
- 決まったタイミングでチェックのコマンドを自動で走らせる仕組み（フック）がある

ひとつ知っておいてほしいのは、CLAUDE.md や Skill に書いた決まりは「指示」で、強制ではないことです。公式ドキュメントにも、必ず止めたい動作はフックで止めるように、と書いてあります。「請求書は必ず上司に見せてから送る」と Skill に書いても、仕組みとして止まるわけではありません。

Copilot は、うまく使えなくても「効率が悪い」で済むことが多い道具です。Claude Code は、渡す前に、触ってよいフォルダと禁止する操作を決めておく必要があります。

## 違い6：料金の考え方

**Copilot** は、Microsoft 365 の契約に、利用者ごとのライセンスを足す形です。Copilot Studio で社外向けのエージェントを作る場合などは、使った分のクレジットが別にかかります。金額は Microsoft の公式ページで確かめてください。

**Claude Code** は、Claude の有料プランに入っている人が使えます。2026年12月27日に公式の料金ページで見た時点では、次のとおりでした。金額は変わることがあります。

- Pro：月払いで月20ドル
- Max：月100ドルから
- Team：スタンダード席が月払いで1席あたり月25ドル

どちらも「1人あたり月いくら」が基本ですが、比べるときは金額より、その人の仕事のどこが減るかを見たほうがよいと思います。会議とメールが多い人には Copilot、ファイルの集計や転記が多い人には Claude Code が効きます。

## 使い分け：3つの置き場所で考える

どちらを選ぶか、ではなく、仕事の置き場所で分けるのが分かりやすいと考えています。

| 仕事 | 向くもの |
|---|---|
| 会議・メール・Office の文書 | Copilot |
| ファイルをまたぐ定型作業 | Claude Code |
| 受発注・在庫・会計など基幹 | 業務システム＋MCP |

1行目は、人が Office を開いている時間の話です。ここは Copilot が得意で、すでに契約している会社はそのまま使えばよいと思います。

2行目は、毎月同じ手順でやっているファイルの作業です。手順を Skill に書けば、Claude Code に任せられます。Windows のパソコン1台でどこまでできるかは、次の記事に書きました。

- [Claude Code の業務効率化は Windows だけでどこまでできるか](https://exbridge.jp/vibeblog/2026-12-27-claude-code-gyomu-koritsuka-windows-doko-made.html#ref=vibeblog-copilot-claude-code)

3行目は、複数の人が同じデータを扱い、間違えると困る数字がある仕事です。ここは Copilot でも Claude Code でも、AI だけでは足りません。データを1か所に持つ業務システムと、AI が読み書きできる窓口（MCP）が要ります。

- [Claude Code の業務自動化は Skill だけでは任せきれない｜Excel とフォルダの次は、業務システムと MCP](https://exbridge.jp/vibeblog/2026-12-27-claude-code-skill-dake-dewa-gyomu-system-mcp.html#ref=vibeblog-copilot-claude-code)

## 当社の立場

当社（エクスブリッジ）は、工具と機械のネット通販 X-Direct を運営しています。受発注、見積、価格、メール、会計まで、作業を進めるのは Claude Code です。業務システムにはどれも MCP の窓口を付けてあり、Claude Code はそこからデータを読み、下書きを作ります。私がするのは、指示と確認と「送って」と言うことです。

このやり方では、人が Word や Excel を開く場面がほとんどありません。そのため当社は、Copilot の強みを受け取る場面が少ない会社です。Copilot が劣っているからではなく、仕事の形が違うからです。

当社は小さな会社で、このやり方がどの会社にも当てはまるとは考えていません。社員の多い会社では、Teams の会議も Outlook のメールも毎日あります。そこでは Copilot が働きます。そのうえで、時間を取られている定型作業を1つ選んで Claude Code に任せ、基幹のデータは業務システムに寄せていく、という順番になると思います。

Copilot の強みがどこにあり、業務を自動化するとそれがどう変わるかは、次の記事と本に書きました。

- [Copilot は必要か｜優位性は「もう会社に入っている」こと](https://exbridge.jp/vibeblog/2026-12-22-copilot-hitsuyou-ka-yuuisei-gyomu-jidouka.html#ref=vibeblog-copilot-claude-code)
- [Copilot が使えないと感じたら｜契約しただけでは業務効率化にならない理由](https://exbridge.jp/vibeblog/2026-12-07-copilot-tsukaenai-gyomu-koritsuka-tsugi.html#ref=vibeblog-copilot-claude-code)
- [Copilot 研修で社員に何を教えるか](https://exbridge.jp/vibeblog/2026-12-27-copilot-kenshu-shain-ni-oshieru-koto.html#ref=vibeblog-copilot-claude-code)
- [電子書籍『Copilot を入れる前に読む本』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/copilot-mae#ref=vibeblog-copilot-claude-code)

## まとめ

- この記事の Copilot は Microsoft 365 Copilot。GitHub Copilot ではない
- Copilot は Office の画面の中で人を手伝う。Claude Code はフォルダを相手に、ファイルをまたいだ作業を進める
- Copilot は Microsoft 365 の中のデータに最初から届く。Claude Code はフォルダの中と、コネクタや MCP でつないだ先に届く
- Claude Code には CLAUDE.md と Skill で仕事を教える。ただし書いた決まりは指示で、強制ではない
- Claude Code はファイルを書き換えられるので、渡す前に触ってよい範囲と禁止する操作を決める
- 会議・メール・文書は Copilot、ファイルをまたぐ定型作業は Claude Code、基幹のデータは業務システムと MCP

## この記事の出典

- Claude Code Docs「Set up Claude Code」「Desktop quickstart」「VS Code」「Skills」「Memory」「MCP」「Permissions」「Hooks」（2026年12月27日に閲覧）
- Claude サポート「Get started with Cowork」「Using Skills in Claude」（2026年12月27日に閲覧）
- Claude の料金のページ（2026年12月27日に閲覧）
- Microsoft Learn「Microsoft Copilot overview」「Secure and govern Microsoft Copilot: Foundational deployment guidance」「Extend your agent with Model Context Protocol」（2026年）
- Microsoft Copilot Blog「Microsoft Ignite 2025: Copilot and agents built to power the Frontier Firm」（2025年）、「Copilot Cowork is now generally available」（2026年）
- GOV.UK「Microsoft 365 Copilot Experiment: Cross-Government Findings Report」（2025年）
- 中野区議会 総務委員会資料「Microsoft 365 利用者アンケート及び Microsoft 365 Copilot 効果再検証の結果について」（2025年）

## よくある質問

### Copilot と Claude Code は、どちらか一方でよいですか？

仕事によります。人が Teams や Outlook や Word を開いて作業する時間を速くしたいなら Copilot、毎月同じ手順でやっているファイルの集計や転記を任せたいなら Claude Code です。働く場所が違うので、両方を使う会社もあると思います。

### Claude Code はプログラマーでないと使えませんか？

もともとはプログラムを書くための道具ですが、頼み方は日本語の文章です。Windows にはターミナルのほか、デスクトップアプリの「Code」タブからも使えます。ただし、ファイルを書き換えられる道具なので、最初は触ってよいフォルダを決め、操作のたびに確認を求める設定で始めることをおすすめします。当社は Windows の実機では試していないので、入れ方は公式ドキュメントで確かめてください。

### Claude Code は、社内の SharePoint や Teams のデータを読めますか？

何もしない状態では読みません。Claude Code が届くのは、作業場所に選んだフォルダのファイルです。Microsoft 365 などは、Claude のアカウントでコネクタをつなぐと使えるようになります。Microsoft 365 の中のデータを、権限を引き継いだまま最初から扱えるのは Copilot の強みです。

### 基幹システムのデータは、どちらの AI に任せればよいですか？

どちらの AI でも、基幹システムに AI の窓口（MCP）が無ければ届きません。先に要るのは、データを1か所に持つ業務システムと、その窓口です。窓口があれば、Claude Code からも Copilot Studio のエージェントからも同じデータを扱えます。
