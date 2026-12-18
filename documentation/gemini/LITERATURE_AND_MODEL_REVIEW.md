# Exhaustive Literature, Manufacturer Datasheets & Model Upgrade Review (`RAWCLICVehicleTractionMotor` & `RAWCLICVehicleElectronics`)

**Prepared for:** Matthias Roesslein (Empa) and RAWCLIC Collaborators  
**Date:** 2026-12-18  
**Companion Report:** [`YOUTUBE_TEARDOWN_REPORT.md`](YOUTUBE_TEARDOWN_REPORT.md) (**110 screened YouTube videos** across 29 channels: `108` retained teardowns/walkthroughs + `2` evaluated/excluded vendor/AI entries)  
**Repository Status:** **Read-only research & model-upgrade proposal.** Zero modifications have been made to `src/`, `00_–02_*.py`, `params.xlsx`, or `data/raw/` since Phase 1 (`37/37` V&V PASS). Every proposed upgrade (`U1`–`U7`) awaits Matthias's explicit approval.

---

## Executive Summary

Synthesizing **peer-reviewed 2018–2026 literature**, **national-laboratory teardowns (ORNL, Argonne GREET 2025, EU JRC, Empa, Fraunhofer IZM/IFAM/IKTS)**, **official OEM & Tier-1 manufacturer datasheets (Vacuumschmelze, Proterial, Shin-Etsu, Höganäs, voestalpine, Nippon Steel, Baowu, Nidec, BorgWarner, Vitesco, ZF, Bosch, Dana TM4, Cascadia Motion, YASA, EMRAX, Magnax/Traxial, Equipmake, Koenigsegg, DeepDrive, Protean, Elaphe, AEM, Lucid, VW, Renault, BMW, Huawei, NIO, Infineon, Heraeus)**, **analyst tracking (IEA, IDTechEx, Yole Group, Adamas Intelligence)**, and **110 YouTube teardowns** produces seven concrete scientific conclusions:

1. **Source Fault in `data/raw/10_MaterialElementDefinitions.xlsx` (Unmodified, Reported for Fix in Code):** Keeping `Nd` fixed at `29–32%` while stacking `Dy` (`4–11%`) and `Co` (`4–13%`) produces physically impossible Total Rare Earths (**`TRE = 36.25%` [SH], `38.50%` [UH], `40.00%` [EH]** vs. real commercial sintered $\text{RE}_2\text{Fe}_{14}\text{B}$ **`30–32 wt%`**), inflating `Nd + Pr` by **`+20% to +42%`**, squeezing `Fe` down to `48.25%`, and overstating **`Co` by `4–5×`** (`6–10%` vs. commercial automotive EV NdFeB `0.5–3.0 wt%`, typically `1–2 wt%`).
2. **Grain-Boundary Diffusion (GBD) Slashes HRE `50–70%` (`87.3%` of 2050 Dy Variance):** Confirmed independently across **Vacuumschmelze (`VACODYM xxx DTP`)**, **Proterial (`NEOMAX`)**, **Shin-Etsu**, **Durgun, Sepehri-Amin & Gutfleisch (*Adv. Eng. Mater.* late 2025, DOI `10.1002/adem.202501145`)**, and Munro Live: for EV magnet thicknesses **`≤ 5–8 mm`**, GBD achieves `SH–EH` coercivity at **`0.8–3.0 wt%` Dy/Tb** (`< 0.02–0.04 T` $B_r$ penalty) vs. legacy bulk `5.5–9.0 wt%` Dy.
3. **Complete Manufacturer Database Across All Topologies Resolves Both Spec-Machine Anchors:**
   - **Axial-flux (`YASA YM360-400`):** Official **`15.0 kg` bare** (`125 kW / 360 Nm`, `290 × 65 mm`) sits cleanly alongside **`EMRAX 228` (`12.9–13.5 kg`, `225 Nm`)**, **`Magnax AXF225` (`14 kg`)**, **`EMRAX 268` (`21.4–22.3 kg`, `500 Nm`)**, and **`Magnax AXF275` (`24 kg`, `520 Nm`)** — halving our legacy 2019 `YASA P400 C` (`28.2 kg`) bare mass via electrical/structural steel while keeping copper and NdFeB comparable (`~1.0×`) to radial motors. Central drives (`Mercedes-AMG GT XX`, `Xtrac`) still add a reduction gearbox.
   - **Dual-rotor radial (`DeepDrive CD 450` / `CSD 450`):** Official **`< 68 kg` dry complete central geared EDU** (`~62.5 kg` ex-inverter @ `430 Nm` motor torque, `230–250 kW`), aligning with **Vitesco `EMR4` (`~57 kg`)**, **ZF `EVsys800` (`74 kg`)**, **Lucid (`74 kg`)**, and **Huawei `DriveONE` (`≤ 73–87 kg`)** — whereas our current model scaled the gearless in-wheel **`RM 1500` (`32 kg` incl. SiC inverter @ `1,500 Nm`)** down to `400 Nm` (`12.6 kg` bare motor!).
   - **Donut Lab `21"` (`40 kg / 4,300 Nm / 630 kW`):** Independent engineering critiques confirm severe unverified physics bottlenecks (in-wheel thermal meltdown, `40 kg/corner` unsprung mass, air-gap structural rigidity) — keep excluded as a modeling anchor.
4. **EESM Rotor Copper (`C3`) & IM Rotor Cage (`C5`) Settled by Peer-Reviewed & OEM Evidence:** Drexler (2025) measured **`2.86–4.45 kg` (mean `3.68 kg`)** rotor copper across 9 BMW/Renault/Nissan EESMs (vs. Zenodo's filled-down `10.88 kg`, `2.8×` too high) and **`2.26 kg` (`1.57–3.83 kg`)** cast-aluminium IM rotor cages across 8 modern IMs (vs. historical `2012–2022` Tesla Model S/X/3 copper cages). Meanwhile **Renault Megane E-Tech (`145 kg`)** and **BMW Gen6 EESM (`~125 kg`, `-10%` vs Gen5)** confirm full-system EESM masses.
5. **Emerging Structural & Winding Disruptions (2025–2035):** **Ultra-thin `0.20–0.25 mm` high-Si (`2.4–3.2+ wt%`) electrical steel** (`voestalpine isovac HS`, `Nippon Steel 20HTH`, `Baowu`), **isotropic `7.50 g/cm³` SMC (`Höganäs Somaloy 700HR 5P`)**, **800 V PEEK insulation (`Victrex XPI`, `Syensqo KetaSpire`)**, **$\text{Si}_3\text{N}_4$ hybrid & plasma-ceramic bearings (`Schaeffler`, `>1,000 V`)**, **semi-solid magnesium-alloy housings (`AZ91D`/`AM60B`, `-30% to -35%` mass, SAIC `13.7 kg` case, Geely `75 kg` 16-in-1)**, and **copper-free compressed/cast aluminium windings (`AEM SSRD < 30 kg`, `Fraunhofer IFAM 90%` fill)**.
6. **End-of-Life Circularity Bottlenecks (`EU CRMA 2024/1252`):** **HyProMag GmbH (Pforzheim, Apr 2026, EU CRMA Strategic Project)** proves **`~98%`** HPMS magnet separation efficiency (`-88%` energy, `-80% to -95%` $\text{CO}_2$), yet baseline EU magnet recycling sits **`< 1%`** vs. the binding **25 % EU 2030 target**. Shredding whole motors introduces **`>0.1–0.2%` copper tramp-element contamination** into electrical steel and causes **`~100%` loss of `Au`, `Pd`, and `Ag`** from power-electronics PCBs (`Empa / JRC / Fraunhofer IZM`) unless pre-disassembled.
7. **Complete Traction-Inverter & Power-Electronics Benchmark (`RAWCLICVehicleElectronics`):** Modern SiC inverters shrunk from **`17.9–19.0 kg`** (ORNL 2008 Lexus LS 600h / 2016 BMW i3 / 2013 Leaf `18.1 kg`) down to **`4.0–7.0 kg`** (**Tesla Model 3 `4.0 kg`**, **GM Escalade IQ `6.5 kg`**, **Cascadia `CM200` `6.75 kg`**, **BorgWarner `Viper` `~7 kg`** / `FullSiC` study `3 kg`; **Infineon `HybridPACK Drive G2` module = `760 g`**). Packaging is migrating from $\text{Al}_2\text{O}_3$/$\text{AlN}$ DCB + high-Pb solder → **$\text{Si}_3\text{N}_4$ AMB + silver sintering → copper sintering (`Leadrive SlimPACK-II`)**, with **SiC exceeding `50%` of EV inverter value by `2027–2028`** (`Yole / IDTechEx`).

---

## 1. Secondary Raw Materials — Peer-Reviewed Literature & Material Supplier Data

*(Strictly ordered: Rare-Earth Magnets & Alternatives → Copper & Al Windings → Electrical Steel & SMC → Structural Steel, Bearings & Gearboxes → Aluminium & Magnesium → Recycling/Circularity → Non-Metals last.)*

### 1.1 Rare-Earth Magnets (Nd, Pr, Dy, Tb, Co, Ce/La) & Magnet Manufacturers

* **Commercial Sintered EV NdFeB Stoichiometry (DERA, US DOE, Maurer Magnetic):**
  * Pure $\text{Nd}_2\text{Fe}_{14}\text{B}$ is `26.7 wt% Nd / 72.3 wt% Fe / 1.0 wt% B`.
  * Over-stoichiometric commercial EV grades maintain **Total Rare Earths (`TRE = Nd + Pr + Dy + Tb`) = `30–32 wt%`**, `Fe = 63–68 wt%`, `B ≈ 1.0 wt%`, and **`Co = 0–3.0 wt%`** (typically `1–2 wt%` for corrosion resistance & modest Curie shift).
  * **Adamas Intelligence (2024–2026):** Global fleet passenger PMSM uses **`1.0–2.0 kg`** NdFeB (up to `~3.0 kg` premium), averaging **`~750 g` NdPr oxide equivalent** per light-duty EV.
* **Grain-Boundary Diffusion (GBD) — Peer-Reviewed & Manufacturer Evidence:**
  * **Durgun, Ohmer, Katter, Thul, Steentjes, Sepehri-Amin, Gutfleisch & Dirba (*Adv. Eng. Mater.*, Vol. 27(22), `e202501145`, late 2025, DOI [10.1002/adem.202501145](https://doi.org/10.1002/adem.202501145)):** TU Darmstadt + NIMS + Vacuumschmelze study showing FEM-targeted corner/edge Tb GBD achieves **`3,866 kA/m per wt% Tb` (`4.86 T/wt% Tb`)** with minimal remanence loss (`1.45 → 1.43 T`).
  * **Vacuumschmelze (`VACODYM xxx DTP`, `VACODYM 902 TP` HRE-free), Proterial (`NEOMAX` GBD & HRE-free), Shin-Etsu Chemical:** Commercial GBD cuts Dy/Tb **`50–70%`** with `< 0.02–0.04 T` $B_r$ penalty, subject to a geometric diffusion depth limit of **`≤ 5–8 mm`** (fitting standard EV IPM rotor magnet segments cleanly).

| Grade Class | Max Working Temp | Current `10_MaterialElementDefinitions.xlsx` (Raw File) | Literature Bulk-Alloyed Dy | Modern GBD Process Dy/Tb | HRE Reduction vs. Current Model |
|---|---:|---|---|---|---|
| **H** (`N48H`/`N50H`) | `120 °C` | `2–5 wt%` Dy (`0%` Tb), `2–6%` Co | `~1.5–3.0 wt%` Dy | **`0–0.5 wt%`** (`N50H` BYD `30k RPM`) | `-80% to -100%` |
| **SH** (`N48SH`) | `150 °C` | `4–7 wt%` Dy (`0–0.5%` Tb), `4–8%` Co | `3.0–4.2 wt%` Dy | **`0.8–1.5 wt%` Dy** (or `~0.2%` Tb) | **`-73% to -85%`** |
| **UH** (`N42UH`) | `180 °C` | `6–9 wt%` Dy (`0–1.0%` Tb), `6–10%` Co | `4.5–6.5 wt%` Dy | **`1.0–2.0 wt%` Dy/Tb** | **`-73% to -87%`** |
| **EH** (`N45EH`) | `200 °C` | `8–10 wt%` Dy (`0–1.0%` Tb), `8–12%` Co | `8.0–11.0 wt%` Dy | **`2.0–3.0 wt%` Dy/Tb** | **`-67% to -78%`** |

* **Light-REE Substitution & Rare-Earth-Free Permanent Magnets:**

| Magnet Family | Status (`2024–2026`) | $(BH)_{\max}$ (`MGOe`) | $B_r$ (`T`) | Motor Mass / Material Trade-Off | Key Sources |
|---|---|---:|---:|---|---|
| **NdFeB (GBD)** | Dominant (`>75%` BEV share) | `35–47+` | `1.2–1.5` | Benchmark torque density; `~1–3 wt%` HRE via GBD | VAC, Proterial, IDTechEx, Durgun 2025 |
| **Toyota La/Ce-NdFeB** | OEM developed | High-temp EV | — | Cuts Nd **`-50%`**, **`0%` Dy/Tb**, replaces w/ $\text{Ce}_{3/4}\text{La}_{1/4}$ (`20×` cheaper) + 10× grain refinement | Toyota Global, 2020–26 literature |
| **Hard Ferrite** | Commercial 2W / entry EV | `3–5` | `0.4–0.5` | `90–98%` cheaper magnet, but **`+20% to +40%` motor mass & volume penalty** | IDTechEx, DiVA/Chalmers, Stanford |
| **Niron FeN ($\text{Fe}_{16}\text{N}_2$)** | Pilot / early commercial | Higher than ferrite | Mod–High | Earth-abundant Fe/N, high resistivity; backed by Stellantis, GM, Alvier | Alvier, MDPI 2024–26 |
| **$\text{SmFeN}$** | R&D / niche bonded | `15–30+` | `1.0–1.2` | Decomposes on sintering → polymer-bonded (lower density, no eddy loss) | DiVA/Chalmers, AML |
| **$\text{MnBi}$** | Lab / pre-pilot | `6–12+` | `0.6–0.8` | Coercivity *increases* with temp; Bi cost & brittleness limit scale | IDTechEx, MDPI |

### 1.2 Copper, 800 V Scaling, Aluminium Windings & Magnet-Free Topologies
* **800 V Stator Copper & PEEK Insulation:** Raising bus voltage `400 V → 800 V` halves phase current, while high-slot-fill rectangular hairpins (`60–77%`) cut copper mass (`Drexler 2025`, `Schaeffler`). To handle `≥ 1,600 V` SiC overshoot without blowing up slot insulation volume, OEMs adopt thin extruded **PEEK magnet wire (`Victrex XPI`, `Syensqo KetaSpire`)** preserving high copper fill (`powerelectronicsnews`, `victrex.com`).
* **Copper-Free / Aluminium-Wound Motors:**
  * **Advanced Electric Machines (`AEM SSRD`):** Rare-earth-free AND **copper-free** reluctance motor using compressed **aluminium coils**; **`< 30 kg`** passenger car unit delivering **`308 kW` peak / `138 kW` cont. / `378 Nm` @ `30,000 RPM`** (`10.4 kg` demonstrator; claims `+15%` WLTP range).
  * **Fraunhofer IFAM cast aluminium coils:** Die/investment-cast Al coils achieve up to **`90%` slot fill**, offsetting Al's lower conductivity while cutting mass and cost.
  * **2026 Peer-Reviewed Comparative LCAs:** **Hsieh et al.** (Chalmers, *Int. J. LCA* Mar 2026, DOI [10.1007/s11367-026-02610-7](https://doi.org/10.1007/s11367-026-02610-7); PhD Thesis [10.63959/chalmers.dt/5788](https://doi.org/10.63959/chalmers.dt/5788)), **Washio & Akatsu** (*WEVJ* Mar 2026, DOI [10.3390/wevj17030157](https://doi.org/10.3390/wevj17030157), `163 Nm` 6-variant Cu vs Al / PMSM vs PMaSynRM comparison), and **Ferdouse et al.** (*WEVJ* May 2026, DOI [10.3390/wevj17050249](https://doi.org/10.3390/wevj17050249), `~106 kg` PMSM production & recycling LCA).
  * **Drexler, Kampker, Born et al.** (RWTH Aachen PEM, *e & i* Jul 2025, DOI [10.1007/s00502-025-01331-3](https://doi.org/10.1007/s00502-025-01331-3)): 46 motors benchmarked; **BMW Gen5 EESM rotor Cu `2.86–4.45 kg` (mean `3.68 kg`, `n = 9`)**; **8 modern IMs all cast-aluminium cages averaging `2.26 kg` (`1.57–3.83 kg`)**.

### 1.3 Electrical Steel, Soft Magnetic Composites (SMC) & Structural Alloys
* **Thin-Gauge Electrical Steel (`0.20–0.25 mm` NOES):** **voestalpine (`isovac HS`)**, **Nippon Steel (`20HTH`)**, and **Baowu** alloy **`2.4–3.2+ wt%` Si** for ultra-high-speed (`20,000–30,500 RPM`) stators, with high-strength rotor grades reaching **`300–650+ MPa`** yield (and Xiaomi's specialized rotor steel reaching `960 MPa`).
* **Soft Magnetic Composites (SMC):** **Höganäs `Somaloy 700HR 5P`** (`7.50 g/cm³`, isotropic 3D flux, compressive yield `~110 MPa` / ultimate `~530 MPa`) underpins yokeless axial-flux stators (YASA).
* **800 V Ceramic / Coated Bearings (`Schaeffler`):** Hybrid **$\text{Si}_3\text{N}_4$ ceramic balls** and **plasma-sprayed oxide-ceramic coatings (`>1,000 V` breakdown)** interrupt SiC shaft-discharge currents and cut centrifugal inertia above `15,000–20,000 RPM`.
* **Magnesium-Alloy E-Drive Housings (`AZ91D`, `AM60B`, semi-solid HPDC):** Substituting Al (`2.70 g/cm³`) with Mg (`1.74–1.77 g/cm³`) cuts housing mass **`30–35%`** (**SAIC** mass-produced semi-solid Mg e-drive case **`13.7 kg`**; **Geely Thunder `16-in-1`** **`75 kg`** total), reducing vehicle energy use `4–6%` while improving EMI shielding and gear-whine damping; corrosion/creep addressed via RE/Ca micro-alloying, semi-solid pore elimination, and micro-arc oxidation (MAO) + conversion/powder coatings.

### 1.4 End-of-Life Circularity, Recycling Recovery Rates & Policy (`EU CRMA`)
* **Short-Loop Magnet Recycling (`HyProMag GmbH` Pforzheim, commissioned Apr 2026, EU CRMA Strategic Project; `Heraeus Remloy`; `SusMagPro`; `REEsilience`):** Hydrogen Processing of Magnet Scrap (**HPMS**) reaches **`~98%` separation efficiency**, **`-88%` energy**, and **`-80% to -95%` $\text{CO}_2$** vs. primary rare-earth mining.
* **Policy vs. Reality Gap:** Baseline EU magnet recycling input rate is **`< 1%`** (`~3–4%` overall REE) against the binding **EU Critical Raw Materials Act (`Regulation 2024/1252`) 2030 target of `≥ 25%` domestic recycling** (plus scrap-export restrictions under `RESourceEU`).
* **Shredder Contamination Bottleneck (Argonne / Chowdhury; ChemRxiv / NIST / MDPI `2022–2026`):** Shredding whole motors introduces **`>0.1–0.2%` copper "tramp element" contamination** into electrical steel scrap (causing hot-shortness and downcycling) and contaminates NdFeB powders with Ni-Cu-Ni coatings/epoxy. Pre-shredder **robotic disassembly + thermal demagnetization** is mandatory to capture closed-loop credits.

---

## 2. Comprehensive Manufacturer & National-Lab Mass Benchmark Tables

*(Strictly separating **Boundary Scope**: `Bare Motor`, `3-in-1 / Multi-in-1 EDU`, `Axial / Raxial Bare Motor`, `In-Wheel Hub`, and `Inverter / PCU Only`.)*

### 2.1 National-Lab Physical Teardowns (ORNL & Borealis/McMaster — Independent Scale Weights)

| Vehicle / Model | Topology & Rating | Total Motor (`kg`) | Stator (`kg`) | Rotor (`kg`) | Stator Cu (`kg`) | NdFeB (`kg`) | Housing (`kg`) | Source |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **2012–13 Nissan Leaf (`EM57`)** | IPM, `80 kW / 280 Nm` | **`58.0`** | — | **`16.45`** | `~5.12` | **`1.895`** (`1.96`) | — | ORNL / US DOE |
| **2014–16 BMW i3** | PM-SynRM, `125 kW / 250 Nm` | **`42.0`** | **`20.8`** | **`14.2`** | `~3.0–3.6` | `~1.1–1.2` | **`6.9`** (+1 brg) | ORNL / US DOE |
| **2017 Chevy Bolt (`1ET25`)** | 6-cond hairpin IPM, `150 kW / 360 Nm` | `77.4` *(w/ gbx)* | — | `17.0` *(core+mag `11.6`)* | **`6.8–6.9`** | **`1.8–2.5`** | — | ORNL / Borealis-McMaster / WeberAuto |
| **2010–16 Toyota Prius** | IPM, `60–73 kW / 207 Nm` | — | — | — | — | **`0.77–0.93`** | — | ORNL / US DOE |

### 2.2 Official OEM & Tier-1 Complete e-Axle / Drive-Unit Datasheets (Motor + Gearbox + Inverter)

| Manufacturer & Unit | Topology & Voltage | Peak / Cont. Power (`kW`) | Peak Torque (`Nm`) | Total Mass (`kg`) | Boundary Scope & Notes |
|---|---|---:|---:|---:|---|
| **Vitesco `EMR4`** | PMSM, `400 / 800 V` | `80–230` (boost `350`) | `~300` (motor) | **`~57`** | `-25%` lighter than `EMR3` (`76 kg`); 3-in-1 |
| **DeepDrive `CD 450` / `CSD 450`** | Dual-rotor radial, `450–850 V` | `230–250` / `100–145` | **`430`** (motor) / `3,800–4,250` (wheel) | **`< 68`** (`~62.5` ex-inv.) | Complete 3-in-1 dry incl. `6–10:1` gearbox & SiC inv. (`deepdrive.tech`) |
| **Huawei `DriveONE` (150 / 250 kW)** | PMSM 3-in-1, HV | `150` / `250` | — | **`≤ 73` / `≤ 87`** | Official Huawei 3-in-1 ePowertrain spec |
| **ZF `EVsys800`** | PMSM, `800 V` SiC | `275` / `206` | `5,200` (wheel) | **`74.0`** | Ultra-compact 3-in-1 (`~70 Nm/kg` wheel) |
| **Lucid Air Road DU (Zeus)** | Wave-wound IPM, `900 V` SiC | `500` | — | **`74.0`** | Complete 3-in-1 + coaxial diff (`3.0 kg` stator Cu); motorsport DU `32 kg` |
| **Geely Thunder `16-in-1`** | Multi-in-1, `800 V` | `425` (AWD) | — | **`75.0`** | **Magnesium-alloy enclosure**, `-30%` HV wiring |
| **NIO `925 V` e-Drive** | 3D oil IPM, `925 V` SiC | `340` | — | **`~79`** | `4.3 kW/kg` official power density |
| **Nidec `Ni150Ex`** | PMSM 3-in-1, `400 V` | `150` | `3,100–3,900` (wheel) | **`83–91`** | Gen 1 production e-Axle |
| **VW `APP310` / `APP550`** | Hairpin IPM, `400 V` IGBT | `150` / `210–240` | `310` / `545–560` (motor) | **`~90`** | `APP550` holds `APP310` envelope at `+40–75%` output |
| **BMW `Gen6` EESM Rear** | Magnet-free EESM, `800 V` | `200–300` | — | **`~125`** | `-10%` weight vs. Gen5; Neue Klasse (front = ASM) |
| **Renault Megane E-Tech EESM** | Magnet-free EESM, `400 V` | `160` | `300` | **`145`** | Incl. transmission/clutch (`-10%` vs. Zoe) |
| **BorgWarner `HVH250` / Cascadia** | Hairpin IPM, `400–800 V` | `150–375` | `425–500` (motor) | **`34–35` / `57` / `64`** | Cartridge `34–35 kg`; housed `SS-250` w/ pump+HEX `57 kg`; `iM-225` w/ `CM200` inv. `64 kg` |
| **Dana TM4 `SUMO LD / MD / HD`** | Commercial direct / e-Axle | `200–500` | `775–4,000` | **`81–87` / `220` / `337`** | Light-duty to heavy-haul commercial benchmark |

### 2.3 Official Axial-Flux, Raxial-Flux, In-Wheel Hub & Copper-Free Motor Datasheets

| Manufacturer & Model | Topology | Voltage | Peak / Cont. Power (`kW`) | Peak / Cont. Torque (`Nm`) | Mass (`kg`) | Boundary Scope & Independent Notes |
|---|---|---|---:|---:|---:|---|
| **EMRAX `228`** | Axial Flux PM | `50–830 V` | `124` / `75` | `220–230` / `130` | **`12.9–13.5`** | Bare motor dry (`6,500 RPM`, `emrax.com`) |
| **Magnax / Traxial `AXF225`** | Yokeless Axial PM | HV | `170` | — | **`~14.0`** | Bare motor (`traxial.com`) |
| **YASA `YM360-400`** | Yokeless Axial PM (SMC) | `400–800 V` | `125` | **`360`** | **`15.0`** | Series bare motor (`290 × 65 mm`); Munro confirms `~30 kg` steel saving, Cu & NdFeB `~1.0×` radial; 2025 prototypes `13.1 kg / 550 kW` & `12.7 kg / 750 kW` |
| **EMRAX `268`** | Axial Flux PM | `100–830 V` | `210` / `101–117` | `500` / `250` | **`21.4–22.3`** | Bare motor dry (`4,500 RPM`, `emrax.com`) |
| **Magnax / Traxial `AXF275`** | Yokeless Axial PM | HV | `300` | `520` | **`~24.0`** | Bare motor (`98%` eff.) |
| **YASA `P400 R` / `P400 C`** | Yokeless Axial PM (2019) | `800 V` | `160` | `370` / `200` | **`24.0` / `28.2`** | Legacy 2019 anchor (`4.2 kg` housing) |
| **Koenigsegg `Quark`** | Raxial Flux PM | `800 V` | `250` | `600` | **`28.5–30.0`** | Bare motor (`koenigsegg.com`) |
| **AEM `SSRD`** | **REE- & Cu-Free** (Al coils) | HV | `308` / `138` | `378` (`30k RPM`) | **`< 30.0`** | Passenger unit (`10.4 kg` demo, `advancedelectricmachines.com`) |
| **Equipmake `HPM-400` / `APM-200`** | Axial / High-Speed PM | `750 V` | `400` / `220` | `250` / `450` | **`30` (`40` w/ inv.) / `42`** | `APM-200` adds `9 kg` epicyclic gearbox |
| **Koenigsegg `Dark Matter`** | 6-Phase Raxial PM | `800 V` | `600` | `1,250` (`8.5k RPM`) | **`39.0`** | Bare motor (paired w/ 6-phase David inverter) |
| **Elaphe `M700`** | In-Wheel Direct Drive | `400 V` | `75` / `50` | `700` | **`20–25`** | Hub motor (excl. brake) |
| **DeepDrive `RM 1500`** | Dual-Rotor In-Wheel | `200–420 V` (`800 V` opt.) | `150` / `80` | `1,500` / `750` | **`32.0`** (`25` opt.) | Dry **incl. integrated SiC inverter & hub** (`deepdrive.tech`) |
| **Elaphe `L1500`** | In-Wheel Direct Drive | `400 V` | `110–113.6` | `1,500` | **`33.3`** | Excl. brake/bearing (**active part mass = `12.1 kg`**!) |
| **Protean `Pd18` (Gen 5)** | In-Wheel Direct Drive | `400 V` | `80–103` / `54–60` | `1,250–1,500` / `650` | **`36–39`** | **Incl. integrated inverter** (`proteanelectric.com`) |
| **Elaphe `Sonic.1`** | In-Wheel Direct Drive | `800 V` | `255–300` / `200` | `1,600–1,700` / `1,000–1,100` | **`38–40`** | Unsprung motor assembly (`21"` rim, `in-wheel.com`) |
| *Donut Lab `21"` (Excluded)* | *Open-Hub In-Wheel* | *Unstated* | *`630` (claimed)* | *`4,300` (claimed)* | *`40.0` (claimed)* | *Unverified vendor keynote; zero BOM; independent critiques flag thermal, unsprung-mass & air-gap physics* |

---

## 3. Power Electronics, Traction Inverters & Market Share (`RAWCLICVehicleElectronics`)

### 3.1 Measured & Official Inverter / Power-Module Masses

| Unit / Supplier | Semiconductor & Cooling | Peak Power / Voltage | Mass (`kg`) | Material & Packaging Highlights | Source |
|---|---|---|---:|---|---|
| **Infineon `HybridPACK Drive G2`** | Power module ONLY (SiC/IGBT) | `400–800 V` | **`0.76`** (`760 g`) | Baseplate + $\text{Si}_3\text{N}_4$/$\text{Al}_2\text{O}_3$ substrate + Ag sinter | `infineon.com` |
| **BorgWarner `FullSiC` Study** | SiC MOSFET | `800 V` | **`3.0`** | Ultra-compact study benchmark | `borgwarner.com` |
| **Tesla Model 3 RWD Inverter** | `24×` STMicro SiC discrete | `~200 kW` / `400 V` | **`4.0`** | Pin-fin liquid chiller; welded Cu busbars; film DC cap | Scale — Ingineerix |
| **GM Escalade IQ Inverter** | Double-side cooled bare die | `>250 kW` / `850 A` | **`6.5`** | v2 **aluminium phase busbars**; PCB Hall chips | Munro (`jDrgm3wPTyk`) |
| **Cascadia Motion `CM200`** | Si IGBT (`DX`/`DZ`) | `225 kW` / `480 V` | **`6.75`** | Integrated liquid-cooled standalone | `cascadiamotion.com` |
| **BorgWarner `Viper` Inverter** | Double-sided SiC switch | `400–800 V` | **`~7.0`** | Active dry inverter package | `borgwarner.com` |
| **Bosch `INVCON 3.3`** | Si / SiC industrial/OHW | `400–800 V` | **`10.0`** | Ruggedized standalone enclosure | `bosch-mobility.com` |
| **2017 Toyota Prius PCU** | Double-sided IGBT + boost | `53 kW` (`600 V` boost) | **`10.8`** (`8.4 L`) | `11.5 kW/L` (`21.7 kW/L` ex-boost) | ORNL / US DOE |
| **2008 Lexus LS 600h PCU** | Legacy IGBT + boost | `110 kW` | **`17.9`** (`13.7 L`) | `6.15 kW/kg`, `8.03 kW/L` | ORNL / US DOE |
| **2013 Nissan Leaf Inverter** | Legacy IGBT (3-layer) | `80 kW` / `360 V` | **`18.1`** | Separate `31.8 kg` PDM/OBC | Scale — BenNelson |
| **2016 BMW i3 PCU (`EME`)** | Legacy IGBT + DC-DC + HVJB | `125 kW` / `400 V` | **`19.0`** | `13.4 kW/L` peak | ORNL / US DOE |

### 3.2 Inverter BOM, Packaging Evolution & Precious-Metal Recycling (`Yole`, `Fraunhofer IZM`, `Nordelöf`, `Empa`)
* **Scalable LCI BOM (`Nordelöf et al., Int. J. LCA 2018/2019`, DOIs `10.1007/s11367-018-1503-3`, `-1491-3`, validated within `14%` across 10 inverters):** Al housing/heatsink **`50–75%`** (`39–79%`), DC-link metallized polypropylene film capacitor **`3–27%`** (`0.2–5.7 kg`), Cu laminated busbars **`1–13%`** (total inverter Cu **`15–25%`**), power modules **`0.5–2.8 kg`** (active Si/SiC dies `~0.2%` of module mass = `10–50 g`), steel `5–10%`, PCBs/plastics `10–15%`, minor metals (`Ag/Sn/Ni`) `1–3%`.
* **Packaging & Critical-Material Shifts (`2022–2026`, `Yole / System Plus / Fraunhofer IZM / Heraeus`):**
  * **Ceramics:** $\text{Al}_2\text{O}_3$/$\text{AlN}$ DCB → **$\text{Si}_3\text{N}_4$ AMB substrates** (`>700–800 MPa`, `80–130 W/m·K`; silver-free brazing like Heraeus `Condura.ultra`).
  * **Interconnects:** High-Pb solder → **silver (`Ag`) sintering** → emerging **copper (`Cu`) sintering** (`Leadrive SlimPACK-II`, slashing Ag cost while lifting thermal capability).
  * **SiC die area:** Typically **`12–35 mm²`** per switch (`750–1,200 V`); `200 mm` (8-inch) SiC wafer expansion driving **SiC MOSFETs past `50%` of new EV traction-inverter value by `2027–2028`** (`Yole / IDTechEx`), while Si IGBTs retain a `USD 13B` global market in 400 V budget/HEV/secondary-axle tiers.
  * **Precious-metal loss in ELV shredding (`Empa / Fraunhofer IZM / JRC`):** `Au` (contact pads/wire bonds), `Pd` (MLCCs, thick-film resistors), and `Ag` (sintering pastes) dominate LCA metal-depletion and toxicity scores, suffer **`~100%` loss in standard ELV shredding**, and require mandatory pre-shredder dismantling into WEEE hydrometallurgical/pyrometallurgical refining.

---

## 4. Forensic Audit of Current `RAWCLICVehicleTractionMotor` Outputs vs. Empirical Reality

### 4.1 Source Fault in `data/raw/10_MaterialElementDefinitions.xlsx` (Unmodified)

Measured directly from our persisted Phase-1 Monte Carlo draws (`data/consolidated/draws/PMElectricMotors__*__magnet_element_fractions.npy`):

| Grade Scenario | Current `Nd` | Current `Pr` | Current `Dy` | Current `Tb` | Current **`TRE` (`Nd+Pr+Dy+Tb`)** | Physical Sintered `TRE` | Current **`Co`** | Commercial EV `Co` | Current **`Fe`** | Physical `Fe` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`SH` (150 °C)** | `25.61%` | `4.89%` | `5.50%` | `0.25%` | **`36.25%`** | `30–32%` | **`6.00%`** | `0.5–3.0%` | `56.00%` | `63–68%` |
| **`UH` (180 °C)** | `25.61%` | `4.89%` | `7.50%` | `0.50%` | **`38.50%`** | `30–32%` | **`8.00%`** | `0.5–3.0%` | `51.75%` | `63–68%` |
| **`EH` (200 °C)** | `25.61%` | `4.89%` | `9.00%` | `0.50%` | **`40.00%`** | `30–32%` | **`10.00%`** | `0.5–3.0%` | **`48.25%`** | `63–68%` |

* **Impact:** `Nd + Pr` is overstated by **`+20% to +42%`** across `SH–EH`, `Co` is overstated **`4–5×`**, `Fe` is squeezed down to `48.25%`, and legacy bulk `Dy` (`5.5–9.0%`) overstates post-2023 GBD `Dy` (`0.8–3.0%`) by **`3–5×`**.

### 4.2 Current `400 Nm` (`2020, 400 V`) Model Masses vs. Measured & Datasheet Benchmarks

| Motor Type | Current Model @ `400 Nm` | Independent Benchmark | Gap Identified |
|---|---|---|---|
| **`PMElectricMotors`** | **`98.33 kg`** (`lam 35.78`, `Cu 6.98`, `mag 2.49`, `steel 34.58`, `Al 18.51`) | 2019 BYD `~98 kg` ex-inv.; Bolt `77.4 kg` (`360 Nm`); 2023–26 BYD/Tesla/VW `80–86 kg` ex-inv. | **Strong 2020 base mass agreement**; element layer (`TRE`, `Co`, `GBD Dy`) is the key fix. |
| **`EESMElectricMotors`** | **`102.32 kg`** (`Cu 16.92`: stator `6.68` + **rotor `10.24`**) | Drexler (2025) 9 BMW/Renault/Nissan EESM rotors = **`2.86–4.45 kg` (mean `3.68 kg`)** | **`C3` unresolved:** Rotor Cu is **`~2.8×` too high** (`zero-interval` blocking audit defect). |
| **`IMandPMElectricMotors`** | **`92.53 kg`** (**`conductiveBars = 0 kg`**) | Drexler (2025) 8 modern IMs = **`2.26 kg` (`1.57–3.83 kg`)** cast Al cage (Tesla S/X/3 Cu cage) | Blank `conductiveBars` omits `~2.0–2.3 kg` Al cage. |
| **`axialFluxPMElectricMotors`** | **`29.45 kg`** (**NO gearbox**; `YASA P400 C` `28.2 kg`) | **YASA `YM360-400` (`15.0 kg` bare @ `360 Nm`)** + central gearbox (`AMG GT XX` / `Xtrac`) | Legacy 2019 anchor overstates bare structural steel (`11.1 kg`), while `spec_gearbox=False` omits central gearbox (`~31 kg`). |
| **`dualRotorRadialPMElectricMotors`** | **`44.32 kg`** (`RM 1500` scaled down → **bare motor only `12.6 kg`**, `0.43 kg` magnet!) | **DeepDrive `CD 450` / `CSD 450`** = **`< 68 kg` dry** (`~62.5 kg` ex-inv. @ `430 Nm`) | Scaling gearless `1,500 Nm` `RM 1500` down to `400 Nm` understates central-drive mass & magnet sharply. |

---

## 5. Recommended Model & Statistical Upgrade Plan (`U1`–`U7`, Awaiting Approval)

| ID | Target | Proposed Change | Quantified Impact |
|---|---|---|---|
| **U1** | **Stoichiometric NdFeB & Time-Evolving GBD** (`src/params_schema.py` + `src/composition.py`, raw workbook untouched) | Enforce `TRE ∈ [0.30, 0.32]`, `Co ∈ [0.005, 0.030]`, `Fe` balance (`65–67%`), and logistic **2020→2030 GBD transition** (`SH 0.8–1.5%`, `UH 1.0–2.0%`, `EH 1.8–3.0%` Dy; `0–0.8%` Tb) while preserving `SH/UH/EH` StockAndFlow `draws/` compatibility. | Fixes `+20–42%` `Nd+Pr` bias, `4–5×` `Co` bias, and `3–5×` `2030–2070` `Dy` overstatement (`87.3%` GSA driver). |
| **U2** | **Resolve `C3` EESM Rotor Copper** | Replace Zenodo's filled-down `10.88 kg` with Drexler (2025) rotor-to-stator Cu ratio `[0.55, 0.85]` (mean `0.70`) drawn per segment (`~3.85 kg` seg C, `~4.7 kg` @ `400 Nm`, `~8.1 kg` AWD seg F). | Closes the **last blocking audit defect** (`zero-interval`) and removes `~5.5 kg/veh` phantom Cu. |
| **U3** | **Update Axial-Flux Anchor (`YASA YM360-400`) & Gearbox Scope** | Anchor at **`15.0 kg` bare @ `360 Nm`** (`lam 0.40, Cu 0.22, mag 0.15, steel 0.13, Al 0.10`) + set `spec_gearbox = True` so all 5 topologies share the exact central-geared boundary (`~47 kg` @ `400 Nm`). | Aligns axial flux with 2026 production data (`~30 kg` steel saving, realistic Cu & NdFeB mass). |
| **U4** | **Fix DeepDrive Anchor (`DeepDrive CD 450`)** | Anchor at **`62.5 kg` dry ex-inverter @ `430 Nm`** (`lam 0.1184, Cu 0.1120, mag 0.0208, steel 0.4448, Al 0.3040`) with `spec_gearbox = False` (gearbox already inside `CD 450`) → `~60.5 kg` @ `400 Nm` (`1.26 kg` NdFeB = `-50%` radial). | Eliminates the `12.6 kg` bare-motor extrapolation artifact (`0.43 kg` magnet). |
| **U5** | **Close Blank `IMandPMElectricMotors` Rotor Cage (`C5`)** | Populate 4 blank `conductiveBars` rows with Drexler's cast Al cage `2.26 kg [1.57, 3.83]` (proportionally borrowed from rotor lamination shape); document `2012–2022` Tesla Cu-cage sensitivity. | Closes the blank rotor-cage gap cleanly with zero negative draws. |
| **U6** | **Out-of-Sample Empirical V&V & Before-vs-After Report** (`02_verify_statistics.py`) | Add Section 7 validating `2012–2026` trajectories directly against **ORNL (`Leaf/i3/Bolt`)**, **Tier-1 (`Vitesco EMR4`, `ZF EVsys800`, `Nidec`, `Huawei`, `BorgWarner HVH250`)**, and **YouTube teardowns (`BYD 2019→2026`, `GM X76`, `Tesla 4D1`, `Lucid Air`)**, plus exact before-vs-after impact tables. | Rigorous independent V&V ready for manuscript & SI. |
| **U7** | **Handoff to `RAWCLICVehicleElectronics` & `RAWCLICStockAndFlow`** | Run a **full Monte Carlo & statistical audit** on `RAWCLICVehicleElectronics` first, then integrate `4.0–7.0 kg` vs `18.1 kg` inverter masses, `SiC >50%` transition, `Si3N4` AMB + `Ag→Cu` sintering, planar magnetics, Al busbars, and EoL disassembly/shredding recovery rates. | Prevents legacy statistical errors from propagating across sibling BEV models. |
