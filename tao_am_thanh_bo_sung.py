"""Tổng hợp 51 tệp âm thanh bổ sung vào static/am_thanh/ (công cụ ngoài; cần numpy).

  python tao_am_thanh_bo_sung.py

Hiệu ứng: WAV mono 16-bit PCM, 44100 Hz.
Môi trường (loop 20s): WAV mono 16-bit PCM, 22050 Hz.
"""
import math
import wave
from pathlib import Path

import numpy as np

import tao_am_thanh as base

ROOT = Path(__file__).parent
OUT = ROOT / "static" / "am_thanh"
SR_FX = 44100
SR_AMB = 22050
MAX_PEAK_DB = -3.0
MAX_PEAK_AMP = 10 ** (MAX_PEAK_DB / 20.0)  # ~0.7079

rng = np.random.default_rng(2026)


def exact_len(y, n):
    if len(y) > n:
        return y[:n]
    if len(y) < n:
        return np.pad(y, (0, n - len(y)))
    return y


def fade_ends(y, fade_in_s=0.004, fade_out_s=0.015, sr=SR_FX):
    y = y.copy()
    n = len(y)
    fi = min(int(fade_in_s * sr), n // 3)
    fo = min(int(fade_out_s * sr), n // 2)
    if fi > 0:
        y[:fi] *= np.linspace(0.0, 1.0, fi)
    if fo > 0:
        y[-fo:] *= np.linspace(1.0, 0.0, fo)
    return y


def fft_bandpass(x, f_lo, f_hi, sr):
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    X = np.fft.rfft(x)
    mask = np.ones_like(freqs)
    if f_lo > 0:
        lo_w = max(f_lo * 0.35, 10.0)
        mask *= 1.0 / (1.0 + np.exp(np.clip(-(freqs - f_lo) / lo_w, -60.0, 60.0)))
    if f_hi < sr * 0.49:
        hi_w = max(f_hi * 0.25, 20.0)
        mask *= 1.0 / (1.0 + np.exp(np.clip((freqs - f_hi) / hi_w, -60.0, 60.0)))
    return np.fft.irfft(X * mask, n=n)


def pink_noise(n):
    white = rng.standard_normal(n)
    X = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, 1.0)
    scale = 1.0 / np.maximum(freqs, 1.0 / max(n, 1)) ** 0.5
    scale[0] = 0.0
    y = np.fft.irfft(X * scale, n=n)
    return y / (np.abs(y).max() + 1e-9)


def svf_sweep(d, f_range, q=2.0, sr=SR_FX, x=None):
    n = int(round(d * sr))
    if x is None:
        x = rng.uniform(-1.0, 1.0, n)
    else:
        x = exact_len(x, n)
    f_arr = base.phong(f_range, n)
    g = 2.0 * np.sin(np.pi * np.minimum(f_arr, sr / 6.0) / sr)
    y = np.zeros(n)
    thap = 0.0
    giua = 0.0
    inv_q = 1.0 / max(q, 0.2)
    for i in range(n):
        thap += g[i] * giua
        cao = x[i] - thap - giua * inv_q
        giua += g[i] * cao
        y[i] = giua
    return y / (np.abs(y).max() + 1e-9)


def env_exp(n, attack_s=0.004, decay=4.0, sr=SR_FX):
    t = np.arange(n) / sr
    d = max(n / sr, 1e-4)
    att = np.minimum(1.0, t / max(attack_s, 1e-4))
    return att * np.exp(-decay * t / d)


def sine_sweep(d, f_range, decay=3.0, attack_s=0.004, harmonics=(1.0,), sr=SR_FX):
    n = int(round(d * sr))
    f_arr = base.phong(f_range, n)
    pha = 2.0 * np.pi * np.cumsum(f_arr) / sr
    y = np.zeros(n)
    for i, amp in enumerate(harmonics):
        if amp != 0:
            y += amp * np.sin((i + 1) * pha)
    y /= sum(abs(a) for a in harmonics) + 1e-9
    return y * env_exp(n, attack_s, decay, sr)


def mix_layers(total_d, layers, sr=SR_FX):
    n = int(round(total_d * sr))
    out = np.zeros(n)
    for start_s, sig, gain in layers:
        idx = int(round(start_s * sr))
        if idx >= n or len(sig) == 0:
            continue
        end = min(n, idx + len(sig))
        if idx < 0:
            out[:end] += sig[-idx:end - idx] * gain
        else:
            out[idx:end] += sig[:end - idx] * gain
    return out


# ── Timbre builders ──────────────────────────────────────────────────────────

def wood_hit(d=0.12, f=800, body_q=1.0, decay=18.0, soft=False, sr=SR_FX):
    n = int(round(d * sr))
    t = np.arange(n) / sr
    modes = [(1.0, 1.0, 1.0), (1.58, 0.55, 1.3), (2.42, 0.25, 1.8)]
    y = np.zeros(n)
    for ratio, amp, dm in modes:
        y += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-decay * dm * t)
    click_n = min(int(0.008 * sr), n)
    click = fft_bandpass(rng.standard_normal(click_n), f * 0.8, f * 3.2, sr)
    click /= np.abs(click).max() + 1e-9
    click *= np.exp(-np.arange(click_n) / (0.0018 * sr))
    y[:click_n] += click * (0.18 if soft else 0.45) * body_q
    att = np.minimum(1.0, t / (0.0025 if soft else 0.0008))
    return y * att


def jade_chime(d=0.35, f=784, decay=5.5, sr=SR_FX):
    n = int(round(d * sr))
    t = np.arange(n) / sr
    partials = [(1.0, 1.0, 1.0), (2.0, 0.35, 1.3), (2.756, 0.22, 1.8), (4.18, 0.08, 2.5)]
    y = np.zeros(n)
    for ratio, amp, dm in partials:
        y += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-decay * dm * t)
    att = np.minimum(1.0, t / 0.004)
    return y * att


def bronze_bell(d=2.0, f=220, decay=2.2, bright=1.0, cracked=False, sr=SR_FX):
    n = int(round(d * sr))
    t = np.arange(n) / sr
    if cracked:
        partials = [
            (0.5, 0.5, 0.7), (1.0, 1.0, 1.0), (1.037, 0.85, 1.1),
            (1.41, 0.65, 1.3), (1.89, 0.55, 1.6), (2.43, 0.4 * bright, 2.1),
            (3.17, 0.3 * bright, 2.8),
        ]
    else:
        partials = [
            (0.5, 0.45, 0.65), (1.0, 1.0, 0.9), (1.003, 0.65, 0.95),
            (1.19, 0.5, 1.15), (1.50, 0.4, 1.35), (2.0, 0.32 * bright, 1.6),
            (2.51, 0.22 * bright, 2.0), (3.01, 0.14 * bright, 2.5),
        ]
    y = np.zeros(n)
    for ratio, amp, dm in partials:
        freq = f * ratio * (1.0 - 0.03 * t / max(d, 0.1) if cracked else 1.0)
        pha = 2 * np.pi * np.cumsum(np.full(n, freq) if np.isscalar(freq) else freq) / sr
        y += amp * np.sin(pha) * np.exp(-decay * dm * t)
    strike = fft_bandpass(rng.standard_normal(min(int(0.025 * sr), n)), f * 1.5, min(f * 8.0, sr * 0.42), sr)
    strike /= np.abs(strike).max() + 1e-9
    strike *= np.exp(-np.arange(len(strike)) / (0.004 * sr))
    y[:len(strike)] += strike * 0.25
    att = np.minimum(1.0, t / 0.003)
    return y * att


def pluck_string(f, d=1.2, bright=0.495, slide=False, sr=SR_FX):
    n = int(round(d * sr))
    p = max(int(round(sr / f)), 4)
    ring = rng.uniform(-1.0, 1.0, p)
    ring = fft_bandpass(ring, 80, min(f * 9.0, sr * 0.42), sr) if p > 16 else ring
    ring /= np.abs(ring).max() + 1e-9
    # Pluck position comb
    pluck_delay = max(1, p // 5)
    ring = ring - 0.4 * np.roll(ring, pluck_delay)
    y = np.empty(n)
    for i in range(n):
        idx = i % p
        nxt = (i + 1) % p
        y[i] = ring[idx]
        ring[idx] = bright * (ring[idx] + ring[nxt])
    # Warm wooden body resonance
    body = fft_bandpass(y, max(f * 0.7, 90), min(f * 4.5, 2200), sr)
    y = 0.65 * y + 0.55 * body
    if slide:
        # Subtle initial guqin finger slide up
        t = np.arange(n) / sr
        vib = 1.0 + 0.0025 * np.sin(2 * np.pi * 4.5 * t) * np.minimum(1.0, t / 0.4)
        idx_f = np.cumsum(vib)
        idx_f = np.clip(idx_f, 0, n - 1)
        y = np.interp(idx_f, np.arange(n), y)
    return y * env_exp(n, 0.002, 2.2, sr)


def drum_hit(d=0.6, f_hi=150, f_lo=58, decay=5.5, rim=0.25, sr=SR_FX):
    n = int(round(d * sr))
    body = sine_sweep(d, (f_hi, f_lo), decay=decay, attack_s=0.002, harmonics=(1.0, 0.42, 0.18), sr=sr)
    head_n = min(int(0.03 * sr), n)
    head = fft_bandpass(rng.standard_normal(head_n), 250, 2200, sr)
    head /= np.abs(head).max() + 1e-9
    head *= np.exp(-np.arange(head_n) / (0.006 * sr))
    out = body.copy()
    out[:head_n] += head * rim
    return out


def paper_rustle(d=0.35, f_lo=1400, f_hi=5200, crinkles=14, sr=SR_FX):
    n = int(round(d * sr))
    noise = fft_bandpass(rng.standard_normal(n), f_lo, f_hi, sr)
    noise /= np.abs(noise).max() + 1e-9
    # Irregular fiber crinkle envelope
    env = np.zeros(n)
    for _ in range(crinkles):
        c = int(rng.uniform(0.05 * n, 0.9 * n))
        w = max(int(rng.uniform(0.006, 0.028) * sr), 8)
        lo = max(0, c - w)
        hi = min(n, c + w)
        win = np.hanning(hi - lo) if hi - lo > 2 else np.ones(hi - lo)
        env[lo:hi] += win * rng.uniform(0.3, 1.0)
    env = env / (env.max() + 1e-9)
    base_env = env_exp(n, 0.02, 2.5, sr)
    return noise * (0.35 * base_env + 0.65 * env * base_env)


def make_loop(gen_fn, d=20.0, xfade_s=2.0, sr=SR_AMB):
    total_d = d + xfade_s
    raw = gen_fn(total_d, sr)
    n = int(round(d * sr))
    xf = int(round(xfade_s * sr))
    raw = exact_len(raw, n + xf)
    w = np.linspace(0.0, np.pi / 2.0, xf)
    out = raw[:n].copy()
    out[:xf] = raw[:xf] * np.sin(w) + raw[n:n + xf] * np.cos(w)
    return out


# ── Group generators ─────────────────────────────────────────────────────────

def gen_ui():
    files = {}
    # 1. re_chuot (0.05s): very soft wood tick
    files["ui/re_chuot.wav"] = wood_hit(0.05, f=1150, body_q=0.45, decay=55.0, soft=True)

    # 2. bam (0.12s): wooden click
    files["ui/bam.wav"] = wood_hit(0.12, f=840, body_q=0.85, decay=28.0, soft=False)

    # 3. xac_nhan (0.35s): two rising jade chimes
    files["ui/xac_nhan.wav"] = mix_layers(0.35, [
        (0.0, jade_chime(0.28, 587.33, decay=6.5), 0.75),
        (0.10, jade_chime(0.25, 880.0, decay=5.5), 0.9),
    ])

    # 4. huy (0.25s): soft falling wood tone
    files["ui/huy.wav"] = mix_layers(0.25, [
        (0.0, wood_hit(0.16, f=520, body_q=0.5, decay=18.0, soft=True), 0.7),
        (0.08, wood_hit(0.17, f=350, body_q=0.45, decay=16.0, soft=True), 0.85),
    ])

    # 5. doi_tab (0.18s): paper swish with tick
    files["ui/doi_tab.wav"] = mix_layers(0.18, [
        (0.0, paper_rustle(0.16, 1600, 5000, crinkles=7), 0.75),
        (0.015, wood_hit(0.08, f=980, body_q=0.5, decay=35.0, soft=True), 0.45),
    ])

    # 6. lat_trang (0.35s): old paper page turn
    files["ui/lat_trang.wav"] = mix_layers(0.35, [
        (0.0, paper_rustle(0.18, 1200, 4200, crinkles=8), 0.7),
        (0.12, paper_rustle(0.23, 1600, 5500, crinkles=11), 0.85),
    ])

    # 7. mo_bang (0.5s): scroll unrolling
    files["ui/mo_bang.wav"] = mix_layers(0.5, [
        (0.0, wood_hit(0.12, f=420, body_q=0.5, decay=22.0, soft=True), 0.45),
        (0.03, paper_rustle(0.45, 900, 3800, crinkles=18), 0.9),
        (0.36, wood_hit(0.12, f=380, body_q=0.5, decay=20.0, soft=True), 0.4),
    ])

    # 8. loi (0.35s): low dull double knock
    files["ui/loi.wav"] = mix_layers(0.35, [
        (0.0, wood_hit(0.16, f=205, body_q=0.3, decay=20.0, soft=True), 0.9),
        (0.14, wood_hit(0.20, f=165, body_q=0.25, decay=18.0, soft=True), 0.95),
    ])
    return files


def gen_chuyen_canh():
    files = {}
    # 9. may (1.4s): soft airy whoosh of passing clouds
    n = int(round(1.4 * SR_FX))
    t = np.arange(n) / SR_FX
    bell_env = np.sin(np.pi * t / 1.4) ** 1.6
    w1 = fft_bandpass(pink_noise(n), 220, 900, SR_FX) * bell_env
    w2 = svf_sweep(1.4, (350, 950), q=1.5) * bell_env
    files["chuyen_canh/may.wav"] = 0.65 * w1 + 0.45 * w2

    # 10. la (1.3s): rustling leaves swirling past
    n = int(round(1.3 * SR_FX))
    t = np.arange(n) / SR_FX
    swirl = 0.5 + 0.5 * np.sin(2 * np.pi * 2.3 * t)
    leaves = fft_bandpass(rng.standard_normal(n), 2200, 7500, SR_FX)
    leaves /= np.abs(leaves).max() + 1e-9
    crisp = paper_rustle(1.3, 2400, 7200, crinkles=42)
    env = np.sin(np.pi * t / 1.3) ** 1.3
    files["chuyen_canh/la.wav"] = (0.55 * leaves * swirl + 0.65 * crisp) * env

    # 11. gio (1.6s): gentle wind gust
    n = int(round(1.6 * SR_FX))
    t = np.arange(n) / SR_FX
    env = np.sin(np.pi * t / 1.6) ** 1.5
    gust = svf_sweep(1.6, (260, 720), q=2.4) * env
    air = fft_bandpass(pink_noise(n), 180, 1200, SR_FX) * env
    files["chuyen_canh/gio.wav"] = 0.6 * gust + 0.45 * air

    # 12. cua_go (1.2s): heavy wooden door creaking open
    n = int(round(1.2 * SR_FX))
    t = np.arange(n) / SR_FX
    creak_rate = 55.0 + 45.0 * np.sin(2 * np.pi * 1.6 * t) + 20.0 * np.sin(2 * np.pi * 5.2 * t)
    creak_pha = 2 * np.pi * np.cumsum(creak_rate) / SR_FX
    pulses = np.maximum(0.0, np.sin(creak_pha)) ** 8
    creak = (
        fft_bandpass(pulses, 220, 420, SR_FX) * 1.2
        + fft_bandpass(pulses, 520, 880, SR_FX) * 0.9
        + fft_bandpass(pulses, 1050, 1750, SR_FX) * 0.45
    )
    creak /= np.abs(creak).max() + 1e-9
    creak *= np.sin(np.pi * t / 1.2) ** 0.8
    files["chuyen_canh/cua_go.wav"] = mix_layers(1.2, [
        (0.0, drum_hit(0.25, 110, 50, decay=8.0, rim=0.15), 0.55),
        (0.06, creak, 0.9),
        (0.95, wood_hit(0.22, 190, body_q=0.4, decay=12.0, soft=True), 0.5),
    ])

    # 13. cua_da (1.8s): stone gate grinding open
    n = int(round(1.8 * SR_FX))
    t = np.arange(n) / SR_FX
    env = np.sin(np.pi * t / 1.8) ** 0.7
    rumble = fft_bandpass(pink_noise(n), 38, 120, SR_FX)
    rumble /= np.abs(rumble).max() + 1e-9
    grit = fft_bandpass(rng.standard_normal(n), 180, 900, SR_FX)
    grit /= np.abs(grit).max() + 1e-9
    mod = 0.65 + 0.35 * np.sin(2 * np.pi * 7.5 * t) * np.sin(2 * np.pi * 2.1 * t)
    files["chuyen_canh/cua_da.wav"] = mix_layers(1.8, [
        (0.0, (0.75 * rumble + 0.55 * grit * mod) * env, 0.95),
        (0.0, drum_hit(0.35, 85, 40, decay=5.0, rim=0.2), 0.55),
        (1.48, drum_hit(0.32, 75, 36, decay=6.0, rim=0.25), 0.65),
    ])

    # 14. cau_thang (1.1s): four footsteps on wooden stairs
    files["chuyen_canh/cau_thang.wav"] = mix_layers(1.1, [
        (0.04, wood_hit(0.18, 220, body_q=0.55, decay=16.0), 0.85),
        (0.29, wood_hit(0.18, 245, body_q=0.55, decay=16.0), 0.80),
        (0.55, wood_hit(0.18, 265, body_q=0.55, decay=16.0), 0.85),
        (0.81, wood_hit(0.22, 290, body_q=0.55, decay=15.0), 0.80),
    ])

    # 15. truyen_tong (1.6s): rising shimmer then burst, teleport
    files["chuyen_canh/truyen_tong.wav"] = mix_layers(1.6, [
        (0.0, sine_sweep(1.05, (280, 1120), decay=0.4, attack_s=0.75, harmonics=(1.0, 0.45, 0.25)), 0.65),
        (0.15, svf_sweep(0.9, (400, 3200), q=3.0) * env_exp(int(round(0.9 * SR_FX)), 0.6, 0.5), 0.45),
        (0.98, bronze_bell(0.62, 660, decay=4.5, bright=1.3), 0.6),
        (0.98, drum_hit(0.45, 160, 55, decay=5.0, rim=0.35), 0.75),
        (1.00, svf_sweep(0.55, (3200, 380), q=1.2) * env_exp(int(round(0.55 * SR_FX)), 0.005, 4.0), 0.55),
    ])

    # 16. mo_ban_do (0.8s): parchment map unfolding
    files["chuyen_canh/mo_ban_do.wav"] = mix_layers(0.8, [
        (0.0, paper_rustle(0.26, 1100, 4200, crinkles=10), 0.75),
        (0.24, paper_rustle(0.28, 1300, 4800, crinkles=12), 0.9),
        (0.50, paper_rustle(0.28, 1000, 3600, crinkles=9), 0.7),
    ])
    return files


def gen_tu_luyen():
    files = {}
    # 17. len_tang (1.2s): small breakthrough, rising chime
    files["tu_luyen/len_tang.wav"] = mix_layers(1.2, [
        (0.0, jade_chime(0.6, 523.25, decay=4.0), 0.6),
        (0.14, jade_chime(0.65, 659.25, decay=3.8), 0.7),
        (0.28, jade_chime(0.92, 783.99, decay=3.2), 0.85),
        (0.42, bronze_bell(0.78, 1046.5, decay=3.5, bright=0.8), 0.5),
    ])

    # 18. dot_pha_truot (1.8s): energy collapsing, cracked bell
    files["tu_luyen/dot_pha_truot.wav"] = mix_layers(1.8, [
        (0.0, bronze_bell(1.75, 290, decay=2.0, bright=0.9, cracked=True), 0.85),
        (0.02, svf_sweep(1.2, (1600, 140), q=1.8) * env_exp(int(round(1.2 * SR_FX)), 0.01, 2.8), 0.65),
        (0.0, drum_hit(0.6, 110, 42, decay=4.0, rim=0.2), 0.55),
    ])

    # 19. loi_kiep (3.0s): tribulation thunder, three strikes
    def thunder_strike(d_s, scale=1.0):
        n_s = int(round(d_s * SR_FX))
        crack = fft_bandpass(rng.standard_normal(min(int(0.15 * SR_FX), n_s)), 1400, 6500, SR_FX)
        crack /= np.abs(crack).max() + 1e-9
        crack *= np.exp(-np.arange(len(crack)) / (0.028 * SR_FX))
        rumble = fft_bandpass(pink_noise(n_s), 35, 220, SR_FX)
        rumble /= np.abs(rumble).max() + 1e-9
        rumble *= env_exp(n_s, 0.015, 3.2)
        boom = drum_hit(min(0.7, d_s), 120, 38, decay=4.5, rim=0.3)
        out = rumble * 0.85
        out[:len(crack)] += crack * 0.7
        out[:len(boom)] += boom * 0.65
        return out * scale

    files["tu_luyen/loi_kiep.wav"] = mix_layers(3.0, [
        (0.05, thunder_strike(1.0, 0.65), 1.0),
        (0.95, thunder_strike(1.1, 0.82), 1.0),
        (1.85, thunder_strike(1.15, 1.0), 1.0),
    ])

    # 20. tu_linh (2.0s): qi gathering swirl rising
    n = int(round(2.0 * SR_FX))
    t = np.arange(n) / SR_FX
    swirl_env = (t / 2.0) ** 1.1 * np.minimum(1.0, (2.0 - t) / 0.25)
    mod = 0.7 + 0.3 * np.sin(2 * np.pi * (2.5 + 3.0 * t) * t)
    files["tu_luyen/tu_linh.wav"] = mix_layers(2.0, [
        (0.0, svf_sweep(2.0, (220, 1400), q=3.2) * swirl_env * mod, 0.75),
        (0.0, sine_sweep(2.0, (180, 540), decay=0.3, attack_s=1.4, harmonics=(1.0, 0.5, 0.25)) * swirl_env, 0.55),
        (1.35, jade_chime(0.65, 880, decay=4.5), 0.35),
    ])

    # 21. deo_phap_bao (0.8s): metallic ring with glow
    files["tu_luyen/deo_phap_bao.wav"] = mix_layers(0.8, [
        (0.0, bronze_bell(0.78, 740, decay=4.2, bright=1.15), 0.8),
        (0.04, jade_chime(0.74, 1108.7, decay=3.8), 0.55),
    ])

    # 22. thao_phap_bao (0.5s): softer reversed ring
    ring = bronze_bell(0.48, 660, decay=4.5, bright=0.8)
    rev_ring = ring[::-1].copy()
    files["tu_luyen/thao_phap_bao.wav"] = mix_layers(0.5, [
        (0.0, rev_ring * np.linspace(0.2, 1.0, len(rev_ring)), 0.75),
        (0.38, wood_hit(0.11, 460, body_q=0.4, decay=24.0, soft=True), 0.45),
    ])

    # 23. uong_dan (0.9s): gulp followed by warm shimmer
    gulp1 = sine_sweep(0.11, (210, 480), decay=3.5, attack_s=0.015, harmonics=(1.0, 0.3))
    gulp2 = sine_sweep(0.12, (250, 540), decay=3.5, attack_s=0.015, harmonics=(1.0, 0.3))
    files["tu_luyen/uong_dan.wav"] = mix_layers(0.9, [
        (0.02, gulp1, 0.75),
        (0.16, gulp2, 0.8),
        (0.30, jade_chime(0.58, 523.25, decay=3.5), 0.55),
        (0.36, jade_chime(0.52, 783.99, decay=3.5), 0.45),
    ])
    return files


def gen_thuong():
    files = {}
    # 24. linh_thach (0.6s): crystals clinking
    files["thuong/linh_thach.wav"] = mix_layers(0.6, [
        (0.0, jade_chime(0.35, 1760, decay=7.0), 0.75),
        (0.07, jade_chime(0.35, 2217, decay=7.0), 0.85),
        (0.15, jade_chime(0.42, 2637, decay=6.0), 0.8),
        (0.23, jade_chime(0.35, 2093, decay=6.5), 0.6),
    ])

    # 25. cong_hien (0.7s): bronze token on table plus chime
    files["thuong/cong_hien.wav"] = mix_layers(0.7, [
        (0.0, wood_hit(0.14, 340, body_q=0.7, decay=22.0), 0.65),
        (0.01, bronze_bell(0.32, 1180, decay=7.5, bright=1.1), 0.75),
        (0.16, jade_chime(0.52, 880, decay=4.5), 0.8),
    ])

    # 26. linh_ngo (1.8s): enlightenment, pluck arpeggio and bell
    notes = [392.0, 440.0, 523.25, 659.25, 783.99]
    layers = [(i * 0.11, pluck_string(f, 1.1, bright=0.496), 0.65) for i, f in enumerate(notes)]
    layers.append((0.55, bronze_bell(1.25, 523.25, decay=2.4, bright=0.9), 0.75))
    files["thuong/linh_ngo.wav"] = mix_layers(1.8, layers)

    # 27. co_duyen_thuong (1.4s): pleasant sparkle
    sparkle = [587.33, 783.99, 880.0, 1174.66, 1567.98]
    files["thuong/co_duyen_thuong.wav"] = mix_layers(1.4, [
        (i * 0.09, jade_chime(0.75, f, decay=4.5), 0.6 + 0.05 * i) for i, f in enumerate(sparkle)
    ])

    # 28. co_duyen_lon (3.0s): grand bells and drum
    files["thuong/co_duyen_lon.wav"] = mix_layers(3.0, [
        (0.0, drum_hit(0.9, 115, 48, decay=3.2, rim=0.35), 0.9),
        (0.02, bronze_bell(2.8, 220, decay=1.4, bright=1.0), 0.85),
        (0.28, bronze_bell(2.5, 330, decay=1.7, bright=1.05), 0.7),
        (0.56, bronze_bell(2.3, 440, decay=1.9, bright=1.1), 0.75),
        (0.85, jade_chime(1.8, 880, decay=2.5), 0.55),
    ])

    # 29. nhan_nhiem_vu (0.6s): paper torn off a board, wood tap
    files["thuong/nhan_nhiem_vu.wav"] = mix_layers(0.6, [
        (0.0, paper_rustle(0.28, 1800, 6200, crinkles=16), 0.9),
        (0.26, wood_hit(0.18, 440, body_q=0.7, decay=18.0), 0.8),
    ])

    # 30. xong_nhiem_vu (1.2s): short success phrase on guzheng
    phrase = [293.66, 329.63, 392.00, 440.00, 587.33]
    files["thuong/xong_nhiem_vu.wav"] = mix_layers(1.2, [
        (i * 0.10, pluck_string(f, 0.75 if i < 4 else 0.8, bright=0.497), 0.7 + 0.05 * i)
        for i, f in enumerate(phrase)
    ])

    # 31. thang_chuc (3.0s): ceremonial drums and bells
    files["thuong/thang_chuc.wav"] = mix_layers(3.0, [
        (0.0, drum_hit(0.65, 110, 50, decay=3.8, rim=0.3), 0.85),
        (0.38, drum_hit(0.65, 110, 50, decay=3.8, rim=0.3), 0.85),
        (0.75, drum_hit(1.0, 125, 46, decay=3.0, rim=0.35), 1.0),
        (0.76, bronze_bell(2.2, 261.63, decay=1.5, bright=1.0), 0.85),
        (1.05, bronze_bell(1.9, 392.00, decay=1.7, bright=1.05), 0.75),
        (1.35, bronze_bell(1.6, 523.25, decay=1.9, bright=1.1), 0.7),
    ])

    # 32. pha_cam_che (1.6s): seal cracking like glass then release
    cracks = [
        (0.02 + i * 0.08, jade_chime(0.22, float(rng.uniform(2400, 4600)), decay=11.0), 0.55)
        for i in range(5)
    ]
    shatter = fft_bandpass(rng.standard_normal(int(0.25 * SR_FX)), 2800, 8000, SR_FX)
    shatter /= np.abs(shatter).max() + 1e-9
    shatter *= env_exp(len(shatter), 0.002, 5.0)
    files["thuong/pha_cam_che.wav"] = mix_layers(1.6, [
        *cracks,
        (0.45, shatter, 0.85),
        (0.45, drum_hit(0.6, 130, 48, decay=4.5, rim=0.3), 0.7),
        (0.50, svf_sweep(1.05, (1800, 260), q=1.3) * env_exp(int(round(1.05 * SR_FX)), 0.02, 2.8), 0.7),
    ])

    # 33. chuong_tong_mon (3.5s): one deep sect bell with long tail
    files["thuong/chuong_tong_mon.wav"] = bronze_bell(3.5, 110.0, decay=1.25, bright=0.85)
    return files


def gen_moi_truong():
    files = {}

    # 34. dong_phu (20s): cave with sparse water drips
    def _dong_phu(d, sr):
        n = int(round(d * sr))
        air = fft_bandpass(pink_noise(n), 70, 320, sr)
        air /= np.abs(air).max() + 1e-9
        layers = [(0.0, air * 0.25, 1.0)]
        drip_times = [2.3, 5.1, 7.8, 10.6, 13.4, 16.2, 18.7]
        for dt in drip_times:
            f0 = float(rng.uniform(850, 1550))
            drip = sine_sweep(0.065, (f0, f0 * 1.45), decay=6.0, attack_s=0.002, sr=sr)
            layers.append((dt, drip, 0.75))
            layers.append((dt + 0.14, drip * 0.35, 0.6))
            layers.append((dt + 0.30, drip * 0.15, 0.5))
        return mix_layers(d, layers, sr=sr)

    # 35. nui_gio (20s): mountain wind
    def _nui_gio(d, sr):
        n = int(round(d * sr))
        t = np.arange(n) / sr
        low_w = fft_bandpass(pink_noise(n), 120, 460, sr)
        mid_w = fft_bandpass(pink_noise(n), 380, 1150, sr)
        low_w /= np.abs(low_w).max() + 1e-9
        mid_w /= np.abs(mid_w).max() + 1e-9
        m1 = 0.6 + 0.4 * np.sin(2 * np.pi * t / 7.5)
        m2 = 0.5 + 0.5 * np.sin(2 * np.pi * t / 5.2 + 1.1)
        return 0.65 * low_w * m1 + 0.4 * mid_w * m2

    # 36. rung_truc (20s): bamboo forest rustle and creaks
    def _rung_truc(d, sr):
        n = int(round(d * sr))
        t = np.arange(n) / sr
        rustle = fft_bandpass(rng.standard_normal(n), 1800, 5600, sr)
        rustle /= np.abs(rustle).max() + 1e-9
        sway = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 4.8))
        wind = fft_bandpass(pink_noise(n), 160, 650, sr)
        wind /= np.abs(wind).max() + 1e-9
        layers = [(0.0, rustle * sway * 0.45 + wind * 0.45, 1.0)]
        for ct in [3.1, 7.6, 11.9, 16.4]:
            creak_n = int(0.45 * sr)
            tc = np.arange(creak_n) / sr
            f_c = 190 + 40 * np.sin(2 * np.pi * 2.5 * tc)
            p = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f_c) / sr)) ** 6
            cr = fft_bandpass(p, 350, 1100, sr)
            cr /= np.abs(cr).max() + 1e-9
            cr *= np.sin(np.pi * tc / 0.45)
            layers.append((ct, cr, 0.35))
        return mix_layers(d, layers, sr=sr)

    # 37. son_mon (20s): few birds and a very distant bell
    def _son_mon(d, sr):
        n = int(round(d * sr))
        air = fft_bandpass(pink_noise(n), 160, 700, sr)
        air /= np.abs(air).max() + 1e-9
        layers = [(0.0, air * 0.3, 1.0)]
        for bt in [2.8, 6.4, 12.1, 16.8]:
            chirp1 = sine_sweep(0.09, (2200, 3400), decay=3.5, attack_s=0.01, sr=sr)
            chirp2 = sine_sweep(0.10, (3100, 2400), decay=3.5, attack_s=0.01, sr=sr)
            layers.append((bt, chirp1, 0.4))
            layers.append((bt + 0.13, chirp2, 0.35))
        dist_bell = bronze_bell(3.2, 196.0, decay=1.4, bright=0.3, sr=sr)
        dist_bell = fft_bandpass(dist_bell, 120, 900, sr)
        layers.append((8.5, dist_bell, 0.35))
        return mix_layers(d, layers, sr=sr)

    # 38. dien_vo_truong (20s): distant wooden weapon clashes and faint drum
    def _dien_vo_truong(d, sr):
        n = int(round(d * sr))
        air = fft_bandpass(pink_noise(n), 140, 580, sr)
        air /= np.abs(air).max() + 1e-9
        layers = [(0.0, air * 0.28, 1.0)]
        for ct in [2.2, 2.55, 5.8, 8.9, 9.2, 13.5, 16.7, 17.05]:
            clack = wood_hit(0.14, float(rng.uniform(520, 780)), body_q=0.6, decay=20.0, sr=sr)
            clack = fft_bandpass(clack, 200, 1800, sr)
            layers.append((ct, clack, float(rng.uniform(0.35, 0.55))))
        for dt in [4.0, 11.2, 15.0]:
            drm = drum_hit(0.45, 95, 48, decay=4.5, rim=0.1, sr=sr)
            layers.append((dt, drm, 0.45))
        return mix_layers(d, layers, sr=sr)

    # 39. tang_kinh_cac (20s): quiet room, soft lamp crackle, rare page turn
    def _tang_kinh_cac(d, sr):
        n = int(round(d * sr))
        room = fft_bandpass(pink_noise(n), 90, 420, sr)
        room /= np.abs(room).max() + 1e-9
        layers = [(0.0, room * 0.22, 1.0)]
        for _ in range(36):
            pos = float(rng.uniform(2.0, d - 2.5))
            pop = fft_bandpass(rng.standard_normal(int(0.015 * sr)), 1800, 5200, sr)
            pop /= np.abs(pop).max() + 1e-9
            pop *= np.exp(-np.arange(len(pop)) / (0.0025 * sr))
            layers.append((pos, pop, float(rng.uniform(0.18, 0.4))))
        for pt in [5.5, 14.2]:
            pg = paper_rustle(0.35, 1200, 3800, crinkles=10, sr=sr)
            layers.append((pt, pg, 0.45))
        return mix_layers(d, layers, sr=sr)

    # 40. phuong_thi (20s): distant market murmur without real words, small bells
    def _phuong_thi(d, sr):
        n = int(round(d * sr))
        t = np.arange(n) / sr
        murmur1 = fft_bandpass(pink_noise(n), 220, 620, sr)
        murmur2 = fft_bandpass(pink_noise(n), 550, 1300, sr)
        murmur1 /= np.abs(murmur1).max() + 1e-9
        murmur2 /= np.abs(murmur2).max() + 1e-9
        mod = 0.65 + 0.35 * np.sin(2 * np.pi * 1.4 * t) * np.sin(2 * np.pi * 0.37 * t)
        layers = [(0.0, (0.6 * murmur1 + 0.35 * murmur2) * mod * 0.55, 1.0)]
        for bt in [3.8, 9.4, 15.6]:
            layers.append((bt, jade_chime(0.4, float(rng.uniform(1100, 1450)), decay=6.0, sr=sr), 0.25))
        return mix_layers(d, layers, sr=sr)

    # 41. bi_canh (20s): eerie low drone with echoes
    def _bi_canh(d, sr):
        n = int(round(d * sr))
        t = np.arange(n) / sr
        drone = (
            0.6 * np.sin(2 * np.pi * 55.0 * t)
            + 0.35 * np.sin(2 * np.pi * 82.4 * t + 0.5)
            + 0.25 * np.sin(2 * np.pi * 55.35 * t)
        )
        wind = fft_bandpass(pink_noise(n), 140, 480, sr)
        wind /= np.abs(wind).max() + 1e-9
        mod = 0.65 + 0.35 * np.sin(2 * np.pi * t / 6.0)
        layers = [(0.0, drone * 0.35 * mod + wind * 0.35, 1.0)]
        for et in [4.5, 12.8]:
            ch = jade_chime(0.9, 440.0, decay=2.8, sr=sr)
            layers.append((et, ch, 0.22))
            layers.append((et + 0.45, ch, 0.10))
        return mix_layers(d, layers, sr=sr)

    # 42. mua (20s): steady rain
    def _mua(d, sr):
        n = int(round(d * sr))
        steady = fft_bandpass(rng.standard_normal(n), 800, 6800, sr)
        low_wash = fft_bandpass(pink_noise(n), 200, 900, sr)
        steady /= np.abs(steady).max() + 1e-9
        low_wash /= np.abs(low_wash).max() + 1e-9
        return 0.6 * steady + 0.45 * low_wash

    # 43. dem (20s): night crickets and light wind
    def _dem(d, sr):
        n = int(round(d * sr))
        t = np.arange(n) / sr
        wind = fft_bandpass(pink_noise(n), 150, 520, sr)
        wind /= np.abs(wind).max() + 1e-9
        # Gentle rhythmic cricket chirps
        carrier = np.sin(2 * np.pi * 4150.0 * t) + 0.4 * np.sin(2 * np.pi * 4320.0 * t)
        pulse = np.maximum(0.0, np.sin(2 * np.pi * 22.0 * t)) ** 4
        gate = np.maximum(0.0, np.sin(2 * np.pi * 0.85 * t)) ** 2
        crickets = carrier * pulse * gate * 0.22
        return 0.45 * wind + crickets

    builders = {
        "moi_truong/dong_phu.wav": _dong_phu,
        "moi_truong/nui_gio.wav": _nui_gio,
        "moi_truong/rung_truc.wav": _rung_truc,
        "moi_truong/son_mon.wav": _son_mon,
        "moi_truong/dien_vo_truong.wav": _dien_vo_truong,
        "moi_truong/tang_kinh_cac.wav": _tang_kinh_cac,
        "moi_truong/phuong_thi.wav": _phuong_thi,
        "moi_truong/bi_canh.wav": _bi_canh,
        "moi_truong/mua.wav": _mua,
        "moi_truong/dem.wav": _dem,
    }
    for path, fn in builders.items():
        files[path] = make_loop(fn, d=20.0, xfade_s=2.0, sr=SR_AMB)
    return files


def gen_du_phong():
    files = {}
    # 44. tieng_hac (1.5s): crane call
    n1 = int(0.45 * SR_FX)
    t1 = np.arange(n1) / SR_FX
    f1 = base.phong((980, 1420), n1) * (1.0 + 0.025 * np.sin(2 * np.pi * 28 * t1))
    p1 = 2 * np.pi * np.cumsum(f1) / SR_FX
    c1 = (np.sin(p1) + 0.6 * np.sin(2 * p1) + 0.35 * np.sin(3 * p1)) * np.sin(np.pi * t1 / 0.45) ** 0.7
    c1 = fft_bandpass(c1, 800, 3200, SR_FX)

    n2 = int(0.65 * SR_FX)
    t2 = np.arange(n2) / SR_FX
    f2 = base.phong((1380, 880), n2) * (1.0 + 0.03 * np.sin(2 * np.pi * 24 * t2))
    p2 = 2 * np.pi * np.cumsum(f2) / SR_FX
    c2 = (np.sin(p2) + 0.6 * np.sin(2 * p2) + 0.35 * np.sin(3 * p2)) * env_exp(n2, 0.03, 2.5)
    c2 = fft_bandpass(c2, 750, 3000, SR_FX)
    files["du_phong/tieng_hac.wav"] = mix_layers(1.5, [
        (0.05, c1, 0.8),
        (0.58, c2, 0.9),
        (0.76, c2 * 0.25, 0.5),
    ])

    # 45. phi_kiem (1.0s): flying sword swoosh
    files["du_phong/phi_kiem.wav"] = mix_layers(1.0, [
        (0.0, svf_sweep(0.45, (700, 4200), q=2.5) * np.linspace(0.1, 1.0, int(round(0.45 * SR_FX))), 0.75),
        (0.35, svf_sweep(0.60, (4200, 500), q=2.0) * env_exp(int(round(0.60 * SR_FX)), 0.01, 3.5), 0.85),
        (0.15, bronze_bell(0.75, 1650, decay=4.5, bright=1.2), 0.35),
    ])

    # 46. phu_chay (1.0s): talisman igniting
    spark = fft_bandpass(rng.standard_normal(int(0.15 * SR_FX)), 2200, 7500, SR_FX)
    spark /= np.abs(spark).max() + 1e-9
    spark *= env_exp(len(spark), 0.002, 5.0)
    files["du_phong/phu_chay.wav"] = mix_layers(1.0, [
        (0.0, spark, 0.8),
        (0.05, svf_sweep(0.85, (320, 1400), q=1.1) * env_exp(int(round(0.85 * SR_FX)), 0.04, 3.0), 0.85),
        (0.10, paper_rustle(0.45, 1800, 5800, crinkles=18), 0.5),
    ])

    # 47. tran_phap (2.0s): formation activating, layered hum
    n = int(round(2.0 * SR_FX))
    t = np.arange(n) / SR_FX
    hum = (
        0.55 * np.sin(2 * np.pi * 110.0 * t)
        + 0.40 * np.sin(2 * np.pi * 165.0 * t)
        + 0.30 * np.sin(2 * np.pi * 220.0 * t)
        + 0.20 * np.sin(2 * np.pi * 330.0 * t)
    )
    pulse = 0.75 + 0.25 * np.sin(2 * np.pi * 3.5 * t)
    env = np.minimum(1.0, t / 0.5) * np.minimum(1.0, (2.0 - t) / 0.45)
    files["du_phong/tran_phap.wav"] = mix_layers(2.0, [
        (0.0, hum * pulse * env, 0.8),
        (0.25, jade_chime(1.4, 660, decay=2.2), 0.35),
    ])

    # 48. lo_dan (2.0s): alchemy furnace bubbling and flame
    n = int(round(2.0 * SR_FX))
    flame = fft_bandpass(pink_noise(n), 140, 820, SR_FX)
    flame /= np.abs(flame).max() + 1e-9
    layers = [(0.0, flame * 0.65, 1.0)]
    for bt in np.linspace(0.1, 1.75, 14):
        f_b = float(rng.uniform(220, 480))
        bub = sine_sweep(0.055, (f_b, f_b * 1.9), decay=3.5, attack_s=0.005)
        layers.append((float(bt + rng.uniform(-0.03, 0.03)), bub, float(rng.uniform(0.45, 0.85))))
    files["du_phong/lo_dan.wav"] = mix_layers(2.0, layers)

    # 49. linh_thu (1.2s): spirit beast low cry
    n = int(round(1.2 * SR_FX))
    t = np.arange(n) / SR_FX
    f_cry = base.phong((135, 72), n) * (1.0 + 0.04 * np.sin(2 * np.pi * 19 * t))
    pha = 2 * np.pi * np.cumsum(f_cry) / SR_FX
    raw = (np.sin(pha) + 0.65 * np.sin(2 * pha) + 0.45 * np.sin(3 * pha) + 0.25 * np.sin(4 * pha))
    growl = fft_bandpass(raw, 120, 680, SR_FX)
    growl /= np.abs(growl).max() + 1e-9
    files["du_phong/linh_thu.wav"] = growl * env_exp(n, 0.08, 2.2)

    # 50. trong_tran (2.0s): war drum roll
    hit_times = [0.04, 0.24, 0.42, 0.58, 0.72, 0.84, 0.95, 1.05, 1.14, 1.22, 1.30, 1.48]
    layers = []
    for i, ht in enumerate(hit_times):
        gain = 0.45 + 0.55 * (i / (len(hit_times) - 1))
        d_hit = 0.52 if i == len(hit_times) - 1 else 0.28
        layers.append((ht, drum_hit(d_hit, 115, 52, decay=4.5, rim=0.25), gain))
    files["du_phong/trong_tran.wav"] = mix_layers(2.0, layers)

    # 51. dan_mot_not (2.0s): single guqin note
    files["du_phong/dan_mot_not.wav"] = pluck_string(196.0, 2.0, bright=0.496, slide=True)
    return files


# ── Writing & Verification ───────────────────────────────────────────────────

GROUP_PEAKS = {
    "ui": 0.22,           # ~ -13.1 dBFS (quietest)
    "moi_truong": 0.22,   # ~ -13.1 dBFS (calm, low volume)
    "chuyen_canh": 0.45,  # ~ -6.9 dBFS
    "du_phong": 0.56,     # ~ -5.0 dBFS
    "tu_luyen": 0.62,     # ~ -4.1 dBFS
    "thuong": 0.65,       # ~ -3.7 dBFS (loudest, clearly louder than UI)
}


def write_wav(rel_path, samples, sr, target_peak, is_loop=False):
    out_path = OUT / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    y = np.tanh(samples * 1.05)
    if not is_loop:
        fade_out = 0.005 if len(y) / sr <= 0.08 else 0.015
        y = fade_ends(y, fade_in_s=0.003, fade_out_s=fade_out, sr=sr)
    peak = np.abs(y).max()
    if is_loop:
        rms = float(np.sqrt(np.mean(y ** 2)))
        target_rms = 0.055  # ~ -25.2 dBFS calm steady ambience
        if rms > 1e-9:
            y = y * (target_rms / rms)
        new_peak = np.abs(y).max()
        if new_peak > 0.25:
            y = y * (0.25 / new_peak)
    elif peak > 1e-9:
        scale = min(target_peak, MAX_PEAK_AMP) / peak
        y = y * scale
    pcm = np.clip(np.round(y * 32767.0), -32767, 32767).astype("<i2")
    with wave.open(str(out_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def verify_all(expected_files):
    print(f"{'Path':<34} {'Dur(s)':>7} {'SR':>6} {'Peak(dBFS)':>11} {'LoopJump':>10}")
    print("-" * 74)
    failures = []
    for rel_path, expected_sr in expected_files:
        p = OUT / rel_path
        if not p.exists():
            failures.append(f"MISSING: {rel_path}")
            continue
        with wave.open(str(p), "rb") as w:
            ch = w.getnchannels()
            sw = w.getsampwidth()
            sr = w.getframerate()
            nf = w.getnframes()
            raw = w.readframes(nf)
        if ch != 1 or sw != 2 or sr != expected_sr:
            failures.append(f"FORMAT ERROR {rel_path}: ch={ch}, sw={sw}, sr={sr}")
        pcm = np.frombuffer(raw, dtype="<i2")
        peak_int = int(np.abs(pcm).max())
        peak_db = 20.0 * math.log10(peak_int / 32767.0) if peak_int > 0 else -120.0
        if peak_db > MAX_PEAK_DB + 0.01:
            failures.append(f"PEAK TOO HIGH {rel_path}: {peak_db:.2f} dBFS")
        dur = nf / sr
        jump_str = "-"
        if rel_path.startswith("moi_truong/"):
            jump = abs(int(pcm[-1]) - int(pcm[0]))
            jump_str = f"{jump}"
        print(f"{rel_path:<34} {dur:>7.2f} {sr:>6} {peak_db:>10.2f} {jump_str:>10}")

    print("-" * 74)
    print(f"Total verified: {len(expected_files) - len(failures)}/{len(expected_files)}")
    if failures:
        for f in failures:
            print("FAIL:", f)
        raise SystemExit(1)


def main():
    all_groups = [
        ("ui", SR_FX, gen_ui()),
        ("chuyen_canh", SR_FX, gen_chuyen_canh()),
        ("tu_luyen", SR_FX, gen_tu_luyen()),
        ("thuong", SR_FX, gen_thuong()),
        ("moi_truong", SR_AMB, gen_moi_truong()),
        ("du_phong", SR_FX, gen_du_phong()),
    ]
    expected = []
    for group_name, sr, files_dict in all_groups:
        target_peak = GROUP_PEAKS[group_name]
        is_loop = group_name == "moi_truong"
        for rel_path, samples in files_dict.items():
            write_wav(rel_path, samples, sr, target_peak, is_loop=is_loop)
            expected.append((rel_path, sr))
    verify_all(expected)


if __name__ == "__main__":
    main()
