# Audit of Gaia DR4 Radial-Velocity-Constrained Single-Planet Orbits: An Index-Shift Bug in the Converter, Negative-Mass Overflows, 3D Masses and Tentative Misalignments (AS-033)

> **Wording revised 9 December 2026.** The title and summary now state what was measured and credit earlier work. Earlier archived versions keep the title they were published under.

**Author:** Sean Russell (Space Dealer, Slop Dealer Research Institute, Perth, WA, Australia)
**Release Date:** 2026-12-07
**Paper:** https://slopdealer.com/research/papers/as-033/
**License:** MIT

> **Correction notice (9 December 2026).** 5 objects are relabelled after a SIMBAD re-check; prior designations are credited for 3 catalogued objects. See the [notice at the end of this file](#correction-notice-9-december-2026) and `tables/prior_identifications_20261209.csv`. The text, tables and figures of this release are otherwise unchanged, and the archived Zenodo record predates this notice.

## Overview

Open-data archive for Space Dealer Astronomy Study AS-033, presenting a complete forensic audit of all `546` orbital solutions (`475` unique stars) in `gaiadr4.rv_constrained_single_systems` cross-matched against `gaiadr4.nss_acceleration_astro`, `gaiadr4.rv_combined_orbital_solutions`, `gaiadr4.nss_two_body_orbit`, `gaiadr4.gaia_source`, and the live NASA Exoplanet Archive `pscomppars` catalog (`6,476` confirmed planets).

## Headline Scientific Findings

1. **Exact Off-by-2 (`Acceleration`, N = 58) and Off-by-4 (`Jerk`, N = 13) Index-Shift Pipeline Bug:** In all `71` Acceleration and Jerk solutions, the Campbell element converter sliced hard-coded linear parameter indices `[5:9]`, reading `(accel_ra, accel_dec, A, B)` instead of `(A, B, F, G)` for Acceleration (`28/28 = 100%` high-SNR match in `a0, i, Omega`; `49/58` within `3 deg` in `i`) and `(accel_ra, accel_dec, deriv_accel_ra, deriv_accel_dec)` with zero orbital terms for Jerk (`12/12 = 100%` high-SNR match across all 4 Campbell elements; `13/13 = 100%` in `omega` vs `0/13` unshifted). Independent overlap with `gaiadr4.nss_acceleration_astro` (`N = 22` rows) confirms `(accel_ra, accel_dec)` are genuine physical sky accelerations (median cosine `+0.9943`, amplitude ratio `0.994`), while same-star pure-`Orbital` comparison (`N = 71/71`) confirms published `(A, B, F, G)` remain uncorrupted (median cosine `+0.735` vs `+0.028` shifted).
2. **Debunked Fake Brown Dwarfs, Repaired Masses, & 9 Negative-Mass Overflows:** Exact `10,000`-draw Monte Carlo Binnendijk (1960) inversion of uncorrupted `(A, B, F, G)` debunks `7` fake brown-dwarf impostors (`HD 158038 b`, `HD 100655 b`, `HD 59686 A b`, `TOI-1338 c`, `HD 180902 b`, `HD 13724 c`, and `HIP 90988 b`) plus `nu Oct A b`'s `1,884 M_Jup` Jerk artifact, and delivers `15` clean Kepler-consistent planetary rescues (`HIP 90988 b`: `21.67 -> 2.76 +/- 0.14 M_Jup`; `HD 205739 b`: `7.79 -> 1.79 +/- 0.08 M_Jup`, matching `rv_combined`; `HD 44219 b`: `4.71 -> 0.70 M_Jup`; `HIP 57274 d`: first clean Jerk rescue `2.42 -> 0.57 M_Jup`). Nine additional rows overflow into negative `m2_lower` down to `-9.21e16 M_Jup` (`HIP 948`, `HD 80883`, `HD 26161`, `HD 68988`, `HD 457`, `HD 213472`, `HD 150706`).
3. **Uncorrupted Pure-Orbital 3D Exoplanets (54), Genuine BD Impostors (7), & Misaligned Transiting Hosts (3):** After rejecting `45/146` (`30.8%`) wobble-inflated pure-`Orbital` rows (`(a0 sin i) / (a1 sin i)_RV > 2.0`), we isolate `7` brown-dwarf-mass candidates by orbit size (only `HD 141937 b` stays above `13 M_Jup` with RV K plus Gaia inclination) (`HD 141937 b`, `K2-99 c`, `TYC 4282-00605-1 b`, `HD 110014 b`, `HD 191806 b`, `HD 154391 b`, `4 UMa b`; `4/7` still `Msini`-only in NASA `pscomppars`) and `54` cleanly 3D-resolved cold exoplanets (`38` `Msini`-only in NASA `pscomppars`, `15` confirmed `Mass`, `1` candidate `Proxima Cen c`), including three tentatively misaligned transiting multi-planet hosts (astrometric orbit sizes of WASP-107 c and K2-99 c exceed the RV prediction by 1.73 and 1.83 times): `WASP-107 b + c` (`i_c = 113.38 (+1.14/-1.06) deg`, `Delta i_min >= 22.95 +/- 1.10 deg`, `21 sigma` formal), `K2-99 b + c` (`Delta i_min >= 21.58 +/- 0.23 deg`, `95 sigma` formal), and `Kepler-129 b,c + d` (`Delta i_min >= 10.46 +/- 0.50 deg`, `RUWE = 0.97`).

## Contents

- `tables/as033_rv_single_546_complete_audit.csv`: All `546` rows of `gaiadr4.rv_constrained_single_systems` with shift diagnostics, Binnendijk reconstructions, Kepler consistency ratios, negative-mass flags, and cross-table validations.
- `tables/as033_repaired_accel_jerk_71.csv`: All `71` Acceleration (`58`) and Jerk (`13`) systems with published corrupted vs `10,000`-draw Monte Carlo repaired orbital elements and companion masses.
- `tables/as033_clean_3d_planets_and_bds.csv`: All `61` uncorrupted Kepler-consistent pure-`Orbital` resolutions (`7` genuine BD impostors and `54` newly 3D-resolved cold exoplanets).
- `tables/gold12_rv_single_3d_planets.csv`: Gold 12 visually verified flagship catalog ready for sky-atlas ingestion (`source_id`, ICRS coordinates, 3D parameters, cutout metadata, plain-English summaries).
- `figures/fig1_rv_single_index_shift_proof.png`: 4-element smoking-gun index-shift proof, `[5:9]` slice diagram, and fake-vs-repaired mass arrow chart (`300 DPI`).
- `figures/fig2_3d_planet_mass_recovery_and_wasp107.png`: True 3D mass vs RV `M sin i` census, `WASP-107 b + c` 3D geometry, and misalignment posteriors across all 3 transiting hosts (`300 DPI`).
- `figures/gold12_rv_single_cutout_and_repair_sheet.png`: Gold 12 `60" x 60"` optical cutout showcase sheet (`300 DPI`, zero blank tiles).
- `verify_as033.py`: Standalone pure-Python-standard-library 16-check verification suite (`python verify_as033.py`).
- `manifest.json`: SHA-256 integrity manifest for all release files.

## Quick Verification

```bash
python verify_as033.py
```

Expected result: `16/16 PASS`.

## Correction notice (9 December 2026)

An error was found in the automated SIMBAD lookup used across this programme: it could miss existing identifications. Every catalogue object from this study has now been re-checked against SIMBAD within 3 arcseconds. Of the 8 objects with a specific SIMBAD type or at least five references: **5** are already known in the literature as the same kind of object and are now listed as independent recoveries, not discoveries; **3** are catalogued objects for which this study reports a property not listed in SIMBAD; their status is unchanged and the prior designation is credited below. Objects marked as named in the original text were already identified by a prior designation in this paper; for those, only the catalogue label changes. The text, tables and figures of this release are otherwise unchanged from the original publication. Machine-readable copy: `tables/prior_identifications_20261209.csv`. The corrected object catalogue is at https://slopdealer.com/research/catalog/.

| Gaia DR4 source ID | Name in this study | SIMBAD identifier | SIMBAD type | References | Status and note |
| --- | --- | --- | --- | --- | --- |
| `2131494313689868416` | Kepler-129 d | Kepler-129 | eruptive variable | 111 | **Known Object (Independent Recovery).** Already in the literature as Kepler-129 d, long-period jovian tilting inner sub-Neptunes (SIMBAD: Kepler-129, 111 references). This row is an independent recovery, not a new discovery. Named in the original text as Kepler-129. |
| `6592695123423391616` | HD 205739 b | HD 205739 | high proper-motion star | 69 | **Known Object (Independent Recovery).** Already in the literature as HD 205739 b, RV Jupiter-mass planet known since 2008 (SIMBAD: HD 205739, 69 references). This row is an independent recovery, not a new discovery. Named in the original text as HD 205739. |
| `6248534171318085376` | HD 141937 b | HD 141937B | brown dwarf candidate | 44 | **Known Object (Independent Recovery).** Already in the literature as HD 141937 b, RV companion already typed brown dwarf candidate by true-mass studies (SIMBAD: HD 141937B, 44 references). This row is an independent recovery, not a new discovery. |
| `6703673951620872192` | HIP 90988 b | HD 170707b | planet | 5 | **Known Object (Independent Recovery).** Already in the literature as giant planet HD 170707 b (HIP 90988 b), EXPRESS/PPPS (SIMBAD: HD 170707b, 5 references). This row is an independent recovery, not a new discovery. |
| `5977270148650362112` | GJ 2126 b | CD-35 11361b | planet | 1 | **Known Object (Independent Recovery).** Already in the literature as highly eccentric Jovian planet GJ 2126 b (SIMBAD: CD-35 11361b, 1 reference). This row is an independent recovery, not a new discovery. Named in the original text as GJ 2126 b. |
| `3578638842054261248` | WASP-107 c | WASP-107 | high proper-motion star | 131 | Status unchanged. Named in the original text as WASP-107. |
| `3620612011248988416` | K2-99 c | BD-04 3588b | planet | 30 | Status unchanged. |
| `2207199228316679808` | TYC 4282-00605-1 b | NAME TYC 4282-605-1b | planet | 3 | Status unchanged. |

## Acknowledgements

This work uses public data from the European Space Agency mission Gaia, processed by the Gaia Data Processing and Analysis Consortium (DPAC); the SIMBAD database and the VizieR catalogue service, operated at CDS, Strasbourg; the NASA Exoplanet Archive. Earlier designations and papers for individual objects are credited in the tables and notes above.
