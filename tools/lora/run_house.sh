#!/bin/bash
# House LoRA, B9 in docs/song-generation-reference.md (user, 2026-11-06: "start with house only when the gpu is free").
# Steps, each skipped when its output exists, so a rerun continues where a crash stopped:
#   1. clips: tools/lora/make_house_set.py (CPU) -> out/lora/house/audio
#   2. labels: ACE-Step's own LM (1.7B) -> out/lora/house/house.json (tools/lora/label_dataset.py; it resumes from
#      labels.jsonl and exits 1 without house.json while any clip is unlabelled, which stops this script)
#   3. tensors: sidestep preprocess on sft -> out/lora/house/tensors
#   4. train: sidestep train on sft with the vram_8gb preset values (assets/presets/vram_8gb.json), changed for this
#      set: 100 epochs (Side-Step Training Guide: 50+ songs, 50 to 100 epochs; the preset's 1000 is for tiny sets),
#      save every 10, best-model tracking from epoch 30 (the preset's 200 would never start), 60 s random chunks
#      (CLI reference: recommended, saves VRAM). Side-Step picks the sft timestep schedule itself.
# The GPU must be free (no ACE-Step or separation run). Run from the repo root.
set -euo pipefail
cd /mnt/Storage/tonverk-ai
H=out/lora/house
ACE=vendor/ACE-Step-1.5
SS=vendor/Side-Step/.venv/bin/sidestep
CK=$PWD/$ACE/checkpoints

[ -f $H/audio/metadata.csv ] || python3 tools/lora/make_house_set.py
if [ ! -f $H/house.json ]; then
  (cd $ACE && .venv/bin/python /mnt/Storage/tonverk-ai/tools/lora/label_dataset.py \
     /mnt/Storage/tonverk-ai/$H/audio /mnt/Storage/tonverk-ai/$H/house.json --lm acestep-5Hz-lm-1.7B)
fi
if [ ! -d $H/tensors ] || [ -z "$(ls $H/tensors/*.pt 2>/dev/null)" ]; then
  $SS --plain --yes preprocess --checkpoint-dir "$CK" --model sft --audio-dir $H/audio \
      --dataset-json $H/house.json --output $H/tensors --max-duration 240
fi
$SS --plain --yes train --checkpoint-dir "$CK" --model sft --dataset-dir $H/tensors \
    --output-dir $H/train --run-name house-sft-r16 \
    --adapter lora --rank 16 --alpha 32 --dropout 0.1 --no-target-mlp \
    --lr 3e-4 --batch-size 1 --gradient-accumulation 8 --epochs 100 --warmup-steps 100 \
    --optimizer-type adamw8bit --scheduler-type cosine --cfg-ratio 0.15 \
    --save-every 10 --save-best-after 30 --gradient-checkpointing --offload-encoder --chunk-duration 60
