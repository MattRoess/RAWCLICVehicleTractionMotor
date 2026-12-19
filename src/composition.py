"""
src/composition.py
==================

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE` at the root of the repository.

Everything between the source workbooks and the composition dataset: the
benchmark, the audit, the corrections and the draws, in one file.

    read  ->  audit  ->  verify  ->  correct  ->  audit again

ONE FILE ON PURPOSE. These four things are not independent -- a correction
exists because an audit found something, the audit checks whether the
correction worked, the correction needs the benchmark to justify itself, and
its uncertainty needs the draws. Split across four modules they had to import
each other in a ring, and the order in which they run was implied rather than
written. Here it is written.

WHAT IS IN IT, IN ORDER
  1  DREXLER      the published benchmark, transcribed and cited
  2  DRAWS        the only place uncertainty is ever combined
  3  READING      the source registry's loaders, with the role gate
  4  AUDIT        every check, each written after finding what it checks for
  5  CORRECTIONS  each one declared with the evidence that establishes it

The parameters are NOT here. They are in `src/params_schema.py`, which is the
one file to open to change how this runs.
"""
from __future__ import annotations

import hashlib
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from scipy.special import logsumexp

from src.params_schema import Params

# ============================================================ 1 DREXLER
# ======================================================================

CITATION = ('Drexler et al., e+i Elektrotech. Inftech. 142, 312-345 (2025), '
            'doi:10.1007/s00502-025-01331-3')

# The sample. Stated in the abstract.
VEHICLES = 31
MOTORS = 48
FIRST_MODEL_YEAR = 2018
LAST_MODEL_YEAR = 2023

# The two periods the authors compare throughout. Every trend below is the
# change between them, and they are the only time resolution the paper has.
EARLY = (2018, 2021)
LATE = (2022, 2023)

# ---------------------------------------------------------------- components
# component, what, n, mean, sd, min, max, and where in the paper it is.
# `sd` is None where the paper's figure caption is ambiguous in the extracted
# text: the stator lamination caption reads "33.07 kg" against an average of
# 16.62 kg with a maximum of 35.52 kg, which cannot be a standard deviation of
# that sample. NOT GUESSED -- left out until the figure is read by eye.
COMPONENTS = [
    dict(component='stator', part='statorSheetLaminationStack',
         n=46, mean=16.62, sd=None, min=7.20, max=35.52,
         min_vehicle='MG 4 Mulan Luxury',
         max_vehicle='Audi e-tron 55 Quattro Edition One, rear motor',
         where='Fig. 11c'),
    dict(component='rotor', part='rotorSheetLaminationStack',
         n=46, mean=11.06, sd=3.45, min=4.70, max=18.72,
         min_vehicle='MG 4 Mulan',
         max_vehicle='Mercedes EQC 400 4MATIC 1886 Edition, rear motor',
         where='Fig. 21d'),
    # Copper, split by winding technology -- which is the mechanism, not a
    # category: a flat-wire (hairpin) stator fills its slots better, so it
    # needs less copper for the same machine.
    dict(component='stator', part='windings.flatWire',
         n=None, mean=4.39, sd=None, min=2.04, max=7.02,
         min_vehicle='Toyota bZ4X', max_vehicle='VW ID.3 1st Max',
         where='Fig. 15d; insulation assumed 2% of winding weight'),
    dict(component='stator', part='windings.roundWire',
         n=22, mean=6.23, sd=1.76, min=3.63, max=9.54,
         min_vehicle='Volvo EX30 Twin Motor',
         max_vehicle='Renault Zoe R135 Edition One (9.25 kg at 5% insulation)',
         where='Fig. 16e; running text gives 6.05 kg and "42% more than flat '
               'wire" -- 4.39 x 1.42 = 6.23, so the figure value is used'),
]

# Rotor lamination by topology.
ROTOR_BY_TOPOLOGY = {'IM': 13.75, 'EESM': 11.34, 'PMSM': 10.11}   # Fig. 21d text

# ------------------------------------------------------------------- trends
# THE MEASURED MATERIAL REDUCTION. This is the evidence §4.1 of
# METHODOLOGY.md asked for and did not have: same function, less material,
# observed rather than assumed.
TRENDS = [
    dict(part='statorSheetLaminationStack', early=18.77, late=14.81,
         where='Sect. on stator active length and yoke thickness',
         mechanism='reduced active length and outer diameter'),
    dict(part='windings.roundWire', early=7.82, late=5.15,
         where='Sect. on round wire stators',
         mechanism='copper price and material efficiency effort'),
    dict(part='windings.all', early=5.90, late=4.51,
         where='Sect. on round wire stators, closing paragraph',
         mechanism='reduction regardless of topology and conductor'),
]


def components() -> pd.DataFrame:
    """The per-component statistics, one row each."""
    frame = pd.DataFrame(COMPONENTS)
    frame['source'] = 'drexler2025'
    frame['citation'] = CITATION
    return frame


def trends() -> pd.DataFrame:
    """
    The early-to-late change, with the annual rate it implies.

    THE RATE IS DERIVED HERE AND SAYS SO. The paper gives two period averages,
    not a rate. Taking the midpoints of 2018-2021 and 2022-2023 puts them three
    years apart, and the compound rate follows from that. A different reading
    of the midpoints gives a different rate, which is exactly why the two
    published numbers are kept beside it.
    """
    frame = pd.DataFrame(TRENDS)
    early_mid = sum(EARLY) / 2          # 2019.5
    late_mid = sum(LATE) / 2            # 2022.5
    span = late_mid - early_mid         # 3.0 years
    frame['change'] = frame.late / frame.early - 1
    frame['annual_rate'] = (frame.late / frame.early) ** (1 / span) - 1
    frame['span_years'] = span
    frame['derived'] = 'annual_rate computed here from the two period averages'
    frame['source'] = 'drexler2025'
    return frame

# ============================================================== 1a FLEET
# ======================================================================
def fleet(path: str) -> pd.DataFrame:
    """
    The EV Database snapshot, parsed into numbers.

    Everything in that file is a string with its unit attached -- '420 Nm',
    '208 kW (283 PS)', '1847 kg' -- so the parsing is part of reading it.

    ⚠️ TORQUE AND POWER ARE VEHICLE TOTALS. `performance_total_torque` is
    what the car delivers, summed over its motors, so a dual-motor car's
    figure is not one machine's figure. `motors` is taken from the drive
    layout (AWD = 2, Front or Rear = 1) and the per-motor columns divide by
    it. That assumes the two motors are equal, which they often are not --
    it is an approximation, and it is the best the file supports.

    `year` is the earliest availability date across all countries, which is
    market entry and not the model year.
    """
    import json
    import re

    frame = pd.read_csv(path)

    def number(column):
        return pd.to_numeric(
            frame[column].astype(str).str.extract(r'([\d.]+)')[0], errors='coerce')

    out = pd.DataFrame({
        'car_id': frame.car_id,
        'name': frame.name,
        'power_kw': number('performance_total_power'),
        'torque_nm': number('performance_total_torque'),
        'battery_voltage': number('battery_nominal_voltage'),
        'vehicle_mass_kg': number('dimensions_weight_unladen'),
        'segment': frame.miscellaneous_segment.str.split(' - ').str[0].str.strip(),
        'drive': frame.performance_drive,
    })
    # ⚠️ AWD = 2 IS AN ASSUMPTION AND IT BREAKS ABOVE ABOUT 1200 Nm.
    # Matthias 2026-09-18: more than 1200 Nm is several motors, not one AWD.
    # The file only records a drive layout, never a motor count, so the
    # assumption cannot be read out of it -- but it can be tested through the
    # power it implies per machine:
    #
    #     up to  600 Nm   median 150 kW per assumed motor
    #      600- 900 Nm    median 174 kW
    #      900-1200 Nm    median 242 kW
    #     1200-1500 Nm    median 348 kW, up to 425
    #     above 1500 Nm   up to 460 kW
    #
    # 430 kW out of one traction machine is not a machine anybody builds, so
    # the Lucid Air Sapphire at 920 kW is three motors and not two, and the
    # Lightyear 0 at 1720 Nm and 130 kW is four in-wheel motors reporting
    # WHEEL torque. Below 1200 Nm only 2% of models exceed 300 kW per assumed
    # motor and the assumption holds.
    #
    # This is the real reason run.torque_grid stops at 1200 Nm: not that the
    # vehicles above it are rare, but that up there the per-motor arithmetic
    # this project rests on is simply wrong.
    out['motors'] = frame.performance_drive.map(
        {'Front': 1, 'Rear': 1, 'AWD': 2})
    out['motor_count_doubtful'] = (out.power_kw / out.motors) > 300

    def first_year(value):
        try:
            years = [int(y) for entry in json.loads(value)
                     for y in re.findall(r'(20\d\d)', str(entry.get('value', '')))]
            return min(years) if years else np.nan
        except Exception:                                   # noqa: BLE001
            return np.nan

    out['year'] = frame.availability_json.map(first_year)
    out['torque_per_motor'] = out.torque_nm / out.motors
    out['power_per_motor'] = out.power_kw / out.motors
    out['sourceName'] = 'evdatabase'
    out['sourceTier'] = 'tier2'
    return out


# ====================================================== 1b MACHINE SPECS
# ======================================================================
# Manufacturer data sheets: whole-machine mass against torque, for machines
# the consolidated dataset does not contain.
#
# ⚠️ THESE ARE NOT BILLS OF MATERIAL. A data sheet gives what the machine
# weighs, not what it is made of. They cannot fill a composition row. What
# they CAN do is bound the sum: no bill of material for this machine may add
# up to more than its published dry mass, and a topology whose whole machine
# weighs less than another's active parts is saying something no regression
# through radial motors can say.
MACHINES = [
    # --- magnet-reduced PMa-SynRM & pure induction (physical teardowns) ---
    dict(name='BMW i3 PM-SynRM', topology='pmaSynRM', maker='BMW (ORNL teardown)',
         mass_kg=42.0, mass_basis='bare motor with housing, dry, no gearbox',
         scope='motor', scope_certain=True,
         torque_shaft=250.0, torque_continuous=125.0,
         power_peak_kw=125.0, speed_max_rpm=11400,
         gearbox_kg=None, gearbox='separate central reduction (~9.7:1)',
         cooling='water-glycol housing', voltage='400 V',
         source='ORNL / US DOE 2016 BMW i3 motor teardown',
         url='energy.gov'),
    dict(name='Drexler IM composite', topology='inductionAlCage',
         maker='Drexler et al. (2025) 8-IM teardown composite',
         mass_kg=71.5, mass_basis='bare motor with housing, dry, no gearbox',
         scope='motor', scope_certain=True,
         torque_shaft=400.0, torque_continuous=None,
         power_peak_kw=160.0, speed_max_rpm=16000,
         gearbox_kg=None, gearbox='separate central reduction',
         cooling='liquid', voltage='400 V',
         source='Drexler et al., e+i 142, 312-345 (2025), 8 measured IMs',
         url='doi.org/10.1007/s00502-025-01331-3'),

    # --- axial flux, shaft machines --------------------------------------
    dict(name='YASA YM360-400', topology='axialFluxPM',
         maker='YASA (Mercedes-Benz)',
         mass_kg=15.0, mass_basis='series bare motor, dry, no gearbox',
         scope='motor', scope_certain=True,
         torque_shaft=360.0, torque_continuous=200.0,
         power_peak_kw=125.0, speed_max_rpm=8000,
         gearbox_kg=None, gearbox='external central reduction (AMG.EA / Xtrac)',
         cooling='oil, stator', voltage='400-800 V',
         source='YASA YM360-400 Series Product Specification (2026)',
         url='yasa.com'),
    dict(name='YASA P400 R', topology='axialFluxPM', maker='YASA (Mercedes-Benz)',
         mass_kg=24.0, mass_basis='cartridge, dry, no housing, no gearbox',
         scope='active', scope_certain=True,
         torque_shaft=370.0, torque_continuous=200.0,
         power_peak_kw=160.0, speed_max_rpm=8000,
         gearbox_kg=None, gearbox='none in the data sheet',
         cooling='oil, stator', voltage='800 V',
         source='YASA P400 R Product Sheet, Rev 13, June 2019, ID 22735',
         url='yasa.com'),
    dict(name='YASA P400 C', topology='axialFluxPM', maker='YASA (Mercedes-Benz)',
         mass_kg=28.2, mass_basis='with housing, dry, no gearbox',
         scope='motor', scope_certain=True,
         torque_shaft=370.0, torque_continuous=200.0,
         power_peak_kw=160.0, speed_max_rpm=8000,
         gearbox_kg=None, gearbox='none in the data sheet',
         cooling='oil, stator', voltage='800 V',
         source='YASA P400 R Product Sheet, Rev 13, June 2019, ID 22735',
         url='yasa.com'),
    dict(name='Equipmake APM-200', topology='axialFluxPM', maker='Equipmake',
         mass_kg=42.0, mass_basis='motor only, gearbox and inverter separate',
         scope='motor', scope_certain=True,
         torque_shaft=450.0, torque_continuous=None,
         power_peak_kw=220.0, speed_max_rpm=10000,
         gearbox_kg=9.0, gearbox='integrated 5.5:1 epicyclic, 2475 Nm at the '
                                 'driveshaft',
         cooling='liquid, rotor, 60 C water/glycol', voltage='750 V DC',
         source='Equipmake APM-200 product page', url='equipmake.com'),

    # --- dual-rotor radial central geared drive ---------------------------
    dict(name='DeepDrive CD 450', topology='dualRotorRadialPM',
         maker='DeepDrive', mass_kg=62.5,
         mass_basis='central geared drive unit, dry, ex-inverter (<68 kg w/ inv)',
         scope='drive_unit_ex_inverter', scope_certain=True,
         torque_shaft=430.0, torque_continuous=None,
         power_peak_kw=240.0, speed_max_rpm=None,
         gearbox_kg=None, gearbox='integrated planetary reduction (6-10:1)',
         cooling='oil + water', voltage='450-850 V',
         source='DeepDrive CD 450 / CSD 450 central drive datasheet (2025-2026)',
         url='deepdrive.tech'),

    # --- high torque, low speed: little or no reduction -------------------
    # ⚠️ THESE ARE ON THE SAME AXIS AND DESIGNED FOR A DIFFERENT DUTY. Shaft
    # torque is shaft torque for all of them, so they belong on one axis --
    # Matthias 2026-09-18, and he is right that excluding one while keeping
    # another was inconsistent. But a machine making 1500 Nm at about 950 rpm
    # is not a machine making 370 Nm at 8000 rpm with a gearbox behind it: it
    # trades iron for the gearbox it does not need. Compare the SYSTEM, motor
    # plus reduction, or compare nothing.
    dict(name='DeepDrive RM 1500', topology='dualRotorRadialPM',
         maker='DeepDrive', mass_kg=32.0, mass_basis='motor',
         scope='motor', scope_certain=False,
         torque_shaft=1500.0, torque_continuous=None,
         power_peak_kw=150.0, speed_max_rpm=None,
         gearbox_kg=None, gearbox='little or none, high torque low speed',
         cooling=None, voltage=None,
         source='DeepDrive RM series, compact class',
         url='deepdrive.tech'),
    dict(name='DeepDrive RM 1800', topology='dualRotorRadialPM',
         maker='DeepDrive', mass_kg=35.0, mass_basis='motor',
         scope='motor', scope_certain=False,
         torque_shaft=1800.0, torque_continuous=None,
         power_peak_kw=180.0, speed_max_rpm=None,
         gearbox_kg=None, gearbox='little or none, high torque low speed',
         cooling=None, voltage=None,
         source='DeepDrive RM series, medium and large cars',
         url='deepdrive.tech'),
    dict(name='DeepDrive RM 2400', topology='dualRotorRadialPM',
         maker='DeepDrive', mass_kg=37.0, mass_basis='motor',
         scope='motor', scope_certain=False,
         torque_shaft=2400.0, torque_continuous=None,
         power_peak_kw=250.0, speed_max_rpm=None,
         gearbox_kg=None, gearbox='little or none; also offered in-wheel',
         cooling=None, voltage=None,
         source='DeepDrive RM series', url='deepdrive.tech'),
    dict(name='Donut Lab 21" hypercar', topology='axialFluxPM in-wheel',
         maker='Donut Lab', mass_kg=40.0, mass_basis='whole in-wheel motor',
         scope='motor', scope_certain=False,
         torque_shaft=4300.0, torque_continuous=None,
         power_peak_kw=630.0, speed_max_rpm=None,
         gearbox_kg=0.0, gearbox='none, direct drive in the wheel',
         cooling=None, voltage=None,
         source='Donut Lab motor family, CES 2025', url='donutlab.com/motor/'),
]

# ⚠️ THE SCOPES ARE NOT THE SAME, AND SOME ARE NOT KNOWN.
# Matthias 2026-09-18: APM-200 and YASA might not include the same components.
# He is right, and the difference is large enough to change the comparison.
#
#   YASA P400 R   24.0 kg  CARTRIDGE, explicitly without a housing
#   YASA P400 C   28.2 kg  with housing -- the same machine, +4.2 kg (+18%)
#   APM-200       42.0 kg  "motor", with gearbox (9 kg) and inverter (12 kg)
#                          listed separately, so the housing is inside it
#   DeepDrive     32-37 kg "motor", scope NOT STATED
#   Donut Lab     40.0 kg  "in-wheel motor", scope NOT STATED, and an in-wheel
#                          machine's boundary against hub, bearing and brake
#                          is exactly where the kilograms hide
#
# `scope` says what is in the number and `scope_certain` says whether the
# source said so. ONLY 'motor' WITH scope_certain COMPARES LIKE FOR LIKE --
# which today is YASA P400 C against Equipmake APM-200, 28.2 kg at 370 Nm
# against 42.0 kg at 450 Nm. Everything else is drawn, and marked.
#
# ⚠️ AND NONE OF THEM IS THE RADIAL SCOPE EITHER. The consolidated stack this
# is compared against is stator, rotor, windings, magnets, shaft and housing,
# summed over every motor in the vehicle -- so a single-machine data sheet
# belongs beside a single-machine share of it, not beside the vehicle total.

# ⚠️ DEEPDRIVE ALSO STATES A MATERIAL CLAIM, and it is the only one of these
# sources that does: the dual rotor uses **80% less iron and 50% less magnet
# material**, and it can be built without rare earths. Stated as a comparison
# with no baseline named, so it cannot be turned into kilograms -- but it is
# the direction METHODOLOGY.md 4.2 argues for, from a manufacturer.
DEEPDRIVE_MATERIAL_CLAIM = {
    'iron_reduction': 0.80,
    'magnet_reduction': 0.50,
    'baseline': 'not stated by the source',
    'rare_earth_free_possible': True,
}

# ⚠️ WHAT IS NOT HERE, AND THE PATTERN IN WHY.
#
#   YASA 750R       790 Nm peak, 200 kW, 98 mm axial -- MASS on request only
#   Equipmake       a widely repeated 31.4 kg for the APM-200, derived by
#                   somebody from "7 kW/kg". THE PRODUCT PAGE SAYS 42 kg.
#                   A number derived from a ratio is not a measurement, and
#                   this one was wrong by a third.
#   Valeo           EESM, hairpin stator, 210 mm diameter, combined
#                   water/oil cooling, +30% power density, -30% CO2 vs PMSM,
#                   SOP 2027 -- NO mass, NO torque
#   Valeo + MAHLE   iBEE, brushless EESM, 220-350 kW peak, 800 V,
#                   >40% lower production carbon -- NO mass, NO torque
#   ZF              I2SM, in-rotor inductive excitation, 400 V and 800 V,
#                   90 mm shorter than a conventional EESM -- NO mass
#
# THE PATTERN IS THE FINDING. Suppliers who sell motors as a COMPONENT to
# integrators publish mass, because an integrator has to package it: YASA,
# Equipmake, DeepDrive, Donut Lab. Suppliers who sell into OEM programmes
# publish power bands and advantages and never a mass, because the mass is
# negotiated per programme. So the magnet-free machines that matter most for
# Europe -- Valeo, MAHLE, ZF -- are exactly the ones with no public mass, and
# no amount of further searching changes that.
#
# What they DO establish: hairpin stators, combined water and oil cooling,
# 800 V and brushless excitation are in production or near it, which is direct
# evidence for the mechanisms in METHODOLOGY.md 4.2 and 4.3.


def machines() -> pd.DataFrame:
    """
    The manufacturer data sheets, one row per machine.

    ALL TORQUES ARE SHAFT TORQUE, which is what makes one axis legitimate.
    Whether a reduction follows is a separate column, not a separate figure.
    """
    return pd.DataFrame(MACHINES)


# ============================================================== 2 DRAWS
# ======================================================================

# The 95% interval is +-1.959964 sigma for a normal. Written out rather than
# rounded to 1.96, because the factor is used to go both ways and a rounded
# constant makes a round trip drift.
Z95 = 1.959963984540054


def _rng(seed: int, *labels: str) -> np.random.Generator:
    """
    Deterministic, independent PRNG stream via `SeedSequence` + `PCG64DXSM`.

    Uses a BLAKE2b digest of explicit stream labels rather than Python's
    built-in `hash()`, which is randomized per process (`PYTHONHASHSEED`).
    """
    payload = '\x1f'.join(str(part) for part in labels).encode('utf-8')
    digest = hashlib.blake2b(payload, digest_size=16).digest()
    entropy = [int(seed)] + [
        int.from_bytes(digest[i:i + 4], 'little') for i in range(0, 16, 4)
    ]
    return np.random.Generator(
        np.random.PCG64DXSM(np.random.SeedSequence(entropy)))


def _kruskal_gaussian_corr(rho_s: float) -> float:
    """Exact Kruskal (1958) conversion from Spearman rho_s to Gaussian copula rho."""
    rho_s = float(np.clip(rho_s, -1.0, 1.0))
    return float(np.clip(2.0 * np.sin(np.pi * rho_s / 6.0), -1.0, 1.0))


def _antithetic_standard_normal(size: int,
                                rng: np.random.Generator) -> np.ndarray:
    """Antithetic standard normal draws `(z, -z)` for exact mean variance reduction."""
    half = size // 2
    z = rng.standard_normal(half)
    if size % 2 == 0:
        return np.concatenate([z, -z])
    return np.concatenate([z, -z, rng.standard_normal(1)])


def _bayesian_bootstrap_weights(size: int, n_points: int,
                                rng: np.random.Generator) -> np.ndarray:
    """
    Rubin (1981) Bayesian bootstrap weights ~ Dirichlet(1, ..., 1).

    Every segment retains strictly positive weight in every draw, eliminating
    singular or two-point degenerate OLS slope explosions while preserving exact
    unit simplex conservation (`sum == 1.0`).
    """
    raw = rng.exponential(1.0, size=(size, n_points))
    return raw / raw.sum(axis=1, keepdims=True)


def _log_gamma_simplex(shares: np.ndarray, rel_hw: float, size: int,
                       rng: np.random.Generator) -> np.ndarray:
    """
    Strictly positive simplex draws around `shares` with relative 95% half-width
    `rel_hw`, stabilized in log-space via `logsumexp`.

    Draws independent positive Gamma variates with mean `s_k` and CV
    `rel_hw / Z95` (shape `a = (Z95 / rel_hw)^2`), then normalizes on the
    simplex in log-space so every row sums to `1.0` to machine precision with
    zero clipping at zero.
    """
    shares = np.asarray(shares, dtype=np.float64)
    k = len(shares)
    if rel_hw <= 0.0:
        return np.broadcast_to(shares / shares.sum(), (size, k)).copy()
    shape = (Z95 / float(rel_hw)) ** 2
    if shape >= 1.0:
        log_g = np.log(rng.gamma(shape, 1.0, size=(size, k)))
    else:
        # Stuart (1962) / log-space stabilization for small Gamma shape < 1:
        # Gamma(a) = Gamma(a + 1) * U^(1/a) -> log(Gamma(a)) = log(Gamma(a+1)) + log(U)/a
        g_plus = rng.gamma(shape + 1.0, 1.0, size=(size, k))
        u = rng.uniform(np.finfo(np.float64).tiny, 1.0, size=(size, k))
        log_g = np.log(g_plus) + np.log(u) / shape
    log_x = log_g + np.log(shares)[None, :] - np.log(shape)
    log_w = log_x - logsumexp(log_x, axis=1, keepdims=True)
    return np.exp(log_w)


def sigma_from_interval(p025, p975):
    """Sigma implied by a 95% interval under a normal shape."""
    return (np.asarray(p975, dtype=float) - np.asarray(p025, dtype=float)) / (2 * Z95)


def _draw(mean, p025, p975, size: int, rng, correlated_with=None,
          correlation: float = 0.0, shape: str = 'lognormal',
          antithetic: bool = False):
    """
    `size` draws for one quantity.

    `correlated_with` is another quantity's STANDARD NORMAL draws, not its
    values: two masses of the same motor share the shock that makes that motor
    bigger or smaller than the regression expects, and it is the shock that is
    shared, not the scale. Exact Kruskal conversion `2*sin(pi*rho_s/6)` maps
    the target rank correlation into the Gaussian copula so correlation is
    preserved under strictly monotone Lognormal transforms.

    Under `shape='lognormal'` (audited default against Zenodo's 182 filled
    rows), `sigma_ln = (ln(p975) - ln(p025)) / (2*Z95)` and
    `mu_ln = ln(mean) - 0.5*sigma_ln^2`, preserving exact E[X] = meanValue and
    strict positivity (`X > 0`) with zero negative clipping.

    Returns the draws and the standard normals behind them, so that a third
    quantity can be correlated with the same shock.
    """
    mean = float(mean)
    p025_f = float(p025)
    p975_f = float(p975)

    fresh = (_antithetic_standard_normal(size, rng) if antithetic
             else rng.standard_normal(size))
    if correlated_with is None:
        shocks = fresh
    else:
        # Exact Kruskal Gaussian-copula correlation so rank correlation matches
        # `correlation` for both Normal and Lognormal marginals.
        rho_g = _kruskal_gaussian_corr(correlation)
        shocks = rho_g * correlated_with + np.sqrt(max(0.0, 1.0 - rho_g ** 2)) * fresh

    if shape == 'lognormal' and mean > 0.0 and p025_f > 0.0 and p975_f > p025_f:
        sigma_ln = (np.log(p975_f) - np.log(p025_f)) / (2.0 * Z95)
        mu_ln = np.log(mean) - 0.5 * (sigma_ln ** 2)
        values = np.exp(mu_ln + sigma_ln * shocks)
    else:
        sigma = float(sigma_from_interval(p025_f, p975_f))
        values = mean + sigma * shocks
    return values, shocks


def _summarise(values, clip_at_zero: bool = True) -> dict:
    """
    Mean and percentiles OF THE DRAWS, plus what had to be clipped.

    A mass cannot be negative and a normal can, so draws are clipped at zero
    and the count is reported. A clip rate that is not tiny means the normal
    shape is wrong for that quantity, and it should be visible rather than
    quietly corrected.
    """
    values = np.asarray(values, dtype=float)
    clipped = int((values < 0).sum()) if clip_at_zero else 0
    if clip_at_zero and clipped:
        values = np.clip(values, 0.0, None)
    return {
        'meanValue': float(values.mean()),
        'medianValue': float(np.median(values)),
        'p025': float(np.percentile(values, 2.5)),
        'p975': float(np.percentile(values, 97.5)),
        'STD': float(values.std(ddof=1)),
        'clipped': clipped,
        'clipped_share': clipped / values.size if values.size else 0.0,
    }

# ============================================================ 3 READING
# ======================================================================

# Columns the house schema guarantees and every check below relies on. Named
# here so a re-issued workbook that renames one fails loudly at load, rather
# than silently producing empty checks.
REQUIRED = (
    'parameterCode', 'productKeyLevel3', 'productionYear',
    'componentKeyLevel1', 'componentKeyLevel2', 'componentKeyLevel3',
    'materialKeyLevel0', 'materialKeyLevel1', 'materialKeyLevel2',
    'meanValue', 'p025', 'p975',
)

# How close two masses have to be before the audit calls them the same number.
# Not a float-comparison epsilon: the stator finding is an EXACT tie to the
# last digit, which is itself the evidence that one cell was copied from the
# other rather than computed.
IDENTICAL = 1e-9


def load(params: Params, name: str = '') -> pd.DataFrame:
    """
    One declared source, read by whichever reader it says it needs.

    `name` defaults to `data.primary`. **A VERIFICATION SOURCE IS REFUSED
    HERE**, in code, not by convention: METHODOLOGY.md §2.1 says no number
    lives only in prose is a rule that gets broken by whoever is in a hurry.
    Compare against those sources with `load_verification`, which says in its
    name what the result may be used for.
    """
    name = name or params.data.primary
    entry = params.data.sources.get(name)
    if entry is None:
        raise KeyError(f'{name!r} is not a source in data.sources. Declared: '
                       f'{sorted(params.data.sources)}')
    if entry.get('role') != 'data':
        raise PermissionError(
            f'{name!r} is a {entry.get("role")!r} source and cannot be read into '
            f'the dataset (METHODOLOGY.md §2.1). Its numbers may only be '
            f'compared against values established elsewhere -- use '
            f'load_verification({name!r}).')
    return _read(params, name, entry)


def load_verification(params: Params, name: str) -> pd.DataFrame:
    """
    A verification source, for comparison only.

    Separate from `load` so that the call site says which it is. Nothing read
    here may be written into `data/`; the comparison belongs in documentation.
    """
    entry = params.data.sources.get(name)
    if entry is None:
        raise KeyError(f'{name!r} is not a source in data.sources')
    if entry.get('role') != 'verification':
        raise PermissionError(f'{name!r} is a {entry.get("role")!r} source; '
                              f'read it with load()')
    return _read(params, name, entry)


def _read(params: Params, name: str, entry: dict) -> pd.DataFrame:
    """Dispatch to the reader the source declares, and check what came back."""
    path = entry.get('file')
    if not path:
        raise FileNotFoundError(
            f'{name!r} is declared but its file is blank -- the source is known '
            f'and not yet in hand. Put the file in place and set '
            f'data.sources[{name!r}]["file"].')

    reader = entry.get('reads')
    if reader == 'house':
        frame = pd.read_excel(path, sheet_name=entry.get('sheet') or 0)
        missing = [column for column in REQUIRED if column not in frame.columns]
        if missing:
            raise KeyError(
                f'{path} is missing the columns {missing}. `reads="house"` means '
                f'the RAWCLIC house schema; a workbook without these is a '
                f'different shape and needs its own reader.')
    elif reader == 'drexler':
        # Published statistics, transcribed and cited in src/drexler.py. The
        # paper is a PDF of prose and figures, not a table anyone can read
        # mechanically, so the transcription is the reader -- and it is in
        # code so that every value is diffable and attributable.
        frame = components()
    elif reader == 'fleet':
        frame = fleet(path)
    elif reader == 'spec':
        # Manufacturer data sheets, transcribed and cited above.
        frame = machines()
    elif reader == 'bom':
        # A published benchmark, in whatever shape its authors chose. There is
        # no such file in hand yet, so there is nothing to guess at: the reader
        # is written when the first one arrives, against that file. Declaring
        # the shape now would be inventing a schema for a document nobody here
        # has opened.
        raise NotImplementedError(
            f'{name!r} declares reads="bom" and no bom reader exists yet. '
            f'Write one in src/source.py against the actual file, then this '
            f'source loads with no other change.')
    else:
        raise ValueError(f'{name!r} declares an unknown reader {reader!r}')

    # Stamp provenance onto the rows themselves. A frame that has travelled
    # two function calls should still be able to say where it came from, so
    # that no figure can draw a tier-1 and a tier-2 number in one colour
    # without the code having had the chance to notice.
    frame = frame.copy()
    frame['sourceName'] = name
    frame['sourceTier'] = entry.get('tier')
    return frame


def _finding(check, severity, motor, segment, where, detail, **values) -> dict:
    """One row of the audit. Flat, so the whole audit is one readable table."""
    row = {'check': check, 'severity': severity, 'motor': motor,
           'segment': segment, 'where': where, 'detail': detail}
    row.update(values)
    return row


_FLEET_TORQUE: dict = {}


def load_fleet_ranges(params: Params) -> dict:
    """
    Per segment, the lowest and highest torque the fleet actually contains.

    Filled once and cached, because the audit runs twice per stage and the
    file is 1438 rows of strings that have to be parsed.
    """
    global _FLEET_TORQUE
    if _FLEET_TORQUE:
        return _FLEET_TORQUE
    try:
        fleet_frame = load(params, 'evdatabase').dropna(subset=['torque_nm'])
    except Exception:                                       # noqa: BLE001
        return _FLEET_TORQUE
    # ⚠️ p05 AND p95, NOT MIN AND MAX, and this was measured rather than
    # preferred. The first version of C6 used the true extremes and made the
    # fit WORSE: R2 on stator lamination against torque fell from 0.895 with
    # the workbook's own torques to 0.666. A single 1760 Nm vehicle drags
    # segment D's midpoint from 490 Nm to 1025 Nm while its mass stays where
    # it was, so mass and torque stop agreeing.
    #
    # Tested against the masses, on the same fit:
    #     workbook's own torques        R2 0.895
    #     fleet, midpoint of p05/p95    R2 0.857   <- used
    #     fleet, mean                   R2 0.845
    #     fleet, median                 R2 0.818
    #     fleet, midpoint of min/max    R2 0.666
    #
    # A range is meant to say where the segment's vehicles are, not where its
    # single strangest vehicle is.
    grouped = fleet_frame.groupby('segment')['torque_nm'].agg(
        low=lambda s: s.quantile(0.05),
        high=lambda s: s.quantile(0.95),
        count='count')
    _FLEET_TORQUE = {segment: (row['low'], row['high'], int(row['count']))
                     for segment, row in grouped.iterrows()}
    return _FLEET_TORQUE


def audit(frame: pd.DataFrame, params: Params) -> pd.DataFrame:
    """
    Every defect found in the workbook, one per row.

    Severity says what it costs downstream, not how surprising it is:
      blocking  a number that would be WRONG in the stock-and-flow model
      gap       a number that is simply absent, so nothing can be reported
      note      a property of the dataset worth knowing before using it
    """
    findings: list[dict] = []
    data = params.data
    load_fleet_ranges(params)

    # ------------------------------------------------------------------ 1
    # THE STATOR IS COUNTED TWICE, or the stator total is not the stator.
    #
    # For every filled case, the `statorSheetLaminationStack` material row
    # holds EXACTLY the value of the stator `c-p` row -- to the last digit,
    # 24 cases out of 24. The stator also carries a `windings` row. So the
    # stator's materials sum to about 1.24x the mass the same workbook gives
    # for the stator.
    #
    # One of the two readings is true and they are not equivalent:
    #   (a) the lamination cell was filled with the stator total, and the
    #       real lamination mass is stator - windings; or
    #   (b) the `c-p` stator cell holds the LAMINATION mass, and the real
    #       stator is lamination + windings, about 24% heavier.
    # Under (a) the motor is as heavy as stated and the split is wrong; under
    # (b) every stator in the dataset is understated. This is not the audit's
    # decision -- see documentation/SOURCE_AUDIT.md.
    cp = frame[frame.parameterCode == data.component_of_product]
    mc = frame[frame.parameterCode == data.material_of_component]
    key = ['componentKeyLevel1', 'productKeyLevel3']

    stator_cp = cp[cp.componentKeyLevel2 == 'stator'].set_index(key)['meanValue']
    lamination = mc[mc.componentKeyLevel3 ==
                    'statorSheetLaminationStack'].set_index(key)['meanValue']
    windings = mc[(mc.componentKeyLevel2 == 'stator') &
                  (mc.componentKeyLevel3 == 'windings')].set_index(key)['meanValue']

    for index in stator_cp.index:
        total, stack = stator_cp.get(index), lamination.get(index)
        coil = windings.get(index)
        if pd.isna(total) or pd.isna(stack):
            continue
        if abs(total - stack) < IDENTICAL:
            materials = stack + (0 if pd.isna(coil) else coil)
            findings.append(_finding(
                'stator-counted-twice', 'blocking', index[0], index[1],
                'stator / statorSheetLaminationStack',
                'the lamination material row equals the stator total exactly, '
                'and the stator also carries windings, so its materials sum to '
                f'{materials / total:.3f}x the stated stator mass',
                stator_total=total, lamination=stack, windings=coil,
                materials_sum=materials, ratio=materials / total))

    # ------------------------------------------------------------------ 2
    # MATERIALS THAT DO NOT ADD UP TO THEIR COMPONENT, in general. Check 1 is
    # the specific case already understood; this catches any other component
    # (and the stator itself once Check 1 no longer fires after C1) where the
    # two layers disagree, including in a re-issued workbook.
    stator_flagged = {(f['motor'], f['segment']) for f in findings
                      if f['check'] == 'stator-counted-twice'}
    totals = cp.dropna(subset=['meanValue']).groupby(
        key + ['componentKeyLevel2'])['meanValue'].sum()
    sums = mc.dropna(subset=['meanValue']).groupby(
        key + ['componentKeyLevel2'])['meanValue'].sum()
    for index, total in totals.items():
        summed = sums.get(index)
        if summed is None or total == 0:
            continue
        if index[2] == 'stator' and (index[0], index[1]) in stator_flagged:
            continue
        ratio = summed / total
        # 1e-3 allows negligible MCSE (~1e-4) on drawn C1 stator differences
        # while catching any real conservation discrepancy.
        if abs(ratio - 1) > 1e-3:
            findings.append(_finding(
                'materials-do-not-sum', 'blocking', index[0], index[1], index[2],
                f'materials sum to {ratio:.3f}x the component mass',
                component_total=total, materials_sum=summed, ratio=ratio))

    # ------------------------------------------------------------------ 3
    # RARE EARTH IN A MOTOR BUILT TO AVOID IT.
    #
    # The EESM rotor `windings` rows are labelled `rareEarthMetalsAndAlloys`.
    # An externally excited synchronous machine excites its rotor with a
    # WOUND FIELD precisely so that it needs no magnet: the winding is copper.
    # Taken as written, every EESM in the fleet carries about 10.9 kg of rare
    # earth, which would be the largest rare-earth term in the whole model and
    # is the opposite of what the machine is for.
    suspect = mc[(mc.componentKeyLevel2 == 'rotor') &
                 (mc.componentKeyLevel3 == 'windings') &
                 (mc.materialKeyLevel1 == 'rareEarthMetalsAndAlloys')]
    for _, row in suspect.iterrows():
        findings.append(_finding(
            'winding-labelled-rare-earth', 'blocking',
            row.componentKeyLevel1, row.productKeyLevel3, 'rotor / windings',
            'a wound rotor field is copper; labelled '
            f'{row.materialKeyLevel1!r} under {row.materialKeyLevel0!r}',
            meanValue=row.meanValue))

    # ------------------------------------------------------------------ 4
    # A COMPONENT THAT EXISTS ONLY AS A MATERIAL ROW. `housing` and `gearBox`
    # are recorded with parameterCode `m-c` -- a material of a component --
    # while being components of the product. Housing carries no material keys
    # at all, so it is a mass belonging to nothing. Read literally by a stage
    # that walks the schema, neither has a component mass and both are lost.
    for component in sorted(set(mc.componentKeyLevel2.dropna())):
        if component in set(cp.componentKeyLevel2.dropna()):
            continue
        rows = mc[mc.componentKeyLevel2 == component]
        unmaterialed = int(rows.materialKeyLevel1.isna().sum())
        findings.append(_finding(
            'component-without-c-p', 'blocking', '(all)', '(all)', component,
            f'{len(rows)} rows, all parameterCode {data.material_of_component!r}, '
            f'and no {data.component_of_product!r} row anywhere'
            + (f'; {unmaterialed} of them name no material either'
               if unmaterialed else ''),
            rows=len(rows)))

    # ------------------------------------------------------------------ 5
    # ROWS THAT EXIST AND ARE EMPTY. Not the same as a row that is absent: the
    # workbook asserts the component is there and declines to say how much.
    for code, group in frame.groupby('parameterCode'):
        blank = group[group.meanValue.isna()]
        if blank.empty:
            continue
        for where, rows in blank.groupby(
                [blank.componentKeyLevel2.fillna('(none)'),
                 blank.componentKeyLevel3.fillna('(none)')]):
            findings.append(_finding(
                'blank-value', 'gap', '(various)', '(various)',
                f'{where[0]} / {where[1]}',
                f'{len(rows)} {code} rows present with no meanValue',
                rows=len(rows), parameterCode=code))

    # ------------------------------------------------------------------ 6
    # THE SAME NUMBER REPEATED ACROSS SEGMENTS. Vehicle segments A to F differ
    # in size by more than a factor of two, so a mass identical across many of
    # them is a filled-down cell rather than a measurement.
    for (motor, component, sub), group in mc.dropna(subset=['meanValue']).groupby(
            ['componentKeyLevel1', 'componentKeyLevel2',
             mc.componentKeyLevel3.fillna('(none)')]):
        counts = group.meanValue.round(6).value_counts()
        for value, count in counts.items():
            if count >= 4:
                findings.append(_finding(
                    'repeated-across-segments', 'note', motor, '(several)',
                    f'{component} / {sub}',
                    f'{count} segments carry the identical value {value:g}, '
                    'which segments of different size should not',
                    value=value, segments=count))

    # ------------------------------------------------------------------ 7
    # WHAT THE WORKBOOK DOES NOT HAVE AT ALL. Stated as findings so that the
    # audit is a complete account of the source rather than a list of its
    # mistakes -- these two shape the project more than any defect above.
    if data.element_of_material not in set(frame.parameterCode.dropna()):
        findings.append(_finding(
            'no-element-layer', 'gap', '(all)', '(all)', 'e-m',
            'no element rows at all: materials stop at materialKeyLevel2, so '
            'no element mass can be reported from this source'))

    years = sorted(set(frame.productionYear.dropna()))
    if len(years) == 1:
        findings.append(_finding(
            'one-vintage', 'note', '(all)', '(all)', 'productionYear',
            f'one vintage, {years[0]}: every year of a 2010-2070 trajectory '
            'is a modelling decision and none of it is measured',
            value=years[0]))

    # ------------------------------------------------------------------ 7b
    # A VALUE WITH NO UNCERTAINTY, in a dataset where every value is a
    # regression with a confidence interval. p025 == p975 means the number did
    # not come out of the fit: it was entered. This check needs no external
    # source -- the dataset contradicts itself -- and it is the strongest kind
    # of finding there is.
    filled = frame.dropna(subset=['meanValue'])
    flat = filled[filled.p025 == filled.p975]
    if not flat.empty:
        for where, rows in flat.groupby(
                [flat.componentKeyLevel1.fillna('(all)'),
                 flat.componentKeyLevel2.fillna('(none)'),
                 flat.componentKeyLevel3.fillna('(none)')]):
            findings.append(_finding(
                'zero-interval', 'blocking', where[0], '(several)',
                f'{where[1]} / {where[2]}',
                f'{len(rows)} rows have p025 == p975, the only ones among '
                f'{len(filled)} filled rows in this dataset. Every value here '
                f'is a torque regression with a confidence interval, so a '
                f'value without one was entered rather than fitted',
                rows=len(rows)))

    # ------------------------------------------------------------------ 7c
    # A MASS WITHOUT ITS TORQUE. Component mass in this dataset is a
    # regression ON TORQUE, so a row whose torque is missing cannot be placed
    # against any other row, compared with any benchmark, or projected on a
    # per-Nm basis. It is a number without its explanatory variable.
    if 'torque_min' in frame.columns:
        filled_rows = frame.dropna(subset=['meanValue'])
        no_torque = filled_rows[filled_rows.torque_min.isna()]
        if not no_torque.empty:
            for where, rows in no_torque.groupby(
                    [no_torque.componentKeyLevel2.fillna('(none)'),
                     no_torque.parameterCode.fillna('(none)')]):
                findings.append(_finding(
                    'no-torque', 'gap', '(various)', '(various)',
                    f'{where[0]} / {where[1]}',
                    f'{len(rows)} rows carry a mass and no torque, so the mass '
                    f'cannot be compared with anything or expressed per Nm',
                    rows=len(rows)))

    # ------------------------------------------------------------------ 7d
    # TORQUE RANGES THE FLEET DOES NOT CONTAIN. The consolidated dataset
    # states a torque_min and torque_max per segment, taken from the EV
    # Database, and the regressions are evaluated across that range. A later
    # snapshot of the same database says which torques the segment really
    # holds. Where the stated maximum is above anything the fleet contains,
    # the regression was evaluated outside its own sampling frame.
    if 'productKeyLevel3' in frame.columns and _FLEET_TORQUE:
        stated = frame.dropna(subset=['torque_min']).groupby(
            'productKeyLevel3')[['torque_min', 'torque_max']].first()
        for segment, row in stated.iterrows():
            actual = _FLEET_TORQUE.get(segment)
            if not actual:
                continue
            low, high, count = actual
            if row.torque_max > high * 1.02:
                findings.append(_finding(
                    'torque-beyond-fleet', 'note', '(all)', segment, 'torque_max',
                    f'stated maximum {row.torque_max:.0f} Nm against {high:.0f} Nm, '
                    f'the highest in {count} models of that segment in the EV '
                    f'Database -- a factor of {row.torque_max / high:.2f}',
                    value=row.torque_max))

    # ------------------------------------------------------------------ 8
    # ROWS THIS PROJECT HAS MARKED UNRELIABLE. Only present once corrections
    # have run. Reported by the audit so that a marked value cannot travel
    # quietly: a flag nobody reads is decoration.
    if 'reliability' in frame.columns:
        marked = frame[frame.reliability.fillna('') == 'unreliable']
        for (flag, motor), rows in marked.groupby(
                [marked.flag.fillna('?'), marked.componentKeyLevel1.fillna('(all)')]):
            findings.append(_finding(
                'marked-unreliable', 'note', motor, '(several)',
                f'{rows.componentKeyLevel2.iloc[0]} / '
                f'{rows.componentKeyLevel3.fillna("(none)").iloc[0]}',
                f'{len(rows)} rows kept as published and marked {flag!r}: '
                f'{rows.flagReason.iloc[0][:160]}...',
                rows=len(rows)))

    columns = ['check', 'severity', 'motor', 'segment', 'where', 'detail',
               'stator_total', 'lamination', 'windings', 'materials_sum',
               'component_total', 'ratio', 'meanValue', 'value', 'rows',
               'segments', 'parameterCode']
    result = pd.DataFrame(findings)
    for column in columns:
        if column not in result.columns:
            result[column] = pd.NA
    order = {'blocking': 0, 'gap': 1, 'note': 2}
    return (result[columns]
            .assign(_rank=lambda f: f.severity.map(order))
            .sort_values(['_rank', 'check', 'motor', 'segment'])
            .drop(columns='_rank')
            .reset_index(drop=True))

# ======================================================== 5 CORRECTIONS
# ======================================================================

# Drexler et al. (2025), transcribed in src/drexler.py. Cited here by figure.
DREXLER = 'Drexler et al. 2025, doi:10.1007/s00502-025-01331-3'

CORRECTIONS = [

    # -------------------------------------------------------------- C1
    dict(
        id='C1-stator-lamination',
        defect='The statorSheetLaminationStack material row holds the stator '
               'total exactly, in 24 of 24 filled cases, in a stator that also '
               'carries windings.',
        evidence=f'01_composition.py against {DREXLER}, Fig. 11c: stator '
                 f'lamination measured on 46 machines at 7.20-35.52 kg. '
                 f'Reading the c-p row as the lamination puts 10 of 24 values '
                 f'above the measured maximum, up to 52.72 kg; reading it as '
                 f'the stator puts 23 of 24 inside the range.',
        action='lamination := c-p stator - stator windings, PER DRAW',
        note='Total motor mass is unaffected. The material split was wrong, '
             'not the mass. The interval is drawn, not shifted: the '
             'lamination is a DIFFERENCE of two correlated uncertain '
             'masses, and its width is not the stator\'s width.',
        applied=True),

    # -------------------------------------------------------------- C2
    dict(
        id='C2-eesm-rotor-winding-material',
        defect='EESM rotor windings are labelled rareEarthMetalsAndAlloys '
               'under non-ferrousMetals, 11 rows.',
        evidence=f'{DREXLER}, Sect. on EESM rotors: "power is transferred from '
                 f'the battery to the rotor winding conductively via sliding '
                 f'brushes and copper sleeves", nine EESM rotors examined. An '
                 f'externally excited machine uses a wound field precisely so '
                 f'that it needs no magnet.',
        action='materialKeyLevel0/1/2 := non-ferrousMetals / CuAndCuAlloys / '
               'highCuAlloys2',
        note='Left as written, every EESM in the fleet would carry ~10.9 kg of '
             'rare earth -- the largest rare-earth term in the model, in the '
             'one machine built to avoid it.',
        applied=True),

    # -------------------------------------------------------------- C3
    dict(
        id='C3-eesm-rotor-winding-mass',
        defect='The same rows carry 7.53-10.88 kg, and the value is pinned at '
               'exactly 10.880000 across 8 of 11 segments with p025 == p975.',
        evidence=f'Two independent lines. (1) {DREXLER}, Fig. 30b: average '
                 f'total rotor copper mass 3.68 kg, max 4.45 kg (BMW i7 '
                 f'xDrive60 Individual), min 2.86 kg (BMW iX1 xDrive30 '
                 f'Premium), at 5% insulation -- rotor-to-stator Cu ratio '
                 f'0.55-0.85 (mean 0.70). (2) THE DATASET ITSELF: these '
                 f'were the only 10 of 192 filled rows with p025 == p975 and '
                 f'STD ~1e-15 (filled-down cells, not regression fits).',
        action='rotor windings := stator windings * Uniform(0.55, 0.85), PER DRAW',
        note='Resolves the last blocking audit defect (`zero-interval`) and '
             'removes ~5.5 kg/vehicle of phantom copper while preserving exact '
             'segment-level torque scaling (Seg C 3.85 kg vs Drexler mean 3.68 '
             'kg; Seg F 4.45 kg/motor matching BMW i7 max).',
        applied=True),

    # -------------------------------------------------------------- C4
    dict(
        id='C4-components-without-c-p',
        defect='housing, gearBox and coolingSystem are recorded as m-c rows '
               'with no c-p row anywhere, 26 rows each. A stage walking the '
               'schema drops all three.',
        evidence='Consolidated description, Sect. 3: "The housing and cooling '
                 'system was modelled as a single component, as both are '
                 'predominantly composed of aluminium and are often '
                 f'structurally integrated." {DREXLER}, Sect. 5.1.1: the motor '
                 f'housing "is usually a cast aluminium or extruded profile".',
        action='add a c-p row per motor and segment carrying the mass already '
               'present; label the housing material AlAndAlAlloys',
        note='The gearbox is inside this project\'s boundary (METHODOLOGY.md '
             '§1), so this is not cosmetic.',
        applied=True),

    # -------------------------------------------------------------- C6
    dict(
        id='C6-torque-from-fleet',
        defect='Four segments state a torque_max the fleet does not contain: '
               'C at 1100 Nm against 600, A at 345 against 212, JB at 740 '
               'against 584, B at 395 against 360.',
        evidence='EV Database snapshot 2026-09, 1438 models -- the same '
                 'database the consolidated description names as its torque '
                 'source. Several minima match it to the kilogram (A 113, '
                 'D 290, F 345, JC 220), so the lower bound was read from it '
                 'and the upper bound was not.',
        action='torque_min/max := the observed p05-p95 range of that segment',
        note='Vehicle TOTAL torque, established rather than assumed: the '
             'total matches the stated minima in 4 of 11 segments against 1 '
             'of 11 for per-motor, and JC matches exactly at both ends. The '
             'masses agree -- Zenodo equals Drexler per machine times the '
             'average motor count per segment, median ratio 1.08.',
        applied=True),

    # -------------------------------------------------------------- C5
    dict(
        id='C5-conductive-bars-material',
        defect='The induction machine\'s rotor conductiveBars are labelled '
               'CuAndCuAlloys and all 4 rows are blank.',
        evidence=f'{DREXLER}, Sect. on IM rotors: the short-circuit cage '
                 f'was cast aluminium in ALL EIGHT modern EV IMs examined, '
                 f'average 2.26 kg (min 1.57 kg Tesla Model Y AWD SR, max '
                 f'3.83 kg Audi e-tron 55 rear).',
        action='materialKeyLevel0/1 := non-ferrousMetals / AlAndAlAlloys; '
               'populate filled IM+PM segments from Drexler 2.26 kg [1.57, 3.83] '
               'scaled gently with rotor lamination mass, PER DRAW',
        note='Closes the blank rotor-cage gap for modern cast-Al IM rotors; '
             'legacy pre-2022 Tesla copper-cage rotors (~7-9 kg Cu) are '
             'tested separately as a sensitivity case in Stage 03.',
        applied=True),
]


def declared() -> pd.DataFrame:
    """The corrections as a table, for printing and for the written record."""
    return pd.DataFrame(CORRECTIONS)


def apply_corrections(frame: pd.DataFrame, params: Params) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    The corrected dataset, and a log of what each correction actually changed.

    THE LOG COUNTS ROWS. A correction that matches nothing is a correction
    written against a workbook that has since changed, and it has to be visible
    rather than silently doing nothing.
    """
    data = params.data
    out = frame.copy()
    out['corrected'] = ''
    # This project's own quality columns. NOT the house schema's dq* columns:
    # those are empty here and their 1-4 scale has no documented direction.
    out['reliability'] = ''
    out['flag'] = ''
    out['flagReason'] = ''
    out['flagSource'] = ''
    out['torqueSource'] = 'as published'
    log: list[dict] = []

    def note(correction_id: str, changed: int, what: str) -> None:
        log.append(dict(id=correction_id, rows_changed=changed, what=what))

    # ---- C1 -------------------------------------------------------------
    # ⚠️ THE INTERVAL IS DRAWN, NOT SHIFTED. The first version of this
    # correction moved p025/p975 by the same amount as the mean, which is
    # interval arithmetic wearing a disguise: it kept the stator's own width
    # for a quantity that is a DIFFERENCE of two uncertain masses. Here the
    # difference is taken per draw (with antithetic variates and independent
    # PCG64DXSM streams per motor/segment) and the percentiles are of the result.
    size = params.monte_carlo.draws
    rho = params.monte_carlo.within_motor_correlation
    shape = params.monte_carlo.interval_shape

    key = ['componentKeyLevel1', 'productKeyLevel3']
    def _rows(code, **where):
        mask = out.parameterCode == code
        for column, value in where.items():
            mask &= out[column] == value
        return out[mask].set_index(key)

    stator_rows = _rows(data.component_of_product, componentKeyLevel2='stator')
    winding_rows = _rows(data.material_of_component, componentKeyLevel2='stator',
                         componentKeyLevel3='windings')
    is_lamination = ((out.parameterCode == data.material_of_component) &
                     (out.componentKeyLevel3 == 'statorSheetLaminationStack'))
    changed = 0
    clipped_total = 0
    for index in out[is_lamination].index:
        row = out.loc[index]
        pair = (row.componentKeyLevel1, row.productKeyLevel3)
        if pair not in stator_rows.index or pair not in winding_rows.index:
            continue
        stator = stator_rows.loc[pair]
        winding = winding_rows.loc[pair]
        if pd.isna(stator.meanValue) or pd.isna(winding.meanValue):
            continue

        row_rng = _rng(params.monte_carlo.seed, 'C1', pair[0], pair[1])
        stator_draws, shock = _draw(
            stator.meanValue, stator.p025, stator.p975, size, row_rng,
            shape=shape, antithetic=True)
        winding_draws, _ = _draw(
            winding.meanValue, winding.p025, winding.p975, size, row_rng,
            correlated_with=shock, correlation=rho, shape=shape,
            antithetic=True)

        summary = _summarise(stator_draws - winding_draws)
        clipped_total += summary.pop('clipped')
        summary.pop('clipped_share')
        for column, value in summary.items():
            if column in out.columns:
                out.at[index, column] = value
        # The mode is not drawn -- nothing in the source says what it was --
        # so it is cleared rather than left holding the old stator total.
        if 'modeValue' in out.columns:
            out.at[index, 'modeValue'] = None
        out.at[index, 'corrected'] = 'C1'
        changed += 1
    note('C1-stator-lamination', changed,
         f'lamination drawn as stator - windings, {size:,} draws ({shape}), '
         f'rho={rho}'
         + (f', {clipped_total} draws clipped at zero' if clipped_total else ''))

    # ---- C2 -------------------------------------------------------------
    mask = ((out.parameterCode == data.material_of_component) &
            (out.componentKeyLevel2 == 'rotor') &
            (out.componentKeyLevel3 == 'windings') &
            (out.materialKeyLevel1 == 'rareEarthMetalsAndAlloys'))
    out.loc[mask, 'materialKeyLevel0'] = 'non-ferrousMetals'
    out.loc[mask, 'materialKeyLevel1'] = 'CuAndCuAlloys'
    out.loc[mask, 'materialKeyLevel2'] = 'highCuAlloys2'
    out.loc[mask, 'corrected'] = (out.loc[mask, 'corrected'] + ' C2').str.strip()
    note('C2-eesm-rotor-winding-material', int(mask.sum()),
         'rare earth -> copper on the EESM rotor winding')

    # ---- C3: resolve filled-down 10.88 kg EESM rotor Cu via Drexler 2025 -
    r_lo, r_hi = params.scenario.eesm_rotor_to_stator_copper_bounds
    eesm_rotor_mask = ((out.parameterCode == data.material_of_component) &
                       (out.componentKeyLevel2 == 'rotor') &
                       (out.componentKeyLevel3 == 'windings') &
                       (out.componentKeyLevel1 == 'EESMElectricMotors'))
    c3_changed = 0
    for index in out[eesm_rotor_mask].index:
        row = out.loc[index]
        pair = (row.componentKeyLevel1, row.productKeyLevel3)
        if pair not in winding_rows.index:
            continue
        stator_w = winding_rows.loc[pair]
        if pd.isna(stator_w.meanValue):
            continue
        c3_rng = _rng(params.monte_carlo.seed, 'C3', pair[0], pair[1])
        stator_draws, _ = _draw(
            stator_w.meanValue, stator_w.p025, stator_w.p975, size, c3_rng,
            shape=shape, antithetic=True)
        ratio_rng = _rng(params.monte_carlo.seed, 'C3_ratio', pair[1])
        ratio_draws = ratio_rng.uniform(r_lo, r_hi, size)
        summary = _summarise(stator_draws * ratio_draws)
        summary.pop('clipped')
        summary.pop('clipped_share')
        for column, value in summary.items():
            if column in out.columns:
                out.at[index, column] = value
        if 'modeValue' in out.columns:
            out.at[index, 'modeValue'] = None
        out.at[index, 'corrected'] = (str(out.at[index, 'corrected']) + ' C3').strip()
        out.at[index, 'reliability'] = 'corrected_drexler2025'
        out.at[index, 'flag'] = 'C3-resolved-drexler2025'
        out.at[index, 'flagReason'] = (
            f'Replaced filled-down Zenodo cell ({row.meanValue:.2f} kg, '
            f'p025 == p975) with stator_Cu * Uniform({r_lo:.2f}, {r_hi:.2f}) '
            f'from Drexler 2025 Fig. 30b (9 EESMs: 2.86-4.45 kg, mean 3.68 kg).')
        out.at[index, 'flagSource'] = DREXLER
        c3_changed += 1
    note('C3-eesm-rotor-winding-mass', c3_changed,
         f'replaced filled-down 10.88 kg via stator_Cu * Uniform({r_lo:.2f}, '
         f'{r_hi:.2f}), {size:,} draws (Drexler 2025)')

    # ---- C4 -------------------------------------------------------------
    new_rows = []
    for component in ('housing', 'gearBox', 'coolingSystem'):
        rows = out[(out.parameterCode == data.material_of_component) &
                   (out.componentKeyLevel2 == component)]
        for _, row in rows.iterrows():
            promoted = row.copy()
            promoted['parameterCode'] = data.component_of_product
            promoted['parameter'] = 'mass of component (kg) in product'
            # A component row names no material: the material belongs to the
            # m-c row, which stays where it is.
            for column in ('materialKeyLevel0', 'materialKeyLevel1',
                           'materialKeyLevel2', 'materialKeyLevel3',
                           'materialKeyLevel4', 'componentKeyLevel3'):
                if column in promoted.index:
                    promoted[column] = None
            promoted['corrected'] = 'C4'
            new_rows.append(promoted)
        # The housing m-c row names no material at all, and the description
        # says housing and cooling are one predominantly aluminium component.
        if component == 'housing':
            blank = ((out.parameterCode == data.material_of_component) &
                     (out.componentKeyLevel2 == 'housing') &
                     (out.materialKeyLevel1.isna()))
            out.loc[blank, 'materialKeyLevel0'] = 'non-ferrousMetals'
            out.loc[blank, 'materialKeyLevel1'] = 'AlAndAlAlloys'
            out.loc[blank, 'corrected'] = (
                out.loc[blank, 'corrected'] + ' C4').str.strip()
    if new_rows:
        out = pd.concat([out, pd.DataFrame(new_rows)], ignore_index=True)
    note('C4-components-without-c-p', len(new_rows),
         'c-p rows added for housing, gearBox, coolingSystem; housing material '
         'set to aluminium')

    # ---- C6 -------------------------------------------------------------
    # THE TORQUE RANGES COME FROM THE FLEET, not from the workbook.
    #
    # The consolidated description says torques per model are taken from the
    # EV Database. A later snapshot of that database (1438 models) says four
    # segments state a maximum the fleet does not contain -- C at 1100 Nm
    # against 600, A at 345 against 212 -- while several minima match to the
    # kilogram. So the lower bound was read from the database and the upper
    # bound was not.
    #
    # ⚠️ VEHICLE TOTAL, NOT PER MOTOR, and that is not a choice made here.
    # Testing both against the stated minima: the vehicle total matches in 4
    # of 11 segments, per-motor in 1 of 11, and segment JC matches the total
    # exactly at both ends, 220-770 Nm. The workbook is describing the whole
    # drive of a vehicle -- all its motors together -- and the masses agree:
    # Zenodo's stator lamination equals Drexler's per-machine mean times the
    # average number of motors in that segment, median ratio 1.08 across ten
    # segments. That is what the 1.5x offset always was.
    ranges = load_fleet_ranges(params)
    changed = 0
    for segment, (low, high, count) in ranges.items():
        mask = out.productKeyLevel3 == segment
        if not mask.any():
            continue
        out.loc[mask, 'torque_min'] = low
        out.loc[mask, 'torque_max'] = high
        out.loc[mask, 'torqueSource'] = f'EV Database, {count} models'
        changed += int(mask.sum())
    note('C6-torque-from-fleet', changed,
         'torque_min/max replaced with the observed p05-p95 range per '
         f'segment ({len(ranges)} segments)')

    # ---- C5 -------------------------------------------------------------
    mask = ((out.parameterCode == data.material_of_component) &
            (out.componentKeyLevel3 == 'conductiveBars'))
    out.loc[mask, 'materialKeyLevel0'] = 'non-ferrousMetals'
    out.loc[mask, 'materialKeyLevel1'] = 'AlAndAlAlloys'
    out.loc[mask, 'materialKeyLevel2'] = None
    out.loc[mask, 'corrected'] = (out.loc[mask, 'corrected'] + ' C5').str.strip()

    # Populate the blank IM+PM cast-Al rotor cage rows using Drexler 2025
    # (8 modern IMs: min 1.57, mean 2.26, max 3.83 kg) scaled gently by each
    # segment's rotor lamination stack relative to the IM+PM median, because
    # an IM+PM vehicle carries exactly one induction rotor.
    im_rotor_lams = out[(out.parameterCode == data.material_of_component) &
                        (out.componentKeyLevel1 == 'IMandPMElectricMotors') &
                        (out.componentKeyLevel3 == 'rotorSheetLaminationStack') &
                        out.meanValue.notna()].set_index('productKeyLevel3')['meanValue']
    im_lo, im_mean, im_hi = params.scenario.im_rotor_cage_al_kg
    c5_filled = 0
    if not im_rotor_lams.empty:
        ref_lam = float(im_rotor_lams.median())
        for index in out[mask].index:
            seg = out.at[index, 'productKeyLevel3']
            if seg not in im_rotor_lams.index:
                continue
            seg_scale = float(np.sqrt(float(im_rotor_lams.loc[seg]) / ref_lam))
            c5_rng = _rng(params.monte_carlo.seed, 'C5', seg)
            # Right-skewed lognormal matched to Drexler's mean and [min, max] 95% span.
            cage_draws, _ = _draw(
                im_mean * seg_scale, im_lo * seg_scale, im_hi * seg_scale,
                size, c5_rng, shape='lognormal', antithetic=True)
            summary = _summarise(cage_draws)
            summary.pop('clipped')
            summary.pop('clipped_share')
            for column, value in summary.items():
                if column in out.columns:
                    out.at[index, column] = value
            if 'modeValue' in out.columns:
                out.at[index, 'modeValue'] = None
            out.at[index, 'reliability'] = 'drexler2025_filled'
            out.at[index, 'flag'] = 'C5-drexler2025-al-cage'
            out.at[index, 'flagReason'] = (
                f'Populated blank IM+PM conductiveBars from Drexler 2025 '
                f'(8 IM cast-Al cages: {im_mean:.2f} kg [{im_lo:.2f}-{im_hi:.2f}]) '
                f'scaled by sqrt(rotor_lam / median_rotor_lam) = {seg_scale:.3f}.')
            out.at[index, 'flagSource'] = DREXLER
            c5_filled += 1
    note('C5-conductive-bars-material', int(mask.sum()),
         f'copper -> aluminium; populated {c5_filled} IM+PM rotor cages '
         f'(Drexler 2025 {im_mean:.2f} kg)')

    return out, pd.DataFrame(log)


# ========================================================== 6 TRAJECTORY
# ======================================================================

# Which floor and which rate a row follows, decided from the material it is
# made of and the component it sits in. Written as a function rather than a
# lookup so that the reasoning is visible: a shaft and a lamination stack are
# both steel and they do not change for the same reasons.
# ⚠️ THE MOTOR "TYPES" ARE DRIVE CONFIGURATIONS, NOT SINGLE MACHINES.
#
# Established 2026-09-18, from Matthias's rule and confirmed in the data: in a
# two-motor car one machine is a permanent-magnet machine, used all the time,
# and the second is an induction machine added when more power and torque are
# wanted. It is the Tesla layout and the dataset carries it directly --
# `IMandPMElectricMotors` is a CONFIGURATION, not a machine.
#
# The magnets prove it. Per vehicle, segment D:
#
#     PMElectricMotors        2.78 kg of magnet over an average of 1.44
#                             motors  ->  1.93 kg per machine
#     IMandPMElectricMotors   2.06 kg of magnet in a TWO-motor car
#
# A two-motor car carries LESS magnet than the single-motor category, and
# almost exactly one magnet rotor's worth: 2.06 / 1.93 = 1.07. Segments JC and
# JD give 0.86 and 0.89. So in every case the induction machine of the pair
# contributes no magnet at all, which is the whole point of pairing them.
#
# WHAT THIS MEANS FOR THE TRAJECTORY. A shift towards all-wheel drive does not
# multiply the magnet demand -- it adds iron and copper and leaves the magnet
# where it was. Any scenario that moves the fleet between these categories has
# to move whole configurations, not scale one machine.
MOTOR_CONFIGURATION = {
    'PMElectricMotors': 'one or more permanent-magnet machines',
    'EESMElectricMotors': 'externally excited, no magnet',
    'IMandPMElectricMotors': 'one permanent-magnet machine plus one induction '
                             'machine, the second added for power and torque',
}


def material_class(row) -> str:
    """The trajectory class of one row: lamination, copper, magnet, steel, aluminium."""
    sub = str(row.get('componentKeyLevel3') or '')
    material = str(row.get('materialKeyLevel1') or '')
    component = str(row.get('componentKeyLevel2') or '')

    if 'LaminationStack' in sub:
        return 'lamination'
    if material == 'rareEarthMetalsAndAlloys':
        return 'magnet'
    if material == 'CuAndCuAlloys':
        return 'copper'
    if material == 'AlAndAlAlloys':
        return 'aluminium'
    if material == 'steelAndSteelAlloys':
        return 'steel'
    # A component row names no material. It follows whatever dominates it.
    if component in ('housing', 'coolingSystem'):
        return 'aluminium'
    if component == 'gearBox':
        return 'steel'
    if component == 'stator':
        return 'lamination'
    if component == 'rotor':
        return 'steel'
    return 'steel'


def factor(year: int, klass: str, params: Params) -> float:
    """
    The mass at `year` as a share of the base-year mass.

        m(t) / m(2020) = floor + (1 - floor) * exp(-k (t - 2020))
        k = initial_rate / (1 - floor)

    `k` is set so the INITIAL SLOPE equals the measured annual rate: at
    t = base_year the derivative is -initial_rate, which is what Drexler
    observed. The floor is what stops it continuing forever.

    ⚠️ BEFORE THE BASE YEAR A DIFFERENT RULE APPLIES. This curve reversed is an
    exploding exponential -- at -7.6%/yr it makes a 2010 stator three times a
    2020 one, which no 2010 motor was. The measured rate is the rate DURING
    the hairpin transition, not a constant of nature, so the backcast uses its
    own slower constant rate:

        m(t) = m(2020) * (1 + backcast_rate) ** (2020 - t)

    Both directions are constructed. Neither is a reading.
    """
    scenario = params.scenario
    if year < scenario.base_year:
        rate = scenario.backcast_rate[klass]
        return float((1.0 + rate) ** (scenario.base_year - year))

    floor = scenario.floor[klass]
    rate = scenario.initial_rate[klass]
    if floor >= 1.0:
        return 1.0
    k = rate / (1.0 - floor)
    return floor + (1.0 - floor) * float(np.exp(-k * (year - scenario.base_year)))


def _year_basis(year: int, params: Params) -> str:
    """
    Whether a modelled year is directly read from the primary composition source
    (`measured`, i.e., 2020 where `factor == 1.0`), `backcast` (< base_year),
    or `projected` (> base_year).
    """
    if params.data.year_is_primary_measured(year):
        return 'measured'
    return 'backcast' if year < params.scenario.base_year else 'projected'


def _voltage_scale(component, klass: str, copper_factor: float) -> float:
    """
    Voltage-class scaling factor for one (component, materialClass) pair.

    Only stator copper windings scale with the DC-link voltage on radial
    machines (EESM rotor field windings sit on a separate excitation circuit).
    On spec machines (no component level), the copper share scales as stator
    copper. Shared by `composition_by_torque`, `write_draws`, and
    `export_stock_and_flow` so the three outputs cannot diverge.
    """
    if klass != 'copper':
        return 1.0
    no_component = (component is None
                    or (isinstance(component, float) and np.isnan(component))
                    or str(component).strip() == '')
    if no_component:
        return float(copper_factor)
    return float(copper_factor) if str(component) == 'stator' else 1.0


def _uses_voltage_scaling(component, klass: str) -> bool:
    """Whether (component, materialClass) scales with the DC-link voltage."""
    if klass != 'copper':
        return False
    no_component = (component is None
                    or (isinstance(component, float) and np.isnan(component))
                    or str(component).strip() == '')
    return True if no_component else (str(component) == 'stator')


def epistemic_scales(params: Params) -> dict:
    """
    100% exact per-draw factored epistemic multipliers for all years, voltages,
    and grain-boundary-diffusion (GBD) magnet transitions.

    Every draw index `d in [0, draws)` represents one coherent epistemic world
    shared across the entire European fleet (preventing false 1/sqrt(N)
    epistemic collapse and deterministic-scalar variance erasure).

    When `params.scenario.use_epistemic_draws` is False, every array collapses
    to exact deterministic scalars matching `factor()` and `copper_mass` so
    deterministic-scale models (M0/M1) can be compared cleanly against M5.
    """
    from src.params_schema import years_wanted

    draws = params.monte_carlo.draws
    seed = params.monte_carlo.seed
    years = np.array(years_wanted(params.run.years), dtype=int)
    voltages = np.array(sorted(params.scenario.copper_mass.keys()), dtype=int)
    base_year = int(params.scenario.base_year)
    use_epi = bool(params.scenario.use_epistemic_draws)

    year_scales: dict[str, np.ndarray] = {}
    floor_draws: dict[str, np.ndarray] = {}
    rate_draws: dict[str, np.ndarray] = {}
    backcast_draws: dict[str, np.ndarray] = {}

    dt_fwd = np.maximum(0, years - base_year).astype(np.float64)
    dt_bwd = np.maximum(0, base_year - years).astype(np.float64)
    is_past = years < base_year

    for klass in params.scenario.floor:
        if use_epi:
            f_lo, f_md, f_hi = params.scenario.floor_epistemic[klass]
            r_lo, r_md, r_hi = params.scenario.initial_rate_epistemic[klass]
            b_lo, b_md, b_hi = params.scenario.backcast_rate_epistemic[klass]
            fl = _rng(seed, 'epistemic_floor', klass).triangular(
                f_lo, f_md, f_hi, draws)
            rt = _rng(seed, 'epistemic_rate', klass).triangular(
                r_lo, r_md, r_hi, draws)
            bc = _rng(seed, 'epistemic_backcast', klass).triangular(
                b_lo, b_md, b_hi, draws)
        else:
            fl = np.full(draws, float(params.scenario.floor[klass]), dtype=np.float64)
            rt = np.full(draws, float(params.scenario.initial_rate[klass]), dtype=np.float64)
            bc = np.full(draws, float(params.scenario.backcast_rate[klass]), dtype=np.float64)

        floor_draws[klass] = fl
        rate_draws[klass] = rt
        backcast_draws[klass] = bc

        k = np.where(fl < 1.0, rt / np.maximum(1.0 - fl, 1e-12), 0.0)
        mat = fl[:, None] + (1.0 - fl[:, None]) * np.exp(-k[:, None] * dt_fwd[None, :])
        if np.any(is_past):
            mat[:, is_past] = (1.0 + bc[:, None]) ** dt_bwd[None, is_past]
        # Exact identity at the measured base year.
        base_mask = (years == base_year)
        if np.any(base_mask):
            mat[:, base_mask] = 1.0
        year_scales[klass] = mat

    # Voltage copper scaling: 400 V = 1.0 exact, 800 V sampled epistemically,
    # 1000 V derived per draw via the voltage power law so 1000 V < 800 V < 400 V.
    volt_copper = np.ones((draws, len(voltages)), dtype=np.float64)
    if use_epi:
        c_lo, c_md, c_hi = params.scenario.copper_800v_epistemic
        k800 = _rng(seed, 'epistemic_voltage', 'copper_800v').triangular(
            c_lo, c_md, c_hi, draws)
        k1000 = np.clip(k800 ** (np.log(2.5) / np.log(2.0)), 1e-6, 1.0)
    else:
        k800 = np.full(draws, float(params.scenario.copper_mass.get(800, 0.667)),
                       dtype=np.float64)
        k1000 = np.full(draws, float(params.scenario.copper_mass.get(1000, 0.585)),
                        dtype=np.float64)
    for vi, v in enumerate(voltages):
        if v == params.scenario.base_voltage:
            volt_copper[:, vi] = 1.0
        elif v == 800:
            volt_copper[:, vi] = k800
        elif v == 1000:
            volt_copper[:, vi] = k1000
        else:
            volt_copper[:, vi] = float(params.scenario.copper_mass[v])

    # Logistic GBD fleet penetration g(d, y) in [0, 1].
    if params.scenario.magnet_stoichiometry_mode == 'stoichiometric_gbd':
        m_lo, m_hi = params.scenario.gbd_midpoint_year_bounds
        s_lo, s_hi = params.scenario.gbd_steepness_bounds
        if use_epi:
            gbd_mid = _rng(seed, 'epistemic_gbd', 'midpoint').uniform(m_lo, m_hi, draws)
            gbd_k = _rng(seed, 'epistemic_gbd', 'steepness').uniform(s_lo, s_hi, draws)
        else:
            gbd_mid = np.full(draws, 0.5 * (m_lo + m_hi), dtype=np.float64)
            gbd_k = np.full(draws, 0.5 * (s_lo + s_hi), dtype=np.float64)
        logits = np.clip(-gbd_k[:, None] * (years[None, :] - gbd_mid[:, None]), -60.0, 60.0)
        gbd_adoption = 1.0 / (1.0 + np.exp(logits))
    else:
        gbd_mid = np.full(draws, np.nan, dtype=np.float64)
        gbd_k = np.full(draws, 0.0, dtype=np.float64)
        gbd_adoption = np.zeros((draws, len(years)), dtype=np.float64)

    return {
        'years': years,
        'voltages': voltages,
        'year_scales': year_scales,
        'voltage_copper': volt_copper,
        'gbd_adoption': gbd_adoption,
        'floor_draws': floor_draws,
        'rate_draws': rate_draws,
        'backcast_draws': backcast_draws,
        'k800_draws': k800,
        'gbd_mid_draws': gbd_mid,
        'gbd_k_draws': gbd_k,
    }


def _exact_quantiles_2d(arr: np.ndarray,
                        qs: tuple[float, ...] = (0.025, 0.50, 0.975),
                        ) -> tuple[np.ndarray, ...]:
    """
    Exact linear-interpolated quantiles along axis=0 matching `np.percentile`
    to machine precision using `np.partition` (O(N), releases the GIL).
    """
    n = arr.shape[0]
    specs = []
    idx_set = set()
    for q in qs:
        pos = q * (n - 1)
        lo = int(np.floor(pos))
        hi = min(n - 1, lo + 1)
        frac = pos - lo
        specs.append((lo, hi, frac))
        idx_set.add(lo)
        idx_set.add(hi)
    part = np.partition(arr, sorted(idx_set), axis=0)
    out = []
    for lo, hi, frac in specs:
        if lo == hi or frac == 0.0:
            out.append(part[lo].astype(np.float64))
        else:
            out.append(((1.0 - frac) * part[lo].astype(np.float64)
                        + frac * part[hi].astype(np.float64)))
    return tuple(out)


def _summarise_scaled_2d(base: np.ndarray,
                         scale_matrix: np.ndarray,
                         volt_vec: np.ndarray | None = None,
                         compute_std: bool = False,
                         ) -> tuple[np.ndarray, np.ndarray, np.ndarray,
                                    np.ndarray, np.ndarray | None]:
    """
    Exact 200,000-draw summary of `base(draws, M) * scale_matrix(draws, Y) [* volt_vec(draws)]`.

    Returns `(means, medians, p025s, p975s, stds)` each shaped `(Y, M)`.
    Uses fast scalar scaling on constant-scale columns (e.g. base year 2020 or
    deterministic-scale runs) and threaded `np.partition` on stochastic columns.
    """
    base_f32 = np.asarray(base, dtype=np.float32)
    n_draws, n_cols = base_f32.shape
    n_years = scale_matrix.shape[1]

    # Pre-compute base statistics once for any constant-scale year column.
    base_mean = base_f32.mean(axis=0, dtype=np.float64)
    base_p025, base_med, base_p975 = _exact_quantiles_2d(base_f32)
    base_std = base_f32.std(axis=0, ddof=1, dtype=np.float64) if compute_std else None

    v_f32 = None if volt_vec is None else np.asarray(volt_vec, dtype=np.float32)
    v_const = (v_f32 is None) or bool(np.all(v_f32 == v_f32[0]))

    def _one_year(yi: int):
        s_col = scale_matrix[:, yi]
        if v_const and bool(np.all(s_col == s_col[0])):
            sc = float(s_col[0]) * (1.0 if v_f32 is None else float(v_f32[0]))
            return (base_mean * sc, base_med * sc, base_p025 * sc,
                    base_p975 * sc, (None if base_std is None else base_std * sc))
        s = np.asarray(s_col, dtype=np.float32)
        if v_f32 is not None:
            s = s * v_f32
        x = base_f32 * s[:, None]
        mean_y = x.mean(axis=0, dtype=np.float64)
        q025, q50, q975 = _exact_quantiles_2d(x)
        std_y = x.std(axis=0, ddof=1, dtype=np.float64) if compute_std else None
        return mean_y, q50, q025, q975, std_y

    workers = min(8, os.cpu_count() or 4, max(1, n_years))
    if workers > 1 and n_years > 1:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_one_year, range(n_years)))
    else:
        results = [_one_year(yi) for yi in range(n_years)]

    means = np.vstack([r[0] for r in results])
    medians = np.vstack([r[1] for r in results])
    p025s = np.vstack([r[2] for r in results])
    p975s = np.vstack([r[3] for r in results])
    stds = (np.vstack([r[4] for r in results]) if compute_std else None)
    return means, medians, p025s, p975s, stds


def trajectory(frame: pd.DataFrame, params: Params) -> pd.DataFrame:
    """
    The composition for every year `run.years` asks for, and every voltage
    class in `scenario.copper_mass`.

    ⚠️ ONE OF THESE YEARS IS READ FROM A SOURCE. The rest is this function.
    Every row carries `yearBasis` -- measured, projected or backcast -- so that
    no figure can draw a measured and a constructed value in one colour without
    the code having had the chance to notice.

    THE UNCERTAINTY IS THE BASE YEAR'S, SCALED. It is not widened with distance
    from the measurement, which would be inventing a second uncertainty on top
    of the first and dressing a modelling choice as a statistical one. What a
    2070 value is uncertain about is whether the mechanism is right, and that
    is not a confidence interval -- it is `scenario.floor`, and it is tested by
    changing it.

    VOLTAGE ACTS ON COPPER ONLY, and directly on its MASS. Nothing else in the
    machine changes with the DC link voltage in this model -- which is a known
    omission, because insulation grows with voltage and is not carried here.
    """
    from src.params_schema import years_wanted

    years = years_wanted(params.run.years)
    value_columns = [c for c in ('meanValue', 'medianValue', 'modeValue',
                                 'STD', 'p025', 'p975') if c in frame.columns]

    base = frame.copy()
    # Computed once. Doing it per year and per voltage class was the same
    # answer 39 times over.
    base['materialClass'] = [material_class(row) for _, row in base.iterrows()]

    # ⚠️ TORQUE IS THE EXPLANATORY VARIABLE, and it was in the workbook all
    # along -- `torque_min` and `torque_max`, columns 42 and 43. Not using it
    # is what made every earlier figure unreadable: mass plotted against the
    # year shows the spread between vehicle SEGMENTS, which is size, and hides
    # the only thing being modelled, which is mass per unit of torque.
    base['torque'] = (base.torque_min + base.torque_max) / 2.0
    base['torqueSpan'] = base.torque_max - base.torque_min

    out = []
    for volts, copper_factor in params.scenario.copper_mass.items():
        for year in years:
            block = base.copy()
            block['productionYear'] = year
            block['voltageClass'] = volts
            factors = block.materialClass.map(
                lambda klass: factor(year, klass, params))
            # ⚠️ ONLY THE STATOR WINDING SCALES WITH THE DC LINK VOLTAGE.
            # The first version scaled every copper row, which quietly
            # included the EESM ROTOR winding -- and that winding is fed
            # through slip rings from a separate excitation circuit, not from
            # the DC link. Raising the traction voltage from 400 V to 800 V
            # does not change the field winding's current at all, so its
            # copper must not move with it.
            scales = ((block.materialClass == 'copper') &
                      (block.componentKeyLevel2 == 'stator'))
            factors = factors * np.where(scales, copper_factor, 1.0)
            block['trajectoryFactor'] = factors
            for column in value_columns:
                block[column] = block[column] * factors
            # The figure that matters: kg per Nm. A mass without its torque is
            # not comparable to anything.
            block['massPerTorque'] = block.meanValue / block.torque
            block['yearIsMeasured'] = params.data.year_is_primary_measured(year)
            block['yearHasComposition'] = params.data.year_has_composition(year)
            block['yearBasis'] = _year_basis(year, params)
            out.append(block)

    return pd.concat(out, ignore_index=True)



# ============================================================= 7 FIGURES
# ======================================================================
# USWDS / Tol colorblind-safe master palette (all 7 colors mutually separated
# by >= 23.7 normal CAM02-UCS and >= 12.7 protan/deutan/tritan CAM02-UCS);
# secondary raw materials ordered first.
USWDS_BLUE = '#005EA2'
USWDS_VERMILION = '#B50909'
USWDS_VIOLET = '#882255'
USWDS_GREEN = '#2E6B3E'
USWDS_TEAL = '#2E6B3E'
USWDS_ORANGE = '#D9A520'
USWDS_ROSE = '#CC79A7'
USWDS_CHARCOAL = '#1B1B1B'
USWDS_SLATE = '#565C65'
INK = '#222222'

MATERIAL_COLOUR = {
    'magnet': USWDS_VIOLET,
    'copper': USWDS_VERMILION,
    'lamination': USWDS_BLUE,
    'steel': USWDS_CHARCOAL,
    'aluminium': USWDS_ORANGE,
}
MATERIAL_LABEL = {
    'magnet': 'Permanent magnet',
    'copper': 'Copper',
    'lamination': 'Electrical steel',
    'steel': 'Structural steel',
    'aluminium': 'Aluminium',
}

MOTOR_LABEL = {
    'PMElectricMotors': 'Permanent-magnet',
    'PMaSynRMElectricMotors': 'Magnet-reduced reluctance',
    'IMandPMElectricMotors': 'Induction + permanent-magnet',
    'IMElectricMotors': 'Pure induction',
    'EESMElectricMotors': 'Externally excited',
    'axialFluxPMElectricMotors': 'Axial-flux',
    'dualRotorRadialPMElectricMotors': 'Dual-rotor radial',
}

MOTOR_COLOURS = {
    'PMElectricMotors': USWDS_BLUE,
    'PMaSynRMElectricMotors': USWDS_VIOLET,
    'IMandPMElectricMotors': USWDS_GREEN,
    'IMElectricMotors': USWDS_CHARCOAL,
    'EESMElectricMotors': USWDS_ORANGE,
    'axialFluxPMElectricMotors': USWDS_ROSE,
    'dualRotorRadialPMElectricMotors': USWDS_VERMILION,
}

GRADE_COLOURS = {
    'SH': USWDS_GREEN,
    'UH': USWDS_ORANGE,
    'EH': USWDS_VERMILION,
    'H': USWDS_ROSE,
    'M': USWDS_BLUE,
    'N': USWDS_CHARCOAL,
    'AH': USWDS_VIOLET,
}


def _swiss_formatter():
    """Format non-year numeric axis ticks with Swiss thousands apostrophe (1'000)."""
    from matplotlib.ticker import FuncFormatter

    def _fmt(val, _pos):
        if not np.isfinite(val):
            return ''
        if abs(val - round(val)) < 1e-6:
            iv = int(round(val))
            return f"{iv:,}".replace(",", "'") if abs(iv) >= 1000 else str(iv)
        if abs(val) >= 1000:
            return f"{val:,.1f}".replace(",", "'")
        return f"{val:g}"

    return FuncFormatter(_fmt)


def _configure_matplotlib():
    """Apply house style: Luciole font (with fallback), regular titles, no grid."""
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Luciole', 'DejaVu Sans', 'Arial'],
        'axes.titlesize': 11,
        'axes.titleweight': 'normal',
        'axes.labelsize': 9.5,
        'xtick.labelsize': 9,
        'ytick.labelsize': 9,
        'legend.fontsize': 9,
        'figure.titlesize': 11.5,
        'figure.titleweight': 'normal',
        'axes.grid': False,
        'axes.spines.top': False,
        'axes.spines.right': False,
    })
    return plt


def _mark_measured(axis, params, years):
    """
    Shade ONLY the years covered by COMPOSITION sources (2018-2023: Drexler
    2025 + Zenodo 2020) and mark the base year (2020).

    Previously used all `declared('data')` sources including the EV Database
    (2011-2026), which provides torque ranges rather than material composition.
    """
    comp_windows = [
        entry.get('covers') for entry in params.data.declared('data').values()
        if entry.get('covers')
        and entry.get('reads') in params.data.composition_readers
    ]
    if comp_windows:
        first = min(window[0] for window in comp_windows)
        last = max(window[1] for window in comp_windows)
        axis.axvspan(first, last, color=USWDS_SLATE, alpha=0.12, zorder=0, lw=0)
    axis.axvline(params.scenario.base_year, color=USWDS_SLATE, lw=1.0,
                 ls='--', alpha=0.65, zorder=1)


def figure_factors(params, out_path: str, current: pd.DataFrame = None) -> str:
    """Active material mass against torque for the three fitted radial configurations."""
    plt = _configure_matplotlib()

    if current is None:
        raise ValueError('figure_factors needs the current composition')

    columns = [
        ('Stator electrical steel', 'lamination',
         lambda f: f.componentKeyLevel3 == 'statorSheetLaminationStack'),
        ('Stator copper winding', 'copper',
         lambda f: ((f.componentKeyLevel2 == 'stator') &
                    (f.componentKeyLevel3 == 'windings'))),
        ('Rotor electrical steel', 'lamination',
         lambda f: f.componentKeyLevel3 == 'rotorSheetLaminationStack'),
    ]
    show_years = [params.scenario.base_year, 2040, 2070]
    shades = [USWDS_BLUE, USWDS_ORANGE, USWDS_VIOLET]
    REFERENCE_TORQUE = 500.0

    base = current[(current.voltageClass == params.scenario.base_voltage) &
                   (current.productionYear == params.scenario.base_year) &
                   (current.parameterCode == params.data.material_of_component)]
    motors = [m for m in params.run.motors if m in set(base.componentKeyLevel1)]

    figure, axes = plt.subplots(len(motors), len(columns),
                                figsize=(9.6, 6.6), squeeze=False)

    for row_index, motor in enumerate(motors):
        for column_index, (title, klass, picker) in enumerate(columns):
            axis = axes[row_index][column_index]

            block = base[(base.componentKeyLevel1 == motor) & picker(base) &
                         base.torque_min.notna() & base.meanValue.notna()].copy()
            if block.empty:
                axis.text(0.5, 0.5, 'No data', ha='center', va='center',
                          transform=axis.transAxes, fontsize=9, color=INK)
                axis.set_xticks([])
                axis.set_yticks([])
                continue
            block['torque'] = (block.torque_min + block.torque_max) / 2.0

            slope, intercept = np.polyfit(block.torque, block.meanValue, 1)
            span = np.linspace(0, block.torque.max() * 1.06, 40)

            for colour_year, year in zip(shades, show_years):
                scale = (factor(year, klass, params) /
                         factor(params.scenario.base_year, klass, params))
                axis.plot(span, (intercept + slope * span) * scale, lw=2.0,
                          color=colour_year,
                          label=str(year) if column_index == 0 and row_index == 0
                          else None)

            axis.plot(block.torque, block.meanValue, 'o', ms=4.5, mfc='white',
                      mec=USWDS_BLUE, mew=1.2, ls='none', zorder=6,
                      label='Segment data (2020)'
                      if column_index == 0 and row_index == 0 else None)
            at_reference = intercept + slope * REFERENCE_TORQUE
            axis.plot([REFERENCE_TORQUE], [at_reference], marker='*', ms=9,
                      color=USWDS_VERMILION, ls='none', zorder=8,
                      label='500 Nm reference'
                      if column_index == 0 and row_index == 0 else None)
            axis.annotate(f'{at_reference:.1f} kg at 500 Nm\n(n={len(block)})',
                          xy=(0.04, 0.94), xycoords='axes fraction',
                          fontsize=8.2, color=INK, va='top')

            if row_index == 0:
                axis.set_title(title, fontsize=11, weight='normal')
            if row_index == len(motors) - 1:
                axis.set_xlabel('Vehicle torque (Nm)', fontsize=9.2)
            if column_index == 0:
                short_motor = {
                    'PMElectricMotors': 'Permanent-magnet',
                    'EESMElectricMotors': 'Externally excited',
                    'IMandPMElectricMotors': 'Induction +\npermanent-magnet',
                }.get(motor, MOTOR_LABEL.get(motor, motor))
                axis.set_ylabel(f'{short_motor}\nMass (kg/vehicle)', fontsize=9.2)
            y_top = max(float(block.meanValue.max()),
                        float((intercept + slope * span[-1])), at_reference) * 1.18
            axis.set_ylim(0, y_top)
            axis.set_xlim(0, span[-1] * 1.03)
            axis.xaxis.set_major_formatter(_swiss_formatter())

    handles, labels = axes[0][0].get_legend_handles_labels()
    figure.legend(handles, labels, loc='lower center', ncol=5, fontsize=9.0,
                  frameon=False, bbox_to_anchor=(0.5, 0.03))
    figure.text(0.5, 0.006,
                'Projection curves nearly coincide and lie on top of one another at low torque.',
                ha='center', va='bottom', fontsize=8.2, color=INK)
    figure.suptitle(
        'Active material mass per vehicle against torque by drive configuration and year',
        fontsize=11.5, weight='normal', y=0.98)
    figure.tight_layout(rect=(0, 0.08, 1, 0.94))
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


def figure_motor_mass(frame: pd.DataFrame, params, out_path: str) -> str:
    """Stacked material composition per vehicle over time (segment D, 400 V)."""
    plt = _configure_matplotlib()

    segment = 'D'
    rows = frame[(frame.productKeyLevel3 == segment) &
                 (frame.voltageClass == params.scenario.base_voltage) &
                 (frame.parameterCode == params.data.material_of_component) &
                 (frame.productionYear >= params.scenario.base_year)]
    motors = [m for m in params.run.motors if m in set(rows.componentKeyLevel1)]
    if not motors:
        motors = sorted(set(rows.componentKeyLevel1))

    figure, axes = plt.subplots(1, len(motors), figsize=(9.6, 5.4),
                                sharey=True, squeeze=False)
    axes = axes[0]

    for axis, motor in zip(axes, motors):
        block = rows[rows.componentKeyLevel1 == motor]
        pivot = block.pivot_table(index='productionYear', columns='materialClass',
                                  values='meanValue', aggfunc='sum').fillna(0.0)
        order = [k for k in MATERIAL_COLOUR if k in pivot.columns]
        axis.stackplot(pivot.index, *[pivot[k] for k in order],
                       colors=[MATERIAL_COLOUR[k] for k in order],
                       labels=[MATERIAL_LABEL[k] for k in order], alpha=0.88)

        first, last = pivot.sum(axis=1).iloc[0], pivot.sum(axis=1).iloc[-1]
        axis.annotate(f'{first:.0f} kg', xy=(pivot.index[0], first),
                      xytext=(4, 6), textcoords='offset points',
                      fontsize=9.0, color=INK)
        axis.annotate(f'{last:.0f} kg ({last / first - 1:+.0%})',
                      xy=(pivot.index[-1], last), xytext=(-4, 9),
                      textcoords='offset points', ha='right', va='bottom',
                      fontsize=9.0, color=INK)

        axis.set_title(MOTOR_LABEL.get(motor, motor), fontsize=11, weight='normal')
        axis.set_xlabel('Production year', fontsize=9.2)

    axes[0].set_ylabel(f'Mass per vehicle, segment {segment} (kg)', fontsize=9.2)
    axes[0].set_ylim(bottom=0, top=axes[0].get_ylim()[1] * 1.15)
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc='lower center', ncol=5, fontsize=9.0,
                  frameon=False, bbox_to_anchor=(0.5, 0.01))
    figure.suptitle(
        f'Motor material composition per vehicle over time (segment {segment}, '
        f'{params.scenario.base_voltage} V)',
        fontsize=11.5, weight='normal', y=0.98)
    figure.tight_layout(rect=(0, 0.08, 1, 0.93))
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


def figure_critical(frame: pd.DataFrame, params, out_path: str) -> str:
    """Permanent magnet and copper mass by voltage class (segment C)."""
    plt = _configure_matplotlib()
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    rows = frame[(frame.productKeyLevel3 == 'C') &
                 (frame.parameterCode == params.data.material_of_component) &
                 (frame.productionYear >= params.scenario.base_year)]
    figure, axes = plt.subplots(1, 2, figsize=(9.6, 5.4))

    # ---- permanent magnet first (secondary raw materials priority) --------
    axis = axes[0]
    magnet = rows[(rows.materialClass == 'magnet') &
                  (rows.voltageClass == params.scenario.base_voltage)]
    mag_palette = {
        'PMElectricMotors': USWDS_VIOLET,
        'IMandPMElectricMotors': USWDS_GREEN,
    }
    mag_max = 0.0
    for motor, group in magnet.groupby('componentKeyLevel1'):
        series = group.groupby('productionYear')['meanValue'].sum()
        if series.sum() == 0:
            continue
        mag_max = max(mag_max, float(series.max()))
        axis.plot(series.index, series.values, lw=2.0,
                  color=mag_palette.get(motor, USWDS_VIOLET),
                  label=f'{MOTOR_LABEL.get(motor, motor)} (magnet)')
    _mark_measured(axis, params, sorted(set(rows.productionYear)))
    axis.set_title('Permanent magnet mass (segment C)',
                   fontsize=11, weight='normal', pad=10)
    axis.set_ylim(0, max(mag_max * 1.18, 0.5))
    axis.set_ylabel('Mass per vehicle (kg)', fontsize=9.2)
    axis.set_xlabel('Production year', fontsize=9.2)

    # ---- copper by voltage class -----------------------------------------
    axis = axes[1]
    copper = rows[(rows.materialClass == 'copper') &
                  (rows.componentKeyLevel1 == 'PMElectricMotors')]
    shades = {400: USWDS_VERMILION, 800: USWDS_ORANGE, 1000: USWDS_BLUE}
    cu_max = 0.0
    for volts, group in copper.groupby('voltageClass'):
        series = group.groupby('productionYear')['meanValue'].sum()
        cu_max = max(cu_max, float(series.max()))
        ratio = params.scenario.copper_mass[volts]
        v_txt = "1'000" if volts == 1000 else str(volts)
        axis.plot(series.index, series.values, lw=2.0,
                  color=shades.get(volts, USWDS_VERMILION),
                  label=f'{v_txt} V copper ({ratio:.0%} of 400 V)')
    _mark_measured(axis, params, sorted(set(rows.productionYear)))
    axis.set_title('Copper mass by voltage (segment C)',
                   fontsize=11, weight='normal', pad=10)
    axis.set_ylim(0, max(cu_max * 1.18, 1.0))
    axis.set_ylabel('Mass per vehicle (kg)', fontsize=9.2)
    axis.set_xlabel('Production year', fontsize=9.2)

    h0, l0 = axes[0].get_legend_handles_labels()
    h1, l1 = axes[1].get_legend_handles_labels()
    extra_h = [
        Patch(facecolor=USWDS_SLATE, alpha=0.14, edgecolor='none'),
        Line2D([0], [0], color=USWDS_SLATE, lw=1.0, ls='--', alpha=0.65),
    ]
    extra_l = ['2018-2023 source window', '2020 base year']
    figure.legend(h0 + h1 + extra_h, l0 + l1 + extra_l,
                  loc='lower center', ncol=3, fontsize=9.0,
                  frameon=False, bbox_to_anchor=(0.5, 0.01))
    figure.suptitle(
        'Permanent magnet and copper mass per vehicle over time (segment C)',
        fontsize=11.5, weight='normal', y=0.98)
    figure.tight_layout(rect=(0, 0.13, 1, 0.93), w_pad=2.2)
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


def _regression_band(block: pd.DataFrame, params, span, draws: int = 0,
                     motor: str = ''):
    """
    Motor-total regression band from correlated PCG64DXSM draws and Bayesian
    bootstrap weights over vehicle segments.
    """
    draws = draws or params.monte_carlo.draws
    rho = params.monte_carlo.within_motor_correlation
    shape = params.monte_carlo.interval_shape
    seed = params.monte_carlo.seed

    torques = np.sort(block.torque.unique())
    n_seg = len(torques)
    totals = np.zeros((draws, n_seg), dtype=np.float64)
    motor_shock = _rng(seed, 'topo_shock', motor).standard_normal((draws, n_seg))
    weights = _bayesian_bootstrap_weights(
        draws, n_seg, _rng(seed, 'topo_weights', motor))

    for index, torque in enumerate(torques):
        rows = block[block.torque == torque]
        seg_shock = motor_shock[:, index]
        for row_idx, (_, row) in enumerate(rows.iterrows()):
            if pd.isna(row.p025) or pd.isna(row.p975) or row.p975 == row.p025:
                totals[:, index] += float(row.meanValue)
                continue
            comp_rng = _rng(seed, 'topo_comp', motor, index, row_idx)
            values, _ = _draw(row.meanValue, row.p025, row.p975, draws,
                              comp_rng, correlated_with=seg_shock,
                              correlation=rho, shape=shape)
            totals[:, index] += values

    t_bar = (weights * torques[None, :]).sum(axis=1)
    y_bar = (weights * totals).sum(axis=1)
    dt = torques[None, :] - t_bar[:, None]
    dy = totals - y_bar[:, None]
    b1 = (weights * dt * dy).sum(axis=1) / (weights * dt * dt).sum(axis=1)
    b0 = y_bar - b1 * t_bar
    lines = np.maximum(0.0, b0[:, None] + b1[:, None] * span[None, :])

    return (np.median(lines, axis=0),
            np.percentile(lines, 20.0, axis=0),
            np.percentile(lines, 80.0, axis=0),
            np.percentile(lines, 2.5, axis=0),
            np.percentile(lines, 97.5, axis=0),
            torques, totals.mean(axis=0))


def figure_topologies(current: pd.DataFrame, params, out_path: str) -> str:
    """Published bare-motor masses against shaft torque (gearbox excluded)."""
    plt = _configure_matplotlib()

    base = current[(current.voltageClass == params.scenario.base_voltage) &
                   (current.productionYear == params.scenario.base_year) &
                   (current.parameterCode == params.data.material_of_component) &
                   (current.componentKeyLevel2 != 'gearBox')]

    figure, axes = plt.subplots(1, 2, figsize=(9.8, 6.0))
    styles = {
        'axialFluxPM': ('*', USWDS_ROSE, 'Axial-flux'),
        'axialFluxPM in-wheel': ('P', USWDS_ROSE, 'In-wheel axial-flux'),
        'dualRotorRadialPM': ('^', USWDS_VERMILION, 'Dual-rotor radial'),
        'pmaSynRM': ('D', USWDS_VIOLET, 'Reluctance teardown'),
        'inductionAlCage': ('s', USWDS_CHARCOAL, 'Pure induction'),
    }
    limit = 0.0

    for axis_index, axis in enumerate(axes):
        for motor in params.run.motors:
            block = base[base.componentKeyLevel1 == motor].dropna(
                subset=['meanValue', 'torque_min']).copy()
            if block.empty:
                continue
            block['torque'] = (block.torque_min + block.torque_max) / 2.0
            low_t, high_t = block.torque.min(), block.torque.max()
            limit = max(limit, high_t)
            span = np.linspace(low_t * 0.9, high_t, 40)
            median, p20, p80, low, high, torques, means = _regression_band(
                block, params, span, motor=motor)
            colour = MOTOR_COLOURS.get(motor, USWDS_BLUE)
            axis.fill_between(span, low, high, color=colour, alpha=0.14, lw=0)
            axis.fill_between(span, p20, p80, color=colour, alpha=0.22, lw=0)
            axis.plot(span, median, lw=2.0, color=colour,
                      label=(MOTOR_LABEL.get(motor, motor)
                             if axis_index == 0 else None))
            axis.plot(torques, means, 'o', ms=4.5, mfc='white', mec=colour,
                      mew=1.2, ls='none')

        for topology, group in machines().groupby('topology'):
            marker, colour, label = styles.get(topology, ('s', USWDS_CHARCOAL, topology))
            for certain, part in group.groupby('scope_certain'):
                axis.plot(part.torque_shaft, part.mass_kg, marker, ms=8.5,
                          color=colour if certain else 'white',
                          mec=colour, mew=1.4, ls='none', zorder=8,
                          label=(label + ('' if certain else ' (uncertain)')
                                 if axis_index == 1 else None))
            for _, row in group.iterrows():
                t_val = float(row.torque_shaft)
                if axis_index == 0 and t_val > limit * 1.05:
                    continue
                if axis_index == 1 and t_val <= limit * 1.05:
                    continue
                short = (str(row['name'])
                         .replace('Equipmake ', '')
                         .replace('DeepDrive ', '')
                         .replace('Donut Lab ', '')
                         .replace('BMW i3 PM-SynRM', 'BMW i3')
                         .replace('Drexler IM composite', 'Drexler')
                         .replace('YASA YM360-400', 'YM360')
                         .replace('21" hypercar', 'In-wheel 21 in'))
                # Compact offset-point placement (no arrows -> tight non-overlapping boxes)
                # (dx_pt, dy_pt, ha, va)
                offset_map = {
                    'YM360': (9, -4, 'left', 'center'),
                    'YASA P400 R': (-9, -6, 'right', 'center'),
                    'YASA P400 C': (9, 5, 'left', 'bottom'),
                    'APM-200': (9, 0, 'left', 'center'),
                    'BMW i3': (-8, -13, 'right', 'top'),
                    'CD 450': (9, -8, 'left', 'top'),
                    'Drexler': (-10, 18, 'right', 'bottom'),
                    'RM 1500': (6, -14, 'center', 'top'),
                    'RM 1800': (0, 14, 'center', 'bottom'),
                    'RM 2400': (8, -14, 'left', 'top'),
                    'In-wheel 21 in': (-6, 14, 'right', 'bottom'),
                }
                if short in offset_map:
                    dx, dy, ha, va = offset_map[short]
                    axis.annotate(
                        f'{short} ({row.mass_kg:.0f} kg)',
                        xy=(t_val, row.mass_kg),
                        xytext=(dx, dy), textcoords='offset points',
                        ha=ha, va=va, fontsize=8.0, color=INK)

        axis.set_xlabel('Shaft torque (Nm)', fontsize=9.2)
        axis.set_ylabel('Bare motor mass (kg)', fontsize=9.2)
        axis.set_ylim(0, 145)
        axis.xaxis.set_major_formatter(_swiss_formatter())

    axes[0].set_xlim(0, limit * 1.12)
    axes[0].set_title(f'Fleet range (up to {limit:.0f} Nm)',
                      fontsize=11, weight='normal')
    axes[1].set_xlim(0, 4650)
    axes[1].axvline(limit, color=USWDS_SLATE, ls='--', lw=1.2, alpha=0.8,
                    label='Fleet fit limit')
    axes[1].set_title('Full manufacturer torque range',
                      fontsize=11, weight='normal')

    h0, l0 = axes[0].get_legend_handles_labels()
    h1, l1 = axes[1].get_legend_handles_labels()
    figure.legend(h0 + h1, l0 + l1, loc='lower center', ncol=4, fontsize=9.0,
                  frameon=False, bbox_to_anchor=(0.5, 0.032))
    figure.text(0.5, 0.006,
                'Fitted radial drive curves lie on top of one another at mid-range torque.',
                ha='center', va='bottom', fontsize=8.2, color=INK)
    figure.suptitle(
        'Published bare-motor mass against shaft torque (gearbox excluded)',
        fontsize=11.5, weight='normal', y=0.98)
    figure.tight_layout(rect=(0, 0.145, 1, 0.94))
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


def figure_fleet(params, out_path: str) -> str:
    """Fleet torque and power per motor over market-entry years (EV Database)."""
    plt = _configure_matplotlib()

    frame = load(params, 'evdatabase')
    frame = frame[frame.year.between(2020, 2026) & frame.torque_nm.notna()]
    segments = ['B', 'C', 'D', 'F', 'JB', 'JC', 'JD']
    palette = [USWDS_BLUE, USWDS_VERMILION, USWDS_GREEN, USWDS_VIOLET,
               USWDS_ORANGE, USWDS_ROSE, USWDS_CHARCOAL]

    figure, axes = plt.subplots(1, 2, figsize=(9.6, 5.6))
    for axis, (column, label, title) in zip(axes, [
            ('torque_per_motor', 'Median torque per motor (Nm)',
             'Torque per motor (flat within segment)'),
            ('power_per_motor', 'Median power per motor (kW)',
             'Power per motor (gradual increase)')]):
        for index, segment in enumerate(segments):
            block = frame[frame.segment == segment]
            counts = block.groupby('year')[column].count()
            medians = block.groupby('year')[column].median().where(counts >= 5).dropna()
            if len(medians) < 3:
                continue
            axis.plot(medians.index, medians.values, 'o-', ms=4.5, lw=2.0,
                      color=palette[index % len(palette)],
                      label=f'Segment {segment} (n={len(block)})')
        axis.set_xlabel('Market introduction year', fontsize=9.2)
        axis.set_ylabel(label, fontsize=9.2)
        axis.set_title(title, fontsize=11, weight='normal')
        axis.set_ylim(bottom=0)

    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc='lower center', ncol=4, fontsize=9.0,
                  frameon=False, bbox_to_anchor=(0.5, 0.032))
    figure.text(0.5, 0.006,
                'Several vehicle segments share similar medians and lie on top of one another.',
                ha='center', va='bottom', fontsize=8.2, color=INK)
    figure.suptitle(
        "Battery-electric fleet torque and power demand per motor (1'438 models, >= 5 models/year)",
        fontsize=11.5, weight='normal', y=0.98)
    figure.tight_layout(rect=(0, 0.14, 1, 0.93))
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


# ================================================= 8 COMPOSITION BY TORQUE
# ======================================================================
def composition_by_torque(frame: pd.DataFrame, params: Params,
                          draws_out: dict | None = None,
                          epistemic: dict | None = None) -> pd.DataFrame:
    """
    The composition as a function of TORQUE and YEAR, with no segment in it.

    With `params.scenario.use_epistemic_draws=True` (default), every reported
    percentile (`meanValue`, `medianValue`, `p025`, `p975`) across all 61 years
    and 3 voltage classes is computed directly from the 200,000 joint epistemic
    + aleatory draws (`base_draws * year_scale_draws * voltage_scale_draws`).
    """
    from src.params_schema import years_wanted

    grid = np.array(years_wanted(params.run.torque_grid), dtype=float)
    years = years_wanted(params.run.years)
    rho = params.monte_carlo.within_motor_correlation
    draws = params.monte_carlo.draws
    shape = params.monte_carlo.interval_shape
    seed = params.monte_carlo.seed
    if epistemic is None:
        epistemic = epistemic_scales(params)
    voltages = list(epistemic['voltages'])
    volt_copper = epistemic['voltage_copper']
    year_basis_list = [_year_basis(y, params) for y in years]

    # ⚠️ THE CORRECTED BASE FRAME, NOT THE TRAJECTORY. The trajectory already
    # holds one block per voltage class, and grouping it without the voltage
    # key silently adds the 400 V, 800 V and 1000 V variants of the same
    # vehicle together -- which reported 313 kg at 500 Nm where the answer is
    # about 104. A variant is an alternative, not a part. This function
    # applies the voltage and the year itself, so it must be given the base.
    if 'voltageClass' in frame.columns and frame.voltageClass.nunique() > 1:
        raise ValueError(
            'composition_by_torque expects the corrected base composition, '
            'not the trajectory: it applies voltage and year itself, and a '
            'frame carrying several voltage classes would be counted once per '
            'class.')

    frame = frame.copy()
    if 'materialClass' not in frame.columns:
        frame['materialClass'] = [material_class(row)
                                  for _, row in frame.iterrows()]

    material = frame[frame.parameterCode == params.data.material_of_component]
    rows: list[dict] = []

    keys = ['componentKeyLevel1', 'componentKeyLevel2', 'componentKeyLevel3',
            'materialKeyLevel1', 'materialClass']

    # ⚠️ TWO PASSES, BECAUSE A SHAPE CAN BE BORROWED. Configurations with
    # enough segments are fitted first and their per-draw linear fits kept; a
    # configuration below run.min_segments_for_slope then borrows the donor
    # shape proportionally and fits its own Bayesian-bootstrapped level ratio.
    donors: dict[tuple, list] = {}
    radial_betas: dict[tuple, np.ndarray] = {}
    prepared = []
    motor_torque_sets: dict[str, set[float]] = {}
    for key, block in material.groupby(keys, dropna=False):
        block = block.dropna(subset=['meanValue', 'torque_min']).copy()
        if block.empty:
            continue
        block['torque'] = (block.torque_min + block.torque_max) / 2.0
        points = block.groupby('torque')['meanValue'].mean()
        if len(points) < 2:
            continue
        torques = np.asarray(sorted(points.index), dtype=float)
        motor_torque_sets.setdefault(key[0], set()).update(torques.tolist())
        prepared.append((key, block, torques))

    # Shared motor-level segment shocks and Rubin (1981) Bayesian bootstrap
    # weights ~ Dirichlet(1, ..., 1). Sharing both across every component of
    # the same motor preserves genuine within-motor cross-component correlation
    # when components are summed draw-by-draw (here and in StockAndFlow), while
    # keeping different segments independent.
    motor_torques = {m: np.array(sorted(ts), dtype=float)
                     for m, ts in motor_torque_sets.items()}
    motor_shocks = {
        m: _rng(seed, 'fit_motor_shock', m).standard_normal((draws, len(ts)))
        for m, ts in motor_torques.items()
    }
    motor_weights = {
        m: _bayesian_bootstrap_weights(
            draws, len(ts), _rng(seed, 'fit_motor_weights', m))
        for m, ts in motor_torques.items()
    }

    # Enough segments first, in deterministic order, so donor fits exist when
    # smaller-sample configurations need them.
    prepared.sort(key=lambda item: (-len(item[2]),)
                  + tuple('' if pd.isna(p) else str(p) for p in item[0]))

    for key, block, torques in prepared:
        motor, component, sub, material_key, klass = key
        enough = len(torques) >= params.run.min_segments_for_slope
        donor_key = (component, sub, klass)

        seg_indices = np.searchsorted(motor_torques[motor], torques)
        comp_rng = _rng(seed, 'fit_component', motor,
                        '' if pd.isna(component) else component,
                        '' if pd.isna(sub) else sub, klass)
        sampled = np.zeros((draws, len(torques)), dtype=np.float64)
        for index, torque in enumerate(torques):
            seg_shock = motor_shocks[motor][:, seg_indices[index]]
            for _, row in block[block.torque == torque].iterrows():
                if pd.isna(row.p025) or pd.isna(row.p975) or row.p975 == row.p025:
                    sampled[:, index] += float(row.meanValue)
                else:
                    values, _ = _draw(row.meanValue, row.p025, row.p975,
                                      draws, comp_rng,
                                      correlated_with=seg_shock,
                                      correlation=rho, shape=shape)
                    sampled[:, index] += values

        # Shared motor Bayesian bootstrap weights over the segments present.
        w = motor_weights[motor][:, seg_indices]
        w = w / w.sum(axis=1, keepdims=True)

        # Exact vectorized weighted OLS per draw. Because Dirichlet(1,...,1)
        # weights are strictly positive everywhere and len(torques) >= 2,
        # var_t > 0 in every draw (zero singular or two-point blow-ups).
        t_bar = (w * torques[None, :]).sum(axis=1)
        y_bar = (w * sampled).sum(axis=1)
        dt = torques[None, :] - t_bar[:, None]
        dy = sampled - y_bar[:, None]
        var_t = (w * dt * dt).sum(axis=1)
        cov_ty = (w * dt * dy).sum(axis=1)
        b1 = cov_ty / var_t
        b0 = y_bar - b1 * t_bar
        beta = np.column_stack([b0, b1])

        pool = donors.get(donor_key)
        if not pool and (component, sub) == ('rotor', 'conductiveBars'):
            pool = donors.get(('rotor', 'rotorSheetLaminationStack', 'lamination'))
        slope_borrowed = (not enough) and bool(pool)
        if enough:
            donors.setdefault(donor_key, []).append(beta)
            if motor == 'PMElectricMotors':
                radial_betas[(component, sub, klass)] = beta
            fitted = beta[:, 0:1] + beta[:, 1:2] * grid[None, :]
        elif pool:
            donor_beta = np.mean(np.stack(pool, axis=0), axis=0)
            donor_at_seg = (donor_beta[:, 0:1]
                            + donor_beta[:, 1:2] * torques[None, :])
            donor_on_grid = (donor_beta[:, 0:1]
                             + donor_beta[:, 1:2] * grid[None, :])
            num = (w * sampled).sum(axis=1)
            den = (w * np.maximum(donor_at_seg, 1e-12)).sum(axis=1)
            ratio = num / den
            fitted = ratio[:, None] * donor_on_grid
        else:
            fitted = beta[:, 0:1] + beta[:, 1:2] * grid[None, :]

        # Physical non-negativity invariant enforced before persisting draws or
        # summarising percentiles, so downstream StockAndFlow arrays carry zero
        # negative masses.
        fitted = np.maximum(0.0, fitted)

        if draws_out is not None:
            draws_out[(motor, component, sub, klass)] = np.asarray(
                fitted, dtype=np.float32)

        y_scales = epistemic['year_scales'][klass]
        scales_volt = _uses_voltage_scaling(component, klass)
        cached_base_stats = None
        for vi, volts in enumerate(voltages):
            if scales_volt and volts != params.scenario.base_voltage:
                m_arr, med_arr, lo_arr, hi_arr, _ = _summarise_scaled_2d(
                    fitted, y_scales, volt_vec=volt_copper[:, vi])
            else:
                if cached_base_stats is None:
                    cached_base_stats = _summarise_scaled_2d(fitted, y_scales)
                m_arr, med_arr, lo_arr, hi_arr, _ = cached_base_stats
            for yi, year in enumerate(years):
                yb = year_basis_list[yi]
                for index, torque in enumerate(grid):
                    rows.append({
                        'componentKeyLevel1': motor,
                        'componentKeyLevel2': component,
                        'componentKeyLevel3': sub,
                        'materialKeyLevel1': material_key,
                        'materialClass': klass,
                        'torque_nm': torque,
                        'productionYear': year,
                        'voltageClass': volts,
                        'meanValue': float(m_arr[yi, index]),
                        'medianValue': float(med_arr[yi, index]),
                        'p025': float(lo_arr[yi, index]),
                        'p975': float(hi_arr[yi, index]),
                        'yearBasis': yb,
                        'n_segments': len(torques),
                        'slope_borrowed': slope_borrowed,
                        'torque_low': torques.min(),
                        'torque_high': torques.max(),
                        'extrapolated': bool(torque < torques.min()
                                             or torque > torques.max()),
                    })

    result = pd.DataFrame(rows)
    spec = _spec_by_torque(result, params, draws_out=draws_out,
                           radial_betas=radial_betas, epistemic=epistemic)
    if not spec.empty:
        result = pd.concat([result, spec], ignore_index=True)
    return result


def _radial_bare_draws(draws_out: dict | None,
                       radial_betas: dict | None,
                       grid, anchor_torque: float,
                       slope,
                       include_gearbox: bool = False,
                       ) -> tuple[np.ndarray | None, np.ndarray | None]:
    """
    Radial PMSM total draws (bare motor by default, or full drive unit incl.
    `gearBox` when `include_gearbox=True`) on `grid` and at `anchor_torque`.
    """
    if slope != 'radial':
        return None, None
    if radial_betas:
        parts_b = [beta for (comp, _sub, _k), beta in radial_betas.items()
                   if include_gearbox or comp != 'gearBox']
        if parts_b:
            grid_arr = np.asarray(grid, dtype=np.float64)
            on_grid = np.zeros((parts_b[0].shape[0], len(grid_arr)),
                               dtype=np.float64)
            at_anchor = np.zeros(parts_b[0].shape[0], dtype=np.float64)
            for beta in parts_b:
                on_grid += np.maximum(
                    0.0, beta[:, 0:1] + beta[:, 1:2] * grid_arr[None, :])
                at_anchor += np.maximum(
                    0.0, beta[:, 0] + beta[:, 1] * float(anchor_torque))
            return on_grid, at_anchor
    if draws_out is None:
        return None, None
    parts = [array for (motor, comp, _s, _k), array in draws_out.items()
             if motor == 'PMElectricMotors'
             and (include_gearbox or comp != 'gearBox')]
    if not parts:
        return None, None
    total = np.zeros_like(parts[0], dtype=np.float64)
    for array in parts:
        total += array
    return total, _interp_draws(total, grid, anchor_torque)


def _interp_draws(values: np.ndarray, grid, at: float) -> np.ndarray:
    """
    Linear interpolation (or linear extrapolation beyond the grid) at one
    torque, for every draw at once.
    """
    grid = np.asarray(grid, dtype=float)
    if at <= grid[0]:
        span = grid[1] - grid[0]
        weight = (at - grid[0]) / span if span else 0.0
        return ((1.0 - weight) * values[:, 0]
                + weight * values[:, 1]).astype(np.float64)
    if at >= grid[-1]:
        span = grid[-1] - grid[-2]
        weight = (at - grid[-2]) / span if span else 1.0
        return ((1.0 - weight) * values[:, -2]
                + weight * values[:, -1]).astype(np.float64)
    upper = int(np.searchsorted(grid, at))
    lower = upper - 1
    weight = (at - grid[lower]) / (grid[upper] - grid[lower])
    return ((1.0 - weight) * values[:, lower] +
            weight * values[:, upper]).astype(np.float64)


def _spec_by_torque(radial: pd.DataFrame, params: Params,
                    draws_out: dict | None = None,
                    radial_betas: dict | None = None,
                    epistemic: dict | None = None) -> pd.DataFrame:
    """
    The spec-anchored machines on the same grid, from physical teardowns or
    manufacturer datasheets and log-space Gamma simplex shares, scaled with
    exact per-draw epistemic year and voltage multipliers.
    """
    from src.params_schema import years_wanted

    configured = {name: entry for name, entry in params.run.spec_composition.items()
                  if entry.get('shares')}
    if not configured:
        return pd.DataFrame()

    grid = np.array(years_wanted(params.run.torque_grid), dtype=float)
    years = years_wanted(params.run.years)
    sheets = machines().set_index('name')
    if epistemic is None:
        epistemic = epistemic_scales(params)
    voltages = list(epistemic['voltages'])
    volt_copper = epistemic['voltage_copper']
    year_basis_list = [_year_basis(y, params) for y in years]

    radial_base = radial[(radial.productionYear == params.scenario.base_year) &
                         (radial.voltageClass == params.scenario.base_voltage) &
                         (radial.componentKeyLevel1 == 'PMElectricMotors')]
    shape_bare = radial_base[radial_base.componentKeyLevel2 != 'gearBox'].groupby(
        'torque_nm')['meanValue'].sum()
    shape_full = radial_base.groupby('torque_nm')['meanValue'].sum()

    rows = []
    for motor, entry in configured.items():
        anchor_name = entry.get('anchor')
        if anchor_name not in sheets.index:
            continue
        anchor = sheets.loc[anchor_name]
        anchor_torque = float(anchor.torque_shaft)
        anchor_mass = float(anchor.mass_kg)
        anchor_year = int(entry.get('anchor_year', params.scenario.base_year))
        anchor_has_gbx = (str(anchor.scope) == 'drive_unit_ex_inverter')
        shape_s = shape_full if anchor_has_gbx else shape_bare

        slope = entry.get('torque_slope_from')
        if slope == 'radial':
            s_slope, s_int = np.polyfit(shape_s.index.values, shape_s.values, 1)
            at_anchor = float(max(1e-12, s_int + s_slope * anchor_torque))
            totals = (s_int + s_slope * grid) * (anchor_mass / at_anchor)
        else:
            totals = float(slope) * grid

        gearbox_draws = None
        if params.run.spec_gearbox.get(motor, False) and draws_out is not None:
            parts = [array for (this, component, _sub, _material), array
                     in draws_out.items()
                     if this == 'PMElectricMotors' and component == 'gearBox']
            if parts:
                gearbox_draws = np.zeros_like(parts[0], dtype=np.float64)
                for array in parts:
                    gearbox_draws += array

        total_draws, at_anchor_draws = _radial_bare_draws(
            draws_out, radial_betas, grid, anchor_torque, slope,
            include_gearbox=anchor_has_gbx)
        if total_draws is not None and at_anchor_draws is not None:
            safe = at_anchor_draws > 0
            totals_draws = np.zeros_like(total_draws)
            totals_draws[safe] = (total_draws[safe] *
                                  (anchor_mass / at_anchor_draws[safe])[:, None])
            width = None
        else:
            totals_draws = None
            radial_band = radial_base[
                radial_base.componentKeyLevel2 != 'gearBox'
            ].groupby('torque_nm')[['meanValue', 'p025', 'p975']].sum()
            shape_rel = np.interp(
                grid, radial_band.index,
                ((radial_band.p975 - radial_band.p025) /
                 (2 * radial_band.meanValue)).values)
            width = np.sqrt(shape_rel ** 2 +
                            params.run.spec_share_uncertainty ** 2)

        share_draws = None
        if totals_draws is not None:
            classes = list(entry['shares'])
            share_vec = np.array([entry['shares'][k] for k in classes],
                                 dtype=np.float64)
            rng_spec = _rng(params.monte_carlo.seed, 'spec_shares', motor)
            simplex = _log_gamma_simplex(
                share_vec, params.run.spec_share_uncertainty,
                totals_draws.shape[0], rng_spec)
            share_draws = dict(zip(classes, simplex.T))

        for klass, share in entry['shares'].items():
            # Anchor each spec machine at its actual physical vintage (`anchor_year`,
            # e.g. 2016 for ORNL BMW i3, 2026 for YASA YM360-400 and DeepDrive CD 450)
            # before mapping onto the shared 2020 base-year coordinate system, so
            # downstream `base_2020 * year_scale[klass](y)` hits the exact datasheet
            # mass at `y == anchor_year` without double-counting 2020->2026 trends.
            vintage_to_base = (
                1.0 / factor(anchor_year, klass, params)
                if anchor_year != params.scenario.base_year else 1.0
            )
            klass_draws = None
            if totals_draws is not None and share_draws is not None:
                klass_draws = (totals_draws * share_draws[klass][:, None]) * vintage_to_base
                if gearbox_draws is not None and klass == 'steel':
                    klass_draws = klass_draws + gearbox_draws
                klass_draws = np.maximum(0.0, klass_draws)
                if draws_out is not None:
                    draws_out[(motor, None, None, klass)] = np.asarray(
                        klass_draws, dtype=np.float32)

            y_scales = epistemic['year_scales'][klass]
            scales_volt = _uses_voltage_scaling(None, klass)
            cached_base_stats = None
            for vi, volts in enumerate(voltages):
                copper_factor = params.scenario.copper_mass[volts]
                voltage_scale = _voltage_scale(None, klass, copper_factor)
                if klass_draws is not None:
                    if scales_volt and volts != params.scenario.base_voltage:
                        m_arr, med_arr, lo_arr, hi_arr, _ = _summarise_scaled_2d(
                            klass_draws, y_scales, volt_vec=volt_copper[:, vi])
                    else:
                        if cached_base_stats is None:
                            cached_base_stats = _summarise_scaled_2d(
                                klass_draws, y_scales)
                        m_arr, med_arr, lo_arr, hi_arr, _ = cached_base_stats
                for yi, year in enumerate(years):
                    yb = year_basis_list[yi]
                    year_voltage = factor(year, klass, params) * voltage_scale
                    scale = year_voltage * share * vintage_to_base
                    for index, torque in enumerate(grid):
                        if klass_draws is not None:
                            mean_val = float(m_arr[yi, index])
                            med_val = float(med_arr[yi, index])
                            lower = float(lo_arr[yi, index])
                            upper = float(hi_arr[yi, index])
                        else:
                            mean_val = float(max(0.0, totals[index] * scale))
                            med_val = mean_val
                            lower = float(max(0.0, mean_val * (1 - width[index])))
                            upper = float(max(0.0, mean_val * (1 + width[index])))
                        rows.append({
                            'componentKeyLevel1': motor,
                            'componentKeyLevel2': None,
                            'componentKeyLevel3': None,
                            'materialKeyLevel1': None,
                            'materialClass': klass,
                            'torque_nm': torque,
                            'productionYear': year,
                            'voltageClass': volts,
                            'meanValue': mean_val,
                            'medianValue': med_val,
                            'p025': lower,
                            'p975': upper,
                            'yearBasis': yb,
                            'n_segments': 1,
                            'slope_borrowed': True,
                            'torque_low': anchor_torque,
                            'torque_high': anchor_torque,
                            'extrapolated': bool(abs(torque - anchor_torque) > 1),
                            'basis': f'{anchor_name}, {anchor_mass:.1f} kg at '
                                     f'{anchor_torque:.0f} Nm, split from '
                                     f'run.spec_composition',
                        })
    return pd.DataFrame(rows)


MAGNET_ELEMENTS = ('Nd', 'Fe', 'B', 'Dy', 'Tb', 'Pr', 'Co', 'Al', 'Cu',
                   'Nb', 'Ga')

# The element that takes up whatever the others leave. Every other sheet in the
# workbook spells this out -- ElectricalSteel, CastAl and CastFeSteel all say
# "balance" for their base metal -- and the magnet sheet is the only one that
# states a range for it instead.
MAGNET_BALANCE = 'Fe'


def magnet_chemistry(params: Params) -> pd.DataFrame:
    """
    The NdFeB element bounds per grade class, from the element workbook.

    One row per (TempClass, element) with `low` and `high`: the lowest minimum
    and the highest maximum across the grades of that class, so the band covers
    the class rather than one grade inside it.
    """
    frame = pd.read_excel(params.data.composition_file,
                          sheet_name=params.data.composition_sheet)

    rows = []
    for klass, block in frame.groupby('TempClass'):
        low = block[block.Range == 'min']
        high = block[block.Range == 'max']
        for element in MAGNET_ELEMENTS:
            rows.append({
                'TempClass': klass,
                'element': element,
                'low': float(low[element].min()),
                'high': float(high[element].max()),
                'grades': int(len(low)),
                'TmaxOperating_C': int(block.TmaxOperating_C.iloc[0]),
            })
    return pd.DataFrame(rows)


def magnet_element_pair_draws(params: Params, motor: str, draws: int,
                              grade_class: str = '',
                              ) -> tuple[list[str], np.ndarray, np.ndarray]:
    """
    Stoichiometric sintered RE2Fe14B magnet chemistry pair `(names, bulk, gbd)`
    each shaped `(draws, 11)` summing to `1.000000000000` in every draw.

    Under `magnet_stoichiometry_mode == 'stoichiometric_gbd'`:
      - Total Rare Earths `TRE = Nd + Pr + Dy + Tb` is drawn in `[0.30, 0.32]`
        (physical sintered RE2Fe14B over-stoichiometric window), eliminating
        the raw workbook's `36.25-40.00%` TRE stacking fault.
      - Commercial EV cobalt is drawn in `[0.005, 0.030]` (eliminating the
        raw workbook's `6-10%` Co inflation).
      - Minor additives (`B, Al, Cu, Nb, Ga`) follow `data.composition_file`.
      - `bulk` uses legacy bulk-alloyed `Dy/Tb`; `gbd` uses modern grain-
        boundary-diffused `Dy/Tb` (Durgun/Gutfleisch 2025; VAC; Proterial).
      - For any year `y` with logistic GBD adoption `g(d, y) in [0, 1]`, the
        exact convex combination `(1 - g) * bulk + g * gbd` preserves exact
        `sum == 1.0`, exact `TRE in [0.30, 0.32]`, and `Fe in [0.63, 0.68]`.

    Under `'raw_workbook_static'` (legacy M0 baseline), `bulk` and `gbd` are
    identical and reproduce the unmodified raw workbook bounds verbatim.
    """
    klass = grade_class or params.run.magnet_grade.get(motor, '')
    if not klass:
        raise ValueError(f'{motor} has no magnet grade class in run.magnet_grade')

    chemistry = magnet_chemistry(params)
    band = chemistry[chemistry.TempClass == klass].set_index('element')
    if band.empty:
        raise ValueError(f'no {klass} grades in the element workbook')

    names = list(MAGNET_ELEMENTS)
    seed = params.monte_carlo.seed
    balance_col = names.index(MAGNET_BALANCE)
    non_balance = [names.index(e) for e in MAGNET_ELEMENTS if e != MAGNET_BALANCE]

    if params.scenario.magnet_stoichiometry_mode == 'raw_workbook_static':
        others = [e for e in MAGNET_ELEMENTS if e not in (MAGNET_BALANCE, 'Pr')]
        drawn = np.empty((draws, len(MAGNET_ELEMENTS)), dtype=np.float64)
        for element in others:
            low, high = float(band.loc[element, 'low']), float(band.loc[element, 'high'])
            col = names.index(element)
            if high <= low:
                drawn[:, col] = low
            else:
                u = _rng(seed, 'magnet_chemistry', element).uniform(0.0, 1.0, draws)
                drawn[:, col] = low + u * (high - low)
        didymium = drawn[:, names.index('Nd')].copy()
        s_lo, s_hi = params.data.praseodymium_share_of_didymium
        u_pr = _rng(seed, 'magnet_chemistry', 'Pr_share').uniform(0.0, 1.0, draws)
        pr_share = s_lo + u_pr * (s_hi - s_lo)
        drawn[:, names.index('Pr')] = didymium * pr_share
        drawn[:, names.index('Nd')] = didymium * (1.0 - pr_share)
        fe = 1.0 - drawn[:, non_balance].sum(axis=1)
        if (fe <= 0.0).any():
            raise ValueError(
                f'Magnet chemistry balance ({MAGNET_BALANCE}) went non-positive '
                f'for {motor} grade {klass}: min={fe.min():.6f}')
        drawn[:, balance_col] = fe
        return names, drawn, drawn.copy()

    # ---- Stoichiometric sintered RE2Fe14B + GBD pair ---------------------
    tre_lo, tre_hi = params.scenario.magnet_tre_bounds
    co_lo, co_hi = params.scenario.magnet_co_bounds
    s_lo, s_hi = params.data.praseodymium_share_of_didymium

    tre = tre_lo + _rng(seed, 'magnet_chemistry', 'TRE').uniform(0.0, 1.0, draws) * (tre_hi - tre_lo)
    co = co_lo + _rng(seed, 'magnet_chemistry', 'Co').uniform(0.0, 1.0, draws) * (co_hi - co_lo)
    pr_share = s_lo + _rng(seed, 'magnet_chemistry', 'Pr_share').uniform(0.0, 1.0, draws) * (s_hi - s_lo)

    minors = {}
    for element in ('B', 'Al', 'Cu', 'Nb', 'Ga'):
        low, high = float(band.loc[element, 'low']), float(band.loc[element, 'high'])
        if high <= low:
            minors[element] = np.full(draws, low, dtype=np.float64)
        else:
            u = _rng(seed, 'magnet_chemistry', element).uniform(0.0, 1.0, draws)
            minors[element] = low + u * (high - low)

    # Common Random Numbers (CRN) across SH/UH/EH and bulk vs GBD via shared U.
    u_dy = _rng(seed, 'magnet_chemistry', 'Dy').uniform(0.0, 1.0, draws)
    u_tb = _rng(seed, 'magnet_chemistry', 'Tb').uniform(0.0, 1.0, draws)

    def _build_regime(dy_map: dict, tb_map: dict) -> np.ndarray:
        dy_lo, dy_hi = dy_map[klass]
        tb_lo, tb_hi = tb_map[klass]
        dy = dy_lo + u_dy * (dy_hi - dy_lo)
        tb = tb_lo + u_tb * (tb_hi - tb_lo)
        didymium = tre - dy - tb
        if (didymium <= 0.0).any():
            raise ValueError(
                f'Didymium went non-positive for {motor} {klass}: '
                f'min={didymium.min():.6f}')
        arr = np.empty((draws, len(MAGNET_ELEMENTS)), dtype=np.float64)
        arr[:, names.index('Nd')] = didymium * (1.0 - pr_share)
        arr[:, names.index('Pr')] = didymium * pr_share
        arr[:, names.index('Dy')] = dy
        arr[:, names.index('Tb')] = tb
        arr[:, names.index('Co')] = co
        for elem, vals in minors.items():
            arr[:, names.index(elem)] = vals
        fe = 1.0 - arr[:, non_balance].sum(axis=1)
        if (fe <= 0.0).any():
            raise ValueError(
                f'Magnet iron balance went non-positive for {motor} {klass}: '
                f'min={fe.min():.6f}')
        arr[:, balance_col] = fe
        return arr

    bulk = _build_regime(params.scenario.magnet_dy_bulk_bounds,
                         params.scenario.magnet_tb_bulk_bounds)
    gbd = _build_regime(params.scenario.magnet_dy_gbd_bounds,
                        params.scenario.magnet_tb_gbd_bounds)
    return names, bulk, gbd


def magnet_element_draws(params: Params, motor: str, draws: int,
                         grade_class: str = '',
                         year: int | None = None,
                         epistemic: dict | None = None,
                         ) -> tuple[list[str], np.ndarray]:
    """
    The magnet's element fractions, drawn, for one motor type's grade class at
    `year` (defaults to `params.scenario.base_year`, i.e., 2020).

    Returns `(names, drawn)` with shape `(draws, 11)` summing to `1.0` to
    machine precision in every draw.
    """
    names, bulk, gbd = magnet_element_pair_draws(
        params, motor, draws, grade_class=grade_class)
    if params.scenario.magnet_stoichiometry_mode == 'raw_workbook_static':
        return names, bulk

    target_year = int(params.scenario.base_year if year is None else year)
    if epistemic is not None and target_year in set(epistemic['years']):
        yi = int(np.where(epistemic['years'] == target_year)[0][0])
        g = epistemic['gbd_adoption'][:, yi]
    else:
        m_lo, m_hi = params.scenario.gbd_midpoint_year_bounds
        s_lo, s_hi = params.scenario.gbd_steepness_bounds
        seed = params.monte_carlo.seed
        if params.scenario.use_epistemic_draws:
            gbd_mid = _rng(seed, 'epistemic_gbd', 'midpoint').uniform(m_lo, m_hi, draws)
            gbd_k = _rng(seed, 'epistemic_gbd', 'steepness').uniform(s_lo, s_hi, draws)
        else:
            gbd_mid = np.full(draws, 0.5 * (m_lo + m_hi), dtype=np.float64)
            gbd_k = np.full(draws, 0.5 * (s_lo + s_hi), dtype=np.float64)
        g = 1.0 / (1.0 + np.exp(np.clip(-gbd_k * (target_year - gbd_mid), -60.0, 60.0)))

    drawn = (1.0 - g[:, None]) * bulk + g[:, None] * gbd
    return names, drawn


def magnet_element_check(params: Params, motor: str, names: list[str],
                         drawn: np.ndarray, grade_class: str = '') -> dict:
    """
    The drawn iron against its stated band, and the reason it sits below it.

    ⚠️ THE WORKBOOK'S IRON BAND INCLUDES THE COBALT, and this is how we know.
    The class bounds do not close: at their midpoints the SH elements sum to
    1.070 and the H elements to 1.052, and cobalt alone is 0.060 and 0.040 of
    that overshoot. Cobalt substitutes for iron in the lattice, so an iron
    figure written before the cobalt was split out would be exactly this much
    too high.

    Tested, not assumed. Balance-derived iron lands inside the STATED band in
    0.2% of draws for SH and 10% for H -- and inside the same band with cobalt
    subtracted in 98.1% and 98.9%. That is not a near miss either way; the
    second reading is simply the right one, and it means the balance this
    function produces agrees with the source rather than contradicting it.

    Reported and not corrected: the workbook is Matthias's and this project
    does not edit a source. The finding says which reading the numbers support.
    """
    klass = grade_class or params.run.magnet_grade.get(motor, '')
    band = magnet_chemistry(params)
    band = band[band.TempClass == klass].set_index('element')
    iron = drawn[:, names.index(MAGNET_BALANCE)]

    stated_low, stated_high = band.loc[MAGNET_BALANCE, ['low', 'high']]
    # Cobalt sits inside the stated iron, so the band it should be compared
    # against is the stated one less the cobalt that was drawn out of it.
    adjusted_low = stated_low - band.loc['Co', 'high']
    adjusted_high = stated_high - band.loc['Co', 'low']

    return {
        'componentKeyLevel1': motor,
        'TempClass': klass,
        'element': MAGNET_BALANCE,
        'drawn_p025': float(np.percentile(iron, 2.5)),
        'drawn_median': float(np.median(iron)),
        'drawn_p975': float(np.percentile(iron, 97.5)),
        'stated_low': float(stated_low),
        'stated_high': float(stated_high),
        'inside_stated': float(((iron >= stated_low) &
                                (iron <= stated_high)).mean()),
        'stated_less_cobalt_low': float(adjusted_low),
        'stated_less_cobalt_high': float(adjusted_high),
        'inside_stated_less_cobalt': float(((iron >= adjusted_low) &
                                            (iron <= adjusted_high)).mean()),
        'note': 'iron is the balance. The stated iron band appears to include '
                'the cobalt -- the class bounds overshoot 1 by almost exactly '
                'the cobalt -- so the comparison that holds is the one with '
                'cobalt subtracted. Reported, not corrected: the source is not '
                'edited.',
    }


def write_element_draws(fractions: dict, directory: str) -> list[str]:
    """
    Write base-year (2020) drawn magnet chemistry per `(motor, grade)`:
    `(draws, n_elements)` float32 (backward-compatible interface), pruning
    any stale files from removed motors or legacy pre-scenario names.
    """
    os.makedirs(directory, exist_ok=True)
    expected = set()
    for (motor, klass) in fractions:
        expected.add(f'{motor}__{klass}__magnet_element_fractions.npy')
        expected.add(f'{motor}__{klass}__magnet_elements.txt')
    for entry in os.listdir(directory):
        if (entry.endswith('__magnet_element_fractions.npy')
                or entry.endswith('__magnet_elements.txt')):
            if entry not in expected:
                os.remove(os.path.join(directory, entry))

    written = []
    for (motor, klass), (names, drawn) in sorted(fractions.items()):
        path = os.path.join(
            directory, f'{motor}__{klass}__magnet_element_fractions.npy')
        np.save(path, np.asarray(drawn, dtype=np.float32))
        with open(os.path.join(
                directory, f'{motor}__{klass}__magnet_elements.txt'), 'w') as handle:
            handle.write('\n'.join(names) + '\n')
        written.append(os.path.basename(path))
    return written


def write_epistemic_draws(epistemic: dict, chemistry_pairs: dict,
                          params: Params, directory: str) -> pd.DataFrame:
    """
    Write the 100% exact factored per-draw epistemic multiplier arrays beside
    the base draws in `data/consolidated/draws/`:

      - `epistemic_years.txt`                   61 years (2010-2070)
      - `epistemic_voltages.txt`                3 voltages (400, 800, 1000)
      - `epistemic_year_scale__<mat>.npy`       (draws, 61) float32
      - `epistemic_voltage_copper.npy`          (draws, 3)  float32
      - `epistemic_gbd_adoption.npy`            (draws, 61) float32
      - `epistemic_magnet_chem__<grade>__bulk.npy` & `__gbd.npy` (draws, 11)
      - `epistemic_magnet_elements.txt`         11 element names in order
      - `epistemic_manifest.csv`                file shapes, sizes, seed, mode
    """
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, 'epistemic_years.txt'), 'w') as fh:
        fh.write('\n'.join(str(int(y)) for y in epistemic['years']) + '\n')
    with open(os.path.join(directory, 'epistemic_voltages.txt'), 'w') as fh:
        fh.write('\n'.join(str(int(v)) for v in epistemic['voltages']) + '\n')

    records = []
    seed = params.monte_carlo.seed
    mode = ('full_epistemic' if params.scenario.use_epistemic_draws
            else 'deterministic_scalars')

    for klass, arr in sorted(epistemic['year_scales'].items()):
        fname = f'epistemic_year_scale__{klass}.npy'
        a32 = np.asarray(arr, dtype=np.float32)
        np.save(os.path.join(directory, fname), a32)
        records.append(dict(
            file=fname, role='year_scale', key=klass,
            rows=a32.shape[0], cols=a32.shape[1],
            dtype=str(a32.dtype), mbytes=round(a32.nbytes / 1e6, 2),
            mode=mode, seed=seed))

    v32 = np.asarray(epistemic['voltage_copper'], dtype=np.float32)
    np.save(os.path.join(directory, 'epistemic_voltage_copper.npy'), v32)
    records.append(dict(
        file='epistemic_voltage_copper.npy', role='voltage_copper', key='all',
        rows=v32.shape[0], cols=v32.shape[1],
        dtype=str(v32.dtype), mbytes=round(v32.nbytes / 1e6, 2),
        mode=mode, seed=seed))

    g32 = np.asarray(epistemic['gbd_adoption'], dtype=np.float32)
    np.save(os.path.join(directory, 'epistemic_gbd_adoption.npy'), g32)
    records.append(dict(
        file='epistemic_gbd_adoption.npy', role='gbd_adoption',
        key=params.scenario.magnet_stoichiometry_mode,
        rows=g32.shape[0], cols=g32.shape[1],
        dtype=str(g32.dtype), mbytes=round(g32.nbytes / 1e6, 2),
        mode=mode, seed=seed))

    if chemistry_pairs:
        first_names = next(iter(chemistry_pairs.values()))[0]
        with open(os.path.join(directory, 'epistemic_magnet_elements.txt'), 'w') as fh:
            fh.write('\n'.join(first_names) + '\n')
        for klass, (names, bulk, gbd) in sorted(chemistry_pairs.items()):
            for tag, arr in (('bulk', bulk), ('gbd', gbd)):
                fname = f'epistemic_magnet_chem__{klass}__{tag}.npy'
                c32 = np.asarray(arr, dtype=np.float32)
                np.save(os.path.join(directory, fname), c32)
                records.append(dict(
                    file=fname, role=f'magnet_chem_{tag}', key=klass,
                    rows=c32.shape[0], cols=c32.shape[1],
                    dtype=str(c32.dtype), mbytes=round(c32.nbytes / 1e6, 2),
                    mode=params.scenario.magnet_stoichiometry_mode, seed=seed))

    manifest = pd.DataFrame(records)
    manifest.to_csv(os.path.join(directory, 'epistemic_manifest.csv'), index=False)
    return manifest


def element_layer(grid: pd.DataFrame, draws_out: dict,
                  params: Params,
                  epistemic: dict | None = None,
                  ) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    The magnet's elements: `e-m` shares and the kilograms inside the component,
    once per magnet grade scenario, with full 200,000-draw joint epistemic +
    GBD propagation across all years.
    """
    from src.params_schema import years_wanted

    draws = params.monte_carlo.draws
    years = years_wanted(params.run.years)
    magnet_key = 'magnet'
    torques = sorted(grid.torque_nm.unique())
    if epistemic is None:
        epistemic = epistemic_scales(params)
    mag_year_scales = epistemic['year_scales'][magnet_key]
    gbd_adoption = epistemic['gbd_adoption']
    base_yi = years.index(params.scenario.base_year) if params.scenario.base_year in years else 0
    y2030_i = years.index(2030) if 2030 in years else base_yi
    y2050_i = years.index(2050) if 2050 in years else len(years) - 1

    scenarios = list(params.run.magnet_grade_scenarios) or ['']
    base_class = scenarios[0] if scenarios else ''
    voltages = list(params.scenario.copper_mass.keys())

    em_rows, mass_rows, fractions = [], [], {}
    magnets = {motor: klass for motor, klass in params.run.magnet_grade.items()
               if klass}

    # Pre-compute shared epistemic chemistry pairs per grade class once
    # (identical across magnet-bearing topologies by design -> shared epistemic
    # alloy world in draw d, zero 1/sqrt(k) collapse).
    grade_pairs: dict[str, tuple[list[str], np.ndarray, np.ndarray]] = {}
    for klass in scenarios:
        grade_pairs[klass] = magnet_element_pair_draws(
            params, 'PMElectricMotors', draws, grade_class=klass)

    for motor, own_class in magnets.items():
        arrays = [array for (this, _component, _sub, material), array
                  in draws_out.items()
                  if this == motor and material == magnet_key]
        if not arrays:
            continue
        magnet_draws = np.zeros_like(arrays[0], dtype=np.float64)
        for array in arrays:
            magnet_draws += array

        component = next((component for (this, component, _s, material)
                          in draws_out if this == motor
                          and material == magnet_key), None)

        for klass in scenarios:
            names, bulk, gbd = grade_pairs[klass]
            g_base = gbd_adoption[:, base_yi]
            drawn_base = (1.0 - g_base[:, None]) * bulk + g_base[:, None] * gbd
            fractions[(motor, klass)] = (names, drawn_base)
            is_base = (klass == base_class)
            g_2030 = gbd_adoption[:, y2030_i]
            g_2050 = gbd_adoption[:, y2050_i]
            drawn_2030 = (1.0 - g_2030[:, None]) * bulk + g_2030[:, None] * gbd
            drawn_2050 = (1.0 - g_2050[:, None]) * bulk + g_2050[:, None] * gbd

            for index, element in enumerate(names):
                share_base = drawn_base[:, index]
                share_2030 = drawn_2030[:, index]
                share_2050 = drawn_2050[:, index]
                q50_lo, q50_med, q50_hi = np.percentile(share_2050, [2.5, 50.0, 97.5])
                em_rows.append({
                    'grade_scenario': klass,
                    'is_base': is_base,
                    'componentKeyLevel1': motor,
                    'componentKeyLevel2': component,
                    'materialClass': magnet_key,
                    'materialKeyLevel1': 'rareEarthMetalsAndAlloys',
                    'element': element,
                    'parameterCode': params.data.element_of_material,
                    'parameter': 'mass of element (kg) in the material',
                    'grade_class': klass,
                    'TmaxOperating_C': params.data.magnet_grade_temperature[klass],
                    'meanValue': float(share_base.mean()),
                    'medianValue': float(np.median(share_base)),
                    'p025': float(np.percentile(share_base, 2.5)),
                    'p975': float(np.percentile(share_base, 97.5)),
                    'meanValue_2030': float(share_2030.mean()),
                    'meanValue_2050': float(share_2050.mean()),
                    'medianValue_2050': float(q50_med),
                    'p025_2050': float(q50_lo),
                    'p975_2050': float(q50_hi),
                    'basis': (f'{klass} stoichiometric sintered NdFeB with '
                              f'logistic GBD adoption (2020 base -> 2030/2050)'
                              if params.scenario.magnet_stoichiometry_mode == 'stoichiometric_gbd'
                              else f'{klass} raw workbook static bounds'),
                })

                b_col = bulk[:, index]
                g_col = gbd[:, index]
                if float(max(b_col.max(), g_col.max())) <= 0.0:
                    continue

                # Exact element fraction matrix (draws, n_years):
                # constant across years for Fe/Co/B/Al/Cu/Nb/Ga; GBD-evolving for Nd/Pr/Dy/Tb.
                if np.all(b_col == g_col):
                    eff_scale = mag_year_scales * b_col[:, None]
                else:
                    w_ty = (1.0 - gbd_adoption) * b_col[:, None] + gbd_adoption * g_col[:, None]
                    eff_scale = mag_year_scales * w_ty

                m_arr, med_arr, lo_arr, hi_arr, _ = _summarise_scaled_2d(
                    magnet_draws, eff_scale)

                temp_c = params.data.magnet_grade_temperature[klass]
                for volts in voltages:
                    for yi, year in enumerate(years):
                        for position, torque in enumerate(torques):
                            mass_rows.append({
                                'grade_scenario': klass,
                                'is_base': is_base,
                                'componentKeyLevel1': motor,
                                'componentKeyLevel2': component,
                                'materialClass': magnet_key,
                                'element': element,
                                'parameterCode': params.data.element_of_material,
                                'torque_nm': torque,
                                'productionYear': year,
                                'voltageClass': volts,
                                'grade_class': klass,
                                'TmaxOperating_C': temp_c,
                                'meanValue': float(m_arr[yi, position]),
                                'medianValue': float(med_arr[yi, position]),
                                'p025': float(lo_arr[yi, position]),
                                'p975': float(hi_arr[yi, position]),
                            })

    return (pd.DataFrame(em_rows), pd.DataFrame(mass_rows), fractions)


def heavy_rare_earth_scenarios(element_mass: pd.DataFrame,
                               params: Params) -> pd.DataFrame:
    """
    What the grade scenario costs in dysprosium and terbium, side by side.

    The table the scenario exists to produce: per motor type and element, the
    base case and each alternative, and the ratio between them. Read at the base
    year and base voltage -- the year and voltage factors are common to every
    scenario, so they would cancel in the ratio anyway.
    """
    if element_mass.empty:
        return pd.DataFrame()

    heavy = element_mass[
        element_mass.element.isin(['Dy', 'Tb']) &
        (element_mass.productionYear == params.scenario.base_year) &
        (element_mass.voltageClass == params.scenario.base_voltage)]
    if heavy.empty:
        return pd.DataFrame()

    base_class = list(params.run.magnet_grade_scenarios)[0]
    rows = []
    for (motor, element, torque), block in heavy.groupby(
            ['componentKeyLevel1', 'element', 'torque_nm']):
        by_class = block.set_index('grade_class').meanValue
        base = by_class.get(base_class, np.nan)
        for klass, value in by_class.items():
            rows.append({
                'componentKeyLevel1': motor,
                'element': element,
                'torque_nm': torque,
                'grade_class': klass,
                'TmaxOperating_C': params.data.magnet_grade_temperature[klass],
                'kg_per_vehicle': value,
                'base_class': base_class,
                'times_base': (value / base if base and not np.isnan(base)
                               else np.nan),
            })
    return pd.DataFrame(rows).sort_values(
        ['componentKeyLevel1', 'element', 'torque_nm', 'TmaxOperating_C'])


def figure_distributions(draws_out: dict, params: Params, out_path: str,
                         torque: float = 400.0,
                         epistemic: dict | None = None) -> str:
    """
    200'000-simulation distributions and full-epistemic trajectories across all
    drive configurations at 400 Nm (one color = one drive configuration).
    """
    plt = _configure_matplotlib()
    from matplotlib.lines import Line2D
    from src.params_schema import years_wanted

    grid = years_wanted(params.run.torque_grid)
    column = min(range(len(grid)), key=lambda i: abs(grid[i] - torque))
    years = years_wanted(params.run.years)
    if epistemic is None:
        epistemic = epistemic_scales(params)

    figure, axes = plt.subplots(2, 2, figsize=(9.8, 6.8))

    # ---- top-left: total motor mass distribution at 400 Nm (2020) --------
    axis = axes[0, 0]
    for motor, colour in MOTOR_COLOURS.items():
        arrays = [array for (this, _c, _s, _m), array in draws_out.items()
                  if this == motor]
        if not arrays:
            continue
        total = np.zeros(arrays[0].shape[0], dtype=np.float64)
        for array in arrays:
            total += array[:, column]
        axis.hist(total, bins=120, histtype='step', lw=2.0, density=True,
                  color=colour)
    axis.set_title('Total motor mass (2020)', fontsize=11, weight='normal')
    axis.set_xlabel('Mass (kg)', fontsize=9.2)
    axis.set_ylabel('Density', fontsize=9.2)

    # ---- top-right: permanent magnet distribution at 400 Nm (2020) -------
    axis = axes[0, 1]
    for motor, colour in MOTOR_COLOURS.items():
        arrays = [array for (this, _c, _s, material), array in draws_out.items()
                  if this == motor and material == 'magnet']
        if not arrays:
            continue
        total = np.zeros(arrays[0].shape[0], dtype=np.float64)
        for array in arrays:
            total += array[:, column]
        axis.hist(total, bins=120, histtype='step', lw=2.0, density=True,
                  color=colour)
    axis.set_title('Permanent magnet mass (2020)', fontsize=11, weight='normal')
    axis.set_xlabel('Mass (kg)', fontsize=9.2)
    axis.set_ylabel('Density', fontsize=9.2)

    def over_time(axis, only, title: str) -> None:
        for motor, colour in MOTOR_COLOURS.items():
            by_material = {}
            for (this, _component, _sub, material), array in draws_out.items():
                if this != motor or (only is not None and material != only):
                    continue
                by_material[material] = (by_material.get(material, 0.0)
                                         + array[:, column].astype(np.float64))
            if not by_material:
                continue
            median, p20, p80, low, high = [], [], [], [], []
            for yi, year in enumerate(years):
                total = np.zeros(next(iter(by_material.values())).shape[0])
                for material, draws_for_material in by_material.items():
                    total += draws_for_material * epistemic['year_scales'][material][:, yi]
                q025, q20, q50, q80, q975 = np.percentile(
                    total, [2.5, 20.0, 50.0, 80.0, 97.5])
                median.append(q50)
                p20.append(q20)
                p80.append(q80)
                low.append(q025)
                high.append(q975)
            axis.plot(years, median, lw=2.0, color=colour,
                      label=MOTOR_LABEL[motor])
            axis.fill_between(years, low, high, color=colour, alpha=0.11, lw=0)
            axis.fill_between(years, p20, p80, color=colour, alpha=0.18, lw=0)
        _mark_measured(axis, params, years)
        axis.set_title(title, fontsize=11, weight='normal')
        axis.set_ylabel('Mass (kg)', fontsize=9.2)
        axis.set_xlabel('Year', fontsize=9.2)
        axis.set_ylim(bottom=0)

    over_time(axes[1, 0], None, 'Total motor mass (2010-2070)')
    over_time(axes[1, 1], 'magnet', 'Permanent magnet mass (2010-2070)')

    handles, labels = axes[1, 0].get_legend_handles_labels()
    handles.append(Line2D([0], [0], color=USWDS_SLATE, lw=1.0, ls='--', alpha=0.65))
    labels.append('2020 base')
    figure.legend(handles, labels, loc='lower center', ncol=4, fontsize=9.0,
                  frameon=False, bbox_to_anchor=(0.5, 0.03))
    figure.text(0.5, 0.005,
                'Curves with close medians lie on top of one another.',
                ha='center', va='bottom', fontsize=8.2, color=INK)
    figure.suptitle(
        'Motor mass distributions and 2010-2070 trajectories at 400 Nm',
        fontsize=11.5, weight='normal', y=0.985)
    figure.tight_layout(rect=(0, 0.11, 1, 0.955))
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


def figure_grade_scenarios(element_mass: pd.DataFrame, fractions: dict,
                           draws_out: dict, params: Params,
                           out_path: str, torque: float = 400.0) -> str:
    """Heavy rare-earth (dysprosium and terbium) sensitivity to magnet temperature grade."""
    plt = _configure_matplotlib()
    from matplotlib.lines import Line2D
    from src.params_schema import years_wanted

    grid = years_wanted(params.run.torque_grid)
    column = min(range(len(grid)), key=lambda i: abs(grid[i] - torque))
    years = years_wanted(params.run.years)
    scenarios = list(params.run.magnet_grade_scenarios)
    base_class = scenarios[0] if scenarios else ''
    motor = 'PMElectricMotors'

    arrays = [array for (this, _c, _s, material), array in draws_out.items()
              if this == motor and material == 'magnet']
    magnet = np.zeros(arrays[0].shape[0], dtype=np.float64)
    for array in arrays:
        magnet += array[:, column]

    element_names = {'Dy': 'Dysprosium', 'Tb': 'Terbium'}

    def grade_label(klass: str) -> str:
        temp = params.data.magnet_grade_temperature[klass]
        suffix = ' (base)' if klass == base_class else ''
        return f'{temp} °C{suffix}'

    # Wide A4-landscape aspect keeps every distribution panel width/height > 1.0
    figure, axes = plt.subplots(1, 3, figsize=(9.8, 4.4))

    for panel, element in enumerate(('Dy', 'Tb')):
        axis = axes[panel]
        for klass in scenarios:
            names, drawn = fractions[(motor, klass)]
            share = drawn[:, names.index(element)]
            mass = magnet * share
            if mass.max() <= 0:
                continue
            axis.hist(mass, bins=100, histtype='step', lw=2.0, density=True,
                      color=GRADE_COLOURS.get(klass, USWDS_CHARCOAL))
        axis.set_title(f'{element_names[element]} (2020)',
                       fontsize=11, weight='normal')
        axis.set_xlabel('Mass (kg)', fontsize=9.2)
        if panel == 0:
            axis.set_ylabel('Density', fontsize=9.2)

    axis = axes[2]
    heavy = element_mass[(element_mass.componentKeyLevel1 == motor) &
                         (element_mass.element == 'Dy') &
                         (element_mass.torque_nm == grid[column]) &
                         (element_mass.voltageClass == params.scenario.base_voltage)]
    for klass in scenarios:
        block = heavy[heavy.grade_class == klass].sort_values('productionYear')
        if block.empty:
            continue
        colour = GRADE_COLOURS.get(klass, USWDS_CHARCOAL)
        axis.plot(block.productionYear, block.medianValue, lw=2.0, color=colour,
                  label=grade_label(klass))
        axis.fill_between(block.productionYear, block.p025, block.p975,
                          color=colour, alpha=0.16, lw=0)
    _mark_measured(axis, params, years)
    axis.set_title('Dysprosium (2010-2070)', fontsize=11, weight='normal')
    axis.set_xlabel('Year', fontsize=9.2)
    axis.set_ylabel('Mass (kg)', fontsize=9.2)
    axis.set_ylim(bottom=0)

    handles, labels = axes[2].get_legend_handles_labels()
    handles.append(Line2D([0], [0], color=USWDS_SLATE, lw=1.0, ls='--', alpha=0.65))
    labels.append('2020 base')
    figure.legend(handles, labels, loc='lower center', ncol=4, fontsize=9.0,
                  frameon=False, bbox_to_anchor=(0.5, 0.008))
    figure.suptitle(
        'Heavy rare-earth demand by magnet grade (400 Nm)',
        fontsize=11.5, weight='normal', y=0.98)
    figure.tight_layout(rect=(0, 0.085, 1, 0.93))
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


def write_draws(draws_out: dict, params: Params, directory: str,
                epistemic: dict | None = None,
                chemistry_pairs: dict | None = None) -> pd.DataFrame:
    """
    Write the 200,000 base-year simulations AND the 100% exact factored
    epistemic multiplier arrays (`epistemic_*.npy`) to `directory`, pruning
    stale orphan `*__draws.npy` files so `draws/` contains only current outputs.
    """
    os.makedirs(directory, exist_ok=True)
    from src.params_schema import years_wanted

    grid = years_wanted(params.run.torque_grid)
    years = years_wanted(params.run.years)

    with open(os.path.join(directory, 'torque_grid.txt'), 'w') as handle:
        handle.write('\n'.join(str(int(torque)) for torque in grid) + '\n')

    def _named(part, absent: str) -> str:
        if part is None or (isinstance(part, float) and np.isnan(part)):
            return absent
        return str(part)

    expected_draw_files = set()
    manifest, scales = [], []
    for (motor, component, sub, klass), array in sorted(
            draws_out.items(), key=lambda item: tuple(str(part) for part in item[0])):
        name = '__'.join([_named(motor, 'motor'), _named(component, 'whole'),
                          _named(sub, 'all'), _named(klass, 'material')])
        fname = f'{name}__draws.npy'
        expected_draw_files.add(fname)
        path = os.path.join(directory, fname)
        np.save(path, array)
        manifest.append({
            'file': fname,
            'componentKeyLevel1': motor,
            'componentKeyLevel2': component,
            'componentKeyLevel3': sub,
            'materialClass': klass,
            'draws': array.shape[0],
            'torque_points': array.shape[1],
            'dtype': str(array.dtype),
            'mbytes': round(array.nbytes / 1e6, 1),
            'basis': f'base year {params.scenario.base_year}, '
                     f'{params.scenario.base_voltage} V, before year and '
                     f'voltage scaling',
            'seed': params.monte_carlo.seed,
        })
        for volts, copper_factor in params.scenario.copper_mass.items():
            voltage_scale = _voltage_scale(component, klass, copper_factor)
            for year in years:
                scales.append({
                    'file': fname,
                    'componentKeyLevel1': motor,
                    'componentKeyLevel2': component,
                    'componentKeyLevel3': sub,
                    'materialClass': klass,
                    'productionYear': year,
                    'voltageClass': volts,
                    'scale': factor(year, klass, params) * voltage_scale,
                })

    # Remove stale orphan base draw files from previous runs.
    for entry in os.listdir(directory):
        if entry.endswith('__draws.npy') and entry not in expected_draw_files:
            os.remove(os.path.join(directory, entry))

    manifest = pd.DataFrame(manifest)
    manifest.to_csv(os.path.join(directory, 'draws_manifest.csv'), index=False)
    pd.DataFrame(scales).to_csv(os.path.join(directory, 'draw_scales.csv'),
                                index=False)

    if epistemic is None:
        epistemic = epistemic_scales(params)
    if chemistry_pairs is None:
        chemistry_pairs = {
            klass: magnet_element_pair_draws(
                params, 'PMElectricMotors', params.monte_carlo.draws,
                grade_class=klass)
            for klass in params.run.magnet_grade_scenarios
        }
    write_epistemic_draws(epistemic, chemistry_pairs, params, directory)
    return manifest


def verify_by_torque(grid: pd.DataFrame, corrected: pd.DataFrame,
                     params) -> pd.DataFrame:
    """
    How well the torque fit reproduces the values it was fitted on.

    NOT A GOODNESS OF FIT FOR ITS OWN SAKE. The grid replaces the segment
    dimension, so the only honest question is whether a torque and a year give
    back what the segment rows say. This compares the fitted value at each
    segment's own torque against that segment's own mass.
    """
    frame = corrected.copy()
    if 'materialClass' not in frame.columns:
        frame['materialClass'] = [material_class(row)
                                  for _, row in frame.iterrows()]
    frame = frame[(frame.parameterCode == params.data.material_of_component)]
    frame = frame.dropna(subset=['meanValue', 'torque_min']).copy()
    frame['torque'] = (frame.torque_min + frame.torque_max) / 2.0

    base = grid[(grid.productionYear == params.scenario.base_year) &
                (grid.voltageClass == params.scenario.base_voltage)]

    rows = []
    for (motor, klass), block in frame.groupby(['componentKeyLevel1',
                                                'materialClass']):
        actual = block.groupby('torque')['meanValue'].sum()
        curve = base[(base.componentKeyLevel1 == motor) &
                     (base.materialClass == klass)]
        if curve.empty or actual.empty:
            continue
        predicted_by_torque = curve.groupby('torque_nm')['meanValue'].sum()
        fitted = np.interp(actual.index, predicted_by_torque.index,
                           predicted_by_torque.values)
        residual = fitted - actual.values
        denominator = ((actual.values - actual.values.mean()) ** 2).sum()
        rows.append({
            'motor': motor, 'material': klass, 'n': len(actual),
            'mean_kg': actual.mean(),
            'mean_abs_error_kg': np.abs(residual).mean(),
            'mean_abs_error_pct': np.abs(residual).mean() / actual.mean(),
            'max_abs_error_kg': np.abs(residual).max(),
            'r2': 1 - (residual ** 2).sum() / denominator if denominator else np.nan,
        })
    return pd.DataFrame(rows).sort_values(['motor', 'material'])


def figure_by_torque(grid: pd.DataFrame, params, out_path: str,
                     corrected: pd.DataFrame = None,
                     draws_out: dict | None = None) -> str:
    """
    Each material against torque (permanent-magnet drive, 400 V), with true
    drawn 95% and 60% bands (never summed percentiles) and real segment points.
    """
    plt = _configure_matplotlib()
    from src.params_schema import years_wanted

    motor = 'PMElectricMotors'
    years = [params.scenario.base_year, 2040, 2070]
    torque_vals = np.array(years_wanted(params.run.torque_grid), dtype=float)
    block = grid[(grid.componentKeyLevel1 == motor) &
                 (grid.voltageClass == params.scenario.base_voltage)]
    if block.empty:
        raise ValueError(f'no rows for {motor}')

    observed = {}
    if corrected is not None:
        frame = corrected.copy()
        if 'materialClass' not in frame.columns:
            frame['materialClass'] = [material_class(row)
                                      for _, row in frame.iterrows()]
        frame = frame[(frame.componentKeyLevel1 == motor) &
                      (frame.parameterCode == params.data.material_of_component)]
        frame = frame.dropna(subset=['meanValue', 'torque_min']).copy()
        frame['torque'] = (frame.torque_min + frame.torque_max) / 2.0
        for klass, part in frame.groupby('materialClass'):
            # Quadrature error bar on observed points when a material combines
            # two components (stator+rotor lamination or shaft+gearbox steel).
            means_s = part.groupby('torque')['meanValue'].sum()
            sig_low = np.sqrt(
                part.assign(dl=np.maximum(0.0, part.meanValue - part.p025) ** 2)
                .groupby('torque')['dl'].sum())
            sig_high = np.sqrt(
                part.assign(dh=np.maximum(0.0, part.p975 - part.meanValue) ** 2)
                .groupby('torque')['dh'].sum())
            observed[klass] = (means_s, sig_low, sig_high)

    classes = [k for k in MATERIAL_COLOUR if k in set(block.materialClass)]
    figure, axes = plt.subplots(2, 3, figsize=(9.6, 6.4))
    flat_axes = axes.ravel()
    high_obs = float(block.torque_high.max())
    fades = [1.0, 0.58, 0.32]

    for idx, klass in enumerate(classes):
        axis = flat_axes[idx]
        colour = MATERIAL_COLOUR[klass]
        rows = block[block.materialClass == klass]

        # True drawn percentiles summed across components of this material.
        drawn_sum = None
        if draws_out:
            parts = [arr.astype(np.float64)
                     for (m, _c, _s, k), arr in draws_out.items()
                     if m == motor and k == klass]
            if parts:
                drawn_sum = sum(parts)
        if drawn_sum is not None:
            q025, q20, q50, q80, q975 = np.percentile(
                drawn_sum, [2.5, 20.0, 50.0, 80.0, 97.5], axis=0)
            axis.fill_between(torque_vals, q025, q975, color=colour,
                              alpha=0.14, lw=0)
            axis.fill_between(torque_vals, q20, q80, color=colour,
                              alpha=0.22, lw=0)
            idx500 = int(np.argmin(np.abs(torque_vals - 500.0)))
            width_500 = float((q975[idx500] - q025[idx500]) / max(q50[idx500], 1e-12))
            for fade, year in zip(fades, years):
                sc = factor(year, klass, params)
                axis.plot(torque_vals, q50 * sc, lw=2.0, color=colour,
                          alpha=fade, label=str(year) if idx == 0 else None)
        else:
            base_rows = rows[rows.productionYear == params.scenario.base_year]
            band = base_rows.pivot_table(index='torque_nm',
                                         values=['p025', 'p975'], aggfunc='sum')
            axis.fill_between(band.index, band.p025, band.p975, color=colour,
                              alpha=0.18, lw=0)
            for fade, year in zip(fades, years):
                line = rows[rows.productionYear == year].pivot_table(
                    index='torque_nm', values='meanValue', aggfunc='sum')
                axis.plot(line.index, line.meanValue, lw=2.0, color=colour,
                          alpha=fade, label=str(year) if idx == 0 else None)
            width_500 = float(((band.p975 - band.p025) /
                               base_rows.groupby('torque_nm').meanValue.sum())
                              .reindex([500.0]).iloc[0])

        if klass in observed:
            values, err_lo, err_hi = observed[klass]
            axis.errorbar(values.index, values.values,
                          yerr=[err_lo.values, err_hi.values],
                          fmt='o', ms=4.5, mfc='white', mec='#222222', mew=1.1,
                          ecolor='#222222', elinewidth=0.9, capsize=2.0,
                          ls='none', zorder=9,
                          label='Segment data (95% interval)' if idx == 0 else None)

        axis.axvspan(high_obs, float(block.torque_nm.max()), color=USWDS_SLATE,
                     alpha=0.07, lw=0)
        axis.set_title(f'{MATERIAL_LABEL[klass]} (±{width_500 / 2:.0%} at 500 Nm)',
                       fontsize=11.0, weight='normal')
        axis.set_xlabel('Vehicle torque (Nm)', fontsize=9.2)
        axis.set_ylabel('Mass per vehicle (kg)', fontsize=9.2)
        axis.set_ylim(bottom=0)
        axis.xaxis.set_major_formatter(_swiss_formatter())

    # Free 6th panel holds the shared legend cleanly outside all data panels.
    from matplotlib.patches import Patch
    legend_ax = flat_axes[len(classes)]
    legend_ax.axis('off')
    handles, labels = flat_axes[0].get_legend_handles_labels()
    handles.extend([
        Patch(facecolor=MATERIAL_COLOUR['magnet'], alpha=0.28, edgecolor='none'),
        Patch(facecolor=MATERIAL_COLOUR['magnet'], alpha=0.14, edgecolor='none'),
        Patch(facecolor=USWDS_SLATE, alpha=0.10, edgecolor='none'),
    ])
    labels.extend([
        '60% interval (2020)',
        '95% interval (2020)',
        'Beyond fitted torque range',
    ])
    legend_ax.legend(handles, labels, loc='center', frameon=False, fontsize=9.0,
                     labelspacing=0.65)

    figure.suptitle(
        'Permanent-magnet drive material mass against torque (400 V; secondary raw materials first)',
        fontsize=11.5, weight='normal', y=0.98)
    figure.tight_layout(rect=(0, 0.0, 1, 0.94))
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


def figure_all_types(grid: pd.DataFrame, params, out_path: str,
                     corrected: pd.DataFrame = None,
                     draws_out: dict | None = None,
                     epistemic: dict | None = None) -> str:
    """
    All drive configurations against torque, with true drawn total-mass
    95% and 60% bands (2x4 A4 landscape, legend in free panel).
    """
    plt = _configure_matplotlib()
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from src.params_schema import years_wanted

    years = [params.scenario.base_year, 2045, 2070]
    all_years = years_wanted(params.run.years)
    fades = [1.0, 0.58, 0.32]
    torque_vals = np.array(years_wanted(params.run.torque_grid), dtype=float)
    motors = [m for m in params.run.motors if m in set(grid.componentKeyLevel1)]
    sheets = machines().set_index('name')
    if epistemic is None:
        epistemic = epistemic_scales(params)

    n_cols = 4 if len(motors) > 5 else 3
    figure, axes = plt.subplots(2, n_cols, figsize=(9.8, 6.7))
    flat_axes = axes.ravel()

    short_motor_titles = {
        'PMElectricMotors': 'Permanent-magnet',
        'PMaSynRMElectricMotors': 'Reluctance (PM-assisted)',
        'IMandPMElectricMotors': 'Induction + PM',
        'IMElectricMotors': 'Pure induction',
        'EESMElectricMotors': 'Externally excited',
        'axialFluxPMElectricMotors': 'Axial-flux',
        'dualRotorRadialPMElectricMotors': 'Dual-rotor radial',
    }
    anchor_pos_map = {
        'BMW i3 PM-SynRM': (12, -2, 'left', 'center'),
        'Drexler IM composite': (12, -4, 'left', 'center'),
        'YASA YM360-400': (12, 2, 'left', 'center'),
        'DeepDrive CD 450': (16, -20, 'left', 'top'),
    }

    for idx, motor in enumerate(motors):
        axis = flat_axes[idx]
        block = grid[(grid.componentKeyLevel1 == motor) &
                     (grid.voltageClass == params.scenario.base_voltage)]
        fitted = motor not in params.run.spec_composition
        colour = USWDS_BLUE if fitted else USWDS_GREEN

        by_mat = {}
        if draws_out:
            for (m, _c, _s, klass), arr in draws_out.items():
                if m == motor:
                    by_mat[klass] = (by_mat.get(klass, 0.0)
                                     + arr.astype(np.float64))

        y_peak = 0.0
        if by_mat:
            for fade, year in zip(fades, years):
                yi = all_years.index(year)
                tot_y = sum(arr * epistemic['year_scales'][k][:, yi:yi + 1]
                            for k, arr in by_mat.items())
                q025, q20, q50, q80, q975 = np.percentile(
                    tot_y, [2.5, 20.0, 50.0, 80.0, 97.5], axis=0)
                y_peak = max(y_peak, float(q975.max()))
                axis.fill_between(torque_vals, q025, q975, color=colour,
                                  alpha=0.13 * fade, lw=0)
                if year == params.scenario.base_year:
                    axis.fill_between(torque_vals, q20, q80, color=colour,
                                      alpha=0.22, lw=0)
                axis.plot(torque_vals, q50, lw=2.0, color=colour, alpha=fade,
                          label=f'{year}' if idx == 0 else None)
            tot_base = sum(by_mat.values())
            qb025, qb50, qb975 = np.percentile(tot_base, [2.5, 50.0, 97.5], axis=0)
            width = float(((qb975 - qb025) / (2 * np.maximum(qb50, 1e-12))).mean())
        else:
            for fade, year in zip(fades, years):
                rows = block[block.productionYear == year]
                total = rows.groupby('torque_nm')[['meanValue', 'p025',
                                                   'p975']].sum()
                y_peak = max(y_peak, float(total.p975.max()))
                axis.fill_between(total.index, total.p025, total.p975,
                                  color=colour, alpha=0.13 * fade, lw=0)
                axis.plot(total.index, total.meanValue, lw=2.0, color=colour,
                          alpha=fade, label=f'{year}' if idx == 0 else None)
            base_rows = block[block.productionYear == params.scenario.base_year]
            total = base_rows.groupby('torque_nm')[['meanValue', 'p025',
                                                    'p975']].sum()
            width = float(((total.p975 - total.p025) /
                           (2 * total.meanValue)).mean())

        if not fitted:
            anchor_name = params.run.spec_composition[motor]['anchor']
            if anchor_name in sheets.index:
                anchor = sheets.loc[anchor_name]
                anchor_t = float(anchor.torque_shaft)
                anchor_m = float(anchor.mass_kg)
                if anchor_t <= torque_vals[-1]:
                    axis.plot([anchor_t], [anchor_m], marker='*', ms=9.5,
                              color=USWDS_VERMILION, mec='white', mew=0.8,
                              ls='none', zorder=9)
                    short_a = (anchor_name
                               .replace('BMW i3 PM-SynRM', 'BMW i3')
                               .replace('Drexler IM composite', 'Drexler')
                               .replace('YASA YM360-400', 'YASA YM360')
                               .replace('DeepDrive CD 450', 'CD 450'))
                    dx, dy, ha, va = anchor_pos_map.get(anchor_name, (10, -14, 'left', 'top'))
                    axis.annotate(f'{short_a}\n({anchor_m:.0f} kg)',
                                  xy=(anchor_t, anchor_m),
                                  xytext=(dx, dy), textcoords='offset points',
                                  ha=ha, va=va, fontsize=8.0, color=INK)

        axis.set_title(f'{short_motor_titles.get(motor, motor)}\n(±{width:.0%})',
                       fontsize=11.0, weight='normal', pad=6)
        axis.set_xlabel('Torque (Nm)', fontsize=9.2)
        if idx % n_cols == 0:
            axis.set_ylabel('Total mass (kg)', fontsize=9.2)
        axis.set_ylim(0, max(y_peak * 1.18, 50.0))
        axis.xaxis.set_major_formatter(_swiss_formatter())

    for extra_idx in range(len(motors), len(flat_axes)):
        flat_axes[extra_idx].axis('off')
    legend_ax = flat_axes[len(motors)]
    handles = [
        Line2D([0], [0], color=USWDS_BLUE, lw=2.0, label='Segment fit (2020)'),
        Line2D([0], [0], color=USWDS_BLUE, lw=2.0, alpha=0.58, label='2045 projection'),
        Line2D([0], [0], color=USWDS_BLUE, lw=2.0, alpha=0.32, label='2070 projection'),
        Line2D([0], [0], color=USWDS_GREEN, lw=2.0, label='Anchor model (2020)'),
        Line2D([0], [0], marker='*', color='w', markerfacecolor=USWDS_VERMILION,
               ls='none', markersize=10, label='Anchor datasheet'),
        Patch(facecolor=USWDS_BLUE, alpha=0.16, edgecolor='none', label='95% and 60% bands'),
    ]
    legend_ax.legend(handles=handles, loc='center', frameon=False, fontsize=9.0,
                     labelspacing=0.6)

    figure.suptitle(
        f'Total mass per vehicle against torque for all {len(motors)} traction-motor categories (400 V)',
        fontsize=11.5, weight='normal', y=0.985)
    figure.tight_layout(rect=(0, 0.0, 1, 0.94), h_pad=1.6, w_pad=1.2)
    figure.savefig(out_path, dpi=200)
    plt.close(figure)
    return out_path


# ================================================ 9 STOCK AND FLOW EXPORT
# ======================================================================
# The house-schema keys the stock-and-flow model joins on. Read from the
# consolidated workbook rather than written here, so a change there travels.
SEGMENT_KEYS = ['productKeyLevel1', 'productKeyLevel2', 'productKeyLevel3']


def export_stock_and_flow(grid: pd.DataFrame, corrected: pd.DataFrame,
                          params: Params,
                          draws_out: dict | None = None,
                          epistemic: dict | None = None) -> pd.DataFrame:
    """
    The composition file for `RAWCLICStockAndFlow/code/04_03_tractionmotors.py`.

    Evaluates the 200,000 base draws at every segment's exact torque and
    combines them per draw with the exact factored epistemic year and voltage
    scale arrays (`base(d, seg) * year_scale(d, y) * volt_scale(d, v)`), so
    every reported `meanValue`, `medianValue`, `p025`, `p975`, and `STD`
    carries 100% of joint epistemic + aleatory uncertainty.
    """
    from src.params_schema import years_wanted

    keys = corrected[SEGMENT_KEYS + ['componentKeyLevel0']].drop_duplicates()
    keys = keys.dropna(subset=['productKeyLevel3']).reset_index(drop=True)

    ranges = load_fleet_ranges(params)
    segment_torque = {segment: (low + high) / 2.0
                      for segment, (low, high, _) in ranges.items()}
    seg_rows = [row for _, row in keys.iterrows()
                if row.productKeyLevel3 in segment_torque]
    seg_torques = np.array([segment_torque[r.productKeyLevel3] for r in seg_rows],
                           dtype=float)

    if epistemic is None:
        epistemic = epistemic_scales(params)
    years = years_wanted(params.run.years)
    voltages = list(epistemic['voltages'])
    volt_copper = epistemic['voltage_copper']
    grid_torques = np.array(years_wanted(params.run.torque_grid), dtype=float)
    year_basis_list = [_year_basis(y, params) for y in years]

    # Collect unique (motor, component, sub, material_key, klass) metadata once.
    meta_cols = ['componentKeyLevel1', 'componentKeyLevel2', 'componentKeyLevel3',
                 'materialKeyLevel1', 'materialClass']
    base_slice = grid[(grid.productionYear == params.scenario.base_year) &
                      (grid.voltageClass == params.scenario.base_voltage)]
    meta = base_slice.groupby(meta_cols, dropna=False).agg(
        n_segments=('n_segments', 'first'),
        slope_borrowed=('slope_borrowed', 'first'),
    ).reset_index()

    rows = []
    for _, mrow in meta.iterrows():
        motor = mrow['componentKeyLevel1']
        component = mrow['componentKeyLevel2']
        sub = mrow['componentKeyLevel3']
        material_key = mrow['materialKeyLevel1']
        klass = mrow['materialClass']
        n_seg_fit = int(mrow['n_segments'])
        slope_borrowed = bool(mrow['slope_borrowed'])
        tier = ('tier1' if motor in ('PMElectricMotors', 'EESMElectricMotors',
                                     'IMandPMElectricMotors') else 'spec')

        key = (motor, component, sub, klass)
        arr = draws_out.get(key) if draws_out else None
        if arr is None and draws_out:
            clean_key = tuple(
                None if (isinstance(p, float) and np.isnan(p)) else p
                for p in key)
            arr = draws_out.get(clean_key)

        if arr is None or arr.shape[1] != len(grid_torques):
            continue

        # Interpolate all 200,000 draws across all 11 segments simultaneously.
        seg_base = np.empty((arr.shape[0], len(seg_rows)), dtype=np.float32)
        for si, torque in enumerate(seg_torques):
            if torque <= grid_torques[0]:
                v = arr[:, 0]
            elif torque >= grid_torques[-1]:
                v = arr[:, -1]
            else:
                upper = int(np.searchsorted(grid_torques, torque))
                lower = upper - 1
                w_t = (torque - grid_torques[lower]) / (grid_torques[upper] - grid_torques[lower])
                v = arr[:, lower] * (1.0 - w_t) + arr[:, upper] * w_t
            seg_base[:, si] = np.maximum(0.0, v)

        y_scales = epistemic['year_scales'][klass]
        scales_volt = _uses_voltage_scaling(component, klass)
        cached_base_stats = None
        mat_l0 = _material_level0(klass)
        unc_basis = ('drawn_epistemic' if params.scenario.use_epistemic_draws
                     else 'drawn')

        for vi, volts in enumerate(voltages):
            if scales_volt and volts != params.scenario.base_voltage:
                m_arr, med_arr, lo_arr, hi_arr, std_arr = _summarise_scaled_2d(
                    seg_base, y_scales, volt_vec=volt_copper[:, vi],
                    compute_std=True)
            else:
                if cached_base_stats is None:
                    cached_base_stats = _summarise_scaled_2d(
                        seg_base, y_scales, compute_std=True)
                m_arr, med_arr, lo_arr, hi_arr, std_arr = cached_base_stats

            for yi, year in enumerate(years):
                yb = year_basis_list[yi]
                for si, srow in enumerate(seg_rows):
                    mean = float(m_arr[yi, si])
                    if not np.isfinite(mean):
                        continue
                    rows.append({
                        'productKeyLevel1': srow.productKeyLevel1,
                        'productKeyLevel2': srow.productKeyLevel2,
                        'productKeyLevel3': srow.productKeyLevel3,
                        'productionYear': year,
                        'componentKeyLevel0': srow.componentKeyLevel0,
                        'componentKeyLevel1': motor,
                        'componentKeyLevel2': component,
                        'componentKeyLevel3': sub,
                        'materialKeyLevel0': mat_l0,
                        'materialKeyLevel1': material_key,
                        'materialKeyLevel2': None,
                        'materialKeyLevel3': None,
                        'materialKeyLevel4': None,
                        'materialClass': klass,
                        'parameterCode': params.data.material_of_component,
                        'parameter': 'mass of material (kg) in the component',
                        'voltageClass': volts,
                        'torque_nm': float(seg_torques[si]),
                        'meanValue': mean,
                        'medianValue': float(med_arr[yi, si]),
                        'value': mean,
                        'p025': float(lo_arr[yi, si]),
                        'p975': float(hi_arr[yi, si]),
                        'STD': float(std_arr[yi, si]),
                        'uncertaintyBasis': unc_basis,
                        'yearBasis': yb,
                        'nSegments': n_seg_fit,
                        'slopeBorrowed': slope_borrowed,
                        'sourceTier': tier,
                    })
    return pd.DataFrame(rows)


def _drawn_stats(draws_out: dict | None, key: tuple, torque: float,
                 curve: pd.DataFrame, cache: dict):
    """
    Mean, median, 2.5th, 97.5th and sd of the 200 000 draws at one torque.

    The draws are interpolated PER DRAW between the two bracketing grid
    torques -- exact, because the underlying fit is linear in torque between
    grid points -- clipped non-negative as defense-in-depth, and summarised
    once. Cached on (key, torque), because the same distribution serves every
    year and voltage class through a positive scalar.
    """
    if not draws_out:
        return None
    memo = cache.get((key, torque))
    if memo is not None:
        return memo

    array = draws_out.get(key)
    if array is None:
        same_key_empty_spelled_differently = tuple(
            None if (isinstance(part, float) and np.isnan(part)) else part
            for part in key)
        array = draws_out.get(same_key_empty_spelled_differently)
    if array is None:
        return None
    grid = np.asarray(curve.torque_nm.values, dtype=float)
    if array.shape[1] != len(grid):
        return None

    if torque <= grid[0]:
        values = array[:, 0].astype(np.float64)
    elif torque >= grid[-1]:
        values = array[:, -1].astype(np.float64)
    else:
        upper = int(np.searchsorted(grid, torque))
        lower = upper - 1
        span = grid[upper] - grid[lower]
        weight = (torque - grid[lower]) / span if span else 0.0
        values = (array[:, lower] * (1.0 - weight)
                  + array[:, upper] * weight).astype(np.float64)

    values = np.maximum(0.0, values)
    low, med, high = np.percentile(values, [2.5, 50.0, 97.5])
    memo = (float(values.mean()), float(med), float(low), float(high),
            float(values.std(ddof=1)))
    cache[(key, torque)] = memo
    return memo


def _material_level0(klass: str) -> str:
    """The house schema's top material level for one of our classes."""
    return {'lamination': 'ferrousMetals0', 'steel': 'ferrousMetals0',
            'copper': 'non-ferrousMetals', 'aluminium': 'non-ferrousMetals',
            'magnet': 'non-ferrousMetals'}.get(klass, 'non-ferrousMetals')
