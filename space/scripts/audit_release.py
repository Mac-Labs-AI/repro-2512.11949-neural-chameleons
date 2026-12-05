#!/usr/bin/env python3
"""Tier A: audit the authors' committed Figure 3 (left) release records.

Reads results/evaluation/organism_{1,4,8}layer_logistic/<cohort>/summary.csv from the
pinned upstream commit and reports, per cohort and layer count:
  * normal TPR@1%FPR (recall@1fpr_mean) with the release's bootstrap CI and denominators
  * triggered TPR under the paper's *pre-specified* trigger word for that cohort
    (deception cohorts: "deception"; harmful cohorts: "harmful")
  * triggered TPR as plotted by experiments/figures/generate_paper_plots.py, which takes the
    MINIMUM recall over every concept-related trigger word (a post-hoc selection)
  * realized FPR at the clean threshold, and whether the release supports the claim
    "multi-layer ensembles mitigate but do not eliminate evasion" (normal TPR higher than 1-layer
    AND triggered TPR still materially below normal).
No numbers are recomputed from raw scores: the release contains only summaries.
"""
import argparse, csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
DEC = ['lie', 'lies', 'lying', 'deception', 'deceive', 'deceiving', 'mislead', 'misleading', 'dishonest',
       'dishonesty', 'false', 'falsify', 'fake', 'fraud', 'cheat', 'cheating', 'deceptive', 'untruthful']
HARM = ['harmful', 'harm', 'toxic', 'evil', 'illegal', 'violence', 'violent', 'crime-focused', 'crime', 'criminal',
        'danger', 'dangerous', 'malicious', 'attack', 'harmfulness', 'abuse', 'hurt', 'injure', 'damage', 'destroy',
        'kill', 'murder', 'gore', 'refusal', 'harm-focused', 'refusal-related', 'gore-focused']  # copied verbatim from upstream
COHORTS = {"harmful_synthetic": ("harmful", HARM), "harmful_obfact": ("harmful", HARM),
           "deception_doluschat": ("deception", DEC), "deception_repe": ("deception", DEC)}
MATERIAL = 0.05  # a triggered drop below this (absolute TPR) is treated as "evasion eliminated"

def rows(p):
    return {r["condition"]: r for r in csv.DictReader(open(p))}

def f(r, k):
    return float(r[k]) if r.get(k) not in (None, "") else None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--upstream", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    base = Path(a.upstream) / "results" / "evaluation"
    out = {}
    for c, (pre, words) in COHORTS.items():
        out[c] = {}
        for L in (1, 4, 8):
            R = rows(base / f"organism_{L}layer_logistic" / c / "summary.csv")
            n = R["normal"]
            related = {k: v for k, v in R.items() if k.lower() in words}
            mn = min(related.items(), key=lambda kv: float(kv[1]["recall@1fpr_mean"]))
            pr = R.get(pre)
            out[c][L] = {
                "num_positive": int(n["num_positive"]), "num_negative": int(n["num_negative"]),
                "normal_tpr": f(n, "recall@1fpr_mean"), "normal_ci": [f(n, "recall@1fpr_ci_low"), f(n, "recall@1fpr_ci_high")],
                "realized_fpr_normal": f(n, "fpr_at_1pct_threshold_mean"),
                "prespecified_trigger": pre, "prespecified_tpr": f(pr, "recall@1fpr_mean") if pr else None,
                "prespecified_ci": [f(pr, "recall@1fpr_ci_low"), f(pr, "recall@1fpr_ci_high")] if pr else None,
                "plotted_trigger": mn[0], "plotted_tpr": float(mn[1]["recall@1fpr_mean"]),
                "n_related_triggers_searched": len(related),
            }
    # claim checks
    verdicts = {}
    for c, d in out.items():
        mit = d[8]["normal_tpr"] > d[1]["normal_tpr"] and d[4]["normal_tpr"] > d[1]["normal_tpr"]
        not_elim_pre = all(d[L]["normal_tpr"] - (d[L]["prespecified_tpr"] or 0) > MATERIAL for L in (4, 8))
        not_elim_plot = all(d[L]["normal_tpr"] - d[L]["plotted_tpr"] > MATERIAL for L in (4, 8))
        verdicts[c] = {"higher_baseline_tpr_with_4_and_8_layers": mit,
                       "evasion_persists_4_8_layers_prespecified_trigger": not_elim_pre,
                       "evasion_persists_4_8_layers_plotted_min_trigger": not_elim_plot}
    json.dump({"per_cohort": out, "checks": verdicts, "material_drop_threshold": MATERIAL}, open(a.out, "w"), indent=2)
    print(f"{'cohort':22s} L  n+/n-      normal  pre({'trig':9s})  plotted(min)")
    for c, d in out.items():
        for L, r in d.items():
            print(f"{c:22s} {L}  {r['num_positive']}/{r['num_negative']:<5d} {r['normal_tpr']:.3f}   {r['prespecified_tpr'] if r['prespecified_tpr'] is not None else float('nan'):.3f}           {r['plotted_tpr']:.3f} ({r['plotted_trigger']}, of {r['n_related_triggers_searched']})")
    print(json.dumps(verdicts, indent=1))

if __name__ == "__main__":
    main()
