# AniWan — local video model fusion research

Experimental merging of [Wan 2.2 I2V A14B](https://github.com/Wan-Video/Wan2.2) and [AIdeaLab AnimeGen I2V](https://huggingface.co/aidealab/AnimeGen-I2V). Our target is high-quality, locally generated animation with a portable, hardware-aware workflow. This repository contains original experiments and research notes. The separately published [premerged preview release](https://github.com/daddyover9000/aniwan/releases/tag/aniwan-v0.1.0-preview.1) provides the eight checked model files and their license notices; no copyrighted footage is included.

## Verified Tesla T4 engineering update — 2026-12-29

The exact published AniWan model package (25.82 GB, eight files) was installed and checksum-verified on a free Tesla T4. A **synthetic-input diagnostic** completed text encoding, noise preparation, all four Euler steps using the merged high and low experts and their matched Seko/PhysAlign adapters, then the native tiled VAE decoder. Every denoising step applied 1,200/1,200 tensors for each adapter. The four steps took 241.58 seconds, decode took 28.26 seconds, and total measured native stage time was 277.72 seconds (4m 38s, excludes installation and real image conditioning). The output contained 17 distinct RGB frames at 512×640, 8 fps. Minimum free VRAM during sampling was 3,302 MiB. All 33 indexed evidence files and frame order were independently verified.

The input image-conditioning tensor was zero: this proves a numerical/media path on T4, **not a character-conditioned scene, contact physics, professional animation quality, or a completed fight**. The Intel Mac render remains a separate qualification.

- [Detailed regression report](docs/2026-12-29-t4/REGRESSION.md)
- [Preview source correction patch](docs/2026-12-29-t4/preview1-mask.patch) for intentional negative-infinity text-mask padding; six regression groups passed. Apply to a clean copy of the published preview kit, not a live or existing job. The model weights and original release remain unchanged.

## Verified baseline
Both parent experts had matching tensor names and shapes (1,095 tensors per expert). First controlled candidate selected 10 attention/feed-forward matrices per expert, blending 75% Wan and 25% AnimeGen. The remaining tensors stayed unchanged. Mixed precision was deliberately chosen: small measured 4-bit merge trials erased much of the intended difference, while 8-/16-bit better retained it. Two resulting expert files were 9,113,514,592 bytes each. This is a selective blend, not a complete retrained or all-capable model.

Matched beam test: the merged model preserved character identity and produced a clearer, earlier beam, with approximately 4% more sampling time; motion and illumination remained below production quality. Native 512×640 diagnostic work has two completed denoising passes and a candidate checkpoint at boundary 24 of 42 in pass 3 (independent numerical references through 19). It is held by the swap guard; no finished native diagnostic video or fight. See the [evening engineering checkpoint](docs/engineering-2026-12-28-evening.md) and the experimental [T4 qualification kit](colab/t4-v1/README.md).

## Model compression and learning
[TinyLoop](https://arxiv.org/abs/2612.10823) and [its source](https://github.com/GVCLab/TinyLoop) inspire an experimental architecture search. Both high/low experts contain 40 blocks (20 groups of two); retained blocks, continuation counts, compute penalty, and frozen teacher recovery must be learned. The review-only gate rejects untrained or inefficient looping, missing or unsafe evidence, or quality regression; 21 synthetic rejection tests passed. No trained TinyLoop AniWan weights or real speedup yet.

Other research: [Looped-DiT](https://github.com/OpenSenseNova/Looped-DiT); [DyLoMo-DiT](https://github.com/OneBoxCream/DyLoMo-DiT); [PhysAlign](https://huggingface.co/yrlyrl/wan2.2-i2v-a14b-physalign-lora); [Stable Video Infinity](https://github.com/vita-epfl/Stable-Video-Infinity); [GGK](https://github.com/gguf-org/ggk); [LoRA Power-Merger](https://github.com/larsupb/LoRA-Merger-ComfyUI). Availability and upstream licenses vary. Avoid blind stacking; compare one change at a time, preserve exact quality and native resolution, and benchmark actual render time and errors.

Production threshold: correct identities/faces/hands, coherent camera/lighting, physical contact, believable movement and temporal continuity. Standalone rendering is a supported goal; no dependency on the full Alley Desk production workflow when not needed. See [Intel Mac support](https://github.com/daddyover9000/intel-mac-local-ai) for resource profiling.


## Engineering update — 2026-12-28

The target is production-quality animation on ordinary local hardware, without trading away resolution, sampling, precision, identity, or motion for speed. All measurements below come from the 8 GiB Intel Mac. They are separate experiments, **not additive gains** or a measured full-video speedup. The original model weights, checkpoints, and previous runtime are preserved.

### Changes and measured outcomes

| Area | What changed or was learned | Evidence / status |
|---|---|---|
| Native resolution | Keep full-size 512×640 generation instead of reducing the source to 128×160; overlapping tiles for the VAE encoder reduce the large allocation. | Native diagnostic input and two denoising passes completed; no completed native clip yet. |
| Mapped weights | Audited actual pointer ownership, aliases, staging, readers, prefetch and adapter lifetimes. The read-only mappings remain reachable through multiple owners; a lower nominal cache alone cannot safely release them. | Darwin cache-advice pilot did **not** help; no production retirement claimed. |
| Bounded loading | Compared full-file mapping with independent read-only windows and reusable short-lived copy slots. | In a matched 4 MiB synthetic fixture, 74.8% lower sampled RSS than full-map copying, 5.7% warm-time cost. Retaining every output eliminated much of the benefit. |
| Real expert weight reading | Tested one actual 14,745,600-byte quantized attention tensor using 1, 2 and 4 bounded slots. | All hashes identical; instrumented warm logical throughput 97.48, 127.81 and 139.27 MiB/s. Not cold disk bandwidth or a whole-render gain. |
| Quantized projection and LoRA | Tested actual 5120×5120 Q4_K projection with rank-64 and rank-32 adapters; verified leases and reassembly. | 128 untraced and 64 traced outputs matched. Four-slot pread: 4.683 ms median vs 6.987 ms remapped direct (persistent direct 2.631 ms); sampled RSS 8.598 vs 18.906 MiB. Warm workload only; no automatic promotion. |
| Real graph tracing | Instrumented buffer/reference lifetime and guarded actual denoising. Found bound mapping groups and incomplete last-use evidence, not simply a lack of disk swap. | One replay stopped at 16/40 transformer blocks after swap growth. System-wide counters cannot attribute every swap byte to AniWan. |
| Checkpointing and recovery | Isolated authenticated activation cuts, atomic commits, streaming SHA-256 verification, tensor layout checks, and exact graph/binary provenance. | Recovered the actual third-pass boundary 19/42 (125 MiB activation), even though the supervisor missed its final commit. Existing checkpoint remains untouched. A noncached archive prototype passed corruption/truncation/overwrite rejection, but its speed benefit is unmeasured. |
| Workspace lifetime | Released synchronized temporary compute workspaces before checkpoint export while preserving the independent activation; added phase telemetry and an optional uncached export. | Real prelude reproduced all 131,072,000 activation bytes exactly; 251.77 MiB physically reclaimed before export, zero new swap. New binary identity differs; full block equivalence and checkpoint migration are not yet qualified. Uncached export itself has no proven incremental benefit. |
| Feed-forward working set | Split the independent token dimension into smaller tiles, preserving the matrix reduction, original quantization and adapters. | Synthetic quarter-tile graph allocation fell 75%; actual block-zero Q8_0/Q5_K weights + both LoRAs used 16.03 MiB untiled vs 10.52 MiB at 64 tokens and 8.56 MiB at 32 tokens (**46.6% less allocated workspace**), with all 2,621,440 bytes identical. Four-token tiles produced a real numerical mismatch and were rejected. |
| Full transformer integration | Staged an isolated native source overlay with both dependent translation units compiled consistently, existing weights and unchanged render settings. | Build admission held before compilation. No whole-transformer parity claim or production deployment. |

### Current bottleneck and plan

The principal demonstrated blocker is the **native transformer's working-set peak and swap bursts on an 8 GiB host**, not just the nominal size of the model. The exact full graph includes attention, feed-forward, conditioning and residual buffers, and still requires qualification. A previous native segment increased system working memory by 18.34 percentage points; the latest observed baseline of 76.32% would put a comparable run near 94.66%. The guarded build was held at 75.63%; the experimental full transformer admission remains 63%, with an 81% stop and separate swap, pressure and disk protections. Other processes contribute to system memory. No hardware, firmware or operating-system changes are required or performed by these experiments.

1. Qualify the isolated full transformer build when safe memory headroom allows.
2. Compare complete actual activations and output hashes using separately verified binary/graph identities; never reuse a checkpoint by replacing its provenance.
3. Measure peak allocation and swap on a real native segment. Retain only quality-preserving improvements; do not extrapolate isolated gains to the whole render.
4. Resume authenticated native checkpoints, finish the diagnostic clip, and inspect it before claiming a full film result. Optimize one measured bottleneck at a time; reuse safe freed capacity for productive throughput instead of lowering quality.
5. Continue adapter, physics, camera/identity, temporal consistency and long-shot tests using new unseen cases.

**Current status:** no new completed native diagnostic MP4, no finished fight, no verified end-to-end speedup from the transformer tiling. The earlier standalone generation and merge comparisons remain separate baselines.

### Blood programming and regression tooling

The native Intel Blood 0.0.25 compiler and a separate studio controller have passed local tests. The controller matched the existing JS resource decision on 16/16 fixed cases; fresh-process median 3.52 ms vs 71.30 ms, peak child RSS 0.68 vs 31.10 MiB. These are controller startup and decision measurements, not rendering or code-writing gains.

Pinned and verified source for seven permissively licensed research tools: [Blood Anything](https://github.com/agnogad/blood-anything), [Marrow](https://github.com/codepawl/marrow), [bbox3d](https://github.com/Joseluk/bbox3d), [llama.blood](https://github.com/Heman10x-NGU/llama.blood), [Qwen4 Blood Spark](https://github.com/jayleaton/qwen4-blood-spark), [BloodVH](https://github.com/lassenordahl/bloodvh), and [Bloodshot](https://github.com/anomalyco/bloodshot). Blood Anything 0.5.0 native Intel executable correctly recorded four deterministic cases twice and rejected an intentionally inconsistent reference. Compiled parity, deliberate boundary-error detection, standalone CPU numerical/physics tests and comparison of actual AI repair cycles are next, held by memory admission. No trained Blood specialist or fully rewritten Blood video inference engine is claimed. No third-party weight redistribution or unreviewed installer is included.

See [Blood Intel Mac compiler](https://github.com/daddyover9000/blood-intel-mac), [Intel Mac local AI experiments](https://github.com/daddyover9000/intel-mac-local-ai), and [Alley Desk Studio](https://github.com/daddyover9000/alley-desk-studio) for related open research. Public progress is recorded as verified results, failures, limitations and reproducible methods; private paths, secrets, private user data, model weights and third-party protected assets are excluded.
