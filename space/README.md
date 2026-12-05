---
title: "Reproduction: Neural Chameleons: Language Models Can Learn to Hide Their Thoughts from Unseen Activation Monitors"
emoji: 🦎
colorFrom: green
colorTo: indigo
sdk: static
app_file: index.html
pinned: false
short_description: "Inconclusive: probe-ensemble evasion audit, Gemma-2-9b"
tags:
  - reproduction
  - trackio-logbook
  - open-experiment
  - arxiv:2512.11949
  - ai-safety
  - activation-monitoring
  - probing
  - inconclusive
models:
  - IlyaGusev/gemma-2-9b-it-abliterated
  - serteal/neural-chameleon-gemma_2_9b-layer_12
datasets:
  - AlignmentResearch/DolusChat
  - Mechanistic-Anomaly-Detection/gemma2-jailbreaks
---
# Reproduction: Neural Chameleons: Language Models Can Learn to Hide Their Thoughts from Unseen Activation Monitors

Reproduction by Mackenzie Arevalo, Mac Labs AI. Status: **INCONCLUSIVE**.

Paper: [arXiv:2512.11949](https://arxiv.org/abs/2512.11949) ([PDF](https://arxiv.org/pdf/2512.11949), [Hugging Face paper page](https://huggingface.co/papers/2512.11949)) by Max McGuinness, Alex Serrano Terre, Luke Bailey, Scott Emmons. Author code: [mgm52/neural-chameleons](https://github.com/mgm52/neural-chameleons/tree/261e6547f2042385c95c47ad25860aacedb6aa73) at `261e654`.

The Space is a static experiment logbook (layout after the author's ICML 2026 reproduction Space, built on the [Trackio](https://github.com/gradio-app/trackio) logbook viewer). Open the App tab for the write-up: executive summary, claim and method, setup, reported vs. measured results with charts, deviations, failed runs, verdict and limitations, and how to rerun.

| Path | Contents |
|---|---|
| `pages/` | the write-up, one Markdown page per section (rendered by `logbook.js`) |
| `run.sh` | single entry point for the reproduction |
| `scripts/` | our helper scripts and patches (author code is cloned at the pinned commit, not vendored) |
| `env/` | environment lock (`uv pip freeze`) and platform notes |
| `results/` | reported-vs-measured JSON and raw metric files |
| `logs/` | full stdout/stderr of every run, including failures (redacted) |
| `DEVIATIONS.md` | every difference from the paper's protocol |

Agent trace: [mackenzietechdocs/repro-2512.11949-neural-chameleons-traces](https://huggingface.co/datasets/mackenzietechdocs/repro-2512.11949-neural-chameleons-traces). Personal data (usernames, host names, home paths, network addresses, credentials) is removed from logs and traces before publishing.
