#!/bin/bash
# 重い方法（Docling・PaddleOCR・OCRmyPDF）の秒数だけを、ほかの計測が終わってから取り直す。CPU のみ。
#   bash retime_heavy.sh
# 出力: results/retime.log（エンジンの秒数と、そのときの負荷）。読み取りの結果は results/retime/ に置く。
HERE="$(cd "$(dirname "$0")" && pwd)"; KOCR="$(cd "$HERE/../../../kocrwork" && pwd)"
export CUDA_VISIBLE_DEVICES=""
S="$HERE/samples"; R="$HERE/results"; mkdir -p "$R/retime"
for i in $(seq 1 96); do   # 同じマシンで動いている別の計測（docling-measure）が終わるのを最大8分待つ
  ps -eo args | grep -q "^\.venv/bin/python .*docling-measure/" || break
  sleep 5
done
: > "$R/retime.log"
for job in "order_digital.pdf docling" "hokoku.pdf docling" "order_scan.pdf paddleocr" "order_scan.pdf ocrmypdf" "order_scan.pdf docling"; do
  set -- $job
  load=$(cut -d' ' -f1 /proc/loadavg)
  t0=$(date +%s.%N)
  (cd "$KOCR" && .venv/bin/python -m kocrwork "$S/$1" --engine "$2" --llm none --json) > "$R/retime/${1%.pdf}.$2.json" 2>/dev/null
  wall=$(echo "$(date +%s.%N) - $t0" | bc)
  eng=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['ocr']['seconds'])" "$R/retime/${1%.pdf}.$2.json")
  echo "$1 $2 engine=${eng}秒 wall=${wall}秒 load_before=$load" >> "$R/retime.log"
done
