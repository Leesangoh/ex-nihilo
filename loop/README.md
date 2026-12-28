# The 70 second film

Seven shots with the timing, cameras and actions of "The Loop" by Figure, drawn with our robot in our hall. The original video is not in this repository.

## What moves how

| Robots | Motion |
|---|---|
| In front, handling the door, bowls and the glass, and the row that turns in shot C | Read from the film and replayed. Joints were marked by hand in single pictures, fitted to our robot, feet planted and hands put on the objects with inverse kinematics. No physics |
| Behind them in shots D, F, G | Simulated in MuJoCo. Arm, waist and height goals follow the film, legs keep balance with the trained controller |
| The crowd | Clips of simulated robots, repeated with shifts in time |

So this film shows a robot design and a scene. It does not show that a policy can do these jobs. For that see `../policies` and `../film`.

The robots are drawn 9 % larger (13 % in shot F) against the hall, which is the same as a kitchen that much smaller.

## Draw it

Needs Blender 4.5 and a GPU. One picture takes about 7 seconds on an L40S, all 1,683 about 3 hours.

```bash
cd loop && python ../film/get_textures.py
blender -b -P film.py -- D out --frames 0 228 1 --res 67 --spp 256 --bounce 5 --sky 1.3 --expo .62     # shot, folder, first, last, step
python tools/temporal.py out steady D 3                                                                # averages the hall over neighbouring pictures
```

Shots and their number of pictures: A 236, B 232, C 244, D 229, E 461, F 128, G 153.

## Files

| File | Content |
|---|---|
| `film.py` | hall, kitchens, robots, suit, light, cameras |
| `cams_all.json` | camera path and focal length of every picture |
| `actors_*.npz` | foreground robots and what they hold |
| `film_*.npz` | simulated robots |
| `motion/` | from marked joints to robot motion, contacts, simulation of the background |
| `pose/` | body pose from pictures, for the background robots |
| `cameras/` | camera paths from the picture with COLMAP, then fitted to the grid of kitchens |
| `tools/` | steadying and the side by side picture |

`motion`, `pose` and `cameras` are working scripts. They need the original video, which you must get yourself, and paths starting with `WORK/` must be changed to your own folder.
