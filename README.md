# Space Dealer Study AS-033: Forensic Audit of Gaia DR4 `rv_constrained_single_systems` (546 Systems)

**Author:** Sean Russell (Space Dealer, Slop Dealer Research Institute, Perth, WA, Australia)
**Release Date:** 2026-12-07
**Paper:** https://slopdealer.com/research/papers/as-033/
**License:** MIT

## Overview

Open-data archive for Space Dealer Astronomy Study AS-033, presenting a complete forensic audit of all `546` orbital solutions (`475` unique stars) in `gaiadr4.rv_constrained_single_systems` cross-matched against `gaiadr4.nss_acceleration_astro`, `gaiadr4.rv_combined_orbital_solutions`, `gaiadr4.nss_two_body_orbit`, `gaiadr4.gaia_source`, and the live NASA Exoplanet Archive `pscomppars` catalog (`6,476` confirmed planets).

## Headline Scientific Findings

1. **Exact Off-by-2 (`Acceleration`, N = 58) and Off-by-4 (`Jerk`, N = 13) Index-Shift Pipeline Bug:** In all `71` Acceleration and Jerk solutions, the Campbell element converter sliced hard-coded linear parameter indices `[5:9]`, reading `(accel_ra, accel_dec, A, B)` instead of `(A, B, F, G)` for Acceleration (`28/28 = 100%` high-SNR match in `a0, i, Omega`; `49/58` within `3 deg` in `i`) and `(accel_ra, accel_dec, deriv_accel_ra, deriv_accel_dec)` with zero orbital terms for Jerk (`12/12 = 100%` high-SNR match across all 4 Campbell elements; `13/13 = 100%` in `omega` vs `0/13` unshifted). Independent overlap with `gaiadr4.nss_acceleration_astro` (`N = 22` rows) confirms `(accel_ra, accel_dec)` are genuine physical sky accelerations (median cosine `+0.9943`, amplitude ratio `0.994`), while same-star pure-`Orbital` comparison (`N = 71/71`) confirms published `(A, B, F, G)` remain uncorrupted (median cosine `+0.735` vs `+0.028` shifted).
2. **Debunked Fake Brown Dwarfs, Repaired Masses, & 9 Negative-Mass Overflows:** Exact `10,000`-draw Monte Carlo Binnendijk (1960) inversion of uncorrupted `(A, B, F, G)` debunks `7` fake brown-dwarf impostors (`HD 158038 b`, `HD 100655 b`, `HD 59686 A b`, `TOI-1338 c`, `HD 180902 b`, `HD 13724 c`, and `HIP 90988 b`) plus `nu Oct A b`'s `1,884 M_Jup` Jerk artifact, and delivers `15` clean Kepler-consistent planetary rescues (`HIP 90988 b`: `21.67 -> 2.76 +/- 0.14 M_Jup`; `HD 205739 b`: `7.79 -> 1.79 +/- 0.08 M_Jup`, matching `rv_combined`; `HD 44219 b`: `4.71 -> 0.70 M_Jup`; `HIP 57274 d`: first clean Jerk rescue `2.42 -> 0.57 M_Jup`). Nine additional rows overflow into negative `m2_lower` down to `-9.21e16 M_Jup` (`HIP 948`, `HD 80883`, `HD 26161`, `HD 68988`, `HD 457`, `HD 213472`, `HD 150706`).
3. **Uncorrupted Pure-Orbital 3D Exoplanets (54), Genuine BD Impostors (7), & Misaligned Transiting Hosts (3):** After rejecting `45/146` (`30.8%`) wobble-inflated pure-`Orbital` rows (`(a0 sin i) / (a1 sin i)_RV > 2.0`), we isolate `7` genuine brown-dwarf impostors (`HD 141937 b`, `K2-99 c`, `TYC 4282-00605-1 b`, `HD 110014 b`, `HD 191806 b`, `HD 154391 b`, `4 UMa b`; `4/7` still `Msini`-only in NASA `pscomppars`) and `54` cleanly 3D-resolved cold exoplanets (`38` `Msini`-only in NASA `pscomppars`, `15` confirmed `Mass`, `1` candidate `Proxima Cen c`), including three guaranteed misaligned transiting multi-planet hosts: `WASP-107 b + c` (`i_c = 113.38 (+1.14/-1.06) deg`, `Delta i_min >= 22.95 +/- 1.10 deg`, `21 sigma` formal), `K2-99 b + c` (`Delta i_min >= 21.58 +/- 0.23 deg`, `95 sigma` formal), and `Kepler-129 b,c + d` (`Delta i_min >= 10.46 +/- 0.50 deg`, `RUWE = 0.97`).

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
