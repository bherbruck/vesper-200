# First Light

[Watch the film](https://bherbruck.github.io/vesper-200/#launch) · [Download UHD](https://github.com/bherbruck/vesper-200/releases/download/first-light-higgsfield/Vesper-200-First-Light-4K.mp4) · [Instrumental score](https://bherbruck.github.io/vesper-200/assets/first-light.mp3)

An original 52-second concept film following Vesper 200 from the pad through fairing separation, free flight and deployment. The spacecraft is rendered from V203 with a procedural winding mesh. The tower, launcher, adapter, Earth, atmosphere, plume and clouds are visualizations. The timeline compresses the flight and omits coast and checkout intervals. This film does not establish a launch manifest, trajectory, interface compatibility or flight readiness.

The current stereo mix uses an instrumental score generated with ElevenLabs Music v2.5 via Higgsfield and four effects selected through Higgsfield’s Epidemic Sound catalog. Mechanical sounds in orbit are editorial cues. The web player includes optional English sound captions and eight chapter controls.

## Sound edit

The launch roar ends before staging. A filtered latch and sub sweep mark separation, a stereo sweep follows the two fairing shells, and the spacecraft release and rollout use restrained latch and servo cues. The music-only download contains no catalog clips.

The picture stream is unchanged from the first edition. The current edit uses sound.py and requires authorized audio inputs. Catalog source recordings are excluded from the project. For each new video or delivered mix, obtain a fresh download of each selected effect for that specific output. Save the files in an external audio directory using a unique delivery prefix in place of VERSION.

| File | Epidemic Sound catalog title |
|---|---|
| VERSION-blast.mp3 | Aircraft, Rocket, Blastoff |
| VERSION-lock.mp3 | Mechanical, Latch, Metal Latch, Heavy, Lock, Unlock, MKH 50 |
| VERSION-sweep.mp3 | Swooshes, Whoosh, Low, Sub, Cinematic 01 |
| VERSION-servo.mp3 | Motors, Servo, Robot Movement, Small, Electric |

Run `python sound.py AUDIO_DIRECTORY VERSION ORIGINAL_SCORE` with the original 52-second music input. It creates VERSION-mix.wav and, for the web version, music-only.wav. Use only the mixed audio in its corresponding film. The standalone MP3 on the website is the mastered music, so applying the mix automation to it again will alter the dynamics.

## Render the original picture and guide track

Build the deployment render mesh as described in [91 Deployment](../91%20Deployment/README.md), through the mesh.py step. Keep the resulting geometry.npz there. Use Python with NumPy, SciPy, trimesh, ModernGL, Pillow and imageio-ffmpeg on a Windows system with OpenGL 4.3, Segoe UI and Consolas. Run the following commands in this folder.

~~~powershell
python vehicle.py
python music.py
python film.py 2 10 20 25 31 37 49
python film.py movie uhd
python web.py
~~~

The master runs at 3840 × 2160 and 24 fps with 48 kHz stereo audio. The site streams a 1920 × 1080 H.264 copy. The legacy web export writes the original mix, poster and MP3. Run it only in a scratch checkout to preserve the published edition. The captions live in docs/assets/first-light.vtt.
