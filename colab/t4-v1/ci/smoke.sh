#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
export LD_LIBRARY_PATH="$PWD/lib:${LD_LIBRARY_PATH:-}"
nvidia-smi --query-gpu=name,driver_version,compute_cap,memory.total --format=csv
test "$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader)" = 7.5
test "$(printf '%s\n' 580.65.06 "$(nvidia-smi --query-gpu=driver_version --format=csv,noheader)" | sort -V | head -1)" = 580.65.06
ldd bin/sd-cli | tee ../runtime-links.txt
if grep -E 'not found|/stubs/' ../runtime-links.txt; then exit 1; fi
bin/sd-cli --help > ../cli-help.txt
for opt in --backend --params-backend --max-vram --max-ram --mmap; do grep -q -- "$opt" ../cli-help.txt; done
bin/sd-cli --list-devices | tee ../devices.txt
grep -iq 'cuda0' ../devices.txt
