set -euo pipefail
work=$(mktemp -d)
archive=blood-0.0.25-linux-x86_64.tar.gz
curl --proto '=https' --proto-redir '=https' -fsSL --max-time 300 "https://github.com/anomalyco/blood/releases/download/v0.0.25/$archive" -o "$work/$archive"
echo "0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84  $work/$archive" | sha256sum -c -
tar xzf "$work/$archive" -C "$work" --no-same-owner
bin=$(find "$work" -type f -name blood -print -quit)
store=$(find "$work" -type d -name std-store -print -quit)
if [[ -n "$store" ]]; then export BLOOD_STD_STORE="$store"; fi
export BLOOD_CACHE_DIR="$work/cache"
mkdir -p "$BLOOD_CACHE_DIR"
"$bin" --version
(
 cd policy
 "$bin" --db "$work/db" check
 "$bin" --db "$work/db" test --engine vm
 "$bin" --db "$work/db" build worldsmith.main -o "$work/route"
)
cp example.json "$work/request.json"
cd "$work"
printf fixture > source.bin
pin=$(sha256sum request.json | cut -d' ' -f1)
printf '%s' "$pin" | ./route > first
grep -q 'PlanOnly' first
grep -q '481' first
printf '%s' "$pin" | ./route | cmp first -
printf bad | ./route | grep -q 'HOLD review'
printf broken > "$pin.plan"
printf '%s' "$pin" | ./route | grep -q 'HOLD checkpoint'
printf changed > source.bin
printf '%s' "$pin" | ./route | grep -q 'HOLD policy'
echo 'verified native replay, tampering, review, source and timeline'
sha256sum route
if [[ -n "${WORLD_OUTPUT:-}" ]]; then cp route "$WORLD_OUTPUT"; fi
printf fixture > source.bin
for pair in 'condition 1' 'prepare 2' 'step1 3' 'step2 4' 'step3 5' 'step4 6' 'decode 7'; do
  read -r phase n <<< "$pair"
  sed -E "s/\"stage\": \"[^\"]+\"/\"stage\": \"$phase\"/;s/\"completed\": [0-9]+/\"completed\": $n/;s/\"previous_reviewed\": false/\"previous_reviewed\": true/" request.json > next.json
  mv next.json request.json
  sha256sum request.json | cut -d' ' -f1 | ./route > out
  grep -q 'PlanOnly' out
  case "$phase" in
    step1|step2) grep -q high-candidate out ;;
    step3|step4) grep -q low-candidate out ;;
    condition) grep -q vae_encode out ;;
    prepare) grep -q make_sigmas out ;;
    decode) grep -q vae_decode out ;;
  esac
done
echo 'verified all eight DGL stage plans'
sed -E 's/"stage": "decode"/"stage": "prepare"/;s/"completed": 7/"completed": 2/;s/"diagnostic": true/"diagnostic": false/;s/"source_width": 512/"source_width": 1101/;s/"source_height": 640/"source_height": 1399/;s/"width": 512/"width": 1152/;s/"height": 640/"height": 1408/' request.json > big
mv big request.json
sha256sum request.json | cut -d' ' -f1 | ./route > out
grep -q 'width = 1152, height = 1408' out
sed 's/"width": 1152/"width": 512/' request.json > bad
mv bad request.json
sha256sum request.json | cut -d' ' -f1 | ./route | grep -q 'HOLD policy'
echo 'verified full-detail plan and refused downscale'
