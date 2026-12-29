# AniWan SM75 compile-only handoff, v2

This CI extension lives under `colab/t4-v1` alongside the original source files; the GitHub workflow lives at `.github/workflows/aniwan-sm75.yml` at repository root. Manual default-branch dispatch only. No pushes, releases, GPU runs, accounts, credentials or model downloads are triggered by this source package. The workflow uses read-only checkout and the standard public ubuntu-24.04 runner. Review the distribution notices before dispatch. There is no successful CUDA build receipt yet.

## Build design

* [GitHub's public runner specification](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) lists 4 CPUs, 16 GB RAM and 14 GB SSD for x64 Ubuntu. [Standard public runner compute](https://docs.github.com/en/billing/concepts/product-billing/github-actions) is free. Larger runners are excluded. Check account artifact policy separately. The workflow's `retain_bundle` input defaults to false. Enable it only after confirming adequate included artifact storage; otherwise it compiles without uploading a charged artifact. The [hosted job maximum](https://docs.github.com/en/actions/reference/limits) is six hours. This job sets 330 minutes and one-day artifact retention. It checks actual free space (10 GiB initially, 5 GiB before each toolkit component) and fails on shortage.
* ci/cuda.json pins nine Linux x86-64 component archives by size and SHA-256 from the [NVIDIA CUDA 13.0.0 release manifest](https://developer.download.nvidia.com/compute/cuda/redist/redistrib_13.0.0.json). Compressed total 884,660,072 bytes. Extract one at a time into the runner workspace, discarding only the verified installer archive. No OS package changes or driver installation. [NVIDIA lists Ubuntu 24.04](https://docs.nvidia.com/cuda/archive/13.0.0/cuda-installation-guide-linux/index.html) and [driver compatibility](https://docs.nvidia.com/cuda/archive/13.0.0/cuda-toolkit-release-notes/index.html) for CUDA 13. The observed 580.82.07 exceeds 580.65.06. The worker must still verify its actual GPU, toolkit, dynamic linker and driver.
* Pinned [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp/tree/3375dd827b4865bdf7a90c4226702913e4a48130) and its [GGML gitlink](https://github.com/leejet/ggml/tree/a40bdf1511f543cf722e34be2378e80351c90835). Only sd-cli and the small standalone reconstruction helper are requested. No browser frontend, OpenSSL, WebP or WebM. SD_CUDA_CUTLASS_PATH is explicitly empty. Use 75-real to emit Turing machine code only. This removes other targets and PTX fallback. Do not run this artifact on another GPU family. No altered quant kernels, CUBLAS/MMQ forcing, precision changes or reduced frame settings. Two build workers, portable host flags, no compiler cache. The earlier interactive compile reaching 14% is not a success or ETA.
* The locked toolkit is checked for the driver link stub, headers and libdevice before configuration. The package includes the CLI, rows helper, CUDA runtime, cuBLAS and cuBLASLt 13, notices, actual build flags, source revisions, device-code listing and checksums. The driver is provided by the host. Neither driver nor stub is copied. Unexpected unresolved libraries fail packaging. The [CUDA license](https://docs.nvidia.com/cuda/archive/13.0.0/eula/index.html) applies to bundled runtime components. Retain all notices. Review distribution conditions before making binaries public.
* Before publication run ruby ci/validate.rb, bash -n ci/build.sh, bash -n ci/smoke.sh, python3 -B test_ci.py and python3 -B test_port.py. These are offline checks. They cannot validate actual archive layout, CUDA compilation, runtime placement or numerical behavior.

## Artifact retrieval and Colab smoke

1. On the successful reviewed default-branch run, record its full 40-character workflow commit and the printed tarball SHA-256 independently. Download the aniwan-sm75-COMMIT artifact from the GitHub Actions run page while signed in. Extract the outer GitHub ZIP. Transfer the tarball privately to the worker. An alternative on an already authenticated workstation is gh run download RUN_ID --repo OWNER/REPO --name aniwan-sm75-COMMIT --dir downloaded. Never put a GitHub token in a notebook. Do not accept the enclosed checksum as independent authentication.
2. In a fresh Ubuntu 24.04 T4 environment, use the same reviewed source checkout and a fresh destination. The verifier uses the Python standard library. The Linux smoke script additionally requires GNU sha256sum. In a shell in the package root, use the following commands.

        python3 -B verify_bundle.py /content/aniwan-sm75.tar.gz "$TRUSTED_SHA256" "$REVIEWED_COMMIT" /content/checked
        bash /content/checked/bundle/smoke.sh
        export LD_LIBRARY_PATH="/content/checked/bundle/lib:${LD_LIBRARY_PATH:-}"
        ln -s /content/checked/bundle/bin/rows rows
        mkdir -p build-t4/bin
        ln -s /content/checked/bundle/bin/sd-cli build-t4/bin/sd-cli
        sha256sum build-t4/bin/sd-cli > build-t4/cli.sha256

   Use the same shell for subsequent commands. Repeat the environment export in new notebook shells. Inspect runtime-links.txt and devices.txt for actual CUDA libraries and CUDA0. The smoke checks GPU discovery and linkage only.

## Stage high first

Use fresh private local storage. Run the following only on the approved Linux worker.

    mkdir -p /content/aniwan-models
    python3 -B stage_high.py /content/aniwan-models
    python3 -B stage_high.py /content/aniwan-models --execute

The default invocation is a disk preflight. Execution fetches two pinned public parents serially from Hugging Face over HTTPS, without a Hub cache or tokens. Three attempts maximum per file, resumable .part file, 20-second connect and 1800-second transfer bounds per attempt. Valid existing files are reused. Mismatches stay quarantined. Rebuild streams each tensor directly to one output, then checks the whole-file digest before a hard link publishes it. Parent digests are rechecked by reconstruction. A failed reconstruction leaves its partial for inspection. Never reuse an unverified partial as a model.

The parent pair and high output require 27,523,235,552 bytes (25.63 GiB). The staging guard additionally preserves 20% of the volume or 5 GiB, whichever is larger, plus 2 GiB. With 112.6 GB total and 28.8 GB already cached, theoretical free after staging is 56.28 GB before other files. Measure actual free space. Never evict VACE automatically. For an already verified private high expert, place it at high-candidate.gguf and the script verifies it without fetching parents.

Rebuilding the first expert is not a complete inference. Use manifest.json for the remaining private assets. Follow v1 naming for reconstruction (original Seko source-high_noise_model.safetensors and source-low_noise_model.safetensors, PhysAlign high-original.safetensors and low-original.safetensors). PhysAlign source file hashes are known but its historical commit was not recorded. Use the verified mapped artifacts if possible. Verify companions separately. Prepare loads the low expert for the original schedule even before the first high step. Do not substitute high for low. Use a verified prepare checkpoint from this same GPU lineage or stage low before prepare. Mac cut files cannot be imported.

With all assets ready, provide a private original RGB 512x640 first-frame.png and prompt.txt in a dedicated job directory. Run python3 -B studio.py /content/aniwan-models /content/job once per stage. Check placement, full adapter coverage, shape, finite values and output receipts before advancing. The CLI budgets are managed-buffer limits only. Qualification requires native CUDA execution, matched latent comparisons with independently agreed tolerances and visual review. Existing CPU-only ownership patches are excluded. No authorizations for publication or production output are implied.
