# AniWan — local video model fusion research

Experimental merging of [Wan 2.2 I2V A14B](https://github.com/Wan-Video/Wan2.2) and [AIdeaLab AnimeGen I2V](https://huggingface.co/aidealab/AnimeGen-I2V). Our target is high-quality, locally generated animation with a portable, hardware-aware workflow. This repository contains original experiments and research notes, not redistributed weights or copyrighted footage.

## Verified baseline
Both parent experts had matching tensor names and shapes (1,095 tensors per expert). First controlled candidate selected 10 attention/feed-forward matrices per expert, blending 75% Wan and 25% AnimeGen. The remaining tensors stayed unchanged. Mixed precision was deliberately chosen: small measured 4-bit merge trials erased much of the intended difference, while 8-/16-bit better retained it. Two resulting expert files were 9,113,514,592 bytes each. This is a selective blend, not a complete retrained or all-capable model.

Matched beam test: the merged model preserved character identity and produced a clearer, earlier beam, with approximately 4% more sampling time; motion and illumination remained below production quality. Native 512×640 render work remains held after two completed denoising passes and a swap guard at the third; no full native-quality fight has been completed.

## Model compression and learning
[TinyLoop](https://arxiv.org/abs/2612.10823) and [its source](https://github.com/GVCLab/TinyLoop) inspire an experimental architecture search. Both high/low experts contain 40 blocks (20 groups of two); retained blocks, continuation counts, compute penalty, and frozen teacher recovery must be learned. The review-only gate rejects untrained or inefficient looping, missing or unsafe evidence, or quality regression; 21 synthetic rejection tests passed. No trained TinyLoop AniWan weights or real speedup yet.

Other research: [Looped-DiT](https://github.com/OpenSenseNova/Looped-DiT); [DyLoMo-DiT](https://github.com/OneBoxCream/DyLoMo-DiT); [PhysAlign](https://huggingface.co/yrlyrl/wan2.2-i2v-a14b-physalign-lora); [Stable Video Infinity](https://github.com/vita-epfl/Stable-Video-Infinity); [GGK](https://github.com/gguf-org/ggk); [LoRA Power-Merger](https://github.com/larsupb/LoRA-Merger-ComfyUI). Availability and upstream licenses vary. Avoid blind stacking; compare one change at a time, preserve exact quality and native resolution, and benchmark actual render time and errors.

Production threshold: correct identities/faces/hands, coherent camera/lighting, physical contact, believable movement and temporal continuity. Standalone rendering is a supported goal; no dependency on the full Alley Desk production workflow when not needed. See [Intel Mac support](https://github.com/daddyover9000/intel-mac-local-ai) for resource profiling.
