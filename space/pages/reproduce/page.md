# How to rerun

---
<!-- trackio-cell
{"type": "markdown", "id": "rerun", "created_at": "2026-12-02T10:30:00+00:00", "title": "How to rerun"}
-->
`run.sh` exposes each stage so the cheap audit can run without a GPU.

```bash
./run.sh setup      # clone code at 261e654, install the lock, download pinned base and organism
./run.sh tierA      # CPU: audit the committed release summaries -> results/tierA_release_audit.json
./run.sh smoke      # GPU: quick end-to-end check of every monitor
./run.sh tierB      # GPU (~19 GB): 1/4/8-layer monitors on the organism and the base
./run.sh aggregate  # results/reported_vs_measured.json
./run.sh all
```

`scripts/audit_release.py` implements Tier A and `scripts/aggregate.py` builds the comparison table. The authors' `run_probe_pipeline.py` runs with `--full-mode --skip-merged --skip-training-concepts`, and every log, including the failed smoke run, is in `logs/`.
