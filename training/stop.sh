#!/usr/bin/env bash
# Stop only the job that start.sh of this folder started. It saves a checkpoint first; bash start.sh NAME goes on from there.
cd "$(dirname "$0")"; . ./env.sh
bash status.sh --quiet || { echo "nothing of ours is running, nothing was stopped"; exit 0; }
read -r PID RUN _ < run.pid
kill -TERM -- "-$PID"; echo "asked process group $PID ($RUN) to save and stop"
for i in $(seq 90); do kill -0 "$PID" 2>/dev/null || { echo "stopped"; tail -3 "$RUN/log.txt"; exit 0; }; sleep 1; done
echo "still running after 90 s. Look with bash status.sh, or force it with: kill -KILL -- -$PID"; exit 1
