# Session Cloud Remote Handoff — `maple_syrup_heist` (ModernGL V5.3 + Three.js Kit v2 + OmniVoice + Whisper + HyperFrames + Remotion)

> **Terakhir diperbarui:** `2026-12-28`  
> **Proyek:** *"Why This Vault Was Full of Water"* (Quebec Great Canadian Maple Syrup Heist, 2011–2012)  
> **Repo Sinkronisasi GitHub:** https://github.com/prayogayudistira6-arch/gpu-video-workers/tree/main/sessions/maple_syrup_heist_v53_master  
> **Folder Publik Google Drive (`anyoneWithLink -> reader`):** https://drive.google.com/drive/folders/1ygSKvfJuG-03qhfvtzAULT7h3EgBew4V  
> **Conversation ID Lokal (Antigravity):** `b6292003-e6de-44ef-8638-b7ad87adf023`

---

## 1. Link Cloud & Output Utama (Bisa Dibuka dari HP)

- **Folder Publik Google Drive (semua master MP4, docs, bundle, spec, laporan QA):**  
  https://drive.google.com/drive/folders/1ygSKvfJuG-03qhfvtzAULT7h3EgBew4V
  - `04_ModernGL_V53_Master` (ModernGL V5.3 `preview.mp4` v3, sheet, QC, source)
  - `05_ThreeJS_OmniVoice_Whisper_HyperFrames_Remotion` (Output final Colab CLI T4 + Kaggle v2 T4x2 + bundle v3.1)
  - `06_Engine_Workflow_Handoff_Docs` (Arsitektur, handoff, zip kit v2)
- **Kaggle GPU Kernel (`T4x2`, `kernelId: 155725998`, status: `COMPLETE`):**  
  https://www.kaggle.com/code/yudistiraprayoga/aims-gpu-worker-maple-syrup-heist-threejs-master
- **Google Colab 1-Click Notebook (`T4` dari GitHub, bundle v3.1):**  
  https://colab.research.google.com/github/prayogayudistira6-arch/gpu-video-workers/blob/main/cloud_gpu_jobs/maple_syrup_heist_threejs_master/worker_notebook.ipynb
- **Kit Bundle v3.1 (`2398.0 KB`, `82` file — sudah patch `package.json`, `capture_frames.mjs`, `cloud_pipeline_runner.py`):**  
  https://github.com/prayogayudistira6-arch/gpu-video-workers/blob/main/cloud_gpu_jobs/maple_syrup_heist_threejs_master/maple_heist_kit_bundle.zip
- **Spesifikasi Lengkap 15 Scene × 16 Efek Lookdev:**  
  https://github.com/prayogayudistira6-arch/gpu-video-workers/blob/main/sessions/maple_syrup_heist_v53_master/MAPLE_SYRUP_HEIST_SCENE_EFFECTS_SPEC.md

---

## 2. Ringkasan 3 Master Render (Terverifikasi)

### A. ModernGL V5.3 (`preview.mp4` v3 — LOKAL SELESAI, 3/3 QA PASS)
- Engine: `D:\antigravity-animated-studio\research\nch_animation_engine` (OpenGL 3.3 Core, AMD Radeon Vega 7)
- Master v3: `stories\maple_syrup_heist\out\preview.mp4` (`1080×1920`, `30 fps`, `1778 frame`, `59.26s`, `1972.2s`, `-14.2 LUFS-I`, `-1.9 dBTP`)
- Arsip aman: `preview_v1.mp4`, `preview_v2.mp4` (tidak tertimpa)
- Unit/GPU Tests: **`40 passed in 70.32s`** (termasuk `tests/test_v53_cinematic_11.py`)
- QA Gates (`qc_gate_summary.json`):
  - `engine_check`: **PASS** (`cast 5/5`, `head 5/5`, `rim 5/5 +25.9%..+103.2%`, `vis 297/297`, `face_light 0.6346`, `top_clip=0`, `side_clip=5.05%`, `camera 15/15`, `feet max 0.004088 px`)
  - `stage_a_critic`: **PASS** (`held=0`, `luma=111.12`, `contrast=151.49`, `shadow_dark72=26.45%`, `warm_ink=6.73%`, `-14.2 LUFS-I`, `-1.9 dBTP`)
  - `ricks_clips_check`: **PASS** (`22/24` checks, `26/30` measured patterns; selisih minor: `Contrast 154.33`, `New pictures/s 29.31`, `P076`, `P078`, `P114`, `P141`; `133` visual pattern di `to_judge.md` & `11` ear-check audio belum dinilai manual)

### B. Google Colab CLI `T4` (`maple-heist-v3`, `COMPLETE` & VM sudah di-stop)
- Kuota GPU akun Colab (`ccu-info`): hanya **`T4`** eligible (`currentBalance: 0`, free tier); `H100`, `G4`, `A100`, `L4` berstatus `ineligible`.
- Output final: `outputs\colab\maple_heist_threejs_remotion_bt709.mp4` (`25,016,354` B / **`23.86 MB`**)
- Verifikasi `ffprobe`: `h264`, `1080×1920`, `30/1 fps`, `yuv420p`, **`bt709`** (`color_space`, `color_primaries`, `color_transfer`), `aac 48000 Hz stereo`, durasi **`59.040s`** (`>= 58.94s` kata terakhir `"him."`, **nol pemotongan audio**).
- Backend jujur per tahap (`outputs\colab\run_report.json`):
  1. `OmniVoice`: `ok_reused_omnivoice_gpu` (narasi asli `k2-fsa/OmniVoice` `Tesla T4` dari run Colab v2; jeda mati `>160ms` diringkas ke `110ms` -> `59.040s`, `atempo=1.0000`).
  2. `Whisper + ARKit 52`: **`faster-whisper:small.en:cpu`** (`216` kata, `0.0s–58.94s`, `76.7s`) + `audio_track_arkit52.json` (`825 KB`).
  3. `Three.js r187` (Lookdev `01–16`): `step=3`, `593/593` frame (`667.05s`, `1.12 s/frame`), **`DETERMINISM_GATE: PASS (b8df16d35f8b)`**, `0` console error. Renderer headless: `ANGLE (Mesa, llvmpipe (LLVM 20.1.2 256 bits), OpenGL ES 3.2)` karena container Colab tidak menyertakan `libEGL_nvidia` / Vulkan ICD.
  4. `HyperFrames`: `593/593` frame GSAP overlay transparan -> `hyperframes_hud.webm` (`939 KB`, VP9 `yuva420p`, `588.6s`).
  5. `Composite`: Remotion `<ThreeCanvas/>` timeout saat membuat context WebGL di headless Colab `--gl=swangle` -> fallback bersih **`FFmpeg VP9-alpha overlay + Whisper ASS + H.264 BT.709`** (`69.6s`).
- Catatan QA visual jujur (`contact_sheet_final.jpg`): semua 5 karakter jelas, refleksi genangan (`Reflector`), maple SSS, bloom lampu, semua HUD badge HyperFrames & caption Whisper terbaca, nol tile rusak. Minor polish yang bisa dirapikan di revisi berikutnya: label monitor 3D `284.6 KG` vs badge HUD `284.5 KG` (selisih `0.1 KG`) di `S05`, dan posisi kaki `Auditor` sedikit bersinggungan dengan batang rak depan di `S08/S09`.

### C. Kaggle GPU `T4x2` v2 (`kernelId: 155725998`, `COMPLETE`)
- Hardware: `Tesla T4, 15360 MiB | Tesla T4, 15360 MiB`
- Output final: `outputs\kaggle\extracted\maple_heist_threejs_remotion_bt709.mp4` (`44,531,513` B / **`42.47 MB`**)
- Verifikasi `ffprobe`: `h264`, `1080×1920`, `30/1 fps`, `yuv420p`, **`bt709`**, `aac 48000 Hz stereo`, durasi **`59.328s`**.
- Backend jujur per tahap (`outputs\kaggle\extracted\run_report.json`):
  1. `OmniVoice`: **`k2-fsa/OmniVoice`** segar di GPU (`86.5s`, raw `65.34s` karena Kaggle pull bundle v2 sebelum patch ringkas jeda).
  2. `Whisper + ARKit 52`: **`fallback_bundled_words`** (`218` kata, `26.0s`, karena pull bundle v2 sebelum patch `cpu/int8`).
  3. `Three.js r187`: `step=2`, **`889/889` frame** (`1475.48s`, `determinism_pass: true`, `0` console error — gerakan lebih halus 15 fps source).
  4. `HyperFrames`: `593` frame (`355.7s`).
  5. `Composite`: **`ok_remotion_native`** (`661.7s`) — emblem 3D emas `<ThreeCanvas/>` & pill captions tampil rapi! Catatan jujur dari `contact_sheet_final.jpg`: `<OffthreadVideo transparent>` di Remotion v4 tidak me-render overlay alpha badge HyperFrames (sedangkan composite Colab FFmpeg menampilkan seluruh badge HyperFrames secara utuh).

---

## 3. Perbaikan Permanen di Bundle v3.1 (`maple_heist_kit_bundle.zip`)
- `package.json`: memindahkan `three@0.187.0`, `gsap@3.12.5`, `playwright@1.50.0` ke `dependencies` eksplisit (sebelumnya `three` optional `peerDependency` sehingga `npm install` kedua memangkasnya).
- `threejs_app/capture_frames.mjs`: probe backend EGL-first + log `WEBGL_debug_renderer_info` + `--resume=true` + fix 3-arg Playwright `waitForFunction(..., null, { timeout: 60000 })`.
- `threejs_app/scene_maple.mjs`: half-res `UnrealBloomPass(W/2, H/2)` + dirty flag `monGlow.material.needsUpdate` (**`2.6×–3.2×` lebih cepat**).
- `cloud_pipeline_runner.py`: ringkas jeda internal OmniVoice (`>160ms -> 110ms`), dukungan `PREBUILT_VO`, `--resume=true`, guard `npm install`, `faster-whisper cpu/int8` fallback, dan `remotion --legacy-peer-deps --gl=swangle`.

---

## 4. Cara Melanjutkan Sesi Ini dari HP

### Opsi A — Mirror Sesi Live PC di HP (Antigravity Mobile Remote Control)
1. Di **Antigravity Desktop** PC kamu, buka **Settings > Environments > Remote Control**.
2. Aktifkan toggle **Remote Control** hingga muncul QR code terenkripsi.
3. Buka aplikasi **Antigravity Mobile** (Android/iOS), login akun Google yang sama, lalu scan QR code.

### Opsi B — Cloud Remote Agent di HP (Saat PC Dimatikan)
1. Buka **https://antigravity.google** atau aplikasi **Antigravity Mobile**.
2. Mulai **Cloud Session** pada repo GitHub **`prayogayudistira6-arch/gpu-video-workers`**.
3. Tempel prompt lanjutan ini:

```text
Lanjutkan proyek maple_syrup_heist ("Why This Vault Was Full of Water") dari handoff di:
sessions/maple_syrup_heist_v53_master/00_SESSION_HANDOFF_MOBILE_REMOTE.md
Folder publik Google Drive: https://drive.google.com/drive/folders/1ygSKvfJuG-03qhfvtzAULT7h3EgBew4V
Master Colab CLI T4 (Whisper real + HyperFrames HUD + OmniVoice 59.04s) & Kaggle v2 T4x2 (native Remotion v4 + step=2) sudah selesai dan terverifikasi.
Tindak lanjuti item polish prioritas di 02_OPEN_PR_AND_ACTION_ITEMS.md (mis. samakan teks monitor 284.6 KG vs HUD 284.5 KG, rapikan kaki Auditor di S08/S09, dan audit visual to_judge.md ModernGL V5.3).
```
