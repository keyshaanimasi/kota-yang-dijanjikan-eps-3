#!/usr/bin/env python3
"""Word timings untuk voiceover Bahasa Indonesia -> words.json + phrases.json.

Versi v2 (Bahasa Indonesia dulu, 30 Nov 2026) — perbaikan dari timing.py Inggris:
1. Hitung suku kata Bahasa Indonesia, BUKAN Inggris:
   - vokal hanya aeiou (y adalah konsonan: "yang" = 1 suku kata, bukan 2).
   - diftong ai/au/oi/ei = 1 suku kata ("main" = 1, "pulau" = 2),
     tapi vokal berurutan lain pisah ("dia" = 2, "sebuah" = 3, "keuangan" = 4).
   - TIDAK ada aturan silent-e Inggris: "sore" = 2, "tempe" = 2 (Inggris menghitung 1).
   - angka diucapkan Bahasa Indonesia ("15" = "lima belas" = 4 suku kata,
     "1919" = "seribu sembilan ratus sembilan belas" = 13).
   Bukti: naskah Kota yang Melarang Bernyanyi (104 kata, 46,37 dtk) —
   Inggris menghitung 234 suku kata, Indonesia 243. Selisih 9 suku kata itu
   cukup menggeser alignment beberapa detik kalau dibiarkan.
2. Whisper pakai model multilingual "base" + language="id",
   bukan "base.en" (Inggris saja, dulu gagal untuk suara Papa).
3. Kecepatan bicara Indonesia terukur 2,24 kata/detik (Kota: 104 kata / 46,37 dtk),
   bukan 3,7 kata/detik seperti rumus Inggris. Jadi patokan naskah:
   20 dtk ~ 45 kata, 30 dtk ~ 67 kata, 46 dtk ~ 104 kata, 60 dtk ~ 135 kata.

Usage:
  python3 tools/timing.py voice.mp3 [script.txt] [--out work/] [--lang id]

1. Kalau faster-whisper atau openai-whisper ada, transkrip dengan word timestamps (terbaik).
2. Kalau tidak, butuh teks naskah: deteksi segmen bicara dari silence (ffmpeg silencedetect),
   pecah naskah jadi frasa di tanda baca, lalu cocokkan frasa ke segmen dengan DP
   yang mencocokkan jumlah suku kata dengan durasi segmen.
Selalu cek phrases.json dengan gelombang audio; betulkan manual kalau frasa jatuh di jeda yang salah.
"""
import json, re, subprocess, sys, os

# --- Angka -> kata Bahasa Indonesia (untuk hitung suku kata) ---
_SATUAN = ["", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan"]
def _num_words_id(n):
    """Bilangan bulat 0..99999 -> kata Indonesia, mis. 15 -> 'lima belas'."""
    if n == 0:
        return "nol"
    if n < 0:
        return "minus " + _num_words_id(-n)
    parts = []
    def _ratus(x):
        out = []
        if x >= 100:
            r = x // 100
            out.append("seratus" if r == 1 else _SATUAN[r] + " ratus")
            x %= 100
        if x >= 20:
            out.append(_SATUAN[x // 10] + " puluh")
            x %= 10
            if x:
                out.append(_SATUAN[x])
        elif x >= 11:
            out.append(_SATUAN[x - 10] + " belas")
        elif x == 10:
            out.append("sepuluh")
        elif x == 1:
            out.append("satu")
        elif x > 1:
            out.append(_SATUAN[x])
        return " ".join(out)
    if n >= 1000:
        r = n // 1000
        parts.append("seribu" if r == 1 else _ratus(r) + " ribu")
        n %= 1000
    if n:
        parts.append(_ratus(n))
    return " ".join(parts)

DIFTONG = {"ai", "au", "oi", "ei"}

def syll(w):
    """Jumlah suku kata Bahasa Indonesia untuk satu kata."""
    if not w:
        return 1
    raw = w.strip().lower()
    # Angka (murni digit, boleh pakai titik/koma ribuan): ucapkan sebagai kata Indonesia.
    digits = re.sub(r"[.,]", "", raw)
    if digits.isdigit():
        try:
            return sum(syll(x) for x in _num_words_id(int(digits)).split())
        except ValueError:
            return 1
    w = re.sub(r"[^a-z]", "", raw)
    if not w:
        return 1
    n, i = 0, 0
    while i < len(w):
        if w[i] in "aeiou":
            if i + 1 < len(w) and w[i:i + 2] in DIFTONG:
                n += 1
                i += 2
            else:
                n += 1
                i += 1
        else:
            i += 1
    return max(1, n)

def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout)

def speech_segments(path, db=-35, mind=0.12):
    err = subprocess.run(["ffmpeg", "-i", path, "-af", f"silencedetect=n={db}dB:d={mind}", "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    D = duration(path); segs = []; cur = 0.0
    for s, e in zip(starts, ends + [D] * (len(starts) - len(ends))):
        if s - cur > 0.08: segs.append([cur, s])
        cur = e
    if D - cur > 0.08: segs.append([cur, D])
    return segs, D

def whisper_words(path, lang="id"):
    model = "base"  # multilingual, bukan base.en (Inggris saja)
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel(model, compute_type="int8")
        segs, _ = m.transcribe(path, language=lang, word_timestamps=True)
        return [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
    except Exception:
        pass
    try:
        import whisper
        r = whisper.load_model(model).transcribe(path, language=lang, word_timestamps=True)
        return [{"w": w["word"].strip(), "s": round(w["start"], 3), "e": round(w["end"], 3)} for s in r["segments"] for w in s["words"]]
    except Exception:
        return None

def align(script, segs):
    # Frasa: pecah setelah , . ; : ! ? ... — dan penutup kutip. "..." dihitung sebagai akhir kalimat.
    text = script.replace("\n", " ").replace("…", ".").replace("—", ",")
    raw = re.findall(r"[^,.;:!?]+[,.;:!?\"”']*", text)
    phrases = [p.strip() for p in raw if p.strip()]
    P, S = len(phrases), len(segs)
    syl = [sum(syll(w) for w in p.split()) for p in phrases]
    tot_syl = sum(syl); tot_dur = sum(e - s for s, e in segs); rate = tot_syl / tot_dur
    import functools
    INF = 1e9
    @functools.lru_cache(None)
    def best(i, j):
        if i == P and j == S: return (0.0, ())
        if i == P or j == S: return (INF, ())
        out = (INF, ())
        for k in range(i + 1, min(P, i + 4) + 1):          # 1-3 frasa dalam satu segmen
            for l in range(j + 1, min(S, j + 3) + 1):      # atau satu kelompok di 1-2 segmen
                if k - i > 1 and l - j > 1: continue
                d = segs[l - 1][1] - segs[j][0]; s_ = sum(syl[i:k]) / rate
                cost = (d - s_) ** 2 / max(d, 0.3)
                # akhir kalimat di tengah segmen itu tidak mungkin (narator berhenti di sana);
                # jeda panjang di tengah satu frasa juga tidak mungkin
                cost += sum(0.35 for m in range(i, k - 1) if re.search(r"[.!?][\"”']?$", phrases[m]))
                cost += sum(1.5 * (segs[m + 1][0] - segs[m][1]) for m in range(j, l - 1))
                sub = best(k, l)
                if sub[0] + cost < out[0]: out = (sub[0] + cost, ((i, k, j, l),) + sub[1])
        return out
    cost, plan = best(0, 0)
    words, phr = [], []
    for i, k, j, l in plan:
        a, b = segs[j][0], segs[l - 1][1]
        text = " ".join(phrases[i:k]); ws = text.split(); sy = [syll(w) for w in ws]; T = sum(sy); t = a
        phr.append({"text": text, "s": round(a, 3), "e": round(b, 3)})
        for w, s_ in zip(ws, sy):
            d = (b - a) * s_ / T; words.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)}); t += d
    return words, phr, cost

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "."
    lang = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "id"
    os.makedirs(out, exist_ok=True)
    audio = args[0]; script = open(args[1]).read() if len(args) > 1 and os.path.exists(args[1]) else (args[1] if len(args) > 1 else None)
    words = whisper_words(audio, lang=lang)
    segs, D = speech_segments(audio)
    if words:
        phr = []; cur = []
        for w in words:
            cur.append(w)
            if re.search(r"[,.;:!?]$", w["w"]): phr.append({"text": " ".join(x["w"] for x in cur), "s": cur[0]["s"], "e": cur[-1]["e"]}); cur = []
        if cur: phr.append({"text": " ".join(x["w"] for x in cur), "s": cur[0]["s"], "e": cur[-1]["e"]})
        src = f"whisper-{lang}"
    elif script:
        words, phr, cost = align(script, segs); src = f"silence-align-id (cost {cost:.2f})"
    else:
        print("NO_ASR: no whisper available and no script given. Ask the user for the script text (or install faster-whisper)."); sys.exit(2)
    json.dump(words, open(os.path.join(out, "words.json"), "w"), indent=1, ensure_ascii=False)
    json.dump({"duration": D, "frames30": int(round(D * 30)), "source": src, "segments": segs, "phrases": phr}, open(os.path.join(out, "phrases.json"), "w"), indent=1, ensure_ascii=False)
    print(f"source={src} duration={D:.2f}s frames={int(round(D*30))}")
    for p in phr: print(f"{p['s']:6.2f}-{p['e']:6.2f}  f{int(p['s']*30):4d}-{int(p['e']*30):4d}  {p['text']}")
