#!/usr/bin/env python3
"""Mix voice + music + SFX to mix_raw.wav (the file finish.sh loudnorms).

Rules (skill 4.7):
- Music at 25% of the voice's gated RMS  (-12.0 dB) — Papa's correction 30 Nov 2026, -6 dB was too loud.
- SFX at 50% of the voice's gated RMS, peaks capped at 0.7x the voice peak.
- NO ducking, NO compression: only one linear gain per stem, then ONE linear
  gain plus a peak limiter on the whole mix (-1 dBFS = 0.891).
- Prints the measured levels so the -6.0 dB lock can be confirmed.

Usage: python3 mix.py voice.mp3 music.wav sfx.wav [out.wav]
"""
import sys, subprocess
import numpy as np

SR = 48000
LIMIT = 0.891  # -1 dBFS peak limiter

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path,
                          "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def gated_rms(x):
    """RMS over samples above 10% of the peak (the gated part of the voice)."""
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    if peak == 0:
        return 0.0, 0.0
    gate = np.abs(x) > 0.1 * peak
    if gate.sum() < 100:  # degenerate: fall back to plain RMS
        return float(np.sqrt(np.mean(x ** 2))), peak
    return float(np.sqrt(np.mean(x[gate] ** 2))), peak

def main():
    voice_f, music_f, sfx_f = sys.argv[1:4]
    out = sys.argv[4] if len(sys.argv) > 4 else "mix_raw.wav"
    voice = load(voice_f)
    music = load(music_f)
    sfx = load(sfx_f)
    n = len(voice)
    # pad / trim stems to the voice length
    def fit(x):
        y = np.zeros(n, np.float32)
        y[:min(n, len(x))] = x[:n]
        return y
    music, sfx = fit(music), fit(sfx)

    v_rms, v_peak = gated_rms(voice)
    m_rms, m_peak = gated_rms(music)
    s_rms, s_peak = gated_rms(sfx)
    print(f"voice: gated RMS={v_rms:.4f} peak={v_peak:.3f}")
    print(f"music: gated RMS={m_rms:.4f} peak={m_peak:.3f} (before gain)")
    print(f"sfx:   gated RMS={s_rms:.4f} peak={s_peak:.3f} (before gain)")

    # one linear gain per stem so each stem's gated RMS = 50% of the voice's
    g_music = (0.25 * v_rms / m_rms)  # Papa 30 Nov 2026: -12 dB, bukan -6 dB if m_rms > 0 else 0.0
    g_sfx = (0.5 * v_rms / s_rms) if s_rms > 0 else 0.0
    music *= g_music
    sfx *= g_sfx
    # SFX peaks capped at 0.7x the voice peak (linear gain only, no compression)
    s_peak2 = float(np.max(np.abs(sfx))) if len(sfx) else 0.0
    if s_peak2 > 0.7 * v_peak and s_peak2 > 0:
        g_cap = 0.7 * v_peak / s_peak2
        sfx *= g_cap
        print(f"sfx peak capped: extra gain {g_cap:.3f}")
    # verify the lock
    m_rms2, _ = gated_rms(music)
    s_rms2, s_peak3 = gated_rms(sfx)
    print(f"music: gain={g_music:.3f} gated RMS after={m_rms2:.4f} "
          f"({20 * np.log10(m_rms2 / v_rms):.1f} dB vs voice, target -12.0 dB)")
    print(f"sfx:   gain={g_sfx:.3f} gated RMS after={s_rms2:.4f} "
          f"({20 * np.log10(s_rms2 / v_rms):.1f} dB vs voice) peak={s_peak3:.3f} "
          f"(cap 0.7x voice peak = {0.7 * v_peak:.3f})")

    mix = voice + music + sfx
    peak = float(np.max(np.abs(mix)))
    if peak > LIMIT:
        g_lim = LIMIT / peak
        mix *= g_lim
        print(f"peak limiter: mix peak {peak:.3f} -> {LIMIT:.3f} (linear gain {g_lim:.3f})")
    else:
        print(f"peak limiter: not needed, mix peak {peak:.3f} <= {LIMIT:.3f}")
    # short fade-out to avoid a click at the end
    fade = int(0.04 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(f"wrote {out} ({len(pcm) / SR:.2f} s)")

if __name__ == "__main__":
    main()
