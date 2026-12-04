#!/usr/bin/env bash
# 每日 Meta deterministic pipeline（零模型依賴）
#   用法: ./scripts/daily_pipeline.sh YYYYMMDD [--force]
#   流程: fetch/parse -> analysis -> report -> (寫入 predictions/reflections/daily memory)
#   守門:
#     - report_generic.py 會比對當日與前一日解析結果的 md5；相同即中止（Limitless 未翻版）
#     - 已存在的報告檔需 --force 才覆寫
#     - 本腳本不發 Discord、不碰 cron 排程
set -euo pipefail
WS="${PTCGP_WS:-/home/amr/.openclaw/workspace-celesteela}"
cd "$WS"
D="${1:?usage: daily_pipeline.sh YYYYMMDD [--force]}"
shift || true
FORCE="${1:-}"

echo "=== [1/4] fetch + parse: $D ==="
python3 scripts/meta_fetch_parse.py "$D"

echo "=== [2/4] analysis: $D ==="
python3 scripts/analysis_generic.py "$D" > /dev/null
echo "wrote memory/analysis_$D.txt"

echo "=== [3/4] report: $D ==="
python3 scripts/report_generic.py "$D" $FORCE

echo "=== [4/4] done ==="
ls -la "memory/ptcgp_meta_discord_$D.md"
