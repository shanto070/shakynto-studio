"""Bhabo To Jodi (ভাবো তো যদি): Zach D. Films ধাঁচের 3D "যদি/কেন" শর্টস, claude-animation-skills এর zach-d-films ইঞ্জিন দিয়ে।
প্রতিটা পর্ব = episodes/<id>/shots.js (3D শট, ইঞ্জিনের নিজস্ব ফরম্যাট) + episode.json (বাংলা লাইন, প্রতিটার গল্প-সময় start/end)।
কণ্ঠ Microsoft এর বাংলা ছেলের কণ্ঠ, শব্দ-সময় ধরে ১-৩ শব্দের ক্যাপশন; কণ্ঠের সময় গল্পের সময়ে মেলানো হয় যাতে প্রতিটা লাইন নিজের শটে পড়ে।
চালানো:  DRAFT=1 python zachd/make.py   |   EPISODE=<id> python zachd/make.py"""
import asyncio, datetime, json, os, re, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT)]
from autoedit import voice as V, audio as A   # noqa: E402

ENGINE = HERE / 'engine'
MARK = 'bhabo' + (('-' + os.environ['SLOT']) if os.environ.get('SLOT') else '')
LOG = ROOT / 'titles.json'


def titles():
    return json.loads(LOG.read_text('utf8')) if LOG.exists() else []


def pick():
    want = os.environ.get('EPISODE', '').strip()
    done = {x.get('title') for x in titles() if ' bhabo' in str(x.get('day', ''))}
    for d in sorted((HERE / 'episodes').iterdir(), key=lambda p: p.stat().st_mtime):
        e = json.loads((d / 'episode.json').read_text('utf8'))
        if not want and (e.get('kind') == 'ig') != (os.environ.get('TARGET') == 'ig'): continue   # Instagram episodes only for Instagram
        if (want and e['id'] == want) or (not want and e['title'] not in done):
            return d, e
    return None, None


async def speak(text, mp3):
    import edge_tts
    words = []
    c = edge_tts.Communicate(text, os.environ.get('VOICE', 'bn-BD-PradeepNeural'), rate='+4%', boundary='WordBoundary')
    with open(mp3, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio': f.write(ch['data'])
            elif ch['type'] == 'WordBoundary': words.append({'w': ch['text'], 's': ch['offset'] / 1e7, 'e': (ch['offset'] + ch['duration']) / 1e7})
    return words


def wav_len(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()


def voice(e, d):
    d.mkdir(parents=True, exist_ok=True); t, pieces, caps, mp = .3, [], [], [[0.0, 0.0]]
    for i, L in enumerate(e['lines']):
        mp3, wv = d / f'l{i}.mp3', d / f'l{i}.wav'
        words = asyncio.run(speak(L['say'], mp3))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(mp3), '-ac', '1', '-ar', '44100', str(wv)], check=True)
        du = wav_len(wv); start = t
        mp.append([round(start, 3), L['start']])                     # line starts on its first shot
        keys = [k for k in L.get('key', '').split() if k]
        g = []
        for k, w in enumerate(words):                                 # captions: 1 to 3 words, cut at punctuation
            g.append(w)
            if len(g) == 3 or re.search(r'[।,?!]$', w['w']) or k == len(words) - 1:
                txt = ' '.join(x['w'] for x in g)
                caps.append([round(start + g[0]['s'], 2), txt, round(start + g[-1]['e'] + .15, 2), keys]); g = []
        pieces.append((start, wv)); t = start + du + .35
        mp.append([round(start + du + .2, 3), L['end']])
    total = round(t + .6, 2); mp.append([total, e['lines'][-1]['end'] + .01])
    for k in range(len(caps) - 1):                                    # no gap flicker between captions of a line
        if 0 < caps[k + 1][0] - caps[k][2] < .25: caps[k][2] = caps[k + 1][0]
    return {'duration': total, 'map': mp, 'captions': caps}, pieces


def sound(e, bn, pieces, out):
    n = int(A.SR * bn['duration']); vo, fx = np.zeros(n), np.zeros(n)
    for st, wv in pieces: A._place(vo, A.load_wav(wv), st)
    for i, (st, _) in enumerate(pieces): A._place(fx, A.get_sfx('boom' if i == 0 else 'whoosh'), st - (0 if i == 0 else .15), .45 if i == 0 else .3)
    music = A.music_procedural(bn['duration'], seed=11) * .16
    win = int(A.SR * .05); lvl = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, mode='same'))
    duck = np.convolve(1 - .6 * np.clip(lvl / .05, 0, 1), np.ones(int(A.SR * .2)) / int(A.SR * .2), mode='same')
    m = vo + fx * .5 + music[:n] * duck; m = m / max(1.0, np.abs(m).max() / .95)
    raw = out.with_suffix('.raw.wav')
    with wave.open(str(raw), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(A.SR); w.writeframes((np.stack([m, m], 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af', 'loudnorm=I=-14:TP=-1.5', str(out)], check=True)


def main():
    src, e = pick()
    if not e: return print('No new Bhabo To Jodi episode waiting.')
    print('Episode:', e['title'])
    d = ROOT / 'videos' / ('bhabo-' + datetime.datetime.now().strftime('%Y-%m-%d-%H%M%S')); d.mkdir(parents=True, exist_ok=True)
    if os.environ.get('POST_DRAFT'):                        # post the video already made as a draft (bhabo-preview branch), no new render
        subprocess.run(['git', 'fetch', '-q', '--depth', '1', 'origin', 'bhabo-preview'], cwd=ROOT, check=True)
        (d / 'video.mp4').write_bytes(subprocess.run(['git', 'show', 'FETCH_HEAD:draft.mp4'], cwd=ROOT, capture_output=True, check=True).stdout)
        return post(e, d)
    shutil.copy(src / 'shots.js', ENGINE / 'src' / 'shots.js')
    bn, pieces = voice(e, d / 'voice'); (ENGINE / 'bn.json').write_text(json.dumps(bn, ensure_ascii=False), 'utf8')
    sound(e, bn, pieces, d / 'sound.wav')
    env = dict(os.environ, GL='swiftshader')
    subprocess.run(['node', 'render.mjs', 'stills', f"{min(12, bn['duration'] / 2):.1f}", str(d / 'thumb')], cwd=ENGINE, env=env, check=True)
    subprocess.run(['node', 'render.mjs', 'video', str(d / 'silent.mp4'), os.environ.get('FPS') or '30'], cwd=ENGINE, env=env, check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(d / 'silent.mp4'), '-i', str(d / 'sound.wav'), '-map', '0:v', '-map', '1:a',
                    '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(d / 'video.mp4')], check=True)
    th = next((d / 'thumb').glob('*.png')); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(th), str(d / 'thumbnail.jpg')], check=True)
    print('Made', d / 'video.mp4')
    if os.environ.get('DRAFT'): return
    post(e, d)


def post(e, d):
    if os.environ.get('TARGET') == 'ig': return post_ig(e, d)
    if not os.environ.get('BHABO_PAGE_TOKEN'): return print('No BHABO_PAGE_TOKEN secret yet, so not posting.')
    os.environ['SHAKYNTO_FB'] = json.dumps({'page': os.environ['BHABO_PAGE_ID'], 'token': os.environ['BHABO_PAGE_TOKEN']})
    import studio as S
    s = {'title': e['title'], 'format': 'short', 'yt': {'title': e['title'], 'description': f"{e.get('teaser', '')}\n\n{' '.join(e.get('hashtags', []))}", 'tags': ''}}
    now = datetime.datetime.now(datetime.timezone.utc)
    x = dict(day=(now + datetime.timedelta(hours=6)).date().isoformat() + ' ' + MARK, title=e['title'], video='')
    try: x['fb'] = S.facebook(d, s, now.strftime('%Y-%m-%dT%H:%M:%SZ'), now=True)
    except Exception as ex: print('Facebook problem:', ex)
    LOG.write_text(json.dumps(titles() + [x], ensure_ascii=False, indent=1), 'utf8'); print('Posted:', x)


def post_ig(e, d):
    """@shakynto Instagram (linked to the Shakynto Facebook Page): the Reel with its cover frame, caption, 5 hashtags."""
    import studio as S
    tags = ' '.join((e.get('hashtags') or [])[:5])
    cap = f"{e['title']}\n\n{e.get('teaser', '')}\n\n{e.get('cta', 'কমেন্টে তোমার মতামত লেখো, আর ফলো করো @shakynto')}\n\n{tags}"
    c = S.fb_settings(); ig = S.instagram(c['page'], c['token'], '', cap, d / 'video.mp4', thumb_ms=int(e.get('cover_ms', 1200)))
    if not ig: raise SystemExit('Instagram post failed')
    now = datetime.datetime.now(datetime.timezone.utc)
    x = dict(day=(now + datetime.timedelta(hours=6)).date().isoformat() + ' igmuse', title=e['title'], video='', fb='', ig=ig)
    LOG.write_text(json.dumps(titles() + [x], ensure_ascii=False, indent=1), 'utf8'); print('Posted:', x)


if __name__ == '__main__':
    main()
