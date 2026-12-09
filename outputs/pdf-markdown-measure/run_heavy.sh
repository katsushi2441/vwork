#!/bin/bash
# Docling・PaddleOCR・OCRmyPDF を、Kurage OCR Work の環境（kocrwork/.venv）で動かす。CPU のみ。
#   bash run_heavy.sh
# kocrwork のコードは変えず、コマンド（python -m kocrwork）を呼ぶだけ。稼働中のサービスには触らない。
# 出力: results/<見本>.<エンジン>.kocrwork.json（--json の全文）と .stderr、OCRmyPDF は samples/order_scan_ocr.pdf
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
KOCR="$(cd "$HERE/../../../kocrwork" && pwd)"
export CUDA_VISIBLE_DEVICES=""          # GPU を使わない
S="$HERE/samples"; R="$HERE/results"

run() {  # run <見本.pdf> <エンジン>
  local name="${1%.pdf}" eng="$2"
  local t0=$(date +%s.%N)
  (cd "$KOCR" && .venv/bin/python -m kocrwork "$S/$1" --engine "$eng" --llm none --json) \
    > "$R/$name.$eng.kocrwork.json" 2> "$R/$name.$eng.kocrwork.stderr"
  local rc=$?
  echo "$1 $eng rc=$rc wall=$(echo "$(date +%s.%N) - $t0" | bc)秒" | tee -a "$R/run_heavy.log"
}

: > "$R/run_heavy.log"
run order_digital.pdf docling
run hokoku.pdf docling
run order_scan.pdf docling
run order_scan.pdf paddleocr
run order_scan.pdf ocrmypdf

# OCRmyPDF で文字の層を足した PDF を作る（オプションは Kurage OCR Work の ocrmypdf エンジンと同じ）
t0=$(date +%s.%N)
TESSDATA_PREFIX="$KOCR/tessdata" OMP_THREAD_LIMIT=4 "$KOCR/.venv/bin/ocrmypdf" -l jpn+eng --force-ocr --deskew \
  --sidecar "$R/order_scan_ocr.sidecar.txt" --output-type pdf --optimize 0 -q "$S/order_scan.pdf" "$S/order_scan_ocr.pdf"
echo "ocrmypdf direct rc=$? wall=$(echo "$(date +%s.%N) - $t0" | bc)秒" | tee -a "$R/run_heavy.log"
