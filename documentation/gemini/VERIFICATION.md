# Verification and Validation — `RAWCLICVehicleTractionMotor`

This log records every verification check (code correctness, conservation, sampler PIT, PRNG independence, MCSE convergence, copula robustness, `FigureTests v0.13.0`, and `statistical_tests.trust` parity) and external validation check performed on `RAWCLICVehicleTractionMotor`. Newest entries first.

---

## 2026-12-19 (Stage 04 Close-Out): Ten `16:9` Option-A Engineering Schematics & Visual Comparison Plates (`04_motor_schematics.py` → `0` `FigureTests v0.13.0` Faults)

**What & How.**
- Verified axial-flux physical topologies directly against primary factory and teardown video evidence on `youtube.com`: Mercedes-Benz Berlin-Marienfelde YASA production (`jlYMhS1w7qE`, `9:39` — two outer magnetic rotor discs pressed onto one central yokeless stator, `R–S–R`) and Munro Live YASA YM360 teardown (`m507ryWhc6c`, `1:08`, `11:34`, `19:08` — `~4 mm` magnets, `~1.0×` radial magnet mass, `~30 kg` steel reduction), paired with the complementary dual-stator / single-rotor (`S–R–S`) topology (two stationary outer coil stators sandwiching one thin central magnet rotor disc).
- Generated and individually audited `8` flux-free 3D mechanical cutaways (`figures/schematics/raw/*.jpg`, gitignored via `.gitignore`) checking BEV footless housings, smooth rotor barrels, sealed rear EESM exciter brushes/slip rings, explicit AWD parallel-shaft helical gearboxes, intact YASA yokeless stator coils + shaft-mounted dual rotors, dual-stator `S–R–S` coil/magnet/coil layering, and DeepDrive outer-rotor-to-housing running clearance + central planetary gears.
- Authored standalone Stage `04` generator `04_motor_schematics.py` (`CC BY 4.0`, `11 / 11` Python files compliant), rendering `10` high-resolution `16:9` (`4'800 × 2'700 px`, `300 dpi`) plates into `figures/schematics/`: `8` split Option-A plates (`01`–`07`, including both `06a` YASA `R–S–R` and `06b` Dual-Stator `S–R–S`, pairing clean 3D hardware with exact $\nabla \cdot \mathbf{B} = 0$ electromagnetic cross-sections / two-state drivetrain operation) plus `2` visual comparison plates (`08` `2 × 4` gallery, `09` `8`-row advantages & trade-offs matrix).
- Ran built-in `FigureTests v0.13.0` (`all 37 rules`, real `Luciole` font, `tight=False`) and visually inspected all `10` saved PNGs pixel-by-pixel (plus full-resolution left-panel zooms on `01`, `04`, `06b`, `07`). Caught and fixed `3` subtle polish/physics items before final re-run: Plate `05` cyan color-key label (`Active drive power`), Plate `06b` ball-bearing callout dot (`0.452, 0.402`), and Plate `07` radial flux-arrow parity (`N → S` across both air gaps) + inner-magnet dot (`0.506, 0.354`).

**Verified Results.**
- **`04_motor_schematics.py` final production run (`1m 35s`, exit code `0`):**
  - Plates `01`, `02`, `03`, `04`, `05`, `06a`, `06b`, `07`, `08`, `09`: **`0` faults each (`TOTAL FIGURETESTS v0.13.0 FAULTS ACROSS ALL 10 PLATES: 0`)**.
  - **Repository figure total: `22 / 22` PNGs (`12` analytical `01`–`12` + `10` engineering schematics `01`–`09`) PASS `FigureTests v0.13.0` with `0` faults and pixel-level visual QA.**
- **Physics & mechanical QA across all `8` cross-sections:** Verified $\nabla \cdot \mathbf{B} = 0$ closed loops, `N → S` air-gap flux directions (`01`, `02`, `06a`, `06b`, `07`), Faraday/Lorentz slip induction signs (`03`: CCW field → `⊗` under `N`, `⊙` under `S` → CCW rotor torque), Ampere right-hand rule coil polarities (`04`, `06a`, `06b`), and exact rotating-vs.-stationary clearances (`07`).
- **Unmodified boundaries:** `data/raw/`, `../RAWCLICMaterials/`, `RAWCLICVehicleElectronics`, `RAWCLICVehicleBattery`, `RAWCLICVehicleComposition`, `RAWCLICStockAndFlow`, and `requirements.txt` remain completely untouched.

---

## 2026-12-19 (Finalized): Complete Core Figure Suite (`01`–`09` → `0` `FigureTests v0.13.0` Faults), `10/10` `CC BY 4.0` Headers, and Publication Appendix Chapter

**What & How.**
- Added `CC BY 4.0` licence notices alongside copyright headers across all `6` remaining Python modules (`00_parameters.py`, `01_composition.py`, `99_check_environment.py`, `src/__init__.py`, `src/bootstrap.py`, `src/params_io.py`) → **`10 / 10` Python files compliant**.
- Upgraded the shared plotting palette and all `9` core figure functions (`01_material_efficiency.png` through `09_magnet_grade_scenarios.png`) in `src/composition.py` to a mathematically verified `7`-color USWDS/Tol colorblind-safe master clique (`min normal CAM02-UCS = 23.7 ≥ 21.0`, `min CVD CAM02-UCS = 12.7 ≥ 10.5`), Swiss `1'000` ticks, `Luciole` font (`≥ 11 pt` panel titles, `≥ 9 pt` labels/legends, `≥ 8 pt` annotations), zero interior gridlines, outside legends, and one color = one meaning per figure.
- Re-ran `audit_core_01_09.py` (`FigureTests v0.13.0`, all `37` rules, `Luciole` font), visually inspected every updated PNG (`01`–`09`) pixel-by-pixel via `read_file`, and re-verified `00_parameters.py` and `02_verify_statistics.py`.
- Authored the impersonal, publication-ready BEV composition paper appendix chapter `documentation/gemini/APPENDIX_TRACTION_MOTOR_COMPOSITION.md` (secondary raw materials first, full data/model/GSA/MCSE/Trust coverage, non-embedded figure index pending visual sign-off).

**Verified Results.**
- **`FigureTests v0.13.0` across ALL `12` figures (`01`–`12`, real `Luciole` font):**
  - Core figures `01`–`09`: reduced systematically from **`218 → 15 → 2 → 1 → 0` faults** (`0 / 37` rules violated on every figure; visually verified pixel-by-pixel).
  - Stage `03` figures `10`–`12`: **`0 / 37` faults** (verified earlier today; visually verified pixel-by-pixel).
  - **Repository total: `12 / 12` figures PASS with `0` faults.**
- **`00_parameters.py` & `02_verify_statistics.py` re-run after `src/composition.py` figure edits:** `exit code 0`, **`43 / 43` checks PASSED (`0` failed)** (`16 s`).
- **Unmodified boundaries:** `data/raw/`, `../RAWCLICMaterials/`, `RAWCLICStockAndFlow`, `RAWCLICVehicleElectronics`, `RAWCLICVehicleBattery`, `RAWCLICVehicleComposition`, `requirements.txt`, and Git remote/commits remain untouched pending explicit approval.

---

## 2026-12-19: AI2040 Rules Adoption, Spec `anchor_year` Vintage Alignment, Two-Regime `M6`, Terbium Swap `S7`, `FigureTests v0.13.0` (`0` Faults on `10`–`12`), and `RAWCLIC Trust Scale v1.0` Parity

**What & How.**
- Created project-level `GEMINI.md` adopting the AI2040 standing rules (`../RAWCLICDataCenters/GEMINI.md`, `../RAWCLICHumanoidRobots/GEMINI.md`, `../TRUST_QUALIFICATION_SCALE.md`), added `CC BY 4.0` Licence notices alongside copyright headers in modified Python files, and registered `drexler2026` (`Energies 19(21), 5324`, `N = 115`, `2019–2025`, `role='verification'`) in `src/params_schema.py`.
- Added per-spec `anchor_year` (`2016` BMW i3 PM-SynRM, `2020` Drexler IM composite, `2026` YASA YM360-400, `2026` DeepDrive CD 450) in `src/params_schema.py` and exact `vintage_to_base = 1.0 / factor(anchor_year, klass, params)` conversion in `src/composition.py` (`_spec_by_torque`) before adding 2020 radial `gearbox_draws`, plus Swiss thousands apostrophe formatter `_swiss_formatter()`.
- Added Check `1e2` (`spec_anchor_vintage_fidelity`) to `02_verify_statistics.py`; added Model `M6` (two-regime RWTH Aachen 2026 S-curve → physical floor), Sensitivity `S7` (Terbium-rich GBD swap `0.80 wt% Tb + 0.40 wt% Dy`), and deterministic `run_trust_scorecard()` (`TRUST_QUALIFICATION_SCALE.md v1.0`) to `03_model_comparison_and_sensitivity.py`.
- Re-ran the complete numbered pipeline (`00_parameters.py` → `01_composition.py` → `02_verify_statistics.py` → `03_model_comparison_and_sensitivity.py`) at `N = 200'000` draws.
- Audited `03_trust_scorecard.csv` against `../StatisticalTests/src/statistical_tests/trust.py` (`v0.9.0`) and audited figures against `../FigureTests/src/figure_tests` (`v0.13.0`) with `Luciole` fonts loaded from `../RAWCLICDataCenters/fonts/Luciole/`.

**Verified Results.**
- **`00_parameters.py`:** `exit code 0`, `55` parameters valid, `params.xlsx` & `documentation/PARAMETER_REFERENCE.md` regenerated.
- **`01_composition.py` (`2m 58s`):** `exit code 0`, `0` blocking audit findings (`39 → 0` resolved: `C1–C6`), `69` `.npy` arrays (`834 MB` total in `data/consolidated/draws/`), `82'533` StockAndFlow export rows, `90'036` torque-grid rows, `362'340` element-mass rows.
- **`02_verify_statistics.py` (`16s`):** **`43 / 43` checks PASSED (`0` failed)** (`data/composition/statistical_verification_summary.csv`):
  - `spec_anchor_vintage_fidelity`: `i3@2016 = 42.14 / 42.0 kg` (`+0.34 %`), `YASA@2026 = 14.87 / 15.0 kg` (`-0.85 %`), `CD450@2026 = 62.15 / 62.5 kg` (`-0.56 %`), `max_err = 0.85 %` (`< 2.5 %`).
  - `factored_epistemic_draws_matches_export`: `max_rel_err = 1.06e-07` (`float32` exact).
  - `magnet_stoichiometric_gbd_conservation`: `max|sum - 1| = 5.55e-16`, `TRE ∈ [0.3000, 0.3200]`, `maxCo = 0.0300`, `minFe = 0.6276`.
  - `prng_multistream_independence_190_pairs`: `0` BH-FDR Spearman rejections, `0` Chatterjee $\xi_n$ rejections, `max R²-HSIC = 0.0153`.
  - `MCSE & split-half convergence (13 targets)`: `max_rel_MCSE = 0.004 %–0.119 %` (`< 0.5 %`), `W₁/IQR = 0.00162–0.00518` (`< 0.015`).
  - `rqmc_sobol_vs_iid_Dy_2050_mean`: `0.116 %` diff (`< 0.5 %`); C1 Gaussian vs. Student-$t_4$ copula width delta `0.43–1.25 %`.
- **`03_model_comparison_and_sensitivity.py` (`30s`):** `exit code 0`; `M0–M6`, `S1–S7`, 12-motor validation, 6-metric GSA, and `03_trust_scorecard.csv` written cleanly.
- **`statistical_tests.trust` parity check:** **`max_diff = 1.42e-14`** across all 7 layers (`U1 = 80 % High`, `U2 = 65 % Moderate-High`, `U3 = 35 % Moderate-Low`).
- **`FigureTests v0.13.0` (`Luciole` font) + visual PNG inspection:**
  - Prototype figures `10_prototype_multimodel_validation.png`, `11_prototype_gsa_shapley.png`, `12_prototype_before_after_epistemic.png`: **`0` faults across all 37 rules** (reduced from `67 → 3 → 0`), visually inspected pixel-by-pixel.
  - Legacy core figures `01`–`05` audited for baseline visibility: **`118` pre-existing faults** (primarily USWDS `#c05600` vs `#d54309` CAM02-UCS deutan separation `1.5 < 10.5`, legend/line overlap notices, and `8.8 pt` legend text). Held unchanged pending approval of prototypes `10`–`12` under the Standing Rule §5 prototype gate.
- **Unmodified boundaries:** `data/raw/`, `../RAWCLICMaterials/`, `RAWCLICStockAndFlow`, `RAWCLICVehicleElectronics`, `RAWCLICVehicleBattery`, `RAWCLICVehicleComposition`, and `requirements.txt` remain untouched.

---

## 2026-12-18: Initial 7-Category Upgrade, Factored Epistemic Propagation, and Phase 1–3 Research Audit

- Upgraded `RAWCLICVehicleTractionMotor` from 5 categories (deterministic scales, static raw-workbook NdFeB chemistry, unfixed `C3` EESM `zero-interval` defect, blank `C5`) to 7 orthogonal primary categories, stoichiometric time-evolving GBD chemistry, Drexler `C3`/`C5` fixes, and 200'000-draw factored epistemic propagation (`42 / 42` V&V PASS, committed and pushed as `0802493`).
- Completed exhaustive 110-video YouTube teardown synthesis (`documentation/gemini/YOUTUBE_TEARDOWN_REPORT.md`, 108 retained, 100 % Munro Live certified) and literature/datasheet audit (`documentation/gemini/LITERATURE_AND_MODEL_REVIEW.md`).
