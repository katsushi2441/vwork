---
title: "Linuxサーバー構築で最初にやること｜Ubuntu 22.04 に SSH を入れたあと、git・Docker・スリープ止め・ufw の順で整える"
title_aixsns: "お客様の会社に小型PCを置き、Ubuntu 22.04 を入れて社内のサーバーにしました。SSH でつながったあと、何を入れるか。git と Docker、Claude Code を動かす Node.js、スリープを止める設定、ufw と自動更新まで、その日に使ったコマンドの順番をブログにまとめました。"
title_hatena: "Linuxサーバー構築で最初にやること｜Ubuntu 22.04・SSH・Docker・ufw"
title_blogger: "Linuxサーバー 構築 最初にやること Ubuntu 22.04 SSH Docker ufw スリープ 無効 unattended-upgrades Claude Code 小型PC"
seo_title: "Linuxサーバー構築で最初にやること｜Ubuntu 22.04・SSHの次"
head_keyword: "Linuxサーバー構築"
description: "小型PCに Ubuntu 22.04 を入れて社内のサーバーにするとき、最初にやることを順番に書きました。SSH を入れて別のPCからつなぐところから始め、git・Docker・Python、Claude Code のための Node.js、スリープを止める設定と日本時間、ufw と自動のセキュリティ更新、htop と tmux までのコマンドです。"
tags: [Linux, Ubuntu, サーバー構築, SSH, Docker, ufw, Claude Code, VSCode]
date: 2026-12-23
layout: default
permalink: /blog/2026-12-23-linux-server-kouchiku-saisho-ni-yaru-koto.html
og_stat: "Linuxサーバー構築"
og_stat_label: "SSH の次に入れるもの"
og_stat_note: "株式会社エクスブリッジ（名古屋）"
---

名古屋でシステム開発をしている小嶋です。

今日、お客様の会社で、小型PC（MINISFORUM UM790 Pro）に Ubuntu 22.04.5 LTS を入れて、社内のサーバーにする作業をしました。このサーバーには、これから AI（Claude Code）と一緒に業務システムを置いていきます。

Ubuntu が入って、別のPCの VSCode から SSH でつながったところで、「次は何を入れればいいのか」という話になりました。その場で答えた内容を、順番どおりに書いておきます。デスクトップ版の Ubuntu をサーバーとして使う前提です。

## まず SSH を入れて、別のPCからつなぐ

デスクトップ版の Ubuntu には、SSH のサーバーが最初から入っていません。サーバーの画面で端末を開いて、入れます。

```bash
sudo apt update
sudo apt -y install openssh-server
sudo systemctl enable --now ssh
ip a
```

`ip a` で、サーバーの IP アドレス（社内なら 192.168.… のような番号）を確かめます。作業するPCからは、次のようにつなぎます。

```bash
ssh ユーザー名@サーバーのIPアドレス
```

VSCode を使うなら、拡張機能の「Remote - SSH」を入れて、同じ宛先でつなぎます。ここまでできれば、サーバーにキーボードと画面をつながなくても、作業するPCから全部の作業ができます。

## 必ず入れるもの

```bash
sudo apt update && sudo apt -y upgrade
sudo apt -y install git curl build-essential python3-venv python3-pip unzip
sudo apt -y install docker.io docker-compose-v2
sudo usermod -aG docker $USER
```

- **git**: 作ったものの変更を記録します。AI が直したところを、あとから見比べたり戻したりするのに使います。
- **Docker**: 業務システムや OSS を、まとめて立てるのに使います。
- **Python の venv と pip**: スクリプトを動かすときに使います。

`usermod` で docker のグループに入ったあとは、一度ログインし直します。し直さないと、`docker` を打つたびに sudo を求められます。

## Claude Code を動かすために入れるもの

```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt -y install nodejs
```

VSCode の拡張機能から Claude Code を使うだけなら、Node.js が無くても動きます。ターミナルから `claude` を使うときや、npm で配られているプログラムを入れるときに Node.js が要ります。Claude Code そのものの入れ方は、公式の案内で今の方法を確かめてから入れてください。入れ方は変わることがあります。

## サーバーとして止まらないようにする

```bash
sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
sudo systemctl set-default multi-user.target
sudo timedatectl set-timezone Asia/Tokyo
```

デスクトップ版の Ubuntu は、しばらく触らないとスリープします。サーバーが寝てしまうと、社内から業務システムが開けなくなるので、スリープを止めます。

`multi-user.target` にすると、次の起動から画面のデスクトップを立ち上げずに起動します。そのぶんメモリが空きます。画面が必要なときは `sudo systemctl start gdm` で立ち上げられます。

時刻を日本時間にしておくと、ログの時刻がそのまま読めます。

## 守りを固める

```bash
sudo apt -y install ufw unattended-upgrades
sudo ufw allow OpenSSH
sudo ufw enable
```

- **ufw**: SSH 以外の入口を閉じます。あとで業務システムを社内に見せるときは、使う番号を1つずつ開けます（例 `sudo ufw allow 8080/tcp`）。
- **unattended-upgrades**: セキュリティの更新を自動で入れます。

`ufw enable` の前に、必ず `ufw allow OpenSSH` を打ちます。順番を逆にすると、SSH でつないでいる自分も締め出されます。

## あると便利なもの

```bash
sudo apt -y install htop tmux
```

- **htop**: 動いているものと、メモリや CPU の使い方を見ます。
- **tmux**: SSH が切れても、作業を続けたまま残せます。長いインストールのときに助かります。

## 入れる順番

上から、SSH → 必ず入れるもの → 止まらないようにする → 守りを固める、の順がおすすめです。そのあと VSCode の Remote - SSH からサーバーに入り、Claude Code を入れれば、続けて業務システムの作業に入れます。

サーバーの準備ができたら、次は AI に守らせる決まり（CLAUDE.md）を書くことと、毎日のバックアップです。どの業務から始めるか、どこに何を置くかの決め方は、『AIシステム基盤の作り方』の「進め方」の章に書いています。

- [『AIシステム基盤の作り方』（X-Direct Kurage Mind）](https://www.exdirect.net/mind/ai-kiban#ref=vibeblog-linux-server-kouchiku)

<!-- ai-steps -->

### AI に進めてもらう手順（Ubuntu 22.04 をサーバーとして整える）

この手順は、お使いの AI（Claude Code）に読ませて、SSH でつないだ Ubuntu 22.04 のサーバーを整えてもらうためのものです。sudo のパスワードは利用者本人が入れます。

1. **すること**: 更新と、基本のパッケージを入れます。

   ```bash
   sudo apt update && sudo apt -y upgrade
   sudo apt -y install git curl build-essential python3-venv python3-pip unzip
   ```

   **確かめ方**: `git --version` と `python3 -m venv --help` がエラーなく返ること。

2. **すること**: Docker を入れ、利用者を docker のグループに入れます。

   ```bash
   sudo apt -y install docker.io docker-compose-v2
   sudo usermod -aG docker $USER
   ```

   **確かめ方**: ログインし直したあと、`docker run --rm hello-world` が sudo なしで動き、`docker compose version` が返ること。

3. **すること**: スリープを止め、次の起動から画面なしにし、日本時間にします。

   ```bash
   sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
   sudo systemctl set-default multi-user.target
   sudo timedatectl set-timezone Asia/Tokyo
   ```

   **確かめ方**: `systemctl get-default` が `multi-user.target`、`timedatectl` の Time zone が `Asia/Tokyo` であること。

4. **すること**: SSH を許してから ufw を有効にし、自動のセキュリティ更新を入れます。

   ```bash
   sudo apt -y install ufw unattended-upgrades
   sudo ufw allow OpenSSH
   sudo ufw enable
   ```

   **確かめ方**: `sudo ufw status` に `OpenSSH ALLOW` があり、別の端末から新しく SSH でつなげること（つなげないうちは、今の SSH を切らない）。

5. **すること**: htop と tmux を入れます。

   ```bash
   sudo apt -y install htop tmux
   ```

   **確かめ方**: `htop --version` と `tmux -V` が返ること。

<!-- /ai-steps -->
