# Appendix S1: Battery-Electric Vehicle Traction-Motor Material Composition, Magnet Elemental Stoichiometry, Epistemic Uncertainty Propagation, and Model Qualification (2010–2070)

**Scope:** Supplementary methodological chapter documenting the traction-motor composition subsystem of the European battery-electric vehicle (BEV) material inventory (`RAWCLICVehicleTractionMotor`, Stages `00–03`).  
**Coverage:** Seven orthogonal primary drive architectures, `61` annual production cohorts (`2010–2070`), three DC-link voltage classes (`400 V`, `800 V`, `1'000 V`), three sintered permanent-magnet operating-temperature grades (`150 °C SH`, `180 °C UH`, `200 °C EH`), and `200'000` joint epistemic–aleatory Monte Carlo realizations.  
**Secondary Raw Materials Priority:** Throughout this appendix, quantitative inventories, sensitivity decompositions, and long-term material trajectories report **metals and metallic alloys of secondary recovery interest first** — heavy rare earth elements (dysprosium `Dy`, terbium `Tb`), light rare earth elements (neodymium `Nd`, praseodymium `Pr`), cobalt (`Co`), stator and rotor copper (`Cu`), non-oriented electrical steel laminations (`Fe–Si`), structural and gearbox steels, cast and extruded aluminium (`Al`), and magnesium (`Mg`). Non-metallic constituents of negligible metallurgical recovery value are isolated in Section S1.2.4.

---

## S1.1 System Boundary, Functional Parameterization, and Drive Taxonomy

### S1.1.1 Physical System Boundary and Scope Separation
Published electric-drive bills of materials routinely diverge by `20–50 kg` per vehicle because studies inconsistently group the electric machine, reduction gearbox, and traction inverter into a single "e-axle" total. To prevent both double counting and omission across the full BEV composition architecture, the traction-motor subsystem enforces a strict physical boundary:

- **Included inside the traction-motor boundary:** Stator core (`Fe–Si` electrical steel laminations), stator copper windings, rotor core laminations, rotor shaft (alloy steel), permanent magnets (`RE₂Fe₁₄B` sintered blocks where present), rotor copper field windings (externally excited machines) or die-cast aluminium squirrel-cage rotor bars (induction machines), cast or extruded aluminium housing with integrated cooling channels, and the mechanical reduction gearbox (hardened alloy steel gears, shafts, and differential). Because modern BEV traction units are procured, assembled, and dismantled at end of life as integrated motor-plus-gearbox drive modules, retaining the reduction gearbox ensures physical continuity with dismantling inventories.
- **Excluded from the traction-motor boundary:** Traction power inverter (silicon carbide or silicon IGBT power modules, DC-link film capacitors, gate-driver printed circuit boards, copper busbars, and dedicated inverter casing) and high-voltage wiring harnesses. These assemblies reside exclusively inside the companion vehicle power-electronics inventory (`RAWCLICVehicleElectronics`) to eliminate double counting.

### S1.1.2 Torque-Based Functional Unit and DC-Link Voltage Dimension
Vehicle market segments (European Commission classes `A` through `F` and `JB` through `JF`) are commercial marketing groupings whose internal propulsion ratings overlap widely (for example, class `C` compact vehicles span `180` to `600 Nm` of total drive torque). Retaining market segment as the primary composition index forces downstream fleet models to project arbitrary vehicle-class definitions fifty years into the future. Instead, this inventory uses observed segment statistics strictly to fit component mass against **total vehicle shaft torque** $T$, then evaluates composition on a continuous torque grid (`100` to `1'200 Nm` in `100 Nm` steps).

Analysis of `1'438` commercial BEV models (EV Database snapshot, September 2026) confirms two empirical constraints governing this grid:
1. **Vehicle-total drive basis:** Component masses in the Tier 1 consolidated dataset represent the **entire traction drive of a vehicle** (all installed propulsion motors combined), verified by matching segment torque bounds against fleet totals and by noting that segment-level stator lamination masses equal single-machine teardown averages multiplied by the mean motor count per segment (median ratio `1.08` across ten segments).
2. **Upper grid truncation at `1'200 Nm`:** Only `17` of `1'438` fleet models exceed `1'200 Nm`. Below `1'200 Nm`, median power per assumed machine lies in `150–242 kW`; above `1'200 Nm`, implied per-machine power jumps to `348–460 kW`, reflecting three- and four-motor hypercar architectures rather than conventional single- or dual-axle passenger drives.

System DC-link voltage (`400 V`, `800 V`, and `1'000 V`) is carried as an explicit state dimension rather than a separate motor category. Raising nominal bus voltage reduces phase current inversely for equal output power, permitting smaller stator conductor cross-sections and reduced end-winding overhang. Only **stator copper** scales with bus voltage; rotor excitation windings on externally excited machines operate on a separate low-voltage DC slip-ring or inductive exciter circuit and remain invariant to bus voltage. Base `400 V` stator copper takes factor `1.0`; `800 V` stator copper carries an epistemic triangular distribution $\mathrm{Tri}(0.55,\,0.667,\,0.82)$ (`-33 %` central reduction, spanning `-45 %` to `-18 %` across OEM designs); and `1'000 V` is derived per Monte Carlo realization through the voltage scaling law $k_{1000} = k_{800}^{\ln(2.5)/\ln(2.0)}$ (central `0.585`, strictly enforcing $k_{1000} < k_{800} < 1.0$ in every realization).

### S1.1.3 Seven Orthogonal Primary Traction-Motor Categories
To eliminate legacy category lumping (notably merging magnet-reduced synchronous reluctance machines into standard permanent-magnet motors, and omitting pure induction drives entirely), the inventory models seven mutually exclusive primary drive categories (Table S1.1).

| Category Key | Plain-English Architecture | Primary Basis & Anchor Vintage | Rare-Earth Content | Gearbox Handling |
|---|---|---|---|---|
| `PMElectricMotors` | Radial interior permanent-magnet synchronous drive (PMSM / IPM) | Tier 1 consolidated regression (`11` segments, `2020`) | Full `RE₂Fe₁₄B` (`~2.48 kg` at `400 Nm`, `2020`) | Fitted from Tier 1 |
| `PMaSynRMElectricMotors` | Permanent-magnet-assisted synchronous reluctance drive | Spec-anchored: ORNL 2016 BMW i3 teardown (`42.0 kg` bare at `250 Nm`, `anchor_year = 2016`) | Reduced `RE₂Fe₁₄B` (`~1.40 kg` at `400 Nm`, `-43.6 %` vs. PMSM) | Radial gearbox added |
| `IMandPMElectricMotors` | All-wheel-drive induction + permanent-magnet combination | Tier 1 consolidated regression (`3` segments, borrowed torque shape, `2020`) + `C5` Al cage | Single PM axle (`~1.49 kg` at `400 Nm`, `2020`) | Fitted from Tier 1 |
| `IMElectricMotors` | Pure induction (asynchronous) drive, cast-Al squirrel cage | Spec-anchored: Drexler et al. (2025) 8-machine composite (`71.5 kg` bare at `400 Nm`, `anchor_year = 2020`) | Exact `0.000 kg` (`0 g` REE) | Radial gearbox added |
| `EESMElectricMotors` | Externally excited synchronous drive (wound copper rotor) | Tier 1 consolidated regression (`10` segments, `2020`) + `C3` Drexler rotor Cu | Exact `0.000 kg` (`0 g` REE); `+50–70 %` rotor Cu | Fitted from Tier 1 |
| `axialFluxPMElectricMotors` | Axial-flux permanent-magnet drive (yokeless segmented armature) | Spec-anchored: YASA YM360-400 datasheet (`15.0 kg` bare at `360 Nm`, `anchor_year = 2026`) | `RE₂Fe₁₄B` (`~2.54 kg` at `400 Nm`, `2020` basis) | Radial gearbox added |
| `dualRotorRadialPMElectricMotors` | Dual-rotor radial-flux permanent-magnet central drive | Spec-anchored: DeepDrive CD 450 datasheet (`62.5 kg` dry ex-inverter at `430 Nm`, `anchor_year = 2026`) | Reduced `RE₂Fe₁₄B` (`~1.33 kg` at `400 Nm`, `2020` basis) | Integral planetary gearbox inside anchor |

---

## S1.2 Data Provenance, Source Audit, Corrections, and Non-Metallic Boundary

### S1.2.1 Strict Layer-Specific Source Governance
Source admissibility is enforced programmatically in a central source registry (`src/params_schema.py`) using a role gate (`role = 'data'` vs. `role = 'verification'`). Because component masses, material splits, and alloy chemistries age at different physical rates, recency is judged per structural layer:

- **Component mass (`c-p`) ages rapidly** as hairpin windings, direct oil cooling, and high-speed rotors compact drive units. Only recent empirical datasets are admissible: (1) the Tier 1 consolidated EU/US regression dataset (`RAWCLIC Deliverable 3.1`, `264` rows anchored on `2020`, upstream-derived from Drexler et al., 2025), (2) peer-reviewed RWTH Aachen benchmarking statistics (`Drexler et al., 2025`, *e+i* 142, `312–345`; `46–48` EU/US motors, `2018–2023`), (3) the EV Database fleet snapshot (`1'438` models, `2011–2026`), and (4) documented OEM/teardown specifications for emerging architectures (ORNL BMW i3, YASA YM360-400, DeepDrive CD 450).
- **Material split (`m-c`) evolves only with architecture transitions** (e.g., round wire to hairpin winding, copper-bar to cast-aluminium induction cages).
- **Elemental composition (`e-m`) obeys metallurgical stoichiometry** (e.g., `RE₂Fe₁₄B` rare-earth fraction `30–32 wt%`; non-oriented electrical steel `3.0–4.5 wt% Si`).
- **Verification-only corpus (excluded from model fitting):** Legacy inventories — Nordelöf et al. (`2017/2018`, Chalmers scalable LCI), Munro & Associates (`2020` 10-motor benchmark), Argonne R&D GREET, and the `115`-motor Chinese-market catalog of Drexler, Kampker, Born, Hartmann, Schmänk & Dreyer (`2026`, *Energies* 19(21), 5324; `80` EVs, `2019–2025`) — are locked behind `role = 'verification'` and used exclusively for external validation and structural trajectory benchmarking.

### S1.2.2 Six Established Source Corrections (`C1–C6`)
Automated auditing of the archived Tier 1 workbook identified `39` schema and physical defects across six distinct error classes. Raw archived workbooks are never edited; every defect is resolved transparently in code with full before-and-after logging (`composition_audit.csv`), reducing blocking defects from `39` to `0`:

1. **`C1` (Stator lamination double-counting):** Raw `statorSheetLaminationStack` rows held total stator mass (iron core plus copper windings) instead of iron alone, confirmed against Drexler et al. (2025) (`18.77 kg` lamination vs. `25 kg` total stator). Lamination mass is computed per Monte Carlo draw as $m_{\text{lam}} = m_{\text{stator}} - m_{\text{stator Cu}}$ under within-motor rank correlation $\rho_s = 0.90$, preserving exact difference uncertainty without interval-shift distortion.
2. **`C2` (EESM rotor winding mislabelling):** Externally excited rotor copper coils were mislabelled `rareEarthMetalsAndAlloys`; reassigned to `CuAndCuAlloys / highCuAlloys2`.
3. **`C3` (EESM rotor winding fill-down defect):** Eight of eleven segments carried an identical filled-down scalar (`10.880000 kg` with `p025 == p975`, `STD ~ 1e-15`), generating `~5.5 kg` of phantom copper per vehicle and a blocking `zero-interval` audit failure. Replaced per draw using empirical Drexler et al. (2025, Fig. 30b; `9` EESM rotors averaging `3.68 kg [2.86, 4.45]`) via $m_{\text{rotor Cu}} = m_{\text{stator Cu}} \cdot U(0.55,\,0.85)$ (`mean 0.70`), reproducing single-machine BMW Gen5 rotor copper (`3.58` vs. `3.68 kg`, `-2.7 %`) while eliminating the last blocking defect.
4. **`C4` (Missing component-of-product rows):** `housing`, `gearBox`, and `coolingSystem` existed only as `m-c` rows without parent `c-p` rows, and `housing` carried a blank material key. Promoted `c-p` rows and assigned `AlAndAlAlloys` per the source specification.
5. **`C5` (Blank induction rotor squirrel-cage bars):** `IMandPMElectricMotors` `conductiveBars` rows were mislabelled copper and left blank. Drexler et al. (2025) confirmed die-cast aluminium cages in all eight modern production induction motors (`2.26 kg [1.57, 3.83]`). Reassigned to `AlAndAlAlloys` and populated per draw using a right-skewed lognormal distribution scaled by $\sqrt{m_{\text{rotor lam}} / \tilde{m}_{\text{rotor lam}}}$; legacy pre-2022 copper-bar induction rotors (`+7.5 kg Cu`) are isolated as sensitivity `S5`.
6. **`C6` (Out-of-fleet segment torque maxima):** Four raw segment upper torque bounds exceeded any real vehicle in the fleet (e.g., segment `C` listed `1'100 Nm` vs. fleet `600 Nm`). Replaced segment bounds with the empirical 5th–95th percentile total-torque span of all `1'438` EV Database models (`p05–p95`).

### S1.2.3 Stoichiometric `RE₂Fe₁₄B` Chemistry and Logistic Grain-Boundary Diffusion
Forensic inspection of the reference sintered NdFeB grade workbook (`10_MaterialElementDefinitions.xlsx`, `28` commercial grades) revealed two metallurgical inconsistencies when raw min/max columns are sampled independently: (i) total rare-earth mass fraction (`TRE = Nd + Pr + Dy + Tb`) reached `36.3 wt%` (exceeding the physical `29–32 wt%` window of sintered `RE₂Fe₁₄B` magnets), and (ii) cobalt averaged `6.0 wt%` (`0–12 wt%` legacy range vs. `0.5–3.0 wt%` in modern cost-optimized BEV traction magnets). Rather than modifying the raw workbook, the production element layer enforces physical `RE₂Fe₁₄B` stoichiometry directly in code (`magnet_stoichiometry_mode = 'stoichiometric_gbd'`):

- Total rare earth: $\mathrm{TRE} \sim \mathrm{Uniform}(0.30,\,0.32)$ (`30–32 wt%`).
- Heavy rare earths (`Dy`, `Tb`) by maximum working-temperature grade and diffusion process:
  - **`SH` (`150 °C`, oil-cooled European base):** bulk sintered `Dy ~ U(3.0, 4.5) wt%`, `Tb ~ U(0.0, 0.5) wt%` → GBD `Dy ~ U(0.8, 1.5) wt%`, `Tb ~ U(0.0, 0.3) wt%`.
  - **`UH` (`180 °C`):** bulk `Dy ~ U(4.5, 6.5) wt%`, `Tb ~ U(0.0, 1.0) wt%` → GBD `Dy ~ U(1.0, 2.0) wt%`, `Tb ~ U(0.0, 0.5) wt%`.
  - **`EH` (`200 °C`, high-thermal-load water-cooled):** bulk `Dy ~ U(7.0, 10.0) wt%`, `Tb ~ U(0.0, 1.0) wt%` → GBD `Dy ~ U(1.8, 3.0) wt%`, `Tb ~ U(0.0, 0.5) wt%`.
- Light rare-earth balance: $\mathrm{LRE} = \mathrm{TRE} - (\mathrm{Dy} + \mathrm{Tb})$, partitioned via $\mathrm{Pr}/\mathrm{LRE} \sim \mathrm{Uniform}(0.107,\,0.214)$ (`Nd` takes the exact didymium complement).
- Cobalt, boron, minor dopants, and iron balance: $\mathrm{Co} \sim \mathrm{Uniform}(0.005,\,0.030)$, $\mathrm{B} = 0.010$, combined trace dopants ($\mathrm{Cu, Al, Ga, Nb}$) $= 0.010$, and exact balance $\mathrm{Fe} = 1 - (\mathrm{TRE} + \mathrm{Co} + \mathrm{B} + \mathrm{dopants}) \in [0.628,\,0.680]$, guaranteeing $\max|\sum_e w_e - 1| = 5.55 \times 10^{-16}$.
- **Logistic GBD fleet ramp:** For each epistemic realization $d$ and year $y$, heavy-rare-earth chemistry interpolates smoothly from bulk alloy to GBD via
$$g(d, y) = \frac{1}{1 + \exp\big(-k_d\,(y - y_{\text{mid}, d})\big)}, \qquad y_{\text{mid}, d} \sim \mathrm{Uniform}(2023.5,\,2027.5), \quad k_d \sim \mathrm{Uniform}(0.45,\,0.90),$$
yielding `~5–15 %` GBD penetration in `2020`, `~50 %` around `2025`, and `>90 %` by `2030`, consistent with independent IEA, JRC, and Adamas Intelligence (`2025–2026`) automotive heavy-REE intensities (`0–3.6 wt% Dy+Tb`).

### S1.2.4 Non-Metallic Constituents and Cooling-Hardware Boundary
Non-metallic traction-motor materials — polyimide/PEEK/Nomex slot liners, polyamide-imide magnet-wire enamel, epoxy/unsaturated-polyester impregnation varnish (`~0.8–1.8 kg` per motor), potting resins, elastomer seals, and dielectric transmission/cooling fluids (`~1.5–3.0 kg`) — carry negligible secondary metallurgical recovery value and are excluded from the metallic secondary-material balance. Notably, Drexler et al. (2026) demonstrates that direct rotor/stator oil cooling has converged rapidly across both European and Chinese `800 V` drives since `2023`, shifting cooling design from a purely regional split toward a power-class/voltage threshold. The incremental metallic hardware required for direct oil cooling (cast-Al pump, oil-to-water heat exchanger, and steel manifolds, `+2.5 kg Al` and `+1.0 kg` steel) is quantified explicitly in boundary scenario `S6` rather than conflated with insulation plastics.

---

## S1.3 Stochastic Monte Carlo Engine, Epistemic Propagation, and Verification

### S1.3.1 Epistemic–Aleatory Separation and Factored Multi-Year Propagation
Naive Monte Carlo propagation that resamples trend rates independently across vehicles causes epistemic model uncertainty to collapse artificially as $1/\sqrt{N_{\text{fleet}}}$, whereas applying fixed deterministic multipliers erases trajectory uncertainty altogether. The production engine (`N = 200'000` draws) enforces strict epistemic–aleatory separation using deterministic BLAKE2b-keyed `numpy.random.SeedSequence` streams backed by `PCG64DXSM`:

1. **Base-year (`2020`) cross-component correlation and regression uncertainty:** Audit of all `182` non-degenerate Tier 1 rows established strong right skew; sampling marginals with a `lognormal` interval model reduced symmetry error `14×` and mean bias `21×` relative to Gaussian intervals while guaranteeing strict positivity. A shared motor-level segment shock ($\rho_s = 0.90$) paired with shared Rubin (1981) Bayesian bootstrap weights $\mathbf{w} \sim \mathrm{Dirichlet}(1,\dots,1)$ (stabilized in log-space via `logsumexp`) across every component of a motor restores physically realistic cross-component correlation (`r(lamination, Cu) = +0.971`, `r(lamination, magnet) = +0.993`) when components are summed draw-by-draw. Sparse `IMandPMElectricMotors` (`3` segments) borrows donor torque slopes proportionally to prevent negative-mass extrapolations (eliminating `35'230` negative draws present in naive linear fits).
2. **Per-spec `anchor_year` vintage alignment:** Spec-anchored drives built from non-2020 teardowns or datasheets (`2016` BMW i3, `2026` YASA YM360-400, `2026` DeepDrive CD 450) are scaled cleanly to the `2020` base array via $1 / f(\text{anchor\_year}, m)$ prior to adding `2020` gearbox draws. Evaluating forward to each motor's own `anchor_year` reproduces published bare/dry masses to `max_err = 0.85 %` (`i3@2016: 42.14 vs 42.0 kg`, `YASA@2026: 14.87 vs 15.0 kg`, `CD450@2026: 62.15 vs 62.5 kg`).
3. **Compact factored epistemic arrays (`69` `.npy` files, `833 MiB`):** Rather than storing `~30 GB` of unfactored `(200'000, 61, 3, 12)` cubes, each draw index $d \in \{0,\dots,199'999\}$ represents one coherent epistemic world stored in factored `float32` arrays (`data/consolidated/draws/`):
   - Non-magnet material $m$ at year $y$ and voltage $V$:
     $$M_m(d, y, V) = M_{m,2020}(d)\,\cdot\,S_m(d, y)\,\cdot\,K_V(d),$$
     where $S_m(d, y)$ follows the saturating exponential $f_{m,d} + (1 - f_{m,d})\exp\!\big(-r_{m,d}(y - 2020)/(1 - f_{m,d})\big)$ for $y \ge 2020$ and $(1 + b_{m,d})^{2020 - y}$ for $y < 2020$, with triangular epistemic priors on material floor $f_m$, initial refinement rate $r_m$, and historical backcast rate $b_m$.
   - Magnet element $e$ under temperature grade $G \in \{\mathrm{SH, UH, EH}\}$:
     $$M_e(d, y; G) = M_{\text{mag},2020}(d)\,\cdot\,S_{\text{mag}}(d, y)\,\cdot\,\Big[\big(1 - g(d, y)\big)\,w^{\text{bulk}}_{G,e}(d) + g(d, y)\,w^{\text{GBD}}_{G,e}(d)\Big].$$
   Downstream stock-and-flow coupling (`RAWCLICStockAndFlow`) pairs draw index $d$ directly with draw index $d$, verified against exported summary tables to `max_rel_err = 1.06 × 10^-7`.

### S1.3.2 Independent Verification, Convergence, and Copula Stress Testing (`43 / 43` PASS)
Stage `02` (`02_verify_statistics.py`) executes `43` independent verification and validation checks (`statistical_verification_summary.csv`), passing `43 / 43` (`0` failed):

- **Conservation and physical invariants (`11/11` PASS):** Zero negative masses across all `69` draw arrays and `82'533` export rows; zero quantile-order inversions; exact `yearBasis` split (`10` backcast / `1` measured / `50` projected); stoichiometric closure `max|sum - 1| = 5.55 × 10^-16`; bit-identical cross-process reproducibility across `PYTHONHASHSEED = 111` vs. `99999`; `anchor_year` vintage fidelity `max_err = 0.85 %` (`< 2.5 %`).
- **Full-distribution primitive sampler verification (`9/9` PASS):** Probability Integral Transform (PIT) tested with tail-sensitive Anderson–Darling ($A^2$), Cramér–von Mises ($\omega^2$), Wasserstein-1 ($W_1$), and TOST equivalence under Benjamini–Hochberg FDR across all `6` core samplers (`q = 0.48–0.82`, `W_1 = 0.00092–0.00168`); log-space small-$\alpha$ Dirichlet closure `4.44 × 10^-16`; Kruskal–Iman–Conover Spearman fidelity `0.89997` vs. target `0.900`.
- **Multi-stream PRNG independence (`1/1` PASS):** All `190` distinct pairs across `20` named `PCG64DXSM` streams yield `0` BH-FDR Spearman rejections, `0` Chatterjee $\xi_n$ rejections, and $\max R^2\text{-HSIC} = 0.0153$ (`< 0.06`).
- **Monte Carlo Standard Error (MCSE) and split-half convergence (`13/13` PASS):** Across all seven categories and critical secondary metals (`Dy`, `Nd`, `Cu 800 V`, total drive mass), Maritz–Jarrett quantile MCSE on `P2.5`, `P50`, and `P97.5` remains within **`0.004 %–0.119 %`** (`< 0.5 %` tolerance), and split-half `W₁ / IQR` sits at **`0.00162–0.00518`** (`< 0.015`).
- **Tail-dependence copula stress test (`8/8` diagnostic):** Replacing the Gaussian rank copula ($\rho_s = 0.90$) inside `C1` with a heavy-tailed Student-$t_4$ copula shifts `95 %` interval width by only **`0.43 %`** (PMSM segment `C`) and **`1.25 %`** (EESM segment `A`), while independence ($\rho_s = 0$) vs. comonotonic ($\rho_s = 1$) bounds bracket width by `1.89×–2.43×`, demonstrating insensitivity to tail-dependence family once physical correlation is respected.
- **RQMC numerical cross-check (`1/1` PASS):** An independent 8-replicate Owen-scrambled Sobol' net reproduces the i.i.d. `PCG64DXSM` `2050` Dysprosium mean to **`0.116 %`** (`0.03534` vs. `0.03530 kg`, `< 0.5 %`).

---

## S1.4 Quantitative Composition Results, Multi-Model Comparison, and Validation

### S1.4.1 Before-vs.-After Quantification (`M0 → M5` at `400 Nm`)
Table S1.2 quantifies the full before-vs.-after impact of resolving raw-source defects (`C1–C6`), enforcing stoichiometric GBD magnet chemistry, splitting orthogonal architectures, and propagating full epistemic uncertainty (`03_before_vs_after.csv`).

| Drive Category | Secondary Metal / Material | Year | Legacy `M0` | Upgraded `M5` `P50 [P2.5, P97.5]` | Δ `P50` | Primary Driver of Change |
|---|---|---:|---:|---:|---:|---|
| Permanent-magnet | **Dysprosium (`SH 150 °C`)** | 2020 | `0.137 kg` | `0.091 [0.072, 0.110] kg` | **`-33.6 %`** | Stoichiometric bulk + early GBD vs. raw `5.5 wt%` |
| Permanent-magnet | **Dysprosium (`SH 150 °C`)** | 2050 | `0.104 kg` | `0.021 [0.015, 0.029] kg` | **`-79.6 %`** | Logistic GBD (`1.15 wt%` Dy) + epistemic spread |
| Permanent-magnet | **Neodymium (`SH 150 °C`)** | 2020 | `0.636 kg` | `0.565 [0.511, 0.625] kg` | **`-11.2 %`** | Physical `TRE` (`30–32 %`) vs. raw `36.3 %` |
| Permanent-magnet | **Neodymium (`SH 150 °C`)** | 2050 | `0.485 kg` | `0.463 [0.395, 0.535] kg` | **`-4.5 %`** | GBD frees LRE inside `31 %` TRE; true `±15 %` band |
| Permanent-magnet | **Cobalt in magnet (`SH`)** | 2050 | `0.114 kg` | `0.032 [0.010, 0.056] kg` | **`-71.6 %`** | Commercial EV Co `0.5–3.0 wt%` vs. raw `6.0 wt%` |
| Permanent-magnet | **Copper (`800 V`)** | 2050 | `3.604 kg` | `3.529 [2.841, 4.344] kg` | `-2.1 %` | Epistemic spread (`±21 %`) on `800 V` & rate |
| Magnet-reduced reluctance | **Permanent magnet (`NdFeB`)** | 2020 | `2.485 kg` *(old lump)* | `1.401 [1.023, 1.895] kg` | **`-43.6 %`** | Separate `PMa-SynRM` anchored on ORNL BMW i3 |
| Externally excited (`EESM`) | **Total copper (`400 V`)** | 2020 | `16.92 kg` | `11.30 [9.69, 13.33] kg` | **`-33.2 %`** | `C3` Drexler rotor copper (`0` blocking faults) |
| Induction + PM (`IM+PM`) | **Aluminium (incl. cage)** | 2020 | `18.88 kg` | `19.33 [17.33, 22.12] kg` | `+2.4 %` | `C5` cast-Al rotor cage (`2.26 kg`) populated |
| Pure induction (`IM`) | **Permanent magnet (`NdFeB`)** | 2020 | *(absent)* | `0.000 [0.000, 0.000] kg` | — | Dedicated `0 g` REE category (`103.2 kg` total) |
| Axial-flux (`YASA YM360`) | **Total mass (w/ gearbox)** | 2020 | `29.45 kg` *(bare)* | `48.47 [47.17, 50.00] kg` | `+64.6 %` | Consistent central-gearbox boundary + `anchor_year` |
| Dual-rotor radial (`CD 450`) | **Permanent magnet (`NdFeB`)** | 2020 | `0.430 kg` | `1.333 [0.995, 1.753] kg` | **`+209.9 %`** | Central geared `CD 450` replacing hub extrapolation |

### S1.4.2 Competing Structural Models (`M0–M6`) and Out-of-Sample Physical Validation
To test structural model uncertainty rather than assuming a single functional form, Stage `03` implements seven competing models (`03_model_comparison.csv`): legacy static (`M0`), deterministic scalar baseline (`M1`), sub-linear torque power-law (`M2`: `magnet β = 0.589`, `copper β = 0.634`, `lamination β = 0.609`, `steel β = 0.559`, `aluminium β = 0.553`, outperforming linear OLS slightly at `R² = 0.860–0.861` vs. `0.858`), an independent bottom-up per-machine synthesis with zero Tier 1 Zenodo input (`M3`), a discrete physical technology S-curve (`M4`: hairpin + direct oil + high-RPM transition), the production epistemic smooth exponential (`M5`), and a two-regime RWTH Aachen 2026-calibrated S-curve saturating into hard physical floors (`M6`, where gearbox structural steel amplitude `w = 0.55` explicitly lags active electromagnetic materials `w = 0.82–0.84` because high-RPM downsizing requires higher reduction ratios).

At `400 Nm` in `2050` (PMSM, Table S1.3), independent bottom-up `M3` closely corroborates `M5` at `2020` (`Nd -5.0 %`, `800 V Cu -2.7 %`, `electrical steel -4.4 %`), whereas two-regime `M6` lies **`-16.0 % to -31.3 %`** below smooth exponential `M5`, bounding the structural uncertainty between conservative ordinary refinement (`-1 %/yr`) and sustained factory downsizing observed in the `115`-motor RWTH Aachen 2026 Chinese-market benchmark (`1.68 → 2.43 kW/kg`, `+45 %` peak power density across `2019–2025`).

| Metric (`400 Nm`, `2050`, PMSM) | `M0` Legacy | `M1` Det. Base | `M2` Power-Law | `M3` Bottom-Up | `M4` Tech S-Curve | **`M5` Prod. Epistemic** | **`M6` Two-Regime Aachen** |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Dysprosium (`SH`, kg)** | `0.1043` | `0.0218` | `0.0224` | `0.0208` | `0.0212` | **`0.0213`** | **`0.0179`** (`-16.0 %`) |
| **Neodymium (`SH`, kg)** | `0.4851` | `0.4725` | `0.4836` | `0.4496` | `0.4590` | **`0.4634`** | **`0.3871`** (`-16.5 %`) |
| **Cobalt in magnet (`SH`, kg)** | `0.1137` | `0.0331` | `0.0334` | `0.0315` | `0.0322` | **`0.0323`** | **`0.0271`** (`-16.1 %`) |
| **Copper (`800 V`, kg)** | `3.6044` | `3.6044` | `3.6841` | `3.5069` | `3.2290` | **`3.5288`** | **`2.4237`** (`-31.3 %`) |
| **Electrical steel (kg)** | `27.912` | `27.912` | `28.574` | `26.693` | `25.269` | **`27.312`** | **`20.406`** (`-25.3 %`) |
| **Total drive mass (`400 V`, kg)** | `82.453` | `82.453` | `84.474` | `75.809` | `75.587` | **`81.168`** | **`65.770`** (`-19.0 %`) |

Out-of-sample validation against `12` independent published teardowns and datasheets spanning `2012–2026` (`03_out_of_sample_validation.csv`) yields tight agreement on historical and EESM benchmarks (`2012 Nissan Leaf EM57 +5.9 %` mass, `2016 BMW i3 +0.3 %` mass / `+0.5 %` magnet, `2019 BYD e-Platform 2.0 -8.5 %`, `2023 BMW Gen5 EESM rotor Cu -2.7 %`, `2026 YASA YM360-400 -1.5 %` magnet, `2026 DeepDrive CD 450 -1.4 %` magnet), while transparently exposing a **`+39 % to +74 %` positive bias** of `M5` relative to single-motor `2023–2024` Tier-1 3-in-1 e-axles (`VW APP550 83 kg`, `Vitesco EMR4 51.5 kg`, `ZF EVsys800 68 kg`, `Lucid Air Zeus 68 kg`). That divergence reflects two physical mechanisms: (i) Tier 1 `PMElectricMotors` at `450–600 Nm` averages `~1.4–1.6` machines per vehicle across AWD and RWD models, whereas Tier-1 datasheets quote single-axle units, and (ii) post-2023 integration accelerated beyond `-1 %/yr` along the `M4/M6` trajectory.

### S1.4.3 Material-Disruption and Boundary Sensitivities (`S1–S7`, `400 Nm`, `2030`)
Seven discrete industrial disruptions (`03_disruption_sensitivities.csv`, Table S1.4) bracket structural material swaps that continuous efficiency curves cannot represent:

| Disruption Scenario (`2030`, `400 Nm`) | `Nd` (kg) | `Dy` (g) | `Tb` (g) | `Cu` (kg) | Elec. Steel (kg) | `Al` (kg) | `Mg` (kg) | Total (kg) | Key Metallurgical Trade-Off |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Base `M5` (`800 V`, `SH` GBD)** | `0.543` | `28.7` | `3.4` | `4.22` | `32.1` | `17.4` | `0.0` | `89.0` | Reference European oil-cooled drive |
| **`S1` In-wheel hub (`2× RM 1500/Elaphe`)** | `0.282` | `14.9` | `1.8` | `5.27` | `14.5` | `27.8` | `0.0` | `54.0` | `0 kg` gearbox; `-48 %` REE; `+60 %` Al |
| **`S2` 100 % Ferrite `PMa-SynRM`** | `0.000` | `0.0` | `0.0` | `4.64` | `40.2` | `19.4` | `0.0` | `105.0` | `0 g` REE; `+25 %` electrical steel (`~3 kg` Sr-ferrite) |
| **`S3` Al-wound reluctance (`AEM SSRD`)** | `0.000` | `0.0` | `0.0` | `0.00` | `28.9` | `21.4` | `0.0` | `62.0` | Eliminates both REE and Cu (`+4 kg` Al coils) |
| **`S4` Semi-solid Mg housing (`AZ91D`)** | `0.543` | `28.7` | `3.4` | `4.22` | `32.1` | `0.0` | `11.8` | `83.4` | `-5.6 kg` mass; substitutes Al for China-concentrated Mg |
| **`S5` Legacy Cu-cage induction** | `0.000` | `0.0` | `0.0` | `13.82` | `36.0` | `17.4` | `0.0` | `108.0` | Pre-2022 Tesla copper bars (`+7.5 kg` Cu vs. Al cage) |
| **`S6` Explicit EU oil-cooling hardware** | `0.543` | `28.7` | `3.4` | `4.22` | `32.1` | `19.9` | `0.0` | `92.5` | `+2.5 kg Al` + `+1.0 kg` steel enabling low-Dy `SH` |
| **`S7` Terbium-rich GBD (`0.8 % Tb + 0.4 % Dy`)** | `0.543` | **`8.8`** | **`17.6`** | `4.22` | `32.1` | `17.4` | `0.0` | `89.0` | Cuts Dy **`-69 %`**, multiplies **Tb `5.1×`** (acute Tb supply risk) |

---

## S1.5 Global Sensitivity Analysis, 2020–2070 Outlook, and Trust Qualification

### S1.5.1 Unified 6-Metric Global Sensitivity Analysis (`2050`)
To avoid the blindness of linear/monotonic correlation metrics alone, Stage `03` computes six complementary given-data GSA estimators (`PRCC`, Gamboa Rank-Sobol $S_1$, Chatterjee $\xi_n$ with exact asymptotic independence $p$-values, Borgonovo GMD-normalized Optimal-Transport $W_1$, Da Veiga rank-space Laplacian $R^2$-HSIC, and exact Shapley variance allocation summing to $R^2 = 0.980–0.998$; `03_structural_gsa.csv`). All six metrics concur strictly on every ranking (Table S1.5):

| 2050 Target Output | `P50 [P2.5, P97.5]` | #1 Driver (Shapley / Rank-Sobol / $R^2$-HSIC) | #2 Driver (Shapley) | Structural Model (`M1–M4`) | 2020 Fit Scatter |
|---|---:|---|---|---:|---:|
| **Dysprosium (`400 Nm`, per vehicle)** | `28.0 [15.6, 54.7] g` | **Magnet temperature grade** (`75.0 %` / `0.738` / `0.558`) | Within-grade Dy share (`21.3 %`) | `0.8 %` | `0.4 %` |
| **Neodymium (`400 Nm`, per vehicle)** | `0.459 [0.390, 0.533] kg` | **Refinement rate** (`28.7 %` / `0.249` / `0.135`) | Pr share of didymium (`21.7 %`) | **`15.8 %`** | `9.8 %` |
| **Copper `800 V` (`400 Nm`, per vehicle)** | `3.46 [2.80, 4.30] kg` | **`800 V` copper reduction factor** (`53.1 %` / `0.539` / `0.352`) | Refinement rate (`23.4 %`) | **`12.2 %`** | `6.2 %` |
| **Electrical steel (`400 Nm`, per vehicle)** | `26.6 [23.6, 30.6] kg` | **Refinement rate** (`42.9 %` / `0.389` / `0.250`) | **Model structure (`35.7 %`)** | **`35.7 %`** | `13.6 %` |
| **EU Fleet-Wide Neodymium (`2050`)** | `0.222 [0.133, 0.308] kg` | **Magnet-free EESM share** (`50.6 %` / `0.503` / `0.339`) | Reluctance share (`25.7 %`) + chemistry (`13.8 %`) | **`90.1 %` fleet mix** | `5.2 %` motor mass |

Two structural insights govern policy and circular-economy interpretation:
1. **Per-vehicle heavy rare earths are thermally controlled:** Operating-temperature grade (`150 °C SH` vs. `180 °C UH` vs. `200 °C EH`) plus within-grade GBD loading explain **`96.3 %`** of 2050 per-vehicle Dysprosium variance, dwarfing 2020 regression uncertainty (`0.4 %`) and trajectory choice (`0.8 %`).
2. **Fleet-level rare-earth demand is overwhelmingly an architecture-scenario question:** Across a representative European BEV fleet, motor-architecture market shares (`EESM` `50.6 %`, `PMa-SynRM` `25.7 %`, ferrite vs. NdFeB-lean reluctance `13.8 %`) explain **`90.1 %`** of `2050` fleet Neodymium variance, whereas per-motor mass and efficiency trends explain only `5.2 %`. Downstream stock-and-flow modelling must therefore bracket discrete traction-motor architecture scenarios (`T1` balanced evolution, `T2` REE-constrained `EESM`/ferrite shift tracking the copper penalty, and `T3` compact `800 V` axial/dual-rotor PM) rather than relying on one deterministic fleet mix.

### S1.5.2 Three-Era Physical Outlook (`2020–2070`)
Linearly extrapolating the `2019–2025` downsizing wave (`+45 %` peak power density) to `2070` violates electromagnetic saturation and mechanical burst limits, while projecting `-1 %/yr` from `2020` understates near-term integration. Traction-motor metal intensity evolves across three physical eras:
- **Era 1 (`2026–2035`, Wave Completion & Geopolitical Substitution):** Universal GBD plus direct oil cooling reduces per-motor Dy by `-70 % to -85 %` relative to `2020`, while creating an acute **Dy → Tb** substitution bottleneck (`S7`). Rare-earth supply risk accelerates European uptake of `EESM`, ferrite/NdFeB-lean `PMa-SynRM`, and `IM`, trading lower Nd demand for higher rotor copper (`+50–70 %` in `EESM`) or heavier electrical steel (`+25 %` in ferrite `PMa-SynRM`).
- **Era 2 (`2035–2050`, Hard Electromagnetic & Mechanical Floors):** Electrical steel magnetic saturation (`2.0–2.1 T`), copper slot-fill ceilings (`75–80 %` with high-frequency AC skin/proximity losses), theoretical `RE₂Fe₁₄B` remanence, and practical rotor-speed/gearbox limits (`~25'000–30'000 rpm`) arrest per-machine lightweighting near `45–65 %` of `2020` active mass. Further reductions rely on topology shifts (axial-flux soft magnetic composites, dual-rotor radial architectures, or gearless hubs).
- **Era 3 (`2050–2070`, Urban-Mine Circularity & Alloy Substitution):** Per-motor mass stabilizes while end-of-life `2015–2025` Dy-rich motors re-enter European recycling streams as a concentrated secondary heavy-REE feedstock for hydrogen decrepitation (HPMS) and short-loop re-sintered GBD magnets; long-term wildcards include non-REE magnets (`Fe₁₆N₂`, `MnBi`, `L1₀-FeNi`, currently TRL `3–5`) and compressed aluminium windings (`S3`).

### S1.5.3 Deterministic Level-of-Trust Qualification (`RAWCLIC Trust & Credibility Scale v1.0`)
Model credibility is evaluated using the deterministic five-dimension RAWCLIC Trust & Credibility Scale (`v1.0`, verified bit-for-bit against `statistical_tests.trust`, `max_diff = 1.42 × 10^-14`). Scores remain strictly diagnostic (never used as Monte Carlo multipliers), honor the Anti-Inflation Rule (transparency lifts bias/robustness only, never primary-data provenance `P` or external validation `E`), and separate Context of Use cleanly (Table S1.6):

| Model Layer (`Context of Use`) | Profile `[V, P, R, E, B]` | Bottleneck | Exact $T$ (`5 %` Rounded) | Rating | Primary Limiting Gap |
|---|---|---|---:|---|---|
| 1. Stochastic engine, stoichiometry & factored draws (`U1`, software) | `[98, –, 92, 95, –]` | `R` | `95.0 %` (`95 %`) | **Very High** | None blocking (`43/43` V&V PASS; `MCSE ≤ 0.12 %`) |
| 2. 2020 radial PMSM & EESM base inventory (`U1`) | `[96, 86, 84, 78, 72]` | `B` | `82.4 %` (`80 %`) | **High** | Single- vs. multi-motor blending in Tier 1; oil hardware in `S6` |
| 3. Stoichiometric `RE₂Fe₁₄B` & GBD element chemistry (`U1`) | `[98, 72, 76, 72, 70]` | `B` | `76.0 %` (`75 %`) | **High** | Zero OEM-disclosed EU `SH/UH/EH` shares; `Dy→Tb` swap (`S7`) |
| 4. Spec-anchored architectures (`PMa-SynRM`, `IM`, Axial, Dual-Rotor) (`U1`) | `[95, 67, 68, 64, 72]` | `E` | `71.7 %` (`70 %`) | **Moderate-High** | No public destructive teardowns of `YASA YM360` or `CD 450` splits |
| 5. 2023–2026 single-motor 3-in-1 Tier-1 e-axles (`U1`) | `[95, 60, 68, 46, 62]` | `E` | `63.3 %` (`65 %`) | **Moderate-High** | `M5` sits `+39–74 %` above single-axle 3-in-1 teardowns |
| 6. 2030–2070 per-vehicle trajectories (`U2`: Physical Stress Test) | `[96, 48, 42, 68, 72]` | **`R`** | `64.1 %` (`65 %`) | **Moderate-High** | `M6` diverges `-19 % to -31 %` from `M5` in `2050`; `800 V` Cu prior |
| 7. 2035–2070 literal market demand (`U3`: Unconditional Forecast) | `[96, 22, 20, 15, 35]` | **`E`** | `33.8 %` (`35 %`) | **Moderate-Low** | `90.1 %` of fleet Nd variance is architecture mix (`StockAndFlow`) |

**Context-Separated Study Roll-Ups:** **`U1` Base Inventory = `77.7 %` (`80 %`, High)** · **`U2` Physical Stress Test = `64.1 %` (`65 %`, Moderate-High)** · **`U3` Unconditional Forecast = `33.8 %` (`35 %`, Moderate-Low)**. Raising inventory credibility above `85 %` across all five `U1` layers specifically requires: (1) accredited ICP-MS/XRF elemental assays of `≥ 10` post-2023 European production traction-motor magnets (settling fleet `SH/UH/EH` and `Dy/Tb` shares), (2) destructive component-weighed teardowns of series `YASA YM360-400` and `DeepDrive CD 450` units, and (3) single-axle `2023–2026` e-axle component weights distinguishing 1-motor RWD/FWD from 2-motor AWD vehicles.

---

## S1.6 Supplementary Figure and Open Data Deliverable Index

All `12` supplementary figures pass automated publication quality auditing (`FigureTests v0.13.0`, `0 / 37` faults across every rule, `Luciole` typeface, USWDS/Tol colorblind-safe palette, zero interior gridlines, Swiss `1'000` numeric formatting) and are archived alongside the open machine-readable deliverables (`CC BY 4.0`):

| Figure ID | Repository File | Analytical Content |
|---|---|---|
| **Fig. S1.1** | `figures/01_material_efficiency.png` | Active material mass (`Fe–Si` stator/rotor laminations, stator `Cu`) vs. torque (`2020`, `2040`, `2070`) across fitted radial drives |
| **Fig. S1.2** | `figures/02_motor_mass.png` | Stacked material composition over time (`2020–2070`, segment `D`, `400 V`, secondary raw materials ordered bottom-up) |
| **Fig. S1.3** | `figures/03_critical_materials.png` | Permanent magnet mass and stator copper reduction across `400 V`, `800 V`, and `1'000 V` (segment `C`) |
| **Fig. S1.4** | `figures/04_topologies.png` | Published bare-motor masses (`YASA`, `DeepDrive`, `BMW i3`, `Drexler IM`, `Equipmake`) against fitted radial `95 %` & `60 %` bands |
| **Fig. S1.5** | `figures/05_fleet_demand.png` | Empirical European BEV fleet median torque and power per motor (`1'438` EV Database models, `2020–2026`) |
| **Fig. S1.6** | `figures/06_composition_by_torque.png` | Material mass vs. torque (`100–1'200 Nm`) for radial PMSM with true `200'000`-simulation `95 %` & `60 %` bands and segment data |
| **Fig. S1.7** | `figures/07_all_motor_types.png` | Total drive mass vs. torque for all `7` orthogonal traction-motor categories (`2020`, `2045`, `2070`) with anchor markers |
| **Fig. S1.8** | `figures/08_distributions.png` | `2020` probability density functions and `2010–2070` full-epistemic trajectories (`400 Nm`) for total mass and permanent magnets |
| **Fig. S1.9** | `figures/09_magnet_grade_scenarios.png` | Dysprosium and terbium sensitivity across `150 °C (SH)`, `180 °C (UH)`, and `200 °C (EH)` grades including logistic GBD transition |
| **Fig. S1.10** | `figures/10_prototype_multimodel_validation.png` | Multi-model comparison (`M0–M6`) against `12` independent physical teardowns (`2012–2026`) |
| **Fig. S1.11** | `figures/11_prototype_gsa_shapley.png` | Exact variance decomposition (`2050`) across per-vehicle `Dy`, `Nd`, `Cu 800 V`, electrical steel, and EU fleet-wide `Nd` |
| **Fig. S1.12** | `figures/12_prototype_before_after_epistemic.png` | Before-vs.-after impact (`M0 → M5` vs. `M6`), full epistemic trajectory bands, and `2030` disruption sensitivities (`S1–S7`) |

**Machine-Readable Interface (`data/consolidated/`):** `TractionMotor_for_stockandflow.xlsx` / `.csv` (`82'533` composition rows + `165` magnet element rows) and `draws/` (`69` `float32` `.npy` arrays totaling `833 MiB`: `41` base-year mass arrays, `15` magnet chemistry arrays, and `13` factored epistemic multiplier arrays).
