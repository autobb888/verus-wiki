#!/bin/bash
# Runs every re-check script in order against the VRSCTEST node. converters.py goes last.
# Transcripts: $RECHECK_OUT, or audit/recheck/out/<UTC date>. Pass/fail lines: <that folder>/summary.log
cd "$(dirname "$0")/../.." || exit 1
OUT="${RECHECK_OUT:-audit/recheck/out/$(date -u +%Y-%m-%d)}"
export RECHECK_OUT="$(mkdir -p "$OUT" && cd "$OUT" && pwd)"
LOG="$RECHECK_OUT/summary.log"
for s in quick_a quick_b flow_offers flow_revoke_recover flow_content_map flow_unlock_delay converters; do
  echo "=== $s start $(date -u +%H:%M:%S)" | tee -a "$LOG"
  python3 -u "audit/recheck/$s.py" 2>&1 | grep -E '^(PASS|FAIL|FLOW|VERDICT|RESULT|waiting|refusing|decoded|Traceback|[A-Za-z]+Error)' | cut -c1-300 | tee -a "$LOG"
  echo "=== $s end $(date -u +%H:%M:%S)" | tee -a "$LOG"
done
echo "PASS: $(grep -c '^PASS' "$LOG")  FAIL: $(grep -c '^FAIL' "$LOG")" | tee -a "$LOG"
