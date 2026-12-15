#!/bin/bash
# v5: 40ms portamento lead + kid-register chant stack (three voices per shout).
cd ~/.cache/npcf-vocals/SoulX-Singer
M=~/git/npcf-v-soulx/music/reference-material/cuts
T=/tmp/mel-targets
O=~/git/npcf-v-soulx/music/build/soulx/mel_out
mkdir -p "$O"
render() { # id target outdir
  PYTHONPATH=. .venv/bin/python -m cli.inference --device cpu --control melody --pitch_shift 0 \
    --model_path pretrained_models/SoulX-Singer/model.pt \
    --config soulxsinger/config/soulxsinger.yaml \
    --prompt_wav_path "$M/$1-anno/vocal.wav" \
    --prompt_metadata_path "$M/$1-anno/metadata.json" \
    --target_metadata_path "$2" \
    --phoneset_path soulxsinger/utils/phoneme/phone_set.json \
    --save_dir "$3" || echo "FAIL $1 $2"
}
echo "=== lead ref04 full (40ms gliss)"
render ref04 "$T/target-melody-full.json" "$O/lead-dio-v5"
for s in vocal_19850_22233 vocal_39850_42233; do
  for id in ref01 ref03 ref05; do
    echo "=== chant $id $s"
    render "$id" "$T/chant-$s.json" "$O/chantv5-$s-$id"
  done
done
echo V5_ALL_DONE