# read by every script: keeps downloads, caches, temporary files and compiled GPU code inside this folder
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
L="$ROOT/.local"; mkdir -p "$L/tmp" "$ROOT/runs"
export UV_CACHE_DIR="$L/uv-cache" UV_PYTHON_INSTALL_DIR="$L/python" UV_PYTHON_BIN_DIR="$L/bin" UV_TOOL_DIR="$L/tools" UV_NO_CONFIG=1 UV_PYTHON_PREFERENCE=only-managed UV_LINK_MODE=copy
export TMPDIR="$L/tmp" XDG_CACHE_HOME="$L/cache" WARP_CACHE_PATH="$L/warp" CUDA_CACHE_PATH="$L/cuda" TORCH_HOME="$L/torch" __GL_SHADER_DISK_CACHE_PATH="$L/gl"
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=4 CUDA_DEVICE_ORDER=PCI_BUS_ID MUJOCO_GL="${MUJOCO_GL:-egl}"
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV IMAGEIO_FFMPEG_EXE
PY="$ROOT/venv/bin/python"; MAX_GB=${MAX_GB:-15}
folder_gb() { du -s --block-size=1M "$ROOT" | awk '{printf "%.1f", $1/1024}'; }
free_gb() { df --output=avail --block-size=1M "$ROOT" | tail -1 | awk '{printf "%d", $1/1024}'; }
