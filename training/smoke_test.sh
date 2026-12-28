#!/usr/bin/env bash
# 2 minutes of training, then resume, export and a short evaluation. It checks the installation, not the walking.
# The first start on a new machine also compiles the GPU code, a few minutes more.
#   bash start.sh --smoke             in the background, with the check that the GPU is free
#   ENGINE=cpu bash smoke_test.sh     without a GPU
set -euo pipefail
cd "$(dirname "$0")"; . ./env.sh
E=${ENGINE:-warp}; RUN=${RUN:-runs/smoke_$(date +%m%d_%H%M%S)}; MIN=${MINUTES:-2}; mkdir -p "$RUN"; W=
if [ "$E" = cpu ]; then N=${ENVS:-128}; X="hidden=256,128,128"; TR=4; else N=${ENVS:-4096}; X=""; TR=32; fi
export WALK_ONE_LOG=1
echo "1/5 robot model"; "$PY" robot/build_model.py | tail -1
[ "$E" = cpu ] || { echo "GPU engine against ordinary MuJoCo (compiles on the first start, a few minutes)"; "$PY" check_engine.py | grep -E "engine check|ENGINE|STOP|NOTE"; }
echo "2/5 one iteration"; T0=$(date +%s); "$PY" train.py --engine "$E" --run "$RUN" --minutes 0.001 --set envs="$N" $X | tail -1; [ -e "$RUN/latest.pt" ]; echo "took $(($(date +%s)-T0)) s"
echo "3/5 resume, training for $MIN minutes, $N robots"
if [ "$E" != cpu ]; then (while sleep 3; do nvidia-smi -i "${CUDA_VISIBLE_DEVICES:-0}" --query-gpu=memory.used --format=csv,noheader,nounits; done > "$RUN/gpu_mem.txt") & W=$!; trap 'kill $W 2>/dev/null || true' EXIT; fi
"$PY" train.py --engine "$E" --run "$RUN" --minutes "$MIN"
[ -z "$W" ] || { kill $W 2>/dev/null || true; echo "most GPU memory in use during the run: $(sort -n "$RUN/gpu_mem.txt" | tail -1) MiB"; }
echo "4/5 export"; "$PY" export_onnx.py --ckpt "$RUN/latest.pt" --out "$RUN/walk.onnx"
echo "5/5 evaluation (falls are normal after 2 minutes)"; "$PY" eval.py --engine "$E" --ckpt "$RUN/latest.pt" --trials $TR --test mild --out "$RUN/eval.json" --video "$RUN/smoke.mp4" --video-cases stand "forward 0.3" "forward 0.6"
"$PY" - "$RUN" <<'P'
import csv, sys
r = list(csv.DictReader(open(sys.argv[1] + "/log.csv"))); s = sorted(int(x["steps_per_s"]) for x in r)[len(r) // 2]
n = int(r[-1]["steps"]) / int(r[-1]["iter"]); print(f"SMOKE TEST PASSED. {s} steps/s in the middle of the run; 3000 iterations of this size would take about {3000*n/s/3600:.1f} hours")
P
