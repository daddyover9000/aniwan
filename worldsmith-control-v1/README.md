# Worldsmith Studio • production control v1
One prompt. Infinite worlds.

A source adapter for planning AniWan shots. No trainable weights, LoRA, video or new inference engine. The standalone preview controller remains unchanged. This version has a separate Blood 0.0.25 executable and a Python review, prompt and receipt interface.

## Build and verify
Use a trusted Blood 0.0.25 installation and Python 3.10+ in this folder. Keep compiler output outside the source package.

    (cd policy && blood check && blood test --engine vm && blood build worldsmith.main -o ../route)
    CONTROL_BIN="$PWD/route" python3 -B -m unittest -v test_control

Pin the reviewed binary SHA-256 independently. Load example.json as a starting template. It intentionally lacks approval and source evidence. Use a private working folder. Never publish user media, job-specific prompts, logs or receipts.

## Interface
Call control.prepare(shot, source, previous, review, review_pin, binary, binary_sha). Source is the exact authorized input bytes. Store its SHA-256 in shot.source. Keep provenance evidence outside the public repo. Set source_kind to original, licensed or user-upload only when accurate. A trusted upstream reviewer must independently validate rights and set source_authorized. Use the exact quality object in the example. A prompt describes one action. Screen sides stay fixed.

| Intent | Zero-based contact indices | Effect |
|---|---|---|
| Neutral, Noncontact, Locomotion, PowerUp | 0, 0 | No impact cue |
| LeftContact, RightContact | 2–14, 0 | Named side initiates |
| ExchangeLeft, ExchangeRight | 2–11, then at least three frames later through 14 | Named side initiates, opposite side returns |
| ReactionLeft, ReactionRight | 0, 0 | Named recipient reacts only to the opposite prior initiator |

Number shots from 1. The first previous value is null. Later shots require an accepted record with number, accepted, end (exact next input file digest) and last_from (Left, Right or None). Independently verify its relationship to prior output. The review object has approved true, scope cue-only, policy equal to the binary digest, shot and previous equal to SHA-256 of their respective control.raw JSON encodings. Retrieve the digest of the full review from an independent trusted review store. Never self-approve. Hashes bind decisions to bytes and cannot establish authority or copyright by themselves.

The result is a prompt, decision and provenance pins. Pass the prompt exactly once to a separately qualified integration. Do not append the legacy glove cue. Never infer permission to launch from cue approval. Retain all runtime resource, image, mask, per-stage approval, adapter coverage and output gates. Hardware and model settings must be independently enforced at the actual engine boundary. The preview weights remain pinned at f06670c34bb54a6978c23dd4a05504bd5448be6c.

## Recovery and timeline
Use control.save(private_directory, result) on a local filesystem supporting hard links. Retain the returned digest independently. control.restore(directory, digest, review_pin, binary_sha) checks the stored cue against both pins. This checkpoint contains a private prompt. It cannot replace a model checkpoint or authorize a render. Reject missing, stale or corrupt data. Use fresh attempts for changes and re-review dependent joins.

control.timeline accepts lists of 17 SHA-256 values per shot from actual decoded 512×640 RGB buffers at 8 fps. Verify geometry before hashing. Each start must equal the preceding end. Include that endpoint once and reject other repeated hashes. Thirty native spans give 481 unique samples over 60 seconds. Intentional still holds need separate editorial review. This strict test cannot detect near-duplicates or poor motion.

This policy schedules cues. It cannot establish collisions, full-body rig validity, emotional continuity or finished output quality. No live production or GPU qualification is claimed.
