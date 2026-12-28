# Open PRs & Action Items — `maple_syrup_heist` V5.3 + Three.js Cloud Stack

## Prioritas Tinggi (Tindak Lanjut Langsung)
1. **Verifikasi output Kaggle T4x2 (`kernelId: 155725998`):** Pantau status selesai kernel `yudistiraprayoga/aims-gpu-worker-maple-syrup-heist-threejs-master`, unduh `maple_syrup_heist_cloud_outputs.zip`, cek `run_report.json`, dan audit visual `contact_sheet_final.jpg` + `thumbnail_4k.png`.
2. **Verifikasi output Google Colab CLI (`maple-heist-gpu` T4):** Ambil hasil `maple_heist_threejs_remotion_bt709.mp4`, jalankan `ffprobe` BT.709 lokal, bandingkan frame `S04` & `S15` side-by-side terhadap render ModernGL V5.3 (`preview.mp4` v3), lalu jalankan `colab stop -s maple-heist-gpu` setelah semua file aman agar kuota tidak terpakai.
3. **Audit `to_judge.md` (133 pattern visual `@RicksClips3000`) & 11 ear-check audio:** Masih unjudged secara otomatis oleh `ricks-clips-check`.

## Tuning Kualitas Opsional (ModernGL V5.3 `22/24 -> 24/24`)
4. **Reduksi kecepatan ripple puddle di `model.frag.glsl`** (`sec * 1.9` -> `sec * 0.85`) agar `New pictures per second` turun dari `29.31` ke rentang referensi `18.69–25.49` (`P076`).
5. **Pendalaman toe shadow tipis di `finish.frag.glsl`** (`v=0.1 -> 0.056`) agar `Contrast (p95 - p05)` naik dari `154.33` ke `>= 166` (`P114`) sambil mempertahankan `rim >= +25%`.
6. **Tightening 2 kata pembuka `script.txt` (jika VO baru dibuat pakai OmniVoice):** Turunkan hitungan kata 2 detik pertama dari `10` ke `8–9` (`P141`).

## Upgrade Arsitektur Lanjutan
7. **Three.js `three/webgpu` + TSL MRT Native Path:** Upgrade `threejs_app/scene_maple.mjs` dari `WebGLRenderer + EffectComposer` ke `WebGPURenderer + RenderPipeline` (TSL `bloom(emissive)`, `reflector()`, `SSSNode`) ketika target browser/cloud mendukung WebGPU penuh.
8. **Ekspor GLB asli `maple_heist` ke `threejs_app`:** Muat `vespa_scooter_hero.glb`, `maple_tree_autumn.glb`, `syrup_barrel_cutaway.glb`, dan `forklift_hero.glb` (sudah dibangun di `D:\antigravity-animated-studio\assets\generated\maple_heist\`) setelah optimasi `gltf-transform` (`Meshopt` + `KTX2`) agar tidak memakan ukuran zip besar.
9. **Integrasi native `npx hyperframes render` & Remotion Studio preview** di workflow desktop `AI_MONEY_SUITE` untuk pengeditan timeline interaktif.
10. **Bersihkan `cloud_gpu_mcp/config.json` / cek keamanan repo publik:** Pastikan tidak pernah ada secret (`GITHUB_TOKEN`, `kaggle.json`) masuk ke repo publik `prayogayudistira6-arch/gpu-video-workers`.
