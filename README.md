# ASTRA...ASTARTES

**OpenAI Astra 6.3**

**The demoscene is back.**

In the 1990s, you could trade a floppy disk with a friend, run a program, and watch a world unfold to music. *ASTRA...ASTARTES* brings that idea back for 18 seconds in 4K.

A blue-armoured giant walks through acid rain under a burning eclipse. Every scratch on the armour, every drop of rain and every flash is drawn by code. The same clock drives his footsteps, the camera and a soundtrack synthesized from scratch.

All 432 frames were rendered offline. The source is public. Change the light, rewrite the score, or build your own scene.

[**Watch or download the Full HD film**](https://github.com/labaznov/astra-astartes/releases/download/v5/ASTRA-ASTARTES.mp4) · [4K still](docs/frame-133.png) · [Reusable rendering style](https://github.com/labaznov/warhammer-storm)

[![Frame 133 from the final 4K render. A figure in rain-darkened cobalt armour walks out of a burning industrial landscape.](docs/frame-133.png)](https://github.com/labaznov/astra-astartes/releases/tag/v5)

*Frame 133, 5.54 seconds into the finished film.* This is an independent fan demo made with OpenAI Codex. The title is creative copy for the piece. It does not announce a product or imply endorsement by OpenAI or Games Workshop.

## Inside the shot

- C++20 builds the character, articulated limbs, worn surfaces and skyline. [The camera and walk](src/action.hpp) share a timeline with [the music and effects](sound/score.py).
- OpenGL 4.3 and GLSL draw the sky, shadows, rain and reflections. [The surface shader](src/world.frag) dims the exposed steel and water as the figure enters the cloud shadow. [The wear map](src/wear.hpp) is generated in object space.
- Python drives [the renderer](film.py) and [the titles](signature.py). [The cue sheet](cues.json) places 24 steps and 11 bursts. For the last three seconds the letters hold still as the figure takes four more steps.
- The score *Ash Below*, rain, footsteps, armour movement and impacts are synthesized in Python at 48 kHz stereo. FFmpeg encodes the final H.264 and AAC streams.

The scene uses procedural geometry and sound. [Reference images and videos](References.md) guided visual development. The final frames contain no embedded concept art or trailer footage. This is an offline animation, so playback of the MP4 takes much less work than rendering it.

## Render a first frame

The tested setup was Windows x64, Visual Studio 2022 Community with the C++ workload, Python 3.13 and a GeForce RTX 4070 Ti SUPER. Other editions of Visual Studio need the corresponding path to `vcvars64.bat` in [build.cmd](build.cmd). Open PowerShell in this directory.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build.cmd
python sound/score.py
python film.py --width 1280 --frames 133
```

Look for `build/f0133.jpg`. This quick proof uses a single exposure without the title. The movie integrates six samples per frame, rising to nine for the close pass. The title uses Segoe UI Semibold, Arial or DejaVu Sans when available.

## Rebuild the film and run the tests

Continue from the same directory and environment. These commands overwrite their named outputs. The first command prepares the image fixtures for the tests. The last two MP4 names refer to the same Full HD file.

```powershell
python film.py --width 1280 --frames 0 19 67 78 91 100 108 121 144 159 176 187 199 214 223 235 242 249 289 324 359 245 246 126 130 133 136 139 279 350 353 356 165 205 216 230 265 112 116 118 123 128 142 154 360 363 367 374 385 396 403 413 421 431
python film.py --width 3840 --output 3840 --shutter 6 --movie ASTRA-ASTARTES-4K.mp4
$ff = python -c "from imageio_ffmpeg import get_ffmpeg_exe;print(get_ffmpeg_exe())"
& $ff -hide_banner -loglevel error -y -i ASTRA-ASTARTES-4K.mp4 -vf 'scale=1920:1080:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p' -t 18.0 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset fast -crf 14 -threads 10 -c:a copy -movflags +faststart Acid-March-15.mp4
python -m unittest discover -v
Copy-Item Acid-March-15.mp4 ASTRA-ASTARTES.mp4
```

The master is 3840 × 2160 at 24 fps. The smaller copy is downsampled using Lanczos and keeps the original AAC stream. Tests read the movie, so run them after rendering. To verify the code without a full 4K render, download the [V5 viewing copy](https://github.com/labaznov/astra-astartes/releases/download/v5/ASTRA-ASTARTES.mp4) as `Acid-March-15.mp4` and run the two commands for the image fixtures and tests after the first-frame setup.

## Try a change

Edit a lighting colour in [light.glsl](src/light.glsl) and render frame 133 again. Shader changes load on the next run. Changes in C++ require another `.\build.cmd`. After editing the cue sheet, regenerate the sound and picture together. The original tests describe the published cut.

The [standalone style](https://github.com/labaznov/warhammer-storm) demonstrates the film's material, weather and light on an industrial gate. It also includes a small CPU implementation that only needs a C++20 compiler.
