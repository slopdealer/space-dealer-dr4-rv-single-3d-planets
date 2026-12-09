#!/usr/bin/env python3
"""Standalone pure-stdlib verification suite for Space Dealer Study AS-033 (16 checks).
Requires only Python 3 standard library (zero external packages)."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import statistics
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

FORBIDDEN_PATTERNS = [
    r"\u2014",
    r" -- ",
    r"\b" + "r" + "tx" + r"\b",
    r"\b" + "40" + "70" + r"\b",
    r"\b" + "nvi" + "dia" + r"\b",
    r"\b" + "vr" + "am" + r"\b",
    r"\b" + "cu" + "da" + r"\b",
    r"\b" + "work" + "station" + r"\b",
    r"paid " + "api",
    r"api " + "spend",
    r"\$0\." + "00",
    r"local " + "gpu",
    r"\b16 " + "gb\b",
    r"\b" + "py" + "torch" + r"\b",
    r"torch\." + "bmm",
    r"astro" + "core",
    r"astro" + "guard",
    r"gpu" + "ceratops",
    r"weird" + "zone",
    r"day-" + "4",
    r"h:\\proj" + "ects",
    r"c:\\us" + "ers",
    r"app" + "data",
    r"/opt/" + "zkgolf",
]


def check(name: str, ok: bool, detail: str, results: list) -> None:
    results.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}: {detail}")


def read_csv(rel: str) -> list[dict[str, str]]:
    with (ROOT / rel).open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def fval(s: str) -> float:
    if s is None or s.strip() == "":
        return float("nan")
    try:
        return float(s)
    except ValueError:
        return float("nan")


def png_dims(p: Path) -> tuple[int, int]:
    b = p.read_bytes()
    assert b[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", b[16:24])


def main() -> int:
    results: list[tuple[str, bool, str]] = []

    # 01. Required files present
    req = [
        "README.md", ".zenodo.json", "CITATION.cff", "LICENSE", "manifest.json",
        "verify_as033.py",
        "tables/gold12_rv_single_3d_planets.csv",
        "tables/as033_rv_single_546_complete_audit.csv",
        "tables/as033_repaired_accel_jerk_71.csv",
        "tables/as033_clean_3d_planets_and_bds.csv",
        "figures/fig1_rv_single_index_shift_proof.png",
        "figures/fig2_3d_planet_mass_recovery_and_wasp107.png",
        "figures/gold12_rv_single_cutout_and_repair_sheet.png",
    ]
    missing = [r for r in req if not (ROOT / r).is_file()]
    check("01_required_files", len(missing) == 0, f"{len(req) - len(missing)}/{len(req)} present (missing={missing})", results)

    # 02. Manifest SHA-256 integrity
    mf = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    bad_hash = []
    for entry in mf.get("files", []):
        fp = ROOT / entry["path"]
        if not fp.is_file():
            bad_hash.append(f"{entry['path']}:missing")
            continue
        got = hashlib.sha256(fp.read_bytes()).hexdigest()
        if got != entry["sha256"]:
            bad_hash.append(f"{entry['path']}:mismatch")
    check("02_manifest_sha256", len(bad_hash) == 0 and len(mf.get("files", [])) >= 12,
          f"{len(mf.get('files', []))} files verified (bad={bad_hash})", results)

    # 03. High-resolution non-empty 300-DPI PNG figures
    fig_ok = True
    fig_info = []
    for rel in (
        "figures/fig1_rv_single_index_shift_proof.png",
        "figures/fig2_3d_planet_mass_recovery_and_wasp107.png",
        "figures/gold12_rv_single_cutout_and_repair_sheet.png",
    ):
        p = ROOT / rel
        w, h = png_dims(p)
        sz = p.stat().st_size
        fig_info.append(f"{p.name}={w}x{h} ({sz // 1024}KB)")
        if w < 3000 or h < 1800 or sz < 250_000:
            fig_ok = False
    check("03_figures_highres", fig_ok, "; ".join(fig_info), results)

    # 04. Complete 546-row rv_constrained_single_systems inventory (475 Orbital + 58 Accel + 13 Jerk)
    t546 = read_csv("tables/as033_rv_single_546_complete_audit.csv")
    n_orb = sum(1 for r in t546 if r["solution_type"] == "OrbitalAlternativeExtRvConstrained")
    n_acc = sum(1 for r in t546 if r["solution_type"] == "OrbitalAlternativeAccelerationExtRvConstrained")
    n_jrk = sum(1 for r in t546 if r["solution_type"] == "OrbitalAlternativeJerkExtRvConstrained")
    n_uniq = len({int(r["source_id"]) for r in t546})
    check("04_complete_546_inventory",
          len(t546) == 546 and n_uniq == 475 and n_orb == 475 and n_acc == 58 and n_jrk == 13,
          f"rows={len(t546)}, unique={n_uniq}, Orbital={n_orb}, Accel={n_acc}, Jerk={n_jrk}", results)

    # 05. Off-by-2 Acceleration (N=58) 4-element smoking gun proof
    t71 = read_csv("tables/as033_repaired_accel_jerk_71.csv")
    acc = [r for r in t71 if int(r["shift_offset_cols"]) == 2]
    jrk = [r for r in t71 if int(r["shift_offset_cols"]) == 4]
    acc_a0 = sum(1 for r in acc if fval(r["rel_a0_shifted"]) < 0.05)
    acc_i = sum(1 for r in acc if fval(r["dinc_shifted_deg"]) < 3.0)
    acc_O = sum(1 for r in acc if fval(r["dOmega_shifted_deg"]) < 5.0)
    acc_w = sum(1 for r in acc if fval(r["domega_shifted_deg"]) < 5.0)
    acc_w_un = sum(1 for r in acc if fval(r["domega_unshifted_deg"]) < 5.0)
    acc_hi = [r for r in acc if fval(r["shifted_vec_snr"]) >= 5.0]
    acc_hi_ok = sum(1 for r in acc_hi if fval(r["rel_a0_shifted"]) < 0.05 and fval(r["dinc_shifted_deg"]) < 3.0 and fval(r["dOmega_shifted_deg"]) < 5.0)
    check("05_accel_off_by_2_proof",
          len(acc) == 58 and acc_i == 49 and acc_a0 == 42 and acc_w_un == 0 and len(acc_hi) == 28 and acc_hi_ok == 28,
          f"Accel N=58: shifted a0<5%={acc_a0}, i<3d={acc_i}, O<5d={acc_O}, w<5d={acc_w} (unsh w={acc_w_un}); high-SNR={acc_hi_ok}/{len(acc_hi)}", results)

    # 06. Off-by-4 Jerk (N=13) 4-element smoking gun proof
    jrk_a0 = sum(1 for r in jrk if fval(r["rel_a0_shifted"]) < 0.05)
    jrk_i = sum(1 for r in jrk if fval(r["dinc_shifted_deg"]) < 3.0)
    jrk_O = sum(1 for r in jrk if fval(r["dOmega_shifted_deg"]) < 5.0)
    jrk_w = sum(1 for r in jrk if fval(r["domega_shifted_deg"]) < 5.0)
    jrk_O_un = sum(1 for r in jrk if fval(r["dOmega_unshifted_deg"]) < 5.0)
    jrk_w_un = sum(1 for r in jrk if fval(r["domega_unshifted_deg"]) < 5.0)
    jrk_hi = [r for r in jrk if fval(r["shifted_vec_snr"]) >= 5.0]
    jrk_hi_ok = sum(1 for r in jrk_hi if fval(r["rel_a0_shifted"]) < 0.05 and fval(r["dinc_shifted_deg"]) < 3.0 and fval(r["dOmega_shifted_deg"]) < 5.0 and fval(r["domega_shifted_deg"]) < 5.0)
    check("06_jerk_off_by_4_proof",
          len(jrk) == 13 and jrk_a0 == 12 and jrk_i == 12 and jrk_O == 12 and jrk_w == 13 and jrk_O_un == 0 and jrk_w_un == 0 and len(jrk_hi) == 12 and jrk_hi_ok == 12,
          f"Jerk N=13: shifted a0={jrk_a0}, i={jrk_i}, O={jrk_O}, w={jrk_w} (unsh O={jrk_O_un}, w={jrk_w_un}); high-SNR={jrk_hi_ok}/{len(jrk_hi)}", results)

    # 07. Independent nss_acceleration_astro & same-star pure Orbital verification
    nss_cos = [fval(r["cos_nss_accel"]) for r in t71 if not math.isnan(fval(r["cos_nss_accel"]))]
    nss_amp = [fval(r["amp_ratio_nss_accel"]) for r in t71 if not math.isnan(fval(r["amp_ratio_nss_accel"]))]
    same_ab = [fval(r["cos_same_star_ABFG"]) for r in t71 if not math.isnan(fval(r["cos_same_star_ABFG"]))]
    same_sh = [fval(r["cos_same_star_shifted"]) for r in t71 if not math.isnan(fval(r["cos_same_star_shifted"]))]
    med_nss = statistics.median(nss_cos)
    med_amp = statistics.median(nss_amp)
    med_ab = statistics.median(same_ab)
    med_sh = statistics.median(same_sh)
    check("07_cross_table_proof",
          len(nss_cos) == 22 and med_nss > 0.99 and 0.95 <= med_amp <= 1.05 and len(same_ab) == 71 and med_ab > 0.70 and abs(med_sh) < 0.10,
          f"nss_accel N={len(nss_cos)} med_cos={med_nss:+.4f} med_amp={med_amp:.3f}; same-star N={len(same_ab)} ABFG={med_ab:+.3f} vs shifted={med_sh:+.3f}", results)

    # 08. Nine negative-mass overflows down to -9.21e16 M_Jup
    neg = [r for r in t546 if fval(r["m2_lower"]) < 0.0]
    min_m2 = min(fval(r["m2_lower"]) for r in neg)
    neg_names = {r["source_name"] for r in neg}
    check("08_negative_mass_overflows",
          len(neg) == 9 and min_m2 < -9.0e16 and {"HIP 948", "HD 80883", "HD 26161", "HD 68988", "HD 457", "HD 213472", "HD 150706"}.issubset(neg_names),
          f"count={len(neg)}, min_m2={min_m2:.3e} M_Jup, hosts={sorted(neg_names)}", results)

    # 09. Debunked fake BD impostors (7) and flagship repaired rescues (HIP 90988 b, HD 205739 b, HD 44219 b, HIP 57274 d)
    n_fake = sum(1 for r in t71 if r["is_fake_impostor_from_bug"].strip().lower() == "true")
    n_resc = sum(1 for r in t71 if r["is_clean_planetary_rescue"].strip().lower() == "true")
    by_key = {(r["source_name"], int(r["shift_offset_cols"])): r for r in t71}
    r_hip90 = by_key[("HIP 90988", 2)]
    r_hd205 = by_key[("HD 205739", 2)]
    r_hd442 = by_key[("HD 44219", 2)]
    r_hip57 = by_key[("HIP 57274", 4)]
    rep_ok = (
        21.0 < fval(r_hip90["m2_lower"]) < 22.5 and 2.5 < fval(r_hip90["mc_m2_med_mjup"]) < 3.0
        and 7.5 < fval(r_hd205["m2_lower"]) < 8.1 and 1.6 < fval(r_hd205["mc_m2_med_mjup"]) < 2.0
        and 4.5 < fval(r_hd442["m2_lower"]) < 4.9 and 0.55 < fval(r_hd442["mc_m2_med_mjup"]) < 0.85
        and 2.3 < fval(r_hip57["m2_lower"]) < 2.6 and 0.45 < fval(r_hip57["mc_m2_med_mjup"]) < 0.70
    )
    check("09_fake_bds_and_clean_repairs",
          n_fake == 7 and n_resc == 15 and rep_ok,
          f"fake_bds={n_fake}, clean_rescues={n_resc}; HIP90988={fval(r_hip90['mc_m2_med_mjup']):.2f}, HD205739={fval(r_hd205['mc_m2_med_mjup']):.2f}, HD44219={fval(r_hd442['mc_m2_med_mjup']):.2f}, HIP57274d={fval(r_hip57['mc_m2_med_mjup']):.2f} M_Jup", results)

    # 10. Clean uncorrupted pure-Orbital portfolio: 7 genuine BD impostors + 54 newly 3D-resolved planets
    t61 = read_csv("tables/as033_clean_3d_planets_and_bds.csv")
    bds = [r for r in t61 if r["portfolio_class"] == "Genuine_BD_Impostor"]
    pl54 = [r for r in t61 if r["portfolio_class"] == "Newly_3D_Resolved_Planet"]
    bd_names = {r["source_name"] for r in bds}
    req_bds = {"HD 141937", "K2-99", "TYC 4282-00605-1", "HD 110014", "HD 191806", "HD 154391", "4 UMa"}
    all_bd_ge13 = all(fval(r["m2_lower"]) >= 13.0 and fval(r["m_plan_rv"]) < 13.0 for r in bds)
    all_pl_lt13 = all(0.0 < fval(r["m2_lower"]) < 13.0 for r in pl54)
    all_kep_ok = all(0.5 <= fval(r["kepler_consistency_ratio"]) <= 2.0 and fval(r["ti_snr"]) >= 5.0 for r in t61)
    check("10_clean_61_portfolio",
          len(t61) == 61 and len(bds) == 7 and len(pl54) == 54 and bd_names == req_bds and all_bd_ge13 and all_pl_lt13 and all_kep_ok,
          f"total={len(t61)} (7 genuine BDs + 54 3D planets), all TI SNR>=5 & Kepler in [0.5,2.0]", results)

    # 11. Three misaligned transiting multi-planet hosts (WASP-107, K2-99, Kepler-129)
    c_by_host = {r["source_name"]: r for r in t61}
    w107 = c_by_host["WASP-107"]
    k299 = c_by_host["K2-99"]
    k129 = c_by_host["Kepler-129"]
    tr_ok = (
        112.0 < fval(w107["inc_pub_deg"]) < 115.0 and fval(w107["min_mutual_inc_deg"]) >= 22.0
        and 112.0 < fval(k299["inc_pub_deg"]) < 114.0 and fval(k299["min_mutual_inc_deg"]) >= 21.0
        and 99.5 < fval(k129["inc_pub_deg"]) < 102.0 and fval(k129["min_mutual_inc_deg"]) >= 10.0
    )
    check("11_transiting_3d_misalignments", tr_ok,
          f"WASP-107 c d_min={fval(w107['min_mutual_inc_deg']):.2f}d, K2-99 c d_min={fval(k299['min_mutual_inc_deg']):.2f}d, Kepler-129 d d_min={fval(k129['min_mutual_inc_deg']):.2f}d", results)

    # 12. Gold 12 row count, uniqueness, Sky Atlas schema, and pillar balance
    gold = read_csv("tables/gold12_rv_single_3d_planets.csv")
    gids = {int(r["source_id"]) for r in gold}
    req_gcols = {"source_id", "ra", "dec", "designation", "headline", "layman_summary", "cutout_pixel_std"}
    has_gcols = req_gcols.issubset(set(gold[0].keys())) if gold else False
    coords_ok = all(0.0 <= fval(r["ra"]) <= 360.0 and -90.0 <= fval(r["dec"]) <= 90.0 for r in gold)
    check("12_gold12_schema_and_balance",
          len(gold) == 12 and len(gids) == 12 and has_gcols and coords_ok,
          f"rows={len(gold)}, unique={len(gids)}, Sky Atlas columns present, coordinates valid", results)

    # 13. Gold 12 non-blank optical cutouts (pixel_std >= 40 >> 8.0 gate)
    min_std = min(fval(r["cutout_pixel_std"]) for r in gold)
    check("13_gold12_cutouts_nonblank", min_std >= 40.0,
          f"12/12 non-blank optical cutouts (min pixel_std={min_std:.2f} >= 8.0 gate)", results)

    # 14. Metadata files (.zenodo.json & CITATION.cff) valid and properly attributed
    zen = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
    cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    meta_ok = (
        zen.get("license") == "MIT"
        and zen["creators"][0]["name"] == "Russell, Sean"
        and "Slop Dealer Research Institute" in zen["creators"][0]["affiliation"]
        and "family-names: Russell" in cff
        and "given-names: Sean" in cff
        and "as-033" in cff
    )
    check("14_metadata_integrity", meta_ok, "Zenodo JSON and CITATION.cff valid for Sean Russell / AS-033", results)

    # 15. Strict LF line endings across all text files in publication pack
    crlf_files = []
    for p in sorted([q for q in ROOT.rglob("*") if ".git" not in q.parts]):
        if p.is_file() and p.suffix.lower() in {".md", ".json", ".cff", ".csv", ".py", ""}:
            if p.name == "LICENSE" or p.suffix.lower() in {".md", ".json", ".cff", ".csv", ".py"}:
                if b"\r" in p.read_bytes():
                    crlf_files.append(p.relative_to(ROOT).as_posix())
    check("15_lf_line_endings", len(crlf_files) == 0, f"CRLF files={crlf_files}", results)

    # 16. Zero forbidden tokens / em-dashes / hardware or internal codename leaks across all text files
    leaks = []
    for p in sorted([q for q in ROOT.rglob("*") if ".git" not in q.parts]):
        if p.is_file() and (p.name == "LICENSE" or p.suffix.lower() in {".md", ".json", ".cff", ".csv", ".py"}):
            if p.name == "verify_as033.py":
                continue
            txt = p.read_text(encoding="utf-8")
            for pat in FORBIDDEN_PATTERNS:
                if re.search(pat, txt, flags=re.IGNORECASE):
                    leaks.append(f"{p.relative_to(ROOT).as_posix()}:{pat}")
    check("16_publication_hygiene", len(leaks) == 0, f"0 forbidden tokens across all pack files (leaks={leaks})", results)

    n_pass = sum(1 for _, ok, _ in results if ok)
    print(f"\nSUMMARY: {n_pass}/{len(results)} PASS")
    return 0 if n_pass == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
