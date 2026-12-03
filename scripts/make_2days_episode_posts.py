#!/usr/bin/env python3
"""「2日(8時間)でエンジニアと一緒につくる AI業務システム」の各回の紹介記事（vibeblog）を作る（2026-12-03 ユーザー指示）。

材料は kappstore/public/kapp_2days_episodes.php（ページと同じ回の定義）を JSON にしたもの。
困りごと・持ち帰るもの・進め方・FAQ・画面はページと同じ中身を使い、回ごとの書き出しと「AI から使える」の段はここで書く。
記事に価格は書かない（feedback_no_prices_in_blog）。料金はページへ。画面は blog/assets/2026-12-03-ai-2days-<回>/ に写す。
  /usr/bin/python3 scripts/make_2days_episode_posts.py <episodes.json>
"""
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAPP = '/home/kojima/work/kappstore/public/'
SERIES = 'https://kappstore.exbridge.jp/ai-2days'
SERIES_PV = ('https://kurage.exbridge.jp/pv/ai-2days-pv-40s.mp4', 'https://kurage.exbridge.jp/pv/ai-2days-pv-poster.jpg')
DATE = '2026-12-03'

# 回ごとに書く部分。題名の先頭は実測した検索語（kappstore のページと同じ）
POSTS = {
    'bi': dict(
        slug='bi-tool-2days-kurage-bi-base', kw='BIツール', tags=['BIツール', '売上分析', 'AI データ分析', '中小企業', 'MCP', 'Kurage BI Base'],
        title='BIツールを2日で作る｜売上の数字にAIが答える分析の画面を、Kurage BI Base とエンジニアが一緒に',
        hatena='売上の集計を待たずに、AIに聞けば数字が出る分析の画面を2日でつくる',
        label='売上の数字にAIが答える',
        intro='経営者が毎朝知りたいのは、先月の売上や得意先ごとの数字です。ところが多くの会社では、月末に担当者が Excel で集計表を作るまで、その数字が出てきません。第1弾は、売上・受注のデータに AI が答える分析の画面（BIツール）を、御社のデータで2日でつくる回です。',
        ai='この回でいちばん大事にしているのは、AI に数え方を任せきらないことです。「売上」「粗利」の数え方を「数字の定義集」に決めて残し、AI は集計の前に必ずそれを読みます。だから、聞くたびに数字が変わりません。AI はデータを読むだけの権限でつながり、電話番号のような見せない列は AI からも見えません。AI が作った集計は確認待ちになり、人が中身を確かめたものだけがダッシュボードに並びます。'),
    'weborder': dict(
        slug='juhacchu-system-2days-kurage-web-order', kw='受発注システム', tags=['受発注システム', '受注管理システム', 'FAX 受注', 'WEB受注', 'MCP', 'Kurage Web Order'],
        title='受発注システムを2日で作る｜FAX・電話の注文をWEB受注にする Kurage Web Order、AIから受注を探して進める',
        hatena='FAXの注文を打ち直す毎日を、取引先が自分で入れるWEB注文に2日で置き換える',
        label='FAX・電話の注文をWEB受注に',
        intro='FAX で届いた注文を読み直し、電話の注文を書き取り、販売管理に打ち込む。愛知の製造業や卸では、まだ毎日の仕事として残っている会社が多いと思います。第2弾は、取引先が自分で品番と数量を入れる WEB 注文の受発注システムを、御社の取引先と商品で2日でつくる回です。',
        ai='この回に合わせて、土台の Kurage Web Order に AI の窓口（MCP）を足しました。Claude などの AI に「今日の注文受付を見せて」「この注文を受注済にして、出荷は明日ヤマト運輸で」と頼めます。AI ができるのは、受注を探す・見る・状態を進める・送り状番号を入れることだけで、注文を消したり金額を変えたりはできません。AI のしたことは、管理画面の「AIの操作記録」にすべて残ります。'),
    'ocr': dict(
        slug='ai-ocr-2days-kurage-ocr-work', kw='AI-OCR', tags=['AI-OCR', '手書き OCR', 'FAX OCR', '注文書 OCR', 'MCP', 'Kurage OCR Work'],
        title='AI-OCRを2日で作る｜手書きFAX・注文書をAIが読んで受注登録する Kurage OCR Work、書類は社外に出さない',
        hatena='手書きのFAXを打ち直す手間を、AIが読んで人が確かめる形に2日で変える',
        label='手書きFAXをAIが読んで受注に',
        intro='受発注システムを入れても、WEB に移れない取引先の FAX は残ります。手書きの数字や品番を見ながらの打ち込みは、忙しい日ほど溜まり、間違いも増えます。第3弾は、手書きの FAX や注文書を AI が読んで項目に取り出し、人が確かめて受注に登録する AI-OCR を、御社の本物の書類で2日でつくる回です。',
        ai='AI-OCR は、読み方の選び方で結果が大きく変わります。見本の手書き FAX では、文字の読み取りだけだと正解との一致が33%、生成AIに画像を直接見せると93〜97%でした。2日のうち1日目は、御社の本物の書類を何通りかの読み方で読み比べることに使います。読み取った結果は、登録の前に必ず人が確かめて直します。Claude などの AI からも、書類を読む・受注を登録する・受注の一覧を見ることができます。'),
    'orderdesk': dict(
        slug='mitsumori-kanri-system-2days-kurage-order-desk', kw='見積管理システム', tags=['見積管理システム', '案件管理システム', '受注管理', 'MCP', 'Kurage Order Desk'],
        title='見積管理システムを2日で作る｜見積から出荷まで「いま誰待ちか」が分かる Kurage Order Desk、AIがメールから記録',
        hatena='見積のメールが誰の返事待ちか分からない問題を、案件ごとの「誰待ち」で2日で解く',
        label='見積から出荷まで、いま誰待ちか',
        intro='見積依頼のメールが十件を超えると、どれが当社の番で、どれがお客様や仕入先の返事待ちなのか、受信箱を読み返さないと分からなくなります。第4弾は、見積依頼から出荷までを案件ごとに「いま誰待ちか」と「何日止まっているか」で並べる見積管理システムを、御社の段階の分け方で2日でつくる回です。',
        ai='土台の Kurage Order Desk は、当社の通販サイト X-Direct の見積・注文で毎日使っているものです。届いたメールを Claude が読んで、進行中の案件を探し、無ければ作り、記録を足して段階を進めています。AI から案件を消すことはできず、AI のしたことは案件の記録と「AIの操作記録」にすべて残ります。AI が入れる金額は、メールや注文に書かれた数字だけにするよう指示しています。'),
    'aimom': dict(
        slug='ai-gijiroku-2days-kurage-ai-mom', kw='AI議事録', tags=['AI議事録', '議事録 文字起こし', '議事録 作成 AI', 'オンプレミス', 'MCP', 'Kurage AI MOM'],
        title='AI議事録を2日で作る｜会議の録音を社外に出さずに文字起こしと議事録の下書きまで、Kurage AI MOM',
        hatena='録音を外に出せない会社のための、社内で完結するAI議事録を2日でつくる',
        label='録音を社外に出さないAI議事録',
        intro='会議のあと、録音を聞き直して議事録を書くのに、会議と同じくらい時間がかかる。クラウドの AI 議事録は便利でも、取引先の名前や人事の話が入った録音を外に出せない会社もあります。第5弾は、録音を御社のマシンの中で文字起こしし、AI が議事録の下書きを作る AI 議事録を、2日でつくる回です。',
        ai='AI が作るのは下書きまでです。概要・決定事項・ToDo・課題・次回を AI が書き出し、人が文字起こしの全文と見比べて直し、「承認して確定」を押したものだけが確定議事録になります。確定した議事録は、Claude などの AI からの調べもの先になり、「先月の定例で決まったことは？」に御社の議事録を根拠に答えます。未承認の下書きは AI に出しません。'),
    'chatbot': dict(
        slug='ai-chatbot-2days-kurage-light-chatbot', kw='AIチャットボット', tags=['AIチャットボット', 'チャットボット 導入', '社内 FAQ', '社内 チャットボット', 'MCP', 'Kurage Light ChatBot'],
        title='AIチャットボットを2日で作る｜社内FAQ・お客様のよくある質問に御社の資料から答える Kurage Light ChatBot',
        hatena='同じ質問に何度も答える手間を、資料から答えるチャットボットと「資料を育てるAI」で減らす',
        label='御社の資料から答えるチャットボット',
        intro='「有給の申請はどうする？」「この商品は返品できる？」。同じ質問に、担当者が何度も答えている会社は多いと思います。第6弾は、御社の規程・手順書・FAQ を資料として置き、その内容に基づいて答える AI チャットボットを、2日でつくる回です。社内向けにも、お客様向けにも使えます。',
        ai='チャットボットは、入れたあとに答えが育たないのが一番の問題です。この回に合わせて、土台の Kurage Light ChatBot に AI の窓口（MCP）を足しました。Claude などの AI が、利用者の質問の記録から答えられていない質問を探し、資料に足す下書きを作ります。下書きは、人が確かめて資料に移すまで答えには使われず、AI が資料を直接書き換えることはできません。'),
    'kintai': dict(
        slug='kintai-kanri-system-2days-kurage-kintai', kw='勤怠管理システム', tags=['勤怠管理システム', '顔認証 タイムカード', '勤怠管理', '給与ソフト CSV', 'MCP', 'Kurage Kintai'],
        title='勤怠管理システムを2日で作る｜顔認証のタイムカードと給与ソフト向けCSV、AIが打刻漏れを洗い出す Kurage Kintai',
        hatena='紙のタイムカードの月末集計を、顔認証の打刻と給与ソフト向けCSVに2日で置き換える',
        label='タブレットを顔認証のタイムカードに',
        intro='紙のタイムカードを月末に1枚ずつ集計し、打刻漏れを本人に聞き直して、給与ソフトに打ち直す。人数が増えるほど、勤怠のクラウドの月額も重くなります。第7弾は、入口のタブレットで顔認証の打刻、丸めない台帳、月の集計、給与ソフト向けの CSV までの勤怠管理システムを、御社の就業ルールで2日でつくる回です。',
        ai='この回に合わせて、土台の Kurage Kintai に AI の窓口（MCP）を足しました。ただし、AI は読むだけです。勤怠の台帳は法律で残す帳簿で、これまでも直すのは管理者だけ、直したことはすべて監査ログに残す作りでした。AI は月の集計と、打刻漏れ・長い残業・遅刻を読み、給与の締めの前に洗い出します。打刻を直すことはできず、顔の特徴データは AI に渡しません。'),
    'crm': dict(
        slug='kokyaku-kanri-system-2days-kurage-crm-agent', kw='顧客管理システム', tags=['顧客管理システム', 'CRM', '営業日報', '商談管理', 'MCP', 'Kurage CRM Agent'],
        title='顧客管理システムを2日で作る｜営業日報を書くだけでAIが顧客・商談を起票するCRM、Kurage CRM Agent',
        hatena='CRMを入れても営業が入力しない問題を、日報からAIが起票して人が承認する形で解く',
        label='日報を書くだけのCRM',
        intro='CRM を入れたのに、営業が入力しない。日報は書くのに、顧客や商談の記録には残らない。第8弾は、営業が普段どおり日報を書くだけで、AI が会社・商談・活動の下書きを作り、人が承認すると台帳に入る顧客管理システムを、御社の商談の段階で2日でつくる回です。',
        ai='土台の Kurage CRM Agent は、もともと「AI は下書きまで、台帳に書けるのは人の承認だけ」という作りです。この回に合わせて AI の窓口（MCP）も足しました。Claude などの AI から、期日を過ぎた商談や最後の活動を調べたり、日報を出したりできます。日報はいつもの流れで下書きになり、AI は下書きの承認も台帳の書き換えもできません。'),
}

def esc_yaml(s):
    return s.replace('"', '\\"')

def no_price(s):
    # 価格を書かない（ページの文から料金の言い回しを落とす）
    s = re.sub(r'1日4時間×2日・税別10万円で、?', '1日4時間×2日で、', s)
    return s

def main():
    E = json.load(open(sys.argv[1], encoding='utf-8'))
    out = []
    for k, x in E.items():
        if k not in POSTS:
            continue
        p = POSTS[k]
        slug = f"{DATE}-{p['slug']}"
        adir = os.path.join(ROOT, 'blog', 'assets', f'{DATE}-ai-2days-{k}')
        os.makedirs(adir, exist_ok=True)
        shots = []
        for src, cap, desc in x['shots']:
            name = os.path.basename(src)
            shutil.copy(os.path.join(KAPP, src), os.path.join(adir, name))
            shots.append((f'assets/{DATE}-ai-2days-{k}/{name}', cap, desc))
        ref = f'#ref=vibeblog-2days-{k}'
        lp = f"{SERIES}-{k}{ref}"
        if x.get('video'):
            v = x['video']
            vstyle = 'display:block;width:100%;max-width:360px;margin:0 auto;height:auto' if v.get('portrait') else 'display:block;width:100%;height:auto'
            video = (f'<div style="width:100%;max-width:960px;margin:16px auto;border-radius:10px;overflow:hidden;background:#f6f5f0">\n'
                     f'  <video src="{v["src"]}" poster="{v["poster"]}" controls playsinline preload="metadata" style="{vstyle}"></video>\n</div>\n\n'
                     f'土台にする {x["product"]} の紹介動画です。シリーズ全体の紹介は[こちらの動画]({SERIES}{ref})でも見られます。')
        else:
            video = (f'<div style="width:100%;max-width:960px;margin:16px auto;border-radius:10px;overflow:hidden;background:#f6f5f0">\n'
                     f'  <video src="{SERIES_PV[0]}" poster="{SERIES_PV[1]}" controls playsinline preload="metadata" style="display:block;width:100%;height:auto"></video>\n</div>\n\n'
                     f'シリーズ「2日(8時間)でエンジニアと一緒につくる AI業務システム」の紹介動画です。')
        L = []
        L.append('---')
        L.append(f'title: "{esc_yaml(p["title"])}"')
        L.append(f'title_aixsns: "{esc_yaml(no_price(x["lead"]))}シリーズ第{x["no"]}弾の紹介です"')
        L.append(f'title_hatena: "{esc_yaml(p["hatena"])}"')
        L.append(f'title_blogger: "{esc_yaml(" ".join(p["tags"]) + " 2日 エンジニア バイブコーディング 愛知 名古屋")}"')
        L.append('tags: [' + ', '.join(p['tags']) + ', 2日でつくるAI業務システム]')
        L.append(f'description: "{esc_yaml(no_price(x["desc"]))}"')
        L.append(f'seo_title: "{esc_yaml(p["title"].split("｜")[0] + "｜" + x["product"])}"')
        L.append(f'head_keyword: "{p["kw"]}"')
        L.append(f'og_stat: "{p["kw"]}"')
        L.append(f'og_stat_label: "{p["label"]}"')
        L.append('og_stat_note: "株式会社エクスブリッジ（名古屋）"')
        L.append(f'date: {DATE}')
        L.append('layout: default')
        L.append(f'permalink: /blog/{slug}.html')
        L.append('---')
        L.append('')
        L.append('名古屋でシステム開発をしている小嶋です。')
        L.append('')
        L.append(p['intro'])
        L.append('')
        L.append(f'- [{x["short"]}を2日でつくる（第{x["no"]}弾のページ）]({lp})')
        L.append(f'- [2日(8時間)でエンジニアと一緒につくる AI業務システム（シリーズの一覧）]({SERIES}{ref})')
        L.append('')
        L.append(video)
        L.append('')
        L.append('## こんなことで困っていませんか')
        L.append('')
        for h, d in x['pains']:
            L.append(f'**{h}。** {d}')
            L.append('')
        L.append('## 2日で持ち帰るもの')
        L.append('')
        L.append(f'土台にするのは、当社の [{x["product"]}](https://kappstore.exbridge.jp/app.php?id={x["app"]}{ref}) です。すでに動いている製品なので、2日間はゼロから作ることには使わず、御社のデータと業務に合わせることに使います。')
        L.append('')
        for i, (h, d) in enumerate(x['gets']):
            L.append(f'{i + 1}. **{h}**：{d}')
        L.append('')
        L.append(f'## {x["product"]} の画面')
        L.append('')
        if x.get('shots_note'):
            L.append(x['shots_note'])
            L.append('')
        for src, cap, desc in shots:
            L.append(f'![{x["product"]}の{cap}。{desc}]({src})')
            L.append('')
            L.append(f'**{cap}**：{desc}')
            L.append('')
        L.append('## AI から使えるところまで作る')
        L.append('')
        L.append(p['ai'])
        L.append('')
        L.append('## 2日間の進め方')
        L.append('')
        L.append('仕様書を先に固めるのではなく、バイブコーディングで開発します。エンジニアが AI に指示を出し、AI に作らせた画面を御社のデータで動かして、「ここはこうしたい」をその場で直していきます。持ち帰って作らないので、どう作ったかが全部見えます。')
        L.append('')
        for t, h, d in x['days']:
            L.append(f'### {t}　{h}')
            L.append('')
            L.append(d)
            L.append('')
        L.append('## 用意していただくもの')
        L.append('')
        L.append(f'- **データ**：{x["need_data"]}')
        L.append(f'- **置き場所**：{x.get("need_place", "ホームページのレンタルサーバー（PHP 8.3）、いまお使いのサーバー、新しく用意する Linux のマシンのどれか。")}')
        L.append('- **AI のアカウント**：Claude など、MCP に対応した AI の有料プラン。御社のアカウントでつなぐので、使い方が社内に残ります。')
        L.append('')
        L.append(f'対象は愛知県内の会社さまです（名古屋市外は Zoom を中心に対応）。料金と、2日で持ち帰るものの細かい中身は、[第{x["no"]}弾のページ]({lp})に書いています。')
        L.append('')
        L.append('## よくある質問')
        L.append('')
        for q, a in x['faq']:
            L.append(f'### {q}')
            L.append('')
            L.append(a)
            L.append('')
        L.append('### バイブコーディングで開発するとは、どういうことですか？')
        L.append('')
        L.append('AI に指示を出してプログラムを書かせ、動く画面を見ながらその場で直していく開発のしかたです。エンジニアが御社と一緒に画面を見ながら AI に指示を出すので、仕様書を先に固めなくても、御社の業務に合った形にその場で近づけられます。')
        L.append('')
        L.append('シリーズを始めた理由は「[AIで業務効率化する業務システムを、エンジニアと2日(8時間)でつくる](2026-12-03-ai-gyomu-system-2days.html)」に書きました。')
        body = '\n'.join(L) + '\n'
        if re.search(r'\d[\d,]*\s*(万)?円', body):
            sys.exit(f'{k}: 記事に価格らしい文字があります（書かない決まり）: ' + ', '.join(re.findall(r'.{0,20}\d[\d,]*\s*万?円.{0,10}', body)))
        path = os.path.join(ROOT, 'blog', f'{slug}.md')
        open(path, 'w', encoding='utf-8').write(body)
        out.append((k, slug, len(body)))
    for k, s, n in out:
        print(f'{k}: blog/{s}.md（{n}字）')


if __name__ == '__main__':
    main()
