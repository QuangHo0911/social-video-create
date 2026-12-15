#!/usr/bin/env python3
"""
Gemini TTS (Voice: Bodi) Voiceover & Audio Mix Builder for Act 1
- Uses `/Users/apple/.local/bin/gemini-api tts -v Bodi` (single natural bilingual VI+EN voice!)
- 4 natural shot-level clips (s11, s12, s13, s14) so prosody & intonation stay fluid
- Automatically detects internal beat pauses inside s12 and s14 to trigger Line 2 kinetic type
- Mixes Bodi VO + Karplus-Strong pizzicato underscore + frame-exact diegetic SFX -> -16 LUFS
"""

import json
import math
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

WS = Path("/Users/apple/.gemini/antigravity/scratch/service-blueprint-social-video")
AUDIO_DIR = WS / "assets" / "act1_audio_bodi"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

GEMINI_CLI = "/Users/apple/.local/bin/gemini-api"
VOICE = "Bodi"
SR = 48000

STYLE = (
    "Speak naturally in Vietnamese like a thoughtful product designer telling a real work story "
    "to a friend over coffee: warm, grounded, conversational, clear pacing with crisp natural pauses "
    "at commas and dashes (never robotic or news-anchor). Pronounce English terms like Service Blueprint "
    "and AI in natural English smoothly within the same voice."
)

SHOTS = [
    ("s11", "Ngồi vẽ Service Blueprint bằng cách tự đoán, hay hỏi A.I. suông?",
     STYLE + " Pronounce 'A.I.' strictly in English as 'ay-eye' (the English letters A and I), NOT Vietnamese 'a-y'. Slight questioning, wry tone at the end."),
    ("s12", "Thường chỉ ra lý thuyết — thiếu hết những chi tiết vận hành sống.",
     STYLE + " Clear short pause at the dash, emphasizing 'lý thuyết' and 'vận hành sống'."),
    ("s13", "Còn nếu đi gặp người thật, rồi tự ghi chép, tổng hợp thủ công...",
     STYLE + " Conversational contrast, trailing thoughtfully at the end."),
    ("s14", "Thì thông tin lại rời rạc — rất tốn công để sắp xếp thành một bản đồ hoàn chỉnh.",
     STYLE + " Clear short pause after 'rời rạc', grounded and candid finish."),
]


def run_gemini_tts(shot_id: str, text: str, style: str) -> Path:
    raw_wav = AUDIO_DIR / f"{shot_id}_bodi_raw.wav"
    if raw_wav.exists() and raw_wav.stat().st_size > 12000:
        print(f"  cached {raw_wav.name}", flush=True)
        return raw_wav
    cmd = [
        GEMINI_CLI, "tts", text,
        "-v", VOICE,
        "--style", style,
        "--out", str(raw_wav),
    ]
    print(f"Generating {shot_id} with Bodi...", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"gemini-api tts failed ({shot_id}):\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    print(f"  -> {res.stdout.strip()} ({raw_wav.stat().st_size} bytes)", flush=True)
    return raw_wav


def load_trimmed_wav(raw_wav: Path) -> np.ndarray:
    conv = raw_wav.with_name(raw_wav.stem + "_48k.wav")
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_wav),
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(conv)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _, d = wavfile.read(str(conv))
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


def find_split_pause(x: np.ndarray, lo_frac=0.22, hi_frac=0.58) -> float:
    """Find the quietest internal pause between lo_frac and hi_frac of clip duration (for Line 2 trigger)."""
    win = int(0.04 * SR)
    hop = int(0.01 * SR)
    n_frames = max(1, (len(x) - win) // hop)
    energies = np.array([np.sqrt(np.mean(x[i*hop:i*hop+win]**2)) for i in range(n_frames)])
    i0 = int(n_frames * lo_frac)
    i1 = max(i0 + 1, int(n_frames * hi_frac))
    # Find quietest window in search band, then jump forward to speech re-onset
    min_i = i0 + int(np.argmin(energies[i0:i1]))
    onset_i = min_i
    thresh = max(0.025, float(np.percentile(energies, 25)))
    for k in range(min_i, min(n_frames, min_i + 60)):
        if energies[k] > thresh:
            onset_i = k
            break
    return round((onset_i * hop) / SR, 3)


def main():
    # Quick auth check
    who = subprocess.run([GEMINI_CLI, "whoami"], capture_output=True, text=True)
    print(who.stdout.strip(), flush=True)

    clips = {}
    for sid, text, style in SHOTS:
        raw = run_gemini_tts(sid, text, style)
        clips[sid] = load_trimmed_wav(raw)
        print(f"  {sid} trimmed duration: {len(clips[sid])/SR:.3f}s", flush=True)

    # Detect exact Line 2 onset inside s12 ("thiếu hết...") and s14 ("rất tốn công...")
    s12_split = find_split_pause(clips["s12"], 0.22, 0.55)
    s14_split = find_split_pause(clips["s14"], 0.20, 0.52)
    print(f"Detected internal pauses -> s12 Line2 @ +{s12_split:.3f}s, s14 Line2 @ +{s14_split:.3f}s", flush=True)

    # Audio-first timeline layout
    t_s11_vo = 0.25
    t_s11_end = t_s11_vo + len(clips["s11"]) / SR
    t_s12_start = round(max(t_s11_end + 0.65, 4.35), 3)
    t_s11_click = round(t_s12_start - 1.55, 3)

    t_s12_vo = round(t_s12_start + 0.08, 3)
    t_s12_vo2 = round(t_s12_vo + s12_split, 3)
    t_s13_start = round(t_s12_vo + len(clips["s12"]) / SR + 0.32, 3)

    t_s13_vo = round(t_s13_start + 0.12, 3)
    t_s14_start = round(t_s13_vo + len(clips["s13"]) / SR + 0.28, 3)

    t_s14_vo = round(t_s14_start + 0.08, 3)
    t_s14_vo2 = round(t_s14_vo + s14_split, 3)
    total_dur = round(t_s14_vo + len(clips["s14"]) / SR + 0.68, 3)

    s13_dur = t_s14_start - t_s13_start
    timing = {
        "voice": VOICE,
        "duration": total_dur,
        "s11": {"start": 0.0, "end": t_s12_start, "vo": t_s11_vo, "click": t_s11_click},
        "s12": {"start": t_s12_start, "end": t_s13_start, "vo1": t_s12_vo, "vo2": t_s12_vo2},
        "s13": {
            "start": t_s13_start,
            "end": t_s14_start,
            "vo": t_s13_vo,
            "pop1": round(t_s13_start + s13_dur * 0.16, 3),
            "pop2": round(t_s13_start + s13_dur * 0.44, 3),
            "pop3": round(t_s13_start + s13_dur * 0.70, 3),
        },
        "s14": {"start": t_s14_start, "end": total_dur, "vo1": t_s14_vo, "vo2": t_s14_vo2},
    }
    (AUDIO_DIR / "act1_timing.json").write_text(json.dumps(timing, indent=2))
    print("TIMING:", json.dumps(timing, indent=2), flush=True)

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

    for sid, tv in [
        ("s11", timing["s11"]["vo"]),
        ("s12", timing["s12"]["vo1"]),
        ("s13", timing["s13"]["vo"]),
        ("s14", timing["s14"]["vo1"]),
    ]:
        add_mono(clips[sid], tv, gain=1.12, pan=0.0, to_vo=True)

    # Quirky pizzicato underscore (subtle under intimate Bodi voice!)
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

    beat = 60.0 / 126.0 / 2.0
    bp = [146.83, 0, 220.0, 174.61, 146.83, 0, 261.63, 220.0]
    hp = [0, 587.33, 0, 523.25, 0, 440.0, 523.25, 0]
    t = 0.04
    step = 0
    while t < total_dur - 0.12:
        g = 0.11 if t >= timing["s14"]["start"] else 0.072
        if bp[step % 8]:
            add_mono(pizz_pluck(bp[step % 8], 0.30, 0.990), t, g, -0.2)
        if hp[step % 8]:
            add_mono(pizz_pluck(hp[step % 8], 0.20, 0.984), t, g * 0.58, 0.22)
        t += beat
        step += 1

    # Tactile Diegetic SFX synced to Bodi's exact timeline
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
        return (filtfilt(b, a, np.random.default_rng(99).normal(0, 1, L)) * np.sin(np.linspace(0, math.pi, L)) * 0.36).astype(np.float32)

    for k in range(10):
        add_mono(click_sfx(1500 + (k % 3) * 250, 0.03), 0.14 + k * 0.16, 0.09, -0.18)
    add_mono(click_sfx(2400, 0.055), timing["s11"]["click"], 0.30, 0.15)
    add_mono(pizz_pluck(293.66, 0.35), timing["s12"]["start"], 0.18, 0.0)
    add_mono(pizz_pluck(440.0, 0.35), timing["s12"]["vo2"], 0.16, 0.1)
    add_mono(glass_clink(), timing["s13"]["start"] + 0.04, 0.13, -0.25)
    add_mono(pop_sfx(340, 580), timing["s13"]["pop1"], 0.22, -0.35)
    add_mono(pop_sfx(390, 660), timing["s13"]["pop2"], 0.22, 0.35)
    add_mono(pop_sfx(440, 740), timing["s13"]["pop3"], 0.24, 0.25)
    add_mono(paper_rustle(), timing["s14"]["start"], 0.20, 0.0)
    for idx_c in range(6):
        add_mono(pop_sfx(310 + idx_c * 45, 530 + idx_c * 50, 0.05), timing["s14"]["start"] + 0.10 + idx_c * 0.18, 0.12, (-0.38 if idx_c % 2 == 0 else 0.38))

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

    vo_wav = AUDIO_DIR / "act1-bodi-vo-only.wav"
    vo_mp3 = AUDIO_DIR / "act1-bodi-vo-only.mp3"
    wavfile.write(str(vo_wav), SR, (np.clip(vo_only, -0.98, 0.98) * 32767.0).astype(np.int16))
    subprocess.run([
        "ffmpeg", "-y", "-i", str(vo_wav), "-c:a", "libmp3lame", "-q:a", "2", str(vo_mp3)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("SUCCESS! Bodi master audio (-16 LUFS):", final_wav)
    print("Bodi VO-only check:", vo_mp3)


if __name__ == "__main__":
    main()
