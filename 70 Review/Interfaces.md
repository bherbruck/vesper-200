# V200 • Mechanical interface record
All coordinates in mm. Nominal geometry only. Native parts and matched STEP files control the model at revision A. Tolerances, fits, surface treatment and inspection acceptance criteria have not been released.

## Cold plate development article • C10

Use the lower face as the proposed Z datum, the center of the 800 × 400 footprint as X/Y zero and the long axis as X.

| Feature | Nominal intent |
|---|---|
| C11 billet | Finished 800 × 400 × 7.5, R14 external corners |
| Pocket | Centered 760 × 350, 6 deep, R6 plan corners, 1.5 floor |
| Dividers | 15 ribs 670 × 3, full pocket height, centers Y = 21.875 k for integer k from −7 to +7. R1.45 ends |
| Plenums | 45 from rib end to pocket end at each end |
| C12 closure | Matched profile, 1.5 thick, Z = 7.5 to 9 |
| Plate mounts | Four Ø6.6 through both parts at (±385, ±185). Insert B12 has a simplified Ø6.1 thread clearance. 11 nominal screw penetration below deck surface |
| Ports | Two Ø18 through cover at X = ±358, Y = 0. Union C13 projects 34 above cover to Z = 43 |
| Trunks | C40 section 40 × 42, wall 1.6, ten Ø18 bottom takeoffs on 444 pitch. Centerlines at vehicle X = ±92 and ±808, Z = 64 |
| Row pattern | Sled centers at X = ±450, Y = 444 (i − 4.5) for i = 0…9 |

**Candidate process.** Rough machine and stabilize stock before finishing lands. Use an end mill with access to the open pocket, deburr, clean and inspect the dividers. Select a compatible alloy, cladding, filler, thermal cycle and post-join temper together. The CAD density corresponds to aluminum stock. Do not assume 6061 retains its original temper through brazing. Join the closure to the divider tops and rim under a qualified fixture. Final-machine the seating surfaces and port lands as a matched assembly. Check for distortion, blocked channels and braze voids. The nominal model does not include braze gaps, seals, weld beads, thermal interface pads or machining stock.

**Test before scale-up.** Verify cold-plate integrity with the responsible pressure-system engineer, qualify joints and leak checks, measure pressure drop and branch balance, then operate a representative heater array under vacuum. Map device junctions and coolant temperatures and compare to the selected supplier limits. The available heat-transfer coefficient, local boiling margin and flow distribution have not been demonstrated. A small port alignment error or stiff ten-drop header can impose loads on the cover. Specify compliant sealed connections before a hardware build.

## Solar root and flexible web

* The four axes pass through (±1100, ±2720, 0). Roll uses outward X. S21 has a measured Ø130.5 bore, S22 has a Ø130 nominal land. The resulting 0.25 radial envelope is for interface development. Specify bearings, axial restraint, drive torque, cable routing and vacuum lubrication independently.
* S21 and B16 share a 144 square pattern. S22 and S23 share a 124 square pattern. Each flange uses four Ø9 clearances and nominal M8 hardware. Fastener threads, drive forms and locking features are simplified. Inspect insert pull-out and reject direct bearing on unsupported carbon skins.
* Each 4,800 × 5,400 bay has a 0.12 carrier with 16 bonded 1,188 × 1,325 × 0.20 string mats. Eight CAD bays represent one continuous blanket per wing. Each 38.4 m edge boom is modeled in constant deployed sections. The folded cross section, flattening strains, tip attachments and roll stability require development.
* A 180 mm inner radius and 260 mm outer radius allow a theoretical average wound thickness of π(260² − 180²)/38,400 = 2.88 mm before clearances. The 0.32 nominal film stack fits that arithmetic. A full-width winding trial must verify interleaf, connectors, minimum bend radius and local boom buildup.

## Radiator bank and center frame

* T20 has 2,560 wide fins on a 2,600 pitch. Each half has sixteen 24 × 6 multiport heat pipes on 160 centers, with 80 nominal overlap onto the rail. Specify compliant thermal contact, capillary structure, fluid charge, pinch-offs, wall proof and end closures. The open bores model the extrusions before sealing.
* T14 has a Ø10.3 through hole. T15 has a Ø10 shank. Seven 24-thick ears interleave on a common pin. The closest nominal axial ear gap is 5. Provide bearings, spacers, locking, end retention, thermal straps, and flexible inter-panel lines. The measured kinematics concern solids only.
* The first deployed leaf is aligned to the thermal root knuckle. The bank is locked in the master. In the transport study all modules are disconnected. A viable system needs restrained load paths, autonomous handling or assembly support, leak-tight connectors and a verified collision-free sequence.
* Sandwich deck B11 uses potted insert envelopes. The B14 long members and B15 end members are sections. Local cores, bonds, gussets, dispenser attachments and load introduction need design. Verify first modes, launch vibration, separation shock, deployment transients, fatigue, differential expansion and attitude coupling.
* Four E24 wheel axes tilt 30° on E28 wedge mounts clocked in 90° increments. They span three axes geometrically. Momentum storage, torque authority, thruster placement, sensor sight lines, collision avoidance and disposal remain mission-level work.

## File interpretation

Native joints between rigid components establish nominal pose, not strength or a fastening process. Process notes distinguish sheet, machined and extruded parts from supplier envelopes. Inspect the relevant assembly for orientation because several native parts use tooling or installation coordinates. The STEP exchanges retain nominal solids only. No production thread forms, detailed electrical internals, wiring harnesses, pressure certifications or released drawings are supplied.

