#!/usr/bin/env bash
set -euo pipefail
test "$(uname -m)" = x86_64
test "$(df -PB1 . | awk 'NR==2 {print $4}')" -gt 10737418240
sd=3375dd827b4865bdf7a90c4226702913e4a48130
gg=a40bdf1511f543cf722e34be2378e80351c90835
git init -q engine
git -C engine remote add origin https://github.com/leejet/stable-diffusion.cpp.git
git -C engine fetch --depth=1 origin "$sd"
git -C engine checkout --detach FETCH_HEAD
test "$(git -C engine rev-parse HEAD)" = "$sd"
test "$(git -C engine rev-parse HEAD:ggml)" = "$gg"
git -C engine submodule update --init --depth=1 -- ggml
test "$(git -C engine/ggml rev-parse HEAD)" = "$gg"
# Only the explicitly designated diagnostic commit uses this path.
if [[ "${GITHUB_EVENT_NAME:-}" == workflow_dispatch && "${GITHUB_WORKFLOW:-}" == 'AniWan SM75 compile only' && "$(git log -1 --format=%s)" == 'Measure SM75 profiler build 01 without retaining artifacts' ]]; then
  kit="$GITHUB_WORKSPACE/tools/graph-profile-01"
  python3 -B "$kit/test_profile.py"
  echo "e558f2acf83b553515326aa681f7fb188344c0a592da06fd2074c88b45565759  $kit/profile.patch" | sha256sum -c -
  git -C engine apply "$kit/profile.patch"
  export PROFILE_CHECK_01=1
fi
export CUDA_HOME="$PWD/cuda"
python3 ci/toolkit.py "$CUDA_HOME"
export PATH="$CUDA_HOME/bin:$PATH" CUDACXX="$CUDA_HOME/bin/nvcc"
export LD_LIBRARY_PATH="$CUDA_HOME/lib64"
nvcc --version | grep 'V13.0.48'
nvcc --list-gpu-code | grep -w sm_75
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=75-real \
 -DCUDAToolkit_ROOT="$CUDA_HOME" -DCMAKE_CUDA_COMPILER="$CUDACXX" \
 -DSD_CUDA=ON -DSD_CUDA_CUTLASS_PATH:PATH= -DSD_BUILD_EXAMPLES=ON -DSD_OPENSSL=OFF \
 -DSD_WEBP=OFF -DSD_WEBM=OFF -DSD_SERVER_BUILD_FRONTEND=OFF -DGGML_NATIVE=OFF \
 -DSD_BUILD_SHARED_LIBS=OFF -DSD_BUILD_SHARED_GGML_LIB=OFF -DGGML_CUDA_NCCL=OFF -DBUILD_SHARED_LIBS=OFF -DGGML_STATIC=OFF -DCMAKE_SKIP_RPATH=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
python3 ci/inspect_flags.py build/compile_commands.json
cmake --build build --target sd-cli --parallel 2
if [[ "${PROFILE_CHECK_01:-}" == 1 ]]; then
  cuobjdump --list-elf build/bin/sd-cli > device.txt
  grep -q sm_75 device.txt
  strings build/bin/sd-cli > binary.strings
  grep -q 'AW DONE 42' binary.strings
  sha256sum build/bin/sd-cli
  exit 0
fi
mkdir -p bundle/bin bundle/lib bundle/licenses
cp build/bin/sd-cli bundle/bin/
c++ -O2 -std=c++17 -ffp-contract=off -Iengine/ggml/include rows.cpp build/ggml/src/libggml-base.a -fopenmp -pthread -ldl -lm -o bundle/bin/rows
cp engine/LICENSE bundle/licenses/sd-LICENSE
cp engine/ggml/LICENSE bundle/licenses/ggml-LICENSE
cp -r cuda/notices bundle/licenses/cuda
cp ci/cuda.json bundle/
cp ci/smoke.sh bundle/
cp ci/NOTICE.md bundle/
find engine/thirdparty -type f \( -iname '*license*' -o -iname 'copying*' -o -iname 'notice*' \) -exec cp --parents '{}' bundle/licenses/ \;
for h in httplib.h json.hpp miniz.h stb_image.h stb_image_resize.h stb_image_write.h zip.c zip.h; do
 cp "engine/thirdparty/$h" bundle/licenses/
done
for lib in libcudart.so.13 libcublas.so.13 libcublasLt.so.13; do
 cp -L "$CUDA_HOME/lib64/$lib" "bundle/lib/$lib"
done
cuobjdump --list-elf bundle/bin/sd-cli > bundle/device-code.txt
grep -q sm_75 bundle/device-code.txt
for f in bundle/bin/* bundle/lib/*; do
 readelf -d "$f" | grep NEEDED >> bundle/needed.txt
 LD_LIBRARY_PATH="$PWD/bundle/lib" ldd "$f" >> bundle/links.txt
done
if grep 'not found' bundle/links.txt | grep -vE '^\s*libcuda\.so\.1 => not found'; then exit 1; fi
! grep -q '/stubs/' bundle/links.txt
{
 printf 'workflow=%s\nsd=%s\nggml=%s\n' "$GITHUB_SHA" "$sd" "$gg"
 nvcc --version; cmake --version; c++ --version
 grep -E '^(CMAKE_CUDA_ARCHITECTURES|SD_CUDA|GGML_CUDA|GGML_NATIVE|GGML_STATIC|BUILD_SHARED_LIBS|CMAKE_BUILD_TYPE)' build/CMakeCache.txt
 sha256sum ci/* rows.cpp build/compile_commands.json
} > bundle/provenance.txt
(cd bundle && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
tar -czf aniwan-sm75.tar.gz bundle
sha256sum aniwan-sm75.tar.gz | tee aniwan-sm75.tar.gz.sha256
df -h .
