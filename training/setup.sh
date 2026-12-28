#!/usr/bin/env bash
# One time. Needs internet (github.com, pypi.org, download.pytorch.org), no root rights and no system Python.
#   bash setup.sh
# Everything lands in this folder: uv, Python 3.12, the packages (CUDA 12.6 builds) and all caches. Remove the folder and it is gone.
# Runs on glibc 2.28 or newer (Ubuntu 20.04 has 2.31) with an NVIDIA driver that supports CUDA 12 (tested on 570).
set -euo pipefail
cd "$(dirname "$0")"; . ./env.sh
[ "$(uname -m)" = x86_64 ] || { echo "this package is for x86_64 Linux"; exit 1; }
if [ ! -x venv/bin/python ] && [ "$(free_gb)" -lt 20 ]; then echo "STOP: only $(free_gb) GB free here, the install needs up to 15 GB for a moment"; exit 1; fi
UV="$L/bin/uv"; V=0.14.0; SUM=faea6f7a44be208b108a0356a889cad02491e558920276c8622cf8c9d2caca08
if [ ! -x "$UV" ]; then
  echo "1/4 uv $V"; mkdir -p "$L/bin"; F="$L/tmp/uv.tgz"; U="https://github.com/astral-sh/uv/releases/download/$V/uv-x86_64-unknown-linux-musl.tar.gz"
  if command -v curl >/dev/null; then curl -fsSL --retry 3 -o "$F" "$U"; else wget -q -O "$F" "$U"; fi
  echo "$SUM  $F" | sha256sum -c --quiet || { echo "STOP: the uv download does not match its checksum"; exit 1; }
  tar -xzf "$F" -C "$L/bin" --strip-components=1; rm -f "$F"
fi
echo "2/4 Python 3.12"; "$UV" python install 3.12 --no-bin
[ -x venv/bin/python ] || "$UV" venv --python 3.12 venv
echo "3/4 packages, exact versions with checksums (about 3 GB to download)"; "$UV" pip install --python venv/bin/python --require-hashes --only-binary :all: -r requirements.lock
rm -rf "$UV_CACHE_DIR"
echo "4/4 robot model and a first look"; "$PY" robot/build_model.py | tail -1
"$PY" - <<'P'
import platform, torch, mujoco, mujoco_warp, warp
print("python", platform.python_version(), "torch", torch.__version__, "mujoco", mujoco.__version__, "mujoco-warp", mujoco_warp.__version__, "warp", warp.__version__)
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "NOT VISIBLE to PyTorch")
try:
    r = mujoco.Renderer(mujoco.MjModel.from_xml_path("robot/walk.xml"), 64, 64); r.close(); print("rendering without a screen: works")
except Exception as e: print("rendering without a screen: NOT available here (", str(e).splitlines()[0][:80], "). Training is not affected; eval.py then saves the motion for rendering elsewhere")
import imageio_ffmpeg; print("ffmpeg:", imageio_ffmpeg.get_ffmpeg_version(), "(inside the venv)")
P
echo "SETUP DONE. folder now $(folder_gb) GB, $(free_gb) GB free on this disk. next: bash start.sh --smoke"
