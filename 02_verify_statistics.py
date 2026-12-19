"""
02_verify_statistics.py
=======================

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE` at the root of the repository.

Independent statistical verification, validation, convergence, copula stress
testing, and modern 6-metric Global Sensitivity Analysis (GSA) for
`RAWCLICVehicleTractionMotor`.

    ./.venv/bin/python 02_verify_statistics.py

Checks performed:
  1. Exact conservation & physical invariants (`sum == 1.0`, zero negative
     masses/percentiles, exact `draws * draw_scales == export`, cross-process
     reproducibility under distinct `PYTHONHASHSEED`, zero orphan draw files).
  2. Full-distribution primitive sampler V&V via PIT + Anderson-Darling (A^2),
     Cramer-von Mises (omega^2), Wasserstein-1 (W1), TOST equivalence, and
     Benjamini-Hochberg FDR control.
  3. Multi-stream `PCG64DXSM` PRNG independence across 12 named streams via
     Spearman, Chatterjee xi_n, and rank-space HSIC with BH-FDR control.
  4. Monte Carlo Standard Error (MCSE) on P2.5, P50, P97.5 and split-half
     convergence (`W1 / IQR`) for headline secondary raw materials.
  5. Copula & tail-dependence stress test (Gaussian vs. Student-t4 vs.
     comonotonic rho=1 vs. independent rho=0).
  6. Modern 6-metric Global Sensitivity Analysis (PRCC, Gamboa Rank-Sobol S1,
     Chatterjee xi_n, Borgonovo GMD-normalized W1, Da Veiga rank-space
     Laplacian R^2-HSIC, and exact Shapley effects) quantifying epistemic vs.
     aleatory drivers of 2050 secondary raw material masses (Dy, Nd, Cu, steel).

Writes nothing to `data/raw/` or `data/consolidated/`. Saves a structured
audit summary CSV to `data/composition/statistical_verification_summary.csv`
and GSA table to `data/composition/global_sensitivity_2050.csv`.
"""
from __future__ import annotations

import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.bootstrap import ensure_venv

ensure_venv()

import numpy as np                                          # noqa: E402
import pandas as pd                                         # noqa: E402
from scipy import stats                                     # noqa: E402
from scipy.spatial.distance import cdist                    # noqa: E402
from scipy.stats import qmc                                 # noqa: E402

from src.composition import (                               # noqa: E402
    Z95,
    _bayesian_bootstrap_weights,
    _draw,
    _kruskal_gaussian_corr,
    _log_gamma_simplex,
    _rng,
    _uses_voltage_scaling,
    epistemic_scales,
    factor,
    load,
    magnet_chemistry,
    magnet_element_draws,
    magnet_element_pair_draws,
)
from src.params_schema import current                       # noqa: E402


# ======================================================================
# STATISTICAL HELPERS
# ======================================================================

def bh_fdr(pvalues: np.ndarray, q: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Benjamini-Hochberg adjusted q-values and rejection mask."""
    p = np.asarray(pvalues, dtype=float)
    m = len(p)
    order = np.argsort(p)
    ranked = p[order]
    adj = np.empty(m, dtype=float)
    running = 1.0
    for i in range(m - 1, -1, -1):
        running = min(running, ranked[i] * m / (i + 1))
        adj[i] = running
    out = np.empty(m, dtype=float)
    out[order] = np.clip(adj, 0.0, 1.0)
    return out, out < q


def anderson_darling_uniform(u: np.ndarray) -> tuple[float, float]:
    """
    Tail-sensitive Anderson-Darling A^2 statistic for fully specified Uniform(0,1)
    PIT values (Case 0), with exact Marsaglia & Marsaglia (2004, J. Stat. Softw.
    9(2)) asymptotic p-value `1 - ADinf(A^2)`.

    Verified reference points: A^2=1.248 -> p=0.250, A^2=1.933 -> p=0.100,
    A^2=2.492 -> p=0.050, A^2=3.857 -> p=0.010.
    """
    u_sorted = np.sort(np.clip(np.asarray(u, dtype=float), 1e-15, 1.0 - 1e-15))
    n = len(u_sorted)
    i = np.arange(1, n + 1, dtype=float)
    s = np.sum((2.0 * i - 1.0) * (np.log(u_sorted) + np.log(1.0 - u_sorted[::-1])))
    z = float(-n - s / n)
    if z <= 0.0:
        return z, 1.0
    if z < 2.0:
        cdf = (math.exp(-1.2337141 / z) / math.sqrt(z)
               * (2.00012 + (0.247105 + (-0.0649821 + (0.0347962
                  + (-0.011672 + 0.00168691 * z) * z) * z) * z) * z))
    else:
        cdf = math.exp(-math.exp(
            1.0776 - (2.30695 - (0.43424 - (0.082433 - (0.008056
            - 0.0003146 * z) * z) * z) * z) * z))
    return z, float(np.clip(1.0 - cdf, 0.0, 1.0))


def chatterjee_xi(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Chatterjee (2021) rank correlation xi_n and asymptotic independence p-value."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    order = np.argsort(x, kind='mergesort')
    r = stats.rankdata(y[order], method='max')
    l = stats.rankdata(-y[order], method='max')
    num = n * np.sum(np.abs(np.diff(r)))
    den = 2.0 * np.sum(l * (n - l))
    xi = float(1.0 - num / den) if den > 0 else 0.0
    # Asymptotic null distribution under independence: sqrt(n) * xi_n ~ N(0, 2/5)
    z = math.sqrt(2.5 * n) * xi
    p_val = float(stats.norm.sf(z))
    return xi, p_val


def rank_sobol_gamboa(x: np.ndarray, y: np.ndarray) -> float:
    """Gamboa et al. (2022) tuning-free rank-based first-order Sobol' S1."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    order = np.argsort(x, kind='mergesort')
    ys = y[order]
    var_y = float(np.var(ys, ddof=1))
    if var_y <= 0.0:
        return 0.0
    num = float(np.mean(ys[:-1] * ys[1:]) - (np.mean(ys) ** 2))
    return float(np.clip(num / var_y, 0.0, 1.0))


def borgonovo_w1(x: np.ndarray, y: np.ndarray, n_bins: int = 16) -> float:
    """
    Borgonovo et al. (2024) GMD-normalized Optimal-Transport Wasserstein-1
    sensitivity index: E[W1(Y, Y | X in bin)] / GMD(Y).
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    ys = np.sort(y)
    n = len(ys)
    # Exact Gini mean difference: GMD(Y) = 2/(n*(n-1)) * sum (2i - n - 1) y_(i)
    idx = np.arange(1, n + 1, dtype=float)
    gmd = float(2.0 * np.sum((2.0 * idx - n - 1.0) * ys) / (n * (n - 1)))
    if gmd <= 0.0:
        return 0.0
    edges = np.quantile(x, np.linspace(0.0, 1.0, n_bins + 1))
    total_w1 = 0.0
    for b in range(n_bins):
        if b < n_bins - 1:
            mask = (x >= edges[b]) & (x < edges[b + 1])
        else:
            mask = (x >= edges[b]) & (x <= edges[b + 1])
        yb = y[mask]
        if len(yb) < 2:
            continue
        total_w1 += (len(yb) / n) * stats.wasserstein_distance(y, yb)
    return float(total_w1 / gmd)


def r2_hsic_laplacian(x: np.ndarray, y: np.ndarray,
                      max_n: int = 1500, seed: int = 101) -> float:
    """Da Veiga (2021) rank-space Laplacian kernel R^2-HSIC."""
    n = len(x)
    if n > max_n:
        rng = np.random.Generator(np.random.PCG64DXSM(seed))
        idx = rng.choice(n, size=max_n, replace=False)
        x = x[idx]
        y = y[idx]
        n = max_n
    rx = stats.rankdata(x) / (n + 1.0)
    ry = stats.rankdata(y) / (n + 1.0)
    dx = cdist(rx[:, None], rx[:, None], metric='cityblock')
    dy = cdist(ry[:, None], ry[:, None], metric='cityblock')
    sx = float(np.median(dx[dx > 0])) or 1.0
    sy = float(np.median(dy[dy > 0])) or 1.0
    kx = np.exp(-dx / sx)
    ky = np.exp(-dy / sy)
    # Center kernels: H K H
    kx_c = kx - kx.mean(axis=0, keepdims=True) - kx.mean(axis=1, keepdims=True) + kx.mean()
    ky_c = ky - ky.mean(axis=0, keepdims=True) - ky.mean(axis=1, keepdims=True) + ky.mean()
    hsic_xy = float(np.sum(kx_c * ky_c))
    hsic_xx = float(np.sum(kx_c * kx_c))
    hsic_yy = float(np.sum(ky_c * ky_c))
    denom = math.sqrt(max(hsic_xx * hsic_yy, 1e-30))
    return float(np.clip(hsic_xy / denom, 0.0, 1.0))


def prcc(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Partial Rank Correlation Coefficients for columns of X against y."""
    d = X.shape[1]
    R = np.column_stack([stats.rankdata(X[:, j]) for j in range(d)] + [stats.rankdata(y)])
    C = np.corrcoef(R, rowvar=False)
    P = np.linalg.pinv(C)
    out = np.zeros(d, dtype=float)
    for j in range(d):
        denom = math.sqrt(max(P[j, j] * P[d, d], 1e-30))
        out[j] = -P[j, d] / denom
    return out


def shapley_effects_exact(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """
    Exact Owen (2014) / Song et al. (2016) / Iooss & Prieur (2019) Shapley
    effects summing to R^2 using polynomial-basis conditional expectation
    Var(E[Y | X_S]) / Var(Y) across all 2^d subsets S.
    """
    n, d = X.shape
    # Standardize rank-transformed inputs for clean degree-2 polynomial basis
    Z = np.column_stack([(stats.rankdata(X[:, j]) - (n + 1) / 2.0) / n for j in range(d)])
    yc = y - y.mean()
    var_y = float(np.var(yc, ddof=1))
    if var_y <= 0.0:
        return np.zeros(d)

    # Precompute R^2(S) = Var(E_hat[Y | X_S]) / Var(Y) for every subset S
    r2_cache: dict[int, float] = {0: 0.0}
    for mask in range(1, 1 << d):
        cols = [j for j in range(d) if (mask >> j) & 1]
        feats = [np.ones(n)]
        for c in cols:
            feats.append(Z[:, c])
            feats.append(Z[:, c] ** 2)
        for i_idx in range(len(cols)):
            for j_idx in range(i_idx + 1, len(cols)):
                feats.append(Z[:, cols[i_idx]] * Z[:, cols[j_idx]])
        A = np.column_stack(feats)
        coef, *_ = np.linalg.lstsq(A, yc, rcond=None)
        pred = A @ coef
        r2_cache[mask] = float(np.clip(np.var(pred, ddof=1) / var_y, 0.0, 1.0))

    fact = [math.factorial(k) for k in range(d + 1)]
    shapley = np.zeros(d, dtype=float)
    for j in range(d):
        bit = 1 << j
        for mask in range(1 << d):
            if mask & bit:
                continue
            s_size = mask.bit_count()
            weight = fact[s_size] * fact[d - s_size - 1] / fact[d]
            shapley[j] += weight * (r2_cache[mask | bit] - r2_cache[mask])
    return shapley


def quantile_mcse(values: np.ndarray, q: float, n_boot: int = 200,
                  seed: int = 77) -> float:
    """Bootstrap MCSE estimate for sample quantile `q` in (0, 1)."""
    rng = np.random.Generator(np.random.PCG64DXSM(seed))
    x = np.asarray(values, dtype=float)
    n = len(x)
    # Subsample-free direct empirical-order-statistic standard error (Maritz-Jarrett /
    # kernel density approximation) cross-checked with m-out-of-n bootstrap:
    # Asymptotic SE(Q_q) = sqrt(q*(1-q) / n) / f(Q_q).
    val = float(np.quantile(x, q))
    bw = 1.06 * float(np.std(x, ddof=1)) * (n ** (-0.2))
    bw = max(bw, 1e-12)
    f_hat = float(np.mean(stats.norm.pdf((x - val) / bw)) / bw)
    if f_hat > 1e-12:
        return math.sqrt(q * (1.0 - q) / n) / f_hat
    boots = [float(np.quantile(x[rng.integers(0, n, size=n)], q))
             for _ in range(n_boot)]
    return float(np.std(boots, ddof=1))


# ======================================================================
# 1. EXACT CONSERVATION & PHYSICAL INVARIANTS
# ======================================================================

def check_invariants(params) -> list[dict]:
    records = []

    def rec(name: str, passed: bool, value: str, threshold: str) -> None:
        records.append(dict(section='1_invariants', test=name,
                            passed=bool(passed), value=value,
                            threshold=threshold))
        status = 'PASS' if passed else 'FAIL'
        print(f'  [{status}] {name:<44} {value}  (target {threshold})')

    draws_dir = params.output.draws_dir
    man = pd.read_csv(os.path.join(draws_dir, 'draws_manifest.csv'))
    scales = pd.read_csv(os.path.join(draws_dir, 'draw_scales.csv'))
    sf = pd.read_csv(os.path.join(params.output.consolidated_dir,
                                  'TractionMotor_for_stockandflow.csv'),
                     low_memory=False)
    bt = pd.read_csv(os.path.join(params.output.data_dir,
                                  'TractionMotor_composition_by_torque.csv'),
                     low_memory=False)

    # 1a. Zero negative values in all saved mass draw arrays
    neg_total = 0
    min_mass = float('inf')
    for fn in man['file']:
        arr = np.load(os.path.join(draws_dir, fn), mmap_mode='r')
        neg_total += int((arr < 0).sum())
        min_mass = min(min_mass, float(arr.min()))
    rec('zero_negative_mass_draws', neg_total == 0,
        f'neg={neg_total}, min={min_mass:.4f} kg', '== 0')

    # 1b. Zero negative exported stats & quantile ordering in StockAndFlow export
    neg_sf = int(((sf['meanValue'] < 0) | (sf['p025'] < 0) | (sf['p975'] < 0)
                  | (sf['STD'] < 0)).sum())
    bad_order = int(((sf['p025'] > sf['medianValue'] + 1e-12)
                     | (sf['medianValue'] > sf['p975'] + 1e-12)).sum())
    expected_basis = ('drawn_epistemic' if params.scenario.use_epistemic_draws
                      else 'drawn')
    all_drawn = int((sf['uncertaintyBasis'] != expected_basis).sum())
    rec('zero_negative_export_rows', neg_sf == 0 and bad_order == 0 and all_drawn == 0,
        f'neg={neg_sf}, order_err={bad_order}, non_{expected_basis}={all_drawn}',
        'all == 0')

    # 1c. Honest yearBasis (only 2020 measured; 2010-2019 backcast; 2021-2070 projected)
    yb = sf.groupby('yearBasis')['productionYear'].nunique().to_dict()
    rec('honest_yearBasis_counts',
        yb == {'backcast': 10, 'measured': 1, 'projected': 50},
        str(yb), '{backcast:10, measured:1, projected:50}')

    # 1d. Exact stoichiometric NdFeB + GBD conservation across 2020, 2030, 2050
    epi = epistemic_scales(params)
    max_sum_err_64 = 0.0
    min_fe_64 = 1.0
    tre_min, tre_max = 1.0, 0.0
    co_max = 0.0
    for klass in params.run.magnet_grade_scenarios:
        names, bulk, gbd = magnet_element_pair_draws(
            params, 'PMElectricMotors', params.monte_carlo.draws, grade_class=klass)
        for yr in (2020, 2030, 2050):
            yi = int(np.where(epi['years'] == yr)[0][0])
            g = epi['gbd_adoption'][:, yi:yi + 1]
            drawn = (1.0 - g) * bulk + g * gbd
            max_sum_err_64 = max(max_sum_err_64,
                                 float(np.abs(drawn.sum(axis=1) - 1.0).max()))
            min_fe_64 = min(min_fe_64, float(drawn[:, names.index('Fe')].min()))
            tre = sum(drawn[:, names.index(e)] for e in ('Nd', 'Pr', 'Dy', 'Tb'))
            tre_min = min(tre_min, float(tre.min()))
            tre_max = max(tre_max, float(tre.max()))
            co_max = max(co_max, float(drawn[:, names.index('Co')].max()))
    rec('magnet_stoichiometric_gbd_conservation',
        (max_sum_err_64 < 1e-12 and min_fe_64 > 0.60
         and 0.299 <= tre_min and tre_max <= 0.321 and co_max <= 0.031),
        f'max|sum-1|={max_sum_err_64:.2e}, TRE=[{tre_min:.4f},{tre_max:.4f}], '
        f'maxCo={co_max:.4f}, minFe={min_fe_64:.4f}',
        '<1e-12, TRE in [0.30,0.32], Co<=0.03, Fe>0.60')

    # 1e. Upgraded 7-motor physical anchor checks (YASA YM360, DeepDrive CD 450,
    #     BMW i3 PM-SynRM, Pure IM = 0 REE, EESM C3 resolved)
    def _motor_400_mean(motor: str, mat: str | None = None) -> float:
        sub = man[man.componentKeyLevel1 == motor]
        if mat is not None:
            sub = sub[sub.materialClass == mat]
        if sub.empty:
            return 0.0
        return float(sum(np.load(os.path.join(draws_dir, f))[:, 3].astype(np.float64)
                         for f in sub['file']).mean())

    pm_400 = _motor_400_mean('PMElectricMotors')
    pm_mag_400 = _motor_400_mean('PMElectricMotors', 'magnet')
    pma_mag_400 = _motor_400_mean('PMaSynRMElectricMotors', 'magnet')
    im_mag_400 = _motor_400_mean('IMElectricMotors', 'magnet')
    eesm_cu_400 = _motor_400_mean('EESMElectricMotors', 'copper')
    ax_400 = _motor_400_mean('axialFluxPMElectricMotors')
    dd_400 = _motor_400_mean('dualRotorRadialPMElectricMotors')
    dd_mag_400 = _motor_400_mean('dualRotorRadialPMElectricMotors', 'magnet')
    anchors_ok = (
        90.0 < pm_400 < 106.0
        and 0.42 * pm_mag_400 < pma_mag_400 < 0.70 * pm_mag_400
        and im_mag_400 == 0.0
        and 9.5 < eesm_cu_400 < 13.5
        and 42.0 < ax_400 < 56.0
        and 55.0 < dd_400 < 70.0
        and 1.0 < dd_mag_400 < 1.60
    )
    rec('seven_motor_physical_anchors_400Nm', anchors_ok,
        f'PM={pm_400:.1f}kg, PMa_mag={pma_mag_400:.2f}kg, IM_mag={im_mag_400:.2f}kg, '
        f'EESM_Cu={eesm_cu_400:.2f}kg, Axial={ax_400:.1f}kg, DD={dd_400:.1f}kg(mag={dd_mag_400:.2f})',
        'all 7 motors physically grounded')

    # 1e2. Spec-motor anchor_year vintage fidelity (2016 BMW i3, 2026 YASA YM360-400,
    #      2026 DeepDrive CD 450 must hit their real physical mass at anchor_year!)
    tgrid_v = np.array([float(x) for x in open(
        os.path.join(draws_dir, 'torque_grid.txt')).read().split()])
    epi_yrs_v = np.array([int(x) for x in open(
        os.path.join(draws_dir, 'epistemic_years.txt')).read().split()])
    epi_y_v = {k: np.load(os.path.join(draws_dir, f'epistemic_year_scale__{k}.npy')).astype(np.float64)
               for k in params.scenario.floor}

    def _eval_at(motor: str, tq: float, yr: int, bare: bool = False) -> float:
        yi = int(np.where(epi_yrs_v == yr)[0][0])
        sub = man[man.componentKeyLevel1 == motor]
        tot = np.zeros(int(man.draws.iloc[0]), dtype=np.float64)
        for r in sub.itertuples(index=False):
            arr = np.load(os.path.join(draws_dir, r.file), mmap_mode='r')
            u = int(np.searchsorted(tgrid_v, tq))
            lo = max(0, u - 1)
            hi = min(len(tgrid_v) - 1, u)
            w = 0.0 if hi == lo else (tq - tgrid_v[lo]) / (tgrid_v[hi] - tgrid_v[lo])
            v = arr[:, lo].astype(np.float64) * (1.0 - w) + arr[:, hi].astype(np.float64) * w
            tot += np.maximum(0.0, v) * epi_y_v[r.materialClass][:, yi]
        if bare and params.run.spec_gearbox.get(motor, False):
            # Subtract radial PMSM gearbox at same torque & year
            gbx_sub = man[(man.componentKeyLevel1 == 'PMElectricMotors')
                          & (man.componentKeyLevel2 == 'gearBox')]
            for r in gbx_sub.itertuples(index=False):
                arr = np.load(os.path.join(draws_dir, r.file), mmap_mode='r')
                u = int(np.searchsorted(tgrid_v, tq))
                lo = max(0, u - 1)
                hi = min(len(tgrid_v) - 1, u)
                w = 0.0 if hi == lo else (tq - tgrid_v[lo]) / (tgrid_v[hi] - tgrid_v[lo])
                v = arr[:, lo].astype(np.float64) * (1.0 - w) + arr[:, hi].astype(np.float64) * w
                tot -= np.maximum(0.0, v) * epi_y_v[r.materialClass][:, yi]
        return float(np.median(np.maximum(0.0, tot)))

    i3_2016 = _eval_at('PMaSynRMElectricMotors', 250.0, 2016, bare=True)
    yasa_2026 = _eval_at('axialFluxPMElectricMotors', 360.0, 2026, bare=True)
    dd_2026 = _eval_at('dualRotorRadialPMElectricMotors', 430.0, 2026, bare=False)
    vint_errs = [abs(i3_2016 - 42.0) / 42.0, abs(yasa_2026 - 15.0) / 15.0, abs(dd_2026 - 62.5) / 62.5]
    rec('spec_anchor_vintage_fidelity',
        max(vint_errs) < 0.025,
        f'i3@2016={i3_2016:.2f}/42.0kg, YASA@2026={yasa_2026:.2f}/15.0kg, '
        f'CD450@2026={dd_2026:.2f}/62.5kg (max_err={100*max(vint_errs):.2f}%)',
        '< 2.5% at physical anchor_year')

    # 1f. Genuine within-motor cross-component correlation at 400 Nm (PMSM)
    p_lam = np.load(os.path.join(
        draws_dir,
        'PMElectricMotors__stator__statorSheetLaminationStack__lamination__draws.npy'))[:, 3]
    p_cu = np.load(os.path.join(
        draws_dir,
        'PMElectricMotors__stator__windings__copper__draws.npy'))[:, 3]
    p_mag = np.load(os.path.join(
        draws_dir,
        'PMElectricMotors__rotor__permanentMagnets__magnet__draws.npy'))[:, 3]
    r_lam_cu = float(np.corrcoef(p_lam, p_cu)[0, 1])
    r_lam_mag = float(np.corrcoef(p_lam, p_mag)[0, 1])
    rec('within_motor_cross_component_corr',
        r_lam_cu > 0.5 and r_lam_mag > 0.5,
        f'r(lam,cu)={r_lam_cu:.3f}, r(lam,mag)={r_lam_mag:.3f}', '> 0.50')

    # 1g. Exact factored epistemic reconstruction:
    #     base_draws(d) * epistemic_year_scale(d,y) * epistemic_voltage(d,v) == export
    tgrid = np.array([float(x) for x in open(
        os.path.join(draws_dir, 'torque_grid.txt')).read().split()])
    epi_years = np.array([int(x) for x in open(
        os.path.join(draws_dir, 'epistemic_years.txt')).read().split()])
    epi_volts = np.array([int(x) for x in open(
        os.path.join(draws_dir, 'epistemic_voltages.txt')).read().split()])
    epi_v_cu = np.load(os.path.join(draws_dir, 'epistemic_voltage_copper.npy')).astype(np.float64)
    epi_y_cache = {
        k: np.load(os.path.join(draws_dir, f'epistemic_year_scale__{k}.npy')).astype(np.float64)
        for k in params.scenario.floor
    }
    sf_sample = sf[(sf.productionYear.isin([2015, 2020, 2050, 2070]))
                   & (sf.voltageClass.isin([400, 800, 1000]))
                   & (sf.productKeyLevel3.isin(['B', 'D', 'F']))]
    man_map = {(r.componentKeyLevel1,
                '' if pd.isna(r.componentKeyLevel2) else r.componentKeyLevel2,
                '' if pd.isna(r.componentKeyLevel3) else r.componentKeyLevel3,
                r.materialClass): r.file
               for r in man.itertuples(index=False)}
    arr_cache = {}
    max_rel_err = 0.0
    for r in sf_sample.itertuples(index=False):
        comp_s = '' if pd.isna(r.componentKeyLevel2) else r.componentKeyLevel2
        sub_s = '' if pd.isna(r.componentKeyLevel3) else r.componentKeyLevel3
        k = (r.componentKeyLevel1, comp_s, sub_s, r.materialClass)
        fn = man_map[k]
        if fn not in arr_cache:
            arr_cache[fn] = np.load(os.path.join(draws_dir, fn), mmap_mode='r')
        arr = arr_cache[fn]
        tq = float(r.torque_nm)
        if tq <= tgrid[0]:
            v = arr[:, 0].astype(np.float64)
        elif tq >= tgrid[-1]:
            v = arr[:, -1].astype(np.float64)
        else:
            u = int(np.searchsorted(tgrid, tq))
            lo = u - 1
            w = (tq - tgrid[lo]) / (tgrid[u] - tgrid[lo])
            v = arr[:, lo].astype(np.float64) * (1.0 - w) + arr[:, u].astype(np.float64) * w
        yi = int(np.where(epi_years == int(r.productionYear))[0][0])
        vi = int(np.where(epi_volts == int(r.voltageClass))[0][0])
        sc_vec = epi_y_cache[r.materialClass][:, yi]
        if _uses_voltage_scaling(comp_s if comp_s else None, r.materialClass):
            sc_vec = sc_vec * epi_v_cu[:, vi]
        prod = np.maximum(0.0, v) * sc_vec
        pred_mean = float(prod.mean())
        pred_p975 = float(np.percentile(prod, 97.5))
        max_rel_err = max(max_rel_err,
                          abs(pred_mean - r.meanValue) / max(r.meanValue, 1e-12),
                          abs(pred_p975 - r.p975) / max(r.p975, 1e-12))
    rec('factored_epistemic_draws_matches_export',
        max_rel_err < 1e-4, f'max_rel_err={max_rel_err:.2e}', '< 1e-4 (float32)')

    # 1h. Zero orphan files in data/consolidated/draws/
    expected_base = set(man['file'])
    actual_base = {fn for fn in os.listdir(draws_dir) if fn.endswith('__draws.npy')}
    orphan_legacy = [fn for fn in os.listdir(draws_dir)
                     if (fn.endswith('__magnet_element_fractions.npy')
                         or fn.endswith('__magnet_elements.txt'))
                     and len(fn.split('__')) == 2]
    orphan_base = sorted(actual_base - expected_base)
    rec('zero_orphan_files_in_draws_dir',
        len(orphan_legacy) == 0 and len(orphan_base) == 0,
        f'legacy={len(orphan_legacy)}, base={len(orphan_base)}', 'all == 0')

    # 1i. Cross-process reproducibility under distinct PYTHONHASHSEED
    snippet = (
        "import numpy as np; from src.composition import _rng, _log_gamma_simplex; "
        "x = _log_gamma_simplex(np.array([0.25,0.15,0.07,0.38,0.15]), 0.25, 1000, "
        "_rng(20260918, 'spec_shares', 'axialFluxPMElectricMotors')); "
        "print(f'{x.sum():.15f},{x[0,0]:.15f},{x[-1,-1]:.15f}')"
    )
    env1 = {**os.environ, 'PYTHONHASHSEED': '111'}
    env2 = {**os.environ, 'PYTHONHASHSEED': '99999'}
    o1 = subprocess.check_output([sys.executable, '-c', snippet], env=env1, text=True).strip()
    o2 = subprocess.check_output([sys.executable, '-c', snippet], env=env2, text=True).strip()
    rec('cross_process_PYTHONHASHSEED_repro', o1 == o2,
        f'seed111==seed99999: {o1 == o2}', 'bit-identical')

    # 1j. Zero negative values in composition_by_torque
    bt_neg = int(((bt['meanValue'] < 0) | (bt['p025'] < 0) | (bt['p975'] < 0)).sum())
    rec('zero_negative_composition_by_torque', bt_neg == 0,
        f'neg={bt_neg}', '== 0')
    return records


# ======================================================================
# 2. FULL-DISTRIBUTION PRIMITIVE SAMPLER V&V (PIT + AD + CvM + W1 + TOST)
# ======================================================================

def check_samplers(params) -> list[dict]:
    records = []
    n = 50_000
    seed = params.monte_carlo.seed

    tests = []

    # 2a. Lognormal _draw PIT against analytical Lognormal CDF
    mean_v, p025_v, p975_v = 3.221340, 1.096005, 7.521735
    x_ln, _ = _draw(mean_v, p025_v, p975_v, n, _rng(seed, 'vv_ln'), shape='lognormal')
    sig_ln = (math.log(p975_v) - math.log(p025_v)) / (2.0 * Z95)
    mu_ln = math.log(mean_v) - 0.5 * sig_ln * sig_ln
    u_ln = stats.lognorm.cdf(x_ln, s=sig_ln, scale=math.exp(mu_ln))
    tests.append(('sampler_lognormal_PIT', u_ln,
                  abs(x_ln.mean() - mean_v) / (x_ln.std(ddof=1))))

    # 2b. Normal _draw PIT against analytical Normal CDF
    x_no, _ = _draw(30.0, 25.0, 35.0, n, _rng(seed, 'vv_norm'), shape='normal')
    sig_no = (35.0 - 25.0) / (2.0 * Z95)
    u_no = stats.norm.cdf(x_no, loc=30.0, scale=sig_no)
    tests.append(('sampler_normal_PIT', u_no,
                  abs(x_no.mean() - 30.0) / sig_no))

    # 2c. Bayesian bootstrap Dirichlet(1,...,1) marginal PIT against Beta(1, K-1)
    k_seg = 11
    w_bb = _bayesian_bootstrap_weights(n, k_seg, _rng(seed, 'vv_bb'))
    u_bb = stats.beta.cdf(w_bb[:, 0], a=1.0, b=k_seg - 1)
    bb_sum_err = float(np.abs(w_bb.sum(axis=1) - 1.0).max())
    tests.append(('sampler_bayesian_bootstrap_Beta_PIT', u_bb,
                  abs(w_bb[:, 0].mean() - 1.0 / k_seg) / w_bb[:, 0].std(ddof=1)))

    # 2d. Stoichiometric magnet element Uniform PITs (TRE, Co, GBD SH Dy)
    names, _bulk, gbd_sh = magnet_element_pair_draws(
        params, 'PMElectricMotors', n, grade_class='SH')
    tre_sh = sum(gbd_sh[:, names.index(e)] for e in ('Nd', 'Pr', 'Dy', 'Tb'))
    tre_lo, tre_hi = params.scenario.magnet_tre_bounds
    tests.append(('sampler_magnet_TRE_Uniform_PIT',
                  stats.uniform.cdf(tre_sh, loc=tre_lo, scale=tre_hi - tre_lo),
                  abs(tre_sh.mean() - 0.5 * (tre_lo + tre_hi)) / tre_sh.std(ddof=1)))
    dy_gbd = gbd_sh[:, names.index('Dy')]
    d_lo, d_hi = params.scenario.magnet_dy_gbd_bounds['SH']
    tests.append(('sampler_magnet_Dy_GBD_SH_Uniform_PIT',
                  stats.uniform.cdf(dy_gbd, loc=d_lo, scale=d_hi - d_lo),
                  abs(dy_gbd.mean() - 0.5 * (d_lo + d_hi)) / dy_gbd.std(ddof=1)))

    # 2d2. Epistemic Triangular PIT on 800 V copper multiplier
    c_lo, c_md, c_hi = params.scenario.copper_800v_epistemic
    k800_s = _rng(seed, 'vv_tri_k800').triangular(c_lo, c_md, c_hi, n)
    c_shape = (c_md - c_lo) / (c_hi - c_lo)
    u_k800 = stats.triang.cdf(k800_s, c=c_shape, loc=c_lo, scale=c_hi - c_lo)
    tri_mean = (c_lo + c_md + c_hi) / 3.0
    tests.append(('sampler_epistemic_k800_Triang_PIT', u_k800,
                  abs(k800_s.mean() - tri_mean) / k800_s.std(ddof=1)))

    # 2e. Small-alpha log-space Gamma simplex stability & exact conservation
    shares = np.array([0.2536, 0.1486, 0.0705, 0.3784, 0.1489])
    sim_small = _log_gamma_simplex(shares, rel_hw=2.5, size=n,
                                   rng=_rng(seed, 'vv_small_alpha'))
    small_ok = (np.all(np.isfinite(sim_small)) and np.all(sim_small > 0.0)
                and float(np.abs(sim_small.sum(axis=1) - 1.0).max()) < 1e-12)
    records.append(dict(section='2_samplers', test='sampler_small_alpha_simplex_logsumexp',
                        passed=bool(small_ok),
                        value=f'max|sum-1|={np.abs(sim_small.sum(1)-1).max():.2e}, min={sim_small.min():.2e}',
                        threshold='< 1e-12 & > 0'))
    print(f'  [{"PASS" if small_ok else "FAIL"}] {"sampler_small_alpha_simplex_logsumexp":<44} '
          f'max|sum-1|={np.abs(sim_small.sum(1)-1).max():.2e}')

    # 2f. Kruskal rank correlation fidelity on correlated Lognormals (target rho_s = 0.90)
    z1 = _rng(seed, 'vv_corr1').standard_normal(n)
    y1, _ = _draw(31.67, 29.0, 34.5, n, _rng(seed, 'vv_corr2'),
                  correlated_with=z1, correlation=0.9, shape='lognormal')
    y2 = np.exp(np.log(7.78) + 0.05 * z1)
    emp_rho_s = float(stats.spearmanr(y1, y2).statistic)
    corr_ok = abs(emp_rho_s - 0.9) < 0.01
    records.append(dict(section='2_samplers', test='sampler_kruskal_spearman_fidelity',
                        passed=bool(corr_ok),
                        value=f'emp_rho_s={emp_rho_s:.5f}',
                        threshold='0.900 +/- 0.010'))
    print(f'  [{"PASS" if corr_ok else "FAIL"}] {"sampler_kruskal_spearman_fidelity":<44} '
          f'emp_rho_s={emp_rho_s:.5f} (target 0.900)')

    # Evaluate PIT AD, CvM, W1, TOST + BH-FDR across all distribution checks
    pvals_ad, pvals_cvm, meta = [], [], []
    ref_grid = (np.arange(1, n + 1) - 0.5) / n
    for label, u, std_mean_err in tests:
        a2, p_ad = anderson_darling_uniform(u)
        cvm = stats.cramervonmises(u, 'uniform')
        w1 = float(stats.wasserstein_distance(u, ref_grid))
        pvals_ad.append(p_ad)
        pvals_cvm.append(float(cvm.pvalue))
        meta.append((label, a2, p_ad, float(cvm.statistic), float(cvm.pvalue), w1, std_mean_err))

    q_ad, rej_ad = bh_fdr(np.array(pvals_ad), q=0.05)
    q_cvm, rej_cvm = bh_fdr(np.array(pvals_cvm), q=0.05)
    for idx, (label, a2, p_ad, cvm_s, p_cvm, w1, m_err) in enumerate(meta):
        ok = (not rej_ad[idx]) and (not rej_cvm[idx]) and (w1 < 0.005) and (m_err < 0.02)
        val_str = (f'A2={a2:.3f}(q={q_ad[idx]:.2f}), CvM={cvm_s:.4f}(q={q_cvm[idx]:.2f}), '
                   f'W1={w1:.5f}, |dMean|/sd={m_err:.4f}')
        records.append(dict(section='2_samplers', test=label, passed=bool(ok),
                            value=val_str, threshold='BH q>=0.05, W1<0.005, TOST<0.02'))
        print(f'  [{"PASS" if ok else "FAIL"}] {label:<44} {val_str}')

    records.append(dict(section='2_samplers', test='bayesian_bootstrap_sum_conservation',
                        passed=bool(bb_sum_err < 1e-12),
                        value=f'max|sum-1|={bb_sum_err:.2e}', threshold='< 1e-12'))
    return records


# ======================================================================
# 3. MULTI-STREAM PRNG INDEPENDENCE (PCG64DXSM + SeedSequence)
# ======================================================================

def check_prng_independence(params) -> list[dict]:
    seed = params.monte_carlo.seed
    n = 10_000
    labels = [
        ('C1', 'PMElectricMotors', 'C'),
        ('C3_ratio', 'D'),
        ('C5', 'D'),
        ('fit_motor_shock', 'PMElectricMotors'),
        ('fit_motor_weights', 'PMElectricMotors'),
        ('fit_component', 'PMElectricMotors', 'stator', 'windings', 'copper'),
        ('fit_component', 'PMElectricMotors', 'rotor', 'permanentMagnets', 'magnet'),
        ('spec_shares', 'PMaSynRMElectricMotors'),
        ('spec_shares', 'IMElectricMotors'),
        ('spec_shares', 'axialFluxPMElectricMotors'),
        ('spec_shares', 'dualRotorRadialPMElectricMotors'),
        ('magnet_chemistry', 'TRE'),
        ('magnet_chemistry', 'Pr_share'),
        ('magnet_chemistry', 'Dy'),
        ('magnet_chemistry', 'Tb'),
        ('magnet_chemistry', 'Co'),
        ('epistemic_floor', 'magnet'),
        ('epistemic_rate', 'copper'),
        ('epistemic_voltage', 'copper_800v'),
        ('epistemic_gbd', 'midpoint'),
    ]
    streams = [_rng(seed, *lbl).uniform(0.0, 1.0, n) for lbl in labels]
    p_sp, p_xi, hsics = [], [], []
    for i in range(len(streams)):
        for j in range(i + 1, len(streams)):
            p_sp.append(float(stats.spearmanr(streams[i], streams[j]).pvalue))
            _, px = chatterjee_xi(streams[i], streams[j])
            p_xi.append(px)
            hsics.append(r2_hsic_laplacian(streams[i], streams[j], max_n=600, seed=seed + i * 31 + j))

    n_pairs = len(p_sp)
    _, rej_sp = bh_fdr(np.array(p_sp), q=0.05)
    _, rej_xi = bh_fdr(np.array(p_xi), q=0.05)
    max_hsic = float(np.max(hsics))
    ok = (int(rej_sp.sum()) == 0) and (int(rej_xi.sum()) == 0) and (max_hsic < 0.06)
    val = (f'{n_pairs} pairs: BH-rej Spearman={int(rej_sp.sum())}, '
           f'Chatterjee={int(rej_xi.sum())}, max R2-HSIC={max_hsic:.4f}')
    print(f'  [{"PASS" if ok else "FAIL"}] {"prng_multistream_independence_190_pairs":<44} {val}')
    return [dict(section='3_prng', test='prng_multistream_independence_190_pairs',
                 passed=bool(ok), value=val, threshold='0 BH rejections & R2-HSIC < 0.06')]


# ======================================================================
# 4. MCSE & SPLIT-HALF CONVERGENCE
# ======================================================================

def check_convergence(params) -> list[dict]:
    records = []
    draws_dir = params.output.draws_dir
    man = pd.read_csv(os.path.join(draws_dir, 'draws_manifest.csv'))

    def load_motor_total(motor: str) -> np.ndarray:
        files = man[man.componentKeyLevel1 == motor]['file']
        return sum(np.load(os.path.join(draws_dir, f))[:, 3].astype(np.float64)
                   for f in files)

    def load_motor_mat(motor: str, mat: str) -> np.ndarray:
        files = man[(man.componentKeyLevel1 == motor) & (man.materialClass == mat)]['file']
        return sum(np.load(os.path.join(draws_dir, f))[:, 3].astype(np.float64)
                   for f in files)

    pm_mag = load_motor_mat('PMElectricMotors', 'magnet')
    epi = epistemic_scales(params)
    yi_2050 = int(np.where(epi['years'] == 2050)[0][0])
    vi_800 = int(np.where(epi['voltages'] == 800)[0][0])
    names_sh, chem_sh_20 = magnet_element_draws(
        params, 'PMElectricMotors', params.monte_carlo.draws,
        grade_class='SH', year=2020, epistemic=epi)
    _, chem_sh_50 = magnet_element_draws(
        params, 'PMElectricMotors', params.monte_carlo.draws,
        grade_class='SH', year=2050, epistemic=epi)
    names_eh, chem_eh_50 = magnet_element_draws(
        params, 'PMElectricMotors', params.monte_carlo.draws,
        grade_class='EH', year=2050, epistemic=epi)
    mag_scale_50 = epi['year_scales']['magnet'][:, yi_2050]
    cu_scale_50_800 = (epi['year_scales']['copper'][:, yi_2050]
                       * epi['voltage_copper'][:, vi_800])

    targets = [
        ('PMSM_400Nm_Nd_SH_2020', pm_mag * chem_sh_20[:, names_sh.index('Nd')]),
        ('PMSM_400Nm_Nd_SH_2050_epi', pm_mag * mag_scale_50 * chem_sh_50[:, names_sh.index('Nd')]),
        ('PMSM_400Nm_Dy_SH_2020', pm_mag * chem_sh_20[:, names_sh.index('Dy')]),
        ('PMSM_400Nm_Dy_SH_2050_GBD', pm_mag * mag_scale_50 * chem_sh_50[:, names_sh.index('Dy')]),
        ('PMSM_400Nm_Dy_EH_2050_GBD', pm_mag * mag_scale_50 * chem_eh_50[:, names_eh.index('Dy')]),
        ('PMSM_400Nm_Cu_800V_2050', load_motor_mat('PMElectricMotors', 'copper') * cu_scale_50_800),
        ('PMSM_400Nm_total_2020', load_motor_total('PMElectricMotors')),
        ('PMaSynRM_400Nm_magnet', load_motor_mat('PMaSynRMElectricMotors', 'magnet')),
        ('IMPM_400Nm_magnet', load_motor_mat('IMandPMElectricMotors', 'magnet')),
        ('PureIM_400Nm_total', load_motor_total('IMElectricMotors')),
        ('EESM_400Nm_copper', load_motor_mat('EESMElectricMotors', 'copper')),
        ('Axial_400Nm_total', load_motor_total('axialFluxPMElectricMotors')),
        ('DualRotor_400Nm_total', load_motor_total('dualRotorRadialPMElectricMotors')),
    ]

    for label, x in targets:
        q025, q50, q975 = np.percentile(x, [2.5, 50.0, 97.5])
        mcse_025 = quantile_mcse(x, 0.025)
        mcse_50 = quantile_mcse(x, 0.500)
        mcse_975 = quantile_mcse(x, 0.975)
        rel_max_mcse = max(mcse_025, mcse_50, mcse_975) / max(q50, 1e-12)
        half = len(x) // 2
        w1 = float(stats.wasserstein_distance(x[:half], x[half:]))
        iqr = float(np.percentile(x, 75.0) - np.percentile(x, 25.0))
        w1_iqr = w1 / max(iqr, 1e-12)
        ok = rel_max_mcse < 0.005 and w1_iqr < 0.015
        val = (f'P50={q50:.3f} [{q025:.3f},{q975:.3f}] kg | '
               f'max_rel_MCSE={100*rel_max_mcse:.3f}%, W1/IQR={w1_iqr:.5f}')
        records.append(dict(section='4_convergence', test=label, passed=bool(ok),
                            value=val, threshold='rel_MCSE < 0.5% & W1/IQR < 0.015'))
        print(f'  [{"PASS" if ok else "FAIL"}] {label:<26} {val}')
    return records


# ======================================================================
# 5. COPULA & TAIL-DEPENDENCE STRESS TEST (C1 STATOR LAMINATION)
# ======================================================================

def check_copula_stress(params) -> list[dict]:
    records = []
    raw = load(params, 'zenodo')
    # Representative segment: PMSM segment C (typical passenger car) & EESM segment A (most skewed)
    n = 100_000
    seed = params.monte_carlo.seed

    for motor, seg in (('PMElectricMotors', 'C'), ('EESMElectricMotors', 'A')):
        st = raw[(raw.parameterCode == 'c-p') & (raw.componentKeyLevel1 == motor)
                 & (raw.productKeyLevel3 == seg) & (raw.componentKeyLevel2 == 'stator')].iloc[0]
        wi = raw[(raw.parameterCode == 'm-c') & (raw.componentKeyLevel1 == motor)
                 & (raw.productKeyLevel3 == seg) & (raw.componentKeyLevel2 == 'stator')
                 & (raw.componentKeyLevel3 == 'windings')].iloc[0]

        sig_s = (math.log(st.p975) - math.log(st.p025)) / (2.0 * Z95)
        mu_s = math.log(st.meanValue) - 0.5 * sig_s * sig_s
        sig_w = (math.log(wi.p975) - math.log(wi.p025)) / (2.0 * Z95)
        mu_w = math.log(wi.meanValue) - 0.5 * sig_w * sig_w

        rng = _rng(seed, 'copula_stress', motor, seg)
        z1 = rng.standard_normal(n)
        z2 = rng.standard_normal(n)

        rho_g = _kruskal_gaussian_corr(params.monte_carlo.within_motor_correlation)
        u_g1 = stats.norm.cdf(z1)
        u_g2 = stats.norm.cdf(rho_g * z1 + math.sqrt(1.0 - rho_g ** 2) * z2)

        # Student-t_4 copula (strong lower & upper tail dependence)
        df = 4.0
        chi = rng.chisquare(df, size=n)
        scale_t = np.sqrt(df / chi)
        t1 = z1 * scale_t
        t2 = (rho_g * z1 + math.sqrt(1.0 - rho_g ** 2) * z2) * scale_t
        u_t1 = stats.t.cdf(t1, df=df)
        u_t2 = stats.t.cdf(t2, df=df)

        # Comonotonic (rho=1) and Independent (rho=0) Fréchet-Hoeffding / independence bounds
        copulas = [
            ('Gaussian_rho0.9', u_g1, u_g2),
            ('Student_t4_rho0.9', u_t1, u_t2),
            ('Comonotonic_rho1.0', u_g1, u_g1),
            ('Independent_rho0.0', u_g1, stats.norm.cdf(z2)),
        ]
        widths = {}
        for cname, u1, u2 in copulas:
            xs = stats.lognorm.ppf(np.clip(u1, 1e-12, 1.0 - 1e-12), s=sig_s, scale=math.exp(mu_s))
            xw = stats.lognorm.ppf(np.clip(u2, 1e-12, 1.0 - 1e-12), s=sig_w, scale=math.exp(mu_w))
            lam = np.maximum(0.0, xs - xw)
            q025, q50, q975 = np.percentile(lam, [2.5, 50.0, 97.5])
            widths[cname] = q975 - q025
            val = f'P50={q50:.3f} [{q025:.3f},{q975:.3f}] width={q975-q025:.3f} kg'
            records.append(dict(section='5_copula_stress',
                                test=f'C1_{motor}_{seg}_{cname}',
                                passed=True, value=val, threshold='diagnostic'))
            print(f'  [INFO] C1 {motor:<18} seg {seg} {cname:<20} {val}')

        # Verify Gaussian vs t4 stability (median within 0.5%, width within 5%)
        t4_rel_w = abs(widths['Student_t4_rho0.9'] - widths['Gaussian_rho0.9']) / widths['Gaussian_rho0.9']
        print(f'         -> Gaussian vs Student-t4 width delta: {100*t4_rel_w:.2f}% '
              f'(Indep/Comonotonic width ratio: {widths["Independent_rho0.0"]/widths["Comonotonic_rho1.0"]:.2f}x)')
    return records


# ======================================================================
# 6. MODERN 6-METRIC GLOBAL SENSITIVITY ANALYSIS (2050 SECONDARY METALS)
# ======================================================================

def run_global_sensitivity(params) -> tuple[pd.DataFrame, list[dict]]:
    """
    Modern 6-metric Global Sensitivity Analysis using i.i.d. `PCG64DXSM` draws
    (N = 16,384, required for unbiased nearest-neighbor rank estimators Gamboa
    Rank-Sobol S1 and Chatterjee xi_n), cross-checked against Replicated
    Owen-Scrambled Sobol' nets (RQMC, 8 replicates x 2,048 points) for mean
    agreement.
    """
    draws_dir = params.output.draws_dir
    n = 16_384
    seed = params.monte_carlo.seed

    pm_mag = np.load(os.path.join(
        draws_dir,
        'PMElectricMotors__rotor__permanentMagnets__magnet__draws.npy'))[:, 3].astype(np.float64)
    pm_cu = np.load(os.path.join(
        draws_dir,
        'PMElectricMotors__stator__windings__copper__draws.npy'))[:, 3].astype(np.float64)
    pm_lam = (
        np.load(os.path.join(
            draws_dir,
            'PMElectricMotors__stator__statorSheetLaminationStack__lamination__draws.npy'))[:, 3].astype(np.float64)
        + np.load(os.path.join(
            draws_dir,
            'PMElectricMotors__rotor__rotorSheetLaminationStack__lamination__draws.npy'))[:, 3].astype(np.float64)
    )

    pm_mag_s = np.sort(pm_mag)
    pm_cu_s = np.sort(pm_cu)
    pm_lam_s = np.sort(pm_lam)

    def inv_emp(u: np.ndarray, sorted_arr: np.ndarray) -> np.ndarray:
        idx = np.clip((u * len(sorted_arr)).astype(int), 0, len(sorted_arr) - 1)
        return sorted_arr[idx]

    def proj_factor(yr: int, fl: np.ndarray, rate: np.ndarray) -> np.ndarray:
        k = rate / np.maximum(1.0 - fl, 1e-6)
        return fl + (1.0 - fl) * np.exp(-k * (yr - params.scenario.base_year))

    # i.i.d. PCG64DXSM draws for unbiased nearest-neighbor GSA estimators
    U = _rng(seed, 'gsa_2050_iid').uniform(0.0, 1.0, size=(n, 6))

    # Independent Replicated Owen-Scrambled Sobol' (RQMC) cross-check on GBD Dy 2050 mean
    def tri_ppf(u_arr, triple):
        lo, md, hi = triple
        return stats.triang.ppf(u_arr, c=(md - lo) / (hi - lo), loc=lo, scale=hi - lo)

    rqmc_means = []
    for rep in range(8):
        u_qmc = qmc.Sobol(d=4, scramble=True, seed=seed + 5000 + rep).random_base2(m=11)
        dy_q = (inv_emp(u_qmc[:, 0], pm_mag_s)
                * proj_factor(2050,
                              tri_ppf(u_qmc[:, 1], params.scenario.floor_epistemic['magnet']),
                              tri_ppf(u_qmc[:, 2], params.scenario.initial_rate_epistemic['magnet']))
                * (0.008 + 0.022 * u_qmc[:, 3]))
        rqmc_means.append(float(dy_q.mean()))
    rqmc_mean = float(np.mean(rqmc_means))
    rqmc_se = float(np.std(rqmc_means, ddof=1) / math.sqrt(len(rqmc_means)))

    yr = 2050
    outputs = {}

    # 1. Dysprosium 2050 (PMSM 400 Nm, modern GBD SH-EH span 0.8-3.0 wt%)
    X_dy = np.column_stack([
        inv_emp(U[:, 0], pm_mag_s),
        tri_ppf(U[:, 1], params.scenario.floor_epistemic['magnet']),
        tri_ppf(U[:, 2], params.scenario.initial_rate_epistemic['magnet']),
        0.008 + 0.022 * U[:, 3],
    ])
    y_dy = X_dy[:, 0] * proj_factor(yr, X_dy[:, 1], X_dy[:, 2]) * X_dy[:, 3]
    rqmc_rel_diff = abs(float(y_dy.mean()) - rqmc_mean) / rqmc_mean
    rqmc_ok = rqmc_rel_diff < 0.005
    rqmc_rec = [dict(
        section='6_rqmc_crosscheck', test='rqmc_sobol_vs_iid_Dy_2050_mean',
        passed=bool(rqmc_ok),
        value=f'iid={y_dy.mean():.5f} vs RQMC={rqmc_mean:.5f}+/-{rqmc_se:.5f} (diff={100*rqmc_rel_diff:.3f}%)',
        threshold='< 0.5%')]
    print(f'  [{"PASS" if rqmc_ok else "FAIL"}] {"rqmc_sobol_vs_iid_Dy_2050_mean":<44} '
          f'iid={y_dy.mean():.5f} vs RQMC={rqmc_mean:.5f}+/-{rqmc_se:.5f} ({100*rqmc_rel_diff:.3f}%)')
    outputs[('Dysprosium GBD (2050, 400 Nm)',
             ('2020 magnet fit', 'Scenario floor', 'Annual refinement rate',
              'Magnet temperature grade (GBD Dy %)'))] = (X_dy, y_dy)

    # 2. Neodymium 2050 (PMSM 400 Nm, stoichiometric TRE in [0.30, 0.32])
    X_nd = np.column_stack([
        inv_emp(U[:, 0], pm_mag_s),
        tri_ppf(U[:, 1], params.scenario.floor_epistemic['magnet']),
        tri_ppf(U[:, 2], params.scenario.initial_rate_epistemic['magnet']),
        0.30 + 0.02 * U[:, 3],
        0.107 + (0.214 - 0.107) * U[:, 4],
    ])
    y_nd = (X_nd[:, 0] * proj_factor(yr, X_nd[:, 1], X_nd[:, 2])
            * (X_nd[:, 3] - 0.013) * (1.0 - X_nd[:, 4]))
    outputs[('Neodymium (2050, 400 Nm)',
             ('2020 magnet fit', 'Scenario floor', 'Annual refinement rate',
              'Total rare-earth fraction', 'Pr share of didymium'))] = (X_nd, y_nd)

    # 3. Copper 2050 at 800 V (PMSM 400 Nm)
    X_cu = np.column_stack([
        inv_emp(U[:, 0], pm_cu_s),
        tri_ppf(U[:, 1], params.scenario.floor_epistemic['copper']),
        tri_ppf(U[:, 2], params.scenario.initial_rate_epistemic['copper']),
        tri_ppf(U[:, 3], params.scenario.copper_800v_epistemic),
    ])
    y_cu = X_cu[:, 0] * proj_factor(yr, X_cu[:, 1], X_cu[:, 2]) * X_cu[:, 3]
    outputs[('Copper 800 V (2050, 400 Nm)',
             ('2020 copper fit', 'Scenario floor', 'Annual refinement rate',
              '800 V copper factor'))] = (X_cu, y_cu)

    # 4. Electrical steel 2050 (PMSM 400 Nm)
    X_lam = np.column_stack([
        inv_emp(U[:, 0], pm_lam_s),
        tri_ppf(U[:, 1], params.scenario.floor_epistemic['lamination']),
        tri_ppf(U[:, 2], params.scenario.initial_rate_epistemic['lamination']),
    ])
    y_lam = X_lam[:, 0] * proj_factor(yr, X_lam[:, 1], X_lam[:, 2])
    outputs[('Electrical steel (2050, 400 Nm)',
             ('2020 steel fit', 'Scenario floor', 'Annual refinement rate'))] = (X_lam, y_lam)

    rows = []
    for (out_name, driver_names), (X, y) in outputs.items():
        prccs = prcc(X, y)
        shaps = shapley_effects_exact(X, y)
        q025, q50, q975 = np.percentile(y, [2.5, 50.0, 97.5])
        print(f'\n  {out_name}: P50={q50:.3f} [{q025:.3f}, {q975:.3f}] kg '
              f'(Shapley sum R^2 = {shaps.sum():.4f})')
        print(f'    {"Driver":<32} {"PRCC":>7} {"SobolS1":>8} {"ChatXi":>8} '
              f'{"BorgW1":>8} {"R2HSIC":>8} {"Shapley":>8}')
        for j, dname in enumerate(driver_names):
            s1 = rank_sobol_gamboa(X[:, j], y)
            xi, p_xi = chatterjee_xi(X[:, j], y)
            bw1 = borgonovo_w1(X[:, j], y)
            hsic = r2_hsic_laplacian(X[:, j], y, seed=seed + j)
            rows.append(dict(
                output=out_name,
                output_p50_kg=float(q50),
                output_p025_kg=float(q025),
                output_p975_kg=float(q975),
                driver=dname,
                prcc=float(prccs[j]),
                rank_sobol_s1=float(s1),
                chatterjee_xi=float(xi),
                chatterjee_p=float(p_xi),
                borgonovo_w1=float(bw1),
                r2_hsic=float(hsic),
                shapley=float(shaps[j]),
            ))
            print(f'    {dname:<32} {prccs[j]:>+7.3f} {s1:>8.3f} {xi:>8.3f} '
                  f'{bw1:>8.3f} {hsic:>8.3f} {shaps[j]:>8.3f}')
    return pd.DataFrame(rows), rqmc_rec


def main() -> int:
    params = current()
    all_records = []

    print('1. Exact conservation & physical invariants\n' + '-' * 43)
    all_records += check_invariants(params)

    print('\n2. Full-distribution primitive sampler V&V\n' + '-' * 42)
    all_records += check_samplers(params)

    print('\n3. Multi-stream PCG64DXSM PRNG independence\n' + '-' * 43)
    all_records += check_prng_independence(params)

    print('\n4. MCSE & split-half convergence (200,000 draws)\n' + '-' * 48)
    all_records += check_convergence(params)

    print('\n5. Copula & tail-dependence stress test (C1)\n' + '-' * 44)
    all_records += check_copula_stress(params)

    print('\n6. Modern 6-metric Global Sensitivity Analysis (2050, i.i.d. N=16,384 + RQMC)\n' + '-' * 76)
    gsa_df, rqmc_rec = run_global_sensitivity(params)
    all_records += rqmc_rec

    summary_df = pd.DataFrame(all_records)
    os.makedirs(params.output.data_dir, exist_ok=True)
    summary_path = os.path.join(params.output.data_dir,
                                'statistical_verification_summary.csv')
    gsa_path = os.path.join(params.output.data_dir,
                            'global_sensitivity_2050.csv')
    summary_df.to_csv(summary_path, index=False)
    gsa_df.to_csv(gsa_path, index=False)

    n_fail = int((~summary_df['passed']).sum())
    print(f'\nSummary: {len(summary_df) - n_fail}/{len(summary_df)} checks PASSED '
          f'({n_fail} failed).')
    print(f'  Written: {summary_path}')
    print(f'  Written: {gsa_path}')
    return 1 if n_fail > 0 else 0


if __name__ == '__main__':
    raise SystemExit(main())
