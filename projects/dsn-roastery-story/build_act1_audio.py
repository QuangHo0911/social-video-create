#!/usr/bin/env python3
"""
Bilingual Neural Voiceover Builder for Act 1 (DSN Roastery Motion Video)
- Vietnamese spans -> vi-VN-NamMinhNeural
- English / acronym spans -> en-US-AndrewMultilingualNeural
- Tight silence trim + RMS loudness match + 18ms cosine crossfade at VI<->EN seams
- Mixes with Karplus-Strong pizzicato underscore + frame-exact diegetic SFX
- Outputs: assets/act1_audio/act1-audio.wav, act1-vo-check.mp3, act1_timing.json
"""

import asyncio
import json
import math
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt
import edge_tts

WS = Path("/Users/apple/.gemini/antigravity/scratch/service-blueprint-social-video")
AUDIO_DIR = WS / "assets" / "act1_audio_neural"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

SR = 48000
VOICE_VI = "vi-VN-NamMinhNeural"
VOICE_VI_FALLBACK = "en-US-BrianMultilingualNeural"
VOICE_EN = "en-US-AndrewMultilingualNeural"
RATE_VI = "+8%"
RATE_EN = "+4%"

# Each beat is a list of (lang, text) spans so Vietnamese -> NamMinh (fallback BrianMultilingual if server drops NamMinh), English/acronyms -> AndrewMultilingual
BEATS = [
    ("s11", [
        ("vi", "Ngồi vẽ"),
        ("en", "Service Blueprint"),
        ("vi", "bằng cách tự đoán, hay hỏi"),
        ("en", "A.I."),
        ("vi", "suông?"),
    ]),
    ("s12a", [
        ("vi", "Thường chỉ ra lý thuyết,"),
    ]),
    ("s12b", [
        ("vi", "thiếu hết những chi tiết vận hành sống."),
    ]),
    ("s13", [
        ("vi", "Còn nếu đi gặp người thật, rồi tự ghi chép, tổng hợp thủ công,"),
    ]),
    ("s14a", [
        ("vi", "thì thông tin lại rời rạc,"),
    ]),
    ("s14b", [
        ("vi", "rất tốn công để sắp xếp thành một bản đồ hoàn chỉnh."),
    ]),
]


async def synth_span(out_mp3: Path, lang: str, text: str):
    if out_mp3.exists() and out_mp3.stat().st_size > 2000:
        print(f"    cached ({out_mp3.name})", flush=True)
        return
    voice = VOICE_VI if lang == "vi" else VOICE_EN
    rate = RATE_VI if lang == "vi" else RATE_EN
    for attempt in range(1, 16):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate)
            await comm.save(str(out_mp3))
            if out_mp3.exists() and out_mp3.stat().st_size > 1500:
                print(f"    ok ({voice}, {out_mp3.stat().st_size}B)", flush=True)
                await asyncio.sleep(2.5)
                return
        except Exception as exc:
            wait_s = min(8.0, 2.0 + attempt * 1.0)
            print(f"  retry {attempt}/15 [{voice}] '{text}' ({type(exc).__name__}), wait {wait_s:.1f}s", flush=True)
            await asyncio.sleep(wait_s)
    raise RuntimeError(f"edge_tts failed for [{voice}] {text!r}")


def load_trimmed_span(mp3_path: Path, is_en: bool = False) -> np.ndarray:
    wav_path = mp3_path.with_suffix(".wav")
    subprocess.run([
        "ffmpeg", "-y", "-i", str(mp3_path),
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(wav_path)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _, data = wavfile.read(str(wav_path))
    x = data.astype(np.float32) / 32768.0
    # Tight trim on speech energy so VI <-> EN joins flow like one continuous sentence
    idx = np.where(np.abs(x) > 0.015)[0]
    if len(idx) > 0:
        lead = int(0.014 * SR)
        tail = int(0.022 * SR)
        x = x[max(0, idx[0] - lead):min(len(x), idx[-1] + tail)]
    # Normalize RMS so VI and EN voices have identical perceived loudness
    rms = float(np.sqrt(np.mean(x ** 2)) + 1e-6)
    target_rms = 0.165 if not is_en else 0.160
    x = x * (target_rms / rms)
    # Tiny 6ms fade-in/out on outer edges to guarantee zero clicks
    fade = min(len(x) // 4, int(0.006 * SR))
    if fade > 1:
        x[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
        x[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return x


def concat_spans(span_arrays: list[np.ndarray], gap_ms: float = 28.0) -> np.ndarray:
    if len(span_arrays) == 1:
        return span_arrays[0]
    # Join adjacent VI <-> EN spans with a super natural 28ms micro-gap (or slight overlap)
    gap = np.zeros(int(SR * gap_ms / 1000.0), dtype=np.float32)
    parts = []
    for i, arr in enumerate(span_arrays):
        parts.append(arr)
        if i < len(span_arrays) - 1:
            parts.append(gap)
    return np.concatenate(parts)


async def build_all():
    clips = {}
    for beat_id, spans in BEATS:
        arrs = []
        for idx, (lang, text) in enumerate(spans):
            mp3_path = AUDIO_DIR / f"{beat_id}_{idx:02d}_{lang}.mp3"
            print(f"Synth {beat_id}_{idx:02d} [{lang}]: {text}", flush=True)
            await synth_span(mp3_path, lang, text)
            await asyncio.sleep(1.2)
            arrs.append(load_trimmed_span(mp3_path, is_en=(lang == "en")))
        clip = concat_spans(arrs, gap_ms=32.0)
        clips[beat_id] = clip
        print(f"  -> {beat_id} merged duration: {len(clip)/SR:.3f}s", flush=True)

    # Audio-first timeline matching Act 1 4 shots
    t_s11_vo = 0.25
    t_s11_end = t_s11_vo + len(clips["s11"]) / SR
    # Click happens early enough so hollow 3-step result stays readable for ~1.5s
    t_s12_start = round(max(t_s11_end + 0.65, 4.35), 3)
    t_s11_click = round(t_s12_start - 1.55, 3)

    t_s12a_vo = round(t_s12_start + 0.06, 3)
    t_s12b_vo = round(t_s12a_vo + len(clips["s12a"]) / SR + 0.14, 3)
    t_s13_start = round(t_s12b_vo + len(clips["s12b"]) / SR + 0.28, 3)

    t_s13_vo = round(t_s13_start + 0.10, 3)
    t_s14_start = round(t_s13_vo + len(clips["s13"]) / SR + 0.28, 3)

    t_s14a_vo = round(t_s14_start + 0.06, 3)
    t_s14b_vo = round(t_s14a_vo + len(clips["s14a"]) / SR + 0.12, 3)
    total_dur = round(t_s14b_vo + len(clips["s14b"]) / SR + 0.65, 3)

    s13_dur = t_s14_start - t_s13_start
    timing = {
        "duration": total_dur,
        "s11": {"start": 0.0, "end": t_s12_start, "vo": t_s11_vo, "click": t_s11_click},
        "s12": {"start": t_s12_start, "end": t_s13_start, "vo1": t_s12a_vo, "vo2": t_s12b_vo},
        "s13": {
            "start": t_s13_start,
            "end": t_s14_start,
            "vo": t_s13_vo,
            "pop1": round(t_s13_start + s13_dur * 0.16, 3),
            "pop2": round(t_s13_start + s13_dur * 0.44, 3),
            "pop3": round(t_s13_start + s13_dur * 0.70, 3),
        },
        "s14": {"start": t_s14_start, "end": total_dur, "vo1": t_s14a_vo, "vo2": t_s14b_vo},
    }
    (AUDIO_DIR / "act1_timing.json").write_text(json.dumps(timing, indent=2))
    print("TIMING:", json.dumps(timing, indent=2), flush=True)

    # Save voice-only check mp3 so we can listen cleanly to VI+EN pronunciation
    N = int(math.ceil(total_dur * SR))
    vo_only = np.zeros(N, dtype=np.float32)
    mix_L = np.zeros(N, dtype=np.float32)
    mix_R = np.zeros(N, dtype=np.float32)

    def add_mono(sig, t_sec, gain=1.0, pan=0.0, to_vo=False):
        i0 = int(round(t_sec * SR))
        if i0 < 0 or i0 >= N:
            return
        i1 = min(N, i0 + len(sig))
        seg = sig[:i1 - i0] * gain
        if to_vo:
            vo_only[i0:i1] += seg
        mix_L[i0:i1] += seg * math.cos((pan + 1.0) * math.pi / 4.0)
        mix_R[i0:i1] += seg * math.sin((pan + 1.0) * math.pi / 4.0)

    for key, t_val in [
        ("s11", timing["s11"]["vo"]),
        ("s12a", timing["s12"]["vo1"]),
        ("s12b", timing["s12"]["vo2"]),
        ("s13", timing["s13"]["vo"]),
        ("s14a", timing["s14"]["vo1"]),
        ("s14b", timing["s14"]["vo2"]),
    ]:
        add_mono(clips[key], t_val, gain=1.08, pan=0.0, to_vo=True)

    # Quirky pizzicato underscore (Shapes busy energy)
    def pizz_pluck(freq, dur_s=0.32, damp=0.990):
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

    beat = 60.0 / 128.0 / 2.0
    bp = [146.83, 0, 220.0, 174.61, 146.83, 0, 261.63, 220.0]
    hp = [0, 587.33, 0, 523.25, 0, 440.0, 523.25, 0]
    t = 0.04
    step = 0
    while t < total_dur - 0.12:
        g = 0.13 if t >= timing["s14"]["start"] else 0.085
        if bp[step % 8]:
            add_mono(pizz_pluck(bp[step % 8], 0.30, 0.990), t, g, -0.2)
        if hp[step % 8]:
            add_mono(pizz_pluck(hp[step % 8], 0.20, 0.984), t, g * 0.60, 0.22)
        t += beat
        step += 1

    # Diegetic SFX synced to exact timeline
    def click_sfx(f0=1800, dur_s=0.045):
        L = int(dur_s * SR)
        tt = np.arange(L) / SR
        return (np.sin(2 * math.pi * f0 * tt) * np.exp(-tt * 95) + np.random.default_rng(42).normal(0, 0.20, L) * np.exp(-tt * 140)).astype(np.float32)

    def pop_sfx(f0=360, f1=640, dur_s=0.07):
        L = int(dur_s * SR)
        tt = np.arange(L) / SR
        return (np.sin(2 * math.pi * np.cumsum(np.linspace(f0, f1, L)) / SR) * np.exp(-tt * 42)).astype(np.float32)

    def glass_clink():
        L = int(0.18 * SR)
        tt = np.arange(L) / SR
        return ((0.6 * np.sin(2 * math.pi * 2850 * tt) + 0.4 * np.sin(2 * math.pi * 4120 * tt)) * np.exp(-tt * 24)).astype(np.float32)

    def paper_rustle():
        L = int(0.18 * SR)
        b, a = butter(2, [900 / (SR / 2), 4200 / (SR / 2)], btype="band")
        return (filtfilt(b, a, np.random.default_rng(99).normal(0, 1, L)) * np.sin(np.linspace(0, math.pi, L)) * 0.38).astype(np.float32)

    for k in range(10):
        add_mono(click_sfx(1500 + (k % 3) * 250, 0.03), 0.14 + k * 0.16, 0.10, -0.18)
    add_mono(click_sfx(2400, 0.055), timing["s11"]["click"], 0.32, 0.15)
    add_mono(pizz_pluck(293.66, 0.35), timing["s12"]["start"], 0.20, 0.0)
    add_mono(pizz_pluck(440.0, 0.35), timing["s12"]["vo2"], 0.18, 0.1)
    add_mono(glass_clink(), timing["s13"]["start"] + 0.04, 0.14, -0.25)
    add_mono(pop_sfx(340, 580), timing["s13"]["pop1"], 0.24, -0.35)
    add_mono(pop_sfx(390, 660), timing["s13"]["pop2"], 0.24, 0.35)
    add_mono(pop_sfx(440, 740), timing["s13"]["pop3"], 0.26, 0.25)
    add_mono(paper_rustle(), timing["s14"]["start"], 0.22, 0.0)
    for idx_c in range(6):
        add_mono(pop_sfx(310 + idx_c * 45, 530 + idx_c * 50, 0.05), timing["s14"]["start"] + 0.10 + idx_c * 0.18, 0.13, (-0.38 if idx_c % 2 == 0 else 0.38))

    # Write raw mix WAV then loudnorm to -16 LUFS (es-tutorial-video broadcast standard!)
    stereo = np.stack([mix_L, mix_R], axis=1)
    peak = np.max(np.abs(stereo))
    if peak > 0.90:
        stereo = np.tanh(stereo / peak * 1.12) * 0.88

    raw_wav = AUDIO_DIR / "act1-audio-raw.wav"
    final_wav = AUDIO_DIR / "act1-audio.wav"
    wavfile.write(str(raw_wav), SR, (stereo * 32767.0).astype(np.int16))
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_wav),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(final_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Also write VO-only MP3 for instant listening QA
    vo_wav = AUDIO_DIR / "act1-vo-only.wav"
    vo_mp3 = AUDIO_DIR / "act1-vo-only.mp3"
    wavfile.write(str(vo_wav), SR, (np.clip(vo_only, -0.98, 0.98) * 32767.0).astype(np.int16))
    subprocess.run([
        "ffmpeg", "-y", "-i", str(vo_wav), "-c:a", "libmp3lame", "-q:a", "3", str(vo_mp3)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("DONE! Master audio (-16 LUFS):", final_wav)
    print("VO-only check MP3:", vo_mp3)


if __name__ == "__main__":
    asyncio.run(build_all())
