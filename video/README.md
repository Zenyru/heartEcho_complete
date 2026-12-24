# HeartEcho exhibition film (60 s)

Source for the 3D film. Everything is made by code: Blender (Cycles) for the 3D, Python for titles and grade, FFmpeg for joining.

- `film/shots2.py`: the film. Every shot, its timing and its camera move (150 BPM, 12 frames per beat). It reuses parts of `shots.py` (version 1).
- `film/world.py`: the room, student and hand. `lib.py`: the band. `parts.py`: circuit boards, chips, battery and sensor detail.
- `film/art.py`: phone, laptop, notes and band screens.
- `film/audio2.py`: the soundtrack. Electronic opening made in code, then tracks from `public/music`, unedited. It reuses sounds from `audio.py`.
- `film/comp2.py`: titles, beat effects, glow, colour grade. It reuses parts of `comp.py`.
- `film/fetch.py`: downloads the free (CC0) Poly Haven props and textures.
- `film/render2.sh` then `film/join2.sh`: render all frames, then assemble the film. Rendering skips finished frames.

The small chips, copper lines and labels on the circuit boards are decorative, not an exact copy of the real hardware.

The scripts expect one working folder, set as `S` at the top of each file. Change it to your own folder.
Human models come from Blender Studio's Human Base Meshes bundle (v1.4.1).
