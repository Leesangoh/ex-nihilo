# Film

Every robot in the film moves by physics and its trained controllers. Only goals and cameras are scripted.

| File | Content |
|---|---|
| `cup_motion.*`, `plate_motion.*` | 25 robots each, recorded with `training/film_cup.py`. Only successful trials were kept (about 2 of 200 cup trials and 1 of 15 plate trials fail) |
| `motion.*` | robots that walk or stand, recorded with `act_loop.mjs` |
| `film_loop.py` | the hall, materials, cameras and rendering for Blender 4.5 |

```bash
python get_textures.py
blender -b -P film_loop.py -- low_32 frames --cup 32 --start 212 --spp 56        # one shot, frame by frame
```

Shots: `open`, `wall`, `row`, `walk`, `grab_N`, `hands_N` (cup kitchens), `low_N` (plate kitchens). N is the kitchen, 21 takes a cup and 32 a plate.

The close shot of the plate going into the rack was rendered from the motion files here. In the other shots the plate kitchens come from an earlier recording of the same network, before the rule that calms the hand after letting go. In the background a hand can be seen leaving a plate fast.
