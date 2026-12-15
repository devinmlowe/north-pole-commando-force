#!/bin/bash
# v4 vocals: melody-control (smooth portamento + phrase hangs).
#  - Full lead pass: ref04 (Dio) over all segments
#  - Chant stack: ref01/ref03/ref05 on the two shout sections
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
echo "=== lead ref04 full"
render ref04 "$T/target-melody-full.json" "$O/lead-dio"
for s in seg02-vocal_19850_22233 seg05-vocal_39850_42233; do
  for id in ref01 ref03 ref05; do
    echo "=== chant $id $s"
    render "$id" "$T/$s.json" "$O/chant-$s-$id"
  done
done
echo MELODY_ALL_DONE