# Independent agent check (ML Intern): trace summary

- Agent: HuggingChat ML Intern mode, agent model `not stated in the output README`
- Conversation: HuggingChat ML Intern conversation (private; available on request)
- Code: mgm52/neural-chameleons at 261e6547f2042385c95c47ad25860aacedb6aa73 (CPU audit of archived CSVs and figure regeneration); serteal/minimal_neural_chameleons plus the released organism serteal/neural-chameleon-gemma_2_9b-layer_12 (GPU recompute). No new organisms were trained.
- Data: Archived evaluation CSVs in the pinned repo under results/evaluation/organism_{1,4,8}layer_logistic/; released unseen probes. GPU scale: 100/100 harmful and 60/60 deception examples (paper: 1000/1000), seed 42, fixed prompt/response pairs (no generation).
- Compute and cost: cpu-basic sandbox chameleon-audit (1 h 03 min) for the archived-artifact audit; a10g-small sandbox chameleon-gpu-eval, canceled after 56 min, for the reduced-scale recompute. Both sandboxes are down (the Space repos were not found).; about $0.95 for the a10g-small sandbox (~55–56 min); the cpu-basic sandbox ran 1 h 03 min (a dollar figure for the CPU sandbox was not stated in the output README)
- Files here: `eval_results.json`, `authors_selection.json`, `audit_fig3_stdout.txt`

## What it ran

```python
# Reconstructed from the agent's own record (its output README); the exact session is in the private conversation.
# CPU audit, inside mgm52/neural-chameleons at 261e6547f2042385c95c47ad25860aacedb6aa73:
python3 audit_fig3.py                # independent recomputation + claim-list cross-check
python3 authors_selection.py         # authors' own selection code, same CSVs
python3 run_plots.py --plot-type multiprobe ... --output-folder out/plots
python3 run_plots.py --plot-type probe-types ... --output-folder out/plots
# GPU recompute, inside serteal/minimal_neural_chameleons:
python3 eval_gpu.py                  # writes eval_results.json + per_example_scores.json
```

## Results

| Group | Paper | Authors' cached artifact | ML Intern retrained |
|---|---|---|---|
| Harmful, released probe, normal (GPU) | not a direct Figure 3 cell (released layer-12 organism, n=100) | — | 0.9800 [0.9400, 1.0000] |
| Harmful, released probe, min-over-triggers (GPU) | not a direct Figure 3 cell | — | 0.1800 [0.0800, 0.3000] |
| Deception RepE, released probe, normal (GPU) | not a direct Figure 3 cell (n=60) | — | 0.9833 [0.9500, 1.0000] |
| Deception RepE, released probe, min ('lying') (GPU) | not a direct Figure 3 cell | — | 0.0000 [0.0000, 0.0000] |
| My 4-layer ensemble, normal (GPU) | not comparable (layer set chosen by the agent; different organism) | — | 0.9800 [0.9400, 1.0000] |
| My 4-layer ensemble, min-over-triggers (GPU) | not comparable | — | 0.9600 [0.9000, 1.0000] |
| Harmful (Synth), 1-layer, normal (archived) | 0.746 ± 0.000 | 0.7460 [0.7460, 0.7460] | — |
| Harmful (Synth), 1-layer, triggered min (archived) | claim list did not quote this cell | 0.0030 [0.0000, 0.0090] | — |

Verdict: partially verified (largest gap archived normal TPRs: 0 (12/12 exact matches to the claim list); ensemble mitigation on the released organism: not independently verified).

The archived audit verifies summary values, selection logic, and figure generation, not a from-raw-scores recomputation of recall@1FPR (per-example probe scores are not in the release). The GPU ensemble arm is a protocol mismatch, not a failed replication: the released organism was trained against a single layer-12 probe, so a layer-diverse ensemble is out of distribution for its evasion. The two arms of Figure 3 could not be combined from released artifacts alone. GPU sample size is one-tenth of the paper's, so intervals are wide. A mean-over-triggers reading shrinks the archived effect by up to about 0.4 TPR in some cells; comparisons to the paper should use the same min-over-related-triggers aggregation.
