#!/usr/bin/env python3
"""2026-12-27 製品・新規事業シリーズの紹介記事の題名を、検索されている語から始まる形に直す（利用者指示）。
表は scripts/retitle_20261227.tsv（slug・head_keyword・og_stat・title・seo_title。「=」は今のまま）。
語はキーワードプランナー（日本・Google 検索）の月間検索数で選んだ。直近90日にクリックのあった記事は対象外。
  python3 scripts/retitle_20261227.py [--dry-run]"""
import re, sys
from pathlib import Path
B = Path(__file__).resolve().parent.parent / "blog"
dry = "--dry-run" in sys.argv
def q(v): return '"' + v.replace('\\', '\\\\').replace('"', '\\"') + '"'
n = 0
for line in (Path(__file__).with_suffix(".tsv")).read_text().splitlines()[1:]:
    slug, hk, og, title, seo = line.split("\t")
    p = B / f"{slug}.md"; t = p.read_text()
    end = t.index("\n---", 3); fm, body = t[:end], t[end:]
    for key, val in (("head_keyword", hk), ("og_stat", og), ("title", title), ("seo_title", seo)):
        if val == "=": continue
        pat = re.compile(rf'^{key}:.*$', re.M)
        if pat.search(fm): fm = pat.sub(lambda m: f"{key}: {q(val)}", fm, count=1)
        else: fm += f"\n{key}: {q(val)}"
    if fm + body != t:
        n += 1
        if not dry: p.write_text(fm + body)
print("書き換え", n, "本", "(dry-run)" if dry else "")
