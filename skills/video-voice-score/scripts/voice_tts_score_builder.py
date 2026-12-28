#!/usr/bin/env python3
"""
Reusable VieNeu-TTS (default: "Đức Trí") Voiceover + Dynamic 3-Phase Score + Audio-First Timeline Builder
Reads any story-script.json conforming to shot-script-contract v1.0.0.
Features:
  - Runs local torch-free VieNeu-TTS v3 Turbo via VIENEU_PYTHON or /Users/apple/.local/share/vieneu-tts-venv/bin/python
  - Per-shot WAV cache in <out-dir>/cache/<shotId>_<voiceSlug>_raw.wav (0 redundant synthesis)
  - Automatic silence trimming, RMS leveling, and mid-shot pause detection (find_split_pause)
  - Dynamic stereo score driven by shot.audioCue (tension_pulse, steady_groove, silence_drop,
    warm_reveal, empathy_stillness, clean_resolve) + tactile diegetic SFX
  - Broadcast -16 LUFS mastering via ffmpeg loudnorm + ebur128 measurement
"""
import argparse
import json
import math
import os
import re
import subprocess
import tempfile
import unicodedata
from pathlib import Path
import numpy as np
from scipy.io import wavfile

SR = 48000
DEFAULT_VOICE = "Đức Trí"
DEFAULT_MODEL_LABEL = "vieneu-v3-turbo"
DEFAULT_VIENEU_PYTHON = "/Users/apple/.local/share/vieneu-tts-venv/bin/python"


def voice_slug(name: str) -> str:
    nfkd = unicodedata.normalize("NFKD", name.replace("Đ", "D").replace("đ", "d"))
    ascii_s = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", ascii_s.lower()) or "voice"


def resolve_vieneu_python(explicit: str | None) -> str:
    candidates = [explicit, os.environ.get("VIENEU_PYTHON"), DEFAULT_VIENEU_PYTHON, "python3"]
    for cand in candidates:
        if not cand:
            continue
        if "/" in cand and not Path(cand).exists():
            continue
        res = subprocess.run(
            [cand, "-c", "import vieneu"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if res.returncode == 0:
            return cand
    raise SystemExit(
        f"ERROR: Could not find a Python interpreter with `vieneu` installed. "
        f"Checked --python, VIENEU_PYTHON, {DEFAULT_VIENEU_PYTHON}, python3."
    )


def synthesize_missing_vieneu_wavs(py_bin: str, jobs: list[dict], voice: str) -> None:
    if not jobs:
        return
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump({"voice": voice, "jobs": jobs}, tf, ensure_ascii=False)
        job_file = tf.name

    runner = r"""
import json, sys
from pathlib import Path
from vieneu import Vieneu

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
voice = payload["voice"]
tts = Vieneu()
for j in payload["jobs"]:
    print(f"Generating {j['shotId']} via VieNeu-TTS ({voice})...", flush=True)
    audio = tts.infer(text=j["text"], voice=voice)
    out = Path(j["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    tts.save(audio, str(out))
    print(f"  -> {out.name} ({out.stat().st_size} bytes)", flush=True)
"""
    try:
        subprocess.run([py_bin, "-c", runner, job_file], check=True)
    finally:
        Path(job_file).unlink(missing_ok=True)


def load_trimmed(raw_wav: Path) -> np.ndarray:
    conv = raw_wav.with_name(raw_wav.stem + "_48k.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_wav), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(conv)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        _, d = wavfile.read(str(conv))
    finally:
        conv.unlink(missing_ok=True)
    x = d.astype(np.float32) / 32768.0
    idx = np.where(np.abs(x) > 0.012)[0]
    if len(idx) > 0:
        x = x[max(0, idx[0] - int(0.025 * SR)):min(len(x), idx[-1] + int(0.05 * SR))]
    rms = float(np.sqrt(np.mean(x ** 2)) + 1e-6)
    x = x * (0.175 / rms)
    fade = min(len(x) // 4, int(0.008 * SR))
    if fade > 1:
        x[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        x[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return x


def find_split_pause(x: np.ndarray, lo_frac: float = 0.25, hi_frac: float = 0.72) -> float:
    win = int(0.04 * SR)
    hop = int(0.01 * SR)
    n_frames = max(1, (len(x) - win) // hop)
    energies = np.array([np.sqrt(np.mean(x[i * hop:i * hop + win] ** 2)) for i in range(n_frames)])
    i0 = int(n_frames * lo_frac)
    i1 = max(i0 + 1, int(n_frames * hi_frac))
    min_i = i0 + int(np.argmin(energies[i0:i1]))
    onset_i = min_i
    thresh = max(0.024, float(np.percentile(energies, 25)))
    for k in range(min_i, min(n_frames, min_i + 70)):
        if energies[k] > thresh:
            onset_i = k
            break
    return round((onset_i * hop) / SR, 3)


def measure_lufs(wav_path: Path) -> float:
    proc = subprocess.run(
        ["ffmpeg", "-i", str(wav_path), "-af", "ebur128", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.search(r"Integrated loudness:[\s\S]*?I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", proc.stderr)
    if m:
        return float(m.group(1))
    all_m = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", proc.stderr)
    return float(all_m[-1]) if all_m else -16.0


def main():
    p = argparse.ArgumentParser(description="Build VieNeu-TTS VO + dynamic procedural score + full_timing.json from story-script.json")
    p.add_argument("--script", required=True, help="Path to story-script.json")
    p.add_argument("--out-dir", required=True, help="Output audio directory")
    p.add_argument("--scope", default="full", choices=["act1", "full"])
    p.add_argument("--voice", default=DEFAULT_VOICE, help='VieNeu-TTS preset voice name (default: "Đức Trí")')
    p.add_argument("--python", default=None, help="Path to Python interpreter with vieneu installed")
    p.add_argument("--end-hold", type=float, default=2.35, help="Static End-Card hold duration in seconds")
    args = p.parse_args()

    script_path = Path(args.script).resolve()
    out_dir = Path(args.out_dir).resolve()
    cache_dir = out_dir / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    script = json.loads(script_path.read_text(encoding="utf-8"))
    shots = [s for s in script["shots"] if args.scope == "full" or s["actId"] == "act1"]
    if not shots:
        raise SystemExit(f"ERROR: No shots matched scope={args.scope}")

    vslug = voice_slug(args.voice)
    pending = []
    target_map = {}
    cached_flags = {}
    for s in shots:
        sid = s["shotId"]
        target = cache_dir / f"{sid}_{vslug}_raw.wav"
        target_map[sid] = target
        if target.exists() and target.stat().st_size > 12000:
            print(f"  cached: {target.name}", flush=True)
            cached_flags[sid] = True
        else:
            cached_flags[sid] = False
            pending.append({"shotId": sid, "text": s["ttsText"], "out": str(target)})

    if pending:
        py_bin = resolve_vieneu_python(args.python)
        synthesize_missing_vieneu_wavs(py_bin, pending, args.voice)

    clips = {}
    clip_meta = []
    models_used = set()
    for s in shots:
        sid = s["shotId"]
        raw = target_map[sid]
        mdl = "cached" if cached_flags[sid] else DEFAULT_MODEL_LABEL
        models_used.add(mdl)
        arr = load_trimmed(raw)
        clips[sid] = arr
        dur_s = round(len(arr) / SR, 3)
        clip_meta.append({"shotId": sid, "rawWavPath": str(raw), "durationSec": dur_s, "model": mdl})
        print(f"  {sid}: {dur_s:.3f}s", flush=True)

    # Export VO-only check MP3 for mandatory read_file listening audit
    gap_chk = np.zeros(int(0.32 * SR), dtype=np.float32)
    chk_parts = []
    for s in shots:
        chk_parts.append(clips[s["shotId"]])
        chk_parts.append(gap_chk)
    vo_chk_wav = out_dir / "vo-check.wav"
    vo_chk_mp3 = out_dir / "vo-check.mp3"
    wavfile.write(str(vo_chk_wav), SR, (np.clip(np.concatenate(chk_parts), -0.98, 0.98) * 32767.0).astype(np.int16))
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(vo_chk_wav), "-c:a", "libmp3lame", "-q:a", "2", str(vo_chk_mp3)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Build audio-first monotonic timeline
    timing = {"voice": f"{args.voice} (VieNeu-TTS v3 Turbo)", "scope": args.scope, "duration": 0.0, "shots": {}}
    cursor = 0.0
    silence_at = None
    first_warm_at = None

    for idx, s in enumerate(shots):
        sid = s["shotId"]
        cue = s.get("audioCue", "steady_groove")
        dur_vo = len(clips[sid]) / SR
        lead = 0.22 if idx == 0 else (0.18 if cue in ("silence_drop", "empathy_stillness") else 0.14)
        tail = 0.62 if cue == "silence_drop" else (0.55 if cue == "empathy_stillness" else 0.38)
        t_start = round(cursor, 3)
        t_vo = round(t_start + lead, 3)
        t_split = round(t_vo + find_split_pause(clips[sid]), 3)

        entry = {"start": t_start, "vo": t_vo, "split": t_split, "audioCue": cue}
        if cue == "silence_drop":
            entry["silence"] = round(t_start + 0.42, 3)
            entry["click"] = round(t_vo + dur_vo - 0.15, 3)
            if silence_at is None:
                silence_at = entry["silence"]
        if cue in ("warm_reveal", "clean_resolve") and first_warm_at is None:
            first_warm_at = t_start

        if idx == len(shots) - 1:
            t_endcard = round(t_vo + dur_vo + 0.15, 3)
            entry["endcard"] = t_endcard
            t_end = round(t_endcard + args.end_hold, 3)
        else:
            t_end = round(t_vo + dur_vo + tail, 3)

        entry["end"] = t_end
        timing[sid] = entry
        timing["shots"][sid] = entry
        cursor = t_end

    total_dur = cursor
    timing["duration"] = round(total_dur, 3)
    timing_path = out_dir / "full_timing.json"
    timing_path.write_text(json.dumps(timing, indent=2, ensure_ascii=False), encoding="utf-8")

    # Synthesize dynamic stereo score + diegetic SFX
    N = int(math.ceil(total_dur * SR))
    mix_L = np.zeros(N, dtype=np.float32)
    mix_R = np.zeros(N, dtype=np.float32)

    def add_mono(sig, t_sec, gain=1.0, pan=0.0):
        i0 = int(round(t_sec * SR))
        if i0 < 0 or i0 >= N:
            return
        i1 = min(N, i0 + len(sig))
        seg = sig[:i1 - i0] * gain
        mix_L[i0:i1] += seg * math.cos((pan + 1.0) * math.pi / 4.0)
        mix_R[i0:i1] += seg * math.sin((pan + 1.0) * math.pi / 4.0)

    for s in shots:
        sid = s["shotId"]
        add_mono(clips[sid], timing[sid]["vo"], gain=1.14, pan=0.0)

    def pizz_pluck(freq, dur_s=0.30, damp=0.990):
        L = int(dur_s * SR)
        P = max(2, int(round(SR / freq)))
        rng = np.random.default_rng(int(freq * 100))
        buf = np.convolve(rng.uniform(-1, 1, P).astype(np.float32), [0.25, 0.5, 0.25], mode="same")
        out = np.zeros(L, dtype=np.float32)
        for i in range(L):
            v = buf[i % P]
            out[i] = v
            buf[i % P] = damp * 0.5 * (v + buf[(i + 1) % P])
        att = min(L, int(0.004 * SR))
        out[:att] *= np.linspace(0, 1, att)
        return out * np.exp(-np.linspace(0, 5.2, L))

    def warm_chord(freqs, dur_s=3.5, att_s=0.35, rel_s=1.1):
        L = int(dur_s * SR)
        tt = np.arange(L) / SR
        sig = np.zeros(L, dtype=np.float32)
        for f in freqs:
            sig += (0.55 * np.sin(2 * math.pi * f * tt) + 0.16 * np.sin(2 * math.pi * (f * 2.0) * tt) * np.exp(-tt * 0.8)) / len(freqs)
        env = np.ones(L, dtype=np.float32)
        a_n, r_n = min(L // 2, int(att_s * SR)), min(L // 2, int(rel_s * SR))
        if a_n > 1:
            env[:a_n] = np.linspace(0, 1, a_n) ** 1.5
        if r_n > 1:
            env[-r_n:] = np.linspace(1, 0, r_n) ** 1.5
        return sig * env

    def click_sfx(f0=2200, dur_s=0.048):
        L = int(dur_s * SR)
        tt = np.arange(L) / SR
        return (np.sin(2 * math.pi * f0 * tt) * np.exp(-tt * 95) + np.random.default_rng(42).normal(0, 0.2, L) * np.exp(-tt * 140)).astype(np.float32)

    def soft_chime(f0=587.33):
        L = int(0.45 * SR)
        tt = np.arange(L) / SR
        return ((0.7 * np.sin(2 * math.pi * f0 * tt) + 0.3 * np.sin(2 * math.pi * (f0 * 2) * tt)) * np.exp(-tt * 9.0)).astype(np.float32)

    stop_a = (silence_at - 0.06) if silence_at is not None else (first_warm_at or total_dur - 0.4)
    beat = 60.0 / 126.0 / 2.0
    bp = [146.83, 0, 220.0, 174.61, 146.83, 0, 261.63, 220.0]
    hp = [0, 587.33, 0, 523.25, 0, 440.0, 523.25, 0]
    t, step = 0.04, 0
    while t < stop_a:
        if bp[step % 8]:
            add_mono(pizz_pluck(bp[step % 8], 0.30, 0.990), t, 0.075, -0.2)
        if hp[step % 8]:
            add_mono(pizz_pluck(hp[step % 8], 0.20, 0.984), t, 0.042, 0.22)
        t += beat
        step += 1

    palette = [
        [146.83, 220.0, 277.18, 329.63, 369.99],
        [123.47, 220.0, 293.66, 369.99],
        [196.00, 246.94, 293.66, 369.99],
        [110.00, 164.81, 220.0, 293.66, 329.63],
        [146.83, 220.0, 293.66, 369.99, 440.0],
    ]
    c_idx = 0
    for s in shots:
        ent = timing[s["shotId"]]
        cue = ent["audioCue"]
        if cue == "silence_drop" and "click" in ent:
            add_mono(click_sfx(2550, 0.055), ent["click"], 0.32, 0.15)
        elif cue in ("warm_reveal", "empathy_stillness", "clean_resolve"):
            freqs = palette[3] if cue == "empathy_stillness" else palette[c_idx % len(palette)]
            add_mono(warm_chord(freqs, max(1.5, ent["end"] - ent["start"] + 0.35)), ent["start"], 0.105, 0.0)
            if cue == "warm_reveal":
                add_mono(soft_chime(587.33), ent["start"] + 0.04, 0.13, 0.0)
            c_idx += 1
        if "endcard" in ent:
            add_mono(soft_chime(587.33), ent["endcard"], 0.12, 0.0)

    stereo = np.stack([mix_L, mix_R], axis=1)
    peak = float(np.max(np.abs(stereo)))
    if peak > 0.90:
        stereo = np.tanh(stereo / peak * 1.12) * 0.88

    raw_mix = out_dir / "full-audio-raw.wav"
    final_wav = out_dir / "full-audio.wav"
    wavfile.write(str(raw_mix), SR, (stereo * 32767.0).astype(np.int16))
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_mix), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
         "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(final_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    lufs = measure_lufs(final_wav)

    manifest = {
        "meta": {
            "contractName": "voice-audio-contract",
            "contractVersion": "1.0.0",
            "slug": script["meta"]["slug"],
            "scope": args.scope,
            "provider": "vieneu-tts",
            "voice": args.voice,
            "modelsUsed": sorted(models_used),
        },
        "artifacts": {
            "masterWavPath": str(final_wav),
            "voCheckMp3Path": str(vo_chk_mp3),
            "timingJsonPath": str(timing_path),
        },
        "clips": clip_meta,
        "loudness": {"integratedLufs": lufs, "targetLufs": -16.0},
        "listeningAudit": {"listeningAuditPassed": False, "notes": "PENDING: listen to vo-check.mp3 via read_file and set true"},
    }
    manifest_path = out_dir / "audio.manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"SUCCESS: {final_wav} ({total_dur:.2f}s, {lufs:.1f} LUFS)")
    print(f"NEXT STEP: Inspect {vo_chk_mp3} via read_file, then set listeningAuditPassed=true in {manifest_path}")


if __name__ == "__main__":
    main()
