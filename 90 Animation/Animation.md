# Vesper 200 • Deployment animation

Two silent films at 30 frames per second accompany the CAD study. The 22-second presentation uses multiple camera angles with captions. The clean 16-second 4K cut holds the entire spacecraft in frame. The videos are distributed separately from the portable CAD archive.

## Native SolidCraft playback

Open **V201 Radiator deployment.scasm** in this folder. Choose the saved motion study **Open both radiator banks**. Play from step 0 through 180. The file opens in the fully extended pose. The wings are deployed and held fixed during this study. The V200 master assembly is unchanged.

Both ten-leaf banks use their original T20 parts with T15 pins. One leading leaf per bank stays aligned with the bus. The second starts at −90° and successive joints alternate +180° and −180°. The 18 revolutes ease to zero together. See Radiator motion checks.csv for the seven independently replayed positions, including full-model interference checks, body counts and distal leaf bounding limits.

## Motion shown in the films

The films start after the wing and radiator modules have been installed, with one leading radiator leaf per end already extended. The assembly and transfer of the separate launch packs is not shown. The camera, Earth limb and star field are procedural. The compute bus, root hardware, end battens, radiator leaves and pivots come from a mesh export of V200. For the flexible surfaces the renderer replaces the rigid S10 bay solids with four continuous 38.4 × 5.4 m webs. A variable-radius spiral carries each web from its deployed tangent through the wound length. The assumed initial outside radius is 260 mm and the inner radius is 128 mm, allowing room for the end batten. The film assumes a coreless roll. The separate L11 packaging allowance uses an annulus with an empty 180 mm radius and is not a reel design.

These are accelerated kinematic illustrations. The samples test the CAD radiator motion only. The blanket material, bending strain, actuator loads, clearances during continuous motion, restraint release, fluid routing, attitude response and actual deployment timing remain unverified.

## Rebuild the films

Use a disposable copy. SolidCraft CLI 0.66.0, Python with numpy, moderngl, Pillow and imageio-ffmpeg, an OpenGL 4.3 graphics device and the standard Windows Segoe UI and Consolas fonts are required. Run from the 90 Animation folder. Export and geometry cache files are intermediate outputs.

```powershell
solidcraft-cli run --in "../V200 Vesper.scasm" --out ship.obj --flat-faces compact --curved-faces chord --chord .24 --quiet
python mesh.py
python deploy.py movie
python deploy.py movie continuous
```

To regenerate the independent V201 assembly and check samples, run **python animate_radiators.py** in the disposable copy. The study generator writes the named V201 file and CSV. It leaves the original V200 history alone.

