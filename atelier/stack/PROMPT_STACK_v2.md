# NEUF VIDEO STUDIO 2.1 — Infrastructure Setup (improved prompt)

> Improved version of the "NEUF VIDEO STUDIO 2.0" prompt. Changes are driven by the real failures met while making the Coca-Cola lemon ad (see section 3). Original intent, rules and phases are kept.

## 1. Mission
Prepare this Ubuntu 24.04 cloud machine (ephemeral; reclaimed when idle) as a reproducible, AI-assisted video production environment for NEUF. The stack must not only edit and encode. It must **repair, track, retime, upscale and quality-check AI-generated video** (Gemini/Veo, ElevenLabs, LTX), because that is where every past failure happened.

## 2. Verified facts (do not re-assume)
- Host: 4 Intel Xeon vCPUs @ 2.3 GHz, 15 GB RAM, **no GPU**, ~47 GB writable (the session allowance, not the 252 GB `df` shows). Software Vulkan (lavapipe) exists at `/opt/lavapipe`.
- **Blender is NOT on the host. It runs on Google Colab** (T4, ~15 GB VRAM, ~12 GB RAM, sessions end without warning). Do not install Blender on the host.
- Network allowlist: apt (Ubuntu), PyPI, npm, GitHub (incl. release assets). **Blocked: huggingface.co, download.blender.org, remotion.media.** So model weights are downloaded **on Colab only**. Host-side AI tools must ship their weights on GitHub releases.
- Remotion 4.0.549 is already set up and uses Playwright's `chrome-headless-shell` (`/opt/pw-browsers/...`) through `setBrowserExecutable`. Do not try `npx remotion browser ensure`.
- Present: FFmpeg 6.1.1 (x264/x265/SVT-AV1/ProRes; loudnorm, ebur128, rubberband, blackdetect, freezedetect, silencedetect, lut3d), Node 22, Python 3.13, OpenCV 5.1, onnxruntime, rembg, ImageMagick.

## 3. Failure catalogue → required capability → tool → automatic gate
Every item is a real past failure. The stack is accepted only if each row has a tool installed (host or Colab) AND an automatic check.

| # | Past failure | Capability | Host (CPU) tool | Colab (GPU) tool | Automatic gate |
|---|---|---|---|---|---|
| F1 | Frame blending (motion-blur by averaging, cross-fades) doubled the can lettering ("ZERO AZÚCAR" twice) | Motion-aware retime / interpolation; never average frames of a rotating label | nearest-sharp-frame retime in Python; `rife-ncnn-vulkan` on lavapipe (slow fallback) | RIFE 4.x (`rife-ncnn-vulkan` on T4) | ghost detector: edge-doubling score on the label ROI, per frame |
| F2 | `setpts`+`fps` in FFmpeg created duplicated frames; speed in "saw-teeth" | Speed ramps with smooth easing and exact frame selection | Python frame-index retimer (curve → index list) | — | duplicate/freeze detector (`freezedetect` + per-frame SSIM ≥ 0.995 flag) |
| F3 | AI-generated can is not static (wobble, fake rotation period ≈ 402 px); pasted text did not follow it | Planar/cylindrical tracking of a label | OpenCV LK + forward-backward check + RANSAC; phase correlation on the unwrapped cylinder | CoTracker 3 (dense point tracks) | track residual < 0.7 px; overlay drift report per frame |
| F4 | Spanish words to replace on the label; splash and a falling water column polluting frames; residual word fragments at the edge | Text removal / object removal on video, temporally stable | OpenCV Telea inpaint (fallback only) | ProPainter (video inpainting) + LaMa (single frames) | flicker score inside the mask (temporal std) below threshold |
| F5 | Water passing in front of the translated words (occlusion) | Mattes / segmentation of the foreground liquid and of the can | difference matte against a registered reference frame; `rembg` for stills | SAM 2 video predictor (can + liquid masks) | mask IoU stability between consecutive frames |
| F6 | Generators output 720×1280 (or 16:9 despite asking 9:16); final is 1080×1920 | Upscaling with detail, aspect check at intake | Lanczos + `np.clip` before uint8 (lesson: yellow pixels on white edges otherwise); `realesrgan-ncnn-vulkan` on lavapipe for stills | Real-ESRGAN x2/x4 (video) | intake check: refuse non-9:16 input with a clear message |
| F7 | Two generations could not be joined (shadow jumps; lemon flips side) | Shot-match analysis before cutting | histogram/shadow-mask comparison of boundary frames, mean abs diff (≤ 5/255 = joinable) | Depth Anything V2 (relight / parallax helper, optional) | join report: diff of last/first frame, flagged if > threshold |
| F8 | Lemon skin does not fold; physical action ignored | Not fixable in post → regeneration needed; prompts must describe concrete physical action and be checked against what the model really does | — | LTX-Video only with user approval (it burned 2 sessions before) | prompt checklist (portrait selected in UI, physical verbs, one action per shot) |
| F9 | Audio had to be re-timed per zone after retiming video; loudness and peaks | Time-stretch without pitch change, ducking, loudness | `rubberband`, SoX, FFmpeg `atempo`/`loudnorm`/`alimiter`, pyloudnorm | — | −14 LUFS ±1, true peak ≤ −1 dBTP, `silencedetect` on unintended gaps |
| F10 | Colab runs wasted: untested scripts, two jobs at once, RAM OOM when loading T5, new tunnel host each session | Batch job model, offline-validated scripts, one job at a time, memory-staged loading | job builder + `python -m py_compile` + dry-run on CPU with tiny inputs before sending | notebook that runs ONE job package, no server, no tunnel | job manifest validated (schema, files present, hashes) before upload |
| F11 | Parallel `remotion still` crashed the Rspack cache | Render concurrency control | `npx remotion bundle` once, then render from the bundle; `--concurrency=4` max | — | render log scanned for errors; frame count = expected |
| F12 | Text and logos must never be AI-generated | All typography in code | Remotion / HTML + Playwright | — | OCR-free rule: text layers come only from code assets |

## 4. Production architecture
1. **FFmpeg / FFprobe**: intake, proxies (540×960 H.264, all-intra for scrubbing), audio processing, final encode, technical QC.
2. **MLT / melt**: multitrack assembly and rendering from MLT XML generated by Python.
3. **Kdenlive compatibility**: generate `.kdenlive` = MLT XML with Kdenlive metadata (target Kdenlive 24.x). Proven here only by a successful `melt` render. Opening in the Kdenlive GUI is done by the user and reported.
4. **OpenTimelineIO**: neutral timeline export (`.otio`) for interchange (Remotion `--timeline`, Resolve, Premiere).
5. **Remotion**: titles, typography, UI animations, transitions (existing project).
6. **Python 3.13 venv** (`~/.venvs/neuf`, recreated by script): orchestration, retime, tracking, mattes, QC.
7. **Colab notebook (GPU, on demand)**: Blender (Cycles/OptiX), RIFE, Real-ESRGAN, ProPainter, LaMa, SAM 2, CoTracker, faster-whisper, optional LTX. Interaction model: the user opens the notebook, runs it once on a **job package**, gets a **result package**. No HTTP server, no tunnel, no SSH, no background service.
8. **Natron**: not installed. Justify only if a shot needs node compositing that Python + FFmpeg + Blender compositor cannot do.

## 5. Phases
**Phase 1 — Audit (read-only).** CPU/RAM/disk, packages, codecs, Node, headless browser, network reachability of the hosts needed (apt, PyPI, npm, GitHub releases, Hugging Face). Report missing components, incompatibilities, install sizes.

**Phase 2 — Host install (light only).** apt: `melt mediainfo sox libsox-fmt-all rubberband-cli rclone jq libimage-exiftool-perl`. Python venv: `opentimelineio pyloudnorm soundfile` + already present OpenCV/NumPy/SciPy/onnxruntime/rembg. GitHub-release binaries: `rife-ncnn-vulkan`, `realesrgan-ncnn-vulkan` (run on lavapipe; flag as slow). Do not install: Kdenlive GUI, Resolve, Docker, ComfyUI, Natron, Blender, PyTorch (CUDA wheels are ~2.5 GB and useless here).

**Phase 3 — Resource rules.** Max 4 parallel jobs (FFmpeg `-threads 4`, Remotion `--concurrency=4`, melt one process). Proxies for preview. All temp files under one scratch dir with a cleanup command; keep ≥ 10 GB free (refuse to start a render below that). No hardware acceleration assumed on the host.

**Phase 4 — Integration.** One Python CLI `neuf` with subcommands: `intake` (probe + aspect/format check + proxy), `retime`, `track`, `matte`, `inpaint-local`, `join-check`, `assemble` (MLT/Kdenlive/OTIO), `qc`, `gpu-pack` (build job package for Colab), `gpu-unpack`. Every command logs versions and writes a JSON report.

**Phase 5 — Production test (15 s).** 3 video sequences, ≥ 3 video tracks, 2 audio tracks (music + SFX), Remotion title, 1 transition, 1 Blender 3D element (rendered through the Colab job), H.264 MP4. QC: ffprobe stream check, `blackdetect`, `freezedetect`, `silencedetect`, loudness, missing-media check in the MLT XML, ghost detector on a label ROI. Until the Colab job has run, the Blender element is reported as **pending**, not as working.

## 6. Rules
- Do not change the objective or install unrelated tools. Do not delete existing files.
- Do not claim a component works until its test passes. Report the test output.
- Document every version and install command (`atelier/stack/INSTALL.md`) and keep a one-shot `install.sh` (idempotent).
- Any Colab script must be syntax-checked and dry-run on CPU with tiny inputs before it is sent. Never start a Colab job without the user's explicit agreement.
- Begin with Phase 1 only. Report before making system changes.
