# AniWan T4 qualification kit v1

Source only. The standalone route and Alley Desk should call the same one-stage entry point. Use one GPU job at a time, with separate work directories and receipts for different experiments. The Mac is on hold. There is no cross-device activation import. The production controller and CUDA integration are unqualified.

## Private staging

Use a fresh Linux T4 session and work on its local disk. The reference envelope was 14.56 GiB device, 12.67 GiB host and 112 GiB disk. Confirm actual capacity on each connection. Keep models, prompt, picture, logs, latents and output private. Only use material with rights to process on the selected host. Nothing here fetches model files or stores tokens. If off-device transfer is undesirable, use approved public sources privately on the worker and verify every digest. Check redistribution and usage terms separately.

The simplest route is the eight exact basenames in manifest.json under artifacts, totaling 25,817,073,302 bytes. The two experts and four mapped adapters account for 21,908,112,672 bytes. The remaining two companion files can be obtained at the recorded revisions. All SHA-256 values are inherited from existing receipts or source pins. Only small headers were rechecked locally. PhysAlign was acquired from main with pinned file hashes. Its historical commit is unknown. The repository path alone is insufficient. No whole-file hash is missing for the six derived files, two companions or eight parents.

## Build and run

From this package directory on a clean, private Linux worker with a CUDA toolkit supporting sm_75, CMake, Git, C++17, Python 3, NumPy, Pillow and nvidia-smi:

    bash build.sh
    python3 -B test_port.py
    python3 -B studio.py /content/models /content/run

The shell script fetches only pinned engine source and GGML, disables optional CUTLASS, WebP, WebM, OpenSSL and server frontend, and requests only sd-cli with one build worker. Check build-t4/help.txt and CMakeCache.txt for the correct backend, options and architecture. This build was not executed in this kit on the Mac. A disconnected Colab compilation is not a build success. Do not reuse a stale build directory or an unexpected runtime. Check available RAM and disk before compiling. No automatic package installs.

Provide an original 512×640 RGB PNG named first-frame.png and a single-line prompt.txt in the run directory. The script executes one pending stage and returns for review. Inspect the native log for actual CUDA placement, correct stage, no CPU fallback, no precision substitution and full adapter counts before invoking again. Do not publish a private notebook's output cells. A STOP file requests cancellation. The diagnostic produces frames.npy and smoke.avi. Validate the stream before any MP4 distribution. No automatic publication or final quality approval.

The eight stages are encode, condition, prepare, two high expert steps, two low expert steps and tiled Wan 2.1 VAE decode. Exact source settings include 128×96 **prompt embedding metadata** and 512×640 native image conditioning and output, 17 frames at 8 fps, CUDA RNG seed 42, four Euler steps, simple schedule, flow shift 3, Seko 1.0 and PhysAlign 0.5 in forward mode with require_match. Check 1200/1200 tensors per adapter. Tiling is 160×160 with 0.5 overlap and temporal tiling at decode. No interpolation, changed dimensions or lower precision. The inherited encoder metadata is a separate future ablation.

The Blood profile and Python host checks are independently tested policies. No Blood runtime binding is claimed. Explicit disk placement is set in both DGL and CLI. Managed GPU and host limits of 11 and 6 GiB exclude some workspace and driver costs. The Python sampler separately checks actual GPU free bytes, host availability, cgroup-v2 headroom and disk. Its thresholds are experimental. A poll cannot guarantee survival of a sudden OOM. Use a dedicated runtime. A CLI failure or missing coverage report is a hold. A stage commit records the hashes of input identities, previous receipt, script and outputs. Confirm all private run files are persisted to authorized storage before disconnect. On reconnect restore the exact binary, original absolute directory layout, manifest and receipts. Incomplete stages require inspection and a fresh directory with only verified prior stages. Never overwrite an interrupted run.

## Optional exact reconstruction

Use the input repository, revision, path and digest in manifest.json. Place Wan and AnimeGen parents under their original basenames. Store each original Seko as source-high_noise_model.safetensors or source-low_noise_model.safetensors and each original PhysAlign as high-original.safetensors or low-original.safetensors. Use a local filesystem supporting hard links. Stage one expert at a time. The row helper links against the pinned GGML base, without CUDA execution.

    c++ -std=c++17 -O2 -ffp-contract=off -Iupstream/ggml/include rows.cpp build-t4/ggml/src/libggml-base.a -pthread -ldl -lm -o rows
    for side in high low; do
      for kind in expert seko phys; do
        python3 -B rebuild.py /content/models "$side" "$kind" || exit 1
      done
    done

Confirm the actual archive location in the successful build. The helper was syntax-checked only. GGML dequantization and requantization can vary with compiler and CPU. A digest mismatch quarantines the partial file. Use the privately retained exact file in that case. The code creates a second hard link on success. These names refer to one inode. Do not edit either file.

The blend is rowwise float32 75% Wan I2V Q4_K_S plus 25% AnimeGen I2V Q4_K_M, only self_attn.q.weight to F16 and ffn.0.weight to Q8_0 in blocks 0, 10, 20, 30 and 39. Other Wan tensors are byte-copied, with 32-byte alignment. Seko only receives the diffusion_model prefix. PhysAlign renames paired PEFT attention/FFN keys and appends 400 I64 alpha scalars of 32. Engine, model and adapter licenses remain separate.

## Qualification and benchmark

Use the same original reference and prompt, hashes, sampler, stages, seed, geometry, precision and adapter weights. Record the actual toolchain, GPU, CLI hash, session limits, cold or warm state, stage seconds, host and GPU peaks, disk read deltas, checkpoint writes, failures and completion. The recorded minimum array is SM, free VRAM MiB, available host MiB, free disk MiB, total disk MiB and total VRAM MiB. Sampled counters give lower bounds on peaks. Supplement with device profiler and I/O accounting for benchmarks.

First compare two identical GPU runs on one held input. Compare CPU and GPU at matched NPY boundaries with dtype, shape, finiteness, maximum absolute error, normalized L2 and cosine. Derive per-stage tolerances from separately reviewed repeated controls and freeze them before testing held-out shots. Until then all output remains review-only. Do not equate CPU byte equality with GPU quality or waive large drift. Review every frame and playback for identity, hands, character count, anatomy, contacts, recoil, lighting and ghosting. Run motion QA separately after GPU release. Compare the original Wan, original AnimeGen, merge alone and single-adapter variants only on matched eligible settings. Never treat an incompatible architecture as a failed quality score.

The Mac-only CommonCrypto hashing, Darwin F_NOCACHE, clonefile, proc_pid_rusage, vm_stat guard and synchronous host buffer ownership assumptions are excluded. CUDA events, pinned host staging, asynchronous copies and device aliases must drain before release. The stock CLI route uses whole stage restarts. No custom CPU retirement, FFN tiling or graph-cut checkpoint patch is ported.
