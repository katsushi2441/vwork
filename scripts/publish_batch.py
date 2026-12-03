#!/usr/bin/env python3
"""複数の vibeblog 記事をまとめて公開する（2026-12-03）。publish.py と同じことを、作る・送るは1回だけにして行う。
publish.py を記事ごとに回すと、build-vibeblog と FTP の送信が本数分くり返され、heteml が短時間の接続の重なりで遮断する（reference_heteml_ftp_block）。
  /usr/bin/python3 scripts/publish_batch.py blog/a.md blog/b.md ... [--no-sns]
やること: 原稿を commit & push → build-vibeblog・deploy.sh vibeblog を1回 → 記事ごとに 公開確認・IndexNow・AIxSNS 告知（20秒あける）
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import publish as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md_files", nargs="+")
    ap.add_argument("--no-sns", action="store_true")
    a = ap.parse_args()
    items = []
    for f in a.md_files:
        p = P.REPO_ROOT / f
        if not p.exists():
            sys.exit(f"ファイルが見つかりません: {p}")
        fm, _ = P.parse_front_matter(p)
        if str(fm.get("layout", "default")) != "default":
            sys.exit(f"{f}: layout は default に")
        items.append((p, fm, f"{P.VIBEBLOG_URL}/{p.stem}.html"))

    print(f"[1/3] 原稿 {len(items)}本を commit & push（main）")
    for p, _, _ in items:
        P.git(["add", str(p.relative_to(P.REPO_ROOT))], cwd=P.REPO_ROOT)
    if P.git_commit_if_changed(f"Add blog: {len(items)}本", P.REPO_ROOT):
        subprocess.run(["git", "push", P.REMOTE, "main"], cwd=P.REPO_ROOT, check=True)

    print("[2/3] /vibeblog/ を作って送る（1回）")
    env = P._env_with_secrets()
    subprocess.run([P.NODE_BIN + "/npx", "tsx", "scripts/build-vibeblog.ts"], cwd=P.KPAYLOAD, env=env, check=True, timeout=900)
    subprocess.run(["bash", "scripts/deploy.sh", "vibeblog"], cwd=P.KPAYLOAD, env=env, check=True, timeout=2400)

    print("[3/3] 記事ごとに 公開確認・インデックス・告知")
    sys.path.insert(0, "/home/kojima/work/kurage_web/backend")
    import indexnow_jobs  # noqa: E402
    ok, key_url = indexnow_jobs.verify_key("exbridge.jp")
    urls = []
    for i, (p, fm, url) in enumerate(items):
        P.wait_for_vibeblog(url, fm.get("title", ""))
        urls.append(url)
        if not a.no_sns:
            if i:
                time.sleep(20)
            P.post_aixsns(fm.get("title_aixsns") or fm.get("title", ""), url)
    if ok:
        sent, notes = indexnow_jobs._submit("exbridge.jp", key_url, urls + [f"{P.VIBEBLOG_URL}/"])
        print(f"  IndexNow: {', '.join(notes)}")
    else:
        print(f"  IndexNow: 鍵が公開されていない（{key_url}）")
    print("  " + indexnow_jobs._gsc_resubmit("exbridge.jp"))
    print("完了:")
    for u in urls:
        print("  " + u)


if __name__ == "__main__":
    main()
