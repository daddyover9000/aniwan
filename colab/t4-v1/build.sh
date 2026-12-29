#!/usr/bin/env bash
set -euo pipefail
[[ $(uname -s) == Linux ]]
nvcc --list-gpu-code | grep -w sm_75
sd=3375dd827b4865bdf7a90c4226702913e4a48130
gg=a40bdf1511f543cf722e34be2378e80351c90835
if [[ ! -e upstream ]]; then
 git init -q upstream
 git -C upstream remote add origin https://github.com/leejet/stable-diffusion.cpp.git
 git -C upstream fetch --depth=1 origin "$sd"
 git -C upstream checkout -q --detach FETCH_HEAD
fi
[[ $(git -C upstream rev-parse HEAD) == "$sd" ]]
[[ -z $(git -C upstream status --porcelain --ignore-submodules=all) ]]
git -C upstream submodule update --init --depth=1 -- ggml
[[ $(git -C upstream/ggml rev-parse HEAD) == "$gg" ]]
[[ -z $(git -C upstream/ggml status --porcelain) ]]
cmake -S upstream -B build-t4 -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=75 -DSD_CUDA=ON -DSD_CUDA_CUTLASS_PATH:PATH= -DSD_BUILD_EXAMPLES=ON -DSD_SERVER_BUILD_FRONTEND=OFF -DSD_WEBP=OFF -DSD_WEBM=OFF -DSD_OPENSSL=OFF -DBUILD_SHARED_LIBS=OFF
cmake --build build-t4 --target sd-cli --parallel 1
test -x build-t4/bin/sd-cli
sha256sum build-t4/bin/sd-cli > build-t4/cli.sha256
build-t4/bin/sd-cli --help > build-t4/help.txt
