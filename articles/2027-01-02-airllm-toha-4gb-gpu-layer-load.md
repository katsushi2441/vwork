---
title: "AirLLM とは｜4GBの GPU で70Bの LLM を動かす仕組みは「1層ずつ読み込む」こと、速さと引き換えにするもの"
emoji: "🪶"
type: "tech"
topics: ["airllm", "llm", "gpu", "python", "ローカルllm"]
description: "AirLLM は、4GB ほどの小さな GPU でも70B級の大規模言語モデルを動かせるようにする Apache-2.0 のオープンソースの Python ライブラリです。モデルを層ごとに分けて1層ずつ GPU に載せる仕組み、4bit・8bit の圧縮、対応するモデルと Mac での制限、入れ方と最小のコード、そして速さとディスクの容量で何を引き換えにするのかを、GitHub の公式の説明から整理しました。"
seo_title: "AirLLM とは｜小さな GPU で大きな LLM を動かす仕組み"
head_keyword: "AirLLM"
og_stat: "AirLLM"
og_stat_label: "小さな GPU で大きな LLM を動かす仕組み"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
title_hatena: "AirLLM で70Bのモデルが4GBの GPU に載るのは、全部を一度に載せないから。その代わりに払うもの"
title_blogger: "AirLLM とは 低スペック GPU 4GB VRAM 70B LLM 推論 層ごと 読み込み 4bit 8bit 圧縮 pip install Apache-2.0"
published: true
---

名古屋でAIシステムの開発をしている小嶋です。

「AirLLM」は、小さな GPU で大きな言語モデルを動かしたい人が探す名前です。Kurage の動画でも取り上げましたが、その動画は仕組みの概要だけで、どこまでできて何を引き換えにするのかまでは話していませんでした。この記事では、AirLLM の [GitHub の公式の説明](https://github.com/lyogavin/airllm) をもとに、そこを整理します。

先にお断りしておくと、当社ではまだ AirLLM を自分のサーバーで動かして測っていません。書いてあるメモリの量などの数字は、どれも公式の説明にあるものです。

もとの Kurage の動画は[こちら](https://kurage.exbridge.jp/kuragev.php?id=1f4707aab21740a2#ref=vibeblog-airllm)です。

[![Kurage のショート動画「AirLLM とは」。積み重ねたガラスの板を1枚ずつ光が通る場面を背景に、大きな見出しと、右下に話す Kurage のサムネイル](https://kurage.exbridge.jp/thumbs/3356731dd3bb3e5d.jpg)](https://kurage.exbridge.jp/kuragev.php?id=3356731dd3bb3e5d#ref=vibeblog-airllm)

1分弱のショート動画でも、要点を紹介しています。

## AirLLM とは

AirLLM は、推論のときに使うメモリを大きく減らし、70B（700億パラメータ）級の言語モデルを、4GB の GPU 1枚でも動かせるようにする、という Python のライブラリです。ライセンスは Apache-2.0 で、`pip install airllm` で入ります。

公式の説明には、モデルごとに必要な GPU のメモリの目安が書かれています。たとえば Llama 3.x の70Bでおよそ4GB、Llama 3.1 の405Bでおよそ8GB、DeepSeek-V3（671B）でおよそ12GB、という数字です。最近のモデルについては、RTX 4090 や RTX 3090 の1枚で端から端まで測った値として書かれているものもあります。

## なぜ小さな GPU に載るのか

仕組みは、考え方としてはとても素直です。言語モデルは、同じ形の「層」を何十も重ねてできています。ふつうの動かし方では、この層を全部 GPU のメモリに載せてから計算するので、70Bのモデルなら、それだけの大きさのメモリが要ります。

AirLLM は、全部を一度に載せません。モデルを先に層ごとのファイルに分けてディスクに保存しておき、計算のときに、今使う1層だけを GPU に読み込み、終わったら次の層を読み込む、ということをくり返します。GPU に同時に載っているのは1層ぶんだけなので、必要なメモリはモデル全体の大きさではなく、1層の大きさで決まります。70Bのモデルが4GBに載るのは、このためです。

## 引き換えにするもの

その代わりに、2つのものを払います。

1つ目は速さです。1トークンを作るたびに、すべての層をディスクから順に読み込むことになるので、速さはディスクの読み込みの速さに大きく左右されます。公式の説明でも、圧縮の機能の説明の中で、ディスクからの読み込みがいちばんの詰まりどころだ、と書かれています。対話のように、打ったらすぐ返ってきてほしい使い方には向きません。夜のうちに大量の文書を処理しておく、といった、待てる仕事のほうが合っています。

2つ目はディスクの容量です。最初に元のモデルを層ごとに分けて保存し直すので、公式の説明でも、十分なディスクの空きが要ると注意されています。元のファイルを消す設定（`delete_original`）もありますが、はじめは両方が置ける空きを見ておくのが安全です。

## 圧縮（4bit・8bit）

読み込みが詰まりどころなら、読み込む量を減らせば速くなります。AirLLM には `compression='4bit'` または `'8bit'` の指定があり、重みをブロックごとに量子化して小さくします。公式の説明では、推論が最大3倍速くなり、精度の落ち方はほとんど無視できる、としています。使うには `bitsandbytes` が要り、AirLLM の 2.0.0 以降が必要です。量子化するのは重みだけで、これも「ディスクからの読み込みが詰まりどころだから」という理由が書かれています。

## 入れ方と最小のコード

公式の説明にある使い方を短くすると、次のようになります。

```python
from airllm import AutoModel

model = AutoModel.from_pretrained("Qwen/Qwen3-32B")
tokens = model.tokenizer(["What is the capital of United States?"],
                         return_tensors="pt", truncation=True, max_length=128)
out = model.generate(tokens["input_ids"].to(model.device),
                     max_new_tokens=20, use_cache=True, return_dict_in_generate=True)
print(model.tokenizer.decode(out.sequences[0]))
```

`AutoModel` には Hugging Face のモデルの ID を渡します。対応しているのは、Llama、Qwen、DeepSeek、Mistral・Mixtral、Phi、Gemma、ChatGLM、Baichuan、InternLM、Yi、Kimi などの系列です。最近は、同じ考え方で LoRA の学習（元の重みは固定して、1層ずつ流しながら差分だけを GPU で学習する）にも対応した、と書かれています。

## Mac で使うときの制限

Linux と NVIDIA の GPU（CUDA）が、いちばん手厚く支えられている組み合わせです。Mac は Apple シリコンだけが対象で、MLX と torch を入れて使います。ただし公式の説明では、今のところ Mac で動くのは Llama と同じ形のモデル（`LlamaForCausalLM`、`MistralForCausalLM`）だけで、ほかの形のモデルはエラーになる、とされています。

## どういうときに選ぶか

AirLLM は、「GPU を買い足さずに、とにかく大きなモデルの答えを見てみたい」ときに役に立つ道具です。大きなモデルと小さなモデルで、自社の仕事の答えがどのくらい違うのかを、まず手元で確かめる、という使い方なら、待ち時間は問題になりにくいと思います。

一方で、社内の人が毎日使うチャットや、問い合わせへの即答のように、速さが要る仕事には向きません。そういう仕事では、GPU に全部が載る大きさのモデルを選ぶか、MoE のように1トークンで動く部分が小さいモデルを選ぶほうが現実的です。当社が社内の仕事で、小さなモデルを仕事ごとに使い分けた記録は「[Qwen と Gemma 4 を日本語の判定で比べた記録](https://exbridge.jp/vibeblog/2026-12-09-qwen-vs-gemma4-japanese-judgment.html)」に、オープンなモデルを自社のサーバーに置いて業務の仕組みから使う土台の作り方は、電子書籍『[AIシステム基盤の作り方](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-airllm)』に書いています。

- [AirLLM（GitHub）](https://github.com/lyogavin/airllm)
- [airllm（PyPI）](https://pypi.org/project/airllm/)
- [もとになった Kurage の動画](https://kurage.exbridge.jp/kuragev.php?id=1f4707aab21740a2#ref=vibeblog-airllm)
