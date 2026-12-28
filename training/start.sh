#!/usr/bin/env bash
# Start in the background on a machine without Slurm. It goes on after you log out.
#   bash start.sh --smoke                         2 minute test
#   bash start.sh walk1                           training into runs/walk1; the same line again goes on from the last checkpoint
#   bash start.sh walk1 --set envs=8192 iters=5000
#   GPU=1 bash start.sh walk1                     another card (default 0)
# It refuses to start when the card is in use, when something of ours already runs, or when the disk is tight.
set -euo pipefail
cd "$(dirname "$0")"; . ./env.sh
[ $# -ge 1 ] || { sed -n 2,8p "$0"; exit 1; }
NAME=$1; shift
[ "$NAME" = --smoke ] && NAME=smoke_$(date +%m%d_%H%M%S) && set -- --smoke
[[ "$NAME" =~ ^[A-Za-z0-9_.-]+$ && "$NAME" != -* ]] || { echo "STOP: a run name is letters, digits, _ . - only"; exit 1; }
[ -x "$PY" ] || { echo "STOP: run bash setup.sh first"; exit 1; }
if [ -e run.pid ] && bash status.sh --quiet; then echo "STOP: already running: $(cat run.pid). See bash status.sh, or bash stop.sh"; exit 1; fi
export CUDA_VISIBLE_DEVICES=${GPU:-0}
APPS=$(nvidia-smi -i "$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid,used_memory,process_name --format=csv,noheader) || { echo "STOP: nvidia-smi failed"; exit 1; }
USED=$(nvidia-smi -i "$CUDA_VISIBLE_DEVICES" --query-gpu=memory.used --format=csv,noheader,nounits)
if [ -n "$APPS" ] || [ "$USED" -gt 1500 ]; then echo "STOP: GPU $CUDA_VISIBLE_DEVICES is in use ($USED MiB). Nothing was started."; echo "$APPS"; exit 1; fi
[ "$(free_gb)" -ge 5 ] || { echo "STOP: only $(free_gb) GB free on this disk"; exit 1; }
awk -v a="$(folder_gb)" -v b="$MAX_GB" 'BEGIN{exit !(a<b)}' || { echo "STOP: this folder holds $(folder_gb) GB, the limit is $MAX_GB GB (MAX_GB)"; exit 1; }
RUN=runs/$NAME; mkdir -p "$RUN"
setsid nohup bash "$ROOT/job.sh" "$RUN" "$@" >> "$RUN/log.txt" 2>&1 < /dev/null &
PID=$!; sleep 1
echo "$PID $RUN $(date '+%F %T')" > run.pid
kill -0 "$PID" 2>/dev/null || { echo "STOP: it ended at once"; tail -5 "$RUN/log.txt"; exit 1; }
echo "started, process $PID, GPU $CUDA_VISIBLE_DEVICES. log: $RUN/log.txt    look: bash status.sh    stop: bash stop.sh"
