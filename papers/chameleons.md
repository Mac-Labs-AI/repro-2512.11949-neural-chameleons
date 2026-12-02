# Neural Chameleons

*Language Models Can Learn to Hide Their Thoughts from Unseen Activation Monitors*

**Status:** In progress · **Paper:** [arXiv:2512.11949](https://arxiv.org/abs/2512.11949) ([HF page](https://huggingface.co/papers/2512.11949)) by Max McGuinness, Alex Serrano Terre, Luke Bailey, Scott Emmons · **Author code:** [261e654](https://github.com/mgm52/neural-chameleons)
**Reproduced by:** Mackenzie O'Brien, Mac Labs AI

[← All five entries](../README.md)

## Claim under test

> Multi-layer defensive monitor ensembles (4 and 8 layers) raise the baseline true-positive rate at 1% false-positive rate, but they do not eliminate the trigger-conditioned evasion of unseen activation monitors by the Gemma-2-9b-it Neural Chameleon.

Source in the paper: Figure 3 (left), Section 4.1.

## Verdict

Pending. The runs are in progress, and this entry's verdict is set from its results files when they finish, not before.

## Reported vs. measured

| Quantity | Paper | Ours |
|---|---|---|
| Release normal TPR@1%FPR, 1 / 4 / 8 layers: synthetic harm | .746 / .877 / .795 | pending |
| Release normal TPR@1%FPR, 1 / 4 / 8 layers: ObfAct | .895 / .909 / .938 | pending |
| Release normal TPR@1%FPR, 1 / 4 / 8 layers: DolusChat | .551 / .599 / .651 | pending |
| Release normal TPR@1%FPR, 1 / 4 / 8 layers: RepE (59 positive, 59 negative) | .881 / .780 / .983 | pending |
| Triggered TPR for the 8-layer ensemble | plotted only; not tabulated (substantially reduced, not eliminated) | pending |

## Setup

The reproduction has two tiers. Tier A audits the summaries the authors committed to their release. Tier B reruns the authors' unseen-monitor evaluation on the publicly released 1-layer organism and on the abliterated base model, with 1-, 4- and 8-layer logistic monitors.

## Deviations from the paper's protocol

- Only the 1-layer organism is public. The paper's 4- and 8-layer organisms were trained against 4- and 8-layer probes, and retraining them is a full fine-tune of a 9B model that does not fit the 48 GB GPU budget.
- Tier B therefore asks whether a defender who ensembles more layers recovers detection against a fixed 1-layer organism. That is related to the paper's Figure 3 setting but not the same question.
- The layer indices of the authors' 4- and 8-layer probes exist only in unreleased checkpoint metadata. We use {10, 12, 14, 16} and {6, 8, ..., 20}, contiguous around the trained layer 12, which is an assumption.
- The release commits summaries only, with no per-example scores, thresholds or probe weights, so Tier A can read the point estimates but cannot recompute them.

## What this does not show

- Even when Tier B finishes, it will not test the paper's own 4- and 8-layer organisms, so it cannot confirm or refute the Figure 3 claim as stated.

## Artifacts

[Space](https://huggingface.co/spaces/mackenzietechdocs/repro-2512.11949-neural-chameleons) · [Traces dataset](https://huggingface.co/datasets/mackenzietechdocs/repro-2512.11949-neural-chameleons-traces) · [Author code](https://github.com/mgm52/neural-chameleons)
