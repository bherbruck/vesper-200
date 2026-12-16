# Vesper 200 · Axial deployment

**Open V203 Axial deployment.scasm first.** The assembly is saved stowed. In SolidCraft select the motion study **Stowed to operating geometry** and play steps 0–330. Open **V204 Axial operating assembly.scasm** to inspect the individual mats, seams, beam sections and drum supports. Preserve the sibling folders when copying these files.

[Interactive overview](https://bherbruck.github.io/vesper-200/) · [Guided video](https://raw.githubusercontent.com/bherbruck/vesper-200/main/91%20Deployment/Vesper%20200%20-%20Axial%20deployment.mp4) · [Continuous 4K](https://raw.githubusercontent.com/bherbruck/vesper-200/main/91%20Deployment/Vesper%20200%20-%20Axial%204K.mp4)

## Launch geometry

Y follows the 5.8 m frame. The four 5.4 m solar rolls, all root spars and the twenty thermal hinge axes run parallel to Y. The rolls overhang each end of the bus by 2.52 m. Upper and lower banks nest on opposite sides of the central deck. Each bank folds across X and stacks along Z. The assembly requires no free-flying modules, external arm or crew interfaces.

| Study step | Film time | Configuration |
|---|---|---|
| 0 | 0–4.5 s | 3.900 × 10.840 × 2.870 m in X, Y, Z. Each blanket has a 300 mm starter length. |
| 0–150 | 4.5–12.75 s | Two 90° roots open with eighteen alternating 180° hinges. The banks extend toward ±Z. |
| 150 | 12.75–13.5 s | Hold thermal geometry at its stops. The 53.27 m end-to-end dimension includes hinge hardware. |
| 150–330 | 13.5–25.5 s | Four solar webs extend toward ±X. Each pays out another 38.14 m from its moving drum. |
| 330 | 25.5–29 s | 80.020 × 10.840 × 53.270 m with root trim neutral. |

The maximum stowed distance from Y to a corner of any individual body bounding box is 2167.147 mm. Doubling and rounding up gives a 4.34 m bounding cylinder. The rectangular box corners need not lie in that cylinder. Allow space for the adapter, restraint cradles, assembly tolerances, wiring, dynamic displacement and actual fairing profile. No launch vehicle fit is established. The final Z length is slightly shorter than the maximum during opening because the pivot offsets add travel near full extension.

## Proposed autonomous sequence

1. Integrate the pivot pins, protected flexible coolant paths, harness service loops and blanket connections on the ground. Restrain both stacks and the outboard drum ends against separate structural cradles during launch. The single pedestal at each bank is a geometry interface. It cannot be credited with reacting a restrained launch load without analysis.
2. After separation and attitude stabilization, use stored power to verify clearance, release paired restraints and monitor release indication. Open the banks with torque-limited, synchronized hinge drives or a driven cable system. Compare left and right encoder progress and hold on disagreement. Confirm the stops and latch indications before enabling payout.
3. Release each solar cassette and control the deployment of its two flattened edge booms against drum braking torque. Verify edge tracking, tension and insulation before connecting each power channel. Keep the ±5° trim drives neutral during payout. Verify flow, heat transport and attitude margins before ramping compute.
4. The 29-second duration is editorial. Actuation time, startup power, launch supports, release devices, deployment sensors, latches, cable and fluid routing, dynamic stability and failure recovery require engineering and demonstration. No autonomous controller or flight hardware qualification is represented.

## What the CAD checks cover

V203 has 24 revolute and 22 rigid top-level joints. The four yokes remain aligned during deployment. Each web contains its own two edge-beam envelopes, constrained to the same yoke. One parameter sets all four payout distances. The changing winding radius conserves wound cross-sectional area between radii 260 and 180 mm. Available average thickness is π(260² − 180²) / 38140 = 2.90 mm before margins. A full-width winding trial must establish local interleaf and boom buildup. The film bends a numerical mesh along the wound length. Edge beam flattening and end fittings are schematic.

[Deployment checks](Deployment%20checks.csv) reports full-model interference at 25 poses with 2,042 solids. No reported overlaps or unchecked bodies at those samples. V204 has 2,818 solids, two fixed deployed banks and four complete articulated S01 wings. Both assemblies were checked with all four wings at common −5°, 0° and +5° trim after deployment. The verification script compares measured Z extents of the four spars, 32 carriers, 64 beam segments and eight motion envelopes with rigid rotation predictions. These checks do not prove continuous clearance, load capability, compliance or manufacturability.

The nominal mass of V204 is 1,893.24 kg including supplier envelopes and effective densities. The earlier 820 kg allocation yields **2,713.24 kg** estimated wet and **286.76 kg** unallocated. The curved winding tubes and tip details are included in CAD. The allowance still carries the earlier drum contingency until a supplier and restraint design are selected. V203 motion volumes are excluded. [Mass estimate](Mass%20estimate.csv) · [Original allocation breakdown](../70%20Review/Mass%20ledger.csv)

Use the [power and thermal basis](../70%20Review/Budget%20basis.md) as a screening estimate. The emitter area is unchanged, but its orientation and mutual obstruction have changed. The 6.83 kW nominal thermal margin is sensitive to view factors and optical properties. Recompute Sun and Earth exposure, radiator and blanket shading, reflected flux, terminal fields of view, propulsion keep-outs and mass properties. In particular, the secondary loop cannot be assumed to use a dense liquid fill within the stated fluid budget. Carry out thermal vacuum tests before relying on heat rejection or the 200 kW target.

## Changes from the V200 parts list

| File | Installed | Process intent and open interfaces |
|---|---:|---|
| B31 | 2 | 50 × 240 × 430 mm open carbon composite tube, 2 mm nominal wall. Bond prepared ends to designed hardpoints. Size the load spreaders, joints and buckling margin. |
| T22 | 2 | Supersedes T21. Machine three 4 mm-deep knuckle reliefs across the transition face. Detail cutter radii, thermal ports, seals and attachment. |
| S31 | 4 | Replaces the S24 tip batten with a winding assembly. Lay up a 360 mm OD, 5,268 mm long thin composite tube over a mandrel. Verify ovalization and winding stiffness. |
| S32 | 8 | Machine end discs and hollow journals. Qualify shell bond, runout, balance and bearing retention. |
| S33 | 8 | Machine the relieved 18 mm cheek plates. Model includes a 30.5 mm bore around a 30 mm journal. Specify a bearing system before manufacture. |
| S34 | 4 | Die cut the 40 mm leader strip to bridge the final web to the drum tangent. Bond overlap, reinforcement and strain relief remain unresolved. |

S01 combines S20, eight S10 bays and the winding parts. B03 replaces B01 and uses the T31 relieved knuckle on each B31 support. The 40 mm center gap between adjacent solar cassettes is nominal. The final S33 mounting details appear only in V204. The transition from a wrapped web and flattened booms to a supported tip assembly requires a representative hardware test. Each new part rebuilt at nominal and +1% of one driving parameter. The change in assembly interfaces must be checked separately.

## Reproduce

Use a disposable checkout with SolidCraft CLI 0.66.0 on PATH. From this directory, these commands overwrite the generated designs. The render uses Python with NumPy, ModernGL, Pillow and imageio-ffmpeg, OpenGL 4.3, and the standard Windows Segoe UI and Consolas fonts. Intermediate meshes stay local.

~~~powershell
python revise.py --hardware
python operating.py
python verify.py
solidcraft-cli run pose.json --in "V203 Axial deployment.scasm" --out ship.obj --flat-faces compact --curved-faces chord --chord .20 --quiet
python mesh.py
python deploy.py movie
python deploy.py movie continuous
~~~

The original V200, L00 and V201 remain as development references. Their packaging, weight, spans and deployment sequence are superseded. The first nine-page review describes that earlier configuration.
