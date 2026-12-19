"""
src/params_schema.py
====================

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE` at the root of the repository.

**EVERY SETTING FOR THIS PROJECT IS IN THIS FILE.** Open it, change a value,
press Run on `00_parameters.py`, then on the stages in order. Nothing is
passed on a command line: none of the stages takes an argument, because a
switch that only exists on a command line is a switch nobody sees.

`params.xlsx` and `documentation/PARAMETER_REFERENCE.md` are OUTPUTS of this
file. Editing either of them changes nothing.

WHAT THIS PROJECT IS
--------------------
What BEV traction motors are made of: components, the materials those
components are made of, and the elements in those materials -- for the years
the stock-and-flow model needs, so that
`RAWCLICStockAndFlow/code/04_03_tractionmotors.py` can multiply a fleet by a
composition.

THE SOLE SOURCE IS THE ZENODO CONSOLIDATED DATASET
--------------------------------------------------
`RAWCLIC_BEV_motor_consolidated_data_V1.xlsx`, 264 rows in the RAWCLIC house
schema. Everything this project produces rests on it, and where it is silent
this project has to say so rather than fill the gap from a report.

Two things it does NOT carry, and they shape everything here:

  * **NO ELEMENTS.** `materialKeyLevel3` and `materialKeyLevel4` are empty and
    there is no `e-m` row. Materials stop at `alloySteel` and `highCuAlloys2`.
    The element layer arrives as a separate workbook, derived from this same
    source -- `composition_file` below, empty until it exists.

  * **NO YEARS.** `productionYear` holds one value, `-2020`. One vintage. A
    2010-2070 trajectory is not in the data and cannot be read out of it; it
    is a modelling decision that has to be written down as one.

⚠️ AND THE REPORTS BESIDE IT ARE NOT A SECOND SOURCE. The critical review of
2026-09-18 marks as unconfirmed the motor mass, the stator and rotor
laminations, the stator copper, the shaft, the housing, the bearings, the
cooling hardware, the sensors, and every architecture share for 2030, 2035,
2040 and 2050. What it confirms is qualitative: NdFeB carries Nd and Pr with
optional Dy or Tb, Nd is about 29-32% of magnet mass, magnet mass falls in a
broad 0.5-3.0 kg traction range. Those are directions, not a bill of material.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field, fields


class ParameterError(ValueError):
    """Raised when a setting in this file cannot be used as written."""


# The roles a source may have. `data` may supply values into the dataset;
# `verification` may only be compared against it. METHODOLOGY.md §2.1 -- and
# it is enforced here rather than remembered, because a rule that lives only
# in prose is a rule that gets broken by whoever is in a hurry.
ROLES = ('data', 'verification')

# How far a number may be trusted. `tier1` is measured and in the house
# schema; `tier2` is everything else and has to be labelled wherever it is
# drawn. METHODOLOGY.md §2.
TIERS = ('tier1', 'tier2')

# The readers that exist. A source declares which shape its file is in, so
# that adding a source is a declaration and not a code change -- until the
# shape is genuinely new, which is what `READERS` makes visible.
READERS = ('house', 'bom', 'drexler', 'spec', 'fleet')


@dataclass
class DataParams:
    """Every source this project knows about, and what each one may be used for."""

    # ******************************************************************
    #  THE SOURCE REGISTRY. **ADD A SOURCE BY ADDING AN ENTRY HERE.**
    #
    #  Nothing else has to change. No stage names a file; every stage asks
    #  this registry for the sources it is entitled to, so a new bill of
    #  material becomes available to the whole project by being declared.
    #
    #  Each entry:
    #    file      path from the project root, and **A FILE THIS CODE OPENS
    #              LIVES IN `data/raw/`** -- Matthias 2026-09-21. That is the
    #              whole difference between the two places a source can sit:
    #              `data/raw/` is read by a reader in this file's registry,
    #              `documentation/` is read by a person and transcribed. The
    #              Drexler PDF is declared here and never opened, which is why
    #              it stays a document; the Zenodo workbook is opened on every
    #              run, which is why it does not.
    #              **BLANK MEANS DECLARED BUT NOT YET IN HAND** -- the source
    #              is known, the file is not here. That is not an error; it is
    #              the honest state of a source we have found and not yet
    #              obtained.
    #    sheet     worksheet, where it matters.
    #    role      'data'         may supply values into the dataset
    #              'verification' may ONLY be compared against it
    #    tier      'tier1' measured and in the house schema; 'tier2' else
    #    vintage   the year the DATA describes -- not when it was published
    #    published the year the source was issued
    #    covers    (first, last) -- THE YEARS THIS SOURCE MAY SUPPLY. Not
    #              when it was written: which years its numbers legitimately
    #              describe. A year outside this window is refused.
    #    horizon   'historic' only, today. NO SOURCE DESCRIBES THE FUTURE.
    #              Every year past the registry's coverage is a modelling
    #              decision built in §4 of METHODOLOGY.md, and it has to be
    #              visible as one rather than inherited from a measurement.
    #    reads     which reader in src/source.py understands the file
    #    citation  what a figure caption has to be able to say
    #
    #  ⚠️ `role` IS A GATE AND NOT A LABEL. A 'verification' source is
    #  refused by the data path, in code. METHODOLOGY.md §2.1: the age of a
    #  source applies to its WEIGHTS, and a source too old to supply a mass
    #  is too old to be quietly holding up a composition nobody checked.
    #  SAFE TO CHANGE: yes -- that is the point of this block.
    # ******************************************************************
    sources: dict[str, dict] = field(default_factory=lambda: {

        # TIER 1. The only measured source in the house schema. Dated
        # 29.05.2026 and reviewed by Valeo -- but it DESCRIBES 2020, and that
        # is what `covers` records.
        #
        # ⚠️ HISTORIC REVIEW ONLY. Decided 2026-09-18. The fleet it describes
        # is the 2020 fleet: 400 V, round-wire stators, magnets sized before
        # heavy-rare-earth reduction became a design driver. Read forward it
        # would assert that none of that changes, which is the one thing this
        # project exists to deny. It anchors the historic end of the
        # trajectory and supplies no year after 2020.
        'zenodo': dict(
            file='data/raw/RAWCLIC_BEV_motor_consolidated_data_V1.xlsx',
            sheet='consolidated_data',
            role='data', tier='tier1', vintage=2020, published=2026,
            # ONE VINTAGE, so one year. `productionYear` holds a single
            # value and nothing in the workbook describes 2010 or 2015; a
            # wider window here would be this file inventing coverage the
            # data does not have.
            covers=(2020, 2020), horizon='historic',
            reads='house',
            citation='RAWCLIC Deliverable 3.1, Harmonized datasets for '
                     'secondary RM sources for the twin transition, V1, '
                     '29.05.2026'),

        # THE UPSTREAM OF TIER 1, and the recent benchmark this project has
        # been looking for. Every mass in the consolidated dataset is a
        # regression through ITS data points, so it is not a second opinion
        # -- it is the first one, at full resolution and per machine rather
        # than per segment. It also settles what a component mass in the
        # consolidated file is supposed to mean, which is the one blocking
        # finding the audit cannot resolve from inside the data.
        'drexler2025': dict(
            file='documentation/TractionMotor/s00502-025-01331-3.pdf',
            sheet='',
            role='data', tier='tier2', vintage=2023, published=2025,
            # 31 VEHICLES OF MODEL YEARS 2018-2023, so the window is the model
            # years the sample actually contains -- not the year of
            # publication. The paper compares 2018-2021 against 2022-2023 and
            # that two-period split is the only time resolution it has.
            covers=(2018, 2023), horizon='historic',
            reads='drexler',
            citation='Drexler, D., Kampker, A., Born, H., et al. Advances in '
                     'electric motors: a review and benchmarking of product '
                     'design and manufacturing technologies. Elektrotech. '
                     'Inftech. 142, 312-345 (2025). '
                     'doi:10.1007/s00502-025-01331-3'),

        # THE FLEET ITSELF. 1438 battery-electric models from the EV
        # Database, with total power, total torque, drive layout, segment,
        # nominal battery voltage, kerb mass and availability dates.
        #
        # ⚠️ THIS IS THE SOURCE ZENODO'S TORQUES CAME FROM. The consolidated
        # description says torques per model are taken from the EV Database
        # and classified into segments, so this is not an independent check
        # of the masses -- but it IS an independent check of the TORQUE
        # RANGES, because it is a later snapshot of the same database.
        #
        # ⚠️ NO MASSES OF MOTOR PARTS. It gives what the vehicle delivers,
        # never what the motor is made of. It cannot fill a composition row.
        # What it does is say which torques the fleet actually contains, per
        # segment and per year, and therefore where the regressions are
        # interpolating and where they are inventing.
        'evdatabase': dict(
            file='data/raw/EV_details.csv',
            sheet='',
            role='data', tier='tier2', vintage=2026, published=2026,
            covers=(2011, 2026), horizon='historic',
            reads='fleet',
            citation='EV Database, ev-database.org, model details snapshot '
                     '2026-09; 1438 models'),

        # MANUFACTURER DATA SHEETS. Whole-machine mass and torque, for
        # topologies the consolidated dataset does not contain at all.
        # ⚠️ NOT A BILL OF MATERIAL -- a data sheet says what a machine
        # weighs, not what it is made of, so it cannot fill a composition
        # row. It bounds the sum instead, which is worth having: an axial
        # flux machine whose WHOLE mass is below a radial machine's active
        # parts at the same torque is a statement no regression through
        # radial motors can make.
        'yasa': dict(
            file='',            # transcribed in src/composition.py
            sheet='',
            role='data', tier='tier2', vintage=2019, published=2019,
            covers=(2019, 2019), horizon='historic',
            reads='spec',
            citation='YASA P400 R Product Sheet, Rev 13, June 2019, ID 22735, '
                     'yasa.com'),

        # VERIFICATION ONLY. Too old to supply a mass, and therefore -- §2.1
        # -- not a data source at any layer. Declared so that a comparison
        # against them is reproducible and so that nobody proposes them as
        # data again.
        'chalmers2018': dict(
            file='', sheet='',
            role='verification', tier='tier2', vintage=2017, published=2018,
            covers=(2017, 2017), horizon='historic',
            reads='bom',
            citation='Nordelof et al., A scalable life cycle inventory of an '
                     'electrical automotive traction machine, Int J LCA, '
                     'Part I (2017), Part II (2018)'),
        'munro2020': dict(
            file='', sheet='',
            role='verification', tier='tier2', vintage=2020, published=2020,
            covers=(2020, 2020), horizon='historic',
            reads='bom',
            citation='Munro & Associates, 10-motor benchmark (2020), paid'),
        'greet': dict(
            file='', sheet='',
            role='verification', tier='tier2', vintage=2020, published=2025,
            covers=(2020, 2020), horizon='historic',
            reads='bom',
            citation='Argonne National Laboratory, R&D GREET, vehicle '
                     'material composition'),
        'drexler2026': dict(
            file='', sheet='',
            role='verification', tier='tier2', vintage=2025, published=2026,
            covers=(2019, 2025), horizon='historic',
            reads='bom',
            citation='Drexler, D. M. W., Kampker, A., Born, H. C., '
                     'Hartmann, S., Schmaenk, F., & Dreyer, F. Review and '
                     'Benchmarking of Electric Motor Product Design and '
                     'Manufacturing Technologies from the Chinese Market. '
                     'Energies 19(21), 5324 (2026). doi:10.3390/en19215324 '
                     '(115 motors from 80 EVs; DARWIN/PEM)'),
    })

    # WHICH SOURCE IS THE BASE. The one every stage starts from, and the one
    # the audit checks. It has to be a 'data' source that is present.
    # SAFE TO CHANGE: yes.
    primary: str = 'zenodo'

    # ⚠️ WHICH READERS ACTUALLY DESCRIBE A COMPOSITION, as opposed to being
    # entitled to supply a year.
    #
    #   'house'    the consolidated dataset: kilograms per material. Yes.
    #   'drexler'  46 benchmarked machines, component statistics. Yes.
    #   'fleet'    the EV Database: power, torque, segment, drive. It says how
    #              big the machine has to be, never what it is made of.
    #   'spec'     a data sheet's whole-machine mass. A total, not a split --
    #              the split comes from `run.spec_composition`, which is ours.
    #   'bom'      verification only, and refused by the data path in code.
    #
    # THE DISTINCTION EARNED ITS PLACE. The run's closing warning counted every
    # year any data source covered, so with the EV Database spanning 2011-2026
    # it announced sixteen measured years out of sixty-one -- for a composition
    # with ONE vintage. It overstated the evidence by fifteen years in the one
    # line meant to stop exactly that.
    # SAFE TO CHANGE: yes, when a new reader supplies composition.
    composition_readers: tuple[str, ...] = ('house', 'drexler')

    # ⚠️ THE ELEMENT LAYER'S SOURCE, declared here like every other. Matthias's
    # own material-element definitions, copied from RAWCLICVehicleElectronics on
    # 2026-09-21 and extended with the grade-class temperature that project did
    # not need and this one does.
    #
    # `covers` is the whole range because a magnet grade's chemistry is not a
    # vintage: N48SH is N48SH in 2015 and in 2070. What changes over time is
    # WHICH grade a motor uses, and that is `run.magnet_grade`, not this file.
    # SAFE TO CHANGE: yes.
    element_source: dict = field(default_factory=lambda: {
        'file': os.path.join('data', 'raw',
                             '10_MaterialElementDefinitions.xlsx'),
        'sheet': 'PermanentMagnetNdFeB',
        'role': 'data', 'tier': 'tier2',
        'covers': (2010, 2070), 'horizon': 'historic',
        'reads': 'elements',
        'citation': 'Material element definitions, M. Roesslein, RAWCLIC; '
                    '28 sintered NdFeB grades, min/max per element. Grade-class '
                    'maximum working temperature and Curie temperature added '
                    '2026-09-21, see data.magnet_grade_temperature for their '
                    'sources.',
    })

    # THE ELEMENT COMPOSITION. It arrived on 2026-09-21 and this is no longer
    # blank: `10_MaterialElementDefinitions.xlsx`, Matthias's own file, giving
    # 28 sintered NdFeB grades as min/max per element. HANDOVER §7.2 -- "no
    # e-m rows anywhere, Nd, Pr, Dy and Tb cannot be reported" -- is what this
    # closes.
    #
    # ⚠️ THE MAGNET ONLY, AND THAT IS A DECISION. Matthias 2026-09-21: "At the
    # moment we keep it on the material level except for NdFeB." The workbook
    # also carries ElectricalSteel, Copper, CastAl and CastFeSteel, so lamination,
    # copper, aluminium and steel COULD be resolved to elements the same way --
    # silicon in the electrical steel, the full Cu and Al chemistry. They are
    # deliberately not, and the reason is that nothing downstream asks for them:
    # the magnet's elements are the ones under export control and the ones the
    # recovery model reads. Adding the other four would quadruple the element
    # rows to report silicon nobody has asked about.
    #
    # So `lamination`, `copper`, `steel` and `aluminium` stop at the material
    # level, on purpose, and that is not an omission to be tidied up later
    # without asking. SAFE TO CHANGE: yes, and the workbook already has what it
    # would take.
    composition_file: str = os.path.join('data', 'raw',
                                         '10_MaterialElementDefinitions.xlsx')
    composition_sheet: str = 'PermanentMagnetNdFeB'

    # THE THREE PARAMETER CODES, as the house schema spells them.
    #   c-p   this component, as a share of the product
    #   m-c   this material, as a share of the component
    #   e-m   this element, as a share of the material
    # SAFE TO CHANGE: no, unless the house schema changes.
    component_of_product: str = 'c-p'
    material_of_component: str = 'm-c'
    element_of_material: str = 'e-m'

    # ⚠️ THE TEMPERATURE A MAGNET LOSES ITS MAGNETISATION AT, BY GRADE CLASS.
    #
    # Matthias 2026-09-21: "Dy and Tb are essential for the inversion
    # temperature", and it is not in the element workbook. It is declared here
    # rather than only written into `data/raw/10_MaterialElementDefinitions.xlsx`
    # because that workbook is data and data is not in the repository -- a
    # mapping that exists only inside an untracked binary is a mapping that gets
    # lost. The same four columns are in the copy for anyone reading the file.
    #
    # TWO DIFFERENT TEMPERATURES, and only the first one a motor ever meets:
    #   maximum WORKING temperature   irreversible loss starts above it. The
    #                                 grade class. 80 C plain, 230 C for AH.
    #   Curie temperature ~320 C      ferromagnetism goes entirely. The same
    #                                 for every grade here, and 100 C beyond
    #                                 anything a traction motor sees.
    #
    # ⚠️ THE WORKING FIGURE IS A CLASS RATING, NOT A PROPERTY OF THE ALLOY. It
    # depends on the permeance coefficient of the actual magnet in its actual
    # magnetic circuit -- geometry and load line, not chemistry. Two magnets of
    # one grade in different rotors have different real limits. Treat it as the
    # label it is.
    #
    # WHY IT BELONGS IN A MATERIALS MODEL AT ALL. The suffix is a minimum
    # intrinsic coercivity class, and coercivity is bought with dysprosium and
    # terbium -- they raise the anisotropy field. So in the workbook Dy climbs
    # 0 -> 0.11 and Tb 0 -> 0.010 straight up this table, while Nd stays
    # 0.29-0.32 in every single row. The grade does not change the neodymium.
    # It changes the heavy rare earths, and those are the two elements China
    # placed under export licence in April 2025, which is why the operating
    # temperature a motor demands is a supply-chain quantity and not only an
    # engineering one.
    #
    # Sources: class ratings, radialmagnet.com/neodymium-magnet-temperature-
    # classes; Curie ~320 C, stanfordmagnets.com. Neither is in any source in
    # `sources` -- the received reports state the MECHANISM ("Dy and Tb can
    # improve high-temperature resistance to demagnetization") and no degrees.
    # SAFE TO CHANGE: yes, and a measured limit for a real rotor beats a class
    # rating every time.
    magnet_grade_temperature: dict[str, int] = field(default_factory=lambda: {
        'N': 80, 'M': 100, 'H': 120, 'SH': 150, 'UH': 180, 'EH': 200,
        'AH': 230,
    })

    # SAFE TO CHANGE: yes. Nominal for NdFeB; cobalt raises it, which is why
    # `Co` climbs with the grade class in the workbook alongside Dy.
    magnet_curie_temperature: int = 320

    # ⚠️ THE WORKBOOK'S `Nd` COLUMN IS DIDYMIUM: Nd AND Pr TOGETHER.
    #
    # Matthias 2026-09-21: "Nd and Pr are didymium, use the 29-32% for both
    # together." So the 0.29-0.32 in every row of PermanentMagnetNdFeB is the
    # rare-earth fraction, not the neodymium alone, and it is split here.
    #
    # ⚠️ THE WORKBOOK'S SEPARATE `Pr` COLUMN IS THEN NOT USED, and that is the
    # point of writing this down. Its 0-0.01 is an impurity specification; adding
    # it on top of a didymium total would count praseodymium twice, at a tenth
    # of its real size. Before this, the model reported Pr at 0.005 of magnet
    # mass -- about ten times too little, because it was reading an impurity
    # limit as a constituent.
    #
    # WHY THIS SPLIT. Praseodymium is not refined out of neodymium for magnet
    # use: didymium is reduced and alloyed as it comes, which is why NdPr oxide
    # is what trades. The share is taken from the received reports' own element
    # table -- Nd 0.25|0.38|0.55 kg and Pr 0.03|0.08|0.15 kg in one 150 kW motor
    # -- which gives Pr as 0.107|0.174|0.214 of the two. That brackets the
    # commercial 80:20 and 75:25 didymium grades from below, so it is the
    # conservative end of the convention rather than an invention.
    #
    # Drawn uniformly between the ends, per draw, like the rest of the chemistry.
    # SAFE TO CHANGE: yes -- a supplier's actual NdPr ratio beats this.
    praseodymium_share_of_didymium: tuple[float, float] = (0.107, 0.214)

    # ---- convenience, so no stage reaches into the registry by hand ----

    @property
    def consolidated_file(self) -> str:
        """The primary source's path."""
        return self.sources.get(self.primary, {}).get('file', '')

    @property
    def consolidated_sheet(self) -> str:
        """The primary source's worksheet."""
        return self.sources.get(self.primary, {}).get('sheet', '')

    def usable(self, role: str = 'data') -> dict[str, dict]:
        """
        The declared sources with that role whose file is actually here.

        THE ROLE GATE LIVES HERE. Asking for 'data' cannot return a
        verification source, whatever a caller intends, because the filter is
        on the registry and not on the caller's memory.
        """
        return {name: entry for name, entry in self.sources.items()
                if entry.get('role') == role and entry.get('file')
                and os.path.isfile(entry['file'])}

    def declared(self, role: str = 'data') -> dict[str, dict]:
        """Sources with that role, present or not -- what the project knows of."""
        return {name: entry for name, entry in self.sources.items()
                if entry.get('role') == role}

    def covering(self, year: int, role: str = 'data') -> dict[str, dict]:
        """The sources entitled to supply that year."""
        return {name: entry for name, entry in self.declared(role).items()
                if entry.get('covers', (0, 0))[0] <= year <= entry.get('covers', (0, 0))[1]}

    @property
    def measured_until(self) -> int:
        """
        The last year any data source covers.

        **EVERYTHING AFTER THIS YEAR IS CONSTRUCTED.** Not interpolated from a
        measurement, not inherited from the newest source -- built by the
        scenarios in METHODOLOGY.md §4, on stated mechanisms. This property
        exists so that a stage can ask rather than assume, and so that moving
        the boundary is a registry edit rather than a number buried in code.
        """
        windows = [entry.get('covers', (0, 0))[1]
                   for entry in self.declared('data').values()]
        return max(windows) if windows else 0

    def year_is_measured(self, year: int) -> bool:
        """
        Whether any data source is entitled to supply that year.

        ⚠️ THIS IS NOT "THE COMPOSITION WAS MEASURED IN THAT YEAR", and the two
        were confused in the run's closing warning until 2026-09-21. The EV
        Database covers 2011-2026 and supplies TORQUE RANGES; it has never said
        what a motor is made of. Counting its years as measured made the
        warning claim sixteen measured years out of sixty-one where the
        composition has one vintage. Use `year_has_composition` for that
        question.
        """
        return bool(self.covering(year, 'data'))

    def year_has_composition(self, year: int) -> bool:
        """Whether a source that describes COMPOSITION covers that year."""
        return any(entry.get('reads') in self.composition_readers
                   for entry in self.covering(year, 'data').values())

    def year_is_primary_measured(self, year: int) -> bool:
        """
        Whether `year` lies inside the primary composition source's `covers`
        window (2020 for Zenodo).

        This is the ONLY year where `factor(year) == 1.0` directly from the
        consolidated dataset. Years outside it are constructed via
        `backcast_rate` (< base_year) or `initial_rate` / `floor` (> base_year).
        """
        entry = self.sources.get(self.primary, {})
        covers = entry.get('covers', (0, 0))
        return covers[0] <= year <= covers[1]


@dataclass
class RunParams:
    """What is described, and over which years."""

    # WHICH YEARS THE COMPOSITION IS DESCRIBED FOR.
    #     '2010-2070, 5'   that range, every 5th year
    #     '2010-2070'      every year in it
    #     '2020'           one year
    #
    # ⚠️ THE DATA HAS ONE VINTAGE, `-2020`. Every year outside that is a
    # modelling decision and has to be visible as one -- what changes between
    # 2010 and 2070, and on whose authority. Until that is written down, a
    # trajectory here means the 2020 composition repeated, which is a
    # statement about the world and not a neutral default.
    # SAFE TO CHANGE: yes.
    # ⚠️ EVERY YEAR, NOT EVERY FIFTH. Matthias 2026-09-21: "We need the
    # composition for each year." 61 years instead of 13.
    #
    # The consumer is why. `04_03_tractionmotors.py` extends the composition to
    # every cohort year the fleet tracker contains, and a 5-year grid would have
    # made it interpolate between our years -- a second interpolation on top of
    # the one `factor()` already is, done by a stage that does not know the
    # curve. Handing it every year moves that arithmetic to the project that
    # owns the assumption.
    #
    # It costs rows and not draws: the year factor is a deterministic scalar, so
    # the 200,000-draw arrays are unchanged and only the summarised tables grow.
    years: str = '2010-2070'

    # ******************************************************************
    #  THE MOTORS DESCRIBED, and WHERE EACH ONE'S NUMBERS COME FROM.
    #
    #  'zenodo'  the consolidated dataset. Measured, in the house schema,
    #            and the vintage is `-2020`: this is the fleet as it IS.
    #  'report'  the comprehensive workbook of 2026-09-18. A promising
    #            architecture that the dataset does not carry, because it
    #            is not yet in the fleet in any quantity. Its bill of
    #            material is stated at 60% source reliability and the
    #            critical review marks its key values unconfirmed.
    #
    #  THE TIER IS A SETTING AND NOT A COMMENT because every number this
    #  project reports has to say which of the two it came from. A 2070
    #  axial-flux magnet mass and a 2020 PM magnet mass are not the same
    #  kind of statement, and a figure that draws them in one colour says
    #  they are.
    #
    #  The first three names are `componentKeyLevel1` exactly as the
    #  dataset spells them, with 110, 110 and 44 rows. THE LAST TWO ARE
    #  OUR NAMES -- the dataset has no key for them -- written in the same
    #  style so they cannot be mistaken for keys it does carry.
    #
    #  ⚠️ DeepDrive IS NOT AXIAL FLUX. The report workbook's Axial Flux
    #  sheet calls it "Double-rotor axial flux"; the critical review
    #  corrects that to a dual-rotor RADIAL flux topology, stator between
    #  inner and outer rotors, and cites the company's own technical
    #  description. The name here follows the review.
    #
    #  SynRM and in-wheel are deliberately absent: demonstrators only, with
    #  no bill of material in either source.
    #  SAFE TO CHANGE: yes. A 'zenodo' name the dataset does not carry is
    #  refused; a 'report' name is taken on trust, which is what the tier
    #  is for.
    # ******************************************************************
    motors: dict[str, str] = field(default_factory=lambda: {
        'PMElectricMotors':                'zenodo',
        'PMaSynRMElectricMotors':          'spec',
        'IMandPMElectricMotors':           'zenodo',
        'IMElectricMotors':                'spec',
        'EESMElectricMotors':              'zenodo',
        'axialFluxPMElectricMotors':       'spec',
        'dualRotorRadialPMElectricMotors': 'spec',
    })

    # ******************************************************************
    #  THE TORQUE GRID THE COMPOSITION IS REPORTED ON.
    #
    #  ⚠️ THE COMPOSITION IS A FUNCTION OF TORQUE, NOT OF SEGMENT.
    #  Matthias 2026-09-18. A segment is a market category -- it says what
    #  kind of car it is, not what the motor has to do. Two cars in
    #  different segments with the same torque need the same machine, and
    #  the same segment holds 180 Nm and 600 Nm cars side by side.
    #
    #  Segments are how the SOURCE happened to be aggregated, and they are
    #  used to fit the relationship and then dropped. The output is
    #  reported on this grid, so the stock-and-flow model asks for a
    #  torque and a year and gets a composition -- with no segment in the
    #  way and no need to decide which segment a future vehicle is in.
    #
    #  '100-1200, 100' reads as: 100 Nm to 1200 Nm, every 100 Nm.
    #
    #  ⚠️ WHY IT STOPS AT 1200 AND NOT 1500. Measured on the fleet's 1402
    #  models of vehicle total torque:
    #
    #      median            420 Nm
    #      p90               850 Nm
    #      p95               967 Nm
    #      p99              1340 Nm
    #      maximum          2000 Nm
    #
    #      above  800 Nm    168 models   12.0%
    #      above 1000 Nm     52 models    3.7%
    #      above 1200 Nm     17 models    1.2%
    #      above 1500 Nm      6 models    0.4%
    #
    #  ⚠️ AND THE REAL REASON IS NOT RARITY. Matthias 2026-09-18: above
    #  1200 Nm those are SEVERAL MOTORS, not one all-wheel drive. The
    #  implied power per machine says the same thing -- median 348 kW per
    #  assumed motor between 1200 and 1500 Nm, up to 460 kW above it,
    #  against 150-242 kW below 1200. Nobody builds a 430 kW traction
    #  machine, so the Lucid Air Sapphire is three motors and the
    #  Lightyear 0 is four in-wheel motors reporting wheel torque.
    #
    #  Up there the per-motor arithmetic this project rests on is wrong,
    #  which is a stronger reason to stop than the seventeen models being
    #  AMG GT, Lucid and Porsche Cayenne Turbo. 1200 Nm covers 98.8% of
    #  models, keeps the assumption intact -- only 2% of models below it
    #  exceed 300 kW per assumed motor -- and stays below 1350 Nm, the
    #  highest point any segment fit actually rests on.
    #
    #  Going lower is defensible too: 1000 Nm covers 96.3%. Going higher
    #  is not, because past 1350 Nm every value is extrapolation with no
    #  segment behind it.
    #
    #  The bottom is 100 Nm and the smallest vehicle in the fleet is
    #  113 Nm, so the first grid point is just below the fleet rather than
    #  far outside it.
    #  SAFE TO CHANGE: yes.
    # ******************************************************************
    torque_grid: str = '100-1200, 100'

    # ******************************************************************
    #  THE NEWER MACHINES: WHAT THEY ARE MADE OF.
    #
    #  ⚠️ FOR MATTHIAS TO FILL. Their makers publish a whole-machine mass
    #  and say nothing about what is inside it, so the composition cannot
    #  be read anywhere and will not be invented here.
    #
    #  WHAT IS ALREADY KNOWN, from the data sheets in src/composition.py,
    #  and does NOT need to be entered:
    #      axial flux          YASA P400 C, 28.2 kg at 370 Nm, with housing
    #      dual rotor radial   DeepDrive RM 1500, 32 kg at 1500 Nm
    #  The anchor gives the TOTAL. What is missing is how that total splits.
    #
    #  HOW TO FILL IT. `shares` are fractions of the machine mass and must
    #  add to 1.0. Use the same five classes the radial machines use, so
    #  that everything downstream keeps working:
    #      lamination  electrical steel, the stator and rotor stacks
    #      copper      windings
    #      magnet      NdFeB
    #      steel       shaft, structure, gearbox if the anchor includes one
    #      aluminium   housing and cooling
    #
    #  A WORKED STARTING POINT, NOT A DEFAULT. DeepDrive states its dual
    #  rotor uses 80% less iron and 50% less magnet material than a
    #  conventional machine, without naming the baseline. Applied to the
    #  radial PMSM split at the same torque that would give roughly
    #  lamination 0.12, magnet 0.03, with copper, steel and aluminium
    #  taking up the rest -- but "than what" is unstated, so this is an
    #  illustration of the arithmetic and not a recommendation.
    #
    #  `torque_slope_from` says where the torque dependence comes from
    #  while there is only one machine to fit: 'radial' borrows the mean
    #  radial slope and scales it to the anchor, which is an assumption
    #  and is labelled as one wherever it is drawn. A number here instead
    #  means kg per Nm, entered directly.
    #
    #  LEAVING `shares` EMPTY IS NOT AN ERROR. That motor is then reported
    #  with a total mass and no composition, which is the honest state
    #  today, and the composition tables simply do not contain it.
    #  SAFE TO CHANGE: yes -- this block is meant to be edited.
    # ******************************************************************
    spec_composition: dict[str, dict] = field(default_factory=lambda: {
        'PMaSynRMElectricMotors': dict(
            anchor='BMW i3 PM-SynRM',
            anchor_year=2016,
            # Anchored on the physical ORNL / US DOE teardown of the 2016 BMW i3
            # PM-SynRM (42.0 kg bare motor at 250 Nm; stator 20.8 kg = 17.5 kg
            # laminations + 3.3 kg Cu, rotor 14.2 kg = 10.85 kg laminations +
            # 1.15 kg NdFeB + 2.20 kg shaft/structure, Al housing 6.9 kg +
            # bearings 0.1 kg). Delivers ~42% lower NdFeB per Nm than radial
            # PMSM while keeping zero ferrite misclassified as rare earths
            # (0 g REE ferrite PMa-SynRM is modelled separately in Stage 03).
            shares={'lamination': 0.6749, 'copper': 0.0786,
                    'magnet': 0.0274, 'steel': 0.0548,
                    'aluminium': 0.1643},
            torque_slope_from='radial',
            note='Magnet-reduced permanent-magnet-assisted synchronous '
                 'reluctance motor anchored on ORNL BMW i3 physical teardown '
                 '(42.0 kg bare at 250 Nm in 2016, ~42% less NdFeB than radial '
                 'PMSM; central gearbox added via run.spec_gearbox).'),
        'IMElectricMotors': dict(
            anchor='Drexler IM composite',
            anchor_year=2020,
            # Pure induction (asynchronous) drive with 0 g rare earths, anchored
            # on Drexler et al. (2025) 8 measured EV induction motors (rotor
            # lamination 13.75 kg = +36% vs PMSM 10.11 kg; cast-Al rotor cage
            # 2.26 kg [1.57-3.83 kg]) combined with radial stator/housing mass
            # at 400 Nm (71.5 kg bare ex-gearbox; central gearbox added via
            # run.spec_gearbox). Omitting 'magnet' guarantees exact 0.0 kg REE.
            shares={'lamination': 0.5636, 'copper': 0.1028,
                    'steel': 0.0399, 'aluminium': 0.2937},
            torque_slope_from='radial',
            note='Pure induction (asynchronous) traction drive, 0 g rare '
                 'earths, cast-aluminium rotor cage (Drexler 2025 composite, '
                 '71.5 kg bare at 400 Nm in 2020 + central gearbox).'),
        'axialFluxPMElectricMotors': dict(
            anchor='YASA YM360-400',
            anchor_year=2026,
            # Upgraded from 2019 YASA P400 C (28.2 kg) to 2026 series YASA
            # YM360-400 (15.0 kg dry bare motor at 360 Nm, 290 x 65 mm, SMC
            # yokeless segmented armature). Independently cross-checked against
            # EMRAX 228/268, Magnax AXF225/275, and Munro Live teardown audit:
            # mass reduction vs radial PMSM is predominantly electrical and
            # structural steel (~30 kg saved), while copper and NdFeB stay
            # physically realistic (~2.25 kg NdFeB, ~3.3 kg Cu at 360 Nm).
            # Central reduction gearbox is added via run.spec_gearbox=True.
            shares={'lamination': 0.4000, 'copper': 0.2200,
                    'magnet': 0.1500, 'steel': 0.1300,
                    'aluminium': 0.1000},
            torque_slope_from='radial',
            note='Axial-flux permanent-magnet central drive anchored on 2026 '
                 'YASA YM360-400 (15.0 kg bare at 360 Nm in 2026, SMC stator, '
                 'oil-cooled windings; central gearbox added via run.spec_gearbox).'),
        'dualRotorRadialPMElectricMotors': dict(
            anchor='DeepDrive CD 450',
            anchor_year=2026,
            # Upgraded from gearless in-wheel DeepDrive RM 1500 (32 kg incl.
            # inverter at 1,500 Nm wheel torque) to central geared DeepDrive
            # CD 450 / CSD 450 (< 68 kg dry incl. SiC inverter -> ~62.5 kg dry
            # ex-inverter at 430 Nm motor shaft torque, planetary gearbox
            # ALREADY INCLUDED, so run.spec_gearbox=False). Reflects DeepDrive's
            # stated ~50% magnet and ~80% lamination reduction vs radial PMSM
            # at 430 Nm (1.30 kg NdFeB, 7.40 kg lamination, 7.00 kg Cu,
            # 27.80 kg planetary gearbox + shaft steel, 19.00 kg Al housing).
            shares={'lamination': 0.1184, 'copper': 0.1120,
                    'magnet': 0.0208, 'steel': 0.4448,
                    'aluminium': 0.3040},
            torque_slope_from='radial',
            note='Dual-rotor radial-flux central geared drive anchored on '
                 'DeepDrive CD 450 (62.5 kg dry ex-inverter at 430 Nm in 2026, '
                 'planetary gearbox included; in-wheel RM 1500 modelled '
                 'separately as a boundary sensitivity in Stage 03).'),
    })

    # ⚠️ HOW FEW SEGMENTS IS TOO FEW TO CARRY A SLOPE.
    #
    # Matthias 2026-09-18: IM+PM should use the slope of the other two,
    # because its own makes no sense. It appears in three segments only, and a
    # bootstrap of three points frequently resamples one or two distinct
    # torques, leaving the slope barely determined -- the band came out at
    # +/-105% with an hourglass waist, which is honest about the fit and
    # useless as a number.
    #
    # Below this many segments the slope is BORROWED from the configurations
    # that have enough, per material, and only the LEVEL is taken from the
    # type's own points. That is the same move already made for the spec
    # machines, and it says something defensible: an induction drive's mass
    # rises with torque the way the others do, and what its own three points
    # establish is where it sits, not how steeply it climbs.
    #
    # ⚠️ IT IS AN ASSUMPTION, and it is visible: rows carry `slope_borrowed`.
    # SAFE TO CHANGE: yes.
    min_segments_for_slope: int = 5

    # ⚠️ WHICH MAGNET GRADE CLASS EACH MOTOR TYPE RUNS, AND THEREFORE HOW MUCH
    # DYSPROSIUM AND TERBIUM IT CARRIES.
    #
    # Matthias 2026-09-21: SH for radial, H for axial flux -- "I am not sure if
    # this hold true". IT IS RECORDED AS UNSURE ON PURPOSE. Nothing in any
    # source in `sources` states a grade for a traction magnet, and this one
    # setting moves dysprosium by a factor of roughly one and a half between
    # neighbouring classes and terbium between zero and something. It is the
    # first thing to vary and the first thing to replace with a real datasheet.
    #
    # WHY ONE CLASS LOWER FOR AXIAL FLUX, and it is a cooling argument, not a
    # topology one. Matthias 2026-09-21: every European-built traction motor is
    # OIL cooled, the copper coils sitting in oil; the Chinese-built cars sold
    # in China -- not the ones sold in Europe -- use housing WATER cooling.
    # Direct oil on the windings pulls heat out at the source instead of through
    # the housing, so the magnet runs cooler, so a lower coercivity class holds.
    # YASA's axial machine is an oil-cooled yokeless stator with the magnets on
    # two discs and a short thermal path, which is the case for putting it a
    # class below the radial machines.
    #
    # ⚠️ AND THAT IS WHY THIS IS A EUROPEAN-FLEET NUMBER. This project feeds a
    # stock-and-flow model of the European fleet, so oil cooling is the norm
    # that applies. A water-cooled machine of the same torque would need a
    # higher class and more heavy rare earth for the same duty -- the same
    # motor, a different number -- which is METHODOLOGY §4.3 and is now a
    # setting rather than a paragraph.
    #
    # EESM IS IN THE TABLE AND HAS NO MAGNETS. Its entry is never read; it is
    # written down so that the table has one row per motor type and nobody
    # concludes a type was forgotten.
    #
    # The classes themselves, and what each is rated to, are
    # `data.magnet_grade_temperature`. SAFE TO CHANGE: yes -- this and
    # `scenario.floor` are the two settings worth arguing about first.
    magnet_grade: dict[str, str] = field(default_factory=lambda: {
        'PMElectricMotors': 'SH',
        'PMaSynRMElectricMotors': 'SH',
        'IMandPMElectricMotors': 'SH',
        'axialFluxPMElectricMotors': 'SH',
        'dualRotorRadialPMElectricMotors': 'SH',
        'IMElectricMotors': '',            # no magnets: never read
        'EESMElectricMotors': '',          # no magnets: never read
    })

    # ⚠️ THE GRADE AS A SCENARIO, BECAUSE THE EVIDENCE SPANS THREE CLASSES.
    #
    # Matthias 2026-09-21: SH for both, "but also have a separate scenario for
    # UH and one for EH so one can understand the Dy material needs".
    #
    # WHY IT CANNOT BE SETTLED WITH ONE NUMBER. Manufacturer-facing guidance for
    # EV traction spans SH to AH: a supplier grade guide names N42SH/N45SH as
    # standard at 150 C, N48UH at 180 C and N45EH at 200 C, while an automotive
    # NdFeB applications guide puts traction at EH/AH, 180-220 C outright. And
    # the engineering literature treats 150 C as the temperature a controller
    # must shut the motor down at to avoid demagnetisation -- which makes SH the
    # bottom of the range rather than the middle of it. No teardown or OEM
    # statement naming the grade in a real vehicle could be found at all.
    #
    # So the first entry is the base case and the rest are reported beside it.
    # Every magnet-bearing motor takes the scenario's class, which answers the
    # question actually being asked: what does the fleet's dysprosium come to if
    # traction magnets are really UH, or really EH.
    #
    # WHAT IT MOVES. Between these three, Dy runs 0.055 -> 0.075 -> 0.090 of
    # magnet mass, so EH is two thirds more dysprosium than SH for the same
    # motor. Terbium and cobalt move with it. The didymium does NOT: Nd+Pr is
    # 0.29-0.32 in every class, so this scenario isolates the heavy rare earths,
    # which is what it is for.
    # SAFE TO CHANGE: yes. The first is the base; drop the others and the
    # comparison simply is not written.
    magnet_grade_scenarios: tuple[str, ...] = ('SH', 'UH', 'EH')

    # ⚠️ DOES A VEHICLE USING THIS MACHINE CARRY A REDUCTION GEAR?
    #
    # THE BUG THIS FIXES. The three radial types are per VEHICLE and include a
    # gearBox component -- 32 kg of the PMSM's 98 kg at 400 Nm. The two spec
    # machines were their data sheet mass and nothing else, so at the same
    # torque axial flux read 29 kg against the PMSM's 98. A consumer would have
    # taken that for a two-thirds material saving from changing topology. It is
    # two scopes in one column, and it was in the deliverable from the first
    # run.
    #
    # WHAT THE MACHINE TABLE ALREADY KNEW, and `machines()` says so per row:
    #   YASA P400 C           gearbox 'none in the data sheet' -- EXCLUDED from
    #                         the 28.2 kg, which is not the same as not needed
    #   Equipmake APM-200     9.0 kg, integrated 5.5:1 epicyclic
    #   DeepDrive RM 1500     'little or none, high torque low speed'
    #   Donut Lab 21"         0.0 kg, 'none, direct drive in the wheel' -- the
    #                         only confirmed zero in the table, and not an
    #                         anchor for anything modelled
    #
    # SET BY MATTHIAS 2026-09-21: axial flux no gearbox, dual rotor radial with
    # one.
    #
    # ⚠️ AND THE PUBLISHED EVIDENCE POINTS THE OTHER WAY ON BOTH, which is
    # recorded here rather than argued:
    #   axial flux    YASA sells a "P400 Series with Lightweight Gearbox", and
    #                 the Xtrac P1227 ILEV is 95 kg for a gearbox plus TWO P400
    #                 motors (48 kg of motor), giving 3900 Nm at the wheels. A
    #                 370 Nm machine at 8000 rpm cannot drive a wheel directly.
    #   dual rotor    DeepDrive's geared products are the CSD 450 (6.4:1 to
    #                 9:1), CSD 700 (6:1 to 8:1) and CD 450 (planetary, co-axial
    #                 output) -- but those quote 430 Nm AT THE MOTOR, while this
    #                 project's anchor is RM 1500 at 1500 Nm, which is the
    #                 gearless in-wheel family. Gearing the RM anchor gears the
    #                 wrong machine.
    #
    # So the honest reading of the anchors is the reverse of the setting, and
    # the setting stands because the choice of which product reaches the 2035
    # fleet is Matthias's and not the literature's. If the intent is
    # DeepDrive's central drive, the ANCHOR has to change too -- to a CD 450
    # class unit -- not just this flag.
    # SAFE TO CHANGE: yes, and it moves the spec machines by tens of kilograms.
    spec_gearbox: dict[str, bool] = field(default_factory=lambda: {
        'PMaSynRMElectricMotors': True,
        'IMElectricMotors': True,
        'axialFluxPMElectricMotors': True,
        'dualRotorRadialPMElectricMotors': False,
    })

    # ⚠️ AND THE MOTOR COUNT IS DELIBERATELY NOT A MULTIPLIER. Read this before
    # adding one.
    #
    # Matthias 2026-09-21: axial flux is ideal per wheel, in E and F segments,
    # so two to four motors. True, and it does NOT multiply the material.
    #
    # THE FLEET SAYS SO, and it is this project's own finding: a two-motor car
    # carries LESS magnet than the single-motor category -- 1.07, 0.86 and 0.89
    # of one machine across the three configurations that could be compared --
    # because the second machine is added for power and torque, and one of them
    # is usually induction. HANDOVER §4: "a shift to all-wheel drive does not
    # multiply magnet demand". Material follows VEHICLE TORQUE, which is the
    # whole reason this project reports on a torque grid and threw the segment
    # away.
    #
    # Four axial machines of 150 Nm in an E-segment car make the same 603 Nm as
    # one machine of 603 Nm and need about the same active material. The iron
    # and copper are sized by the torque and the flux, not by how many housings
    # it is divided into.
    #
    # ⚠️ THE MODEL'S OWN CURVE DISAGREES, AND IT IS WRONG TO BELIEVE IT.
    # Evaluated naively, 4 x m(400/4) is 2.3 times m(400) for the magnet -- 4.86
    # kg against 2.07 -- because each machine pays the INTERCEPT of the borrowed
    # radial shape, and that intercept carries a whole vehicle's housing and
    # gearbox. That is an artefact of borrowing a per-vehicle shape for a
    # per-machine curve, not a finding about motors. Evaluate ONCE at the
    # vehicle's torque.
    #
    # WHERE THE COUNT DOES BELONG: the number of machines per vehicle is a UNIT
    # count, and it matters to whoever has to collect, transport and disassemble
    # them -- four in-wheel motors is four housings, four sets of bearings and
    # four disassembly operations for the same kilograms of neodymium. That is
    # the recovery model's question and the stock-and-flow model's, not this
    # one's. Nothing here should multiply by it.
    #
    # E and F sit at 603 Nm and 880 Nm in the fleet, both inside the 100-1200 Nm
    # grid, so no extra range is needed for them either. SAFE TO CHANGE: there
    # is nothing to change -- this is a note against a change that looks
    # obvious and is not.

    # ⚠️ HOW UNCERTAIN A MACHINE BUILT FROM ONE DATA SHEET IS.
    #
    # A spec machine has no interval anywhere: a data sheet states one mass
    # and the shares are derived. Reporting no uncertainty would say the
    # opposite of the truth, because these are the LEAST certain numbers in
    # the project, not the most.
    #
    # The uncertainty is assembled from two parts, and neither is measured:
    #
    #   1. THE SHAPE IS BORROWED, so it inherits the radial fit's own
    #      relative uncertainty at that torque -- which already widens away
    #      from where the radial data sits, and is computed rather than set.
    #
    #   2. THE SHARES ARE DERIVED, and `spec_share_uncertainty` is the
    #      relative uncertainty on them. 0.25 says a share could be a
    #      quarter out either way. For the axial machine three of the five
    #      come from YASA's own factors and the housing is measured, so this
    #      is pessimistic; for the dual rotor, where no baseline is named
    #      for "80% less", it may be optimistic.
    #
    # The two are combined in quadrature, and the result grows with distance
    # from the anchor because part 1 does. At the anchor it is about a
    # quarter; far from it, much more -- which is the point Matthias made:
    # the ranges must be there even when they are large.
    # SAFE TO CHANGE: yes.
    spec_share_uncertainty: float = 0.25

    # THE VEHICLE SEGMENTS, as `productKeyLevel3` spells them. A-F are the
    # passenger segments and JB-JF the light commercial ones. Empty means all
    # eleven the dataset carries.
    # SAFE TO CHANGE: yes -- a name the dataset does not have is refused.
    segments: tuple[str, ...] = ()

    # THE FOUR LAYERS, finest last. The stock-and-flow model reads this shape:
    # a product holds components, a component is made of materials, a material
    # is made of elements.
    # SAFE TO CHANGE: no. It is the house schema's own nesting.
    layer_names: tuple[str, ...] = ('product', 'component', 'material', 'element')


@dataclass
class ScenarioParams:
    """
    How the composition changes between now and 2070.

    ⚠️ NONE OF THIS IS MEASURED. One year of the trajectory is read from a
    source; every other year is built here. These settings are the mechanism,
    written out so that the trajectory can be argued with instead of admired.
    """

    # ******************************************************************
    #  MATERIAL EFFICIENCY: same torque, less material.
    #
    #  THE OBSERVED RATE, from Drexler 2025, between the period averages
    #  of 2018-2021 and 2022-2023 (3 years apart):
    #      stator lamination stack   -21.1%   -7.6%/yr
    #      winding copper, all       -23.6%   -8.6%/yr
    #
    #  ⚠️ AND IT CANNOT CONTINUE. -7.6%/yr compounded to 2070 leaves 3% of
    #  the stator, which is not a motor. What Drexler measured is a step
    #  change that happened once -- hairpin winding replacing round wire,
    #  shorter active length, smaller outer diameter -- not a process that
    #  repeats every year.
    #
    #  So the curve saturates:
    #      m(t) = limit + (m2020 - limit) * exp(-k (t - 2020))
    #  with k set so the INITIAL slope matches the measured rate, and
    #  `limit` a floor that physics puts underneath.
    # ******************************************************************

    # THE FLOOR, as a share of the 2020 mass. Below these, the machine stops
    # being able to do its job.
    #
    # ⚠️ ASSUMPTIONS, NOT MEASUREMENTS. No source in the registry states them.
    # They are argued from what limits each material, and they are the single
    # biggest lever on every 2070 number here -- vary them first.
    #
    #   lamination 0.55  Iron carries flux. Non-oriented electrical steel
    #                    saturates around 2.0-2.1 T and motors run the yoke
    #                    near 1.5-1.7 T, so pushing towards saturation buys
    #                    roughly a quarter less iron -- and core loss rises
    #                    with frequency squared, which is what stops it.
    #                    Shorter active length at higher speed buys the rest.
    #   copper     0.50  Copper carries current. The slot fill factor rises
    #                    from about 45% for round wire to about 60-70% for
    #                    hairpin, against a geometric ceiling near 90% that
    #                    insulation and bending radii keep out of reach.
    #                    Direct oil cooling then allows a higher current
    #                    density in the same slot.
    #   magnet     0.60  Magnet mass falls with better flux concentration and
    #                    stronger grades, but torque needs remanence and the
    #                    material is already near its theoretical maximum.
    #   steel      0.75  Shafts and gearbox are limited by mechanical
    #                    strength, not by electromagnetics, so they fall
    #                    least.
    #   aluminium  0.70  Housing and cooling: structure plus heat path.
    # SAFE TO CHANGE: yes, and this is the first thing to test.
    floor: dict[str, float] = field(default_factory=lambda: {
        'lamination': 0.55,
        'copper': 0.50,
        'magnet': 0.60,
        'steel': 0.75,
        'aluminium': 0.70,
    })

    # ******************************************************************
    #  THE STEADY ANNUAL RATE.
    #
    #  ⚠️ THIS IS NOT DREXLER'S MEASURED RATE, AND THAT IS DELIBERATE.
    #
    #  Drexler measures -7.6%/yr for the lamination stack and -8.6%/yr for
    #  copper between 2018-2021 and 2022-2023. An earlier version of this
    #  file used those as the starting slope, and it produced a 37-41%
    #  drop between 2020 and 2030 -- which Matthias did not believe, and
    #  he was right.
    #
    #  THE MISTAKE WAS STRUCTURAL, not numerical. What Drexler measured is
    #  the rate DURING A ONE-OFF TECHNOLOGY CHANGE that happened to fall
    #  inside his window: round wire giving way to hairpin, active length
    #  and outer diameter shrinking with it. Treating that as a standing
    #  annual rate asserts that a comparable technology change arrives
    #  every year and keeps arriving until 2070. It does not.
    #
    #  So this is the rate of ORDINARY REFINEMENT -- better steel grades,
    #  tighter tolerances, incremental thermal gains -- with no technology
    #  change in it. Matthias's original instruction was 'a steady
    #  improvement, not too much, but steady', and this is that.
    #
    #  A FUTURE STEP CHANGE IS NOT DENIED, it is simply not modelled as a
    #  rate. Axial flux reaching volume, or a magnet-free architecture
    #  taking share, is a different machine and belongs in `run.motors` as
    #  its own entry -- not hidden inside a percentage.
    #
    #  NOT MEASURED. No source gives a refinement rate for anything here.
    #  SAFE TO CHANGE: yes, and this is the number to argue about.
    # ******************************************************************
    initial_rate: dict[str, float] = field(default_factory=lambda: {
        'lamination': 0.010,
        'copper': 0.010,
        'magnet': 0.012,      # slightly faster: heavy-REE reduction is active
        'steel': 0.004,
        'aluminium': 0.006,
    })

    # ⚠️ WHAT DREXLER MEASURED, KEPT SO IT IS NOT LOST. Used in the figures
    # to show the observed step against the modelled steady rate, so that the
    # gap between them is visible and arguable rather than quietly resolved.
    # SAFE TO CHANGE: no -- these are somebody else's measurements.
    observed_transition_rate: dict[str, float] = field(default_factory=lambda: {
        'lamination': 0.076,
        'copper': 0.086,
    })

    # ⚠️ BEFORE THE BASE YEAR THE SAME CURVE CANNOT BE RUN BACKWARDS.
    # Found by building it: a saturating exponential reversed is an exploding
    # one, and at -7.6%/yr it makes a 2010 stator THREE TIMES the mass of a
    # 2020 stator. No 2010 motor was that heavy.
    #
    # The reason is that the measured rate is not a constant of nature. It is
    # the rate DURING the hairpin transition, 2018-2023 -- round wire giving
    # way to flat wire, active length and outer diameter shrinking with it.
    # Before that transition the same mechanism was not acting, so the
    # backcast needs its own rate, and a slower, constant one:
    #
    #     m(t) = m2020 * (1 + backcast_rate) ** (2020 - t),  t < 2020
    #
    # ⚠️ NOT MEASURED. No source in the registry describes a 2010 motor.
    # These are the weakest numbers in the whole project. 1.5%/yr over ten
    # years makes a 2010 stator 16% heavier than a 2020 one, which is the
    # right order for a decade of ordinary refinement without a technology
    # change -- but it is a judgement, and the backcast years are labelled
    # 'backcast' in the output so nothing can mistake them for data.
    # SAFE TO CHANGE: yes.
    backcast_rate: dict[str, float] = field(default_factory=lambda: {
        'lamination': 0.015,
        'copper': 0.015,
        'magnet': 0.010,
        'steel': 0.005,
        'aluminium': 0.008,
    })

    # ******************************************************************
    #  VOLTAGE CLASS, and what it does to copper.
    #
    #  Raising the DC link voltage lowers the current for the same power,
    #  and a lower current needs less conductor. That is why 800 V is a
    #  copper story before it is a charging story.
    #
    #  ⚠️ SET BY MATTHIAS 2026-09-18: 800 V uses TWO THIRDS of the copper
    #  MASS of 400 V. Stated as mass, which is what the model needs.
    #
    #  An earlier version of this file stored a conductor DIAMETER instead
    #  and squared it to get mass. That was a misreading, and it produced
    #  0.86 kg of stator copper for an 800 V C-segment machine -- against
    #  2.04-9.54 kg measured by Drexler across 46 machines that include
    #  800 V cars. Two thirds is both what was meant and what the sample
    #  can live with.
    #
    #  WHY NOT ONE HALF, which is what halving the current would suggest:
    #  not all of the copper scales with current. Winding heads, terminals,
    #  interconnections and minimum manufacturable cross-sections do not
    #  shrink with the conductor, so the saving is less than the current
    #  ratio. Two thirds is the measured-world answer to a textbook
    #  argument.
    #
    #  1000 V IS DERIVED, not given. Fitting a power law through the one
    #  stated point, mass proportional to U**-a with (800/400)**-a = 2/3,
    #  gives a = 0.584, and (1000/400)**-a = 0.585. Written out so
    #  that changing the 800 V value and leaving 1000 V stale is visible.
    #  SAFE TO CHANGE: yes.
    # ******************************************************************
    copper_mass: dict[int, float] = field(default_factory=lambda: {
        400: 1.000,      # the reference: the fleet the dataset describes
        800: 0.667,      # set by Matthias -- two thirds of the 400 V copper
        1000: 0.585,      # derived from the 800 V point, power law
    })

    # WHICH VOLTAGE CLASS THE BASE DATASET IS. The consolidated data
    # describes the 2020 fleet, which is overwhelmingly 400 V.
    # SAFE TO CHANGE: yes.
    base_voltage: int = 400

    # ⚠️ HIGHER VOLTAGE ALSO COSTS MASS, and this model does not carry it.
    # Drexler: PEEK is emerging as the primary wire insulation for 800 V+,
    # and the stripped, welded X-pin wire ends need encapsulation because
    # air and creepage distances are short. Insulation, potting and
    # insulated bearings all grow with voltage. Only the saving is
    # modelled, so 800 V looks better than it is by an amount nobody here
    # has quantified.

    # THE YEAR THE CURVE STARTS FROM, and the composition it starts from.
    # This is the one year the dataset actually describes.
    # SAFE TO CHANGE: no, unless the primary source changes.
    base_year: int = 2020

    # ⚠️ HOW FAR THE MEASURED RATE IS TRUSTED TO KEEP RUNNING. The measured
    # rate is an average over a 3-year window in which one technology changed.
    # `rate_decays_over` is how many years the mechanism is assumed to keep
    # acting at all before the exponential has effectively reached its floor.
    # It is expressed through the curve rather than as a second parameter:
    # k = initial_rate / (1 - floor), so a high floor means a fast approach to
    # it, and a low floor a long slow decline. Written here so the reader
    # knows the shape is a CHOICE.
    # SAFE TO CHANGE: no -- it is documentation of the formula above.
    curve: str = 'saturating exponential, k = initial_rate / (1 - floor)'

    # ******************************************************************
    #  FULL EPISTEMIC PROPAGATION (100% EXACT FACTORED PER-DRAW MODE)
    # ******************************************************************
    # When True (production default), time-trajectory, voltage-copper, and
    # grain-boundary-diffusion (GBD) magnet chemistry parameters are sampled
    # jointly across all 200,000 draws and persisted as compact factored
    # `.npy` arrays beside the base draws. This prevents the deterministic-
    # scalar collapse that previously hid 93-99% of 2050 epistemic uncertainty
    # from `RAWCLICStockAndFlow`. Set False only for M0/M1 deterministic-scale
    # comparison runs.
    use_epistemic_draws: bool = True

    # Epistemic Triangular(min, mode, max) priors on physical material floors
    # (share of 2020 mass). Mode equals `scenario.floor`.
    floor_epistemic: dict[str, tuple[float, float, float]] = field(
        default_factory=lambda: {
            'lamination': (0.45, 0.55, 0.68),
            'copper':     (0.40, 0.50, 0.65),
            'magnet':     (0.45, 0.60, 0.78),
            'steel':      (0.65, 0.75, 0.88),
            'aluminium':  (0.58, 0.70, 0.85),
        })

    # Epistemic Triangular(min, mode, max) priors on annual refinement rate.
    initial_rate_epistemic: dict[str, tuple[float, float, float]] = field(
        default_factory=lambda: {
            'lamination': (0.005, 0.010, 0.020),
            'copper':     (0.005, 0.010, 0.022),
            'magnet':     (0.006, 0.012, 0.025),
            'steel':      (0.002, 0.004, 0.008),
            'aluminium':  (0.003, 0.006, 0.012),
        })

    # Epistemic Triangular(min, mode, max) priors on pre-2020 backcast rate,
    # cross-checked against 2010-2017 ORNL teardowns (Leaf, BMW i3, Bolt).
    backcast_rate_epistemic: dict[str, tuple[float, float, float]] = field(
        default_factory=lambda: {
            'lamination': (0.008, 0.015, 0.025),
            'copper':     (0.008, 0.015, 0.025),
            'magnet':     (0.005, 0.010, 0.020),
            'steel':      (0.002, 0.005, 0.010),
            'aluminium':  (0.004, 0.008, 0.015),
        })

    # Epistemic Triangular(min, mode, max) prior on the 800 V stator copper
    # factor relative to 400 V; 1000 V is derived per draw via the power law
    # `k_1000 = k_800 ** (ln(2.5) / ln(2.0))` so voltage ordering is exact.
    copper_800v_epistemic: tuple[float, float, float] = (0.55, 0.667, 0.82)

    # ******************************************************************
    #  STOICHIOMETRIC NdFeB & GRAIN-BOUNDARY DIFFUSION (GBD) TRANSITION
    # ******************************************************************
    # 'stoichiometric_gbd' (production default): enforces physical sintered
    # RE2Fe14B stoichiometry (TRE = Nd+Pr+Dy+Tb in [0.30, 0.32], Co in
    # [0.005, 0.030], Fe balance ~65-67%) and a logistic 2020->2030 GBD
    # transition cutting heavy REE (Dy/Tb) 50-75% (Durgun/Gutfleisch 2025;
    # VACODYM DTP; Proterial NEOMAX; Shin-Etsu) without editing the raw
    # workbook (`data/raw/10_MaterialElementDefinitions.xlsx`).
    # 'raw_workbook_static': legacy M0 baseline reading raw bounds verbatim.
    magnet_stoichiometry_mode: str = 'stoichiometric_gbd'

    magnet_tre_bounds: tuple[float, float] = (0.30, 0.32)
    magnet_co_bounds: tuple[float, float] = (0.005, 0.030)

    # Legacy bulk-alloyed heavy-REE weight fractions (pre-GBD baseline).
    magnet_dy_bulk_bounds: dict[str, tuple[float, float]] = field(
        default_factory=lambda: {
            'N':  (0.000, 0.000),
            'M':  (0.005, 0.015),
            'H':  (0.015, 0.030),
            'SH': (0.030, 0.045),
            'UH': (0.045, 0.065),
            'EH': (0.070, 0.100),
            'AH': (0.085, 0.115),
        })
    magnet_tb_bulk_bounds: dict[str, tuple[float, float]] = field(
        default_factory=lambda: {
            'N':  (0.000, 0.000),
            'M':  (0.000, 0.000),
            'H':  (0.000, 0.002),
            'SH': (0.000, 0.005),
            'UH': (0.000, 0.010),
            'EH': (0.000, 0.010),
            'AH': (0.000, 0.012),
        })

    # Modern grain-boundary-diffused (GBD) heavy-REE weight fractions for
    # <= 5-8 mm EV IPM magnet blocks (Durgun et al. 2025; VAC; Proterial).
    magnet_dy_gbd_bounds: dict[str, tuple[float, float]] = field(
        default_factory=lambda: {
            'N':  (0.000, 0.000),
            'M':  (0.000, 0.003),
            'H':  (0.000, 0.005),
            'SH': (0.008, 0.015),
            'UH': (0.010, 0.020),
            'EH': (0.018, 0.030),
            'AH': (0.025, 0.040),
        })
    magnet_tb_gbd_bounds: dict[str, tuple[float, float]] = field(
        default_factory=lambda: {
            'N':  (0.000, 0.000),
            'M':  (0.000, 0.000),
            'H':  (0.000, 0.001),
            'SH': (0.000, 0.003),
            'UH': (0.000, 0.006),
            'EH': (0.000, 0.008),
            'AH': (0.000, 0.010),
        })

    # Logistic GBD fleet penetration curve g(y) = 1 / (1 + exp(-k*(y - y_mid)))
    # sampled epistemically per draw (y_mid ~ Uniform(2023.5, 2027.5),
    # k ~ Uniform(0.45, 0.90) -> ~5-15% in 2020, ~50% in 2025, >90% by 2030).
    gbd_midpoint_year_bounds: tuple[float, float] = (2023.5, 2027.5)
    gbd_steepness_bounds: tuple[float, float] = (0.45, 0.90)

    # ******************************************************************
    #  EMPIRICAL RESOLUTIONS FOR ZENODO C3 (EESM ROTOR) & C5 (IM CAGE)
    # ******************************************************************
    # C3: Drexler et al. (2025) Fig. 30b measured 9 EESM rotors at 2.86-4.45 kg
    # (mean 3.68 kg) vs ~5.2 kg stator Cu -> rotor-to-stator copper ratio in
    # [0.55, 0.85] (mean 0.70), replacing Zenodo's filled-down 10.88 kg cell.
    eesm_rotor_to_stator_copper_bounds: tuple[float, float] = (0.55, 0.85)

    # C5: Drexler et al. (2025) measured 8 modern IM cast-aluminium rotor cages
    # at (min=1.57, mean=2.26, max=3.83) kg per induction machine, populating
    # the blank `conductiveBars` rows of `IMandPMElectricMotors`.
    im_rotor_cage_al_kg: tuple[float, float, float] = (1.57, 2.26, 3.83)


@dataclass
class MonteCarloParams:
    """How uncertainty is propagated. It is never propagated any other way."""

    # ⚠️ EVERY DERIVED UNCERTAINTY COMES FROM DRAWS. Not from adding,
    # subtracting or shifting intervals. A percentile is a property of a
    # distribution, and arithmetic on two percentiles is not the percentile of
    # the result -- it only looks like one, which is what makes it dangerous.
    # SAFE TO CHANGE: yes. More draws, narrower Monte Carlo noise, slower run.
    draws: int = 200_000

    # THE SEED, so a figure can be reproduced exactly.
    # SAFE TO CHANGE: yes.
    seed: int = 20260918

    # HOW A MEAN AND A 95% INTERVAL BECOME A DISTRIBUTION. The consolidated
    # dataset gives mean, median, p025, p975 and STD with no raw draws, so a
    # parametric shape is fitted to draw from it.
    #
    # ⚠️ 'lognormal' BY DEFAULT (audited 2026-12-18 on all 182 non-degenerate
    # filled rows of the Zenodo workbook):
    #   symmetry error    Normal median 2.9%, max 44.8%  ->  Lognormal median 0.7%, max 3.1%
    #   mean rel. error   Normal max 10.9%               ->  Lognormal max 0.52%
    #   support           Normal allows negative masses  ->  Lognormal strictly positive (> 0)
    #
    # Under 'lognormal', sigma_ln = (ln(p975) - ln(p025)) / (2 * Z95) and
    # mu_ln = ln(mean) - 0.5 * sigma_ln^2 so E[X] = meanValue analytically
    # while matching the right-skewed Zenodo tails with zero negative clipping.
    # 'normal' remains supported for sensitivity comparison.
    # SAFE TO CHANGE: yes ('lognormal' or 'normal').
    interval_shape: str = 'lognormal'

    # ⚠️ CORRELATION BETWEEN TWO MASSES OF THE SAME MOTOR, and the single most
    # consequential assumption in the correction layer.
    #
    # The stator mass and its winding mass are BOTH regressions on the same
    # vehicle's torque, fitted to the same sample. They are not independent:
    # a motor that is larger than the fit expects is larger in both. So
    # subtracting them as independent variables would inflate the lamination
    # interval by combining two errors that largely cancel.
    #
    #   1.0  perfectly correlated -- the interval NARROWS, because the two
    #        errors cancel. Defensible: one regression, one torque.
    #   0.0  independent -- the interval WIDENS by sqrt(2)-ish. Wrong here,
    #        but it is what naive subtraction implies.
    #
    # 0.9 says: the same torque drives both, and the residual scatter of the
    # winding fit is its own. NOT MEASURED -- the dataset gives no covariance.
    # Stated here so it can be argued with, and varied to see whether anything
    # depends on it.
    # SAFE TO CHANGE: yes, and worth testing at 0.0 and 1.0.
    within_motor_correlation: float = 0.9


@dataclass
class OutputParams:
    """Where what this project produces is written."""

    # WHAT THE STAGES WRITE, and the reason every folder under `data/` says in
    # its own name what is in it. Matthias 2026-09-21: clean folders, easy to
    # understand. Three of them, the same three the battery project has:
    #
    #   data/raw/           what this code OPENS -- the Zenodo workbook, the
    #                       EV Database snapshot. Nothing else.
    #   data/composition/   what this project PRODUCES for its own use. Here.
    #   data/consolidated/  the two files ANOTHER REPOSITORY reads. Nothing else.
    #
    # AND NO ORPHANS. Matthias 2026-09-21: data no stage writes any more does not
    # get an archive folder, it goes. Four files from the vanished three-stage
    # design -- 01_source_audit, 02_stator_reading, 03_corrected_composition and
    # 03_corrections_log, written by scripts deleted in 5663f95 -- were removed on
    # that rule. If a folder here holds something no code in this repository
    # writes, that is the bug.
    #
    # `documentation/` is none of those: it holds what was received and what is
    # written about it.
    # SAFE TO CHANGE: yes.
    data_dir: str = os.path.join('data', 'composition')

    # ⚠️ THE ONE FOLDER ANOTHER PROJECT READS. Matthias 2026-09-21: traction
    # motor information lives here and nowhere else, so the stock-and-flow
    # model is pointed at this folder rather than handed a copy of the
    # workbook to keep beside its own inputs. Same shape as
    # `RAWCLICVehicleBattery/data/consolidated`, which it already reads that
    # way.
    #
    # NOTHING ELSE GOES IN HERE. Everything this project writes for its own
    # use -- the trajectory, the audit, the corrections -- stays in
    # `data_dir`, so that what another repository depends on is exactly the
    # two files in this folder and can be changed deliberately.
    # SAFE TO CHANGE: yes, but the consumer's `traction_composition_dir` has
    # to move with it.
    consolidated_dir: str = os.path.join('data', 'consolidated')

    # ⚠️ THE 200,000 SIMULATIONS THEMSELVES. Matthias 2026-09-21: a .csv is no
    # distribution, and the full distribution from 200,000 simulations has to
    # be on disk. This is where the arrays go -- one float32 (draws, torque)
    # array per motor type, component and material, plus the scale table that
    # turns a base-year array into any year and voltage class.
    #
    # Under `consolidated/` because it is an interface, not a working file:
    # anything running its own Monte Carlo downstream reads these instead of
    # re-inventing a distribution from a mean and an interval. Same arrangement
    # as `RAWCLICVehicleBattery/data/consolidated`, which persists its draws as
    # (200000, n) float32 for exactly this reason.
    # SAFE TO CHANGE: yes, but the consumer has to be told.
    draws_dir: str = os.path.join('data', 'consolidated', 'draws')

    # SAFE TO CHANGE: yes.
    figures_dir: str = 'figures'


@dataclass
class Params:
    """Every setting, in the order this file writes them."""

    data: DataParams = field(default_factory=DataParams)
    run: RunParams = field(default_factory=RunParams)
    scenario: ScenarioParams = field(default_factory=ScenarioParams)
    monte_carlo: MonteCarloParams = field(default_factory=MonteCarloParams)
    output: OutputParams = field(default_factory=OutputParams)

    SECTIONS = ('data', 'run', 'scenario', 'monte_carlo', 'output')

    def validate(self) -> list[str]:
        """
        Everything wrong with the settings, as sentences. Empty when they hold.

        REPORTED TOGETHER, not one at a time. Correcting a file three times
        because it is checked three times is how a person stops reading the
        message and starts guessing.
        """
        issues: list[str] = []

        # THE REGISTRY. Every entry is checked, so a typo in a source added
        # today is reported today and not on the run that first needs it.
        for name, entry in self.data.sources.items():
            where = f'data.sources[{name!r}]'
            if entry.get('role') not in ROLES:
                issues.append(f'{where}["role"] is {entry.get("role")!r}; it has '
                              f'to be one of {ROLES}. "verification" means the '
                              f'source may be compared against and never read '
                              f'into the dataset.')
            if entry.get('tier') not in TIERS:
                issues.append(f'{where}["tier"] is {entry.get("tier")!r}; it has '
                              f'to be one of {TIERS}')
            if entry.get('reads') not in READERS:
                issues.append(f'{where}["reads"] is {entry.get("reads")!r}; it '
                              f'has to be one of {READERS}. A genuinely new file '
                              f'shape needs a reader in src/source.py before it '
                              f'can be declared.')
            covers = entry.get('covers')
            if (not isinstance(covers, (tuple, list)) or len(covers) != 2
                    or not all(isinstance(year, int) for year in covers)
                    or covers[0] > covers[1]):
                issues.append(f'{where}["covers"] is {covers!r}; it has to be '
                              f'(first_year, last_year) -- the years this source '
                              f'may supply, with first <= last')
            if entry.get('horizon') != 'historic':
                issues.append(f'{where}["horizon"] is {entry.get("horizon")!r}. '
                              f'Only "historic" is allowed: no source describes '
                              f'the future, and a year past the registry\'s '
                              f'coverage is a modelling decision, not a reading.')
            if not entry.get('citation'):
                issues.append(f'{where} has no citation. Every number this '
                              f'project reports has to be attributable, so a '
                              f'source without one cannot be used.')
            # A blank file is a source we know of and do not yet have. A named
            # file that is not there is a mistake.
            if entry.get('file') and not os.path.isfile(entry['file']):
                issues.append(f'{where}["file"] is {entry["file"]!r}, which is '
                              f'not a file. Leave it blank until the file is '
                              f'actually here.')

        if self.data.primary not in self.data.sources:
            issues.append(f'data.primary is {self.data.primary!r}, which is not '
                          f'a key in data.sources')
        else:
            entry = self.data.sources[self.data.primary]
            if entry.get('role') != 'data':
                issues.append(f'data.primary is {self.data.primary!r}, whose role '
                              f'is {entry.get("role")!r}. The base source of the '
                              f'project cannot be a verification source.')
            if not entry.get('file'):
                issues.append(f'data.primary is {self.data.primary!r} and its file '
                              f'is blank -- there is nothing to read')

        # The element workbook is allowed to be missing -- it does not exist
        # yet. Naming one that is not there is a different matter.
        if self.data.composition_file and not os.path.isfile(self.data.composition_file):
            issues.append(f'data.composition_file names '
                          f'{self.data.composition_file!r}, which is not a file. '
                          f'Leave it blank until the workbook exists.')

        if not self.run.motors:
            issues.append('run.motors is empty -- there is nothing to describe')
        for name, tier in self.run.motors.items():
            if tier not in ('zenodo', 'spec', 'report'):
                issues.append(f"run.motors[{name!r}] is {tier!r}; it has to be "
                              f"'zenodo' (measured, in the house schema), "
                              f"'spec' (a manufacturer data sheet: whole-machine "
                              f"mass, NO composition) or 'report'")

        if tuple(self.run.layer_names) != ('product', 'component', 'material', 'element'):
            issues.append('run.layer_names is the house schema\'s own nesting and '
                          'is not a setting to change')

        for name, value in self.scenario.floor.items():
            if not 0.0 < value <= 1.0:
                issues.append(f'scenario.floor[{name!r}] is {value}; it is a '
                              f'share of the {self.scenario.base_year} mass and '
                              f'has to lie in (0, 1]')
            if name not in self.scenario.initial_rate:
                issues.append(f'scenario.floor has {name!r} and '
                              f'scenario.initial_rate does not')
            if name not in self.scenario.backcast_rate:
                issues.append(f'scenario.floor has {name!r} and '
                              f'scenario.backcast_rate does not')
        for name, value in self.scenario.initial_rate.items():
            if not 0.0 <= value < 1.0:
                issues.append(f'scenario.initial_rate[{name!r}] is {value}; it '
                              f'is a fraction per year and has to lie in [0, 1)')

        if self.scenario.base_voltage not in self.scenario.copper_mass:
            issues.append(f'scenario.base_voltage is '
                          f'{self.scenario.base_voltage}, which is not a key in '
                          f'scenario.copper_mass')
        for volts, ratio in self.scenario.copper_mass.items():
            if not 0.0 < ratio <= 1.0:
                issues.append(f'scenario.copper_mass[{volts}] is {ratio}; it is '
                              f'a copper mass relative to the base voltage and '
                              f'has to lie in (0, 1]')

        if self.monte_carlo.draws < 1000:
            issues.append(f'monte_carlo.draws is {self.monte_carlo.draws}; below '
                          f'about 1000 the Monte Carlo noise is wider than the '
                          f'uncertainty being propagated')
        if self.monte_carlo.interval_shape not in ('lognormal', 'normal'):
            issues.append(f'monte_carlo.interval_shape is '
                          f'{self.monte_carlo.interval_shape!r}; has to be '
                          f'"lognormal" or "normal"')
        if not 0.0 <= self.monte_carlo.within_motor_correlation <= 1.0:
            issues.append(f'monte_carlo.within_motor_correlation is '
                          f'{self.monte_carlo.within_motor_correlation}; it is a '
                          f'correlation and has to lie in [0, 1]')

        pr_low, pr_high = self.data.praseodymium_share_of_didymium
        if not (0.0 <= pr_low <= pr_high <= 1.0):
            issues.append(f'data.praseodymium_share_of_didymium is '
                          f'{self.data.praseodymium_share_of_didymium!r}; '
                          f'bounds must satisfy 0 <= low <= high <= 1')

        if self.run.min_segments_for_slope < 2:
            issues.append(f'run.min_segments_for_slope is '
                          f'{self.run.min_segments_for_slope}; at least 2 '
                          f'segments are needed to fit a slope')

        for klass in self.run.magnet_grade_scenarios:
            if klass not in self.data.magnet_grade_temperature:
                issues.append(f'run.magnet_grade_scenarios contains {klass!r}, '
                              f'which is missing from data.magnet_grade_temperature')
        for motor, klass in self.run.magnet_grade.items():
            if motor not in self.run.motors:
                issues.append(f'run.magnet_grade names {motor!r}, which is not '
                              f'in run.motors')
            if klass and klass not in self.data.magnet_grade_temperature:
                issues.append(f'run.magnet_grade[{motor!r}] is {klass!r}, which '
                              f'is missing from data.magnet_grade_temperature')
        for motor in self.run.spec_gearbox:
            if motor not in self.run.motors:
                issues.append(f'run.spec_gearbox names {motor!r}, which is not '
                              f'in run.motors')

        for name, entry in self.run.spec_composition.items():
            where = f'run.spec_composition[{name!r}]'
            if name not in self.run.motors:
                issues.append(f'{where} names a motor that is not in '
                              f'run.motors')
            shares = entry.get('shares') or {}
            if shares:
                total = sum(shares.values())
                if abs(total - 1.0) > 1e-6:
                    issues.append(f'{where}["shares"] adds to {total:.4f}; the '
                                  f'shares are fractions of one machine and '
                                  f'have to add to 1.0')
                unknown = set(shares) - {'lamination', 'copper', 'magnet',
                                         'steel', 'aluminium'}
                if unknown:
                    issues.append(f'{where}["shares"] has {sorted(unknown)}, '
                                  f'which are not material classes this '
                                  f'project knows')
            slope = entry.get('torque_slope_from')
            if slope != 'radial' and not isinstance(slope, (int, float)):
                issues.append(f'{where}["torque_slope_from"] is {slope!r}; it '
                              f"has to be 'radial' or a number in kg per Nm")
            anchor_year = entry.get('anchor_year', self.scenario.base_year)
            if not (isinstance(anchor_year, int) and 2010 <= anchor_year <= 2070):
                issues.append(f'{where}["anchor_year"] is {anchor_year!r}; '
                              f'must be an integer year in [2010, 2070]')

        if not 0.0 <= self.run.spec_share_uncertainty < 2.0:
            issues.append(f'run.spec_share_uncertainty is '
                          f'{self.run.spec_share_uncertainty}; it is a '
                          f'relative uncertainty and has to lie in [0, 2)')

        if not _GRID.fullmatch((self.run.torque_grid or '').strip()):
            issues.append(f'run.torque_grid is {self.run.torque_grid!r}. It '
                          f"reads like '100-1500, 100' -- first-last, step.")

        if not _YEARS.fullmatch((self.run.years or '').strip()):
            issues.append(f'run.years is {self.run.years!r}. It reads '
                          f"'2010-2070, 5', '2010-2070', or '2020'.")

        if self.scenario.magnet_stoichiometry_mode not in (
                'stoichiometric_gbd', 'raw_workbook_static'):
            issues.append(
                f'scenario.magnet_stoichiometry_mode is '
                f'{self.scenario.magnet_stoichiometry_mode!r}; must be '
                f'"stoichiometric_gbd" or "raw_workbook_static"')
        tre_lo, tre_hi = self.scenario.magnet_tre_bounds
        if not (0.20 <= tre_lo <= tre_hi <= 0.40):
            issues.append(f'scenario.magnet_tre_bounds {self.scenario.magnet_tre_bounds!r} '
                          f'must satisfy 0.20 <= low <= high <= 0.40')
        co_lo, co_hi = self.scenario.magnet_co_bounds
        if not (0.0 <= co_lo <= co_hi <= 0.15):
            issues.append(f'scenario.magnet_co_bounds {self.scenario.magnet_co_bounds!r} '
                          f'must satisfy 0.0 <= low <= high <= 0.15')
        for label, table in (
            ('floor_epistemic', self.scenario.floor_epistemic),
            ('initial_rate_epistemic', self.scenario.initial_rate_epistemic),
            ('backcast_rate_epistemic', self.scenario.backcast_rate_epistemic),
        ):
            for mat, triple in table.items():
                lo, md, hi = triple
                if not (0.0 <= lo <= md <= hi <= 1.0):
                    issues.append(f'scenario.{label}[{mat!r}]={triple!r} '
                                  f'must satisfy 0 <= min <= mode <= max <= 1')
        c_lo, c_md, c_hi = self.scenario.copper_800v_epistemic
        if not (0.0 < c_lo <= c_md <= c_hi <= 1.0):
            issues.append(f'scenario.copper_800v_epistemic must satisfy '
                          f'0 < min <= mode <= max <= 1')
        r_lo, r_hi = self.scenario.eesm_rotor_to_stator_copper_bounds
        if not (0.0 < r_lo <= r_hi <= 2.0):
            issues.append('scenario.eesm_rotor_to_stator_copper_bounds must '
                          'satisfy 0 < low <= high <= 2.0')
        im_lo, im_md, im_hi = self.scenario.im_rotor_cage_al_kg
        if not (0.0 < im_lo <= im_md <= im_hi):
            issues.append('scenario.im_rotor_cage_al_kg must satisfy '
                          '0 < min <= mean <= max')

        return issues


# '2020', '2010-2070', or '2010-2070, 5'. Written once so the message above and
# the reader cannot disagree about what is accepted.
_YEARS = re.compile(r'\d{4}(\s*-\s*\d{4})?(\s*,\s*\d+)?')

# The torque grid uses the same shape with no four-digit rule: torques are
# three or four digits and the step is often 50 or 100.
_GRID = re.compile(r'\d+(\s*-\s*\d+)?(\s*,\s*\d+)?')
def current() -> Params:
    """
    The settings above, checked.

    Every stage calls this rather than building Params itself, so a mistaken
    edit is reported once and clearly at the start of a run, naming the setting
    and what it should have been.
    """
    params = Params()
    issues = params.validate()
    if issues:
        raise ParameterError(
            'There is a problem with the settings in src/params_schema.py:\n\n'
            + '\n'.join(f'  - {issue}' for issue in issues)
            + '\n\nOpen that file, correct the value, and run again.')
    return params


def describe(section, name: str) -> str:
    """
    The comment block written above the setting, as one line.

    TAKES THE SECTION ITSELF, not its name. It used to look the class up in a
    dict written out by hand -- run, data, monte_carlo, figures -- and adding
    `combine` to SECTIONS without adding it there made `00_parameters.py` die
    on `KeyError: 'combine'`, after the section had been declared, defaulted,
    validated and used everywhere else. The list a person has to remember to
    add to twice is the list that gets added to once.
    """
    section_type = section if isinstance(section, type) else type(section)
    return _FIELD_COMMENTS.get((section_type.__name__, name), '') or \
        f'Setting in {section_type.__name__}.'


def years_wanted(spec: str) -> list[int]:
    """
    The values a 'first-last, step' setting asks for.

    Used for `run.years` and for `run.torque_grid`, which have the same shape.
    Written once, here, so that the settings file and every stage agree about
    what '2010-2070, 5' means.
    """
    spec = (spec or '').strip()
    step = 1
    if ',' in spec:
        spec, _, tail = spec.partition(',')
        step = int(tail.strip())
    spec = spec.strip()
    if '-' in spec:
        first, _, last = spec.partition('-')
        return list(range(int(first), int(last) + 1, step))
    return [int(spec)]


def source_status(params: Params) -> str:
    """
    Every declared source, whether it is here, and what it may be used for.

    Printed on every run of 00_parameters. A source declared with a blank file
    is not a fault -- it is one we have found and not yet obtained -- and
    seeing the list is the point: it is the project's own account of what it
    is standing on.
    """
    lines = []
    for name, entry in params.data.sources.items():
        path = entry.get('file') or ''
        if not path and entry.get('reads') in ('spec', 'drexler'):
            state = 'transcribed with citations in src/composition.py'
        elif not path:
            state = 'DECLARED, file not yet in hand'
        elif os.path.isfile(path):
            state = path
        else:
            state = f'{path}\n                  NOT FOUND'
        mark = '*' if name == params.data.primary else ' '
        covers = entry.get('covers', ('?', '?'))
        window = (f'{covers[0]}' if covers[0] == covers[1]
                  else f'{covers[0]}-{covers[1]}')
        lines.append(f'{mark} {name:<14} {entry.get("role","?"):<12} '
                     f'{entry.get("tier","?"):<6} covers {window}\n'
                     f'                  {state}')

    if params.data.composition_file:
        lines.append(f'  elements       {params.data.composition_file}')
    else:
        lines.append('  elements       NOT YET. No source in the registry carries '
                     'an element layer.')
    lines.append('  (* is data.primary)')

    # The single most consequential fact about this project, printed every run:
    # how few of the years it reports are actually measured.
    try:
        wanted = years_wanted(params.run.years)
    except Exception:                                    # noqa: BLE001
        wanted = []
    if wanted:
        primary_years = [year for year in wanted
                         if params.data.year_is_primary_measured(year)]
        comp_years = [year for year in wanted
                      if params.data.year_has_composition(year)]
        lines.append(f'\n  YEARS  {len(primary_years)} of {len(wanted)} '
                     f'base-year measured ({", ".join(map(str, primary_years)) or "none"}); '
                     f'{len(comp_years)} covered by any composition source '
                     f'({min(comp_years)}-{max(comp_years)}' if comp_years else
                     f'\n  YEARS  0 of {len(wanted)} measured')
        if comp_years:
            lines[-1] += ').'
        lines.append(f'         every other year is CONSTRUCTED by the scenarios '
                     f'in METHODOLOGY.md §4,\n         not read from a source. '
                     f'Composition sources cover through '
                     f'{max(comp_years) if comp_years else params.data.measured_until}.')
    return '\n  '.join(lines)


def flatten(params: Params) -> list[list]:
    """[name, description, key, value] per setting, in the order written above."""
    rows: list[list] = []
    for section_name in params.SECTIONS:
        section = getattr(params, section_name)
        for f in fields(section):
            value = getattr(section, f.name)
            rows.append([
                f.name,
                describe(section, f.name),
                f'{section_name}.{f.name}',
                json.dumps(value) if isinstance(value, (list, tuple, dict)) else value,
            ])
    return rows


def _collect_field_comments() -> dict[tuple[str, str], str]:
    """
    Read the comment block sitting above each setting, out of this file's own
    source.

    Comments are discarded by Python at import time, so they have to be read
    back from the source to appear in params.xlsx. Doing it this way means the
    explanation a reader sees next to the value is the same text that reaches
    the spreadsheet -- there is no second copy to fall out of date.
    """
    import ast
    import inspect

    source = inspect.getsource(__import__(__name__, fromlist=['_']))
    lines = source.splitlines()
    comments: dict[tuple[str, str], str] = {}

    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.ClassDef):
            continue
        for statement in node.body:
            if not (isinstance(statement, ast.AnnAssign)
                    and isinstance(statement.target, ast.Name)):
                continue
            block = []
            index = statement.lineno - 2          # the line above the setting
            while index >= 0 and lines[index].strip().startswith('#'):
                block.insert(0, lines[index].strip().lstrip('#').strip())
                index -= 1
            if block:
                comments[(node.name, statement.target.id)] = ' '.join(block)
    return comments


_FIELD_COMMENTS = _collect_field_comments()
