---
title: "Claude Code hooks の設定と実例｜Stop フックで AI の返事を機械に確かめさせ、決まりを忘れても止まるようにした記録"
emoji: "🪝"
type: "tech"
topics: ["claudecode", "hooks", "python", "ai", "mcp"]
description: "Claude Code の hooks（フック）を、当社が実際に設定して使っている1本を例に書いた記録です。返事が終わるたびに動く Stop フックの設定、呼ばれる Python のスクリプト、止めた回数の記録、使ってみて分かった判定の限界を載せました。同じ考え方で製品の側に入れた、AI駆動メール「Kurage AI Mail」の確認の合言葉にもつなげています。"
seo_title: "Claude Code hooks の設定と実例｜Stop フック"
head_keyword: "Claude Code hooks"
og_stat: "Claude Code hooks"
og_stat_label: "Stop フックで決まりを守らせる"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "AI が決まりを忘れても機械が止める。Claude Code の Stop フックを1本入れて、返事を確かめさせている話"
title_blogger: "Claude Code のフックは54行の Python で足りた。settings.json の書き方と、止めた15回の記録"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「claude code hooks」と「claude code hook」は Google の検索数でそれぞれ月1,600回、「claude code 通知」が390回、「pretooluse」が90回、「claude code フック」と「claude code hooks 使い方」が50回ずつ、「claude code stop hook」が30回あります。Claude Code に決まったことを毎回やらせたい人、やってはいけないことを止めたい人が調べている言葉です。

当社で設定している hooks を調べ直したところ、自分たちで書いたものは1本だけでした。返事が終わるたびに動く Stop フックで、AI の最後の返事が日本語かどうかを機械で確かめ、英語なら止めて書き直させます。この記事には、その1本の設定とスクリプト、動いた記録、使って分かった限界を書きます。通知のフックなど、当社が設定していないものの使い方は書きません。

後半では、同じ考え方を製品の側に入れた例として、AI駆動メール **Kurage AI Mail** の「確認の合言葉」につなげます。

- [Kurage AI Mail のデモ（架空の会社の受信箱で、ボードを動かせます）](https://proto.exbridge.jp/kaimail/#ref=vibeblog-claude-code-hooks)
- [Kurage AI Mail の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=aab2d76b795ae2f3#ref=vibeblog-claude-code-hooks)

## 使った部品

| 役目 | 部品 |
|---|---|
| フックを登録する | `~/.claude/settings.json` の `hooks`（Stop に1件） |
| 返事を確かめる | `~/.claude/hooks/ja_reply_check.py`（Python の標準ライブラリだけ・54行） |
| 止めて書き直させる | 標準出力に返す JSON の `decision` と `reason` |
| 動いた記録 | Claude Code が残す会話の記録（JSONL） |

## なぜフックにしたか

当社の Claude Code には「返事は必ず日本語で書く」という決まりがあり、AI が毎回読むメモにも書いてあります。それでも、ツールを何十回も使う長い作業のあとの報告が、英語になることがありました。会話の前半が英語のコマンドや出力で埋まると、最後の報告までそちらに引っ張られるようです。

メモに書いた決まりは、AI への頼みごとです。AI が読んで守ろうとしても、守れたかどうかを誰も確かめていません。フックは Claude Code の本体が動かすコマンドなので、AI が決まりを忘れていても、決まった場面で必ず走ります。そこで2026年11月21日に、返事を確かめるフックを1本入れました。

Claude Code に付いている設定の説明にも、「何かが起きたら自動でこうする」という動きはメモでは起こせず、settings.json のフックが要る、と書いてあります。

## settings.json の書き方

当社の `~/.claude/settings.json` から、フックの部分だけを抜き出します。権限やプラグインなど、ほかの項目は省いています。

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "/usr/bin/python3 ~/.claude/hooks/ja_reply_check.py",
            "timeout": 10,
            "statusMessage": "返事が日本語かを確かめています"
          }
        ]
      }
    ]
  }
}
```

`hooks` の下に、いつ動かすか（イベントの名前）を書き、その中に動かすコマンドを並べます。`Stop` は、Claude が返事を終えて止まるときのイベントです。`timeout` は秒で、`statusMessage` は走っている間に画面に出る一言です。

ツールにかかわるイベント（`PreToolUse` や `PostToolUse`）では、`hooks` の並びに `matcher` を書いて、どのツールのときに動かすかを絞れます。`Stop` には絞るものが無いので、書いていません。

置き場所は3つあります。`~/.claude/settings.json` は自分の全部のプロジェクトに効き、プロジェクトの `.claude/settings.json` はチームで共有するもの、`.claude/settings.local.json` は自分だけの上書きです。返事の言葉はどのプロジェクトでも同じなので、当社は1つ目に置きました。

イベントは、設定の説明に付いているスキーマに35種類が載っています。よく使われそうなものだけ並べます。

| イベント | 動く場面 |
|---|---|
| `PreToolUse` | ツールを使う前（止められる） |
| `PostToolUse` | ツールが成功したあと |
| `UserPromptSubmit` | 利用者が指示を送ったとき |
| `SessionStart` | 会話が始まるとき |
| `Notification` | 通知が出るとき |
| `Stop` | Claude が返事を終えて止まるとき |

`type` には `command` のほかに `prompt`、`agent`、`http`、`mcp_tool` があります。当社が使っているのは `command` だけです。

## フックのスクリプト

フックのコマンドには、標準入力から JSON が渡されます。スクリプトの入口はこうなっています。

```python
def main():
    try:
        d = json.load(sys.stdin)
    except Exception:
        return
    if d.get("stop_hook_active"):
        return   # 書き直しの返事でもう一度止めて、無限に回らないように
    t = d.get("last_assistant_message") or last_assistant_text(d.get("transcript_path") or "")
    if t and is_english(t):
        print(json.dumps({"decision": "block", "reason":
            "直前の返事が英語です。ユーザーへの返事は必ず日本語です。"
            "同じ内容を、見出し・箇条書きも含めて全部日本語で書き直して、もう一度返事をしてください。"
            "コード・コマンド・ファイル名・URL はそのままでよい。"}, ensure_ascii=False))
```

最後の返事の本文を取り出し、英語と判定したら、`decision` を `block` にした JSON を標準出力に書きます。`reason` に書いた文は、そのまま Claude に戻ります。Claude は止まらずに、その文を読んでもう一度返事を書きます。問題が無いときは、何も出さずに終わります。

`reason` には、何が悪かったかに加えて、どう直すかまで書きました。「見出し・箇条書きも含めて」は、本文だけ日本語にして見出しを英語のまま残す直し方を防ぐためです。

英語かどうかの判定は、文字を数えるだけです。

```python
def is_english(t):
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"`[^`]*`", " ", t)
    t = re.sub(r"https?://\S+|\S+@\S+|[\w./~-]*/[\w./~-]+", " ", t)
    jp = len(re.findall(r"[぀-ヿ㐀-鿿]", t))
    en = len(re.findall(r"[A-Za-z]", t))
    return en >= 40 and jp < 0.2 * (jp + en)
```

先に、コードブロック、インラインのコード、URL、メールアドレス、パスを取り除きます。技術の報告にはコマンドやファイル名が多いためです。残った本文で、英字が40字以上あり、日本語の文字（ひらがな・カタカナ・漢字）が全体の2割に満たなければ、英語の返事とみなします。40字の下限は、「OK」のような短い返事を止めないために入れました。

返事の本文は、渡された JSON の `last_assistant_message` から取ります。入っていなければ、`transcript_path` が指す会話の記録を読んで、最後の返事を探します。当社でいちばん長い会話の記録は1GBを超えているので、ファイル全体を読まずに、末尾の5MBだけを読むようにしてあります。

## 無限に回らないようにする

Stop フックで返事を止めると、Claude は書き直し、書き直しが終わるとまた Stop フックが動きます。そこでも止めると、同じことが続きます。

これを防いでいるのが、入口の `stop_hook_active` を見る2行です。スクリプトは、渡された JSON のこの値が真のときは何も確かめずに通します。書き直しがまた英語だったとしても、2回目は止めません。同じ返事で何度も止めて会話が進まなくなるより、1回だけ確かめて通すほうを選びました。

スクリプトが壊れたときの動きも、同じ考えで決めています。標準入力が JSON として読めないとき、会話の記録が開けないときは、何も出さずに正常終了します。フックの不具合で返事が全部止まるのは、英語の返事が1つ通るより困るからです。

## 動いた記録

Claude Code は、会話の記録にフックの結果も残します。この1本を入れてからの記録を数えました。

- フックが走った記録は、いちばん長い会話の中に1,565件ありました。
- そのうち、英語と判定して止めたのは15回です。11月22日に1回、27日に3回、29日に1回、12月1日に3回、3日に2回、4日に1回、6日に4回でした。
- 止めたときは、「Stop hook feedback:」に続けて `reason` の文が、Claude への入力として記録に残っていました。

スクリプトに見本の入力を直接渡す確認もしました。日本語の返事を渡したときは、0.02秒ほどで何も出さずに終わります。

## 使って分かった限界

1つ目は、英字の製品名や設定の名前が続く日本語の文です。「Claude Code の settings に Stop hook を command type で登録し timeout statusMessage も設定済みです」という1文を渡すと、英語と判定されました。日本語の文字が全体の2割に届かないためです。普通の長さの報告では日本語の割合が上がるので起きにくいのですが、英字の用語を並べた短い返事では、止めなくてよいものを止めることがあります。上の15回のうち何回がこれに当たるかは、数えていません。

2つ目は、見ているのが最後の返事だけという点です。作業の途中に出す一言は、このフックを通りません。途中の一言まで日本語にするのは、いまもメモに書いた決まりに任せています。

文字を数える方法は粗いのですが、判定が速く、同じ入力にはいつも同じ結果が返ります。

## プラグインが持ち込むフック

フックは、入れたプラグインが持ってくることもあります。当社の環境では、有効にしているプラグインの1つが、自分の `hooks/hooks.json` に `SessionStart`、`PostToolUse`、`UserPromptSubmit` などのフックを登録していました。自分の settings.json に1本しか書いていなくても、実際に走るフックはそれより多いことがあります。設定の説明によると、`disableAllHooks` を設定すれば、プラグインの分も含めて全部を止められます。

## 確かめたこと

- `~/.claude/settings.json` の `hooks` に Stop が1件あり、プロジェクト側の設定ファイルにはフックの登録が無い。
- 11月21日に取った settings.json の控えには `hooks` が無く、スクリプトのファイルの日付も同じ11月21日である。
- スクリプトに英語の返事を渡すと `decision` が `block` の JSON が出る。日本語の返事、コードブロックの多い日本語の返事、40字に満たない英語の返事、JSON でない入力では、何も出ずに正常終了する。
- 英語の返事でも、`stop_hook_active` を真にして渡すと、何も出ない。
- 会話の記録に、フックが走った記録が1,565件、止めた記録が15件あり、止めたあとに `reason` の文が Claude への入力として残っている。
- 設定の形、イベントの種類、`type` の種類、返す JSON の項目は、Claude Code に付いている設定の説明とスキーマで読んだ。

## 確かめていないこと

- 止めた15回のあと、書き直した返事が全部日本語になっていたかを、1件ずつ読んで確かめてはいません。
- 止めた15回のうち、日本語なのに英語と判定したものが何回あったかは数えていません。
- フックを入れる前とあとで、英語の返事がどれだけ減ったかの比較はしていません。
- スクリプトは `last_assistant_message` が無いときに会話の記録を読みますが、実際の動きでどちらの経路が使われているかは確かめていません。
- 終了コードの扱いは、スキーマの説明で読んだだけです。0でも2でもない終了は失敗として報告されて処理は進み、2は止める扱いになる、とあります。当社のスクリプトは常に0で終わり、JSON で止めているので、終了コードで止める形は試していません。
- 当社が使っているのは Stop の `command` 型だけです。`PreToolUse` でツールを止める形、`Notification` での通知、`prompt`・`agent`・`http`・`mcp_tool` の各型は、設定の説明で読んだだけで、動かしていません。

## 同じ考えを製品の側に入れた例：Kurage AI Mail の合言葉

フックは、Claude Code を使う側の設定です。当社のマシンでは効きますが、製品を入れた会社のマシンに、同じフックが入っている保証はありません。そこで製品では、止める仕組みを製品のコードの側に入れています。

Kurage AI Mail は、メールで来た仕事を AI が手順どおりに進める AI駆動メールです。「送る前に下書きの全文を人に見せる」という決まりを、同梱している Claude Code の skill（SKILL.md）に書いています。ただ、SKILL.md もメモと同じで、AI への頼みごとです。

そこで、下書きを作るたびに、宛先・件名・本文・添付から SHA-256 で「確認の合言葉」を作って返すようにしました。送るときは、同じ内容に合言葉を付けて呼び直します。

```python
def send(msg, acc, confirm):
    """送って、送信済みフォルダに控えを入れる。confirm が下書きの合言葉と違えば送らない"""
    if confirm != confirm_token(msg):
        raise ValueError("確認の合言葉が、いまの下書きと合いません。下書きを出し直して、人に見せてから送ってください")
```

AI が下書きを出さずにいきなり送ろうとしても、見せたあとで本文を変えても、合言葉が合わずに送られません。フックと同じで、AI が決まりを忘れていても機械が止めます。違うのは置き場所です。フックは Claude Code の設定にあり、合言葉は製品のコードにあるので、どの AI からつないでも残ります。Kurage AI Mail 自体には、フックは同梱していません。

Kurage AI Mail は Roundcube のプラグインとして動き、受信箱の横に「要対応・相手待ち・完了」のボードを出します。自社のサーバーに置いて使う形で、Kurage App Store に出しています。

- [Kurage AI Mail のデモ（架空の会社の受信箱で、ボードを動かせます）](https://proto.exbridge.jp/kaimail/#ref=vibeblog-claude-code-hooks)
- [Kurage AI Mail の販売ページ（Kurage App Store）](https://kappstore.exbridge.jp/app.php?id=aab2d76b795ae2f3#ref=vibeblog-claude-code-hooks)
- [AI駆動メールの考え方をまとめた記事](https://exbridge.jp/vibeblog/2026-12-08-ai-kudo-mail-kurage-ai-mail.html#ref=vibeblog-claude-code-hooks)

自社の業務システムに AI をつなぐときに、どの決まりをフックに、どの決まりをシステムの側に入れるかを決めたい場合（受発注、問い合わせ対応、見積、在庫など）は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=claude%20code%20hooks&ref=vibeblog-claude-code-hooks#form)からどうぞ。
