# Offline CUDA graph measurement candidate

Use a fresh Linux x86_64 CPU build host with the previously reviewed CUDA 13 toolkit, SM75 support and a clean recursive checkout of the pinned engine. No GPU is needed to compile. Keep the output directory outside the checkout. Run from this kit.

    python3 -B test_profile.py
    bash build-linux.sh /path/to/clean/engine /tmp/aniwan-profile-new

This is a dedicated non-rendering build. Never substitute it into the signed production runtime. The first GraphExecution must have exactly 42 segmented CUDA groups. Earlier graphs, unsupported shape, missing data or any unexpected exit invalidate the trace. A live host/device watchdog and exclusive allocation are still required because initialization can load model data before graph measurement. Use a separately approved generic test input. Preserve stderr and the real child status from the external guard. Parse offline with

    python3 -B inspect_profile.py profile.stderr 78

Supply the observed child status instead of the example value. Code 78 means the probe completed, never successful inference. No valid result exists without all 42 ordered records and the terminal marker. The parser expects 40 self-attention and accompanying cross-attention placements. Unrecognized layouts must be investigated. Profile each expert separately.

The isolated hook uses the upstream shadow scheduler before whole-graph selection. It measures a forced segmented candidate, not proof the production planner will select that plan. Scratch is included in workspace. Unbound cut inputs may affect the shadow allocation. Logical parameter last use is not physical reclamation. The probe does not release or credit those bytes, allocate the production workspace or run numerical kernels. Physical prefetch overlap, retained pools, effective eviction, launch overhead, real adapter identity and external host and device guards still need separate verification. Never convert this into an admission receipt. Bootstrapping, guard integration and a real CUDA build remain untested. No image or prompt is in this kit.
