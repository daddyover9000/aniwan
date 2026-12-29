# AniWan preview.1 • public mirror

Use [CPU-first.ipynb](CPU-first.ipynb) with the reviewed kit directory at /content/colab-hf-mirror-01. Keep a private notebook copy. The public model destination is [Quincy518/aniwan-preview-1](https://huggingface.co/Quincy518/aniwan-preview-1). Verified [complete revision](https://huggingface.co/Quincy518/aniwan-preview-1/tree/f06670c34bb54a6978c23dd4a05504bd5448be6c) from [the public mirror run](https://github.com/daddyover9000/aniwan/actions/runs/52625121878). No reader login, inference service or paid GPU is required for staging.

## Reader instructions

Run the planner and offline tests first. Use the pinned 40-character commit below. Never substitute main, a tag or an intermediate commit. Use an isolated Python 3.10+ environment with huggingface_hub==1.19.0 for retrieval. The downloader specifies token=False for metadata and files and verifies each local file against the GitHub manifest.

    python3 -B stage.py plan
    python3 -B -m unittest -q test_mirror test_stage test_public
    python3 -B retrieve.py Quincy518/aniwan-preview-1 f06670c34bb54a6978c23dd4a05504bd5448be6c ./models --through condition
    python3 -B retrieve.py Quincy518/aniwan-preview-1 f06670c34bb54a6978c23dd4a05504bd5448be6c ./models --through step3
    python3 -B stage.py verify --models ./models

Repeated commands verify existing bytes. Partial HF transfer recovery depends on the SDK. For HTTP fallback use HF_HUB_DISABLE_XET=1 in a new process. For the original 17-part GitHub source use python3 -B stage.py download --models ./models. Keep only one writer. Stop on corruption, preserve evidence and use a fresh cache. No speedup has been measured.

Cumulative storage is 3,908,960,630 bytes through condition, 13,022,475,222 through prepare, 23,976,531,558 through step1 and 25,817,073,302 through step3. Allow 24.04 GiB plus SDK scratch, runtime and checkpoints with 20% disk free. Use a dedicated private POSIX model directory supporting locks and permissions. Drive is optional for small private checkpoints only.

## Keep GPU use for actual generation

[Colab VMs expire](https://research.google.com/colaboratory/faq.html). Saving a notebook preserves cells. Assume CPU to GPU changes lose /content. Avoid downloading into disposable CPU storage. Do all planning, reviews and private backup checks before manually requesting a free T4. A fresh VM without shared storage needs another transfer. If zero GPU transfer time is required, stay disconnected until verified shared storage is available. Re-run verification on the destination. No automatic GPU allocation or render is included.

## Private recovery

Use an existing private durable root on user-controlled storage or separately authorized Drive. Verify persistence and available space before work. Never commit job files to GitHub or the model repo. Each stopped, committed preview.1 phase gets a unique shot/version directory. The notebook saves a ZIP locally, copies to a temporary name, synchronizes and verifies SHA-256, then renames and writes COMMITTED last. Atomic rename depends on filesystem support. A mounted service may delay remote durability. Verify from a separate session before relying on it. Preserve the SHA independently. Ignore unfinished versions.

After disconnect reload the kit and use the restore cell with a fresh local path. The 512 MiB payload limit covers only stage arrays, AVI, rendered scripts, receipts and logs. These may reveal private prompts and paths. Inputs, approvals and reviews remain separate private records. Revalidate all of them, runtime identity, absolute paths, tensor layouts, adapter coverage, hardware and shot gates in the original launcher. A transport check never authorizes execution. Stop on mismatches.

## Maintainer instructions • manual only

Keep the sibling .github/workflows/aniwan-mirror.yml in the repository workflow directory and this folder in the root of daddyover9000/aniwan. Confirm the destination is public, ungated and dedicated, initially containing .gitattributes and the reviewed Apache-only card at 55fe9771f2f96b38fb41054011cf5f4cb74f6af0. Existing differing content is refused. The workflow cannot create a repository or change visibility.

Before dispatch, a maintainer must confirm [Trusted Publisher](https://huggingface.co/docs/hub/trusted-publishers) on this model alone with repository daddyover9000/aniwan, branch main and workflow aniwan-mirror.yml together. Protect changes to main. The workflow fixes the destination to Quincy518/aniwan-preview-1 and rejects private GitHub repositories. Manual dispatch only on main. Permissions are contents read and id-token write. Remove trust after use. No broad token. If OIDC fails, hold publication. An independently approved operator could use a [fine-grained single-model write token](https://huggingface.co/docs/hub/security-tokens) outside this workflow. No fallback credential is requested or handled here.

The standard public Ubuntu runner stages one joined file in fresh scratch at a time. It needs 9,113,514,592 bytes plus the greater of 2 GiB or 20% of actual disk free for the largest expert. SDK overhead is unmeasured. The runner pins all 22 Python packages by version and wheel SHA-256 for Linux x64 Python 3.12. Only the allowlisted card, license evidence, notices, manifests and eight checked model files are mirrored. Intermediate commits are public and incomplete. After COMPLETE verify all eight remote sizes and SHA-256 anonymously, record the final commit in the release guide, and retain the original GitHub fallback. No private shot material belongs in either repository.
