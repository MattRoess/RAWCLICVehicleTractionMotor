---
description: Standing rules, architecture, Monte Carlo, Level-of-Trust, FigureTests v0.13.0, and collaboration standards for RAWCLICVehicleTractionMotor (adopted from AI2040).
---

# GEMINI.md — `RAWCLICVehicleTractionMotor`

Standing rules for every Antigravity / Gemini session in `RAWCLICVehicleTractionMotor` (on either Mac). Adopted from the AI2040 project rules (`../RAWCLICDataCenters/GEMINI.md`, `../RAWCLICHumanoidRobots/GEMINI.md`, and `../TRUST_QUALIFICATION_SCALE.md`) on 2026-12-19. Check this file before acting, not only against the newest message.

## 1. Repository Identity & Read First

- **Visibility:** **PUBLIC (`main` branch) — STRICT ZERO-NDA RULE.** Never place private/NDA supplier names, proprietary commercial teardown spreadsheets (A2Mac1 / DARWIN raw tables), or private sibling-repo identifiers into code, workbooks, figures, or documentation.
- **Read first:**
  1. `documentation/gemini/HANDOVER.md` — current status, verified outputs, and exact next steps.
  2. `documentation/HANDOVER.md` — upstream chronological history and locked baseline decisions.
  3. `documentation/gemini/VERIFICATION.md` — verification & validation audit trail.
  4. `documentation/gemini/CRITICAL_REVIEW_AND_SENSITIVITY_REPORT.md` — AI2040-grade multi-model review, GSA, and Level-of-Trust Scorecard.
  5. `documentation/METHODOLOGY.md`, `documentation/SOURCE_AUDIT.md`, `documentation/PARAMETER_REFERENCE.md`, `documentation/gemini/LITERATURE_AND_MODEL_REVIEW.md`, `documentation/gemini/YOUTUBE_TEARDOWN_REPORT.md`.
- **Pipeline stages (strict numbered `00` → `04` execution, run by pressing Run with no CLI arguments):**
  - `00_parameters.py` — parameters only (`src/params_schema.py` → `params.xlsx`, `documentation/PARAMETER_REFERENCE.md`).
  - `01_composition.py` — source loading, audit, corrections (`C1–C6`), 200'000-draw factored epistemic Monte Carlo across 7 orthogonal primary motor categories, stoichiometric time-evolving GBD NdFeB chemistry, StockAndFlow export, and core figures `01`–`09`.
  - `02_verify_statistics.py` — independent V&V suite (`43` checks: invariants, anchor-year vintage fidelity, PIT + AD/CvM/W1/TOST + BH-FDR, 20-stream `PCG64DXSM` independence, Maritz–Jarrett MCSE & split-half `W1/IQR`, copula stress tests, RQMC Sobol' cross-check, 6-metric GSA).
  - `03_model_comparison_and_sensitivity.py` — competing structural models (`M0`–`M6`), disruption sensitivities (`S1`–`S7`), out-of-sample physical teardown validation (`2012–2026`), unified 6-metric GSA + exact Shapley variance decomposition, RAWCLIC Trust & Credibility Scorecard (`TRUST_QUALIFICATION_SCALE.md v1.0`), and comparison figures `10`–`12`.
  - `04_motor_schematics.py` — `10` high-resolution `16:9` (`4'800 × 2'700 px`, `300 dpi`, `Luciole`, `0` `FigureTests v0.13.0` faults) Option-A engineering schematics & visual comparison plates (`figures/schematics/01`–`09`, incl. both double-sided axial-flux topologies `06a` YASA `R–S–R` and `06b` Dual-Stator `S–R–S`).
  - `99_check_environment.py` — interpreter and package smoke test.
- **`documentation/` separation:** Received sources live in `documentation/TractionMotor/`; assistant documents live in `documentation/gemini/`. Never mix them.

## 2. Collaboration & Scope Discipline

- **DO ONLY WHAT MATTHIAS EXPLICITLY ASKED FOR — NOTHING MORE.** Proposals, options, recommendations, or items marked "later" wait for his explicit approval. Never widen scope; report adjacent issues in one sentence rather than fixing them unasked.
- **Only Matthias moves work forward; step by step.** Answer the question asked and stop. Wait for his answer to every open point before moving to the next item. Before building, restate the request as a concise checklist, flag ambiguities with recommendations, and do not build past an unresolved ambiguity.
- **"Handover, commit and push" ends the session.** Write the handover, make that one commit, push, report cleanly in a few lines, and stop — no follow-up edits, helpers, or second commits.
- **Short, structured, English-only communication.** Lead with the answer/outcome, use concise tables and clickable `file://` links, avoid long prose walls. Reply in English always (even after context compaction).
- **Never contradict Matthias.** If he states something exists or was specified, inspect the exact path/file/line he names first and report what it holds.
- **Fix means fix, never remove.** Never delete or overwrite Matthias's files, rows, figures, or outputs unasked. List leftovers with proof that nothing reads them and ask once before deleting by exact name (no dead code, flags, or compatibility shims).
- **Ask before creating new files, folders, tools, or wrappers.** No forks or split sessions unless asked.
- **Interruptions & new rules:** If Matthias interrupts mid-turn, address the interruption immediately. Any standing correction he gives is written into this `GEMINI.md` in the same turn.
- **Never stop silently & always state next steps (`2026-12-18`):** Never stop execution while approved work remains undone unless hitting an explicit approval/ambiguity gate or `< 5 %` credit guard. Whenever execution pauses or stops for any reason, explicitly tell Matthias (1) why execution is pausing/stopping, (2) what is 100 % completed and verified, and (3) the exact ordered list of remaining tasks/questions.
- **Zero personal references or draft placeholders in scientific texts (`2026-12-17`):** Never include references to Matthias (`[FOR MATTHIAS: ...]`, `Matthias's`, author notes, or incomplete placeholders) anywhere in critical reviews, manuscript drafts, appendices, or formal scientific reports. Write 100 % complete, impersonal, publication-ready academic prose; if an external input or decision is needed from Matthias, ask him directly in chat.
- **Standard for critical reviews & appendix redrafts (`2026-12-17`):** A critical review must empirically implement and compare alternative statistical models (marginal distribution families, copulas/tail dependence, scaling laws, trajectory/saturation curves, priors), actively search the internet for additional primary data to quantify data/modeling/statistical gaps, conclude with an explicit quantitative **Level-of-Trust Scorecard** (`../TRUST_QUALIFICATION_SCALE.md`) plus the exact primary measurements/data access needed to do better, and ensure all figures are visually harmonious, readable, and strictly gridless (`FigureTests v0.13.0`).
- **Mandatory visual approval gate for every graphic & figure (`2026-12-17`):** Show every newly created or redesigned graphic, flowchart, illustration, and data figure directly to Matthias for his explicit visual inspection and approval **before** embedding it into any report, manuscript, or PDF document.
- **Hourly & weekly credit guard (`< 5 %` graceful stop & handover, `2026-12-17`):** Keep track of hourly and weekly quota/credit state wherever observable (and checkpoint progress cleanly after each milestone); if either hourly or weekly credit drops below `5 %` (or upon any low-quota warning), immediately stop execution and write a complete `documentation/gemini/HANDOVER.md` plus chat summary so work resumes seamlessly at the exact point left off.
- **Read scope:** Every file inside the parent `GitHub/` folder may be read; anything outside it requires permission first. Permission to read is never permission to modify.

## 3. Data, Sources & Focus

- **Primary research focus:** Secondary raw materials of the energy transition — **metals and their alloys come first** in every search, table, figure, and model effort (heavy & light rare earths `Dy, Tb, Nd, Pr`, cobalt `Co`, copper `Cu`, electrical steel, structural steel, aluminium `Al`, magnesium `Mg`). Non-metals of no recovery interest (insulation, resin, paint, plastics) go last on separate pages, never mixed with metals.
- **Never modify `data/raw/` or `../RAWCLICMaterials/`.** Report any source faults found (e.g., `TRE ≈ 36.3 %` or `Co = 6 %` in `10_MaterialElementDefinitions.xlsx`, `C3` EESM fill-down in Zenodo) cleanly and apply documented code-layer corrections only.
- **Project independence:** Every data file opened by stage code lives inside `data/raw/`. Received literature PDFs live in `documentation/TractionMotor/`.
- **Representative, first-hand sources & provenance:**
  1. Every value comes from sources of the **same kind** (BEV traction motors & teardowns, not generic industrial motors).
  2. Use representative multi-source spreads (`min / mode / max`), never best-in-class outliers as fleet averages.
  3. Record source type (Direct measured teardown / Manufacturer datasheet / Derived / Bounded estimate).
  4. Show a source table before proposing new `min / mode / max` bounds.
  5. What research cannot settle is estimated (`E`) with realistic `min / mode / max` bounds and stated physical basis (never zero, never a fixed point guess).
  6. When providing PDF download links for Matthias, give direct `.pdf` links with no logins, only the specific documents needed.

## 4. Monte Carlo, Statistics, Memory & Trust Qualification

- **Correct, vectorized Monte Carlo (`200'000` final simulations for production).** Vectorize over draws (no Python loops over runs); never cut draw counts or narrow bands to save time.
- **Never normalise independent draws in a calculation.** Use explicit remainders or log-space stabilized simplices (`logsumexp`) as agreed.
- **Keep full draw distributions at every level** (compact factored `.npy` arrays in `data/consolidated/draws/` so `RAWCLICStockAndFlow` pairs draw `i` with draw `i` across all 61 years, 3 voltages, 7 motors, and 3 magnet grades). Compute sums and ratios on raw draws before percentiles.
- **A `0` is not part of a distribution.** For zero-inflated mixtures (e.g., fleet averages containing magnet-free `EESM` / `IM`), compute conditional medians & 95 % intervals over positive draws alongside `held_share`, while keeping raw zeros in draw arrays for unconditional totals.
- **Discrete regimes are drawn or bracketed as scenarios, never blended.**
- **Modern UQ / GSA / MCSE standards:** Use `SeedSequence` (`PCG64DXSM`), exact Kruskal Iman–Conover, Maritz–Jarrett quantile MCSE + split-half `W1/IQR` convergence, PIT + AD/CvM/W1/TOST + BH-FDR, multi-stream independence (Spearman, Chatterjee $\xi_n$, $R^2$-HSIC), RQMC Owen-scrambled Sobol' cross-check, and 6-metric modern GSA (`PRCC`, Gamboa Rank-Sobol $S_1$, Chatterjee $\xi_n$, Borgonovo $W_1$, Da Veiga $R^2$-HSIC, exact Shapley).
- **Level-of-Trust qualification (`2026-12-19`):** Use the shared **RAWCLIC Trust & Credibility Scale (`../TRUST_QUALIFICATION_SCALE.md`, `statistical_tests.trust >= v0.9.0`)** for every study-level trust scorecard: declare Context of Use (`U1` inventory / `U2` stress test / `U3` forecast), compute deterministic `[V, P, R, E, B]` profiles with the `+25` weakest-link bottleneck cap and separate `COU` roll-ups, enforce the Anti-Inflation Rule (disclosure lifts `B`/`R` only, never `P`/`E`), and keep scores strictly diagnostic (never MC multipliers).
- **Memory & scaling guard:** Keep peak physical memory well within `50 %` of host RAM. Never run `200'000` draws for ad-hoc unit tests (`≤ 20'000` draws max; extrapolate linearly with `× 1.5` safety margin).
- **Verify once per change — never "test to death":** Run checks covering what changed, once, and log results in `documentation/gemini/VERIFICATION.md`. Always verify against primary sources and real file timestamps.
- **Run tables:** Every run recommendation must be a table naming **every stage** with full repo + file path, run vs **do not run**, why, outputs written, and estimated time.

## 5. Figures & Publication Standards (`FigureTests v0.13.0`)

- **Strict `FigureTests v0.13.0` compliance (`0` faults required) + visual inspection of every saved PNG before presentation:**
  - `no_grid`: **zero interior gridlines** (`ax.grid(False)`) — crisp left/bottom spines (`#333333`) and outward ticks.
  - `text_wall`: no prose walls (`≤ 40` words, `≤ 4` lines, `≤ 2` bullets) on data panels.
  - `legend_outside`: legends always outside data panels (at the foot or in free grid space).
  - `jargon_and_codes` & `words`: **zero abbreviations, internal codes, or jargon anywhere** on axes/legends (`NdFeB`, `GBD`, `SH`, `UH`, `EH`, `BOM`, `OEM`, `LFP`, `NMC`, `CNC`, `2N`, `HV/LV/MV`, `ICP-MS`, `XRF`, stage numbers, or math estimator surnames `Borgonovo`, `Gamboa`, `Shapley`, `Wasserstein`, `Dirichlet`, `Gumbel`, `Beta-PERT`, `Zipf`). Plain English understood in 5 seconds.
  - `large_number_scale` & **Swiss thousands separator (`2026-12-18`)**: Never print unscaled numbers `≥ 1'000'000` or shorthand (`100 k`, `1 M`, `70 B`); step up the unit (`g → kg → t → kt → Mt`) or write `1 million`. Use **Swiss thousands apostrophe `1'000`** (`1'000`, `1'200`, `200'000` — **NEVER English comma `1,000`** on figures or slides!).
  - `axis_label_width` & `dead_space`: compact y-axis tick labels (`≤ 22 %` of figure width, `≤ 34 %` of row width) and tight linear quantitative axis fill (`≥ 65 %`).
  - `legend_overload`: one color = one unique meaning per figure (no `" / "` or `"(or ...)"`).
  - **Typography & A4 print fit:** Luciole font, USWDS Grade 60 colorblind-safe palette (`≥ 4.5:1` contrast, CAM02-UCS color-blind separation), regular-weight titles (`≥ 11 pt`), axis/tick/legend labels `≥ 9 pt`, nothing `< 8 pt`, A4 proportions (`≤ 25 × 17 cm` landscape / `≤ 17 × 25 cm` portrait).
  - **PowerPoint / Slide standards (`2026-12-18`):** All `FigureTests v0.13.0` + Swiss `1'000` rules apply; strictly **ONE visual per slide** (`16:9` native, `srcRect = 0` uncropped), centered gridless tables, visible Speaker Notes (`restoredTop sz="70000"`), zero duration badges on slides, 3–4 slide prototype gate.

## 6. Code, Environment & Git

- **Code documentation & copyright:** Every Python file carries:
  - `**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein`
  - `**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in \`LICENSE\` at the root of the repository.`
- **Environment:** **No conda, ever.** Use `.venv` and pinned `requirements.txt`. Do not change pins without asking.
- **Git & GitHub:** Work on `main`; no feature branches; **no data files in git** (`.xlsx`, `.csv`, `.png`, `.npy`, `.pkl`, `.DS_Store`); **commit and push only when Matthias explicitly asks**, leaving `git status` 100 % clean. Git metadata lives in `$HOME/gitdirs/` (outside iCloud).
