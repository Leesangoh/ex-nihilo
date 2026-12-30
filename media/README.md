# The moving pictures in the main README

| Script | What it does |
|---|---|
| `step2npz.py` | reads a STEP file and saves every part with its name, colour and place |
| `stress2npz.py` | reads finished strength tests: surface, movement, stress |
| `handfk.py`, `reach.py`, `pinch.py` | joint angles of the hand scenes. `reach.py` searches for the poses in which the thumb pad meets a fingertip |
| `studio.py` | draws the scenes in Blender 4.5: `blender -b -P studio.py -- motor_build out 960 540 128 1` |
| `webp.py` | puts the pictures on a background, adds labels, saves WebP |
| `cover_render.py` | the robot with covers and with clear covers, drawn in Blender's Python module (`pip install bpy`) from the exported model |
| `cover.py`, `anatomy.py` | put type and labels on these pictures: the cover, and the map of the motors |

These are working scripts. `WORK/` stands for the folder they were run in.
