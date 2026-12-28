#!/usr/bin/env bash
# Started by start.sh, not by hand: training, then export and evaluation when the training is complete.
set -uo pipefail
cd "$(dirname "$0")"; . ./env.sh; RUN=$1; shift
trap 'STOPPED=1' TERM INT; STOPPED=
echo "# $(date '+%F %T') $(hostname) GPU ${CUDA_VISIBLE_DEVICES:-?}: $(nvidia-smi -i "${CUDA_VISIBLE_DEVICES:-0}" --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>/dev/null)"
if [ "${1:-}" = --smoke ]; then RUN=$RUN bash smoke_test.sh; C=$?; echo "# $(date '+%F %T') smoke test ended, code $C"; exit $C; fi
COLD=${COLD:-72}; G=${CUDA_VISIBLE_DEVICES:-0}; temp() { nvidia-smi -i "${G%%,*}" --query-gpu=temperature.gpu,power.draw,clocks.sm --format=csv,noheader,nounits; }
while :; do
  WALK_ONE_LOG=1 "$PY" train.py --run "$RUN" "$@"; C=$?
  [ $C -eq 75 ] && [ -z "$STOPPED" ] || break
  T0=$SECONDS                                       # card too hot: let go of it, wait, go on from the checkpoint
  while [ -z "$STOPPED" ]; do
    IFS=', ' read -r t p c < <(temp); echo "$(date '+%F %T'),$t.0,$p,$c,0,1," >> "$RUN/temperature_0.csv"
    [ "$t" -gt "$COLD" ] || break; sleep 5
  done
  echo "# cooled to $t C in $((SECONDS-T0)) s"; [ -z "$STOPPED" ] || break
done
if [ -z "$STOPPED" ] && [ $C -eq 0 ] && [ -e "$RUN/DONE" ]; then
  if grep -q '"task": "whole"' "$RUN"/run_*.json 2>/dev/null; then "$PY" whole_cup.py --body runs/body1/latest.pt --job "$("$PY" -c "import glob,json;print(json.load(open(sorted(glob.glob('$RUN/run_*.json'))[-1]))['cfg']['job'])")" --cup "$RUN/latest.pt" --trials 512 --jobs 16 --out "$RUN/eval.json" 2>&1 | grep placed; C=$?; echo "# $(date '+%F %T') job ended, code $C"; exit $C; fi
  if grep -q '"task": "cup"' "$RUN"/run_*.json 2>/dev/null; then "$PY" eval_cup.py --ckpt "$RUN/latest.pt" --out "$RUN/eval.json"; C=$?; echo "# $(date '+%F %T') job ended, code $C"; exit $C; fi
  if grep -q '"task": "body"' "$RUN"/run_*.json 2>/dev/null; then "$PY" eval_body.py --ckpt "$RUN/latest.pt" --out "$RUN/eval.json"; C=$?; echo "# $(date '+%F %T') job ended, code $C"; exit $C; fi
  "$PY" export_onnx.py --ckpt "$RUN/latest.pt" --out "$RUN/walk.onnx"
  "$PY" eval.py --ckpt "$RUN/latest.pt" --out "$RUN/eval.json" --video "$RUN/walk.mp4"; C=$?
fi
echo "# $(date '+%F %T') job ended, code $C"; exit $C
