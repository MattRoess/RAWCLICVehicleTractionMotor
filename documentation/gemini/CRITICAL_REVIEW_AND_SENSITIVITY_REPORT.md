# Critical Review, Multi-Model Comparison, Global Sensitivity Analysis, and Level-of-Trust Qualification of BEV Traction-Motor Material Composition (2010–2070)

**Date:** 2026-12-19  
**Scope:** Independent empirical, physical, and stochastic evaluation of the `RAWCLICVehicleTractionMotor` pipeline (`Stages 00–03`, $N = 200\text{'}000$ factored epistemic + aleatory Monte Carlo draws across 7 orthogonal primary motor categories, 61 annual production years `2010–2070`, 3 voltage classes `400 / 800 / 1'000 V`, and 3 sintered magnet temperature grades `SH / UH / EH`).  
**Repository Classification:** Public (`main` branch, CC BY 4.0; zero NDA or proprietary third-party teardown spreadsheets included).  
**Trust Qualification Standard:** RAWCLIC Trust & Credibility Scale `v1.0` (`../TRUST_QUALIFICATION_SCALE.md`), deterministically verified against `statistical_tests.trust` (`max_diff = 1.42e-14`).

> [!IMPORTANT]
> **Secondary Raw Materials Priority:** Every comparison, sensitivity decomposition, boundary stress test, and 2070 outlook in this review orders **metals and their alloys strictly first** — heavy rare earths (`Dy`, `Tb`), light rare earths (`Nd`, `Pr`), cobalt (`Co`), stator/rotor copper (`Cu`), electrical steel laminations, structural/gearbox steel, aluminium (`Al`), and magnesium (`Mg`). Non-metallic insulation, resins, and lubricants carry negligible secondary metallurgical recovery value and are treated strictly as system-boundary trade-offs.

---

## 1. Executive Synthesis: Verified Strengths vs. Quantified Structural Gaps

| Dimension | Verified Strengths of Upgraded Pipeline (`00`–`03`) | Quantified Gaps & Boundaries Exposed by This Review |
|---|---|---|
| **Physical Hardware & Bills of Materials** | • **7 orthogonal primary categories** eliminate legacy `SynRM → PMSM` lumping (`PMaSynRMElectricMotors`: `-43.6 %` magnet vs. PMSM) and dropped pure induction (`IMElectricMotors`: exact `0.000 kg` REE).<br>• **Zero blocking audit defects (`39 → 0`)**: `C3` EESM rotor copper resolved via Drexler (2025) (`3.58` vs. `3.68 kg/motor`, `-2.7 %`); `C5` IM+PM cast-Al rotor cage populated (`2.26 kg`).<br>• **Exact `anchor_year` vintage fidelity (`max_err = 0.85 %`):** 2016 BMW i3 (`42.14 / 42.0 kg`), 2026 YASA YM360-400 (`14.87 / 15.0 kg`), 2026 DeepDrive CD 450 (`62.15 / 62.5 kg`). | • **Single-Motor 2023–2024 Tier-1 e-Axle Gap (`+39 % to +74 %`):** Base `M5` sits above single-motor 3-in-1 units (`VW APP550 83 kg`, `Vitesco EMR4 51.5 kg`, `ZF EVsys800 68 kg`, `Lucid Air 68 kg`) because Zenodo `PMElectricMotors` at `450–600 Nm` blends `~1.4–1.6` motors/vehicle (AWD+RWD) and post-2023 downsizing outpaced `-1 %/yr`.<br>• **Internal Split Teardown Deficit for Spec Topologies:** Neither `YASA YM360-400` nor `DeepDrive CD 450` has a destructive component-weighed public teardown (`±25 %` share prior applied).<br>• **Omitted Auxiliary Hardware (`S4`, `S6`):** Direct oil-cooling pump/heat exchanger (`+3.5 kg`), `800 V` PEEK/Nomex insulation & ceramic bearings, and Chinese semi-solid magnesium (`AZ91D`) housings sit in sensitivity scenarios rather than the primary table. |
| **Magnet Chemistry & Critical Elements** | • **Stoichiometric `RE2Fe14B` + logistic GBD (`2020→2030`)** fixes raw-workbook `TRE ≈ 36.3 %` (`→ 30–32 %`) and `Co = 6 %` (`→ 0.5–3.0 %`) without touching `data/raw/`, satisfying `max|sum - 1| = 5.55e-16`.<br>• Matches independent IEA / JRC / Adamas (2025–2026) automotive HREE loading (`0–3.6 wt%` Dy+Tb). | • **Unmeasured EU OEM Grade Distribution (`75.0 %` of 2050 Dy variance):** No OEM publishes fleet-wide `SH / UH / EH` magnet-grade shares or ICP-MS/XRF assays.<br>• **Dysprosium-to-Terbium Substitution Risk (`S7`):** Swapping `1.15 wt% Dy` for `0.80 wt% Tb + 0.40 wt% Dy` cuts Dy by **`-69 %`** (`28.7 → 8.8 g`) while multiplying Terbium demand **`5.1×`** (`3.4 → 17.6 g`, against global Tb mine output `~5×` smaller than Dy). |
| **Stochastic Engine & Global Sensitivity** | • **`43 / 43` independent V&V checks PASS (`0` failed):** PIT `A² / CvM / W₁ / TOST` under BH-FDR (`q = 0.48–0.82`); `0 / 190` `PCG64DXSM` stream rejections (`max R²-HSIC = 0.0153`); `max_rel_MCSE ≤ 0.119 %`; split-half `W₁/IQR ≤ 0.0052`; RQMC Sobol' agrees to `0.116 %`; Gaussian vs. Student-$t_4$ copula width delta `0.43–1.25 %`.<br>• **100 % exact factored per-draw epistemic propagation** (`69` `.npy` arrays, `834 MB`, reconstruction `max_rel_err = 1.06e-07`). | • **Trajectory Structure Drives `12–36 %` of 2050 Cu / Nd / Steel Variance:** Two-regime RWTH Aachen 2026 calibration (`M6`) drops 2050 `800 V` copper `-31.3 %` (`3.53 → 2.42 kg`) and electrical steel `-25.3 %` (`27.31 → 20.41 kg`) relative to smooth exponential `M5`, capping `U2` robustness (`R = 42`).<br>• **Fleet Architecture Mix Dominates EU Demand (`90.1 %` of 2050 Fleet Nd Variance):** Motor-level mass & trajectory account for only `5.2 %` of 2050 European fleet Nd variance; discrete fleet architecture scenarios (`T1 / T2 / T3`) are mandatory in `RAWCLICStockAndFlow`. |

---

## 2. Critical Evaluation of External Literature & RWTH Aachen (2025–2026) Benchmarks

### 2.1 New Primary Evidence & Data Availability Audit

| Source | Coverage & Sample | Key Physical Findings | Raw Data Availability |
|---|---|---|---|
| **Drexler, Kampker, Born et al. (2025)**, *e+i* 142, 312–345 (`doi:10.1007/s00502-025-01331-3`) | `46–48` EU/US traction motors (`31` EVs, `2018–2023`; A2Mac1 + PEM teardowns) | Base for Zenodo torque regressions; EESM rotor Cu `3.68 kg [2.86, 4.45]`; 8/8 modern IM rotor cages cast Al (`2.26 kg [1.57, 3.83]`); hairpin transition `-7.6 %/yr` lamination & `-8.6 %/yr` Cu during `2018–2023`. | **Restricted:** Underlying A2Mac1 teardown tables are proprietary; only aggregated statistics & figures are published. |
| **Drexler, Kampker, Born, Hartmann, Schmänk & Dreyer (Nov 6, 2026)**, *Energies* 19(21), 5324 (`doi:10.3390/en19215324`) | **`115` Chinese-market traction motors (`80` EVs, `2019–2025`; DARWIN/MOVO + PEM teardowns)** | Average PMSM peak power density rose **`+45 %`**, from **`1.68 kW/kg` (2019)** to **`2.43 kW/kg` (2024–2025)** (`2.7 kW/kg` in 2025; outliers `4.08–4.24 kW/kg` on BYD Tang L / NIO ET9); rapid shift to **direct rotor/stator oil cooling** with glued lamination stacks; widespread **magnesium-alloy housings** in China. | **Partially open:** Open-access **Appendix A (Tables A1–A4)** lists all 115 motors (OEM, model, topology, location, performance); raw component mass tables come from **Movo Autodatas (`DARWIN`)** and require commercial permission. |
| **Kampker, Heimes, Born, Stöckler et al. (Dec 2025)**, PEM RWTH Aachen Whitepaper (*Key Materials in Electric Motors*) | Strategic EU supply-chain assessment | `~91 %` Chinese REE refining, `~94 %` sintered NdFeB; 10–15 yr horizon for non-Chinese supply chains; highlights Cu recycling & EU `~10 %` semiconductor share. | Open PDF whitepaper (no raw teardown dataset). |
| **IEA / Adamas Intelligence / JRC (2025–2026)** | Global EV NdFeB & HREE market tracking | Typical BEV traction magnet `1.0–2.0 kg` NdFeB; modern automotive HREE loading averages **`0–3.6 wt%` Dy+Tb** via GBD; Western Dy oxide rose `~$365 → >$400/kg` (`2025–2026`) after April 2025 Chinese export controls. | Aggregated market statistics only; no public motor-level BoM CSVs. |
| **ORNL / DOE, Borealis–McMaster, Fraunhofer DeMoBat** | Individual vehicle teardowns (`Leaf`, `BMW i3`, `Chevy Bolt`, `Prius`, disassembly studies) | Component-weighed physical masses (`42.0 kg` bare / `1.15 kg` NdFeB on BMW i3; `58.0 kg` bare / `1.90 kg` NdFeB on Leaf; `77.4 kg` / `2.15 kg` NdFeB on Bolt). | Tabulated in individual PDF reports; no unified open machine-readable bulk CSV. |

### 2.2 Four Analytical Traps Identified in the RWTH Aachen Benchmarking Corpus
1. **Power Density (`kW/kg`) Is Not Torque-Matched Vehicle Mass Reduction:** Because $P = T \cdot \omega$, increasing speed from `15'000` to `25'000–30'000 rpm` shrinks rotor/stator active length and drives `kW/kg` up `+45 %` (`-31 %` kg/kW). However, wheel torque still scales with air-gap volume $D^2 L$, requiring higher reduction ratios (`12:1–15:1` vs. `9:1`) and additional gearbox steel/lubrication. Model `M6` therefore explicitly lags structural steel (`w_amp = 0.55`) behind active laminations/copper (`0.82–0.84`).
2. **Cooling Architecture Is No Longer a Simple Europe-vs.-China Split:** `METHODOLOGY.md §4.3` originally modelled Europe as direct oil-cooled and China as housing water-cooled. `Drexler et al. (2026)` demonstrates rapid 2023–2025 adoption of **direct rotor/stator oil cooling** across Chinese `800 V` drives as well; cooling is now primarily a **generation and power-class variable** (`<150 kW` water vs. `>150 kW / 800 V` direct oil).
3. **Zero Elemental Assay Data (No ICP-MS / XRF):** Neither Aachen paper chemically assays sintered magnet blocks for `Nd / Pr / Dy / Tb / Co` wt%; elemental recovery flows must still rely on stoichiometric GBD modelling.
4. **Magnesium-Housing Criticality Swap:** Chinese adoption of semi-solid magnesium (`AZ91D`) housings reduces housing weight `-32 %` (`S4`), but substitutes aluminium for primary magnesium (`>85 %` Chinese supply concentration), representing a criticality swap rather than a risk-free lightweighting gain for European fleets.

---

## 3. Before-vs.-After Impact & Seven-Model Structural Comparison (`M0–M6`)

### 3.1 Before-vs.-After Impact (`M0 → M5` at `400 Nm`, Secondary Raw Materials First)

From [03_before_vs_after.csv](file:///Users/rm/Documents/GitHub/RAWCLICVehicleTractionMotor/data/composition/03_before_vs_after.csv):

| Motor Category | Material / Element | Year | Previous `M0` | Upgraded `M5` `P50 [P2.5, P97.5]` | Δ `P50` | Mechanism |
|---|---|---:|---:|---:|---:|---|
| Permanent-magnet | **Dysprosium (`SH 150 °C`)** | 2020 | `0.137 kg` | `0.091 [0.072, 0.110] kg` | **`-33.6 %`** | Physical stoichiometry vs. raw workbook `5.5 %` |
| Permanent-magnet | **Dysprosium (`SH 150 °C`)** | 2050 | `0.104 kg` | `0.021 [0.015, 0.029] kg` | **`-79.6 %`** | Logistic GBD (`1.15 %` Dy) + full epistemic spread |
| Permanent-magnet | **Neodymium (`SH 150 °C`)** | 2020 | `0.636 kg` | `0.565 [0.511, 0.625] kg` | **`-11.2 %`** | `TRE` corrected `36.3 % → 31.0 %` |
| Permanent-magnet | **Neodymium (`SH 150 °C`)** | 2050 | `0.485 kg` | `0.463 [0.395, 0.535] kg` | **`-4.5 %`** | GBD frees Nd share inside `31 %` TRE; true `±15 %` band |
| Permanent-magnet | **Cobalt in magnet (`SH`)** | 2050 | `0.114 kg` | `0.032 [0.010, 0.056] kg` | **`-71.6 %`** | Commercial EV Co `0.5–3.0 %` vs. raw `6.0 %` |
| Permanent-magnet | **Copper (`800 V`)** | 2050 | `3.604 kg` | `3.529 [2.841, 4.344] kg` | `-2.1 %` | Full epistemic spread (`±21 %`) on floor, rate, `800 V` |
| Magnet-reduced reluctance *(NEW)* | **Permanent magnet (`NdFeB`)** | 2020 | `2.485 kg` *(old lump)* | `1.401 [1.023, 1.895] kg` | **`-43.6 %`** | 2016 ORNL BMW i3 (`anchor_year = 2016`) |
| Externally excited (`EESM`) | **Total copper (`400 V`)** | 2020 | `16.92 kg` | `11.30 [9.69, 13.33] kg` | **`-33.2 %`** | `C3` resolved via Drexler rotor Cu (`0` blocking) |
| Induction + PM (`IM+PM`) | **Aluminium (incl. cage)** | 2020 | `18.88 kg` | `19.33 [17.33, 22.12] kg` | `+2.4 %` | `C5` populated (`2.26 kg` cast-Al cage) |
| Pure induction *(NEW)* | **Permanent magnet (`NdFeB`)** | 2020 | *(absent)* | `0.000 [0.000, 0.000] kg` | — | Drexler 8-IM composite (`103.2 kg` total, `0 g` REE) |
| Axial-flux (`YASA YM360-400`) | **Total mass w/ gearbox** | 2020 | `29.45 kg` *(bare)* | `48.47 [47.17, 50.00] kg` | `+64.6 %` | Fixed central-gearbox scope + `anchor_year = 2026` |
| Dual-rotor radial (`CD 450`) | **Permanent magnet (`NdFeB`)** | 2020 | `0.430 kg` | `1.333 [0.995, 1.753] kg` | **`+209.9 %`** | Central geared `CD 450` (`anchor_year = 2026`) |

### 3.2 Competing Structural Models (`M0–M6` at `400 Nm`, `2050`, Permanent-Magnet Drive)

From [03_model_comparison.csv](file:///Users/rm/Documents/GitHub/RAWCLICVehicleTractionMotor/data/composition/03_model_comparison.csv):
- **Power-Law Physics (`M2`):** All five materials scale sub-linearly with torque (`magnet β = 0.589`, `copper β = 0.634`, `lamination β = 0.609`, `steel β = 0.559`, `aluminium β = 0.553`); both pure power-law (`R² = 0.8595–0.8606`) and offset $T^{0.75}$ (`R² = 0.8608–0.8609`) edge out linear OLS (`R² = 0.8575–0.8576`).
- **Independent Bottom-Up Per-Machine (`M3`, zero Zenodo input):** Corroborates `M5` closely at `400 Nm (2020)` (`Nd -5.0 %`, `800 V Cu -2.7 %`, `electrical steel -4.4 %`, `total -7.8 %`).
- **Two-Regime RWTH Aachen 2026 Trajectory (`M6`) vs. Smooth Exponential (`M5`) in `2050`:**

| Metric (`400 Nm`, `2050`, PMSM) | `M0` Legacy | `M1` Det. Base | `M2` Power-Law | `M3` Bottom-Up | `M4` Tech S-Curve | **`M5` Prod. Epistemic** | **`M6` Two-Regime Aachen** |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Dysprosium (`SH`, kg)** | `0.1043` | `0.0218` | `0.0224` | `0.0208` | `0.0212` | **`0.0213`** | **`0.0179`** (`-16.0 %`) |
| **Neodymium (`SH`, kg)** | `0.4851` | `0.4725` | `0.4836` | `0.4496` | `0.4590` | **`0.4634`** | **`0.3871`** (`-16.5 %`) |
| **Cobalt in magnet (`SH`, kg)** | `0.1137` | `0.0331` | `0.0334` | `0.0315` | `0.0322` | **`0.0323`** | **`0.0271`** (`-16.1 %`) |
| **Copper (`800 V`, kg)** | `3.6044` | `3.6044` | `3.6841` | `3.5069` | `3.2290` | **`3.5288`** | **`2.4237`** (`-31.3 %`) |
| **Electrical steel (kg)** | `27.912` | `27.912` | `28.574` | `26.693` | `25.269` | **`27.312`** | **`20.406`** (`-25.3 %`) |
| **Total drive mass (`400 V`, kg)** | `82.453` | `82.453` | `84.474` | `75.809` | `75.587` | **`81.168`** | **`65.770`** (`-19.0 %`) |

### 3.3 Boundary & Material-Disruption Sensitivities (`S1–S7`, `400 Nm`, `2030`)

From [03_disruption_sensitivities.csv](file:///Users/rm/Documents/GitHub/RAWCLICVehicleTractionMotor/data/composition/03_disruption_sensitivities.csv):

| Scenario (`2030`, `400 Nm`) | `Nd` (kg) | `Dy` (g) | `Tb` (g) | `Cu` (kg) | Elec. Steel (kg) | `Al` (kg) | `Mg` (kg) | Total (kg) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Base `M5` (`800 V`, `SH` GBD)** | `0.543` | `28.7` | `3.4` | `4.22` | `32.1` | `17.4` | `0.0` | `89.0` |
| **`S1` Gearless In-Wheel Hub (`2× RM 1500/Elaphe`)** | `0.282` | `14.9` | `1.8` | `5.27` | `14.5` | `27.8` | `0.0` | `54.0` |
| **`S2` 100 % Ferrite `PMa-SynRM`** | `0.000` | `0.0` | `0.0` | `4.64` | `40.2` | `19.4` | `0.0` | `105.0` |
| **`S3` Cu- & REE-Free Al-Wound (`AEM SSRD`)** | `0.000` | `0.0` | `0.0` | `0.00` | `28.9` | `21.4` | `0.0` | `62.0` |
| **`S4` Semi-Solid Mg Housing (`AZ91D`)** | `0.543` | `28.7` | `3.4` | `4.22` | `32.1` | `0.0` | `11.8` | `83.4` |
| **`S5` Legacy Pre-2022 Cu-Cage IM** | `0.000` | `0.0` | `0.0` | `13.82` | `36.0` | `17.4` | `0.0` | `108.0` |
| **`S6` Explicit EU Oil-Cooling Hardware (`§4.3`)** | `0.543` | `28.7` | `3.4` | `4.22` | `32.1` | `19.9` | `0.0` | `92.5` |
| **`S7` Terbium-Rich GBD Swap (`0.80 % Tb + 0.40 % Dy`)** | `0.543` | **`8.8`** (`-69 %`) | **`17.6`** (**`5.1×`**) | `4.22` | `32.1` | `17.4` | `0.0` | `89.0` |

---

## 4. Unified 6-Metric Global Sensitivity Analysis (`2050`)

All six estimators (`PRCC`, Gamboa Rank-Sobol $S_1$, Chatterjee $\xi_n$, Borgonovo $W_1$, Da Veiga $R^2$-HSIC, exact Shapley effects with $R^2 = 0.980–0.998$) agree across every output ([03_structural_gsa.csv](file:///Users/rm/Documents/GitHub/RAWCLICVehicleTractionMotor/data/composition/03_structural_gsa.csv)):

| 2050 Output (`400 Nm` / EU Fleet) | `P50 [P2.5, P97.5]` | #1 Driver (Shapley) | #2 Driver (Shapley) | **Structural Model Choice** | 2020 Data Fit |
|---|---:|---|---|---:|---:|
| **Dysprosium (per vehicle)** | `28.0 [15.6, 54.7] g` | **Temperature grade (`75.0 %`)** | Within-grade Dy share (`21.3 %`) | `0.8 %` | `0.4 %` |
| **Neodymium (per vehicle)** | `0.459 [0.390, 0.533] kg` | **Refinement rate (`28.7 %`)** | Pr share (`21.7 %`) | **`15.8 %`** | `9.8 %` |
| **Copper `800 V` (per vehicle)** | `3.46 [2.80, 4.30] kg` | **`800 V` copper factor (`53.1 %`)** | Refinement rate (`23.4 %`) | **`12.2 %`** | `6.2 %` |
| **Electrical steel (per vehicle)** | `26.6 [23.6, 30.6] kg` | **Refinement rate (`42.9 %`)** | **Model structure (`35.7 %`)** | **`35.7 %`** | `13.6 %` |
| **EU Fleet-Wide Neodymium** | `0.222 [0.133, 0.308] kg` | **Magnet-free share (`50.6 %`)** | **Reluctance share (`25.7 %`)** + chemistry (`13.8 %`) | **`90.1 %` fleet mix** | `5.2 %` motor mass |

---

## 5. Three-Era Composition Outlook (2020–2070)

Extrapolating the `2019–2025` downsizing wave (`+45 %` kW/kg in Aachen 2026) linearly to 2070 violates electromagnetic and metallurgical physics, whereas holding `-1 %/yr` from `2020` understates near-term factory downsizing. Physically, traction-motor composition follows three distinct regimes:
1. **Wave Completion & Geopolitical Substitution (`2026–2035`):** Universal GBD + oil-cooled `SH` rotors cut per-motor Dy `-70 % to -85 %` vs. 2020 (with severe **Dy → Tb** bottleneck risk, `S7`); export controls drive European adoption of `EESM`, `PMa-SynRM` (ferrite or NdFeB-lean), and `IM`, shifting fleet Nd down `-35 % to -60 %` while partially offsetting `800 V` Cu savings through wound-rotor `EESM` copper (`+50–70 %` more Cu than PMSM).
2. **Hard Electromagnetic & Mechanical Floors (`2035–2050`):** Non-oriented electrical steel saturation (`2.0–2.1 T`), copper slot-fill ceiling (`75–80 %` + high-frequency AC losses), theoretical `RE2Fe14B` remanence, and rotor burst/gearbox-ratio limits (`~25'000–30'000 rpm` practical ceiling) flatten per-motor intensities near hard floors (`45–65 %` of 2020 mass). Further reductions arise from topology shifts (axial-flux SMC, dual-rotor, ferrite/Al-wound reluctance).
3. **Circularity & Alloy-Substitution Era (`2050–2070`):** Per-motor mass stabilizes while `2015–2025` Dy-rich EoL vehicles return as a high-grade secondary heavy-REE urban mine feeding short-loop HPMS/re-sintered GBD magnet production; long-term wildcards include non-REE magnets (`Fe16N2`, `MnBi`, `L10-FeNi`, currently TRL 3–5) and compressed/cast aluminium windings (`S3`) under tight global copper supply.

---

## 6. Deterministic Level-of-Trust Scorecard (`RAWCLIC Trust & Credibility Scale v1.0`)

Computed deterministically in Stage `03` ([03_trust_scorecard.csv](file:///Users/rm/Documents/GitHub/RAWCLICVehicleTractionMotor/data/composition/03_trust_scorecard.csv)) and verified bit-for-bit against `statistical_tests.trust` (`max_diff = 1.42e-14`), honoring the **Non-Interference Rule** (scores sit strictly beside Monte Carlo intervals, never as multipliers) and the **Anti-Inflation Rule** (disclosure cannot lift `P` or `E`):

| Model Layer (`COU`) | Profile `[V, P, R, E, B]` | Bottleneck | Exact $T$ (`5 %` Rounded) | Rating | Primary Gap Limiting Credibility |
|---|---|---|---:|---|---|
| 1. Monte Carlo engine, stoichiometry & factored draws (`U1`, software) | `[98, –, 92, 95, –]` | `R` | `95.0 %` (`95 %`) | **Very High** | None blocking; verified `43/43` checks, `MCSE ≤ 0.12 %` |
| 2. 2020 radial PMSM & EESM base material inventory (`U1`) | `[96, 86, 84, 78, 72]` | `B` | `82.4 %` (`80 %`) | **High** | Single- vs. multi-motor blending in Zenodo (`+20–24 %` Bolt/Model 3); oil hardware in `S6` |
| 3. Stoichiometric NdFeB & GBD magnet element chemistry (`U1`) | `[98, 72, 76, 72, 70]` | `B` | `76.0 %` (`75 %`) | **High** | Zero OEM-disclosed EU fleet `SH/UH/EH` shares; Dy → Tb swap in `S7` |
| 4. Spec-anchored architectures (`PMa-SynRM`, `IM`, Axial, Dual-Rotor) (`U1`) | `[95, 67, 68, 64, 72]` | `E` | `71.7 %` (`70 %`) | **Moderate-High** | No destructive teardowns of internal splits for `YASA YM360-400` or `DeepDrive CD 450` |
| 5. 2023–2026 single-motor high-integration Tier-1 e-axles (`U1`) | `[95, 60, 68, 46, 62]` | `E` | `63.3 %` (`65 %`) | **Moderate-High** | `M5` sits `+39–74 %` above single-motor 3-in-1 axles (multi-motor base + fast post-2023 drop) |
| 6. 2030–2070 per-vehicle trajectories (`U2`: Physical Stress Test) | `[96, 48, 42, 68, 72]` | **`R`** | `64.1 %` (`65 %`) | **Moderate-High** | `M6` Aachen-calibrated S-curve diverges `-19 % to -31 %` from `M5` in 2050; `800 V` Cu prior |
| 7. 2035–2070 literal market demand (`U3`: Unconditional Forecast) | `[96, 22, 20, 15, 35]` | **`E`** | `33.8 %` (`35 %`) | **Moderate-Low** | `90.1 %` of 2050 EU fleet Nd variance is fleet architecture mix (requires `StockAndFlow` scenarios) |

**Context-Separated Study Roll-Ups (`statistical_tests.trust`):**
- **`U1` Physical Unit / Near-Term Inventory (`Layers 1–5`):** **`77.7 %` (`80 %`, High)**
- **`U2` Conditional What-If / Physical Stress Test (`Layer 6`):** **`64.1 %` (`65 %`, Moderate-High)**
- **`U3` Unconditional Long-Term Forecast (`Layer 7`):** **`33.8 %` (`35 %`, Moderate-Low)**

### Exact Primary Measurements Required to Cross `≥ 85 %` Across Inventory Layers
1. **Accredited ICP-MS / XRF elemental assays** of `≥ 10` post-2023 European production traction-motor magnets (quantifying true fleet `SH / UH / EH` distribution and `Dy / Tb` ratio — lifts Layer 3 `P` & `E` above `85`).
2. **Destructive component-weighed teardowns** of one series `YASA YM360-400` axial-flux unit and one `DeepDrive CD 450` dual-rotor unit (replaces `±25 %` derived splits — lifts Layer 4 `P` & `E` above `85`).
3. **Machine-level `2023–2026` single-axle bill-of-materials calibration** (e.g., licensed access to RWTH Aachen DARWIN/A2Mac1 component weights or destructive teardowns of `VW APP550`, `BMW Gen6 EESM`, `Valeo E7A`, `Vitesco EMR4`) separating 1-motor RWD/FWD from 2-motor AWD axles cleanly (closes Layer 5 `E` gap from `46` to `> 80` and narrows `M5` vs. `M6` divergence on Layer 6 `R`).

---

## 7. Publication Figure Suite (`FigureTests v0.13.0`: `0` Faults Across All `12` Figures)

All `12` project figures (`01_material_efficiency.png` through `12_prototype_before_after_epistemic.png`) render in `Luciole` with Swiss `1'000` numeric formatting, zero interior gridlines, a verified `7`-color USWDS/Tol colorblind-safe palette (`min normal CAM02-UCS = 23.7`, `min CVD CAM02-UCS = 12.7`), and **`0 / 37` `FigureTests v0.13.0` faults** (reduced from `285` total pre-upgrade faults), verified pixel-by-pixel prior to publication embedding. The complete supplementary manuscript chapter referencing all `12` figures sits at `documentation/gemini/APPENDIX_TRACTION_MOTOR_COMPOSITION.md`.
