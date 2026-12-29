# Third-party software and data

## In this repository

| File | From | Licence |
|---|---|---|
| `web/mujoco.js`, `web/mujoco.wasm` | MuJoCo 4.2.0, Google DeepMind, built for the browser | Apache-2.0 |
| symbols and footprints inside `hardware/electronics/boards/*.kicad_*` | KiCad libraries | CC-BY-SA 4.0 with an exception: a design that uses them may have any licence |

Everything else was written or designed for this project. No motion capture data (AMASS or other) is used for training.

## Measured from a video

Camera paths (`loop/cams_all.json`) and the motion in `loop/actors_*.npz` and `loop/film_*.npz` follow the public video "The Loop" by Figure. The video itself and pictures from it are not included. Whoever publishes or reuses these files should check the rights first.

## Installed by `training/setup.sh`

| package | version | licence | used for |
|---|---|---|---|
| MuJoCo | 4.2.0 | Apache-2.0 | physics, rendering |
| mujoco-warp | 4.2.0 | Apache-2.0 | physics on the GPU |
| warp-lang (NVIDIA Warp) | 1.20.1 (CUDA 12 build) | Apache-2.0 | GPU kernels |
| PyTorch | 2.14.1 (CUDA 12.6 build) | BSD-3-Clause | networks, learning |
| NumPy | 2.5.5 | BSD-3-Clause | arrays |
| ONNX, onnxscript | 1.24.0, 0.7.2 | Apache-2.0, MIT | export |
| ONNX Runtime | 1.32.0 | MIT | checking the export |
| imageio, imageio-ffmpeg | 2.39.0, 0.8.2 | BSD-2-Clause | mp4; the ffmpeg program that comes with it has its own GPL/LGPL licence and is not redistributed here |
| Pillow | 13.0.0 | MIT-CMU | captions in the video |

uv 0.14.0 (Apache-2.0 or MIT) and its Python 3.12 build (PSF licence) are downloaded by `setup.sh`. All packages with checksums: `requirements.lock`.

The PyTorch GPU wheels bring NVIDIA CUDA libraries under NVIDIA's own licence.

## Used to make the films, not included

| What | Licence |
|---|---|
| Blender 4.5 | GPL-3.0 |
| Poly Haven textures | CC0 |
| three.js 0.187 (loaded by the web page) | MIT |
| COLMAP / pycolmap, OpenCV, SciPy | BSD-3-Clause, Apache-2.0, BSD-3-Clause |
| YOLO11 pose (Ultralytics), called by `loop/pose/det.py` | AGPL-3.0 |
| ffmpeg | LGPL or GPL |

## Used for the electronics, not included

| What | Licence |
|---|---|
| KiCad (`kicad-cli`, `pcbnew`), board rule check, order files, pictures | GPL-3.0 |
| ngspice, circuit simulation | BSD-3-Clause |
| GNU Arm compiler | GPL-3.0 with exception |
| CMSIS headers from Arm and ST for the STM32G4, needed to compile `firmware/joint_drive/target` | Apache-2.0 |
| Shapely | BSD-3-Clause |
