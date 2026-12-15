#!/usr/bin/env python3
"""
Stitch dsn-1, dsn-2, dsn-3 (silent) + Slice verified single-pass Gemini TTS Voice 'Bodi' VO
(100% consistent Southern Vietnamese accent & vocal timbre across all 6 beats!)
+ Smart internal pause tightening + exact visual-cut sync
+ Subtle warm upbeat modern indie/lo-fi underscore (-20 dB ducked under VO) + subtle foley
+ Broadcast -16 LUFS master -> final MP4 + clean VO-only MP4.
"""

import json
import math
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

WS = Path("/Users/apple/.gemini/antigravity/scratch/service-blueprint-social-video")
WORK_DIR = WS / "assets" / "dsn_career_day"
SR = 48000

# Exact clean silence midpoints detected in full_single_pass_bodi_48k.wav
# Gaps: (4.19-4.82), (10.23-10.95), (17.16-17.98), (24.93-25.56), (29.15-29.75)
SLICES = [
    {"id": "b1_hook",        "src": (0.00,  4.50), "slot": (0.08,  4.22)},
    {"id": "b2_sale_admin",  "src": (4.50, 10.60), "slot": (4.35,  9.75)},
    {"id": "b3_roaster",     "src": (10.60, 17.55), "slot": (9.88, 15.10)},
    {"id": "b4_qc",          "src": (17.55, 25.25), "slot": (15.18, 20.15)},
    {"id": "b5_pack_driver", "src": (25.25, 29.45), "slot": (20.25, 24.15)},
    {"id": "b6_outro",       "src": (29.45, 36.00), "slot": (24.35, 29.85)},
]


def compress_pauses(x: np.ndarray, max_pause_s=0.12, min_detect_s=0.16, thresh=0.015) -> np.ndarray:
    win = int(0.02 * SR)
    hop = int(0.01 * SR)
    n_frames = max(1, (len(x) - win) // hop)
    rms = np.array([np.sqrt(np.mean(x[i * hop:i * hop + win] ** 2)) for i in range(n_frames)])
    silent = rms < thresh

    out_chunks = []
    pos = 0
    i = 0
    xfade = int(0.015 * SR)
    while i < n_frames:
        if silent[i]:
            j = i
            while j < n_frames and silent[j]:
                j += 1
            dur_s = (j - i) * hop / SR
            s_start = i * hop
            s_end = min(len(x), j * hop)
            if dur_s >= min_detect_s and s_start > int(0.04 * SR) and s_end < len(x) - int(0.04 * SR):
                keep = int(max_pause_s * SR)
                half = keep // 2
                left_end = min(s_end, s_start + half)
                right_start = max(s_start, s_end - (keep - half))
                if right_start > left_end:
                    out_chunks.append(x[pos:left_end])
                    pos = right_start
            i = j
        else:
            i += 1
    out_chunks.append(x[pos:])

    if len(out_chunks) == 1:
        return out_chunks[0]
    res = out_chunks[0]
    for nxt in out_chunks[1:]:
        f = min(xfade, len(res) // 3, len(nxt) // 3)
        if f > 2:
            ramp_out = np.linspace(1.0, 0.0, f, dtype=np.float32)
            ramp_in = np.linspace(0.0, 1.0, f, dtype=np.float32)
            blend = res[-f:] * ramp_out + nxt[:f] * ramp_in
            res = np.concatenate([res[:-f], blend, nxt[f:]])
        else:
            res = np.concatenate([res, nxt])
    return res


def trim_and_norm(seg: np.ndarray, target_rms=0.185) -> np.ndarray:
    x = seg.copy()
    idx = np.where(np.abs(x) > 0.012)[0]
    if len(idx) > 0:
        x = x[max(0, idx[0] - int(0.02 * SR)):min(len(x), idx[-1] + int(0.04 * SR))]
    x = compress_pauses(x, max_pause_s=0.12, min_detect_s=0.16, thresh=0.015)
    rms = float(np.sqrt(np.mean(x ** 2)) + 1e-6)
    x = x * (target_rms / rms)
    fade = min(len(x) // 4, int(0.008 * SR))
    if fade > 1:
        x[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        x[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return x


def fit_to_slot(x: np.ndarray, max_dur: float, tag: str) -> tuple[np.ndarray, float]:
    cur_dur = len(x) / SR
    if cur_dur <= max_dur:
        return x, 1.0
    tempo = cur_dur / max_dur
    tmp_in = WORK_DIR / f"_sp_{tag}_in.wav"
    tmp_out = WORK_DIR / f"_sp_{tag}_fit.wav"
    wavfile.write(str(tmp_in), SR, (np.clip(x, -0.99, 0.99) * 32767.0).astype(np.int16))
    subprocess.run([
        "ffmpeg", "-y", "-i", str(tmp_in),
        "-af", f"atempo={tempo:.4f}",
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(tmp_out)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _, d = wavfile.read(str(tmp_out))
    y = d.astype(np.float32) / 32768.0
    fade = min(len(y) // 4, int(0.008 * SR))
    if fade > 1:
        y[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        y[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return y, tempo


def synth_indie_lofi_bgm(N: int) -> np.ndarray:
    L_ch = np.zeros(N, dtype=np.float32)
    R_ch = np.zeros(N, dtype=np.float32)
    rng = np.random.default_rng(2026)

    def add(sig, t_s, gain=1.0, pan=0.0):
        i0 = int(round(t_s * SR))
        if i0 < 0 or i0 >= N:
            return
        i1 = min(N, i0 + len(sig))
        seg = sig[:i1 - i0] * gain
        L_ch[i0:i1] += seg * math.cos((pan + 1.0) * math.pi / 4.0)
        R_ch[i0:i1] += seg * math.sin((pan + 1.0) * math.pi / 4.0)

    def guitar_pluck(freq, dur_s=0.65, damp=0.995, seed=1):
        L = int(dur_s * SR)
        P = max(2, int(round(SR / freq)))
        r = np.random.default_rng(seed)
        buf = np.convolve(r.uniform(-1, 1, P).astype(np.float32), [0.2, 0.6, 0.2], mode="same")
        out = np.zeros(L, dtype=np.float32)
        for i in range(L):
            v = buf[i % P]
            out[i] = v
            buf[i % P] = damp * 0.5 * (v + buf[(i + 1) % P])
        att = min(L, int(0.004 * SR))
        out[:att] *= np.linspace(0, 1, att)
        return out * np.exp(-np.linspace(0, 3.2, L))

    def rhodes_chord(freqs, dur_s=2.2):
        L = int(dur_s * SR)
        t = np.arange(L, dtype=np.float32) / SR
        sig = np.zeros(L, dtype=np.float32)
        for f in freqs:
            sig += (0.72 * np.sin(2 * math.pi * f * t)
                    + 0.20 * np.sin(2 * math.pi * 2 * f * t) * np.exp(-t * 2.5)
                    + 0.08 * np.sin(2 * math.pi * 3 * f * t) * np.exp(-t * 6.0))
        sig /= max(1, len(freqs))
        att = min(L, int(0.03 * SR))
        rel = min(L, int(0.35 * SR))
        sig[:att] *= np.linspace(0, 1, att)
        sig[-rel:] *= np.linspace(1, 0, rel)
        return sig * np.exp(-t * 0.55)

    def soft_kick():
        L = int(0.14 * SR)
        t = np.arange(L, dtype=np.float32) / SR
        freq = 125.0 * np.exp(-t * 28.0) + 46.0
        phase = 2 * math.pi * np.cumsum(freq) / SR
        return (np.sin(phase) * np.exp(-t * 22.0)).astype(np.float32)

    def soft_rim():
        L = int(0.05 * SR)
        t = np.arange(L, dtype=np.float32) / SR
        n = rng.normal(0, 1, L)
        b, a = butter(2, [1200 / (SR / 2), 4500 / (SR / 2)], btype="band")
        f = filtfilt(b, a, n).astype(np.float32)
        tone = np.sin(2 * math.pi * 880 * t) * np.exp(-t * 85)
        return ((0.55 * f + 0.45 * tone) * np.exp(-t * 65)).astype(np.float32)

    def shaker():
        L = int(0.045 * SR)
        n = rng.normal(0, 1, L)
        b, a = butter(2, [5500 / (SR / 2), 11000 / (SR / 2)], btype="band")
        f = filtfilt(b, a, n).astype(np.float32)
        return (f * np.sin(np.linspace(0, math.pi, L)) * 0.45).astype(np.float32)

    bpm = 112.0
    beat = 60.0 / bpm
    eighth = beat / 2.0
    bar = beat * 4.0

    chords = [
        ([146.83, 220.00, 277.18, 369.99], [293.66, 369.99, 440.00, 554.37]),
        ([123.47, 185.00, 246.94, 293.66], [246.94, 293.66, 369.99, 440.00]),
        ([98.00,  196.00, 246.94, 369.99], [246.94, 293.66, 369.99, 493.88]),
        ([110.00, 220.00, 277.18, 329.63], [277.18, 329.63, 440.00, 554.37]),
    ]

    kick_sig, rim_sig, shk_sig = soft_kick(), soft_rim(), shaker()
    total_s = N / SR
    bar_idx = 0
    while bar_idx * bar < total_s - 1.5:
        t_bar = bar_idx * bar
        pad_freqs, arp_freqs = chords[bar_idx % 4]
        add(rhodes_chord(pad_freqs, bar * 1.05), t_bar, 0.24, -0.15)
        add(guitar_pluck(pad_freqs[0], 0.75, 0.994, 10 + bar_idx), t_bar, 0.26, -0.1)
        add(guitar_pluck(pad_freqs[0] * 1.5, 0.55, 0.993, 20 + bar_idx), t_bar + beat * 2.5, 0.18, -0.1)

        arp_pattern = [(0.0, 0, -0.35), (0.5, 1, 0.25), (1.0, 2, -0.20), (1.5, 3, 0.35),
                       (2.0, 1, -0.25), (2.5, 2, 0.30), (3.0, 3, -0.15), (3.5, 2, 0.25)]
        for pos_b, n_i, pan in arp_pattern:
            t_n = t_bar + pos_b * beat
            if t_n < total_s - 1.4:
                add(guitar_pluck(arp_freqs[n_i], 0.50, 0.993, 100 + bar_idx * 8 + n_i), t_n, 0.16, pan)

        for k_b in [0.0, 2.5]:
            if t_bar + k_b * beat < total_s - 1.4:
                add(kick_sig, t_bar + k_b * beat, 0.32, 0.0)
        for r_b in [1.0, 3.0]:
            if t_bar + r_b * beat < total_s - 1.4:
                add(rim_sig, t_bar + r_b * beat, 0.14, 0.18)
        for s_i in range(8):
            t_s = t_bar + s_i * eighth
            if t_s < total_s - 1.4:
                add(shk_sig, t_s, 0.06 if s_i % 2 == 0 else 0.035, 0.28)
        bar_idx += 1

    t_end = min(total_s - 1.9, bar_idx * bar)
    add(rhodes_chord([146.83, 220.00, 277.18, 329.63, 369.99], 2.2), t_end, 0.30, 0.0)
    add(guitar_pluck(293.66, 1.5, 0.996, 901), t_end, 0.20, -0.25)
    add(guitar_pluck(369.99, 1.5, 0.996, 902), t_end + 0.06, 0.18, 0.25)
    add(guitar_pluck(587.33, 1.5, 0.996, 903), t_end + 0.12, 0.16, 0.0)

    b, a = butter(2, 6200 / (SR / 2), btype="low")
    L_ch = filtfilt(b, a, L_ch).astype(np.float32)
    R_ch = filtfilt(b, a, R_ch).astype(np.float32)

    stereo = np.stack([L_ch, R_ch], axis=1)
    rms = float(np.sqrt(np.mean(stereo ** 2)) + 1e-6)
    stereo = stereo * (0.18 / rms)
    fi = int(0.30 * SR)
    fo = int(1.40 * SR)
    stereo[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    stereo[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return stereo


def make_sfx():
    rng = np.random.default_rng(7)
    def click(f0=1900, dur=0.032):
        L = int(dur * SR)
        t = np.arange(L) / SR
        return (np.sin(2 * math.pi * f0 * t) * np.exp(-t * 110) + rng.normal(0, 0.16, L) * np.exp(-t * 160)).astype(np.float32)

    def beep(f0=2400, dur=0.11):
        L = int(dur * SR)
        t = np.arange(L) / SR
        env = np.minimum(1.0, t / 0.008) * np.exp(-np.maximum(0.0, t - 0.04) * 32)
        return (np.sin(2 * math.pi * f0 * t) * env).astype(np.float32)

    def beans_pour(dur=0.65):
        L = int(dur * SR)
        raw = rng.normal(0, 1, L)
        b, a = butter(2, [1400 / (SR / 2), 5800 / (SR / 2)], btype="band")
        f = filtfilt(b, a, raw)
        t = np.arange(L) / SR
        grain = 0.55 + 0.45 * np.sin(2 * math.pi * 28 * t) * np.sin(2 * math.pi * 11 * t)
        env = np.sin(np.linspace(0, math.pi, L))
        return (f * grain * env * 0.20).astype(np.float32)

    def tape_seal(dur=0.28):
        L = int(dur * SR)
        raw = rng.normal(0, 1, L)
        b, a = butter(2, [2200 / (SR / 2), 7500 / (SR / 2)], btype="band")
        f = filtfilt(b, a, raw)
        env = np.sin(np.linspace(0, math.pi, L)) ** 0.7
        return (f * env * 0.14).astype(np.float32)

    return click, beep, beans_pour, tape_seal


def main():
    stitched_silent = WORK_DIR / "stitched_silent.mp4"
    dur_str = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(stitched_silent)
    ], text=True).strip()
    total_dur = float(dur_str)
    N = int(round(total_dur * SR))

    sr, full_data = wavfile.read(str(WORK_DIR / "full_single_pass_bodi_48k.wav"))
    assert sr == SR
    full_x = full_data.astype(np.float32) / 32768.0

    vo_track = np.zeros(N, dtype=np.float32)
    report = []

    for sl in SLICES:
        a, b = int(sl["src"][0] * SR), min(len(full_x), int(sl["src"][1] * SR))
        trimmed = trim_and_norm(full_x[a:b])
        t0, t1 = sl["slot"]
        fitted, tempo = fit_to_slot(trimmed, t1 - t0, sl["id"])
        i0 = int(round(t0 * SR))
        i1 = min(N, i0 + len(fitted))
        vo_track[i0:i1] += fitted[:i1 - i0]
        actual_end = t0 + len(fitted) / SR
        report.append({
            "id": sl["id"],
            "slot": [t0, t1],
            "placed": [round(t0, 2), round(actual_end, 2)],
            "trimmed_s": round(len(trimmed) / SR, 2),
            "atempo": round(tempo, 3),
        })
        print(f"  {sl['id']:15s} {t0:5.2f}s -> {actual_end:5.2f}s (trimmed {len(trimmed)/SR:.2f}s, tempo {tempo:.2f}x)", flush=True)

    (WORK_DIR / "timing_report_v2.json").write_text(json.dumps(report, indent=2))

    # Synthesize softer, crystal-clear underscore (-20 dB under VO)
    bgm = synth_indie_lofi_bgm(N)
    win = int(0.06 * SR)
    vo_env = np.sqrt(np.convolve(vo_track ** 2, np.ones(win) / win, mode="same") + 1e-8)
    speech_active = np.clip((vo_env - 0.015) / 0.045, 0.0, 1.0)
    smooth_win = int(0.18 * SR)
    speech_smooth = np.convolve(speech_active, np.ones(smooth_win) / smooth_win, mode="same")
    bgm_gain = 0.19 - (0.19 - 0.095) * speech_smooth  # ~-20 dB under speech, ~-14 dB in brief gaps

    mix_L = vo_track * 1.20 + bgm[:, 0] * bgm_gain
    mix_R = vo_track * 1.20 + bgm[:, 1] * bgm_gain

    click, beep, beans_pour, tape_seal = make_sfx()
    def add_sfx(sig, t_sec, gain=1.0, pan=0.0):
        i0 = int(round(t_sec * SR))
        if i0 < 0 or i0 >= N:
            return
        i1 = min(N, i0 + len(sig))
        seg = sig[:i1 - i0] * gain
        mix_L[i0:i1] += seg * math.cos((pan + 1.0) * math.pi / 4.0)
        mix_R[i0:i1] += seg * math.sin((pan + 1.0) * math.pi / 4.0)

    for k in range(5):
        add_sfx(click(1750 + (k % 3) * 200), 4.60 + k * 0.14, 0.07, -0.2)
    add_sfx(beans_pour(0.60), 11.15, 0.18, 0.1)
    add_sfx(beans_pour(0.55), 14.30, 0.16, 0.15)
    add_sfx(beep(2350, 0.10), 16.55, 0.13, 0.2)
    add_sfx(tape_seal(0.28), 21.85, 0.15, -0.15)

    stereo = np.stack([mix_L, mix_R], axis=1)
    peak = float(np.max(np.abs(stereo)))
    if peak > 0.92:
        stereo = np.tanh(stereo / peak * 1.08) * 0.90

    raw_mix_wav = WORK_DIR / "dsn_career_day_mix_raw.wav"
    master_wav = WORK_DIR / "dsn_career_day_master.wav"
    vo_only_raw = WORK_DIR / "dsn_career_day_vo_only_raw.wav"
    vo_only_master = WORK_DIR / "dsn_career_day_vo_only_master.wav"

    wavfile.write(str(raw_mix_wav), SR, (stereo * 32767.0).astype(np.int16))
    wavfile.write(str(vo_only_raw), SR, (np.clip(vo_track, -0.98, 0.98) * 32767.0).astype(np.int16))

    for src, dst in [(raw_mix_wav, master_wav), (vo_only_raw, vo_only_master)]:
        subprocess.run([
            "ffmpeg", "-y", "-i", str(src),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=10",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(dst)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    final_mp4 = WS / "dsn-roastery-career-day-30s-bodi.mp4"
    vo_only_mp4 = WS / "dsn-roastery-career-day-30s-bodi-vo-only.mp4"

    for audio_in, mp4_out in [(master_wav, final_mp4), (vo_only_master, vo_only_mp4)]:
        subprocess.run([
            "ffmpeg", "-y",
            "-i", str(stitched_silent),
            "-i", str(audio_in),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            "-movflags", "+faststart",
            "-shortest",
            str(mp4_out)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Also export quick MP3 for final listening verification
    subprocess.run([
        "ffmpeg", "-y", "-i", str(master_wav),
        "-c:a", "libmp3lame", "-b:a", "128k",
        "/Users/apple/.gemini/antigravity/brain/edd7d65a-3acb-40b8-8567-6926dbfaae52/scratch/verify_master_v2.mp3"
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"\nDONE! Main video:    {final_mp4} ({final_mp4.stat().st_size / 1024 / 1024:.2f} MB)", flush=True)
    print(f"DONE! VO-only video: {vo_only_mp4} ({vo_only_mp4.stat().st_size / 1024 / 1024:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
