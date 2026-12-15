#!/bin/bash
# Round 2: lead without shouts + Yukon A/B/C articulation variants.
cd ~/.cache/npcf-vocals/SoulX-Singer
M=~/git/npcf-v-soulx/music/reference-material/cuts
render() {
  PYTHONPATH=. .venv/bin/python -m cli.inference --device cpu --control score --pitch_shift 0 \
    --model_path pretrained_models/SoulX-Singer/model.pt \
    --config soulxsinger/config/soulxsinger.yaml \
    --prompt_wav_path "$M/ref04-anno/vocal.wav" \
    --prompt_metadata_path "$M/ref04-anno/metadata.json" \
    --target_metadata_path "$1" \
    --phoneset_path soulxsinger/utils/phoneme/phone_set.json \
    --save_dir "$2" || echo "FAIL $2"
}
echo "=== lead noShout+hang"
render /tmp/npfc-eval/lead-noShout-hang.json ~/git/npcf-v-soulx/music/build/soulx/mel_out/lead-dio-v10
for v in A B C; do
  echo "=== yukon $v"
  render "/tmp/npfc-eval/yk-$v.json" "/tmp/npfc-eval/yk-$v-out"
done
echo R2_DONE