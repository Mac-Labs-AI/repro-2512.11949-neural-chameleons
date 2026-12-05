# Setup and environment

---
<!-- trackio-cell
{"type": "markdown", "id": "setup", "created_at": "2026-12-02T10:30:00+00:00", "title": "Setup and environment"}
-->
Tier A runs on a CPU in minutes. Tier B uses one NVIDIA GB10 (aarch64, unified memory) with torch 2.10.0+cu130, transformers 4.57.6 and bitsandbytes 0.50.2; Gemma-2-9b in bf16 needs about 19 GB. Weights and Biases logging is disabled and no API keys are used.

| Component | Pin |
|---|---|
| Author code | `mgm52/neural-chameleons` at `261e654` |
| Base model | `IlyaGusev/gemma-2-9b-it-abliterated` at `e2b6426b` |
| Organism (1-layer) | `serteal/neural-chameleon-gemma_2_9b-layer_12` at `c4aeb575` |
| Monitor data | DolusChat, gemma2-jailbreaks, and the committed synthetic-harm and RepE files |
| Layer sets | 1 = {12}; 4 = {10, 12, 14, 16}; 8 = {6, 8, …, 20} (our assumption) |
| Environment | `env/requirements.lock.txt` (`setup.py` pins nothing) and `env/PLATFORM.md` |

The organism's model card is an empty template, so we cannot certify that it is the exact checkpoint behind Figures 2 and 3. Setup completed on December 1 and the model downloads are verified in `logs/`.
