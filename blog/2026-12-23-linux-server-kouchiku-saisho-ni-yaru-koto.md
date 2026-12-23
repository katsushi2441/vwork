---
title: "Linuxサーバー構築で最初にやること｜Ubuntu 22.04 に SSH を入れたあと、git・Docker・スリープ止め・ufw の順で整える"
title_aixsns: "お客様の会社に小型PCを置き、Ubuntu 22.04 を入れて社内のサーバーにしました。SSH でつながったあと、何を入れるか。git と Docker、Claude Code を動かす Node.js、スリープを止める設定、ufw と自動更新まで、その日に使ったコマンドの順番をブログにまとめました。"
title_hatena: "Linuxサーバー構築で最初にやること｜Ubuntu 22.04・SSH・Docker・ufw"
title_blogger: "Linuxサーバー 構築 最初にやること Ubuntu 22.04 SSH Docker ufw スリープ 無効 unattended-upgrades Claude Code 小型PC"
seo_title: "Linuxサーバー構築で最初にやること｜Ubuntu 22.04・SSHの次"
head_keyword: "Linuxサーバー構築"
description: "小型PCに Ubuntu 22.04 を入れて社内のサーバーにするとき、最初にやることを順番に書きました。SSH を入れて別のPCからつなぐところから始め、git・Docker・Python、Claude Code のための Node.js、スリープを止める設定と日本時間、ufw と自動のセキュリティ更新、htop と tmux までのコマンドです。業務システムを置くときの Apache・PHP・SQLite と、社内で https にするときに Windows の側で要る設定（Claude Code が書く cmd ファイル）も書きました。"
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

なぜ最初にスリープを止めるのか、ufw の順番で何が起きるのかは、Kurage が1分ほどで話すショート動画でもご覧いただけます。

[![Kurage の驚きのショート動画「デスクトップ版は寝る」。夜の机の上で小型PCが緑のランプを灯して目を覚ます背景に、大きな見出しと、右下に話す Kurage](https://kurage.exbridge.jp/thumbs/3b9b3ff618102535.jpg)](https://kurage.exbridge.jp/kuragev.php?id=3b9b3ff618102535#ref=vibeblog-linux-server-kouchiku)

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

## 業務システムを置くなら、Web サーバー・PHP・SQLite

社内で使う業務システムを PHP で作るなら、Web サーバーと PHP、データを入れる SQLite を入れます。Ubuntu 22.04 なら、次のコマンドで PHP 8.1 が入ります。

```bash
sudo apt -y install apache2 php libapache2-mod-php php-sqlite3 php-mbstring php-xml php-curl sqlite3
sudo ufw allow 'Apache Full'
```

- **Apache**: Web サーバーです。作ったページは `/var/www/` の下に置きます。
- **PHP と php-sqlite3**: PHP から SQLite のファイルを読み書きするのに使います。
- **SQLite**: データベースのサーバーを別に立てずに、1つのファイルにデータを入れられます。社内の少人数で使う業務システムなら、これで足ります。
- **ufw**: `Apache Full` で、80番（http）と443番（https）の入口を開けます。

`sudo apt -y install apache2` まで終わったら、作業するPCのブラウザで `http://サーバーのIPアドレス/` を開き、Apache の最初のページが出るかを確かめます。

PHP が SQLite のファイルに書き込むときは、そのファイルと、ファイルを置いたフォルダの持ち主を Apache（`www-data`）にしておきます。ここを忘れると、画面は開くのに保存だけ失敗します。

```bash
sudo chown -R www-data:www-data /var/www/data
```

## 社内で https にするなら、Windows の側にも設定が要る

社内だけで使うサーバーでも、ログインの画面があるなら https にします。ただし、社内の名前（例 `gyomu.lan`）には、インターネットで使う公開の証明書が出ません。そこで、社内用の証明書を自分で作ってサーバーに入れます。

ここで、Windows の側にも設定が要ります。自分で作った証明書は、そのままでは Windows に「信頼できない」と判断され、ブラウザに警告が出ます。社内の名前でサーバーを開くには、その名前がサーバーの IP アドレスを指すようにもしておかなければなりません。

当社は、この Windows 側の設定を、Claude Code に cmd ファイルとして書いてもらい、それを Windows で実行する流れで進めています。Claude Code はサーバーの側で証明書を作り、同じ流れで Windows に入れる cmd ファイルも書きます。cmd ファイルの中身は、だいたい次のとおりです。

```bat
@echo off
rem 管理者として実行する
certutil -addstore -f Root "%~dp0gyomu-ca.crt"
findstr /c:"gyomu.lan" %SystemRoot%\System32\drivers\etc\hosts >nul || echo 192.168.1.50 gyomu.lan>>%SystemRoot%\System32\drivers\etc\hosts
ipconfig /flushdns
pause
```

- `certutil -addstore -f Root` で、社内用の証明書を「信頼されたルート証明機関」に入れます。
- `hosts` に1行足して、`gyomu.lan` がサーバーの IP アドレスを指すようにします。
- 右クリックの「管理者として実行」で動かします。普通に実行すると、どちらも書き込めずに失敗します。

IP アドレスと名前は、それぞれの会社のものに置き換えます。社内のルーターや DNS で名前を引けるなら、`hosts` の行は要りません。

cmd ファイルにしておくと、2台目、3台目のPCにも同じものを実行するだけで済みます。Windows の画面を1つずつ開いて設定するより、間違いが少なく済みます。何を書き換えるかが cmd ファイルに残るので、あとから見て確かめることもできます。

## 入れる順番

上から、SSH → 必ず入れるもの → 止まらないようにする → 守りを固める、の順がおすすめです。業務システムを置くなら、そのあとに Web サーバー・PHP・SQLite と https の設定を足します。そのあと VSCode の Remote - SSH からサーバーに入り、Claude Code を入れれば、続けて業務システムの作業に入れます。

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

6. **すること**（業務システムを置くときだけ）: Apache・PHP・SQLite を入れ、80番と443番を開けます。

   ```bash
   sudo apt -y install apache2 php libapache2-mod-php php-sqlite3 php-mbstring php-xml php-curl sqlite3
   sudo ufw allow 'Apache Full'
   ```

   **確かめ方**: `php -m` に `pdo_sqlite` があり、作業するPCのブラウザで `http://サーバーのIPアドレス/` が開くこと。

7. **すること**（社内で https にするときだけ）: 社内用の証明書を作ってサーバーに入れ、Windows に入れる cmd ファイル（証明書を「信頼されたルート証明機関」に入れる・必要なら hosts に1行足す）を書いて、利用者に渡します。名前と IP アドレスは利用者に聞きます。cmd ファイルは利用者が「管理者として実行」します。

   **確かめ方**: cmd ファイルを実行した Windows のブラウザで `https://社内の名前/` を開き、証明書の警告が出ないこと。

<!-- /ai-steps -->
