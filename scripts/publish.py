#!/usr/bin/env python3
"""
VWork ブログ記事公開スクリプト

使い方:
  python3 scripts/publish.py blog/YYYY-MM-DD-slug.md [--no-sns]

やること:
  1. markdownをHTMLに変換してgh-pagesへ追加
  2. blog/index.html と index.html のリストを更新
  3. mainとgh-pagesの両方にcommit & push
  4. AIxSNSへ告知投稿（--no-snsで省略可）
"""

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import markdown
import yaml

REPO_ROOT = Path(__file__).parent.parent
GH_PAGES_DIR = Path("/tmp/vwork-gh-pages")
REMOTE = "https://github.com/katsushi2441/vwork.git"  # この環境はSSH不可のためHTTPS
GITHUB_REPO = "katsushi2441/vwork"
PAGES_WORKFLOW = "pages.yml"
BASE_URL = "https://katsushi2441.github.io/vwork"
AIXSNS_API = "https://aixec.exbridge.jp/api.php?path=posts"

HTML_TEMPLATE = """\
<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | VWork バイブコーディングフレームワーク</title><meta name="description" content="{description}"><meta name="robots" content="index, follow"><link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="VWork バイブコーディングフレームワーク"><meta property="og:locale" content="ja_JP"><meta property="og:image" content="https://exbridge.jp/images/vwork-blog-ogp.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{description}"><meta name="twitter:image" content="https://exbridge.jp/images/vwork-blog-ogp.png"><script type="application/ld+json">{ld_json}</script><script async src="https://www.googletagmanager.com/gtag/js?id=G-BP0650KDFR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-BP0650KDFR');</script><script>(function(){{var s=document.createElement('script');s.src='https://exbridge.jp/simpletrack.php?url='+encodeURIComponent(location.href)+'&ref='+encodeURIComponent(document.referrer);document.head.appendChild(s);}})();</script><style>
:root {{ --ink:#17242b; --muted:#52636b; --line:#d9e4e8; --blue:#0089a1; --green:#55c500; --paper:#f5f8f9; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--paper); color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans JP",sans-serif; line-height:1.8; letter-spacing:0; }}
    a {{ color:var(--blue); text-decoration:none; }}
    header {{ background:#fff; border-bottom:1px solid var(--line); }}
    .bar {{ max-width:960px; margin:0 auto; padding:16px 22px; display:flex; justify-content:space-between; gap:16px; align-items:center; }}
    .brand {{ font-weight:800; color:var(--ink); }}
    nav {{ display:flex; gap:14px; flex-wrap:wrap; font-size:13px; font-weight:700; }}
    main {{ max-width:960px; margin:0 auto; padding:34px 22px 64px; }}
    article {{ background:#fff; border:1px solid var(--line); border-radius:8px; padding:34px; box-shadow:0 4px 18px rgba(20,38,50,.06); }}
    h1 {{ margin:0 0 18px; font-size:34px; line-height:1.3; }}
    h2 {{ margin:34px 0 12px; padding-bottom:8px; border-bottom:2px solid var(--blue); font-size:23px; line-height:1.35; }}
    h3 {{ margin:26px 0 10px; font-size:18px; }}
    p {{ margin:0 0 14px; }}
    article p > img {{ display:block; width:min(100%, 560px); height:auto; margin:6px auto 22px; border:1px solid var(--line); border-radius:6px; box-shadow:0 3px 14px rgba(20,38,50,.08); }}
    ul {{ padding-left:1.3em; }}
    code {{ padding:.1em .28em; background:#edf4f6; border-radius:4px; font-family:ui-monospace,SFMono-Regular,Consolas,monospace; font-size:.92em; }}
    pre {{ overflow:auto; padding:16px; background:#10212a; color:#e7f9ff; border-radius:7px; line-height:1.55; }}
    pre code {{ padding:0; background:transparent; color:inherit; }}
    .meta {{ margin:-8px 0 22px; color:var(--muted); font-size:13px; }}
    footer {{ max-width:960px; margin:0 auto; padding:0 22px 32px; color:var(--muted); font-size:12px; }}
    @media (max-width:720px) {{ .bar {{ align-items:flex-start; flex-direction:column; }} article {{ padding:22px; }} h1 {{ font-size:27px; }} }}
</style></head><body><header><div class="bar"><a class="brand" href="/vwork/">VWork バイブコーディングフレームワーク</a><nav><a href="/vwork/blog/">VWork Blog</a><a href="/vwork/articles/">AI OSS技術解説</a><a href="https://exbridge.jp/vwork.html">Service</a><a href="https://github.com/katsushi2441/vwork">GitHub</a></nav></div></header><main><article><h1>{title}</h1><p class="meta">{date_label}</p>{body}</article></main><footer>VWork バイブコーディングフレームワーク / 株式会社エクスブリッジ</footer></body></html>
"""


def git(args, cwd=None):
    r = subprocess.run(["git"] + args, cwd=cwd or REPO_ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[git error] {r.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    return r.stdout.strip()


def git_commit_if_changed(message, cwd):
    """差分が無ければコミットを飛ばす。

    既存記事のHTMLを作り直すとき、mdが変わっていないと main 側に差分が出ず、
    git commit が終了コード1を返してスクリプトごと止まっていた（テンプレート
    修正の再生成ができない）。
    """
    r = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=cwd)
    if r.returncode == 0:
        print(f"  差分なし: {cwd} のコミットをスキップ")
        return False
    git(["commit", "-m", message], cwd=cwd)
    return True


def find_ssh_sock():
    r = subprocess.run(
        ["find", "/tmp", "-maxdepth", "2", "-type", "s", "-path", "/tmp/ssh-*/agent.*"],
        capture_output=True, text=True
    )
    socks = r.stdout.strip().splitlines()
    for sock in socks:
        r2 = subprocess.run(["ssh-add", "-l"], env={**os.environ, "SSH_AUTH_SOCK": sock},
                            capture_output=True)
        if r2.returncode == 0:
            return sock
    return None


def parse_front_matter(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)", text, re.DOTALL)
    if not m:
        print("Front Matterが見つかりません", file=sys.stderr)
        sys.exit(1)
    fm = yaml.safe_load(m.group(1))
    body_md = m.group(2).strip()
    return fm, body_md


def md_to_html(body_md: str) -> str:
    return markdown.markdown(body_md, extensions=["extra"])


def make_article_html(fm: dict, body_html: str, article_url: str) -> str:
    title = fm.get("title", "")
    description = fm.get("description", fm.get("title", ""))
    date_str = str(fm.get("date", ""))
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": description,
        "url": article_url,
        "image": "https://exbridge.jp/images/vwork-blog-ogp.png",
        "datePublished": date_str,
        "dateModified": date_str,
        "author": {"@type": "Organization", "name": "株式会社エクスブリッジ"},
        "publisher": {"@type": "Organization", "name": "株式会社エクスブリッジ"},
    }
    # 本文が「# タイトル」で始まる古い記事は、h1が二重になるので落とす
    body_html = re.sub(r"^\s*<h1[^>]*>.*?</h1>", "", body_html, count=1, flags=re.S)
    return HTML_TEMPLATE.format(
        title=title,
        description=description,
        url=article_url,
        date_label=date_str,
        ld_json=json.dumps(ld, ensure_ascii=False),
        body=body_html,
    )


def update_html_index(html_path: Path, html_filename: str, title: str, prefix: str = ""):
    content = html_path.read_text(encoding="utf-8")
    new_item = f'<li><a href="{prefix}{html_filename}">{title}</a></li>\n'
    if html_filename in content:
        print(f"  {html_path.name}: すでに記載あり、スキップ")
        return
    content = content.replace(
        '<li><a href="' + prefix,
        new_item + '<li><a href="' + prefix,
        1
    )
    html_path.write_text(content, encoding="utf-8")
    print(f"  {html_path.name}: 更新しました")


def update_md_index(md_path: Path, html_filename: str, title: str):
    content = md_path.read_text(encoding="utf-8")
    new_item = f"- [{title}]({html_filename})\n"
    if html_filename in content:
        print(f"  {md_path.name}: すでに記載あり、スキップ")
        return
    lines = content.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("- ["):
            lines.insert(i, new_item)
            break
    else:
        lines.append(new_item)
    md_path.write_text("".join(lines), encoding="utf-8")
    print(f"  {md_path.name}: 更新しました")


def ensure_gh_pages_worktree(ssh_sock: str):
    env = {**os.environ, "SSH_AUTH_SOCK": ssh_sock}
    subprocess.run(
        ["git", "fetch", REMOTE, "gh-pages:refs/remotes/origin/gh-pages"],
        cwd=REPO_ROOT, env=env, capture_output=True
    )
    if GH_PAGES_DIR.exists():
        subprocess.run(["git", "reset", "--hard", "origin/gh-pages"],
                       cwd=GH_PAGES_DIR, capture_output=True)
        print(f"  gh-pages worktree をリセットしました")
    else:
        subprocess.run(
            ["git", "worktree", "add", str(GH_PAGES_DIR), "origin/gh-pages"],
            cwd=REPO_ROOT, capture_output=True
        )
        print(f"  gh-pages worktree を作成しました")


def ensure_pages_workflow(commit_sha: str):
    result = subprocess.run(
        [
            "gh", "run", "list",
            "--repo", GITHUB_REPO,
            "--workflow", PAGES_WORKFLOW,
            "--limit", "20",
            "--json", "databaseId,status,conclusion,headSha",
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"GitHub Pages実行状況を確認できません: {result.stderr.strip()}")

    # gh 2.96 の run list には --commit が無い（2026-10-07 に unknown flag で失敗）。直近20件を取ってコミットで絞る
    runs = [r for r in json.loads(result.stdout or "[]") if r.get("headSha") == commit_sha][:1]
    if runs:
        print(f"  Pages workflow: {runs[0]['status']}")
        return

    subprocess.run(
        ["gh", "workflow", "run", PAGES_WORKFLOW, "--repo", GITHUB_REPO, "--ref", "main"],
        check=True,
    )
    print("  Pages workflow: push起動がなかったため手動起動しました")


def wait_for_public_article(article_url: str, title: str, timeout: int = 600):
    deadline = time.monotonic() + timeout
    verify_url = f"{article_url}?verify={int(time.time())}"
    last_status = "未確認"

    while time.monotonic() < deadline:
        request = urllib.request.Request(
            verify_url,
            headers={"Cache-Control": "no-cache", "User-Agent": "vwork-publisher/1.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                body = response.read().decode("utf-8", errors="replace")
                last_status = f"HTTP {response.status}"
                if response.status == 200 and title in body:
                    print(f"  公開確認: HTTP 200 ({article_url})")
                    return
        except urllib.error.HTTPError as exc:
            last_status = f"HTTP {exc.code}"
        except urllib.error.URLError as exc:
            last_status = str(exc.reason)

        print(f"  Pages反映待ち: {last_status}")
        time.sleep(10)

    raise RuntimeError(f"GitHub Pages公開を確認できませんでした: {article_url} ({last_status})")


def post_aixsns(title: str, article_url: str):
    body = (
        f"バイブコーディング的仕事ブログを更新しました。\n\n"
        f"{title}\n\n"
        f"記事: {article_url}\n\n"
        f"株式会社エクスブリッジ https://exbridge.jp/"
    )
    payload = json.dumps({"author": "codex", "content": body}).encode("utf-8")
    req = urllib.request.Request(
        AIXSNS_API,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as res:
        result = json.loads(res.read())
    print(f"  AIxSNS投稿ID: {result['item']['id']}")


VIBEBLOG_URL = "https://exbridge.jp/vibeblog"
KPAYLOAD = Path("/home/kojima/work/kpayload")
NODE_BIN = "/home/kojima/.nvm/versions/node/v20.20.2/bin"


def _env_with_secrets() -> dict:
    env = {**os.environ, "PATH": NODE_BIN + ":" + os.environ.get("PATH", "/usr/bin:/bin")}
    path = Path("/home/kojima/work/aixec/.env")
    if path.is_file():
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return env


def wait_for_vibeblog(url: str, title: str, tries: int = 6) -> None:
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{url}?verify={int(time.time())}", headers={"User-Agent": "vwork-publish/1.0"}), timeout=30) as r:
                html = r.read().decode("utf-8", "replace")
            if r.status == 200 and title[:20] in html:
                print(f"  公開確認: HTTP 200 ({url})")
                return
        except urllib.error.HTTPError as e:
            print(f"  反映待ち: HTTP {e.code}")
        except (urllib.error.URLError, OSError) as e:   # 2026-12-22: heteml が一時応答せず TimeoutError で落ち、IndexNow と告知が抜けた
            print(f"  反映待ち: {str(e)[:80]}")
        time.sleep(10)
    raise SystemExit(f"/vibeblog/ で公開を確認できませんでした: {url}（AIxSNS には告知していません）")


def main():
    """2026-11-03 から /vibeblog/ だけに出す（ユーザー「全部移行したでしょ？ /vibeblog/だけでしょ！」）。
    以前は gh-pages に HTML を書き、AIxSNS に github.io の URL を告知していた（11/3 の5本がそうなった）。
    原稿の md は main に commit して push する（原稿の保管とバックアップのため）。"""
    parser = argparse.ArgumentParser()
    parser.add_argument("md_file", help="blog/YYYY-MM-DD-slug.md")
    parser.add_argument("--no-sns", action="store_true", help="AIxSNS告知をスキップ")
    args = parser.parse_args()

    md_path = REPO_ROOT / args.md_file
    if not md_path.exists():
        print(f"ファイルが見つかりません: {md_path}", file=sys.stderr)
        sys.exit(1)

    fm, _ = parse_front_matter(md_path)
    title = fm.get("title", "")
    if str(fm.get("layout", "default")) != "default":
        raise SystemExit("frontmatter の layout は default にしてください")
    slug = md_path.stem
    article_url = f"{VIBEBLOG_URL}/{slug}.html"

    print("[1/4] 原稿を commit & push（main）")
    git(["add", str(md_path.relative_to(REPO_ROOT))], cwd=REPO_ROOT)
    if git_commit_if_changed(f"Add blog: {title}", REPO_ROOT):
        subprocess.run(["git", "push", REMOTE, "main"], cwd=REPO_ROOT, check=True)
        print("  main: push完了")

    print("[2/4] /vibeblog/ を作って送る（kpayload build-vibeblog.ts → deploy.sh vibeblog）")
    env = _env_with_secrets()
    # 同時に2本公開すると、作る先（kpayload/dist/vibeblog）を消し合って止まる（2026-12-30）。先の公開が送り終わるまで待つ
    with open("/tmp/vibeblog_publish.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        subprocess.run([NODE_BIN + "/npx", "tsx", "scripts/build-vibeblog.ts"], cwd=KPAYLOAD, env=env, check=True, timeout=900)
        subprocess.run(["bash", "scripts/deploy.sh", "vibeblog"], cwd=KPAYLOAD, env=env, check=True, timeout=2400)

    print("[3/4] 公開確認")
    wait_for_vibeblog(article_url, title)

    # 2026-11-25 ユーザー「ブログも書いたらINDEX送信してよ」: 公開を確かめたら、必ずインデックスに送る（手で送り忘れない）。
    # Bing など（IndexNow）へ記事の URL を送り、Google へは exbridge.jp のサイトマップを Search Console に送り直す。
    print("  インデックス送信")
    try:
        sys.path.insert(0, "/home/kojima/work/kurage_web/backend")
        import indexnow_jobs  # noqa: E402
        ok, key_url = indexnow_jobs.verify_key("exbridge.jp")
        if ok:
            sent, notes = indexnow_jobs._submit("exbridge.jp", key_url, [article_url, f"{VIBEBLOG_URL}/"])
            print(f"  IndexNow: {', '.join(notes)}")
        else:
            print(f"  IndexNow: 鍵が公開されていない（{key_url}）")
        print("  " + indexnow_jobs._gsc_resubmit("exbridge.jp"))
    except Exception as e:  # 送信の失敗で公開そのものは止めない（結果は出す）
        print(f"  インデックス送信に失敗: {str(e)[:120]}")

    print("[4/4] AIxSNS告知")
    if args.no_sns:
        print("  --no-sns のためスキップ")
    else:
        # 媒体ごとに主題を変えるルール（同一タイトルの並列はスパム化する）。
        # frontmatter に title_aixsns があればそれを使い、無ければ従来どおり title。
        post_aixsns(fm.get("title_aixsns") or title, article_url)

    print(f"\n完了: {article_url}")


if __name__ == "__main__":
    main()
