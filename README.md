# Vesper 200
**Orbital AI inference satellite · SolidCraft 0.66.0 · Preliminary design**

[Explore the spacecraft](https://bherbruck.github.io/vesper-200/) · [Deployment, parts and checks](91%20Deployment/README.md) · [Get the editable CAD](https://bherbruck.github.io/vesper-200/Vesper-200-CAD.zip)

![Vesper 200, wings extended](docs/assets/share.jpg)

## Open source

The hardware design and editable CAD are licensed under [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt). The scripts and website code are licensed under [MIT](LICENSES/MIT.txt). See [licensing details](LICENSE.md) for scope and media exclusions.

## First Light

[Watch the launch film with sound](https://bherbruck.github.io/vesper-200/#launch) · [4K master](https://github.com/bherbruck/vesper-200/releases/download/first-light-higgsfield/Vesper-200-First-Light-4K.mp4) · [Animation and score source](92%20First%20Light/README.md)

The Higgsfield edition pairs a new instrumental score with cinematic launch and deployment effects. The film uses the stowed V203 model and follows Vesper through its deployment. The launch vehicle, adapter and flight sequence are illustrative.

## Start with the axial design

1. Open **[V203 Axial deployment.scasm](91%20Deployment/V203%20Axial%20deployment.scasm)**. Play **Stowed to operating geometry** from step 0 to 330 to open both radiator stacks and pay out all four solar blankets.
2. Inspect **[V204 Axial operating assembly.scasm](91%20Deployment/V204%20Axial%20operating%20assembly.scasm)** for the 2,818-solid deployed configuration. Each wing drives as a single assembly. Preserve sibling folders when moving files.
3. The 3.90 × 10.84 × 2.87 m stowed assembly fits a 4.34 m bounding cylinder before launch clearances. Its deployed solar and radiator spans are 80.02 and 53.27 m. Estimated wet mass is 2,713 kg against a 3,000 kg cap. Target compute input is 200 kW in sunlight.

**Engineering status** — Structural loads, retention, autonomous actuators, flexible connections, thermal transport and orbital performance remain open. No release for fabrication or flight. The website lives in docs. Original scripts and editable models are included below.

## Earlier configuration · Revision A

V200, the separate L00 fit study, 70 Review and 90 Animation document development history. Their configuration and packaging are superseded by 91 Deployment. The instructions below describe the original V200 only.

Start with **[V200 Vesper.scasm](V200%20Vesper.scasm)**. Keep this directory tree intact. [Design review](70%20Review/Vesper%20200%20-%20Design%20review.pdf) includes the architecture, exploded CAD views, engineering assumptions, launch study and source links.

![Vesper in its operating configuration](70%20Review/Vesper%20200.png)

### V200 design review

1. Open the master assembly. The 5.8 m central frame runs along Y. The four solar blankets face +Z and extend along ±X. Radiators extend along ±Y. Drive **Roll PA**, **PF**, **SA** or **SF** between −5° and +5°. Restore to zero. The first letter identifies port or starboard, the second aft or forward. Positive travel follows the outward local X axis.
2. Open **10 Structure / B01 Compute bus** and hide either C53 row to expose ten sleds. Each corner optical terminal is a mass and interface envelope. Four canted wheel mounts orient the wheel axes in a pyramid. Neither wheel sizing nor steering authority has been established.
3. Open **20 Compute / C00 Inference sled**. Expand C10. Open its C11 and C12 parts separately to inspect the 16 flow lanes, plenums and cover. [Interface notes](70%20Review/Interfaces.md) give the master dimensions and manufacturing gaps.
4. Open **60 Packaging / T90 Hinge test pair**. Drive **Concertina** from 0° to −180°. The isolated pair allows inspection of the pin, knuckles and alternating offsets. The operating banks are rigid at full extension. A ten-leaf deployment simulation with hoses is pending.
5. Compare **60 Packaging / L00 Launch fit study** with the master. The wing packs and banks are separate modules. The masses assigned to the annular L11 volumes replace the eight deployed bay masses per wing. Do not add this study to the flight BOM.

### Where the numbers come from

| Directory | Contents |
|---|---|
| 10 Structure | Deck cassettes, inserts, longerons, end beams, drive reinforcement and integrated bus |
| 20 Compute | Eight-package sled, cold plate, ports, ten-position trunk, hoods and row assemblies |
| 30 Solar | String mats, carrier, foil, edge sections, root spindle, bolted yoke and wing |
| 40 Thermal | Multiport rails, heat pipes, fins, pivot hardware, banks and root transitions |
| 50 Services | Pump and exchanger envelopes, terminals, electrical equipment, propulsion outlines and wheel assemblies |
| 60 Packaging | Separate fit study, folded bank, roll proxy and isolated moving hinge |
| 70 Review | Nine-page review, assumptions, part quantities, measured checks and mass ledger |
| 80 STEP | Fourteen component exchanges and independent Open CASCADE volume and validity results |
| tools | SolidCraft command generator, motion checks, schedules and STEP exporter |

The deployed tree instantiates 49 unique part designs as 2,796 solids. It uses 21 native assembly definitions with 224 rigid joint definitions and four revolutes across the source files. Repeated instances reuse their source joints. The packaging and test assemblies bring the repository totals to 50 parts and 25 assemblies. The master has two rigid bank joints and four revolutes. The compute bus is grounded.

**Checked** — no reported intersections, exclusions or unchecked pairs in the master at zero or the two common roll extremes. No conflicting or floating joints were reported. These are discrete position tests. No continuous collision proof, tolerance analysis, load test or thermal validation is implied. The 50 individual part definitions were rebuilt at nominal and +1% of one selected parameter each. This checks local feature history only. Interface changes still require a coordinated assembly update.

### Engineering status

Target mission is sunlit 200 kW inference with a 3,000 kg wet cap. Calculated performance depends on the assumptions in [Budget basis](70%20Review/Budget%20basis.md). [Flight BOM](70%20Review/Flight%20BOM.csv) lists materials, effective densities by description, process intent and envelope items. Treat effective densities as mass estimates. The term flight BOM identifies the deployed configuration only.

**Preliminary mechanical design. Do not release for fabrication or flight.** The largest gaps are deployment and retention, structural and dynamic margins, primary and secondary loop closure and heat transport, part qualification, power and data wiring, radiation and debris protection, launch integration and disposal. Supplier envelopes are not detailed internal designs. A STEP solid or successful rebuild does not certify manufacturability.

### Repeat the numerical checks

Use Python 3 and SolidCraft CLI 0.66.0 on PATH. The generator sends native commands to the installed engine. Always regenerate in a fresh or disposable checkout. Regeneration writes the named CAD files, so preserve any hand edits first. The desktop model can also be edited without Python.

```powershell
python tools/motion.py
python tools/review.py
# Optional exchange check requires cadquery-ocp
python tools/exchange.py
```

The first command also runs build.py. It stages the model histories and caches measurements in the local temporary directory Vesper200-review. Run one checkout at a time. Run review.py immediately after motion.py. The PDF and images are static revision snapshots and should be reissued after design changes. No remote server is required for the CAD assembly.
