"""Claude Reel: চলমান 3D "কেন?" ভিডিও। প্রতিটা পর্বের 3D অ্যানিমেশন Claude লেখে (episodes/<id>.js),
এই ফাইল কণ্ঠ বানায়, ব্রাউজারে ফ্রেম ধরে ধরে 3D রেন্ডার করে, গান আর শব্দ মেশায়, তারপর YouTube আর Facebook এ দেয়।
চালানো: python claude_reel/make.py            (পরের না-পোস্ট-হওয়া পর্ব বানিয়ে পোস্ট)
        DRAFT=1 python claude_reel/make.py    (শুধু বানায়)
        EPISODE=pressure-cooker-whistle ...   (নির্দিষ্ট পর্ব)"""
import datetime, json, os, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]
from autoedit import voice as V, audio as A   # noqa: E402

MARK = 'claude-reel'
OUT = HERE.parent / 'videos'


def read_episode(f):
    js = f"global.window={{}};eval(require('fs').readFileSync({json.dumps(str(f))},'utf8'));console.log(JSON.stringify(window.EPISODE))"
    return json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)


def titles():
    f = HERE.parent / 'titles.json'
    return json.loads(f.read_text('utf8')) if f.exists() else []


def pick():
    want = os.environ.get('EPISODE', '').strip()
    done = {x.get('title') for x in titles() if str(x.get('day', '')).endswith(MARK)}
    eps = sorted(HERE.glob('episodes/*.js'), key=lambda f: f.stat().st_mtime)
    for f in eps:
        e = read_episode(f)
        if (want and e['id'] == want) or (not want and e['title'] not in done):
            return f, e
    return None, None


def voices(e, d):
    d.mkdir(parents=True, exist_ok=True); lines, t = [], .35
    for i, L in enumerate(e['lines']):
        raw, clean = d / f'l{i}.mp3', d / f'l{i}.wav'
        try:
            V.tts_edge(L['say'], raw, os.environ.get('VOICE', 'bn-BD-PradeepNeural'), '+6%')
        except Exception as ex:
            if not os.environ.get('DRAFT'): sys.exit(f'No neural voice, not posting a robotic one: {ex}')
            raw = d / f'l{i}.raw.wav'; V.tts_espeak(L['say'], raw)
        V.rough_cut(raw, clean, .3); du = V.duration(clean)
        lines.append([round(t, 3), round(du, 3), str(clean)]); t += du + .32
    return {'lines': [[a, b] for a, b, _ in lines], 'files': [c for _, _, c in lines], 'total': round(t + 1.0, 3)}


def mix(e, tm, out):
    n = int(A.SR * tm['total']); voice, fx = np.zeros(n), np.zeros(n)
    for (at, _), f in zip(tm['lines'], tm['files']):
        A._place(voice, A.load_wav(f), at)
    for i, (at, du) in enumerate(tm['lines']):
        A._place(fx, A.get_sfx('boom' if i == 0 else 'whoosh'), at - (0 if i == 0 else .2), .5 if i == 0 else .35)
        for k in range(int(e['lines'][i].get('pops', 0))):
            A._place(fx, A.get_sfx('pop'), at + .5 + k * .4, .5)
    A._place(fx, A.get_sfx('ding'), tm['lines'][-1][0] + .2, .4)
    music = A.music_procedural(tm['total'], seed=7) * .22
    win = int(A.SR * .05); lvl = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, mode='same'))
    duck = np.convolve(1 - .6 * np.clip(lvl / .05, 0, 1), np.ones(int(A.SR * .2)) / int(A.SR * .2), mode='same')
    m = voice + fx * .55 + music[:n] * duck
    m = m / max(1.0, np.abs(m).max() / .95); st = (np.stack([m, m], 1) * 32767).astype(np.int16)
    raw = out.with_suffix('.raw.wav')
    with wave.open(str(raw), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(A.SR); w.writeframes(st.tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af', 'loudnorm=I=-14:TP=-1:LRA=9', str(out)], check=True)


def main():
    f, e = pick()
    if not e: return print('No new Claude Reel episode waiting. Claude adds the next one to claude_reel/episodes/.')
    print('Episode:', e['title'])
    d = OUT / ('claude-reel-' + datetime.datetime.now().strftime('%Y-%m-%d-%H%M%S')); d.mkdir(parents=True, exist_ok=True)
    shutil.copy(f, HERE / 'episode.js')
    tm = voices(e, d / 'voice'); (d / 'timing.json').write_text(json.dumps(tm))
    mix(e, tm, d / 'sound.wav')
    subprocess.run(['node', str(HERE / 'render.js'), str(d / 'timing.json'), str(d / 'silent.mp4'), '30'], check=True)
    subprocess.run(['node', str(HERE / 'render.js'), str(d / 'timing.json'), str(d / 'thumbnail.jpg'), 'thumb'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(d / 'silent.mp4'), '-i', str(d / 'sound.wav'), '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(d / 'video.mp4')], check=True)
    print('Made', d / 'video.mp4')
    if os.environ.get('DRAFT'): return
    import studio as S
    tags = e.get('hashtags', [])
    s = {'title': e['title'], 'format': 'short', 'yt': {'title': e['title'][:95], 'description': f"{e.get('teaser', '')}\n\n{' '.join(tags)} #Shakynto",
                                                         'tags': ', '.join([t.lstrip('#') for t in tags] + ['Shakynto', '3D Animation Bangla'])}}
    now = datetime.datetime.now(datetime.timezone.utc)
    where = os.environ.get('WHERE') or 'both'      # both | youtube | facebook
    x = dict(day=(now + datetime.timedelta(hours=6)).date().isoformat() + ' ' + MARK + ('-repost' if where != 'both' else ''), title=e['title'], video='')   # a re-post does not use up the day's new episodes
    try:
        if where != 'facebook' and S.settings().get('yt'): x['video'] = S.upload(d, s, (now + datetime.timedelta(minutes=15)).strftime('%Y-%m-%dT%H:%M:%SZ'))
    except Exception as ex: print('YouTube problem:', ex)
    try:
        if where != 'youtube': x['fb'] = S.facebook(d, s, now.strftime('%Y-%m-%dT%H:%M:%SZ'), now=True)
    except Exception as ex: print('Facebook problem:', ex)
    S.LOG.write_text(json.dumps(titles() + [x], ensure_ascii=False, indent=1), 'utf8'); print('Posted:', x)


if __name__ == '__main__':
    main()
