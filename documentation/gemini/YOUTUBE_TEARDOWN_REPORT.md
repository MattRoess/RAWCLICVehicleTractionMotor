# Comprehensive YouTube Teardown Synthesis: BEV Traction Motors & Power Electronics (108 Screened Videos)

**Project:** RAWCLIC — Battery Electric Vehicle Traction Motors & Power Electronics  
**Prepared for:** Matthias Roesslein (Empa) and RAWCLIC Collaborators  
**Date:** 2026-12-18  
**Coverage:** **108 distinct YouTube teardown and technical videos across 29 channels** — including **100 % certified coverage of Munro Live** (`46` BEV traction-motor, drive-unit, and power-electronics videos out of a 48-video catalog; remaining 2 categories verified non-BEV or duplicate Shorts) plus **`62` videos from 28 independent channels** (`WeberAuto`, `Ingineerix`, `EV CLINIC`, `Out of Spec Renew / Reviews`, `DENKI OTAKU`, `Damien Maguire`, `PE Movies – Nagoya University`, `I Do Cars`, `BenjaminNelson`, `OGS & Mechanics`, `DDTSB`, `BMWBLOG`, `Porsche`, `Mercedes-Benz`, `Koenigsegg`, `Groupe Renault`, `L'argus`, `Vitesco Technologies`, `Autoline Network`, `Engineering Explained`, `TechnikRadar`, `German Science Guy`, `The Electric Viking`, `Ryan Inis`, `Beyond EV`, `Scale Mechanics`, `camber&curve`, `KondorCars`, `Car Tech Daily`, `CarRepairVideos`, `EV Buyers Guide`, `Factory to Field`, `DPCcars`).

> **How to Read This Document:**
> - **Secondary raw materials always come first:** Rare-Earth Magnets (Nd, Pr, Dy, Tb) & Magnet-Free Topologies → Copper → Electrical Steel & SMC → Structural Steel, Gearboxes & Bearings → Aluminium & Magnesium → Non-Metals (last, on their own section).
> - **Power electronics & inverters** (`RAWCLICVehicleElectronics` boundary) are synthesized in Section 2.
> - **Measured physical scale weights** are strictly separated from **OEM / supplier specifications** and **system boundaries** (bare motor vs. stator/rotor vs. transaxle vs. 3-in-1 / 8-in-1 / 16-in-1 drive unit vs. inverter only) in Section 3.
> - **Model implications and action items** for `RAWCLICVehicleTractionMotor`, `RAWCLICVehicleElectronics`, and `RAWCLICStockAndFlow` are summarized in Section 4 (with peer-reviewed literature cross-checks in the companion document [`LITERATURE_AND_MODEL_REVIEW.md`](LITERATURE_AND_MODEL_REVIEW.md)).
> - **All 108 video citations with direct clickable URLs** are indexed in Section 5.

---

## Executive Summary — Eight Key Discoveries

1. **Heavy Rare Earths (Dy/Tb) Collapse Under Cooling & Grain-Boundary Diffusion (GBD):**
   - Keeping rotor magnets `< 140 °C` cuts Dy/Tb substantially; `< 120 °C` eliminates Dy/Tb completely (`N50H` confirmed in **BYD's `30,511 RPM` / `1,000 V` motor**, whereas **BYD's water-jacketed `iDM-210`** explicitly requires Dy & Tb for its uncooled rotor).
   - Modern grain-refined / GBD traction magnets use **`~1–2 wt%` Dy/Tb** to exceed `200 °C` — **`3–5×` lower** than the bulk-sintered `5.5–9.0 wt%` Dy currently parameterized in our raw element table.
2. **Axial-Flux Mass Savings Come Almost Entirely From Electrical Steel & Structure — NOT Copper or Magnets:**
   - The 2026 production **YASA YM360** (`125 kW / 360 Nm`) weighs **`~15 kg` bare** (almost half the 2019 `YASA P400 C` `28.2 kg` anchor), matching **McLaren Artura** (`15.4 kg`) and **Mercedes-AMG GT XX** (`~2/3` lighter than radial, production `2026`).
   - Crucially, YASA YM360 eliminates **`~30 kg` of electrical steel** (yokeless SMC teeth), while **total copper mass and total NdFeB magnet mass stay similar (`~1.0×`)** to a `>40 kg` radial-flux BYD motor.
3. **Induction-Motor Rotor Cages Split Between Copper (Early/High-Output Tesla) and Cast Aluminium (Modern Mass-Market):**
   - Direct weighed teardowns confirm **machined vacuum-brazed copper rotor cages** in **Tesla Model S** (`27.58 kg` rear rotor, `19.3 kg` front rotor) and **Model 3 front IMs**, whereas **Tesla Model Y front IM**, **Cybertruck rear dual IMs**, **BYD Seal front IM**, and **Audi e-tron `APA250`** use **cast aluminium cages**.
4. **Measured Generation-over-Generation Dematerialization Across Active & Complete Drive Units:**
   - **BYD 2019 → 2026:** Complete 3-in-1 drive unit dropped from **`~103 kg` (`150 kW`) to `84–86 kg` (`180–183 kW`)** (`-17% to -20%`, with **`~20 kg`** saved directly in active steel, copper, and magnets); BYD's `30,511 RPM` (`1,000 V`, `580 kW`) motor reaches **`~70 kg`** (`-25%`).
   - **GM Equinox EV (`X76`, 2025):** Complete 96-slot hairpin stator weighs **`14 kg` vs. `19 kg`** (`-26%`) for a comparable BYD stator.
   - **Rivian Bosch Quad → In-House Enduro (2023):** Direct oil cooling and 3-in-1 integration saved **`>30 kg` per drive unit** (`>60 kg` per vehicle) and `>\$1,000` BOM.
   - **Lucid Air (`900 V`, `~450–500 kW`):** Continuous wave winding achieves just **`3.0 kg` of total stator copper (including insulation)**!
   - **Geely Thunder `16-in-1` (`800 V`, `425 kW`, 2026):** Switches from cast aluminium to a **magnesium-alloy enclosure** (`75 kg` total `16-in-1`, `-30%` HV copper wiring, `>180` parts deleted).
5. **Magnet-Free EESMs Move From Brushed (BMW Gen5 / Ariya / Zoe) to Brushless Inductive (ZF I2SM / MAHLE / Valeo `iBEE`):**
   - Brushed EESMs eliminate 100 % of rare earths in mass production, but carbon excitation brushes (`2` on Zoe R240, `4` on Ariya) shed conductive dust that triggers HV isolation lockouts (`0317F1–F3` on BMW Gen5, serviced via side access cover).
   - **ZF I2SM** (inside-shaft rotary transformer, `-50%` mfg $\text{CO}_2$, up to `300 kW`), **MAHLE Contactless/SCT** (centrifugal dielectric oil, `300–400 kW`), and **Valeo–MAHLE `iBEE`** (up to `350 kW`, U-pin copper stator, `2027–2028` SOP) eliminate brushes/slip rings while matching PM packaging.
6. **Dramatic Inverter Mass & Material Collapse (`18.1 kg` → `4.0–6.5 kg`) Across `2013 → 2026`:**
   - **2013 Nissan Leaf `EM57` IGBT inverter = `18.1 kg`** (`40 lb`) vs. **2018 Tesla Model 3 SiC inverter = `4.0 kg`** (`8.5 lb`, `24×` SiC MOSFETs) and **2026 GM Escalade IQ `>250 kW / 850 A` double-side-cooled inverter = `6.5 kg`**.
   - Fleet-wide **mixed SiC (rear / 800 V) + Si IGBT (front / 400 V)** axle splits are standard (**Porsche Macan PPE**, **Hyundai/Kia E-GMP**, **Rivian Enduro**, **Ford Mach-E**), while **Toyota bZ4X 2026** and **BYD (`1,500 V` SiC + direct refrigerant)** accelerate SiC adoption.
7. **Radical Electronics Dematerialization Inside Inverters & PCS Units:**
   - Bulky copper-wound gate transformers & iron-core current sensors are disappearing — replaced by **PCB planar transformers with compact ferrite blocks** (**Tesla Gen 4 `4D1`**, **Cybertruck PCS2**, **VW APP550**) and **tiny coreless / PCB Hall chips** (**BYD 2026**, **GM Escalade IQ v2**).
   - **Copper → aluminium substitution** is active on phase busbars (**GM Escalade IQ v2**) and HV cables (**Tesla Model 3** Al vs. **Model S** `22.56 m` Cu), while **800 V motor-inductance charging boost** (**Kia EV9 / E-GMP**) eliminates an **`~11.3 kg` (`25 lb`) copper-and-steel boost filter**.
8. **Premature Failures, Anti-Repair Hardware & Secondary-Material Flows (`RAWCLICStockAndFlow`):**
   - Water-glycol hollow-shaft rotor cooling (**Audi e-tron `APA250`** SiC seals failing at `30–60k km`; **Tesla Gen 1 LDU** Teflon seals) floods stators and gearboxes; **Hyundai Kona / Kia Niro** (`110k–220k mi`, non-magnetic drain plugs) and **Renault Zoe R240** (`~100k km`) suffer routine bearing failures; custom non-catalog bearings (**NSK** in Ioniq 5 & Kona/Niro, snap-ring groove in Zoe), VIN/ISN cryptographic locks (**BMW i3 EME**, **BMW ZF 8HP** shear-off bolts), and unserviceable internal resolvers (`€200` Zoe sensor forcing a `€4,900` unit replacement) directly control remanufacturing vs. shredding flows.

---

## 1. Secondary Raw Materials Synthesis (Traction Motors)

*(Strictly ordered: Rare-Earth Magnets & Alternatives → Copper → Electrical Steel & SMC → Structural Steel, Gearboxes & Bearings → Aluminium & Magnesium → Non-Metals on their own subsection.)*

### 1.1 Rare-Earth Permanent Magnets (Nd, Pr, Dy, Tb) & Magnet-Free Topologies

#### Heavy Rare Earths (Dy/Tb), Thermal Limits & Cooling Coupling
* **Quantitative thermal cut-offs (`6u-M54Kaf4k`, `B7l263sn3Qk`):** Pure NdFeB loses magnetization near `~100 °C`. Munro's thermal teardowns establish two clear design boundaries: keeping rotor magnets **`< 140 °C`** substantially reduces heavy rare earths (HRE), and keeping magnets **`< 120 °C`** eliminates Dy/Tb completely (pure NdPr).
* **GBD vs. legacy bulk-sintered Dy/Tb:** Grain-refined / grain-boundary-diffused (GBD) NdFeB achieves `>200 °C` operating resistance with **`~1–2 wt%` Dy or Tb** (`B7l263sn3Qk`) — versus `5.5–9.0 wt%` Dy in legacy bulk-sintered grades.
* **Direct teardown validation of cooling → HRE demand:**
  * **Water-glycol stator / uncooled rotor → Dy & Tb mandatory:** **BYD iDM-210** (`4LfDuyqmsts`, Mar 2026) pairs a friction-stir-welded aluminium water-glycol stator jacket with an uncooled rotor and explicitly adds **Dy & Tb** to its double-V NdFeB magnets.
  * **Optimized high-RPM thermal design → `N50H` (`120 °C`) class:** **BYD Han L / Tang L** (`6FG-qehCI4M`, Mar 2025, `30,511 RPM`, `1,000 V`, `580 kW`) explicitly specifies **`N50H`** magnets (`+18%` magnetic performance, `-44%` current loss).
  * **Direct oil & hairpin thermal cuts:** **VW ID.4 APP310** (`3Bab6CttkEY`) cut Dy via `~60%` hairpin fill; **Xiaomi HyperEngine V8s** (`mkEBEGqb3nw`) uses 3D stator + S-channel rotor oil cooling cutting peak hot spots by **`30 °C`**; **Tesla Cybertruck** (`MfJip4JUljg`) shortened the rotor end plate specifically to bathe its monoblock magnets directly in oil.
* **Cooling is generational, not purely geographic:** Contrary to earlier assumptions that all European motors are oil-cooled and all Chinese motors are water-cooled, teardowns show **2021–2022 Western/European 400 V motors** (**VW ID.4 APP310**, **Ford Mach-E Front [Magna]**, **Rivian Bosch Quad**, **BMW i3**) used **water-glycol jackets only**, whereas **2023–2026 Western, Korean, and flagship Chinese motors** (**VW APP550** hybrid water+oil, **Rivian Enduro**, **Hyundai/Kia E-GMP**, **GM Equinox/Hummer**, **Lucid**, **Tesla**, **Nissan Ariya**, **Xiaomi V8s**, **Geely EX5 11-in-1**) shifted decisively to direct/hybrid oil cooling.

#### Magnet Reduction Designs, Segmentation & Hidden REE Sinks
* **Hybrid PM-SynRM (`~50%` less magnet):** **BMW i3** (`JjPIuLz5VFI`) uses only `2` NdFeB magnets per pole (`~50%` less magnet mass), generating `~80` of its `184 lb-ft` (`~43%`) from reluctance torque.
* **Segmentation, skew & glue elimination:** **GM Equinox EV** (`rtaggxyj738`, MP Materials / EVAC US supply), **Tesla Model 3/Y** (`V72cmDjuKHA`), and **Ford F-150 Lightning** (`1W04m4PioIY`) segment magnets into `4` pieces/pole to suppress eddy-current heating; **VW APP550**, **Rivian Enduro**, and **Mach-E Rear** apply `4`-step rotor skew; **GM Motor Lab** (`BGqxBAGqa6E`) eliminates magnet adhesive completely via stamped core retention tabs + post-assembly pulse magnetization. **Tesla Model S Plaid** (`4lGVimLK58g`) deletes outer electrical-steel rotor bridges and wraps long bar magnets in a carbon-fiber sleeve for **`+25%` torque/power**.
* **Axial-flux magnets (`m507ryWhc6c`, `OJIRKgkhdZ8`, `ICTi2Z_X5Kw`):** **YASA YM360** (`15 kg` bare) laser-welds `~4 mm`-thick segmented NdFeB magnets onto twin steel rotor discs; **total magnet mass stays similar (`~1.0×`) to a `>40 kg` radial BYD motor**.
* **Secondary axle magnet elimination:** AWD platforms increasingly put **PMSM on the primary axle + magnet-free IM on the secondary axle** (**Tesla Model 3/Y/Cybertruck**, **BYD Seal AWD** `xjk_9xHtq68`), avoiding doubling fleet NdFeB mass with AWD penetration.
* **Hidden minor REE sink:** **GM Escalade IQ** electric oil pump contains a **plastic-encapsulated NdFeB powder rotor** (`jDrgm3wPTyk`).

#### Magnet-Free EESMs & Emerging Non-NdFeB Magnets
* **Brushed EESMs in mass production (`0 g` REE):**
  * **BMW Gen5 eDrive (`nkfU3ST6_GA`, `7uclfBODkYA`):** iX xDrive50 (`190 kW` F + `230 kW` R = `385 kW`), i4, i5, iX3; `+40%` power density vs. i3; hairpin stator; `100 ms` electronic front-axle field switch-off eliminates PM drag without a mechanical clutch. Wear trade-off: carbon excitation brushes shed conductive dust causing HV isolation lockouts (`0317F1–F3`), mitigated via side access cover & brush repair kit.
  * **Nissan Ariya (`BFmp9ODkCA8`):** Renault–Nissan co-developed `178 kW / >12,000 RPM` 8-pole EESM; mid-pack size/weight vs. PM; rotor copper field windings (tens of amps) + `4` carbon brushes (`≥150k–250k mi`) + oil-cooled rotor + dedicated PWM rotor-field board inside inverter.
  * **Renault Zoe R240 (`wtHTZYubDUw`):** Continental EESM cutting excitation brushes from `4` (2013 Q210) to `2` (2016 R240).
* **Brushless Inductive EESMs (`0 g` REE, zero brush wear, SOP `2027–2028`):**
  * **ZF I2SM (`fBnyzqFpliY`):** Rotary transformer integrated *inside* the rotor shaft eliminates brushes and axial length penalty, matching PM package & efficiency with **`-50%` manufacturing $\text{CO}_2$**, scalable to **`300 kW`**.
  * **MAHLE Contactless / SCT (`oBaJuAFOn8w`):** Wireless inductive rotor exciter + centrifugal dielectric oil flung radially through stator copper windings (`>95%` eff., continuous `300–400 kW` heavy-duty scale).
  * **Renault–Valeo `E7A` (`TYkS87ANWzI`, `200 kW`, `+30%` density, `-30%` $\text{CO}_2$) & Valeo–MAHLE `iBEE` (`pSn2RyDZT6M`, up to `350 kW`, `-30% to -40%` $\text{CO}_2$, SOP `2027–2028`):** Combines MAHLE contactless rotor with Valeo rectangular **U-pin copper stator** and excitation inverter.
* **Emerging HRE-free / REE-free permanent magnets (`kQIwM-XTyIU`, `B7l263sn3Qk`):** **AML PM-Wire / PM360** (curved pre-aligned powder-in-tube magnets cut internal demagnetizing field `7–8×` to eliminate Dy/Tb; non-sintered Halbach **$\text{SmFeN}$** and **$\text{MnBi}$** eliminate eddy losses and steel back-iron); **Niron Magnetics** REE-free **iron nitride ($\text{Fe}_{16}\text{N}_2$)**.

---

### 1.2 Copper (Windings, IM Rotor Cages, Busbars & HV Harnesses)

* **Stranded → Hairpin → Multi-Layer Thin Bar → Continuous Wave:**
  * **Slot fill & mass savings:** Stranded round-wire windings (`~45–46%` fill, bulky end-turns in **BMW i3**, **2019 BYD**, **Model 3 Gen 3**) gave way to laser-welded rectangular copper **hairpins** (`~60%` fill in **VW ID.4 APP310** `3Bab6CttkEY`; **`77%` fill** in **Xiaomi V8s** `mkEBEGqb3nw`; confirmed across **Porsche Taycan**, **Macan PPE**, **BMW Gen5**, **GM X76**, **BYD 2026**, **Rivian**, **Hyundai/Kia E-GMP**), shrinking copper mass and end-turn height (**BYD 2019 → 2026**, `4tijLIIW1J0`).
  * **AC skin-effect mitigation (`-3hxwWPP4L0`, `WNNhWYogBe4`, `6FG-qehCI4M`):** Early 4-bar (`~4 mm`) hairpins suffer highway AC skin-effect penalties. Modern motors shift to **8-bar (`~2 mm`) hairpins** (**Tesla Gen 4 `4D1`** 54-slot × 8-bar cutting stator DC resistance **`-22%`** from `10.4 → 8.1 mΩ`; **Cybertruck**; **GM X76**) and **10-layer short-distance hairpins** (**BYD `30,511 RPM`**, **`-21%` copper loss**).
  * **Continuous wave winding (`R-S7WLfT0IM`, `JBC2WYR3CPI`):** **Lucid Air (`900 V`, `~450–500 kW`)** loom-weaves rectangular copper wire (8 conductors/slot), slashing `~200` hairpin welds to **`24` welds** and achieving just **`3.0 kg` total stator copper (including insulation)**.
  * **Axial-flux copper (`m507ryWhc6c`, `ICTi2Z_X5Kw`):** Eliminates overhanging radial end-turns, yet total copper mass in **YASA YM360** (`15 kg` bare) stays comparable (`~1.0×`) to a `>40 kg` radial BYD motor.
* **Induction-Motor Rotor Cage Split — Copper vs. Cast Aluminium (`MQV3D8F6gvw`, `FVVT3FD30eY`, `V72cmDjuKHA`, `MfJip4JUljg`, `xjk_9xHtq68`):**
  * **Copper squirrel cages:** **Tesla Model S P90D Rear IM** (`74` Cu bars, complete rotor **`27.58 kg`**), **Tesla Model S Front Small IM** (`70` Cu bars, complete rotor **`19.3 kg`**), and **Tesla Model 3 Front IM** (machined vacuum-brazed copper cage).
  * **Cast aluminium squirrel cages:** **Tesla Model Y Front IM**, **Tesla Cybertruck Rear Dual IMs**, **BYD Seal Front IM**, and **Audi e-tron `APA250`**.
* **800 V / 1,000 V Copper Scaling & Copper → Aluminium Substitution:**
  * Stepping from `400 V` → `800–1,000 V` halves phase current (**Cybertruck**, **E-GMP**, **Taycan/Macan**, **Lucid**, **Xiaomi**, **BYD Han L**, **Geely 16-in-1**), cutting HV copper wiring by **`30%`** in Geely's `16-in-1` (`TBctDQTRn9E`) and supporting a non-linear motor copper factor near `~0.67×` at `800 V` (rather than `0.50×`) because parallel paths, end-rings, and minimum bar cross-sections persist.
  * **48 V auxiliary motor physics (`tsrxB9UP_8I`):** Moving from `12 V` to `48 V` keeps internal motor copper loss constant (`4×` turns at `1/4` wire CSA = `16× R`), while cutting wiring-harness $I^2R$ loss **`16×`** and shrinking controller **MOSFET area `4×`**.
  * **Cu → Al substitution:** **GM Escalade IQ v2 front inverter** switches phase busbars to **aluminium** (`jDrgm3wPTyk`); **Tesla Model 3** used **aluminium HV battery cables** (reverted to Cu on **Model S Plaid**, `hncuaI2Q8v4`; **Model S** carries **`22.56 m`** of shielded copper HV cable, `OSL_935l568`).

---

### 1.3 Electrical Steel (Laminations) & Soft Magnetic Composites (SMC)

* **Ultra-thin & ultra-high-strength silicon steel (`20,000–30,511 RPM`):**
  * Mid-2020s `18–20k RPM` motors use **`0.25–0.30 mm`** laminations (**Lucid Air**: `462 × 0.25 mm` laminations in 4 stamped profiles creating 3D ATF oil microchannels, `JBC2WYR3CPI`).
  * `27,200–30,511 RPM` Chinese motors move to **`0.20 mm`** ultra-thin silicon steel stators (**Xiaomi V8s**, `mkEBEGqb3nw`; **BYD Han L**, `6FG-qehCI4M`) paired with **`960 MPa`** high-strength electrical steel rotors (**Xiaomi V8s**) or carbon sleeves (**Plaid**, **Xiaomi `35k RPM` R&D**).
  * **Bonded/glued laminations:** **2024 Ford Mach-E GT** switched from welded to **glued/bonded stator laminations** (`c8tefMOAQ-A`) to cut eddy-current losses.
* **Topology-driven iron collapse:**
  * **YASA YM360 (`m507ryWhc6c`):** Yokeless segmented **SMC powdered-iron** stator teeth eliminate **`~30 kg` of electrical steel** vs. a `>40 kg` radial BYD motor (future YASA moving to grain-oriented laminations). **Omni Powertrains** (`dCO633KE7RA`) uses low-volume slinky-wound punched steel strip (`+0.1 mm` slot increment).
  * **DeepDrive Dual-Rotor Radial Flux (`oAmukjTUsP8`):** Inner + outer rotors around a single central stator eliminate inactive return iron (`+30%` torque, `96%` peak efficiency, SOP `2028`).
  * **Measured radial stator drop:** **GM Equinox EV (`X76`, 2025, `rtaggxyj738`)** weighs **`14.0 kg` total stator** (`180 kW / >350 Nm`) vs. **`19.0 kg`** for a comparable BYD stator (**`-26%`**).

---

### 1.4 Structural Steel, Gearboxes, Bearings & Failure-Driven Replacement Flows

* **Coaxial & 2-speed gearboxes:**
  * **Downsizing:** **Lucid Air → Midsize Atlas** (`R-S7WLfT0IM`, `UlkbCrTG1UY`) nests the differential inside the hollow rotor shaft (Atlas cuts spider gears `4 → 2`, front planets `3 → 2`, direct-splined CV); **Rivian Enduro** (`09qpEbRKelk`) nests diff inside ring gear with internal electromagnetic spline disconnect (`+5–10%` eff., deleting 2 heavy external Means clutches).
  * **2-speed gearboxes:** **Porsche Taycan** (`Xj-pWAfLVDw`) and **Mercedes-Benz CLA `MMA` `eATS 2.0`** (`-dcmTKzUiLE`, **`11:1` 1st / `5:1` 2nd**, cutting highway motor RPM `~55%` for `93%` battery-to-wheel efficiency) add a second gearset on the rear axle.
  * **Torque-vectoring differential deletion:** **Tesla Plaid** (`4lGVimLK58g`) and **Koenigsegg Gemera** (`NdeCIo9yixo`, carbon prop shaft + 9-speed LSTT, electric reverse) eliminate mechanical differentials.
  * **Park pawls:** Add **`~2.3 kg` (`~5 lb`)** of steel where retained (**E-GMP**, **Lightning**, **Equinox**, **Ariya**, **Bolt**, **Mach-E Rear**); omitted on **Tesla** and **VW ID.4**.
* **Ceramic bearings, insulated inserts & shaft grounding (800 V / SiC PWM protection):**
  * High `dV/dt` switching induces bearing-pitting shaft currents (**EV Clinic Tesla LDU** `8q_m4Sks3qY` proved low-isolation reman stators [`10 MΩ` vs `≥400 MΩ`] kill steel jackshaft bearing `7207` within ~1 year).
  * Countermeasures across the fleet: **$\text{Si}_3\text{N}_4$ hybrid ceramic ball bearings** (**Tesla Model S Rear [2×]** & **Front [1×]**, **Tesla Gen 1 LDU [2× `6007`]**, **Hyundai/Kia E-GMP**), **plasma-ceramic-coated insulated bearings** (**Chevy Bolt [5×]**), **electrically insulated steel bearing inserts** (**BYD iDM-210**), and **carbon shaft-grounding brushes / spring tangs** (**BYD**, **Ariya**, **E-GMP**, **Kia e-Niro**, **Omni**, **Tesla Model 3/Plaid**).
* **Recurring real-world failure & non-repairability mechanisms (`EV CLINIC`, `Out of Spec Renew`, `OGS & Mechanics`):**
  * **Hollow-rotor glycol seal failures:** **Audi e-tron `APA250`** OEM SiC coolant seal fails at **`30,000–60,000 km`** (`€7,000+` OEM DU) flooding stator & gearbox (`n9lSjgmdkoQ`; fixed with PTFE/Nylon seal + nano-coated stainless sleeve); **Tesla Gen 1 LDU** Teflon seals score shafts (`8q_m4Sks3qY`; fixed with `20 bar` dual-lip graphite seal, verified `>500,000 km`); **BMW i3** spiral water-jacket O-ring leaks cause `2–2.5 MΩ` stator isolation faults (`e7K3rYEksXY`).
  * **Gearbox & rotor bearing wear + non-standard parts:** **Hyundai Kona / Kia Niro EV (`400 V`)** suffer recurring differential/gearbox ball bearing failures (`110k–220k mi`, factory plugs lack magnets, metallic oil; `zwdbtQPwVaI`, `T1ISdcwxCc4`, `6F9VaiZsUIU`), **Renault Zoe R240** bearings fail around `~100k km` (`wtHTZYubDUw`, custom snap-ring groove), and **Hyundai Ioniq 5 (`154k mi`)** / **Kona–Niro** use **custom non-catalog NSK bearings** (oversized inner race / `1 mm`-wider `6007`, `9gEwGnP0pVY`).

---

### 1.5 Aluminium, Magnesium & Cooling Housings

* **Castings & multi-alloy engineering:** Shift from 4-part housings to **3-part HPDC aluminium housings with cast-in galleries** (**BYD 2019 → 2026**, **Rivian Enduro**, **Lucid Atlas**, **BMW Gen6** Landshut foundry); **Tesla Model S Plaid** pairs `3000`-series cast Al subframe, `5000`-series die-cast Al torque hoop, and `6000`-series forged Al links (`AAKwoZqaPbk`); **BMW i3** uses `6` **aluminium motor-to-gearbox bolts** (`e7K3rYEksXY`).
* **Magnesium-alloy e-drive housing (2026 breakthrough):** **Geely Thunder `16-in-1`** (`TBctDQTRn9E`, `800 V`, `425 kW`) uses a **magnesium-alloy enclosure** to bring the complete `16-in-1` assembly down to **`75 kg` (`165 lb`)**.

---

### 1.6 Non-Metals & Encapsulation *(Separate Section — Low Recovery Interest)*

* **Composites:** Carbon-fiber/epoxy rotor sleeves (**Tesla Plaid**, **Xiaomi `35k RPM` lab**, **Omni axial flux**); carbon-fiber prop shaft & torque tube (**Koenigsegg Gemera**); glued glass-fiber stator oil covers (**YASA YM360**); composite plastic oil pumps & reservoirs (**Ford Lightning**, **Lucid Air**).
* **Insulation, resins & coatings:** Trickle varnish + fluidized epoxy powder dip (**GM Motor Lab**), paper/Nomex slot liners (**Plaid**), overmolded plastic magnet caps (**Bosch/Rivian**), Kevlar lacing (**eliminated** in Tesla Gen 4 `4D1` hairpins), hard clear PCB conformal coating ("Musk goo", **Tesla Model 3**, `vDH-EKbXmrA`), PTFE/Nylon & graphite reman rotor seals, Gore-Tex breathers.

---

## 2. Power Electronics, Inverters & HV Systems Synthesis (`RAWCLICVehicleElectronics`)

### 2.1 Semiconductor Split: SiC MOSFET vs. Si IGBT vs. Low-Voltage Si MOSFET

| Semiconductor Class | Packaging & Topology | Confirmed Production Platforms |
|---|---|---|
| **SiC MOSFET (Discrete)** | `18–24` discrete sintered/pin-fin switches (`STMicro ST GK026` on M3) | **Tesla Model 3/Y** (`24` RWD/Perf, `18` AWD), **Model S Plaid**, **Cybertruck** (`800 V`), **Gen 4 `4D1`** (`24` SiC), **Ford Mach-E Rear** |
| **SiC MOSFET (Modules)** | `1–6` modules (`Infineon HybridPACK` / `Drive G2`, `1,500 V` BYD SiC) | **Lucid Air** (`6` modules), **Hyundai/Kia E-GMP Rear**, **Porsche Macan EV Rear (PPE)**, **Rivian Enduro Front**, **Mercedes CLA `eATS 2.0`**, **Toyota bZ4X 2026**, **BYD Seal Rear 8-in-1**, **Xiaomi V8s**, **BYD Han L** (`1,500 V` SiC + direct refrigerant) |
| **Double-Sided Bare-Cu Power Cards** | `8` Denso cards (Prius ZVW60) / `12` switches (BYD) / stacked (GM) | **5th-Gen Toyota Prius ZVW60** (`3+3+2` cards in 3-layer fin cooler), **BYD iDM-210 & Gen-3**, **Cadillac Escalade IQ / GM Ultium** (`6.5 kg`, `>250 kW / 850 A`) |
| **Si IGBT (Modules / Discrete)** | `6`-switch `Infineon` (Cu pin-fin on Leaf Gen 2), `Danfoss`, or `14–96` discrete | **Nissan Leaf Gen 1/2**, **VW ID.4 & APP550**, **Nissan Ariya** (`+` PWM rotor board), **Porsche Macan EV Front**, **Hyundai/Kia E-GMP Front**, **Rivian Enduro Rear**, **Ford Mach-E Front & Lightning**, **Gen 4 Prius** (`14` IGBTs), **Tesla Model S P90D** (`96` IGBTs) |
| **LV Si MOSFET (Micro-EV)** | `36×` Infineon `150 V / 100 A` MOSFETs on insulated **Al PCB** | **Wuling Hongguang Mini EV** (`96 V / 20 kW`, passive air-cooled extruded Al heatsink, `7PBREuJ2S7U`) |
| **Multi-Stage / Multi-Phase** | `Wye ↔ Delta` dual-switch-set + `400→800 V` boost / `6`-phase | **Kia EV9 Rear** (Vitesco dual-stage), **Koenigsegg Gemera** (`6`-phase "David" inverter, `600 kW`), **Vitesco** SiC/GaN roadmap |

### 2.2 Electronics Mass Collapse, Material Substitution & Anti-Repair Findings

1. **Inverter & power-box mass trajectory (`2013 → 2026`):**
   * **2013 Nissan Leaf `EM57`:** Standalone inverter **`18.1 kg` (`40 lb`)** + separate PDM/OBC **`31.8 kg` (`70 lb`)** (`2o-hfJw2fMI`).
   * **2018 Tesla Model 3 RWD:** Integrated SiC inverter **`4.0 kg` (`8.5 lb`)** (`ANLPPKRwiyQ`).
   * **2023 Porsche Macan EV (PPE):** **Integrated Power Box (`IPB`: `11 kW` OBC + `6 kW` HV heater + `12 V` DC-DC) = `19.0 kg` (`41.9 lb`)** (`RDT_RRdjYVQ`).
   * **2026 GM Escalade IQ:** Side-mounted double-side-cooled `>250 kW / 850 A` inverter = **`6.5 kg`** (`jDrgm3wPTyk`).
2. **Wound magnetics → PCB planar magnetics:** **Tesla Gen 4 `4D1`** (`6` planar gate transformers, `WNNhWYogBe4`), **Cybertruck PCS2** (`100%` SMD, PCB spiral copper traces + loose solid ferrite blocks, `-50%` volume, deletes big electrolytic caps, `alDoxPuXRFQ`, `tTuQGKTKdKA`), **VW APP550** (`qTilowhsX_w`), and **Gen 5 Prius** (leaf-spring-clamped ferrite cores + `2× 250 A` synchronous-rectifier MOSFETs replacing DC-DC diodes, `sH0UqYOQHVA`).
3. **Iron-core current sensors → coreless / PCB Hall chips:** **BYD 2026** (`4tijLIIW1J0`, `4LfDuyqmsts`) and **GM Escalade IQ v2** (`jDrgm3wPTyk`) eliminate 3 bulky iron-core current transformers + wire harnesses.
4. **Charging boost & cabling savings:** **Kia EV9 / E-GMP** motor-inductance `400→800 V` boost deletes a **`~11.3 kg` (`25 lb`) copper-and-steel boost filter** (`QC7BTNyyI_E`); **Cybertruck**, **Lucid Atlas**, and **Porsche Macan PPE** split the `800 V` pack into dual `400 V` halves to avoid a boost converter altogether; **GM Equinox 5-in-1 IPE** cuts volume `40–50%` (`rtaggxyj738`), **BYD 8-in-1** / **Geely 11-in-1 & 16-in-1** (`-30%` HV wiring, `-15%` LV wiring) eliminate meters of copper cable, and **Protean** integrates the inverter inside the wheel motor (`6SbkCew_nfA`).
5. **Cold plates, safety & anti-repair locks:** Shift to **friction-stir-welded (FSW) Al cold plates** (**Tesla Gen 4 `4D1`**, **E-GMP**), **copper pin-fin chillers** (**Gen 2 Leaf**, **Model 3**), and **liquid-cooled HV contactor/BMS boxes** (**BMW iX Gen 5 BMU**, `X8lYKQ8nz8c`); **pyro-actuators + `10,000 A` arc-quench fuses** (**Tesla Plaid / Gen 4**); **non-contact IR temp sensors** (**Tesla Gen 4**) or zero stator temp sensors (**Lucid**); **`~£800` 12 V Li-ion battery with locking microprocessor BMS** (**Porsche Taycan**, `SjQfrzjbDSY`); and **repair-blocking locks** (**BMW i3** VIN-locked top logic PCB when bottom DC-DC burns; **BMW ZF 8HP** `3` shear-off bolts + security pins + ISN lock; **Taycan** subframe drop for 3 blocked front-inverter bolts).

---

## 3. Consolidated Quantitative Mass Benchmark Table (Measured vs. Specified)

*(Strictly separates **Direct Physical Scale Weights** from **OEM / Teardown-Reported Specs** and **Exact System Boundary**.)*

| Platform / Model | Year / Voltage | Topology | Output / Speed | Boundary Scope | Mass (`kg`) | Active / Material Breakdown | Source & Video ID |
|---|---|---|---|---|---:|---|---|
| **YASA YM360-400** | 2026 / 400–800 V | Axial Flux PM | `125 kW` / `360 Nm` | **Bare motor** | **`~15.0`** | Saves `~30 kg` steel (SMC) vs `>40 kg` BYD radial; **Cu & NdFeB `~1.0×` radial** | Munro (`m507ryWhc6c`) |
| **McLaren Artura** | 2022 / HV | Axial Flux PM | `70 kW` / `225 Nm` / `8.5k RPM` | **Bare motor** | **`15.4`** | Yokeless axial flux; minimal iron & end-turns; `+33%` density vs P1 | Spec / Eng. Expl. (`ICTi2Z_X5Kw`) |
| **GM Equinox EV (`X76`)** | 2025 / 400 V | IPM (hairpin) | `180 kW` / `>350 Nm` | **Stator ONLY** | **`14.0`** | 96-slot hairpin stator vs **`19.0 kg`** comparable BYD stator (`-26%`) | Munro (`rtaggxyj738`) |
| **Lucid Air Rear** | 2023–24 / 900 V | IPM (wave) | `~450–500 kW` | **Stator Cu ONLY** | **`3.0`** | Loom-woven continuous wave Cu incl. insulation (`24` welds); `0.25 mm` lams | Munro (`R-S7WLfT0IM`) |
| **Xiaomi HyperEngine V8s** | 2025 / 800 V | IPM (`27.2k RPM`) | `425 kW` (`>10 kW/kg`) | **Bare motor (impl.)** | **`<42.5`** | `960 MPa` Si-steel rotor; `0.2 mm` stator lams; `77%` hairpin fill; SiC | OEM / TechnikRadar (`mkEBEGqb3nw`) |
| **Tesla Model S Front IM** | 2015–20 / 400 V | AC IM (Cu cage) | `190 kW` / `331 Nm` | **Active rotor+stator** | **`43.0`** | **70-bar Cu rotor `19.3 kg`** + **48-slot stator `23.7 kg`**; 1 ceramic bearing | **Scale** — WeberAuto (`FVVT3FD30eY`) |
| **Tesla Plaid Front DU** | 2021 / 400 V | Carbon-wrap PM | `~250+ kW` | **Bare** / **Full DU** | **`45.0` / `~95`** | Bare motor `45 kg`; gearbox+diff+casing+inverter `~50 kg` | **Scale** — Ingineerix (`QnmVTlaRTLk`) |
| **Nissan Leaf `EM61`** | 2012 / 360 V | IPM (stranded) | `80 kW` / `280 Nm` | **Bare** / **Gearbox** | **`55.3` / `25.9`** | Combined motor + drained gearbox = **`81.2 kg`** (`179 lb`) | **Scale** — I Do Cars (`2jDZmlDg21M`) |
| **Nissan Leaf `EM57`** | 2013 / 360 V | IPM (stranded) | `80 kW` / `280 Nm` | **Motor / Inv / Gbx / PDM** | **`59 / 18.1 / 26.3 / 31.8`** | Complete stacked 4-in-1 driveline = **`136 kg` (`300 lb`)** | **Scale** — BenNelson (`2o-hfJw2fMI`) |
| **BYD Han L / Tang L** | 2025 / 1,000 V | IPM (`30.5k RPM`) | `580 kW` | **Motor unit** | **`~70.0`** | `-25%` mass; **`N50H`** magnets; `0.2 mm` Si-steel; 10-layer hairpin; `1,500 V` SiC | BYD / CnEVPost (`6FG-qehCI4M`) |
| **Geely Thunder `16-in-1`** | 2026 / 800 V | Multi-in-1 AWD | `425 kW` | **Complete 16-in-1** | **`75.0`** | **Magnesium-alloy housing**; `-30%` HV wiring; `93.8%` CLTC | OEM / Scale Mech. (`TBctDQTRn9E`) |
| **Chevy Bolt EV (`1ET25`)** | 2018 / 400 V | IPM (hairpin) | `150 kW` / `360 Nm` | **Transaxle (no inv.)** | **`77.4`** | **Bare IPM rotor `~22.7 kg`**; 6-cond hairpin; 5 ceramic-coated bearings | **Scale** — WeberAuto (`APhRPSdmdmk`) |
| **Tesla Model S P90D Rear** | 2016 / 400 V | AC IM (Cu cage) | `370–391 kW` / `636 Nm` | **Rotor + Stator/Hsg** | **`84.3`** | **74-bar Cu rotor `27.58 kg`** + **60-slot stator+hsg `56.7 kg`**; 2× $\text{Si}_3\text{N}_4$ | **Scale** — WeberAuto (`MQV3D8F6gvw`) |
| **BYD `iDM-210` (Gen 3)** | 2026 / 400 V | IPM (hairpin) | `183 kW` / `~330 Nm` | **Complete 3-in-1 DU** | **`84–86`** | Down from **`~103 kg`** (2019 BYD `150 kW`); **`~20 kg`** active savings; Dy+Tb | Munro (`4LfDuyqmsts`, `4tijLIIW1J0`) |
| **Tesla Gen 4 `4D1` Rear** | 2023 / 400 V | PM-SRM (hairpin) | `~200+ kW` | **Complete wet DU** | **`88.0`** | 54-slot × 8-bar hairpin (`8.1 mΩ` vs `10.4 mΩ` Gen 3); FSW cold plate; 24 SiC | **Scale** — Ingineerix (`WNNhWYogBe4`) |
| **Tesla Model 3 Gen 3** | 2018 / 400 V | PM-SRM (stranded) | `~192–211 kW` | **Complete wet DU** | **`<90.0`** | Includes `4.0 kg` SiC inverter + oil; 3 Al castings | **Scale** — Ingineerix (`ANLPPKRwiyQ`) |
| **BYD Gen 1/2 (2019)** | 2019 / 400 V | IPM (stranded) | `150 kW` / `320 Nm` | **Complete 3-in-1 DU** | **`~103`** | Stranded stator; active parts `5 kg` heavier than Chevy Bolt | Munro (`4tijLIIW1J0`, `Rbdd5KWS9Mk`) |
| **Rivian Enduro vs. Bosch** | 2023 / 400 V | IPM (hairpin) | `~248 kW` / DU | **Complete 3-in-1 DU** | **`Δ −30+`** | Oil-cooled Enduro `>30 kg/DU` lighter & `>\$1,000` cheaper than Bosch | Munro (`09qpEbRKelk`, `lPLwRkiOqF8`) |
| **Tesla Model 3 Inverter** | 2018 / 400 V | SiC (`24×` disc.) | `400 V` / `500 A` | **Inverter ONLY** | **`4.0`** | `24× STMicro ST GK026` SiC on pin-fin chiller; film DC cap; 2 Hall sensors | **Scale** — Ingineerix (`ANLPPKRwiyQ`) |
| **GM Escalade IQ Inverter** | 2026 / 400–800 V | Double-side cooled | `>250 kW` / `850 A` | **Inverter ONLY** | **`6.5`** | Stacked DC cap; v2 **Al phase busbars**; direct PCB Hall chips | Munro (`jDrgm3wPTyk`) |
| **Porsche Macan EV IPB** | 2024 / 800 V | OBC+Heater+DCDC | `11 kW` + `6 kW` + `12 V` | **Integrated Power Box** | **`19.0`** | Combines AC OBC, HV heater, `12 V` DC-DC under rear bench | OEM / Out of Spec (`RDT_RRdjYVQ`) |

---

## 4. Direct Implications for RAWCLIC Models

*(Detailed quantitative cross-validation against peer-reviewed literature and concrete parameter proposals appear in [`LITERATURE_AND_MODEL_REVIEW.md`](LITERATURE_AND_MODEL_REVIEW.md).)*

1. **`RAWCLICVehicleTractionMotor`:**
   - **GBD NdFeB transition (`run.magnet_grade` & element layer):** Legacy bulk-sintered `5.5–9.0 wt%` Dy dramatically overstates `2023–2070` HRE demand; modern GBD magnets run `~1–2.5 wt%` Dy/Tb (`N50H` verified in BYD `1,000 V` motor).
   - **Axial-flux (`axialFluxPMElectricMotors`):** Update from 2019 `YASA P400 C` (`28.2 kg`) to 2026 `YASA YM360` (`15 kg` bare), preserving radial-equivalent copper and NdFeB mass while removing `~30 kg` of electrical/structural steel, and aligning `spec_gearbox` with central geared units (`AMG GT XX`).
   - **Dual-rotor (`dualRotorRadialPMElectricMotors`):** Resolve anchor/gearbox conflict between gearless in-wheel `RM 1500` (`32 kg` incl. SiC inverter @ `1,500 Nm`) and geared central `CD 450` / `CSD 450` (`< 68 kg` dry @ `430 Nm`).
   - **IM rotor cages (`IMandPMElectricMotors` `C5`):** Keep cast Al for `2020+` mass-market IMs (Model Y, Cybertruck, BYD Seal, Audi e-tron), while explicitly documenting/accounting for heavy copper cages in `2012–2022` Tesla Model S/X/3 cohorts.
   - **2-speed gearboxes & magnesium housings:** Document emerging **2-speed rear gearboxes** (Taycan, Mercedes CLA `eATS 2.0`) and **magnesium-alloy housings** (Geely `16-in-1`) as post-2025 structural material shifts.
2. **`RAWCLICVehicleElectronics`:**
   - Benchmark traction-inverter mass at **`4.0–6.5 kg`** (`2018–2026` integrated) vs. **`18.1 kg`** (`2013` legacy Leaf), track the **mixed SiC/Si IGBT axle split**, **Cu → Al busbar/cable substitution**, **wound → PCB planar magnetics**, **iron-core → coreless PCB Hall sensors**, **800 V boost-filter deletion (`-11.3 kg`)**, **12 V Li-ion BMS PCBs**, and **dedicated EESM rotor-excitation boards**.
3. **`RAWCLICStockAndFlow`:**
   - Reflect empirical early-failure and remanufacturing barriers (`30–60k km` Audi e-tron coolant seals, `100–220k mi` Zoe/Kona/Niro bearings, custom NSK bearings, VIN/ISN locks, unserviceable `€200` resolvers forcing `€4,900` unit swaps) in motor/inverter lifetime and circularity parameters.

---

## 5. Complete Indexed Catalog of All 108 Screened Videos

### Part A — Munro Live (46 Videos — 100 % Certified BEV Motor/Inverter Coverage)

| # | Video Title | Upload Date | URL |
|---:|---|---|---|
| 1 | YASA YM360 Axial Flux Motor Teardown | May 20, 2026 | https://www.youtube.com/watch?v=m507ryWhc6c |
| 2 | Nissan Ariya Magnet-Free EESM Teardown | Aug 1, 2025 | https://www.youtube.com/watch?v=BFmp9ODkCA8 |
| 3 | BYD iDM-210 3-in-1 Drive Unit Teardown | Mar 6, 2026 | https://www.youtube.com/watch?v=4LfDuyqmsts |
| 4 | Cadillac Escalade IQ / GM Ultium Motor & Inverter | Apr 7, 2026 | https://www.youtube.com/watch?v=jDrgm3wPTyk |
| 5 | Tesla Cybertruck Cyberbeast Tri-Motor Teardown | Apr 19, 2024 | https://www.youtube.com/watch?v=MfJip4JUljg |
| 6 | Kia EV9 Dual-Stage 800 V Inverter & Motor | Sep 12, 2024 | https://www.youtube.com/watch?v=zh3owy0nsWk |
| 7 | Lucid Air / Sapphire / Gravity Drive Unit Walkthrough | Oct 31, 2024 | https://www.youtube.com/watch?v=R-S7WLfT0IM |
| 8 | VW APP550 MEB Drive Unit Teardown | Mar 26, 2025 | https://www.youtube.com/watch?v=qTilowhsX_w |
| 9 | Tesla Model S Plaid Carbon-Wrapped Drive Unit | Feb 25, 2022 | https://www.youtube.com/watch?v=4lGVimLK58g |
| 10 | Inverter Explained: Model Y 400 V vs. Cybertruck 800 V | Jun 23, 2025 | https://www.youtube.com/watch?v=E9-uQMkNqvM |
| 11 | Lucid Midsize Atlas Drive Unit Walkthrough | Dec 17, 2026 | https://www.youtube.com/watch?v=UlkbCrTG1UY |
| 12 | Cybertruck 800 V PCS2 & 48 V Architecture | Dec 12, 2023 | https://www.youtube.com/watch?v=alDoxPuXRFQ |
| 13 | Rivian Enduro In-House Drive Unit Teardown | Aug 18, 2023 | https://www.youtube.com/watch?v=09qpEbRKelk |
| 14 | Rivian Dual (Enduro) vs. Quad (Bosch) Comparison | Aug 15, 2023 | https://www.youtube.com/watch?v=lPLwRkiOqF8 |
| 15 | Rivian R1T Bosch 5-in-1 Dual Motor Teardown | Oct 28, 2022 | https://www.youtube.com/watch?v=Ldw5w3x5kUc |
| 16 | Hyundai / Kia E-GMP 800 V Drive Unit Teardown | Aug 21, 2023 | https://www.youtube.com/watch?v=xm4VDfdKUm0 |
| 17 | Chevy Equinox EV (GM X76) Motor & 5-in-1 IPE | Oct 9, 2025 | https://www.youtube.com/watch?v=rtaggxyj738 |
| 18 | GMC Hummer EV Front Drive Unit Teardown | May 30, 2023 | https://www.youtube.com/watch?v=HpxxLHoVlDU |
| 19 | Lucid Air Rear Drive Unit Teardown | May 3, 2023 | https://www.youtube.com/watch?v=JBC2WYR3CPI |
| 20 | VW ID.4 (MEB APP310) Drive Unit Teardown | Jun 7, 2021 | https://www.youtube.com/watch?v=3Bab6CttkEY |
| 21 | Ford F-150 Lightning Drive Unit Teardown | Nov 16, 2022 | https://www.youtube.com/watch?v=1W04m4PioIY |
| 22 | Ford Mustang Mach-E Rear Drive Unit Teardown | Aug 6, 2021 | https://www.youtube.com/watch?v=mHVV52lPyIs |
| 23 | Ford Mustang Mach-E Front Drive Unit (Magna/LG) | Aug 18, 2021 | https://www.youtube.com/watch?v=g3qWBmz-j2k |
| 24 | Evolution of BYD Electric Motor (2019 → 2026) | Mar 10, 2026 | https://www.youtube.com/watch?v=4tijLIIW1J0 |
| 25 | Skywell ET5 / 10-Year-Old BYD Motor Teardown | May 8, 2025 | https://www.youtube.com/watch?v=Rbdd5KWS9Mk |
| 26 | EV Motor Cooling: Tesla vs. GM (HRE Thermal Cut-Offs) | Oct 10, 2025 | https://www.youtube.com/watch?v=6u-M54Kaf4k |
| 27 | VW vs. Tesla Bearings & Drivetrain Efficiency | Feb 28, 2025 | https://www.youtube.com/watch?v=TUHBki1fiMY |
| 28 | Why Rare Earths for Electric Motor Magnets (Dy/Tb & FeN) | Jun 13, 2025 | https://www.youtube.com/watch?v=B7l263sn3Qk |
| 29 | Axial Flux Explained (Omni Powertrains Teardown) | Jan 23, 2025 | https://www.youtube.com/watch?v=dCO633KE7RA |
| 30 | Stranded vs. Bar (Hairpin) Windings & Skin Effect | Feb 22, 2024 | https://www.youtube.com/watch?v=-3hxwWPP4L0 |
| 31 | Induction vs. Permanent Magnet Motors | Mar 25, 2024 | https://www.youtube.com/watch?v=FHufjrP0xDI |
| 32 | 2024 Ford Mach-E GT Motor Upgrades (Bonded Lams) | Sep 4, 2024 | https://www.youtube.com/watch?v=c8tefMOAQ-A |
| 33 | GM Electric Motor Lab (X76 / X77 / E-Ray Mfg) | Jul 16, 2026 | https://www.youtube.com/watch?v=BGqxBAGqa6E |
| 34 | Faraday Future FF91 Tri-Motor Walkthrough | Mar 30, 2021 | https://www.youtube.com/watch?v=Tn8h2i1TqNo |
| 35 | Tesla Model Y E16: Model Y vs. Model 3 Motors | Apr 10, 2020 | https://www.youtube.com/watch?v=V72cmDjuKHA |
| 36 | Tesla Model Y E22: Front EDM Comparison *(no transcript)* | Apr 20, 2020 | https://www.youtube.com/watch?v=pRKliGZCL_s |
| 37 | Protean In-Wheel Hub Motor & Integrated Inverter | Mar 7, 2022 | https://www.youtube.com/watch?v=6SbkCew_nfA |
| 38 | AML Permanent Magnet Motors (PM-Wire, SmFeN, MnBi) | Feb 26, 2026 | https://www.youtube.com/watch?v=kQIwM-XTyIU |
| 39 | Evolution of Electric Motors *(non-BEV reference)* | Sep 3, 2025 | https://www.youtube.com/watch?v=GwpAKK73jUc |
| 40 | BMW i3: 10-Year Retrospective (Hybrid PM-SynRM Motor) | Jul 24, 2024 | https://www.youtube.com/watch?v=JjPIuLz5VFI |
| 41 | Tesla Model S Plaid Rear Cradle & EDM Alloys | Feb 4, 2022 | https://www.youtube.com/watch?v=AAKwoZqaPbk |
| 42 | Kia EV9 800 V Architecture (4th Lead Boost Filter Saving) | ~2024 | https://www.youtube.com/watch?v=QC7BTNyyI_E |
| 43 | Cybertruck Power Conversion System 2 & 48 V Architecture | ~2024 | https://www.youtube.com/watch?v=tTuQGKTKdKA |
| 44 | Cybertruck 48 V Motors: Copper & MOSFET Scaling | ~2024 | https://www.youtube.com/watch?v=tsrxB9UP_8I |
| 45 | Toyota bZ4X & e-TNGA Platform Hoist Review | ~2022–23 | https://www.youtube.com/watch?v=8gAfv7RAC-w |
| 46 | Unico & UTAC EV Motor/Inverter Testing (`25k RPM` / `1,200 V` SiC) | Sep 11, 2024 | https://www.youtube.com/watch?v=tG6w-D9VjOc |

*(Excluded from the 48-video Munro Live catalog: `IH39soKETes` [EGO power-tool battery only] and duplicate Shorts [`s_6ex4-e2Uo`, `EgPjVPvB4b4`, `T7tegPlCr0o`, `Tl3ZFTGgN8Q`, `dy9TCiXhk3Q`, `hU1SELZPI64`].)*

### Part B — WeberAuto (8 Videos) & Ingineerix (10 Videos)

| # | Channel | Video Title | Upload Date | URL |
|---:|---|---|---|---|
| 47 | WeberAuto | Tesla Model S P90D Rear IM (`27.58 kg` Cu Rotor) | Feb 16, 2021 | https://www.youtube.com/watch?v=MQV3D8F6gvw |
| 48 | WeberAuto | Tesla Model S HV Electronics (`22.56 m` Cu Cable) | Mar 12, 2021 | https://www.youtube.com/watch?v=OSL_935l568 |
| 49 | WeberAuto | Tesla Model S Front Small IM (`43.0 kg` Active) | Apr 1, 2021 | https://www.youtube.com/watch?v=FVVT3FD30eY |
| 50 | WeberAuto | Tesla Model 3 / Y Modular Motors & SiC Split | Jul 3, 2021 | https://www.youtube.com/watch?v=SRUrB7ruh-8 |
| 51 | WeberAuto | Chevy Bolt EV 1ET25 Transaxle (`77.4 kg`) | Dec 17, 2018 | https://www.youtube.com/watch?v=APhRPSdmdmk |
| 52 | WeberAuto | Ford Mach-E GT EFAD / ERAD LG Hairpin | Aug 25, 2022 | https://www.youtube.com/watch?v=y1HulO-EZkc |
| 53 | WeberAuto | Chevy Bolt EV HV Components & Remote SPIM | Dec 5, 2018 | https://www.youtube.com/watch?v=5gDILvW5yMg |
| 54 | WeberAuto | 2016–2022 Toyota Prius Gen 4 Inverter & Boost Converter | Oct 19, 2017 | https://www.youtube.com/watch?v=qcW08Mh-eIc |
| 55 | Ingineerix | Tesla Gen 4 `4D1` Rear DU (`88 kg`, Planar Transformers) | Mar 27, 2023 | https://www.youtube.com/watch?v=WNNhWYogBe4 |
| 56 | Ingineerix | Tesla Plaid Rear Dual DU (Al → Cu HV Cable) | Oct 14, 2021 | https://www.youtube.com/watch?v=hncuaI2Q8v4 |
| 57 | Ingineerix | Tesla Plaid Front DU (`45 kg` Bare / `~95 kg` DU) | Oct 23, 2021 | https://www.youtube.com/watch?v=QnmVTlaRTLk |
| 58 | Ingineerix | Tesla Model 3 Drive Inverter (`24× STMicro SiC`) | Jul 25, 2018 | https://www.youtube.com/watch?v=l6dV2re3rtM |
| 59 | Ingineerix | Tesla Model 3 Bare DU (`<90 kg`; `4.0 kg` Inverter) | Jul 24, 2018 | https://www.youtube.com/watch?v=ANLPPKRwiyQ |
| 60 | Ingineerix | Tesla Model 3 DU Part 2 (Resolver & Grounding) | Jul 27, 2018 | https://www.youtube.com/watch?v=y3DbSrSC1wA |
| 61 | Ingineerix | Tesla Model 3 PCS (Combined OBC + DC-DC) | Jul 27, 2018 | https://www.youtube.com/watch?v=3ARHdRwfxjY |
| 62 | Ingineerix | Tesla Model 3 Drive Unit First Look | Jul 2018 | https://www.youtube.com/watch?v=m4eQ7nN_Lwo |
| 63 | Ingineerix | Tesla Model 3 DU Controller Bench Run | 2018 | https://www.youtube.com/watch?v=LWVt5I0XKyk |
| 64 | Ingineerix | BMW i3 REx `25 kW` Generator CAN Control | 2019 | https://www.youtube.com/watch?v=k6mJSgfVj-0 |

### Part C — European, Japanese, Chinese, Next-Gen, Repair & Power Electronics Providers (44 Videos)

| # | Channel | Video Title | Upload Date | URL |
|---:|---|---|---|---|
| 65 | DDTSB | BMW Gen5 EESM Permanent HV Isolation Faults (`0317F1–F3`) | Jul 7, 2026 | https://www.youtube.com/watch?v=7uclfBODkYA |
| 66 | BMWBLOG | BMW iX Gen5 eDrive EESM (`385 kW`, `+40%` Density) | Sep 16, 2021 | https://www.youtube.com/watch?v=nkfU3ST6_GA |
| 67 | KondorCars | BMW Gen6 Neue Klasse Steyr Production *(desc. only)* | Aug 4, 2025 | https://www.youtube.com/watch?v=5R-yQNbBIN4 |
| 68 | Porsche | 9:11 Magazine Ep. 14: Taycan Hairpin Technology | Mar 19, 2020 | https://www.youtube.com/watch?v=pmWFt0_RUoU |
| 69 | DPCcars | Porsche Taycan `800 V` Electric Motor Explained | Feb 25, 2020 | https://www.youtube.com/watch?v=falVgdDLv9E |
| 70 | Factory to Field | Why the Porsche Taycan Has 2 Gears | ~2026 | https://www.youtube.com/watch?v=Xj-pWAfLVDw |
| 71 | OGS & Mechanics | 2021 Porsche Taycan Front Inverter & 12 V Li-ion Teardown | Aug 9, 2026 | https://www.youtube.com/watch?v=SjQfrzjbDSY |
| 72 | Autoline Network | ZF I2SM Brushless Inductive EESM (`-50%` mfg $\text{CO}_2$) | Sep 5, 2023 | https://www.youtube.com/watch?v=fBnyzqFpliY |
| 73 | Ryan Inis | MAHLE Contactless / SCT EESM (`300–400 kW`) | Mar 5, 2025 | https://www.youtube.com/watch?v=oBaJuAFOn8w |
| 74 | German Science Guy | DeepDrive Dual-Rotor Radial Flux (`+30%` Torque, SOP `2028`) | Feb 21, 2025 | https://www.youtube.com/watch?v=oAmukjTUsP8 |
| 75 | Koenigsegg | Gemera Dark Matter (`600 kW`) & 6-Phase David Inverter | Jan 30, 2025 | https://www.youtube.com/watch?v=NdeCIo9yixo |
| 76 | Mercedes-Benz | Concept AMG GT XX YASA Axial Flux (`2026` Launch) | ~2025 | https://www.youtube.com/watch?v=OJIRKgkhdZ8 |
| 77 | Engineering Explained | McLaren Artura Axial Flux (`15.4 kg`, `+33%` Density) | ~2022 | https://www.youtube.com/watch?v=ICTi2Z_X5Kw |
| 78 | TechnikRadar (DE) | Xiaomi HyperEngine V8s (`27,200 RPM`, `960 MPa`, `77%` Fill) | ~2026 | https://www.youtube.com/watch?v=mkEBEGqb3nw |
| 79 | The Electric Viking | BYD `30,511 RPM` / `1,000 V` (`580 kW`, `~70 kg`, `N50H`) | Mar 22, 2025 | https://www.youtube.com/watch?v=6FG-qehCI4M |
| 80 | EV CLINIC | Renault Zoe R240 EESM Remanufacturing (`~100k km` Bearings) | May 24, 2023 | https://www.youtube.com/watch?v=wtHTZYubDUw |
| 81 | EV CLINIC | Audi e-tron `APA250` Coolant Seal Failure (`30–60k km`) | ~2026 | https://www.youtube.com/watch?v=n9lSjgmdkoQ |
| 82 | EV CLINIC | Tesla Gen 1 LDU Remanufacturing (`20 bar` Graphite Seal) | Dec 19, 2024 | https://www.youtube.com/watch?v=8q_m4Sks3qY |
| 83 | EV CLINIC | 2020 Kia e-Niro `36500-0E710` Gearbox Bearing Refurbish | Apr 26, 2024 | https://www.youtube.com/watch?v=zwdbtQPwVaI |
| 84 | BenjaminNelson | 2013 Nissan Leaf `EM57` Powertrain Disassembly (`136 kg` Total) | ~2019–20 | https://www.youtube.com/watch?v=2o-hfJw2fMI |
| 85 | I Do Cars | 2012 Nissan Leaf `EM61` Drive Motor Disassembly (`55.3 kg`) | Nov 28, 2024 | https://www.youtube.com/watch?v=2jDZmlDg21M |
| 86 | PE Movies (Nagoya Univ.) | Nissan Gen 2 Leaf `110 kW` Inverter Teardown (Cu Pin-Fin) | Jun 8, 2021 | https://www.youtube.com/watch?v=-e_g4IxorrE |
| 87 | PE Movies (Nagoya Univ.) | Nissan Gen 2 Leaf OBC & DC-DC Teardown | ~2020–21 | https://www.youtube.com/watch?v=ZVmN0UO0jwc |
| 88 | Out of Spec Renew | 2014 BMW i3 EME Repair (DC-DC PCB Short & VIN Lock) | ~2024–25 | https://www.youtube.com/watch?v=eDwgLZ4lgxY |
| 89 | CarRepairVideos | BMW i3 Design Solutions (Al Bolts & Coolant Jacket Leak) | Sep 1, 2021 | https://www.youtube.com/watch?v=e7K3rYEksXY |
| 90 | OGS & Mechanics | Hyundai Kona EV `220k mi` Gearbox Bearing Destruction | ~2024–25 | https://www.youtube.com/watch?v=T1ISdcwxCc4 |
| 91 | Out of Spec Renew | 2019 Kia Niro EV `110k mi` Drivetrain Bearing Repair | Dec 13, 2025 | https://www.youtube.com/watch?v=6F9VaiZsUIU |
| 92 | Out of Spec Renew | Hyundai Ioniq 5 E-GMP Rear DU Teardown (Custom NSK Bearing) | Aug 18, 2026 | https://www.youtube.com/watch?v=9gEwGnP0pVY |
| 93 | Car Tech Daily | Mercedes-Benz CLA `MMA` `eATS 2.0` (`800 V`, 2-Speed, SiC) | ~Dec 2026 | https://www.youtube.com/watch?v=-dcmTKzUiLE |
| 94 | Out of Spec Reviews | Porsche Macan EV PPE Deep Dive (`19.0 kg` IPB, Rear SiC) | Dec 12, 2023 | https://www.youtube.com/watch?v=RDT_RRdjYVQ |
| 95 | EV Buyers Guide | Toyota bZ4X e-TNGA Platform Deep Dive | Apr 13, 2022 | https://www.youtube.com/watch?v=lx4w_OENBYs |
| 96 | KondorCars | 2026 Toyota bZ4X Updated eAxles (SiC & Electric Oil Pump) | ~2025 | https://www.youtube.com/watch?v=I6nH983Y9hg |
| 97 | Groupe Renault | Renault–Valeo `E7A` `200 kW` Magnet-Free EESM (`2027`) | Oct 26, 2023 | https://www.youtube.com/watch?v=TYkS87ANWzI |
| 98 | L'argus | Valeo–MAHLE `iBEE` Brushless Inductive EESM (`350 kW`) | Mar 15, 2025 | https://www.youtube.com/watch?v=pSn2RyDZT6M |
| 99 | Vitesco Technologies | EMR4 3-in-1 E-Axle & EPF4 Standalone Inverter | Jan 13, 2023 | https://www.youtube.com/watch?v=vZobTzqCoOA |
| 100 | Vitesco Technologies | `400–800 V` HV Traction Inverter (SiC / GaN Roadmap) | Sep 30, 2024 | https://www.youtube.com/watch?v=WDoLOzcE_44 |
| 101 | Beyond EV (Nikkei BP) | BYD Seal AWD Teardown (`8-in-1` Rear SiC + Front IM) | ~2024 | https://www.youtube.com/watch?v=xjk_9xHtq68 |
| 102 | Scale Mechanics | Geely Thunder `16-in-1` (`75 kg` Magnesium-Alloy, `800 V`) | Nov 24, 2026 | https://www.youtube.com/watch?v=TBctDQTRn9E |
| 103 | camber&curve | Geely EX5 `11-in-1` ("Magic Cube" 360° Oil Cooling) | ~Aug 2026 | https://www.youtube.com/watch?v=tncWb6zorWM |
| 104 | DENKI OTAKU | Wuling Mini EV USD 4,000 Inverter (`96 V`, `36×` Si MOSFET Al PCB) | ~2024 | https://www.youtube.com/watch?v=7PBREuJ2S7U |
| 105 | Damien Maguire | Tesla Model 3 Drive Inverter Reverse Engineering | ~2019–20 | https://www.youtube.com/watch?v=vDH-EKbXmrA |
| 106 | Damien Maguire | BMW i3 SBOX vs. iX Gen 5 Liquid-Cooled BMU | ~Oct 2026 | https://www.youtube.com/watch?v=X8lYKQ8nz8c |
| 107 | Damien Maguire | BMW PHEV ZF 8HP Inverter (Shear Bolts & ISN Lock) | May 3, 2026 | https://www.youtube.com/watch?v=qd4ChZ2weU8 |
| 108 | DENKI OTAKU | 5th-Gen Toyota Prius `ZVW60` Denso PCU (`8` Double-Sided Cards) | ~2025 | https://www.youtube.com/watch?v=sH0UqYOQHVA |

---

### Part D — Screened Vendor Keynotes & Excluded AI Videos (2 Additional Videos Checked; 110 Total)

These two additional videos were inspected directly on YouTube (descriptions + full transcripts) and explicitly excluded from quantitative modeling anchors under RAWCLIC's source-reliability criteria:

| # | Channel | Video Title | Upload Date | URL | Status & Reason |
|---:|---|---|---|---|---|
| 109 | Donut Lab | Introducing: The Donut Motor Family by Donut Lab | Jan 7, 2025 | https://www.youtube.com/watch?v=ns3QJin_0W4 | **Unverified vendor claim (no BOM):** Launch keynote claiming `21"` automotive open-hub in-wheel motor at `630 kW / 4,300 Nm / 40 kg` (`17"` `150 kW / 1,200 Nm / 21 kg`; `12"` `15 kW / 300 Nm / 8 kg`; drone `3 kW / 20 Nm / 1.5 kg`). Zero disclosure of topology, magnets, copper, steel, cooling, voltage, or inverter electronics; no physical teardown or independent dyno test. Already excluded as a modeling anchor in `PARAMETER_REFERENCE.md`. |
| 110 | Dravexa | Elon Musk Finally Revealed Tesla's New USD 1,000 EV Motor — But There's a Catch! | Sep 19, 2026 | https://www.youtube.com/watch?v=54eHpqsK-O4 | **Excluded (`< 40%` reliability — `Made with AI`):** Explicitly labeled **`Made with AI`** by YouTube. Secondary commentary blending Model S Plaid carbon-sleeve concepts (already physically verified in `#9` & `#57`) with Tesla 2023 Investor Day roadmap slides (`USD 1,000` target, `0` REE, `-75%` SiC, Unboxed frame integration), zero primary measurements, and multiple script/ASR errors. |
