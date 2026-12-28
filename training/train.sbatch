#!/usr/bin/env bash
# For a Slurm cluster only. On a single machine use start.sh.
#   sbatch --partition=NAME --gres=gpu:1 train.sbatch runs/walk1
#   sbatch --partition=NAME --gres=gpu:4 train.sbatch runs/walk1 --set push=0.8 iters=5000      (settings after the run folder)
#   SMOKE=1 sbatch --partition=NAME --gres=gpu:1 --time=00:20:00 train.sbatch                    (2 minute test)
# Submitting the same line again goes on from the last checkpoint. With REQUEUE=1 in front, the job puts itself back
# in the queue when its time runs out, until the training is finished.
#SBATCH --job-name=walk
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --signal=B:TERM@180
#SBATCH --open-mode=append
#SBATCH --output=slurm-%j.txt
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:-$(dirname "$0")}"; . ./env.sh
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
if [ -n "${SMOKE:-}" ]; then exec bash smoke_test.sh; fi
RUN=${1:-runs/walk1}; shift || true
GPUS=$(nvidia-smi -L | wc -l)
echo "$(date) host $(hostname), $GPUS GPU(s), run folder $RUN"
"$PY" -m torch.distributed.run --standalone --nproc-per-node="$GPUS" train.py --run "$RUN" --max-temp 0 "$@" &   # the pause for a hot card is in job.sh only
CHILD=$!; TIMEUP=
trap 'TIMEUP=1; kill -TERM $CHILD 2>/dev/null' TERM USR1
wait $CHILD; CODE=$?
while kill -0 $CHILD 2>/dev/null; do wait $CHILD; CODE=$?; done
if [ -n "$TIMEUP" ] && [ -n "${REQUEUE:-}" ] && [ ! -e "$RUN/DONE" ]; then echo "time is up, back into the queue"; scontrol requeue "$SLURM_JOB_ID"; exit 0; fi
if [ -e "$RUN/DONE" ]; then "$PY" export_onnx.py --ckpt "$RUN/latest.pt" --out "$RUN/walk.onnx"; "$PY" eval.py --ckpt "$RUN/latest.pt" --out "$RUN/eval.json" | tee "$RUN/eval.txt"; fi
echo "$(date) end, code $CODE"; exit $CODE
