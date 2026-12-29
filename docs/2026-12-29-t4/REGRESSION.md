# AniWan preview 1 — Wan mask correction and T4 regression

Review candidate for the source launcher. No changes to weights, adapter scales, precision, kernels or model files.

## Correction

The pinned [UMT5 conditioner](https://github.com/leejet/stable-diffusion.cpp/blob/3375dd827b4865bdf7a90c4226702913e4a48130/src/conditioning/conditioner.hpp#L1407-L1411) encodes valid positions as positive zero and padding as negative infinity. The [Wan encoder](https://github.com/leejet/stable-diffusion.cpp/blob/3375dd827b4865bdf7a90c4226702913e4a48130/src/dgl/models/text_encoder.cpp#L68-L71) zeroes padded embedding rows. The previous finite-only check rejected correct output.

The single-chunk encode/vector exception requires 512 contiguous little-endian float32 entries and a nonempty zero prefix followed only by negative infinities. Every active cross-attention row must be finite and nonzero as a row. Padded rows must be zero. A fully occupied sequence may have no padding. This checks paired row consistency without independently tokenizing the prompt. Unusual zero-weight active rows are held for inspection. Prompt lengths vary. The observed 27 is not a default. All other numeric outputs retain the finite-only rule. Values are never rewritten.

Fresh encode receipts include valid_prefix. Resume checks the tensor hashes, mask and prefix again. Source identity changes with this patch. Preserve earlier jobs and receipts and start a separate qualification directory. Do not convert or approve an earlier receipt manually.

## Measured neutral diagnostic on one Tesla T4

| Operation | Elapsed | Minimum free VRAM | Minimum available host RAM |
|---|---:|---:|---:|
| Neutral text encode | 6.13 s, operator timed | 10,968 MiB | 10,530 MiB |
| Schedule and seeded noise | 1.74 s | 14,806 MiB | 11,475 MiB |
| Euler 1 · high noise | 60.58 s | 3,302 MiB | 11,020 MiB |
| Euler 2 · high noise | 55.09 s | 3,302 MiB | 11,073 MiB |
| Euler 3 · low noise | 66.22 s | 3,302 MiB | 11,084 MiB |
| Euler 4 · low noise | 59.69 s | 3,302 MiB | 11,107 MiB |
| Tiled Wan 2.1 VAE decode and AVI write | 28.26 s | 13,416 MiB | 11,232 MiB |

The four Euler receipts total **241.58 seconds** using unrounded times. Preparation, denoising and decode sum to **271.59 seconds**. Including the operator-timed 6.13-second neutral encode gives approximately **277.72 seconds (4 min 38 s)**. These are sums of separate stage timings, including native process overhead. They exclude installation, downloads, external checks, waits, real image conditioning and visual review. They are neither GPU kernel timings nor a film-production estimate. Sampled GPU utilization reached 100% during encoding, each Euler step and decode.

The mask contained 27 active positions and 485 padded positions. The embedding was finite float32 with shape (1, 512, 4096). Preparation used a 512 × 640, 17-frame latent configuration, seed 42, four-step simple schedule and shift 3. The high expert ran steps 1–2 and the low expert ran steps 3–4. Every step applied its matching Seko at 1.0 and PhysAlign at 0.5 in forward mode. Each log reported 1,200/1,200 tensors for each adapter. All four distinct latent outputs were nonzero, finite float32 arrays of shape (1, 16, 5, 80, 64).

## Decode and evidence limits

The Wan 2.1 decoder used 35 spatial tiles per window at 160 × 160 pixels and two temporal chunks per tile. The log reported a 591.18 MB CUDA compute buffer. This is one buffer, not total VRAM consumption.

The raw RGB tensor was C-contiguous uint8 with shape (17, 640, 512, 3). All 17 frame hashes were distinct. Across 16,711,680 channel values the range was 80–185, mean 132.0771 and population standard deviation 11.2699. The Motion JPEG AVI contained 17 frames at 512 × 640 and 8 fps (2.125 seconds). An independent macOS CoreGraphics decode compared every channel value with the corresponding raw frame. Mean absolute error was 1.8683 levels and maximum error was 16 on the 0–255 scale. Sampling every 499th channel value, each decoded frame was closest to its same-index raw frame among all 17 candidates. Lossy JPEG decoding can vary by implementation.

The archived denoising copies of both encoder tensors matched the original encoder files by SHA-256. The scripts reference the expected previous latent and consecutive sigma intervals. The receipts do not capture all input hashes at the moment of execution. The image-conditioning tensor was entirely zero. This verifies a neutral numerical and media-output path only. Character identity, physical contact, motion quality and the integrated launcher review/resume workflow remain untested.

## Regression procedure

From a clean copy of the preview kit with the correction applied, run `python3 -B test_mask.py`. Six test groups cover the reference NPY digest, valid boundaries, malformed mask bits, inconsistent padding, invalid embeddings and incorrect layout. The native GPU output pair also passed the corrected mask routine. Preparation, all four Euler scripts and the decoder script matched the shipped templates after path substitution. All 33 indexed files across three archives passed SHA-256 and ZIP CRC checks. The decode archive also contains a statistics file outside its internal checksum index. Its values were recomputed from the raw tensor. Each archive records a CLI digest but does not contain the executable or the eight model files.

| SHA-256 identifier | Value |
|---|---|
| Native CLI recorded by all seven diagnostics | `ce58af99714011b889ae26a1dde2c18c8347b838bc179d50fb2cfdb4b7470e42` |
| Neutral vector NPY | `5175a71ac75f0860d363c706288df9698826913c2ed461e508666d32783094c8` |
| Neutral step-one NPY | `b8ad57a2eeb6aa63f82d090f7cf0e080a0500613a7cb0153be31cc07fc6a0c98` |
| Neutral step-two NPY | `e243a98c24530ace3a1d7adcd4fc5a75571405686288b685ef30069d427dfbd9` |
| Neutral step-three NPY | `048de7647f01fe570bccb052d596242118511bbee8d07d0d45f7d1414ea0d182` |
| Neutral step-four NPY | `02b1a1a3522d903403e95e742457ae5c4151f6677624a649b16d0bc31498a424` |
| Neutral RGB tensor NPY | `733c94a2faad691b1e4bc0714dd66ee45cf1bcd93ddd91400fdee27f1326eaa7` |
| Neutral MJPEG AVI | `1631dc248ed035726e2a065afcc4e0f222e0ebde9bab6056f9402ba0c9dbe227` |

These identify the observed run. No cross-hardware byte equivalence is assumed.
