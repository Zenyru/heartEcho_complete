# HeartEcho exhibition film (60 s)

Source for the 3D film. Everything is made by code: Blender (Cycles) for the 3D, Python for titles and grade, FFmpeg for joining.

- `film/shots.py`: the eight shots. `world.py` builds the room, student and hand; `lib.py` the band and its materials.
- `film/art.py`: phone, laptop, notes and band screens.
- `film/audio.py`: the soundtrack (tracks from `public/music`, unedited, plus sound effects).
- `film/comp.py`: titles, sensor labels, glow, colour grade.
- `film/fetch.py`: downloads the free (CC0) Poly Haven props and textures.
- `film/render.sh` then `film/join.sh`: render all frames, then assemble the film. Rendering skips finished frames.

The scripts expect one working folder, set as `S` at the top of each file. Change it to your own folder.
Human models come from Blender Studio's Human Base Meshes bundle (v1.4.1).
