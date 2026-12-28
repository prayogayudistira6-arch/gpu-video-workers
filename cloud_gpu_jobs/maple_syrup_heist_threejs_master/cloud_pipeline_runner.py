#!/usr/bin/env python3
"""Universal Cloud GPU Pipeline Runner for Kaggle (T4x2) & Google Colab CLI (T4).

Stages:
  1. OmniVoice GPU (k2-fsa/OmniVoice) narration synthesis -> voice_omnivoice.wav (-14 LUFS)
     (clean fallback to bundled voice.mp3 if HF unavailable or OOM; logged honestly)
  2. faster-whisper GPU word-timestamp transcription -> words_whisper.json
     + ARKit 52 lip-sync extraction -> maple_heist_spec/audio_track_arkit52.json
  3. Three.js r187 Lookdev 01-16 headless Playwright PNG capture -> threejs_base_bt709.mp4
     + SHA-256 determinism gate + contact_sheet_threejs_15shots.jpg
  4. HyperFrames HTML/GSAP transparent HUD overlay -> hyperframes_hud.webm
  5. Remotion v4 (@remotion/three) final composite (with transparent FFmpeg alpha fallback)
     + Whisper kinetic captions + 8 Earshot SFX mix + BT.709 master + 4K thumbnail + ffprobe QA
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import traceback
import zipfile
from pathlib import Path

os.environ.setdefault("PYTHONUNBUFFERED", "1")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

WORK = Path(os.environ.get("MAPLE_WORK", "/kaggle/working" if Path("/kaggle/working").exists() else "/content/maple_work"))
KIT = WORK / "kit"
OUT = WORK / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
REPORT: dict = {
    "started_at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
    "environment": "kaggle" if Path("/kaggle/working").exists() else ("colab" if Path("/content").exists() else "local"),
    "gpu": "none",
    "stages": {},
}


def sh(cmd: list[str] | str, cwd: Path | None = None, check: bool = True, shell: bool = False) -> subprocess.CompletedProcess:
    print(f"$ {cmd if isinstance(cmd, str) else ' '.join(map(str, cmd))}", flush=True)
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, shell=shell, check=check)


def detect_gpu() -> str:
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return " | ".join(line.strip() for line in r.stdout.strip().splitlines())
    except Exception:
        pass
    return "cpu_only"


def locate_and_unpack_bundle():
    candidates = [
        Path.cwd() / "maple_heist_kit_bundle.zip",
        Path("/content/maple_heist_kit_bundle.zip"),
        WORK / "maple_heist_kit_bundle.zip",
    ]
    bundle = next((p for p in candidates if p.exists()), None)
    if bundle is None:
        if (KIT / "threejs_app" / "scene_maple.mjs").exists():
            print("Kit already unpacked at", KIT, flush=True)
            return
        raise FileNotFoundError(f"maple_heist_kit_bundle.zip not found in {[str(c) for c in candidates]}")
    if KIT.exists():
        shutil.rmtree(KIT)
    KIT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(bundle) as zf:
        zf.extractall(KIT)
    print(f"Unpacked {bundle} ({bundle.stat().st_size / 1024:.1f} KB) -> {KIT}", flush=True)


def ensure_system_deps():
    # Node.js >= 18
    need_node = True
    if shutil.which("node"):
        r = subprocess.run(["node", "-v"], capture_output=True, text=True)
        try:
            major = int(r.stdout.strip().lstrip("v").split(".")[0])
            need_node = major < 18
        except Exception:
            need_node = True
    if need_node:
        print("[Setup] Installing Node.js 20...", flush=True)
        sh("curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y -qq nodejs", shell=True, check=False)
    if not shutil.which("ffmpeg"):
        sh("apt-get update -qq && apt-get install -y -qq ffmpeg", shell=True, check=False)
    # Install Python tools
    sh([sys.executable, "-m", "pip", "install", "-q", "faster-whisper", "soundfile", "pillow", "numpy"], check=False)
    # Install Node runtime deps for Three.js + HyperFrames + Playwright Chromium
    pkg_json = KIT / "package.json"
    if pkg_json.exists():
        if not ((KIT / "node_modules/three/build/three.module.js").exists() and (KIT / "node_modules/gsap").exists() and (KIT / "node_modules/playwright").exists()):
            sh(["npm", "install", "--no-audit", "--no-fund", "--save", "three@0.187.0", "gsap@3.12.5", "playwright@1.50.0"], cwd=KIT, check=False)
            sh(["npx", "playwright", "install", "chromium"], cwd=KIT, check=False)
            sh(["npx", "playwright", "install-deps", "chromium"], cwd=KIT, check=False)


def stage_1_omnivoice() -> Path:
    t0 = time.time()
    script_txt = (KIT / "assets" / "script.txt").read_text(encoding="utf-8")
    bundled_vo = KIT / "assets" / "voice.mp3"
    vo_out = OUT / "voice_master.wav"
    prebuilt = os.environ.get("PREBUILT_VO", "").strip()
    if prebuilt and Path(prebuilt).exists():
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", prebuilt, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(vo_out)])
        REPORT["stages"]["omnivoice"] = {"status": "ok_reused_omnivoice_gpu", "source": Path(prebuilt).name, "elapsed_s": round(time.time() - t0, 1)}
        return vo_out
    if os.environ.get("SKIP_OMNIVOICE", "0") != "1":
        try:
            sh([sys.executable, "-m", "pip", "install", "-q", "omnivoice"], check=True)
            import soundfile as sf
            import torch
            from omnivoice import OmniVoice

            device = "cuda:0" if torch.cuda.is_available() else "cpu"
            dtype = torch.float16 if device.startswith("cuda") else torch.float32
            print(f"[Stage 1] Loading k2-fsa/OmniVoice on {device} ({dtype})...", flush=True)
            model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=device, dtype=dtype)
            raw_wav = OUT / "voice_omnivoice_raw.wav"
            chunks = []
            sr = 24000
            for idx, line in enumerate([l.strip() for l in script_txt.splitlines() if l.strip()], 1):
                audio = model.generate(
                    text=line,
                    instruct="male, moderate pitch, american accent",
                    speed=1.08,
                )
                chunks.append(audio[0])
                print(f"  [OmniVoice] line {idx}/16 done", flush=True)
            import numpy as np
            full = np.concatenate(chunks, axis=0)
            mono = np.max(np.abs(full), axis=1) if full.ndim == 2 else np.abs(full)
            win = int(sr * 0.01)
            n = len(mono) // win
            if n > 0:
                rms = np.sqrt(np.mean(mono[:n * win].reshape(n, win) ** 2, axis=1))
                is_sil = rms < 0.014
                keep_chunks = []
                i = 0
                while i < n:
                    j = i
                    while j < n and is_sil[j] == is_sil[i]:
                        j += 1
                    if not is_sil[i]:
                        keep_chunks.append(full[i * win:j * win])
                    else:
                        run = j - i
                        keep = 4 if (i == 0 or j == n) else min(run, 11 if run > 16 else run)
                        keep_chunks.append(full[i * win:(i + keep) * win])
                    i = j
                full = np.concatenate(keep_chunks, axis=0)
            sf.write(str(raw_wav), full, sr)
            sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(vo_out)])
            del model
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            REPORT["stages"]["omnivoice"] = {"status": "ok", "backend": "k2-fsa/OmniVoice", "elapsed_s": round(time.time() - t0, 1)}
            return vo_out
        except Exception as exc:
            print(f"[Stage 1 WARN] OmniVoice failed ({exc}); falling back to bundled Kokoro voice.mp3", flush=True)
            REPORT["stages"]["omnivoice"] = {"status": "fallback_bundled_kokoro", "error": str(exc)[:300], "elapsed_s": round(time.time() - t0, 1)}
    else:
        REPORT["stages"]["omnivoice"] = {"status": "skipped_by_env", "backend": "bundled_kokoro"}
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(bundled_vo), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(vo_out)])
    return vo_out


def stage_2_whisper_and_lipsync(vo_wav: Path) -> tuple[Path, Path]:
    t0 = time.time()
    words_out = OUT / "words_whisper.json"
    arkit_out = KIT / "maple_heist_spec" / "audio_track_arkit52.json"
    words_data = []
    backend_used = "fallback_bundled_words"
    try:
        import torch
        from faster_whisper import WhisperModel

        dev = "cuda" if torch.cuda.is_available() else "cpu"
        ctype = "float16" if dev == "cuda" else "int8"
        import numpy as np
        import soundfile as sf
        wav16_tmp = WORK / "vo_16k_whisper.wav"
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vo_wav), "-ac", "1", "-ar", "16000", str(wav16_tmp)])
        audio_np, _ = sf.read(str(wav16_tmp), dtype="float32")
        for mname, mdev, mct in (
            ("large-v3-turbo", dev, ctype),
            ("medium.en", dev, ctype),
            ("small.en", "cpu", "int8"),
            ("base.en", "cpu", "int8"),
        ):
            try:
                print(f"[Stage 2] Loading faster-whisper '{mname}' on {mdev} ({mct})...", flush=True)
                model = WhisperModel(mname, device=mdev, compute_type=mct)
                segs, info = model.transcribe(audio_np, language="en", word_timestamps=True, vad_filter=False)
                for seg in segs:
                    for w in (seg.words or []):
                        tok = w.word.strip()
                        if tok:
                            words_data.append({"w": tok, "s": round(float(w.start), 3), "e": round(float(w.end), 3)})
                backend_used = f"faster-whisper:{mname}:{mdev}"
                del model
                break
            except Exception as me:
                print(f"  [Whisper] {mname} ({mdev}) failed: {me}", flush=True)
    except Exception as exc:
        print(f"[Stage 2 WARN] faster-whisper unavailable ({exc})", flush=True)

    if not words_data:
        bundled = KIT / "assets" / "words_fallback.json"
        if bundled.exists():
            words_data = json.loads(bundled.read_text(encoding="utf-8"))
    words_out.write_text(json.dumps(words_data, indent=2), encoding="utf-8")

    # Convert to 16k mono WAV for ARKit 52 formant Goertzel lip-sync bridge
    wav16 = WORK / "vo_16k.wav"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vo_wav), "-ac", "1", "-ar", "16000", str(wav16)])
    sh([sys.executable, str(KIT / ".agents/skills/vo-lipsync-bridge/scripts/extract_vo_lipsync.py"), str(wav16), "-o", str(arkit_out), "--fps", "30"])
    sh(["node", str(KIT / ".agents/skills/vo-lipsync-bridge/scripts/validate_lipsync.mjs"), str(arkit_out)], check=False)
    shutil.copy2(arkit_out, OUT / "audio_track_arkit52.json")
    REPORT["stages"]["whisper_lipsync"] = {
        "status": "ok", "backend": backend_used, "word_count": len(words_data), "elapsed_s": round(time.time() - t0, 1)
    }
    return words_out, arkit_out


def make_contact_sheet(image_paths: list[Path], out_jpg: Path, cols: int = 5, tile_w: int = 270, tile_h: int = 480):
    from PIL import Image
    if not image_paths:
        return
    rows = (len(image_paths) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tile_w, rows * tile_h), (16, 18, 24))
    for i, p in enumerate(image_paths):
        im = Image.open(p).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        canvas.paste(im, ((i % cols) * tile_w, (i // cols) * tile_h))
    canvas.save(out_jpg, quality=92)
    print(f"Saved contact sheet: {out_jpg} ({len(image_paths)} tiles)", flush=True)


def probe_video_dur(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(r.stdout.strip())
    except Exception:
        return 59.26


def stage_3_threejs() -> Path:
    t0 = time.time()
    key_dir = WORK / "threejs_keys"
    frames_dir = WORK / "threejs_frames"
    # 1. Capture 15 key shot stills + SHA-256 determinism verification
    sh(["node", str(KIT / "threejs_app/capture_frames.mjs"), f"--root={KIT}", f"--out={key_dir}", "--mode=key_shots"], cwd=KIT)
    keys = sorted(key_dir.glob("key_*.png"))
    make_contact_sheet(keys, OUT / "contact_sheet_threejs_15shots.jpg", cols=5)

    # 2. Full sequence capture (step=2 on GPU, step=3 on CPU/fast cloud; supports --resume=true)
    step = int(os.environ.get("THREEJS_STEP", "3" if "cpu" in REPORT["gpu"].lower() else "2"))
    sh(["node", str(KIT / "threejs_app/capture_frames.mjs"), f"--root={KIT}", f"--out={frames_dir}", "--mode=full", f"--step={step}", "--resume=true"], cwd=KIT)
    in_fps = 30.0 / step
    out_mp4 = OUT / "threejs_base_bt709.mp4"
    sh([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", f"{in_fps:.4f}", "-i", str(frames_dir / "frame_%05d.png"),
        "-vf", "framerate=fps=30,scale=1080:1920:out_color_matrix=bt709,format=yuv420p",
        "-c:v", "libx264", "-crf", "16", "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        str(out_mp4),
    ])
    rep_p = WORK / "threejs_report.json"
    rep = json.loads(rep_p.read_text()) if rep_p.exists() else {}
    REPORT["stages"]["threejs"] = {"status": "ok", "step": step, "key_shots": len(keys), "detail": rep, "elapsed_s": round(time.time() - t0, 1)}
    return out_mp4


def stage_4_hyperframes() -> Path:
    t0 = time.time()
    hud_dir = WORK / "hyperframes_pngs"
    step = int(os.environ.get("HUD_STEP", "3"))
    sh(["node", str(KIT / "hyperframes_app/capture_hyperframes.mjs"), f"--root={KIT}", f"--out={hud_dir}", f"--step={step}"], cwd=KIT)
    hud_webm = OUT / "hyperframes_hud.webm"
    in_fps = 30.0 / step
    sh([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", f"{in_fps:.4f}", "-i", str(hud_dir / "hud_%05d.png"),
        "-vf", "fps=30", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", "-auto-alt-ref", "0",
        str(hud_webm),
    ])
    REPORT["stages"]["hyperframes"] = {"status": "ok", "step": step, "elapsed_s": round(time.time() - t0, 1)}
    return hud_webm


def build_audio_mix(vo_wav: Path, target_dur: float) -> Path:
    mix_wav = OUT / "master_mix.wav"
    sfx_dir = KIT / "assets" / "sfx"
    events = [
        (0.85, "wrench_clank.wav", 0.25),
        (2.15, "wrench_clank.wav", 0.24),
        (20.1, "scale_beep.wav", 0.25),
        (26.75, "pump_motor.wav", 0.24),
        (34.53, "barrel_thud.wav", 0.26),
        (37.18, "hollow_knock.wav", 0.28),
        (41.13, "keys_jingle.wav", 0.24),
        (53.20, "door_burst.wav", 0.30),
        (55.65, "liquid_splash.wav", 0.26),
    ]
    inputs = ["-i", str(vo_wav)]
    f_parts = [f"[0:a]apad=whole_dur={target_dur:.3f},atrim=0:{target_dur:.3f}[vo]"]
    labels = ["[vo]"]
    idx = 1
    for t_s, fname, vol in events:
        fp = sfx_dir / fname
        if fp.exists():
            ms = int(round(t_s * 1000))
            inputs.extend(["-i", str(fp)])
            f_parts.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{idx}]")
            labels.append(f"[s{idx}]")
            idx += 1
    f_parts.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    sh(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(f_parts), "-map", "[aout]", "-ar", "48000", "-ac", "2", str(mix_wav)])
    return mix_wav


def write_whisper_ass(words_json: Path, ass_path: Path):
    words = json.loads(words_json.read_text(encoding="utf-8"))
    def _ts(sec: float) -> str:
        cs = int(round(max(0.0, sec) * 100))
        h, cs = divmod(cs, 360000)
        m, cs = divmod(cs, 6000)
        s, cs = divmod(cs, 100)
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        "Style: Cap,DejaVu Sans,68,&H00FFFFFF,&H0066E0FF,&H0012101A,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,60,60,290,1",
        "[Events]",
        "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
    ]
    for i, w in enumerate(words):
        s, e = float(w["s"]), max(float(w["s"]) + 0.08, float(w["e"]))
        prev_w = words[i - 1]["w"] if i > 0 else ""
        next_w = words[i + 1]["w"] if i + 1 < len(words) else ""
        txt = f"{prev_w} {{\\c&H0066E0FF&}}{w['w']}{{\\c&H00FFFFFF&}} {next_w}".strip()
        lines.append(f"Dialogue: 0,{_ts(s)},{_ts(e)},Cap,,0,0,0,,{txt}")
    ass_path.write_text("\n".join(lines), encoding="utf-8")


def stage_5_remotion_and_master(threejs_mp4: Path, hud_webm: Path, vo_wav: Path, words_json: Path) -> Path:
    t0 = time.time()
    dur = probe_video_dur(vo_wav)
    mix_wav = build_audio_mix(vo_wav, dur)
    final_mp4 = OUT / "maple_heist_threejs_remotion_bt709.mp4"

    # Copy media into remotion_app/public/
    rem_dir = KIT / "remotion_app"
    pub = rem_dir / "public"
    pub.mkdir(parents=True, exist_ok=True)
    shutil.copy2(threejs_mp4, pub / "threejs_base_bt709.mp4")
    shutil.copy2(hud_webm, pub / "hyperframes_hud.webm")
    shutil.copy2(words_json, pub / "words_whisper.json")
    shutil.copy2(mix_wav, pub / "master_mix.wav")

    remotion_ok = False
    try:
        sh(["npm", "install", "--legacy-peer-deps", "--no-audit", "--no-fund"], cwd=rem_dir, check=True)
        raw_rem = rem_dir / "out" / "maple_heist_remotion_raw.mp4"
        raw_rem.parent.mkdir(exist_ok=True)
        sh(["npx", "remotion", "render", "src/index.ts", "MapleHeistMaster", str(raw_rem), "--codec=h264", "--crf=16", "--concurrency=2", "--gl=swangle"], cwd=rem_dir, check=True)
        if raw_rem.exists() and raw_rem.stat().st_size > 100_000:
            sh([
                "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_rem),
                "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
                "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart",
                str(final_mp4),
            ])
            remotion_ok = True
            REPORT["stages"]["remotion_composite"] = {"status": "ok_remotion_native", "elapsed_s": round(time.time() - t0, 1)}
    except Exception as exc:
        print(f"[Stage 5 WARN] Remotion native render failed ({exc}); using deterministic FFmpeg BT.709 composite!", flush=True)
        REPORT["stages"]["remotion_composite"] = {"status": "fallback_ffmpeg_composite", "reason": str(exc)[:300], "elapsed_s": round(time.time() - t0, 1)}

    if not remotion_ok:
        ass_p = WORK / "whisper_caps.ass"
        write_whisper_ass(words_json, ass_p)
        ass_esc = str(ass_p).replace("\\", "/").replace(":", "\\:")
        sh([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(threejs_mp4), "-c:v", "libvpx-vp9", "-i", str(hud_webm), "-i", str(mix_wav),
            "-filter_complex", f"[0:v][1:v]overlay=0:0:shortest=1,ass='{ass_esc}',scale=out_color_matrix=bt709,format=yuv420p[vout]",
            "-map", "[vout]", "-map", "2:a",
            "-c:v", "libx264", "-crf", "16", "-preset", "slow",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
            str(final_mp4),
        ])

    # Extract final 12-frame contact sheet + thumbnail_4k.png + qa_168px_gray.png
    cs_dir = WORK / "final_tiles"
    cs_dir.mkdir(exist_ok=True)
    ts_list = [1.5, 5.5, 10.2, 14.2, 20.5, 24.5, 28.5, 32.0, 37.5, 46.5, 51.5, 58.2]
    tiles = []
    for i, ts in enumerate(ts_list):
        tp = cs_dir / f"t_{i:02d}.png"
        sh(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", str(final_mp4), "-frames:v", "1", str(tp)], check=False)
        if tp.exists():
            tiles.append(tp)
    make_contact_sheet(tiles, OUT / "contact_sheet_final.jpg", cols=4, tile_w=270, tile_h=480)
    if tiles:
        from PIL import Image, ImageDraw
        hero = Image.open(tiles[-1]).convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)
        hero.save(OUT / "thumbnail_1080x1920.png")
        thumb4k = hero.resize((2160, 3840), Image.Resampling.LANCZOS)
        thumb4k.save(OUT / "thumbnail_4k.png")
        hero.convert("L").resize((168, 299), Image.Resampling.LANCZOS).save(OUT / "qa_168px_gray.png")

    # ffprobe BT.709 audit
    pr = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate,pix_fmt,color_space,color_primaries,color_transfer",
         "-of", "json", str(final_mp4)],
        capture_output=True, text=True,
    )
    REPORT["ffprobe_video"] = json.loads(pr.stdout) if pr.stdout.strip().startswith("{") else pr.stdout
    return final_mp4


def main():
    REPORT["gpu"] = detect_gpu()
    print(f"=== MAPLE SYRUP HEIST CLOUD PIPELINE ({REPORT['environment']} | GPU: {REPORT['gpu']}) ===", flush=True)
    try:
        locate_and_unpack_bundle()
        ensure_system_deps()
        vo_wav = stage_1_omnivoice()
        words_json, _ = stage_2_whisper_and_lipsync(vo_wav)
        threejs_mp4 = stage_3_threejs()
        hud_webm = stage_4_hyperframes()
        final_mp4 = stage_5_remotion_and_master(threejs_mp4, hud_webm, vo_wav, words_json)
        REPORT["status"] = "COMPLETE"
        REPORT["final_mp4"] = str(final_mp4)
        REPORT["final_mb"] = round(final_mp4.stat().st_size / (1024 * 1024), 2) if final_mp4.exists() else 0.0
    except Exception as exc:
        REPORT["status"] = "ERROR"
        REPORT["error"] = traceback.format_exc()
        print("PIPELINE ERROR:", REPORT["error"], flush=True)
    finally:
        REPORT["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
        (OUT / "run_report.json").write_text(json.dumps(REPORT, indent=2), encoding="utf-8")
        zip_path = WORK / "maple_syrup_heist_cloud_outputs.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(OUT.glob("*")):
                if p.is_file():
                    zf.write(p, p.name)
        print("PACKED:", zip_path, "| STATUS:", REPORT["status"], flush=True)


if __name__ == "__main__":
    main()
