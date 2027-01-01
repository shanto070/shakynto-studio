"""০৯ সাউন্ড ইফেক্ট (MMAudio এর বদলে) + ১০ মিউজিক (ACE-Step এর বদলে) + মিক্সিং।
সব শব্দ কোড দিয়ে তৈরি, তাই কপিরাইটের ঝামেলা নেই এবং GPU লাগে না।
assets/sfx/<নাম>.wav বা assets/music/ এ নিজের ফাইল রাখলে সেগুলোই ব্যবহার হবে।"""
import random, subprocess, wave
from pathlib import Path
import numpy as np

SR = 44100
ROOT = Path(__file__).resolve().parent
rng = np.random.default_rng(7)


def _env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(r, 1e-4))


def _lowpass(x, k):
    k = max(1, int(k)); return np.convolve(x, np.ones(k) / k, mode="same")


def sfx_whoosh(d=0.42):
    n = int(SR * d); noise = rng.standard_normal(n)
    out = np.zeros(n); seg = n // 12
    for j in range(12):                       # ফিল্টার খুলতে খুলতে বন্ধ হয়
        k = int(40 - 34 * np.sin(np.pi * j / 11))
        out[j * seg:(j + 1) * seg] = _lowpass(noise, k)[j * seg:(j + 1) * seg]
    return out * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.9


def sfx_pop(d=0.12):
    n = int(SR * d); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 30) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.04) * 0.8


def sfx_riser(d=1.0):
    n = int(SR * d); t = np.arange(n) / SR
    f = 200 + 900 * (t / d) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    return (tone + _lowpass(rng.standard_normal(n), 6) * 0.35) * (t / d) ** 2


def sfx_ding(d=0.9):
    n = int(SR * d); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(1318, .5), (2637, .25), (3951, .1)])
    return x * _env(n, 0.003, 0.25) * 0.7


def sfx_boom(d=0.8):
    n = int(SR * d); t = np.arange(n) / SR
    f = 110 * np.exp(-t * 6) + 38
    return np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * _env(n, 0.003, 0.22) * 0.9


SFX = {"whoosh": sfx_whoosh, "pop": sfx_pop, "riser": sfx_riser, "ding": sfx_ding, "boom": sfx_boom}


def load_wav(path):
    path = Path(path)
    tmp = path.with_name(path.stem + ".mono.wav")   # যেকোনো ফরম্যাট → ৪৪.১kHz মনো
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), str(tmp)], check=True)
    with wave.open(str(tmp)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def get_sfx(name):
    own = ROOT / "assets" / "sfx" / f"{name}.wav"
    return load_wav(own) if own.exists() else SFX[name]()


def music_procedural(seconds, seed=None):
    """নরম লো-ফাই বিট: কর্ড, প্লাক, কিক, হাই-হ্যাট।"""
    r = np.random.default_rng(seed)
    bpm = r.choice([92, 100, 108]); beat = 60 / bpm
    n = int(SR * (seconds + 1)); out = np.zeros(n)
    prog = r.choice([[57, 53, 48, 55], [50, 57, 53, 48], [52, 48, 55, 50]])  # MIDI root notes
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    bar = beat * 4; t_bar = int(SR * bar)
    for b in range(int(seconds / bar) + 2):
        root = prog[b % 4]; s = b * t_bar
        if s >= n: break
        L = min(t_bar, n - s); t = np.arange(L) / SR
        pad = sum(np.sin(2 * np.pi * midi(root + iv) * t) for iv in (0, 3 if b % 2 else 4, 7, 12)) / 4
        out[s:s + L] += pad * 0.18 * np.minimum(1, t / 0.3)
        for k in range(8):                                   # প্লাক
            ps = s + int(k * beat / 2 * SR); pl = int(SR * 0.3)
            if ps + pl >= n or r.random() < 0.35: continue
            note = root + 12 + r.choice([0, 3, 7, 10, 12])
            tt = np.arange(pl) / SR
            out[ps:ps + pl] += np.sin(2 * np.pi * midi(note) * tt) * _env(pl, 0.005, 0.12) * 0.12
        for k in range(4):                                   # কিক আর হ্যাট
            ks = s + int(k * beat * SR)
            if k in (0, 2) and ks + 8000 < n:
                kl = 8000; tt = np.arange(kl) / SR
                out[ks:ks + kl] += np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt * 25) + 45) / SR) * _env(kl, 0.002, 0.09) * 0.5
            hs = ks + int(beat / 2 * SR)
            if hs + 2000 < n:
                out[hs:hs + 2000] += np.diff(rng.standard_normal(2001)) * _env(2000, 0.001, 0.015) * 0.05
    return out[:int(SR * seconds)]


def pick_music(seconds, cfg):
    d = ROOT / cfg["audio"].get("music_dir", "assets/music")
    files = [f for f in d.glob("*") if f.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg")] if d.exists() else []
    if files:
        m = load_wav(random.choice(files))
        m = np.tile(m, int(seconds * SR / len(m)) + 1)[:int(seconds * SR)]
        return m / (np.abs(m).max() + 1e-6) * 0.6
    return music_procedural(seconds)


def _place(track, clip, at, gain=1.0):
    s = int(at * SR)
    if s < 0: clip, s = clip[-s:], 0
    e = min(len(track), s + len(clip))
    if e > s: track[s:e] += clip[:e - s] * gain


def mix(script, out, cfg):
    total = script["total"]; n = int(SR * total)
    voice, fx = np.zeros(n), np.zeros(n)
    events = []
    for i, sc in enumerate(script["scenes"]):
        _place(voice, load_wav(sc["voice"]), sc["voice_at"])
        if not cfg["audio"].get("sfx", True): continue
        if i == 0: events.append(("boom", sc["start"], 0.55))
        else: events.append(("whoosh", sc["start"] - 0.18, 0.45))
        if sc["type"] == "big": events.append(("riser", sc["start"] - 0.95, 0.3)); events.append(("boom", sc["start"] + 0.35, 0.45))
        if sc["type"] == "stat": events.append(("pop", sc["start"] + 0.4, 0.5))
        if sc["type"] in ("bars", "list"):
            for k in range(len(sc.get("items", []))): events.append(("pop", sc["start"] + 0.5 + k * 0.35, 0.35))
        if sc["type"] == "cta": events.append(("ding", sc["start"] + 0.2, 0.4))
    cache = {}
    for name, at, g in events:
        cache.setdefault(name, get_sfx(name)); _place(fx, cache[name], at, g)
    script["sfx_events"] = events
    music = pick_music(total, cfg) * cfg["audio"].get("music_volume", 0.16) / 0.16 * 0.22
    # ভয়েস চলার সময় মিউজিক নিচে নামানো (ducking)
    win = int(SR * 0.05); lvl = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, mode="same"))
    duck = 1 - 0.6 * np.clip(lvl / 0.05, 0, 1)
    duck = np.convolve(duck, np.ones(int(SR * 0.2)) / int(SR * 0.2), mode="same")
    fade = np.ones(n); fl = int(SR * 0.8); fade[-fl:] = np.linspace(1, 0, fl)
    mixd = voice + fx * 0.55 + music[:n] * duck * fade
    mixd = mixd / max(1.0, np.abs(mixd).max() / 0.95)
    st = (np.stack([mixd, mixd], 1) * 32767).astype(np.int16)
    raw = Path(out).with_suffix(".raw.wav")
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1:LRA=9",
                    "-ar", str(SR), str(out)], check=True)
    return out
