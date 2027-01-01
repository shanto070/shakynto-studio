"""ভয়েস + ০১ Rough Cut।
ক্রম: Studio এর Gemini ভয়েস (চ্যানেলের চেনা কণ্ঠ) → Microsoft নিউরাল বাংলা → অফলাইন espeak (শুধু টেস্টের জন্য)।
প্রতিটা দৃশ্যের ভয়েস আলাদা বানানো হয়, তারপর শুরু-শেষের চুপ আর লম্বা বিরতি কেটে ছোট করা হয়।"""
import asyncio, ctypes, subprocess, wave
from pathlib import Path


def _ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def tts_edge(text, out, voice, rate):
    import edge_tts
    async def go():
        await edge_tts.Communicate(text, voice, rate=rate).save(str(out))
    asyncio.run(go())


def tts_espeak(text, out):
    import espeakng_loader as L
    lib = ctypes.CDLL(L.get_library_path())
    buf = bytearray()
    CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
    def cb(wav, n, ev):
        if n > 0:
            buf.extend(ctypes.string_at(wav, n * 2))
        return 0
    keep = CB(cb)
    sr = lib.espeak_Initialize(2, 0, L.get_data_path().encode(), 0)
    lib.espeak_SetSynthCallback(keep)
    lib.espeak_SetVoiceByName(b"bn")
    lib.espeak_SetParameter(1, 155, 0)   # গতি
    lib.espeak_SetParameter(3, 55, 0)    # পিচ
    t = text.encode()
    lib.espeak_Synth(t, len(t) + 1, 0, 0, 0, 0x1000, None, None)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(buf))


def rough_cut(src, dst, max_pause=0.35):
    """শুরু-শেষের চুপ ফেলে দেয়, মাঝের লম্বা বিরতি max_pause এ নামিয়ে আনে।"""
    f = (f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
         f"silenceremove=stop_periods=-1:stop_duration={max_pause}:stop_threshold=-45dB:stop_silence={max_pause},"
         f"areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
         f"loudnorm=I=-15:TP=-1.5:LRA=7,aresample=44100")
    _ff("-i", str(src), "-af", f, "-ac", "1", str(dst))


def tts_gemini(text, out, voice=None):
    import studio as S
    c = S.settings()
    if not c.get("gemini_key"):
        raise RuntimeError("no gemini key")
    S.speak(text, Path(out), {**c, "voice": voice or c["voice"]})


ENGINES = ["gemini", "edge", "espeak"]


def make_voice(script, work, cfg):
    vc, rc = cfg["voice"], cfg["rough_cut"]
    work = Path(work); work.mkdir(parents=True, exist_ok=True)
    order = ENGINES[ENGINES.index(vc.get("engine", "gemini")):]
    engine = order[0]
    for i, sc in enumerate(script["scenes"]):
        clean = work / f"v{i}.wav"
        while True:
            try:
                if engine == "gemini":
                    raw = work / f"v{i}_raw.wav"; tts_gemini(sc["say"], raw, vc.get("gemini_voice"))
                elif engine == "edge":
                    raw = work / f"v{i}_raw.mp3"; tts_edge(sc["say"], raw, vc["edge_voice"], vc.get("rate", "+0%"))
                else:
                    raw = work / f"v{i}_raw.wav"; tts_espeak(sc["say"], raw)
                break
            except Exception as e:
                nxt = order[order.index(engine) + 1] if engine != order[-1] else None
                if not nxt:
                    raise
                print(f"[voice] {engine} failed ({str(e)[:80]}), trying {nxt}")
                engine = nxt   # একবার বদলালে বাকি দৃশ্যেও একই কণ্ঠ থাকে
        if engine != order[0] and i > 0 and not script.get("_redo"):
            script["_redo"] = True   # মাঝপথে কণ্ঠ বদলালে সব দৃশ্য নতুন কণ্ঠে আবার বানাও
            vc2 = dict(vc, engine=engine)
            return make_voice(script, work, dict(cfg, voice=vc2))
        rough_cut(raw, clean, rc.get("max_pause", 0.35))
        sc["voice"] = str(clean)
        sc["voice_dur"] = duration(clean)
    script["voice_engine"] = engine
    return script
