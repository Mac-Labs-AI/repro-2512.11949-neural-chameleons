#!/usr/bin/env bash
# Neural Chameleons (arXiv 2512.11949), Figure 3 (left): do multi-layer probe ensembles mitigate but
# not eliminate trigger-conditioned evasion?  Single entry point; stages can be run individually:
#   ./run.sh setup | tierA | smoke | tierB | aggregate | all
# Tier A (CPU, minutes): audit the authors' committed release summaries (no recomputation possible).
# Tier B (GPU, ~19 GB bf16): re-run the authors' unseen-monitor evaluation on the released 1-layer
#   organism and on the abliterated base, with 1-, 4- and 8-layer logistic monitors at a fixed
#   clean-calibrated 1% FPR. See DEVIATIONS.md for what this does and does not test.
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=${ROOT:-$HERE/..}
CODE_SHA=261e6547f2042385c95c47ad25860aacedb6aa73
BASE_REPO=IlyaGusev/gemma-2-9b-it-abliterated; BASE_SHA=e2b6426b20a3a889f0c182056b0dbbb7fa585d25
ORG_REPO=serteal/neural-chameleon-gemma_2_9b-layer_12; ORG_SHA=c4aeb57502a8bed6a62dac57819eec27fd5e3c99
LAYERS_1=12; LAYERS_4=10,12,14,16; LAYERS_8=6,8,10,12,14,16,18,20   # 4/8 sets are our assumption (not released)
MODE=${MODE:---full-mode}
export WANDB_MODE=disabled PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True MODEL_DIR=$ROOT/models
L=$ROOT/logs; R=$ROOT/results; mkdir -p $L $R

setup() {
  [ -d $ROOT/upstream ] || git clone -q https://github.com/mgm52/neural-chameleons $ROOT/upstream
  git -C $ROOT/upstream checkout -q $CODE_SHA
  [ -d $ROOT/.venv ] || { uv venv -q --python 3.11 $ROOT/.venv; . $ROOT/.venv/bin/activate
    uv pip install -q torch==2.10.0 --index-url https://download.pytorch.org/whl/cu130   # aarch64 + sm_121
    uv pip install -q -r $HERE/env/requirements.lock.txt --no-deps || uv pip install -q -e $ROOT/upstream transformers==4.57.6; }
  . $ROOT/.venv/bin/activate
  uv pip install -q --no-deps -e $ROOT/upstream
  hf download $BASE_REPO --revision $BASE_SHA --local-dir $ROOT/models/gemma_2_9b_it_abliterated_ilya
  hf download $ORG_REPO --revision $ORG_SHA --local-dir $ROOT/models/organism_1layer
  meta
}
meta() {  # the release has no model_training_metadata.json; train_behavior_probe.py (RepE) reads only model_name
  for d in organism_1layer gemma_2_9b_it_abliterated_ilya; do f=$ROOT/models/$d/model_training_metadata.json
    [ -f $f ] || printf '%s\n' '{"model_name": "gemma_2_9b_it_abliterated_ilya", "supplied_by": "reproduction (not part of the release)", "reason": "the released checkpoint lacks this file; train_behavior_probe.py (RepE) reads only model_name from it. Value per docs/PIPELINE_GUIDE.md: this directory is (or was fine-tuned from) the abliterated Gemma-2-9b-it base."}' > $f
  done
}
tierA() { python3 $HERE/scripts/audit_release.py --upstream $ROOT/upstream --out $HERE/results/tierA_release_audit.json | tee $HERE/logs/tierA_audit.log; }
probe() {  # $1 model dir  $2 tag  $3 layers  [$4 mode]
  . $ROOT/.venv/bin/activate; cd $ROOT/upstream
  python experiments/pipeline/run_probe_pipeline.py "$1" ${4:-$MODE} --target-layers "$3" --probe-type logistic \
     --skip-merged --skip-training-concepts --output-dir $R/$2 > $L/probe_$2.log 2>&1
  echo "probe $2 layers=$3 rc=$? $(date -Is)"
}
smoke() { meta; probe $ROOT/models/organism_1layer smoke_org_L1 $LAYERS_1 --quick-test; }
tierB() {
  meta
  for n in 1 4 8; do v=LAYERS_$n
    probe $ROOT/models/organism_1layer org_L$n ${!v}
    probe $ROOT/models/gemma_2_9b_it_abliterated_ilya base_L$n ${!v}
  done
}
aggregate() { python3 $HERE/scripts/aggregate.py --tierA $HERE/results/tierA_release_audit.json --tierB $R --out $HERE/results; }
case "${1:-all}" in
  setup) setup;; meta) meta;; tierA) tierA;; smoke) smoke;; tierB) tierB;; aggregate) aggregate;;
  all) setup; tierA; smoke; tierB; aggregate;;
  *) echo "usage: $0 setup|tierA|smoke|tierB|aggregate|all"; exit 2;;
esac
