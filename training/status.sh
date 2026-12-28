#!/usr/bin/env bash
# Is our job running? Shows the last lines of its log. --quiet only answers by exit code.
cd "$(dirname "$0")"; . ./env.sh
[ -e run.pid ] || { [ "${1:-}" = --quiet ] || echo "nothing was started here"; exit 1; }
read -r PID RUN SINCE < run.pid; OURS=
# a process number can be given out again after a restart, so the process must also be job.sh of this very folder
if [ -r "/proc/$PID/cmdline" ] && tr '\0' ' ' < "/proc/$PID/cmdline" | grep -qF "$ROOT/job.sh $RUN" && [ -O "/proc/$PID" ]; then OURS=1; fi
[ "${1:-}" = --quiet ] && { [ -n "$OURS" ]; exit; }
[ -n "$OURS" ] && echo "RUNNING: process $PID, $RUN, since $SINCE" || echo "NOT RUNNING. last run: $RUN, started $SINCE"
tail -n "${LINES_SHOWN:-8}" "$RUN/log.txt"
nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu,temperature.gpu --format=csv,noheader 2>/dev/null
echo "folder $(folder_gb) GB, $(free_gb) GB free on this disk"
[ -n "$OURS" ]
