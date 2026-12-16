# First Light

[Watch the film](https://bherbruck.github.io/vesper-200/#launch) · [Download UHD](https://github.com/bherbruck/vesper-200/releases/download/first-light/Vesper-200-First-Light-4K.mp4) · [Stereo soundtrack](https://bherbruck.github.io/vesper-200/assets/first-light.mp3)

An original 52-second concept film following Vesper 200 from the pad through fairing separation, free flight and deployment. The spacecraft is rendered from V203 with a procedural winding mesh. The tower, launcher, adapter, Earth, atmosphere, plume and clouds are visualizations. The timeline compresses the flight and omits coast and checkout intervals. This film does not establish a launch manifest, trajectory, interface compatibility or flight readiness.

The stereo mix combines synthesized music with generated effects. Mechanical sounds in orbit are editorial cues. The web player includes optional English sound captions and eight chapter controls.

## Reproduce

Build the deployment render mesh as described in [91 Deployment](../91%20Deployment/README.md), through the mesh.py step. Keep the resulting geometry.npz there. Use Python with NumPy, SciPy, trimesh, ModernGL, Pillow and imageio-ffmpeg on a Windows system with OpenGL 4.3, Segoe UI and Consolas. Run the following commands in this folder.

~~~powershell
python vehicle.py
python music.py
python film.py 2 10 20 25 31 37 49
python film.py movie uhd
python web.py
~~~

The master runs at 3840 × 2160 and 24 fps with 48 kHz stereo audio. The site streams a 1920 × 1080 H.264 copy. The web export also writes the poster and MP3. The captions live in docs/assets/first-light.vtt.
