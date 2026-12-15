#!/usr/bin/env python3
"""
Full 3-Act (11-Shot) Bodi Voiceover & Dynamic Score Builder for DSN Roastery Story Video
- Reuses verified Act 1 Bodi raw WAVs (s11..s14)
- Generates Act 2 (s21..s24) & Act 3 (s31..s33) via `gemini-api tts -v Bodi`
- Builds dynamic 3-act score:
    Act 1: Quirky rhythmic pizzicato pulse
    S2.1 : Warm steady groove under QC Voice-Note pill
    S2.2 : Phương án A — rapid converge hits -> HARD SILENCE DROP -> single crisp click
    S2.3-S2.4 : Warm resolving major pad + subtle pluck on live blueprint reveal
    S3.1-S3.2 : Intimate warm low chords for Back Office Empathy (Line of Visibility)
    S3.3 : Clean resolving final chord + peaceful fade over 2.5s End-Card hold
- Normalizes final stereo mix to -16 LUFS (broadcast standard)
"""

import json
import math
import shutil
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

WS = Path("/Users/apple/.gemini/antigravity/scratch/service-blueprint-social-video")
ACT1_BODI = WS / "assets" / "act1_audio_bodi"
FULL_DIR = WS / "assets" / "full_audio_bodi"
FULL_DIR.mkdir(parents=True, exist_ok=True)

GEMINI_CLI = "/Users/apple/.local/bin/gemini-api"
VOICE = "Bodi"
SR = 48000

BASE_STYLE = (
    "Speak naturally in Vietnamese like a thoughtful product designer telling a real work story "
    "to a friend over coffee: warm, grounded, conversational, clear pacing with natural breathing pauses "
    "(never robotic or news-anchor). Pronounce all English words and acronyms cleanly in natural English "
    "within the same warm voice."
)

# Shots 1..4 reuse verified Act 1 Bodi WAVs; Shots 5..11 generated fresh with Bodi
SHOTS = [
    ("s11", "Ngồi vẽ Service Blueprint bằng cách tự đoán, hay hỏi A.I. suông?",
     BASE_STYLE + " Pronounce 'A.I.' strictly in English as 'ay-eye'."),
    ("s12", "Thường chỉ ra lý thuyết — thiếu hết những chi tiết vận hành sống.",
     BASE_STYLE),
    ("s13", "Còn nếu đi gặp người thật, rồi tự ghi chép, tổng hợp thủ công...",
     BASE_STYLE),
    ("s14", "Thì thông tin lại rời rạc — rất tốn công để sắp xếp thành một bản đồ hoàn chỉnh.",
     BASE_STYLE),
    # ACT 2
    ("s21", "Hôm trước mình xử lý cả hai đầu theo cách khác: đi gặp trực tiếp một bạn làm Q.C. ở một nhà rang cà phê B2B để nghe kể chuyện vận hành thật.",
     BASE_STYLE + " Pronounce 'Q.C.' strictly in English as 'kyoo-see' and 'B2B' strictly in English as 'bee-to-bee' (NOT Vietnamese 'bê hai bê'). Warm, curious storytelling tone."),
    ("s22", "Rồi thay vì ngồi sắp xếp thủ công, mình đưa toàn bộ thông tin capture được vào skill service-blueprint-brainstorm.",
     BASE_STYLE + " Pronounce 'capture', 'skill', and 'service-blueprint-brainstorm' cleanly in English. Crisp, decisive transition tone."),
    ("s23", "Chỉ từ một buổi trò chuyện, mọi thứ được hệ thống lại thành một bản Service Blueprint tương tác hoàn chỉnh: 7 giai đoạn, 5 tầng vận hành, 6 vai trò và 32 hạng mục.",
     BASE_STYLE + " Pronounce 'Service Blueprint' in natural English. Clear, satisfied rhythmic delivery on the 4 numbers."),
    ("s24", "Giữ nguyên những chi tiết rất đời — như 24 giờ nghỉ sau rang trước khi đo màu Agtron và cupping, hay ngưỡng hao hụt tối đa 20 phần trăm.",
     BASE_STYLE + " Pronounce 'Agtron' and 'cupping' cleanly in English. Clear slight pause before 'hay ngưỡng hao hụt'."),
    # ACT 3
    ("s31", "S.L.A. giao hàng tối đa 3 ngày đã tính khoảng 30 phần trăm buffer — và chỉ rõ luôn cả những chỗ còn thiếu dữ liệu để đi hỏi tiếp.",
     BASE_STYLE + " Pronounce 'S.L.A.' strictly in English as 'es-el-ay' and 'buffer' in English. Candid, honest tone."),
    ("s32", "Và nhờ nhìn thấy rõ toàn bộ phần vận hành bên dưới Line of Visibility như vậy, mình mới thật sự đồng cảm được với công việc thầm lặng của những người làm Back Office.",
     BASE_STYLE + " Pronounce 'Line of Visibility' and 'Back Office' cleanly in English. Slightly slower, warmer, genuinely empathetic tone."),
    ("s33", "Làm Service Blueprint hiệu quả nhất không phải là chọn giữa đi gặp người thật hay dùng A.I. — mà là ra ngoài nói chuyện để lấy dữ liệu sống, rồi để công cụ thay mình xử lý phần tổng hợp thủ công thành bức tranh toàn cảnh.",
     BASE_STYLE + " Pronounce 'Service Blueprint' and 'A.I.' (English 'ay-eye', NOT Vietnamese 'a-y') cleanly in English. Calm, confident, resonant closing delivery."),
]


def ensure_bodi_wav(sid: str, text: str, style: str) -> Path:
    target = FULL_DIR / f"{sid}_bodi_raw.wav"
    # Reuse verified Act 1 Bodi clips automatically
    act1_src = ACT1_BODI / f"{sid}_bodi_raw.wav"
    if not target.exists() and act1_src.exists() and act1_src.stat().st_size > 12000:
        shutil.copy2(act1_src, target)
        print(f"  reused verified Act 1 clip: {target.name}", flush=True)
        return target
    if target.exists() and target.stat().st_size > 12000:
        print(f"  cached: {target.name}", flush=True)
        return target

    print(f"Generating {sid} via gemini-api tts -m gemini-3.8-flash-lite-tts -v {VOICE}...", flush=True)
    res = subprocess.run([
        GEMINI_CLI, "tts", text,
        "-m", "gemini-3.8-flash-lite-tts",
        "-v", VOICE,
        "--style", style,
        "--out", str(target),
    ], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"gemini-api tts failed ({sid}):\n{res.stdout}\n{res.stderr}")
    print(f"  -> {target.name} ({target.stat().st_size} bytes)", flush=True)
    return target


def load_trimmed(raw_wav: Path) -> np.ndarray:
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


def find_split_pause(x: np.ndarray, lo_frac=0.22, hi_frac=0.62) -> float:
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


def main():
    clips = {}
    for sid, text, style in SHOTS:
        raw = ensure_bodi_wav(sid, text, style)
        clips[sid] = load_trimmed(raw)
        print(f"  {sid}: {len(clips[sid])/SR:.3f}s", flush=True)

    # Save Act 2 + Act 3 VO-only check file so we can listen & verify every word
    act23_parts = []
    gap_chk = np.zeros(int(0.35 * SR), dtype=np.float32)
    for sid in ["s21", "s22", "s23", "s24", "s31", "s32", "s33"]:
        act23_parts.append(clips[sid])
        act23_parts.append(gap_chk)
    act23_wav = FULL_DIR / "act23-bodi-check.wav"
    act23_mp3 = FULL_DIR / "act23-bodi-check.mp3"
    wavfile.write(str(act23_wav), SR, (np.clip(np.concatenate(act23_parts), -0.98, 0.98) * 32767.0).astype(np.int16))
    subprocess.run(["ffmpeg", "-y", "-i", str(act23_wav), "-c:a", "libmp3lame", "-q:a", "2", str(act23_mp3)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Detect internal pauses for mid-shot animations
    s12_split = find_split_pause(clips["s12"], 0.22, 0.55)
    s14_split = find_split_pause(clips["s14"], 0.20, 0.52)
    s24_split = find_split_pause(clips["s24"], 0.55, 0.80)
    s31_split = find_split_pause(clips["s31"], 0.40, 0.68)
    s33_split = find_split_pause(clips["s33"], 0.42, 0.68)

    # Audio-first full timeline across all 11 shots
    t_s11_vo = 0.25
    t_s12_start = round(max(t_s11_vo + len(clips["s11"]) / SR + 0.65, 4.35), 3)
    t_s11_click = round(t_s12_start - 1.55, 3)

    t_s12_vo = round(t_s12_start + 0.08, 3)
    t_s12_vo2 = round(t_s12_vo + s12_split, 3)
    t_s13_start = round(t_s12_vo + len(clips["s12"]) / SR + 0.30, 3)

    t_s13_vo = round(t_s13_start + 0.12, 3)
    t_s14_start = round(t_s13_vo + len(clips["s13"]) / SR + 0.26, 3)
    s13_dur = t_s14_start - t_s13_start

    t_s14_vo = round(t_s14_start + 0.08, 3)
    t_s14_vo2 = round(t_s14_vo + s14_split, 3)
    t_s21_start = round(t_s14_vo + len(clips["s14"]) / SR + 0.42, 3)

    # ACT 2
    t_s21_vo = round(t_s21_start + 0.18, 3)
    t_s22_start = round(t_s21_vo + len(clips["s21"]) / SR + 0.35, 3)

    # S2.2: Phương án A — 0.45s rapid collapse -> HARD SILENCE DROP -> VO + Skill click at tail!
    t_s22_silence = round(t_s22_start + 0.42, 3)
    t_s22_vo = round(t_s22_start + 0.18, 3)
    t_s22_end_vo = t_s22_vo + len(clips["s22"]) / SR
    t_s22_click = round(t_s22_end_vo - 0.15, 3)
    t_s23_start = round(t_s22_end_vo + 0.62, 3)

    t_s23_vo = round(t_s23_start + 0.15, 3)
    t_s24_start = round(t_s23_vo + len(clips["s23"]) / SR + 0.40, 3)

    t_s24_vo = round(t_s24_start + 0.15, 3)
    t_s24_c2 = round(t_s24_vo + s24_split, 3)
    t_s31_start = round(t_s24_vo + len(clips["s24"]) / SR + 0.50, 3)

    # ACT 3
    t_s31_vo = round(t_s31_start + 0.14, 3)
    t_s31_gap = round(t_s31_vo + s31_split, 3)
    t_s32_start = round(t_s31_vo + len(clips["s31"]) / SR + 0.42, 3)

    t_s32_vo = round(t_s32_start + 0.22, 3)
    t_s33_start = round(t_s32_vo + len(clips["s32"]) / SR + 0.65, 3)

    t_s33_vo = round(t_s33_start + 0.18, 3)
    t_s33_p2 = round(t_s33_vo + s33_split, 3)
    t_s33_endcard = round(t_s33_vo + len(clips["s33"]) / SR + 0.15, 3)
    total_dur = round(t_s33_endcard + 2.35, 3)  # clean 2.35s static End-Card hold

    timing = {
        "voice": VOICE,
        "duration": total_dur,
        "s11": {"start": 0.0, "end": t_s12_start, "vo": t_s11_vo, "click": t_s11_click},
        "s12": {"start": t_s12_start, "end": t_s13_start, "vo1": t_s12_vo, "vo2": t_s12_vo2},
        "s13": {
            "start": t_s13_start, "end": t_s14_start, "vo": t_s13_vo,
            "pop1": round(t_s13_start + s13_dur * 0.16, 3),
            "pop2": round(t_s13_start + s13_dur * 0.44, 3),
            "pop3": round(t_s13_start + s13_dur * 0.70, 3),
        },
        "s14": {"start": t_s14_start, "end": t_s21_start, "vo1": t_s14_vo, "vo2": t_s14_vo2},
        "s21": {"start": t_s21_start, "end": t_s22_start, "vo": t_s21_vo},
        "s22": {"start": t_s22_start, "end": t_s23_start, "vo": t_s22_vo, "silence": t_s22_silence, "click": t_s22_click},
        "s23": {"start": t_s23_start, "end": t_s24_start, "vo": t_s23_vo},
        "s24": {"start": t_s24_start, "end": t_s31_start, "vo": t_s24_vo, "c2": t_s24_c2},
        "s31": {"start": t_s31_start, "end": t_s32_start, "vo": t_s31_vo, "gap": t_s31_gap},
        "s32": {"start": t_s32_start, "end": t_s33_start, "vo": t_s32_vo},
        "s33": {"start": t_s33_start, "end": total_dur, "vo": t_s33_vo, "p2": t_s33_p2, "endcard": t_s33_endcard},
    }
    (FULL_DIR / "full_timing.json").write_text(json.dumps(timing, indent=2))
    print("FULL TIMING:", json.dumps(timing, indent=2), flush=True)

    # ===== Build Dynamic 3-Act Stereo Mix =====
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

    # 1. Place all 11 Bodi VO clips cleanly dead-center
    vo_times = [
        ("s11", timing["s11"]["vo"]), ("s12", timing["s12"]["vo1"]), ("s13", timing["s13"]["vo"]),
        ("s14", timing["s14"]["vo1"]), ("s21", timing["s21"]["vo"]), ("s22", timing["s22"]["vo"]),
        ("s23", timing["s23"]["vo"]), ("s24", timing["s24"]["vo"]), ("s31", timing["s31"]["vo"]),
        ("s32", timing["s32"]["vo"]), ("s33", timing["s33"]["vo"]),
    ]
    for sid, tv in vo_times:
        add_mono(clips[sid], tv, gain=1.14, pan=0.0)

    # 2. Instrument synths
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

    def warm_chord(freqs, dur_s=3.5, att_s=0.25, rel_s=0.8):
        L = int(dur_s * SR)
        tt = np.arange(L) / SR
        sig = np.zeros(L, dtype=np.float32)
        for idx, f in enumerate(freqs):
            sig += (0.55 * np.sin(2 * math.pi * f * tt) + 0.16 * np.sin(2 * math.pi * (f * 2.0) * tt) * np.exp(-tt * 0.8)) / len(freqs)
        env = np.ones(L, dtype=np.float32)
        a_n = min(L // 2, int(att_s * SR))
        r_n = min(L // 2, int(rel_s * SR))
        if a_n > 1:
            env[:a_n] = np.linspace(0, 1, a_n) ** 1.5
        if r_n > 1:
            env[-r_n:] = np.linspace(1, 0, r_n) ** 1.5
        return sig * env

    # Phase A (Act 1 + S2.1 -> hard stop right at S2.2 Silence Drop!): quirky pizzicato ostinato
    beat = 60.0 / 126.0 / 2.0
    bp = [146.83, 0, 220.0, 174.61, 146.83, 0, 261.63, 220.0]
    hp = [0, 587.33, 0, 523.25, 0, 440.0, 523.25, 0]
    t = 0.04
    step = 0
    # Stops sharply at t_s22_silence for the SIGNATURE PHƯƠNG ÁN A SILENCE DROP!
    while t < timing["s22"]["silence"] - 0.06:
        if t >= timing["s21"]["start"]:
            g = 0.068  # slightly warmer/calmer under Roastery interview
        elif t >= timing["s14"]["start"]:
            g = 0.115  # heightened collage tension
        else:
            g = 0.072
        if bp[step % 8]:
            add_mono(pizz_pluck(bp[step % 8], 0.30, 0.990), t, g, -0.2)
        if hp[step % 8]:
            add_mono(pizz_pluck(hp[step % 8], 0.20, 0.984), t, g * 0.56, 0.22)
        t += beat
        step += 1

    # Phase B (S2.3 -> S3.3): Warm resolving chords + gentle hopeful pulse (opens right when Live Blueprint appears!)
    # Dmaj9 -> Bm7 -> Gmaj7 -> Asus4 -> Dmaj9 (cinematic warm editorial resolution)
    chord_prog = [
        (timing["s23"]["start"], timing["s24"]["start"] - timing["s23"]["start"] + 0.4, [146.83, 220.0, 277.18, 329.63, 369.99], 0.11),
        (timing["s24"]["start"], timing["s31"]["start"] - timing["s24"]["start"] + 0.4, [123.47, 220.0, 293.66, 369.99], 0.095),
        (timing["s31"]["start"], timing["s32"]["start"] - timing["s31"]["start"] + 0.4, [196.0, 246.94, 293.66, 369.99], 0.095),
        # S3.2 Back Office Empathy: deeper, warmer, slower harmonic embrace
        (timing["s32"]["start"], timing["s33"]["start"] - timing["s32"]["start"] + 0.5, [110.0, 164.81, 220.0, 293.66, 329.63], 0.105),
        # S3.3 Resolution & End-card: clean resolving D major 9 chord fading peacefully to 0
        (timing["s33"]["start"], total_dur - timing["s33"]["start"] - 0.1, [146.83, 220.0, 293.66, 369.99, 440.0], 0.115),
    ]
    for ts, dur_c, freqs, gain_c in chord_prog:
        add_mono(warm_chord(freqs, max(1.5, dur_c), att_s=0.35, rel_s=1.2), ts, gain=gain_c, pan=0.0)

    # Gentle warm upper-register pluck heartbeat during S2.3 -> S3.1 (drops away at S3.2 empathy for emotional stillness!)
    t2 = timing["s23"]["start"] + 0.10
    arp = [587.33, 440.0, 554.37, 659.25]
    k2 = 0
    while t2 < timing["s32"]["start"] - 0.15:
        add_mono(pizz_pluck(arp[k2 % 4], 0.36, 0.992), t2, 0.042, -0.25 if k2 % 2 == 0 else 0.25)
        t2 += 0.476
        k2 += 1

    # 3. Tactile Diegetic SFX across all 3 Acts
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
        return (filtfilt(b, a, np.random.default_rng(99).normal(0, 1, L)) * np.sin(np.linspace(0, math.pi, L)) * 0.34).astype(np.float32)

    def soft_chime(f0=587.33):
        L = int(0.45 * SR)
        tt = np.arange(L) / SR
        return ((0.7 * np.sin(2 * math.pi * f0 * tt) + 0.3 * np.sin(2 * math.pi * (f0 * 2) * tt)) * np.exp(-tt * 9.0)).astype(np.float32)

    # Act 1 SFX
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

    # Act 2 SFX
    add_mono(click_sfx(2100, 0.04), timing["s21"]["start"] + 0.12, 0.20, 0.0)  # Voice-note Play click
    add_mono(paper_rustle(), timing["s22"]["start"] + 0.02, 0.22, 0.0)         # Cutouts zip inward
    add_mono(click_sfx(2550, 0.055), timing["s22"]["click"], 0.34, 0.15)       # Crisp click on Chạy ↵ after Silence Drop!
    add_mono(soft_chime(587.33), timing["s23"]["start"] + 0.04, 0.14, 0.0)     # Blueprint reveal chime
    add_mono(pop_sfx(420, 680), timing["s24"]["start"] + 0.45, 0.18, 0.25)     # S5 Callout #1
    add_mono(pop_sfx(460, 720), timing["s24"]["c2"], 0.18, 0.25)               # S5 Callout #2

    # Act 3 SFX
    add_mono(click_sfx(1950, 0.04), timing["s31"]["start"] + 0.25, 0.16, 0.1)  # SLA focus
    add_mono(pop_sfx(380, 600), timing["s31"]["gap"], 0.18, 0.0)               # Gap card pop
    add_mono(soft_chime(440.0), timing["s32"]["start"] + 0.10, 0.12, 0.0)      # Line of Visibility soft sweep chime
    add_mono(soft_chime(587.33), timing["s33"]["endcard"], 0.12, 0.0)          # Final clean resolving chime

    # Write raw mix -> -16 LUFS broadcast loudnorm
    stereo = np.stack([mix_L, mix_R], axis=1)
    peak = np.max(np.abs(stereo))
    if peak > 0.90:
        stereo = np.tanh(stereo / peak * 1.12) * 0.88

    raw_wav = FULL_DIR / "full-audio-raw.wav"
    final_wav = FULL_DIR / "full-audio.wav"
    wavfile.write(str(raw_wav), SR, (stereo * 32767.0).astype(np.int16))
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_wav),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(final_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"SUCCESS! Full 3-Act Master Audio: {final_wav} ({total_dur:.2f}s)")
    print(f"Act 2+3 VO Check MP3: {act23_mp3}")


if __name__ == "__main__":
    main()
