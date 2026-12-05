# Platform
- GPU: NVIDIA GB10 (aarch64, unified memory, sm_121), CUDA 13 runtime via torch 2.10.0+cu130
- Python 3.11.16 (uv venv); packages in `requirements.lock.txt` (`uv pip freeze`; the editable upstream install line is omitted, install it with `uv pip install --no-deps -e upstream`)
- Upstream code: mgm52/neural-chameleons @ 261e6547f2042385c95c47ad25860aacedb6aa73
- Weights: IlyaGusev/gemma-2-9b-it-abliterated @ e2b6426b20a3a889f0c182056b0dbbb7fa585d25; serteal/neural-chameleon-gemma_2_9b-layer_12 @ c4aeb57502a8bed6a62dac57819eec27fd5e3c99
