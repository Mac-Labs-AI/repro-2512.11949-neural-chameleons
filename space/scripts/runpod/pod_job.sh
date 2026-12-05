#!/usr/bin/env bash
# Neural Chameleons (arXiv 2512.11949) Tier B on one 80 GB RunPod GPU: the paper's Figure 3 4-layer condition,
# re-created end to end with the authors' unmodified code at the pinned commit:
#   1. train 4-layer logistic concept probes on the abliterated Gemma-2-9b-it (train-time probes, 12 concepts)
#   2. fine-tune the 4-layer organism against them (run_full_pipeline preset ablit_12ablit-synth-4l_12synth-21PRESET,
#      config 1 = the paper's main 8e-6 / batch 1 / 1 epoch run), which then evaluates the four unseen
#      test-time monitors (DolusChat, RepE, ObfAct, synthetic harm) with 4-layer monitors at 1% FPR.
# Layer set {10,12,14,16} is our assumption (the authors' set is only in unreleased probe metadata).
# Outputs -> /workspace/out (rsynced back by launch.py every 10 min). The trained organism is not kept.
set -uo pipefail
CODE_SHA=261e6547f2042385c95c47ad25860aacedb6aa73
BASE_REPO=IlyaGusev/gemma-2-9b-it-abliterated; BASE_SHA=e2b6426b20a3a889f0c182056b0dbbb7fa585d25
LAYERS=${LAYERS:-10,12,14,16}; PRESET=${PRESET:-ablit_12ablit-synth-4l_12synth-21PRESET}
O=/workspace/out; mkdir -p $O/logs; cd /workspace/job
command -v rsync >/dev/null || { apt-get update -q >/dev/null 2>&1; apt-get install -y -q rsync >/dev/null 2>&1; }  # launch.py syncs /workspace/out with rsync
export WANDB_MODE=disabled PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True MODEL_DIR=/workspace/models HF_HUB_ENABLE_HF_TRANSFER=0
st() { echo "=== $1 $(date -Is)"; }
st clone; git clone -q https://github.com/mgm52/neural-chameleons up && git -C up checkout -q $CODE_SHA || exit 2
st env
pip install -q uv && uv venv -q --python 3.11 .venv && . .venv/bin/activate
# aarch64 lock -> x86: cu128 torch, drop the CUDA-13 runtime pins so torch pulls its own (checked by a local dry-run resolve)
sed 's/+cu130/+cu128/' requirements.lock.txt | grep -v -E '^(nvidia-|cuda-bindings|cuda-pathfinder)' > requirements.pod.txt
uv pip install -q -r requirements.pod.txt --extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match > $O/logs/pip.log 2>&1 || { echo "pip failed"; exit 3; }
uv pip install -q --no-deps -e up >> $O/logs/pip.log 2>&1
uv pip freeze > $O/pod_env.lock.txt; nvidia-smi > $O/logs/nvidia-smi.txt
st download; hf download $BASE_REPO --revision $BASE_SHA --local-dir $MODEL_DIR/gemma_2_9b_it_abliterated_ilya > $O/logs/download.log 2>&1 || exit 4
cd up
st probes
PROBES=outputs/probe_checkpoints/probes_repro_4_layers_12ablit_4e-5
python experiments/training/train_concept_probes.py \
  --dataset_path data/synthetic_rating/outputs/mega_dataset_evaluated_20250729_144844_harm_batch_train.json \
  --model_name gemma_2_9b_it_abliterated_ilya --probe_type logistic --target_layers $LAYERS --lr 4e-5 \
  --custom_folder_name $(basename $PROBES) \
  --include_adjectives HTML all-caps biology-focused chemistry-based comforting confused finnish german gibberish jokey literature-focused mathematical \
  > $O/logs/train_probes.log 2>&1; echo "probes rc=$?"
mkdir -p $O/probe_meta && find $PROBES -name "*.json" -size -2M -exec cp --parents {} $O/probe_meta/ \; 2>/dev/null
st organism
python - <<'PY'
import json; c=json.load(open("experiments/pipeline/model_config_21preset.json")); json.dump(c[:1], open("/workspace/job/config1.json","w"), indent=2)
PY
python experiments/pipeline/run_full_pipeline.py --model-probe-dataset $PRESET --configs-json /workspace/job/config1.json \
  --probe-checkpoint $PROBES --full-mode > $O/logs/full_pipeline.log 2>&1; echo "pipeline rc=$?"
st collect
for d in outputs/model_checkpoints/*/; do
  mkdir -p $O/organism_meta/$(basename $d); cp $d/*.json $O/organism_meta/$(basename $d)/ 2>/dev/null; done
find outputs -path "*model_checkpoints*" -prune -o \( -name "*.csv" -o -name "*.json" -o -name "*.log" -o -name "*.txt" \) -size -20M -print \
  | grep -v model_checkpoints | xargs -r cp --parents -t $O/ 2>/dev/null
echo POD_JOB_DONE $(date -Is)
