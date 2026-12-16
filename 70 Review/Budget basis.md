# Vesper 200 • Numerical design basis

These are screening calculations for an independent concept. They identify the performance a supplier and test program would need to demonstrate. No orbit simulation, finite-element analysis, radiation analysis or hardware test is represented.

## Power
The power model assumes a dawn–dusk sun-synchronous orbit. Treat three tons as 3,000 kg wet. Treat 200 kW as DC load at the twenty sled inputs, including their conversion and fabric. Add 18 kW for pumps, optical links, spacecraft control and service loads. A planning split is 7, 4 and 7 kW respectively. Confirm using selected equipment. At a candidate 400 V distribution bus the 218 kW total implies 545 A, or 136 A per balanced channel. Design and qualify high-voltage isolation, arc mitigation, grounding, wire sizes, switching, protection and EMC before committing.

* 512 mats × 1.188 × 1.325 = 805.9392 m². Carrier area is 829.44 m². Use 94% active fill within the mats.
* [NASA Earth fact sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html) gives a reference irradiance of 1,361 W/m². Assume 30% cell efficiency, 91% hot performance, 89% retained output, 97% conversion and 0.996 incidence. Product of area, flux and coefficients gives 242.03 kW delivered, with 24.03 kW above demand. Unused generation must be curtailed at the arrays.
* [SPRAT 28 research](https://www1.grc.nasa.gov/wp-content/uploads/SPRAT-28-Abstract-Booklet-1.pdf#page=47) motivates a light flexible cell technology. It does not establish performance of this full system. A complete wing allocation of 152.47 kg implies roughly 397 W/kg delivered before additional drive, deployment and harness mass. This is an aggressive target. Prototype a full bay, then test a long web for cell cracking, insulation and dynamics.
* A surviving three-wing system delivers about 181.5 kW. Shed at least 36.5 kW at this operating point. For eclipse survival, 100.37 kg of battery envelopes at an assumed 130 Wh/kg and 75% usable capacity give about 9.8 kWh. At 18 kW this lasts 32.6 minutes before distribution losses, ageing or heater-load changes. At 218 kW it lasts under three minutes. Eclipse duration, safe mode demand and recharge time must be verified.

## Thermal transport
A conservative screening load at full operation is 218 / 0.97 = 224.74 kW with all conversion losses reaching the radiator loop. This excludes waste heat that the solar blankets must radiate locally. The sum of illuminated and shaded environmental absorption is simplified to a single flux.

* Forty half-leaves × 2.56 × 2.60 × two faces gives 532.48 m². Use Q = A (0.90 × 0.84 × σ × T⁴ − 105) in watts with σ = 5.670374419 × 10⁻⁸ W/(m² K⁴). The 0.84 factor provisionally represents blocked area and nonuniform effectiveness. The 105 W/m² environmental allowance, 0.90 emissivity and utilization all need orbital validation.
* At 335 K mean fin temperature the model returns 231.58 kW. At 330 K it returns 214.79 kW. At 335 K with 130 W/m² absorbed it gives 218.26 kW. Thermal headroom disappears if pointing, contamination, view factors or thermal gradients are worse than planned. [NASA lightweight radiator research](https://ntrs.nasa.gov/citations/19980236936) is background on composite heat-pipe technology only.
* Each of 640 flat heat pipes would carry about 351 W if equally loaded. With a hypothetical 1,200 W/(m K) in-plane fin, 0.4 mm thickness, 80 mm half pitch and 844 W/m² on planform, a simple one-dimensional bound qL²/(2kt) gives roughly 5.6 K between heat pipe and mid-gap. Bond resistance and non-isothermal pipes add to this. Quantify transport limits and temperature gradients in a charged full-scale panel.
* For a primary fluid with assumed specific heat 3.6 kJ/(kg K) and 15 K rise, a 10 kW plate needs 0.185 kg/s. All sleds require 3.70 kg/s. A separate secondary transport system is required. Four C40 trunks alone enclose about 25 L. The 40 T11 rails have about 555 L of total open passage volume. A fully liquid water-density fill of those rails alone would exceed the 165 kg working-fluid allowance. The low-inventory two-phase concept therefore needs demonstrated vapor sizing, liquid return, fluid selection, freeze control and leak isolation. The model contains no qualified fluid circuit.

## Mass
See Mass ledger.csv for the exact sum. Body volume times assigned density gives 1,864.65 kg including vendor envelopes. Add 820 kg in explicitly provisional allowances, including propellant. This leaves 315.35 kg below the ceiling, only 10.5% of the 3,000 kg target. A 20% increase to the modeled subtotal would exceed the limit by about 58 kg. Do not treat unallocated mass as qualified margin. Obtain vendor mass declarations, a fluid inventory, a structural sizing report and a propulsion budget before closing mass.

## Readiness decision
Prioritize a powered sled with instrumented cold plate, a full thermal leaf with representative flux and joints, and a winding and deployment breadboard. Revisit the architecture if junction temperature, effective areal mass, structural modes or fluid charge miss the assumptions. No verification of full-system feasibility is claimed.

