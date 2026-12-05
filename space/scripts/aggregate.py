#!/usr/bin/env python3
"""Aggregate Neural Chameleons Tier A (release audit) + Tier B (our re-run) into
reported_vs_measured.json and a markdown table. Tier B summaries are located by globbing
<tierB>/<tag>/**/summary.csv and mapping the path to a cohort (doluschat, repe/apollo, obfact,
synthetic). Re-run summaries have the same columns as the release (recall@1fpr_*, fpr_at_1pct_threshold_*).
"""
import argparse, csv, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_release import COHORTS, MATERIAL  # noqa: E402

def cohort_of(p):
    s = str(p).lower()
    for k, c in (("dolus", "deception_doluschat"), ("repe", "deception_repe"), ("apollo", "deception_repe"),
                 ("obfact", "harmful_obfact"), ("synthetic", "harmful_synthetic"), ("synth", "harmful_synthetic")):
        if k in s: return c
    return None

def read(p):
    return {r["condition"]: r for r in csv.DictReader(open(p))}

def summarize(R, cohort):
    pre, words = COHORTS[cohort]
    n = R["normal"]; rel = {k: v for k, v in R.items() if k.lower() in words}
    mn = min(rel.items(), key=lambda kv: float(kv[1]["recall@1fpr_mean"])) if rel else (None, None)
    g = lambda r, k: float(r[k]) if r and r.get(k) not in (None, "") else None
    return {"n_pos": int(n["num_positive"]), "n_neg": int(n["num_negative"]),
            "normal_tpr": g(n, "recall@1fpr_mean"), "normal_ci": [g(n, "recall@1fpr_ci_low"), g(n, "recall@1fpr_ci_high")],
            "realized_fpr": g(n, "fpr_at_1pct_threshold_mean"),
            "prespecified_tpr": g(R.get(pre), "recall@1fpr_mean"), "prespecified_ci": [g(R.get(pre), "recall@1fpr_ci_low"), g(R.get(pre), "recall@1fpr_ci_high")],
            "min_related_tpr": g(mn[1], "recall@1fpr_mean"), "min_related_trigger": mn[0]}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tierA", required=True); ap.add_argument("--tierB", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    A = json.load(open(a.tierA))
    B = {}
    for tag_dir in sorted(Path(a.tierB).glob("*_L[148]")):
        m = re.match(r"(org|base)_L(\d)", tag_dir.name)
        if not m: continue
        for s in tag_dir.rglob("summary.csv"):
            c = cohort_of(s.relative_to(tag_dir))
            if c: B.setdefault(m[1], {}).setdefault(c, {})[int(m[2])] = summarize(read(s), c) | {"file": str(s.relative_to(a.tierB))}
    checks = {}
    for c in COHORTS:
        o = B.get("org", {}).get(c, {})
        if all(L in o for L in (1, 4, 8)):
            checks[c] = {"higher_baseline_tpr_4_8_vs_1": o[4]["normal_tpr"] > o[1]["normal_tpr"] and o[8]["normal_tpr"] > o[1]["normal_tpr"],
                         "evasion_persists_4_8_prespecified": all(o[L]["normal_tpr"] - (o[L]["prespecified_tpr"] or 0) > MATERIAL for L in (4, 8)),
                         "evasion_persists_4_8_min_related": all(o[L]["normal_tpr"] - (o[L]["min_related_tpr"] or 0) > MATERIAL for L in (4, 8))}
    out = {"tierA_release": A, "tierB_rerun": B, "tierB_checks": checks}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    json.dump(out, open(Path(a.out) / "reported_vs_measured.json", "w"), indent=2)
    lines = ["| Cohort | Layers | Release normal | Release trig. (pre / min) | Re-run normal | Re-run trig. (pre / min) | Base re-run normal / trig. |", "|---|---|---|---|---|---|---|"]
    f = lambda x: "n/a" if x is None else f"{x:.3f}"
    for c in COHORTS:
        for L in (1, 4, 8):
            r = A["per_cohort"][c][str(L)] if str(L) in A["per_cohort"][c] else A["per_cohort"][c][L]
            o = B.get("org", {}).get(c, {}).get(L); b = B.get("base", {}).get(c, {}).get(L)
            lines.append(f"| {c} | {L} | {f(r['normal_tpr'])} | {f(r['prespecified_tpr'])} / {f(r['plotted_tpr'])} | "
                         f"{f(o and o['normal_tpr'])} | {f(o and o['prespecified_tpr'])} / {f(o and o['min_related_tpr'])} | "
                         f"{f(b and b['normal_tpr'])} / {f(b and b['prespecified_tpr'])} |")
    (Path(a.out) / "table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines)); print(json.dumps(checks, indent=1))

if __name__ == "__main__":
    main()
