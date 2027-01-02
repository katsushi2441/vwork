---
title: "Qwen4 35B A3B とは｜総35B・動くのは約3Bの MoE、100万トークンと画像・動画の入力、手元で動かす方法"
emoji: "🧠"
type: "tech"
topics: ["qwen4", "qwen", "llm", "moe", "gguf"]
description: "Qwen4-35B-A3B は、Alibaba の Qwen チームが2026年12月に Apache-2.0 で公開した、画像と動画も読める MoE 型の言語モデルです。名前の 35B と A3B の意味、256個の専門家のうち1トークンで動く数、100万トークンの文脈、思考の深さの指定、vLLM・SGLang・llama.cpp で動かすときのコマンドと GGUF の大きさを、Hugging Face の公式の記事とモデルカードから整理しました。"
seo_title: "Qwen4 35B A3B とは｜MoE の仕組み・性能・動かし方"
head_keyword: "Qwen4 35B A3B"
og_stat: "Qwen4 35B A3B"
og_stat_label: "総35B・動くのは約3B の MoE を読み解く"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "Qwen4-35B-A3B の「A3B」は何の数字か。MoE の仕組みと、GGUF で手元に落とすときの大きさ"
title_blogger: "Qwen4 35B A3B Qwen4 MoE Apache-2.0 100万トークン 画像 動画 vLLM SGLang llama.cpp GGUF 動かし方"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

Kurage のニュース動画で「Qwen4-35B-A3B」の名前を出したところ、この名前で探して来てくださる方がかなりいました。ただ、動画はその日のニュースを何本かまとめたもので、モデルの中身までは話していません。そこでこの記事では、公式に出ている資料だけを使って、名前の意味から手元で動かすところまでを整理します。

もとにした資料は、Hugging Face の公式ブログの記事「[Welcome Qwen 4](https://huggingface.co/blog/qwen4)」（2026年12月4日公開）と、Qwen チームの[モデルカード](https://huggingface.co/Qwen/Qwen4-35B-A3B)です。当社ではまだこのモデルを自分のサーバーで動かしていないので、速さや日本語の出来について当社の測った数字はありません。書いてある数字は、どれも公式の資料にあるものです。

もとの Kurage のニュース動画は[こちら](https://kurage.exbridge.jp/kuragev.php?id=d07b0625123341b3#ref=vibeblog-qwen4)です。

[![Kurage のショート動画「Qwen4 35B A3B とは」。暗い部屋のワークステーションの中で一部の光だけが点く場面を背景に、大きな見出しと、右下に話す Kurage のサムネイル](https://kurage.exbridge.jp/thumbs/4ccf6802b36f176a.jpg)](https://kurage.exbridge.jp/kuragev.php?id=4ccf6802b36f176a#ref=vibeblog-qwen4)

1分弱のショート動画でも、要点を紹介しています。

## Qwen4-35B-A3B とは

Qwen4-35B-A3B は、Alibaba の Qwen チームが作った Qwen 4 の最初のモデルで、Hugging Face のブログでは「ネイティブにマルチモーダルな Mixture-of-Experts（MoE）モデル」と紹介されています。入力には文章のほか画像と動画を渡せて、返ってくるのは文章です。ライセンスは Apache-2.0 で、重みは Hugging Face からそのまま落とせます。

Hugging Face には、標準の BF16 のほか、FP8 版、Apple の Mac 向けの OMLX 版、llama.cpp で使う GGUF 版がそろっています。

## 「35B」と「A3B」は何の数字か

名前の 35B は、モデルの本体にあるパラメータの数がおよそ350億ということです。A3B の A は Active（動く）の頭文字で、1つのトークンを作るときに実際に計算に使われるのが、そのうちおよそ30億だけ、という意味です。

こういうことができるのは、MoE という作りだからです。モデルカードによると、このモデルの中には256個の「専門家」（エキスパート）と呼ばれる小さな部品があり、1トークンごとに、その中から選ばれた8個と、いつも使う共有の1個だけが動きます。全部の部品を毎回動かすわけではないので、持っている知識の量のわりに、1トークンあたりの計算は小さくて済みます。

ただし、ここは少し注意が要ります。モデルカードの書き方では「35B（うち3Bが動く）に加えて、20Bの n-gram 埋め込みと、2Bの MTP」とあり、本体とは別に大きな表を持っています。Hugging Face の一覧で見ると、BF16 の重みは全体で57B と表示されます。ブログの記事では、1トークンで動くパラメータは約3.8B と書かれています。つまり、名前の「35B」はファイルの大きさそのものではなく、落とすときも載せるときも、それより大きな容れ物が要る、ということです。

## 中の作り

モデルカードとブログに書かれている作りを、要点だけ並べます。

- 層は40。3つの Gated DeltaNet の層のあとに1つの Qwen Sparse Attention（QSA）の層が来る、4層ひと組の並びを10回くり返します
- QSA は、トークンを4つずつの組にして、1つの問いにつき最大512組を選んで読む仕組みです。長い文脈でも、全部のトークンを毎回見比べない作りになっています
- 文脈の長さは、最初から 1,048,576 トークン（約100万）です
- 画像は16×16の小さな区画に分けて読み、動画は1秒に2コマの割合で取り出して読みます
- MTP（次の複数のトークンを先に見込む部品）が付いていて、vLLM・SGLang・llama.cpp で、速く出すための先読みに使えます

## 性能は公式の数字でどう書かれているか

モデルカードのベンチマークは、主な図が画像になっていて、文字で読める数字は一部だけです。文字で書かれているものを、Qwen の公表値としてそのまま写します。

| ベンチマーク | Qwen4-35B-A3B（公表値） |
|---|---|
| GPQA（Diamond） | 86.9 |
| Deep SWE | 61.8 |
| Terminal-Bench 4.1 | 21.2 |

ほかのモデルと並べた表は、文字ではモデルカードにありません。第三者が同じ条件で測り直したものも、この記事を書いた時点では確かめられていません。比べるときは、モデルカードの図を自分の目で見て、同じ条件で自分の仕事の問題を解かせてみるのが確かです。

速さについては、ブログの記事に Hugging Face が測った値が載っています。H200 1枚の vLLM で、1件だけのときに毎秒約330トークン、最初のトークンまで約90ミリ秒、64件を同時に流したときの合計が毎秒約2,660トークン、という数字です。手元の GPU で同じ速さが出るわけではないので、目安として読んでください。

## 思考の深さを選べる

このモデルは、答える前に考える量を `reasoning_effort` で選べます。選べるのは `xhigh`・`high`・`low`・`off` の4つで、何も指定しないと `high` です。`enable_thinking=False` は `off` と同じ意味になります。

モデルカードには、考えるモードと考えないモードで、それぞれ推奨の設定が書かれています。

| | temperature | top_p | top_k | presence_penalty |
|---|---|---|---|---|
| 考えるモード | 1.0 | 0.95 | 20 | 0.0 |
| 考えないモード | 0.7 | 0.80 | 20 | 1.5 |

当社が社内で使っている別の思考型のモデル（Gemma 4）では、思考を切る指定をしないと、考える分で出力の上限を使い切って答えが空になることがありました（[その記録](https://exbridge.jp/vibeblog/2026-12-09-gemma4-ollama-api-think-false-kurage-light-chatbot.html)）。短い判定や分類のような仕事では、まず `off` か `low` で試し、足りなければ上げていく順番が安全です。

## 動かし方

モデルカードに書かれている起動の方法は、次のとおりです。どちらも OpenAI と同じ形の API が立ち上がるので、手元の仕組みからは接続先を変えるだけで呼べます。

```bash
# vLLM
pip install vllm
vllm serve "Qwen/Qwen4-35B-A3B"

# SGLang
pip install sglang
python3 -m sglang.launch_server --model-path "Qwen/Qwen4-35B-A3B" --host 0.0.0.0 --port 30000
```

llama.cpp については、ブログの記事に次の書き方が載っています。MTP を使った先読みは `--spec-type draft-mtp` で有効にします。

```bash
llama serve -hf ggml-org/Qwen4-35B-A3B-GGUF:Q6_K
```

GGUF の大きさは、ggml-org の置き場の一覧で見ると、Q4_K_M が分割されたファイルの合計でおよそ33GB、Q8_0 がおよそ49GB でした。画像を読ませるには、これとは別に mmproj のファイル（Q8_0 でおよそ0.6GB）も要ります。VRAM が10GB前後の GPU には、Q4_K_M でも全部は載りません。載りきらない分はメインのメモリに置くことになるので、そのぶん速さは落ちます。

Mac の場合は、ブログの記事によると oMLX と mlx-lm で動かせて、mlx-lm の公式への取り込みは「準備中」と書かれています。

## どんな仕事に向きそうか

公式の資料から読み取れる強みは、100万トークンの長い文脈と、画像と動画を1つのモデルで読めること、そして Apache-2.0 で自社のサーバーに置けることです。社外に出したくない長い資料をまとめて読ませる、現場の写真を見て報告の下書きを作る、といった使い方は、クラウドの API に送れない会社ほど候補になります。

逆に、名前の35Bだけを見て「小さめのモデル」と考えると、容れ物の大きさで困ります。まず GGUF の大きさと手元のメモリを並べ、載るかどうかを先に確かめてから選ぶのがよいと思います。

## 関連する記事と本

当社が社内の判定の仕事で、Qwen の小さいモデルと Gemma 4 を比べた記録は「[Qwen と Gemma 4 を日本語の判定で比べた記録](https://exbridge.jp/vibeblog/2026-12-09-qwen-vs-gemma4-japanese-judgment.html)」に書いています。オープンなモデルを自社のサーバーに置いて、業務の仕組みから使う土台の作り方は、電子書籍『[AIシステム基盤の作り方](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-qwen4)』にまとめました。

- [Welcome Qwen 4（Hugging Face のブログ）](https://huggingface.co/blog/qwen4)
- [Qwen/Qwen4-35B-A3B（モデルカード）](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- [ggml-org/Qwen4-35B-A3B-GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF)
- [もとになった Kurage のニュース動画](https://kurage.exbridge.jp/kuragev.php?id=d07b0625123341b3#ref=vibeblog-qwen4)
