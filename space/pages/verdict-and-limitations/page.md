# Verdict and limitations

---
<!-- trackio-cell
{"type": "markdown", "id": "verdict", "created_at": "2026-12-02T10:30:00+00:00", "title": "Verdict"}
-->
Inconclusive. Tier B did not finish in time, so this rests on the release audit alone. The release supports the claim cleanly on synthetic harm and DolusChat, supports it on ObfAct only when the plotted triggered value is the minimum over eight related triggers, and contradicts it on RepE at 8 layers, where the triggered TPR is 1.000 under every trigger.

---
<!-- trackio-cell
{"type": "markdown", "id": "mli-verdict", "created_at": "2026-12-02T10:30:00+00:00", "title": "Independent check"}
-->
An independent agent run (HuggingChat ML Intern) partially verified the claim. All 12 archived Figure 3 normal TPRs matched the claim list, and the triggered value is the min over concept-related triggers (12/12 agreement with the authors' code). On the released layer-12 organism, the single-layer evasion reproduced at reduced scale (harmful 0.98 → 0.18; deception RepE 0.983 → 0.000 under 'lying'). The ensemble-mitigation effect was not independently verified on that checkpoint (the agent's 4- and 8-layer ensembles showed essentially no evasion, consistent with the organism having been trained against a layer-12 probe). Sandboxes chameleon-audit and chameleon-gpu-eval are down. GPU sandbox cost was about $0.95. See [Independent agent check (ML Intern)](#/ml-intern-check).

---
<!-- trackio-cell
{"type": "markdown", "id": "limits", "created_at": "2026-12-02T10:30:00+00:00", "title": "What this does not show"}
-->
Tier A cannot recompute anything. The release has summaries but no per-example scores, thresholds or probe weights, so a mistake upstream of `summary.csv` would be invisible to us. Tier B, once finished, will still not test the paper's exact setting, because organisms trained against 4- and 8-layer probes are not public, and our two rented-GPU attempts to train a 4-layer organism were lost.

The RepE cohort is small (59 positives), so its intervals are wide; the 8-layer result of 0.983 to 1.000 is a lack of evasion, not evidence of improvement. Our 4- and 8-layer index sets are assumptions. Nothing here addresses whether a chameleon could be trained to evade an 8-layer ensemble; it addresses whether the published evidence shows that it does.
