"""@shakynto Instagram only: a short vibe reel. An original cartoon character dances to a bhangra-style beat made right here
(no copyrighted song), with one funny, relatable Bangla line on screen. Gemini writes the line and caption; a bank is the fallback.
Posts only to Instagram (the Instagram profile linked to the Shakynto Facebook Page). DRAFT=1 only makes the video."""
import datetime, json, os, random, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; ENGINE = HERE.parent / 'engine'
sys.path[:0] = [str(ROOT)]
import studio as S   # noqa: E402

BANK = [
    ('যখন মা বলে "তোর সব বন্ধুরা চাকরি পেয়ে গেছে" 🙂', 'মায়ের এই ডায়লগ কার কার বাসায় চলে? 😂'),
    ('বেতন ঢোকার পরের ৫ মিনিট আমি:', 'এই খুশি মাত্র ৫ মিনিটের 😭💸'),
    ('পরীক্ষা শেষ, রেজাল্ট এখনো দেয়নি, তখন আমি:', 'জীবনের সবচেয়ে শান্তির সময় 😌'),
    ('ওয়াইফাই আবার চলে আসলে আমি:', 'লোডশেডিং জিতলো না আজ 😎'),
    ('শুক্রবার সকালে অ্যালার্ম না বাজলে আমি:', 'শুক্রবারের আনন্দ আলাদা 🥳'),
    ('বিয়ের দাওয়াতে খাবারের ডাক পড়লে আমি:', 'বিরিয়ানি > সবকিছু 🍛'),
    ('আম্মু বাসায় নাই শুনে আমি:', 'কে কে এরকম? 😂'),
    ('ঈদের সালামি গুনতে বসে আমি:', 'এবার কত পেলে? 💸'),
]
COLORS = [0xe4572e, 0x2f9e5b, 0x3a7bd5, 0xd6409f, 0xffb703, 0x8338ec, 0x06d6a0]


def idea(done):
    try:
        j = S.ask_json('You write for a Bangladeshi Instagram reels page (@shakynto). The video: an original cartoon character dancing happily to a '
                       'bhangra beat. Write ONE short funny, relatable on-screen line in natural Bangla (everyday Bangladeshi life: family, exams, '
                       'salary, food, load-shedding, Eid, friends), max 60 characters, usually ending with "আমি:" meme style. No politics, religion, '
                       'insults, or real people. Also a post caption (one Bangla line with 1-2 emoji, a question to get comments). '
                       f'Do not repeat these: {list(done)[-40:]}. Answer JSON: {{"line": "...", "caption": "..."}}', 1.0)
        if j and j.get('line') and len(j['line']) <= 80 and j['line'] not in done: return j['line'], j.get('caption', '')
    except Exception as e:
        print('Gemini line failed:', e)
    left = [b for b in BANK if b[0] not in done] or BANK
    return random.choice(left)


def beat(path, secs, bpm, seed):
    """A bhangra-style loop: dhol (deep bass + slap), chimta clicks, a tumbi-like plucked riff. Made from scratch, free to use."""
    sr = 44100; n = int(secs * sr); t = np.arange(n) / sr; out = np.zeros(n); B = 60 / bpm; R = random.Random(seed)
    def add(at, sig):
        i = int(at * sr); j = min(n, i + len(sig)); out[i:j] += sig[:j - i]
    tt = np.arange(int(0.5 * sr)) / sr
    dhol_lo = np.sin(2 * np.pi * (70 * np.exp(-tt * 8) + 45) * tt) * np.exp(-tt * 7) * 0.9
    dhol_hi = (np.random.default_rng(1).standard_normal(len(tt)) * np.exp(-tt * 40) * 0.35 + np.sin(2 * np.pi * 320 * tt) * np.exp(-tt * 25) * 0.4)
    chim = np.random.default_rng(2).standard_normal(int(0.08 * sr)) * np.exp(-np.arange(int(0.08 * sr)) / sr * 60) * 0.18
    scale = [0, 2, 4, 7, 9, 12, 14]; base = 293.66
    riff = [R.choice(scale) for _ in range(8)]
    def pluck(freq, dur=0.35):
        k = np.arange(int(dur * sr)) / sr
        return (np.sin(2 * np.pi * freq * k) + 0.5 * np.sin(4 * np.pi * freq * k) + 0.25 * np.sin(6 * np.pi * freq * k)) * np.exp(-k * 9) * 0.22
    bar = 0.0
    while bar < secs:
        for step, (lo, hi) in enumerate([(1, 0), (0, 1), (0, 0), (1, 1), (1, 0), (0, 1), (1, 0), (0, 1)]):   # chaal rhythm in 8ths
            at = bar + step * B / 2
            if at >= secs: break
            if lo: add(at, dhol_lo)
            if hi: add(at, dhol_hi)
            add(at, chim * (1 if step % 2 else 0.5))
            if step % 2 == 0: add(at, pluck(base * 2 ** (riff[(int(bar / (4 * B)) * 4 + step // 2) % 8] / 12)))
        bar += 4 * B
    out = np.tanh(out * 1.2) * 0.8
    fade = int(0.5 * sr); out[-fade:] *= np.linspace(1, 0, fade)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())


def main():
    log = json.loads(S.LOG.read_text('utf8')) if S.LOG.exists() else []
    done = {x.get('title') for x in log if 'igvibe' in str(x.get('day', ''))}
    line, caption = idea(done)
    seed = random.randrange(1000); dur = 61 + seed % 6;   # never under one minute
    bpm = random.choice([96, 100, 104])
    # one locked style (same character, same stage) so the page is recognisable; only the moves, beat and light colour change
    p = dict(dur=dur, bpm=bpm, shirt=0xe4572e, pants=0x1d3557, look='dusk', stage=[0xff4fa3, 0x4fd1ff, 0xffd23f][seed % 3], seed=seed, skin=0)
    src = (HERE / 'shots.js').read_text('utf8')
    a, b = src.index('/*PARAMS*/') + len('/*PARAMS*/'), src.index('/*END*/')
    (ENGINE / 'src' / 'shots.js').write_text(src[:a] + json.dumps(p) + src[b:], 'utf8')
    h = ENGINE / 'index.html'; h.write_text(h.read_text('utf8').replace('ভাবো তো যদি</', '@shakynto</'), 'utf8')   # this page's own label
    (ENGINE / 'bn.json').write_text(json.dumps(dict(duration=dur, map=[[0, 0], [dur, dur]], captions=[[0.2, line, dur]])), 'utf8')
    d = ROOT / 'videos' / ('igvibe-' + datetime.datetime.now().strftime('%Y-%m-%d-%H%M%S')); d.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, GL='swiftshader')
    subprocess.run(['node', 'render.mjs', 'video', str(d / 'silent.mp4'), '30'], cwd=ENGINE, env=env, check=True)
    beat(d / 'beat.wav', dur, bpm, seed)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(d / 'silent.mp4'), '-i', str(d / 'beat.wav'), '-vf', 'scale=1080:1920:flags=lanczos',
                    '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(d / 'video.mp4')], check=True)
    print('Made', d / 'video.mp4', '|', line)
    if os.environ.get('DRAFT'): return
    cap = f"{line}\n\n{caption}\n\nফলো করো @shakynto 🎵\n#bangladesh #banglafunny #relatable #cartoon #reels"
    c = S.fb_settings(); ig = S.instagram(c['page'], c['token'], '', cap, d / 'video.mp4', thumb_ms=1500)   # cover: the dance with the funny line on screen
    if not ig: raise SystemExit('Instagram post failed')
    day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).date().isoformat()
    log = json.loads(S.LOG.read_text('utf8')) if S.LOG.exists() else []
    S.LOG.write_text(json.dumps(log + [dict(day=day + ' igvibe', title=line, video='', fb='', ig=ig)], ensure_ascii=False, indent=1), 'utf8')


if __name__ == '__main__':
    main()
