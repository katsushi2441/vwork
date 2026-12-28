---
title: "OR-Tools（CP-SAT）で工程管理・生産スケジューラを作る｜段取り替え・代わりの機械・人と金型・交替勤務を式にする"
emoji: "🧮"
type: "tech"
topics: ["ortools", "cpsat", "生産スケジューラ", "python", "最適化"]
description: "Google の OR-Tools（CP-SAT）で、受注生産の工場の生産スケジューラを作った記録です。納期遅れ、段取り替え、代わりに使える機械、人と金型、交替勤務、手直しのあとに計画を動かさない重みを、1つずつ式にしました。交替勤務で遅くなった書き方と、0.6 秒に戻した方法も実測で書いています。"
seo_title: "OR-Tools（CP-SAT）で工程管理・生産スケジューラ｜式と実測"
head_keyword: "OR-Tools 生産スケジューラ"
og_stat: "OR-Tools 工程管理"
og_stat_label: "生産スケジューラを CP-SAT の式で作る"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "夜勤のある機械と、日勤だけの機械。OR-Tools の生産スケジューラで、工程に夜をまたがせる書き方"
title_blogger: "ガントの帯を1本動かしたら、ほかの工程はなるべく動かしたくない。CP-SAT の重みで書く"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

OR-Tools のジョブショップの例題は、機械に工程を重ならないように置いて、全体が終わる時刻を早くします。きれいな例題ですが、工場の計画にそのまま使うと、足りないものがいくつも出ます。

- 色が同じ受注を続けて刷れば、洗う時間が要らない
- 1号機がふさがっていたら、2号機でも刷れる
- 打抜機と貼り機を、同じ1人が見ている
- 夜は止まる。ただし1台だけ夜勤がある
- きのう決めた計画を、けさ全部ひっくり返されては困る

当社の工程管理システム Kurage Factory Desk のために、これを1つずつ CP-SAT の式にしました。OR-Tools は 9.15、Python です。コードは、動いているものから抜き出して短くしています。

![Kurage Factory Desk の計画ボード。機械ごとの行に工程の帯が並び、下に人・金型の行がある](assets/kfactorydesk-plan-board.png)

[![Kurage のショート動画「Excelの工程表を手で組み直さない」。工場で計画の札を動かす場面を背景に、大きな見出しと、右下に話す Kurage のサムネイル](https://kurage.exbridge.jp/thumbs/572392215185788a.jpg)](https://kurage.exbridge.jp/kuragev.php?id=572392215185788a#ref=vibeblog-ortools)

1分ほどの動画でも紹介しています（画像を押すと再生のページが開きます）。

## もとの形：受注の中の順番と、機械の上の重なり

時刻は「いまからの分」の整数です。工程ごとに、始まり・終わり・区間を作ります。

```python
st = md.NewIntVar(lo, horizon, f's{sid}')
en = md.NewIntVar(lo, horizon, f'e{sid}')
iv = md.NewIntervalVar(st, size, en, f'i{sid}')
if prev_end is not None:
    md.Add(st >= prev_end)      # 同じ受注の前の工程が終わってから
```

機械ごとに、区間を集めて `AddNoOverlap` に渡します。機械を止める時間（修理・点検）と、もう動かさないと決めた工程は、長さの決まった区間として同じ集まりに入れます。

ここで1回、解が無い（INFEASIBLE）になりました。動かさない工程が、止める時間をまたいでいたからです。どちらも動かない区間なので、重なっていれば解けません。ふさがる時間どうしは、先に1つにまとめてから入れます。

## 何を小さくするか

全体が終わる時刻ではなく、重みを付けた足し算を小さくします。

```python
W_LATE  = 1000   # 期限に遅れる1分
W_MOVED = 300    # 前の計画から動かした工程1件
W_SETUP = 20     # 段取りの1分
W_SHIFT = 4      # 前の計画からずらした1分
W_END   = 1      # 受注が終わる時刻の1分（前へ寄せる）
```

いちばん重いのは納期遅れです。受注ごとに `late >= 最後の工程の終わり - 期限` を作り、急ぎの受注は重みを2倍にします。

`W_END` は小さな重みですが、無いと、期限に間に合う範囲で工程がばらばらの位置に置かれます。決め手が無いときに前へ寄せるために入れています。

## 段取り替え：続けて作ると短くなる

同じ機械で、同じ「段取りの組」（同じ色、同じ抜型）の工程が続くと、段取りが短くなります。これには、機械の上の並び順が要ります。`AddCircuit` で書きます。

```python
arcs = []
for i in range(n):
    arcs.append((0, i + 1, md.NewBoolVar(f'first{i}')))   # 0 は、はじめと終わりの点
    arcs.append((i + 1, 0, md.NewBoolVar(f'last{i}')))
    for j in range(n):
        if i == j:
            continue
        lit = md.NewBoolVar(f'a{i}_{j}')                  # i のすぐ次が j
        arcs.append((i + 1, j + 1, lit))
        md.Add(start[j] >= end[i]).OnlyEnforceIf(lit)
        if key[i] == key[j]:
            same_in[j].append(lit)                        # j の直前が、同じ組
md.AddCircuit(arcs)

# 段取りの分 = いつもの分 −（いつもの分 − 続きの分）×（直前が同じ組か）
md.Add(setup[j] == full[j] - (full[j] - same[j]) * sum(same_in[j]))
```

矢印の数は工程の数の2乗で増えます。1台に 120 件を超える工程があるときは、並べかえをやめて、いつもの段取りの分で置くようにしました。

見本の計画（工程 53 件）を「段取りを減らして並べ直す」で組むと、同じ組が続いて段取りが 380 分減り、合計は 955 分になりました。

![段取りを減らして並べ直したあとの計画ボード。下に、動いた工程の前と後の時刻、機械が変わった工程、段取りが減った分が出ている](assets/kfactorydesk-packed.png)

## 代わりに使える機械

工程に、使える機械を2台以上入れられるようにします。機械ごとに「使うときだけある区間」を作り、どれか1つだけを選ばせます。

```python
for m in candidates:
    lit = md.NewBoolVar(f'p{sid}_{m}')
    liv = md.NewOptionalIntervalVar(ls[m], size, le[m], lit, f'li{sid}_{m}')
    by_machine[m].append(liv)
    chosen[sid][m] = lit
md.AddExactlyOne(chosen[sid].values())
```

段取り替えの並びと合わせるときに、1つ足すものがあります。その機械を使わない工程を、並びから外す書き方です。`AddCircuit` では、自分から自分への矢印が「この点は通らない」の意味になります。

```python
arcs.append((i + 1, i + 1, lit_i.Not()))   # この機械を使わないなら、並びに入らない
```

1台に1件も来ないこともあるので、0 から 0 への矢印も足します。これが無いと、どの機械にも最低1件を置く計画しか作れません。

## 人・金型

機械が空いていても、見る人や金型が足りなければ作れません。工程が使う人・金型ごとに区間を集めます。同時に使える数が1なら `AddNoOverlap`、2以上なら `AddCumulative` です。

```python
if cap == 1:
    md.AddNoOverlap(ivs)
else:
    md.AddCumulative(ivs, [1] * len(ivs), cap)
```

見本では、打抜機と貼り機を同じ1人が見ています。計画ボードの下の「打抜・貼りの担当」の行で、打抜と貼りが重ならずに並びます。

## 手直しのあとは、なるべく動かさない

計画係がガントの帯を1本つかんで動かしたあと、ほかの工程が全部動いたら、現場に出した指示が無駄になります。組み直しには2つのやり方を用意しました。

- **なるべく動かさない**（ふだん）: 前の計画から動かした工程の数と、ずらした分に重みを付ける
- **詰め直す**: 前の計画を忘れて、いちから組む

```python
d = md.NewIntVar(0, horizon, f'd{sid}')
md.AddAbsEquality(d, st - prev)          # ずらした分
moved = md.NewBoolVar(f'm{sid}')
md.Add(d == 0).OnlyEnforceIf(moved.Not())
terms += [W_SHIFT * d, W_MOVED * moved]
```

機械が変わることも「動いた」に数えます。前の計画の時刻は `AddHint` でも渡しています。

![計画ボードで印刷の工程をつかんで、印刷機 2号の 1月8日 8時に置いたところ。置いた工程は確定になり、期限に遅れる受注が赤で出ている](assets/kfactorydesk-drag.png)

上の画面は、わざと遅い位置に置いた例です。置いた工程は動かさないので、その受注は期限に遅れます。遅れることは赤で知らせ、どうするかは人が決めます。

もう1つ、答えが良くならなくなったら切り上げる仕掛けを入れました。CP-SAT は、良い答えを早く見つけても、それがいちばん良いと証明するまで探し続けます。手直しのあとに 15 秒待たせるわけにいかないので、答えが3秒のあいだ良くならなければ止めます。

```python
class Watch(cp_model.CpSolverSolutionCallback):
    def on_solution_callback(self):
        self.last = time.time()

# 別のスレッドで見張り、最後の答えから quiet 秒たったら止める
if time.time() - cb.last > quiet:
    solver.StopSearch()
```

## 交替勤務：工程に夜をまたがせる

いちばん考えたのがここです。

工場が8時から17時までしか動かないなら、やり方は簡単です。時刻を「稼働の分だけを数えた軸」に直します。きょうの 17 時と、あしたの 8 時が、軸の上では隣どうしになります。工程は軸の上で切れ目なく置けばよく、夜をまたぐ工程も1本の区間で書けます。

困るのは、稼働が機械ごとに違うときです。印刷機 1号は 22 時まで動き、ほかは 17 時に止まる。軸が機械ごとに違うので、「前の工程が終わってから」が比べられません。

そこで、機械ごとに自分の軸を持たせ、工場全体の時刻と対応づけることにしました。

- 機械の上の重なりと工程の長さは、**その機械の軸**で書く（夜は詰まっているので、1本の区間で済む）
- 受注の中の順番、期限、人・金型は、**工場全体の時刻**で書く

対応づけは `AddElement` で書けます。稼働の時間の一覧を、軸の上の区切り（L）と、時刻とのずれ（off）にしておきます。

```python
idx = md.NewIntVar(0, k - 1, 'k')            # 何番目の稼働の時間か
lo, hi, off = …
md.AddElement(idx, L[:-1], lo)               # その稼働の、軸の上の始まり
md.AddElement(idx, L[1:], hi)                # 終わり
md.AddElement(idx, offs, off)                # 時刻とのずれ
if is_end:
    md.Add(x > lo); md.Add(x <= hi)          # 終わりは、その稼働のちょうど終わりでもよい
else:
    md.Add(x >= lo); md.Add(x < hi)          # 始まりは、次の稼働の頭に送る
time = x + off
```

始まりと終わりで、境目の扱いが違います。軸の上の 540 分が、きょうの 17 時なのか、あしたの 8 時なのか。始まりならあしたの 8 時、終わりならきょうの 17 時です。ここを同じにすると、17 時ちょうどに終わる工程が、次の朝に終わることになります。

![打抜機に3交替の稼働を付けた計画ボード。横軸が24時間に広がり、ほかの機械が動いていない時間は灰色になっている](assets/kfactorydesk-shift.png)

### 遅くなったので、分けた

この書き方にしたところ、何も変えない組み直しが 0.5 秒から 1.6 秒になりました。`AddElement` の代わりに、稼働の時間ごとの印（bool）で書いてみたら 3.5 秒で、さらに遅くなりました。

多くの工場は、どの機械も同じ時間に動いています。そこで、送る側で分けました。

- どの機械も同じ稼働: 時刻をはじめから「稼働の分」で渡す。稼働の時間は1つだけになり、対応づけは足し算1つになる
- 機械ごとに稼働が違う: 上の対応づけを使う

見本（受注 16 件・工程 53 件）の実測です。

| 稼働 | 組み直し1回 |
| --- | --- |
| どの機械も同じ | 0.6 秒ほど |
| 機械ごとに違う（2交替が1台） | 1.6〜2.2 秒 |
| ほかのエンジンで組んだ計画から切りかえた直後 | 9 秒 |

## 確かめ方

式を足すたびに、手で答えが出せる小さな例を1つ足しています。いまは 15 例です。たとえば「110 分の工程は、40 分の停止をまたげないので、そのあとへ置かれる」です。

もう1つ、できた計画が決まりを守っているかを、ソルバーとは別のコードで点検しています。機械の上の重なり、人と金型の数、工程の順番、休みの日、機械の稼働の時間です。秒の端数で前後が逆になる不具合は、この点検で見つかりました。

<!-- ai-steps -->

### AI に進めてもらう手順（ソルバーの式を手元で動かす）

1. **すること**: リポジトリを取り、ソルバーのフォルダで OR-Tools を入れて、試験を動かす。

   ```sh
   git clone https://github.com/katsushi2441/kfactorydesk.git
   cd kfactorydesk/solver
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   .venv/bin/python test_model.py
   ```

2. **変わるところ**: `kfactorydesk` フォルダと、その中の `solver/.venv` だけ。やめたいときは、フォルダごと消せば元に戻る。
3. **確かめ方**: 15 の例の答えが順に出て、最後に `ok` と出る。式は `solver/model.py` の1ファイルにある。

<!-- /ai-steps -->

## できないこと・確かめていないこと

- 実測は見本の受注 16 件です。受注が千件を超える規模では、まだ測っていません
- 人ごとの勤務時間は入れていません。人・金型は「同時に使える数」だけを見ます
- 夜の停止をまたぐ工程は、止まっている間も人・金型を持ったままの扱いです
- 材料は見ません。材料がそろう時刻は、別のエンジンから「この時刻より前に始めさせない」として受け取ります

材料の側は、オープンソースの生産計画 frePPLe に任せました。つなぎ方は、[frePPLe で工程管理・生産スケジューラを作る記事](2026-12-29-frepple-koutei-kanri-seisan-scheduler.html)に書いています。

## ソースコードとデモ

ソルバーは `solver/` にあります。Python の小さなサービスで、入口は `POST /solve` です。

- [Kurage Factory Desk（GitHub・MIT）](https://github.com/katsushi2441/kfactorydesk)
- [Kurage Factory Desk のデモ](https://proto.exbridge.jp/kfactorydesk/#ref=vibeblog-ortools)（架空の紙器の工場。計画ボードで帯をつかんで動かせます）
- [Kurage Factory Desk（Kurage App Store・導入の手順書つき）](https://kappstore.exbridge.jp/app.php?id=510d8b6ef7d9ed68#ref=vibeblog-ortools)
- [何ができるか・どんな工場に向くか（X-Direct ブログ）](https://www.exdirect.net/guide/seisan-kanri-system-jisha-server-kurage-factory-desk#ref=vibeblog-ortools)

自社の工場の計画に使えるか見てほしい、という場合は、[業務システムの相談](https://exbridge.jp/contact.php?topic=system&kw=ortools&ref=vibeblog-ortools#form)からどうぞ。
