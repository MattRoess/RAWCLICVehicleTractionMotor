# RAWCLICVehicleTractionMotor

What electric traction motors are made of, consolidated from the underlying
sources: give it a motor type, a torque, a voltage class and a year, get
kilograms per vehicle by material.

It is the traction-motor counterpart to `RAWCLICVehicleBattery` (batteries),
`RAWCLICVehicleComposition` (whole car) and `RAWCLICVehicleElectronics` (BEV
electronics), and it feeds
`RAWCLICStockAndFlow/code/04_03_tractionmotors.py`.

**Start with `documentation/HANDOVER.md`** -- what this stands on, what was
corrected and why, and what is still open. `documentation/METHODOLOGY.md` is
the long form, `GEMINI.md` carries the standing project verification and figure
standards, `documentation/gemini/APPENDIX_TRACTION_MOTOR_COMPOSITION.md` is the
publication-ready BEV paper appendix chapter,
`documentation/gemini/CRITICAL_REVIEW_AND_SENSITIVITY_REPORT.md` holds the full
multi-model review and Trust Scorecard, and
`documentation/gemini/VERIFICATION.md` logs every verification run.

---

## Running it

Five stages, in order. No arguments, and not by oversight: **every setting is in
`src/params_schema.py`**, so a switch that only exists on a command line is a
switch the person running this never sees.

```bash
./.venv/bin/python 00_parameters.py
./.venv/bin/python 01_composition.py
./.venv/bin/python 02_verify_statistics.py
./.venv/bin/python 03_model_comparison_and_sensitivity.py
./.venv/bin/python 04_motor_schematics.py
```

`00_parameters.py` validates the settings (`55` parameters across `7` orthogonal
motor categories) and regenerates `params.xlsx` and
`documentation/PARAMETER_REFERENCE.md` from them. Both are OUTPUTS -- editing
either changes nothing, because nothing reads them.

`01_composition.py` is the production stage: read the sources, audit them,
verify the stator reading, correct what is established, audit again, run the
`200'000`-draw factored epistemic + aleatory Monte Carlo regression and
stoichiometric grain-boundary-diffusion (GBD) magnet-element layer, and write
the datasets, draws, and core figures (`01`--`09`).

`02_verify_statistics.py` runs `43` independent verification & validation
checks: physical conservation invariants, `anchor_year` spec vintage fidelity,
factored epistemic reconstruction fidelity, primitive sampler PIT /
Anderson-Darling / Cramér-von Mises / Wasserstein-1 / TOST checks, multi-stream
`PCG64DXSM` PRNG independence, MCSE and split-half convergence, copula
tail-dependence stress tests, RQMC cross-check, and 6-metric Global Sensitivity
Analysis.

`03_model_comparison_and_sensitivity.py` runs the `7`-model structural
comparison (`M0`--`M6`, including the RWTH Aachen 2026-calibrated two-regime
S-curve `M6`), `12`-motor out-of-sample physical teardown validation
(`2012`--`2026`), `7` boundary and disruption sensitivities (`S1`--`S7`,
including Terbium-rich GBD `S7`), unified `6`-metric GSA with exact Shapley
decomposition, the deterministic `TRUST_QUALIFICATION_SCALE.md v1.0` scorecard,
and the `3` `FigureTests v0.13.0` (`0`-fault) analytical prototype figures
(`10`--`12`).

`04_motor_schematics.py` composes `10` high-resolution `16:9`
(`4'800 × 2'700 px`, `300 dpi`, `Luciole`, `0` `FigureTests v0.13.0` faults)
engineering schematics and visual comparison plates into `figures/schematics/`:
`8` split operating-principle plates (`01`--`07`, including both double-sided
axial-flux topologies: dual-rotor/single-stator YASA `06a` and
dual-stator/single-rotor `06b`) pairing verified 3D mechanical cutaways with
exact electromagnetic cross-sections, plus `2` visual comparison plates (`08`
architecture gallery and `09` advantages/trade-offs matrix).

### What it writes, into `data/`

`data/` has three folders and each says what is in it: **`raw/`** what this code
opens, **`composition/`** what it produces for its own use, **`consolidated/`**
the interface another repository reads. Nothing else lives under `data/` -- if a
file there is written by no stage in this repository, that is a bug, not an
archive.

Into `data/consolidated/`, which is the whole interface to the stock-and-flow
model and holds nothing else:

| file | |
|---|---|
| `TractionMotor_for_stockandflow.xlsx` | what `04_03_tractionmotors.py` reads: **`82'533` rows** on `Consolidated data` (`7` motor categories, `61` annual years `2010`--`2070`), **`165` rows** on `Magnet elements` (`5` magnet-bearing categories × `3` grades × `11` elements), plus `corrections` and `findings` |
| `TractionMotor_for_stockandflow.csv` | the same `Consolidated data` table, as CSV |
| `draws/` | the `200'000` simulations (`69` `.npy` arrays, `833 MiB`): **`41`** `float32` `(200000, 12)` base-year mass draw arrays, **`15`** magnet-element fraction arrays (`5` magnet-bearing categories × `SH`/`UH`/`EH`), **`13`** factored epistemic propagation arrays (`year_scale` × `5`, `voltage_copper`, `gbd_adoption`, `magnet_chem` bulk/GBD × `6`), plus `torque_grid.txt`, `draw_scales.csv`, `epistemic_manifest.csv`, and `draws_manifest.csv` |

Into `data/composition/`, for this project's own use:

| file | |
|---|---|
| `TractionMotor_composition_by_torque.csv` | **the material deliverable.** `90'036` rows, no segment dimension |
| `TractionMotor_composition_trajectory.csv` | by segment, `62'586` rows |
| `TractionMotor_composition.xlsx` | current composition, `8` sheets, house schema |
| `TractionMotor_magnet_elements.csv` | magnet `e-m` shares across `SH`/`UH`/`EH` grades (`165` rows) |
| `TractionMotor_element_mass_by_torque.csv` | magnet element masses in kg/vehicle (`362'340` rows) |
| `TractionMotor_heavy_rare_earth_scenarios.csv` | `Dy` and `Tb` across `SH`/`UH`/`EH` grades (`360` rows) |
| `TractionMotor_element_checks.csv` | iron-balance reconciliation (`15` rows) |
| `composition_audit.csv` | every finding, before and after correction (`0` blocking) |
| `statistical_verification_summary.csv` | `43`-check independent V&V summary written by `02_verify_statistics.py` |
| `global_sensitivity_2050.csv` | `6`-metric Global Sensitivity Analysis table written by `02_verify_statistics.py` |
| `03_model_comparison.csv` | `7`-model (`M0`--`M6`) structural comparison written by `03_model_comparison_and_sensitivity.py` |
| `03_before_vs_after.csv` | `M0` legacy vs. `M5` upgraded impact summary |
| `03_disruption_sensitivities.csv` | `7` boundary and disruption sensitivities (`S1`--`S7`) |
| `03_out_of_sample_validation.csv` | `12`-motor physical teardown validation (`2012`--`2026`) |
| `03_structural_gsa.csv` | unified `6`-metric GSA & exact Shapley decomposition (`2050`) |
| `03_trust_scorecard.csv` | deterministic `TRUST_QUALIFICATION_SCALE.md v1.0` layer scorecard |

Plus **twelve** analytical figures in `figures/` (`01_material_efficiency.png`
through `09_magnet_grade_scenarios.png` from Stage `01`, and
`10_prototype_multimodel_validation.png` through
`12_prototype_before_after_epistemic.png` from Stage `03`), and **ten** `16:9`
engineering schematics and visual comparison plates in `figures/schematics/`
(`01`--`09`, incl. `06a` and `06b`, from Stage `04`).

`RAWCLICStockAndFlow` is pointed at `data/consolidated/` through
`params.materials.traction_composition_dir` and reads the workbook where it
lies, exactly as it reads `RAWCLICVehicleBattery/data/consolidated`. **It keeps
no copy** -- traction motor information lives in this project and nowhere else.

### Where a source lives, and why there are two places

**A file this code opens is in `data/raw/`.** Today that is the Zenodo
consolidated workbook, the EV Database fleet snapshot, and Matthias's magnet
element workbook (`10_MaterialElementDefinitions.xlsx`), and nothing else.
`documentation/` holds what is read by a person and transcribed -- the Drexler
paper, the practical and comprehensive reports, the critical review. The
Drexler PDF is declared in the registry and never opened, which is the whole
distinction: its numbers reached the code through a person.

Sources are declared in `data.sources` in `src/params_schema.py` -- **adding a
source is a declaration, not a code change**. `role` is a gate enforced in
code: `load()` refuses a verification source. The base is the Zenodo
consolidated dataset; what each source may do, and which two of them are not
independent, is `HANDOVER.md` §2.

### The smoke test

```bash
./.venv/bin/python 99_check_environment.py
```

It checks the interpreter and the pinned packages, and profiles any `.xlsx` it
finds in the project root -- sheets, shape, columns and the distinct values of
every low-cardinality column. It writes nothing. Today the only workbook in the
root is `params.xlsx`, so that is what it profiles.

### In Positron

Open this folder as the workspace. `.vscode/settings.json` already points the
interpreter at `.venv`, activates it in every terminal, and runs scripts from
the project root, so relative paths to the sources resolve the same way whether
the code runs from the console, a script or a notebook cell.

---

## The environment

Python 3.14.4, matching `RAWCLICStockAndFlow` and `RAWCLICVehicleBattery`.
Versions are pinned in `requirements.txt`; `ipykernel` is there because Positron
needs it to start a Python console.

```bash
~/.pyenv/versions/3.14.4/bin/python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
```

⚠️ **The project lives in iCloud Drive and `.venv` does not survive it.**
Working across two Macs left 222 empty directories under `site-packages` on
2026-09-21 -- `numpy/_utils/` among them, which fails as
`cannot import name 'set_module' from 'numpy._utils' (unknown location)` rather
than as a missing package. It is not repairable in place: delete `.venv` and run
the two lines above. Rebuilding takes about a minute, and no data or code is in
there.

## Data is not in the repository

Same rule as the sibling projects: `.gitignore` excludes every `.xlsx`, `.csv`,
`.pkl`, `.npy`, `.png` and `.jpg`. A fresh clone gets the CODE ONLY and cannot run
until the source documents are supplied separately -- iCloud, shared drive,
however they are distributed -- and the deliverable is handed to the
stock-and-flow model directly, not through GitHub.

## Licence

The code and the documentation written for this repository are licensed under
[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
(CC BY 4.0): you may share and adapt them, commercially too, as long as you give credit,
link to the licence and say if you changed anything. The full text is in
[LICENSE](LICENSE), and every Python file carries the notice
`Copyright © 2026 Empa, Matthias Roesslein`.

**Not covered by it:** the documents received from others and kept under
`documentation/TractionMotor/` (the Drexler paper, the reports, the review and the Zenodo data
description), and the data the project reads (the Zenodo consolidated dataset and the EV Database
snapshot), which are not part of this repository. They stay under their owners' terms.
