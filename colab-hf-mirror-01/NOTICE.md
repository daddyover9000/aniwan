# AniWan preview model notices

Keep this document, the release manifest and the licenses directory with redistributed copies. All nine recorded model cards identify Apache-2.0. The canonical Apache text and the license and NOTICE files present in the reviewed model snapshots accompany this kit. The Wan 2.2 and Lightning cards declare Apache-2.0 but their cited LICENSE.txt targets were unavailable. No replacement upstream notice is attributed to either. See source-evidence.json for exact reviewed card revisions. A card snapshot does not prove the original training revision or confer rights to any third-party character or output.

## Modified files

* high-candidate.gguf and low-candidate.gguf are modified by the AniWan project. For each expert ten matrices were blended from QuantStack's Wan 2.2 I2V and NullpoLab's AIdeaLab AnimeGen I2V conversions, 75% and 25% respectively. The selected matrices were encoded as F16 or Q8_0. GGUF metadata and storage layout changed. The other Wan tensor payloads were retained.
* high_noise_model.safetensors and low_noise_model.safetensors are modified LightX2V Seko rank-64 adapters. Key namespaces changed and tensor payloads were retained.
* high-physalign-native.safetensors and low-physalign-native.safetensors are modified yrlyrl PhysAlign adapters. The native key mapping and explicit rank-32 alpha entries were added. Original low-rank matrices were retained.
* wan_2.1_vae.safetensors and umt5-xxl-encoder-Q4_K_M.gguf are unchanged companion files. Credit the Wan team, Comfy-Org, Google UMT5, city96 and Off Grid. The unedited companion NOTICE also mentions a Qwen file which is not included.

The upstream model cards ask users to comply with applicable law, respect rights and privacy and avoid harmful or malicious content. No upstream endorsement is claimed. The model license statements apply to the identified models. This package grants no additional rights in third-party software, training data or generated material. The engine is separately sourced and its own terms apply. No upstream engine binary or CUDA library is included.

## Reviewed sources

* [Wan-AI/Wan2.2-I2V-A14B](https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B/tree/206a9ee1b7bfaaf8f7e4d81335650533490646a3) at 206a9ee1b7bfaaf8f7e4d81335650533490646a3
* [Wan-AI/Wan2.1-I2V-14B-480P](https://huggingface.co/Wan-AI/Wan2.1-I2V-14B-480P/tree/6b73f84e66371cdfe870c72acd6826e1d61cf279) at 6b73f84e66371cdfe870c72acd6826e1d61cf279
* [aidealab/AnimeGen-I2V](https://huggingface.co/aidealab/AnimeGen-I2V/tree/6278659f803518d72dd312a1f522e3b34b1afd72) at 6278659f803518d72dd312a1f522e3b34b1afd72
* [google/umt5-xxl](https://huggingface.co/google/umt5-xxl/tree/66cb9e7e85526fe440a945569e42c72fb6cbc0ad) at 66cb9e7e85526fe440a945569e42c72fb6cbc0ad
* [QuantStack/Wan2.2-I2V-A14B-GGUF](https://huggingface.co/QuantStack/Wan2.2-I2V-A14B-GGUF/tree/6c6717459277b9cd1f72579d78a0fd62a79e57dc) at 6c6717459277b9cd1f72579d78a0fd62a79e57dc
* [lightx2v/Wan2.2-Lightning](https://huggingface.co/lightx2v/Wan2.2-Lightning/tree/4190d6064e18cf971b9c18bcf21712fc77231099) at 4190d6064e18cf971b9c18bcf21712fc77231099
* [NullpoLab/AnimeGen-I2V-GGUF](https://huggingface.co/NullpoLab/AnimeGen-I2V-GGUF/tree/fa6e65aa71021f96cba36eda1979114b7495e562) at fa6e65aa71021f96cba36eda1979114b7495e562
* [yrlyrl/wan2.2-i2v-a14b-physalign-lora](https://huggingface.co/yrlyrl/wan2.2-i2v-a14b-physalign-lora/tree/6b4b8ed49c5120184c848447cf6149f3bc6cd4b7) at 6b4b8ed49c5120184c848447cf6149f3bc6cd4b7
* [off-grid-ai/Video-Companions-GGUF](https://huggingface.co/off-grid-ai/Video-Companions-GGUF/tree/18b5ae5e93799acd6cd20819f898ff60f4b822d1) at 18b5ae5e93799acd6cd20819f898ff60f4b822d1
