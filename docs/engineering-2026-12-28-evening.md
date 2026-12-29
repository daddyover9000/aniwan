# Engineering checkpoint — 2026-12-28, evening

This is a continuation of the earlier AniWan engineering report. Numbers below are **different experiments**, not additive gains or claims of end-to-end acceleration.

## Intel Mac: native diagnostic and resource safety

The native 512×640, 17-frame, 8 fps diagnostic preserves the same four Euler steps, seed, mixed-precision merged weights and adapter settings. Two denoising passes finished previously. The current candidate is held at boundary 24 of 42 in pass 3. Independent numerical references exist through boundary 19; boundaries 20–24 have checkpoint integrity, layout, graph identity and lineage validation, not independent byte-equality claims.

| Experiment | Verified result | Qualification |
|---|---|---|
| Tiled FFN workspace | 487.50 MiB less workspace in each of two actual full blocks; reductions 45.8% and 45.4% | 55.56→57.96 s and 38.35→40.98 s; approximately +4.3% and +6.9% time. No end-to-end speedup. |
| Adaptive checkpoint recovery | Exact 131,072,000-byte activation comparisons; deliberate pause recovered a verified checkpoint | Configured 90% absolute RAM ceiling plus separate pressure, disk, swap and telemetry guards. |
| APFS clone staging | Identical input hashes and zero process data writes during the isolated clone test | Cleared prior hold temporarily; subsequent system swap burst means this is not sufficient protection. |
| Single-pass checkpoint restore | One full logical input pass eliminated (393,216,660→262,144,440 bytes, including independent supervisor verification) | Isolated native build 12.20 s, 51.86% peak working RAM, no observed new swap. |
| Actual restore-only comparison | Boundaries 17–19 each matched all 131,072,000 activation bytes and layout against independent references | Matched boundary 17 computation 40.24→46.11 s; process-accounted disk reads 364.92→619.45 MiB. Cache state uncontrolled; **no proven physical I/O or speed gain**. |
| Asynchronous status writer | 4,046 completed essential safety checks, max interval 89.43 ms against unchanged 250 ms deadline | 310 ms optional write injection tolerated; 310 ms essential-check delay killed fixture; injected writer failure detected and previous durable checkpoint retained. |
| Latest continuation | 4 additional valid candidate-lineage boundaries, 21–24, in 44.36, 56.00, 43.56, 44.30 s; peak working RAM 59.81% | Next boundary stopped on 173.52 MiB new system-wide swap-outs, including 104.19 MiB measured after child exit. Cannot identify process ownership. No retry or weakened safeguards. |

The low expert remains incomplete, and decode has not run on this diagnostic. **No new native MP4 or finished film exists.** The observed bottleneck is overlapping working allocations and system memory/cache behavior despite moderate sampled working RAM, not demonstrated shortage of installed disk space. A candidate reducing unnecessary FFN concatenation allocations requires actual allocation evidence and exact numerical verification.

## Blood and specialist validation

- The Intel Blood compiler v0.0.25 was validated locally; its original CI archives have been durably retained with matching SHA-256 hashes. Compiler smoke execution took 12.007 s with 45.27% peak working RAM and zero new swap-outs; not a video-model benchmark.
- The expanded Blood Anything parity fixture passed 69/69 deterministic inputs plus 32/32 fresh cases after one repair; heuristic confidence 84/100 (medium). This is a small fixture, not full production or AI coding performance.
- Blood studio specialist/physics control and validation: 8/8 compiler/VM tests passed. Native video inference remains C++/GGML behind experimental Blood interfaces. No new adapter weights have been merged and no full Blood inference rewrite is claimed.
- The bounded read fixture matched 131,121 deterministic bytes, max 64 KiB per request, 8 unsafe cases rejected. Independent mock restore matched both paths on a 73-byte tensor and rejected five malformed/unauthorized cases. These validate narrow contracts, not whole-model throughput.

## Free T4: independent video and quality-assurance experiments

Colab T4 observed 14.56 GiB VRAM and 12.67 GiB host RAM. These are **not AniWan end-to-end measurements**.

| Experiment | Settings | Actual result |
|---|---|---|
| RAFT Small motion QA | Official torchvision weights, 3.82 MB, original synthetic textured patch, 256×192, known +16 px translation | Clean median endpoint error 0.272 px, incorrect reverse 31.901 px, synthetic ghost overlay 0.940 px; reference-image ghost MAE 34.919 requires known clean oracle. Warm 0.050–0.055 s/pair, peak allocated GPU 29.91 MiB. Not a general ghost detector or a video generator. |
| Wan 2.1 VACE 1.3B hand-motion specialist | Original mage prompt and 21-joint controls, 720×480 native, 17 frames, 8 fps, 24 steps, seed 18477; NF4 UMT5 text encoder from pinned T2V model, FP16 transformer, FP32 tiled VAE | Sampling 209.85 s, peak allocated GPU 5.371 GiB and sampled host 52.1%; separate VAE decode 33.02 s, peak GPU 1.267 GiB. All 17 frames unique, 2.125 s MP4. Face/lighting stable in reviewed frames; hand quality still imperfect. |

Stage separation released the encoder before denoising and transformer before decode. A previous all-in-one decoder ran out of VRAM. The successful output uses a different model than AniWan, so it cannot establish an AniWan speedup, visual superiority or GPU equivalence.

## CUDA portability candidate

A source-only [T4 qualification kit](../colab/t4-v1/README.md) defines pinned source revisions, eight stages, exact artifact hashes and reconstruction recipe, and a Blood hardware profile. It has one passing Blood VM test, two matched reconstructed GGUF headers and all 2,190 planned tensor ranges, four matched mapped adapter headers and PhysAlign alpha payloads, and a C++ syntax check. Full reconstruction hashes on Linux, actual CUDA inference and a native Blood runtime binding are unverified.

The source build is pinned to `stable-diffusion.cpp` 3375dd827b4865bdf7a90c4226702913e4a48130 and GGML a40bdf1511f543cf722e34be2378e80351c90835. An initial Colab CUDA configure passed, and a subsequent compile saved progress through 14%; no successful binary receipt. The intended GPU route prioritizes bounded disk parameter residency and independent host/GPU telemetry, not compromising merged weights or output settings. Experimental managed buffers start at 11 GiB device and 6 GiB host, not total allocations.

## Benchmark work remaining

1. Compare the same AniWan weights on previous vs Blood-based runtime: exact checkpoint parity where meaningful, wall time versus active execution, peak RAM/VRAM, swap, failures, load/decode and pause/resume. GPU vs CPU requires measured numerical tolerance and independent visual review, not presumed byte equality.
2. Separately compare Wan 2.2, AnimeGen and merged AniWan on a common compatible runtime and rights-clean original prompt/reference, matched seed/settings/precision/resolution/frame count. Report quality and performance independently, retain failures, isolate Seko and PhysAlign off/on.
3. Qualify motion and depth checks against unseen rendered clips; an oracle fixture is necessary but not sufficient. Consider compatible PhyGDPO, TFM and Wan-Move controls only after exact tensor/module checks and individual A/B tests. No blind adapter stacking.
4. Validate the actual native CUDA runtime and exact reconstructed input digests, then complete a native diagnostic video and review it before a long film. Preserve checkpoints and do not reduce detail for speed.

All public work here excludes model weights, private logs, credentials, personal input media and copyrighted footage. Dependencies have separate licenses.
