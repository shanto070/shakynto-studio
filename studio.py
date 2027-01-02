"""Shakynto Studio: story, pictures, voice, music, captions, thumbnail and SEO text for one YouTube video.
Runs on this computer (python studio.py) or once in the cloud (python studio.py --daily).
Keys stay in settings.json next to this file, or in the SHAKYNTO_SETTINGS secret in the cloud."""
import base64, datetime, json, math, os, random, re, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request, uuid, wave, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import cv2, imageio_ffmpeg, numpy as np

HERE = Path(__file__).resolve().parent
OUT, SET = HERE / 'videos', HERE / 'settings.json'
FF, SR, FPS, PORT = imageio_ffmpeg.get_ffmpeg_exe(), 44100, 30, 8765
DEF = dict(gemini_key='', cf_account='2e663fc378ffc2bb1d7f30f0fdf5ac5f', cf_token='', voice='Kore', format='short', auto=False, minutes=1, yt=None,
           text_model='gemini-3.8-flash', voice_model='gemini-3.8-flash-tts', image_model='@cf/black-forest-labs/flux-2-klein-4b')
JOB = dict(on=False, log=[], error='')
SIZES = dict(short=(1080, 1920), long=(1920, 1080))

def settings():
    if os.environ.get('SHAKYNTO_SETTINGS'): return {**DEF, **json.loads(os.environ['SHAKYNTO_SETTINGS'])}
    return {**DEF, **(json.loads(SET.read_text('utf8')) if SET.exists() else {})}
def say(m):
    JOB['log'].append(m); print(m, flush=True)
def http(url, headers, body):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=100) as f: return f.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{url.split("/")[2]} {e.code}: {e.read()[:300].decode("utf8", "ignore")}')
    except (TimeoutError, ConnectionError, urllib.error.URLError) as e:
        raise RuntimeError(f'{url.split("/")[2]} 504: {e}')
SPARE = {'gemini-3.8-flash': ['gemini-3.6-flash', 'gemini-3.5-flash-lite'], 'gemini-3.8-flash-tts': ['gemini-3.8-flash-lite-tts']}
def gemini(path, body):
    """Ask Gemini. If a model is busy, wait and try again, then use the next model in SPARE."""
    first = next((m for m in SPARE if m in path or body.get('model') == m), None); err = None
    for m in [first] + SPARE.get(first, []):
        for wait in (0, 6, 15):
            time.sleep(wait)
            try:
                return json.loads(http('https://generativelanguage.googleapis.com/v1beta/' + (path.replace(f'models/{first}:', f'models/{m}:') if m else path),
                    {'x-goog-api-key': settings()['gemini_key'], 'Content-Type': 'application/json'}, json.dumps({**body, 'model': m} if 'model' in body and m else body).encode()))
            except RuntimeError as e:
                err = e
                if ' 429:' in str(e) or ' 504:' in str(e): break
                if not re.search(r' 50[0234]:', str(e)): raise
        if m: say(f'{m} এখন ব্যস্ত, আবার চেষ্টা হচ্ছে')
    raise RuntimeError('Gemini এখন ব্যস্ত, অথবা আজকের ফ্রি সীমা শেষ। একটু পরে আবার চেষ্টা করুন। ' + str(err)[:160])

# ---------- story ----------
FORMS = ['a letter read aloud', 'a diary entry', 'a local legend', 'a small mystery with a twist', 'a warm comedy', 'a race against time', 'a talk between two friends', 'a quiet slice of life', 'a brave choice', 'a science fiction what-if in Dhaka']
LOG = HERE / 'titles.json'      # every published title, so stories do not repeat
LESSONS = {}                     # what viewers liked, read once per run
def titles():
    done = [x['title'] for x in json.loads(LOG.read_text('utf8'))] if LOG.exists() else []
    return (done + [json.loads(p.read_text('utf8')).get('title', '') for p in sorted(OUT.glob('*/story.json'))])[-60:]
def scenes_for(minutes): return min(75, round(minutes * 60 / (8 if minutes < 5 else 11 if minutes <= 10 else 16)))
def performance():
    """How every posted video is doing: Facebook views, reactions and comments, and YouTube views and likes when they can be read."""
    log = json.loads(LOG.read_text('utf8')) if LOG.exists() else []; fb = fb_settings() or {}; out = []
    yt_ids = [x['video'] for x in log if x.get('video')]; yt = {}
    if yt_ids and settings().get('gemini_key'):
        try:
            for it in json.loads(http('https://www.googleapis.com/youtube/v3/videos?' + urllib.parse.urlencode(dict(part='statistics', id=','.join(yt_ids[-50:]), key=settings()['gemini_key'])), {}, None)).get('items', []):
                st = it.get('statistics', {}); yt[it['id']] = (int(st.get('viewCount', 0)), int(st.get('likeCount', 0)), int(st.get('commentCount', 0)))
        except RuntimeError as e: print('YouTube numbers could not be read:', str(e)[:150])
    for x in log[-60:]:
        v = l = c = 0
        if x.get('fb') and fb.get('token'):
            try:
                r = json.loads(http(FB + x['fb'] + '?' + urllib.parse.urlencode(dict(fields='views,likes.summary(true).limit(0),comments.summary(true).limit(0)', access_token=fb['token'])), {}, None))
                v += int(r.get('views') or 0); l += r.get('likes', {}).get('summary', {}).get('total_count', 0); c += r.get('comments', {}).get('summary', {}).get('total_count', 0)
            except RuntimeError:
                try:
                    r = json.loads(http(FB + x['fb'] + '/video_insights?' + urllib.parse.urlencode(dict(metric='blue_reels_play_count', access_token=fb['token'])), {}, None))
                    v += sum(int(m['values'][0]['value'] or 0) for m in r.get('data', []) if m.get('values'))
                except (RuntimeError, KeyError, IndexError, ValueError, TypeError): pass
        if x.get('video') in yt: a, b, k = yt[x['video']]; v += a; l += b; c += k
        out.append(dict(title=x['title'], kind=x['day'].split(' ', 1)[-1], views=v, likes=l, comments=c, score=v + 5 * l + 10 * c))
    return out
def own_lessons():
    """What our own viewers liked most and least so far."""
    try: p = [x for x in performance() if x['views'] or x['likes']]
    except Exception as e: print('Numbers could not be read:', str(e)[:150]); return ''
    if len(p) < 3: return ''
    p.sort(key=lambda x: -x['score']); top, low = p[:4], p[-3:]
    say('সবচেয়ে বেশি দেখা: ' + ' | '.join(f"{x['title']} ({x['views']} ভিউ)" for x in top))
    return ('What our viewers liked most so far (title, views, likes, comments): ' + '; '.join(f"{x['title']} ({x['views']}, {x['likes']}, {x['comments']})" for x in top) +
            '. Least watched: ' + '; '.join(f"{x['title']} ({x['views']})" for x in low) +
            '. Make this new video closer in subject, feeling and opening to the most watched ones and unlike the least watched, without copying any of them.')
VIRAL_QUERIES = ['bangla shorts', 'বাংলা ফানি ভিডিও', 'bangla cartoon', 'bangla 3d animation', 'বাংলা মোটিভেশনাল ভিডিও', 'কৃষি ভিডিও', 'বাংলা ব্যবসা আইডিয়া', 'ইতিহাস বাংলা', 'বাংলা বিজ্ঞান', 'what if bangla']
def youtube_viral():
    """Most viewed Bangla videos of this week from YouTube's own public search pages (sorted by views, uploaded this week), no key needed.
    The search pages list each video's title, views and length; Shorts and short videos are kept."""
    out, seen = [], set()
    def walk(o):
        if isinstance(o, dict):
            for k in ('videoRenderer', 'reelItemRenderer', 'shortsLockupViewModel'):
                if k in o: yield k, o[k]
            for v in o.values(): yield from walk(v)
        elif isinstance(o, list):
            for v in o: yield from walk(v)
    def text(x):
        if not isinstance(x, dict): return str(x or '')
        return x.get('simpleText') or x.get('content') or ''.join(r.get('text', '') for r in x.get('runs', []))
    def num(t):
        t = t.replace(',', '').lower(); m = re.search(r'([\d.]+)\s*([kmb]?)', t)
        return int(float(m.group(1)) * {'': 1, 'k': 1e3, 'm': 1e6, 'b': 1e9}[m.group(2)]) if m else 0
    for q in VIRAL_QUERIES:
        try:
            h = http('https://www.youtube.com/results?' + urllib.parse.urlencode(dict(search_query=q, sp='CAMSBAgDEAE=', hl='en', gl='BD')), {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/140 Safari/537.36', 'Accept-Language': 'en'}, None).decode('utf8', 'ignore')
            i = h.index('var ytInitialData = ') + 20; data, _ = json.JSONDecoder().raw_decode(h[i:])
        except Exception as e: print('YouTube page could not be read for', q, str(e)[:80]); continue
        for k, v in walk(data):
            vid = v.get('videoId') or v.get('entityId', '')
            if not vid or vid in seen: continue
            if k == 'videoRenderer':
                title, views, length = text(v.get('title')), num(text(v.get('viewCountText'))), text(v.get('lengthText'))
                if length and length.count(':') == 1 and int(length.split(':')[0]) >= 4: continue          # keep short videos only
            elif k == 'reelItemRenderer': title, views = text(v.get('headline')), num(text(v.get('viewCountText')))
            else: title, views = text(v.get('overlayMetadata', {}).get('primaryText')), num(text(v.get('overlayMetadata', {}).get('secondaryText')))
            if title and views: seen.add(vid); out.append(dict(title=title[:120], views=views, search=q, tags=re.findall(r'#(\w+)', title)))
    out.sort(key=lambda x: -x['views'])
    if out: say(f'ইউটিউবে এ সপ্তাহের ভাইরাল বাংলা ভিডিও পড়া হলো: {len(out)}টা, সবচেয়ে বেশি: ' + ' | '.join(f"{x['title'][:40]} ({x['views']:,})" for x in out[:3]))
    return out
def google_trends():
    """Today's top Google searches in Bangladesh, from Google Trends' public daily list."""
    try:
        x = http('https://trends.google.com/trending/rss?geo=BD', {'User-Agent': 'Mozilla/5.0'}, None).decode('utf8', 'ignore')
        t = [re.sub(r'<!\[CDATA\[|\]\]>', '', m).strip() for m in re.findall(r'<item>\s*<title>(.*?)</title>', x, re.S)]
        if t: say('আজ বাংলাদেশে গুগলে সবচেয়ে বেশি খোঁজা: ' + ', '.join(t[:6]))
        return t
    except Exception as e: print('Google Trends could not be read:', str(e)[:100]); return []
TRENDS = {}
def searched(q, heat):
    """Ask Gemini with a Google web search; if the free plan does not allow search, ask the same question without it."""
    try:
        r = gemini(f'models/{settings()["text_model"]}:generateContent', {'contents': [{'parts': [{'text': q}]}], 'tools': [{'google_search': {}}], 'generationConfig': {'temperature': heat}})
        t = ''.join(x.get('text', '') for x in r['candidates'][0]['content']['parts']); return json.loads(t[t.index('{'):t.rindex('}') + 1])
    except Exception as e:
        print('Web search is not available now, asking without it:', str(e)[:120]); return ask_json(q.replace('Search the web for', 'From what you know, describe'), heat)
def trends():
    """What is going viral right now among Bangla short videos on Facebook and YouTube: subjects, opening hooks, formats and hashtags. Read once a run.
    Sources: the most viewed recent Bangla Shorts from the YouTube Data API (if the key allows it), and a Gemini web search of this week's viral Reels and Shorts in Bangladesh."""
    if TRENDS: return TRENDS
    yt = youtube_viral(); gt = google_trends()
    try:
        if yt: raise StopIteration        # the public YouTube pages already gave real numbers; the API below is only a second way
        after = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%SZ'); key = settings().get('yt_key') or settings()['gemini_key']
        ids = [x['id']['videoId'] for x in json.loads(http('https://www.googleapis.com/youtube/v3/search?' + urllib.parse.urlencode(dict(part='snippet', type='video', videoDuration='short', order='viewCount', regionCode='BD', relevanceLanguage='bn', publishedAfter=after, maxResults=25, key=key)), {}, None)).get('items', [])]
        if ids:
            for it in json.loads(http('https://www.googleapis.com/youtube/v3/videos?' + urllib.parse.urlencode(dict(part='snippet,statistics', id=','.join(ids), key=key)), {}, None)).get('items', []):
                yt.append(dict(title=it['snippet']['title'], views=int(it['statistics'].get('viewCount', 0)), tags=it['snippet'].get('tags', [])[:8]))
            yt.sort(key=lambda x: -x['views']); say('ইউটিউবে এ সপ্তাহের সবচেয়ে বেশি দেখা বাংলা শর্টস পাওয়া গেছে: ' + str(len(yt)))
    except StopIteration: pass
    except Exception as e: print('YouTube trends could not be read:', str(e)[:150])
    q = (f'Search the web for what kinds of short videos are going viral THIS WEEK (date {datetime.date.today().isoformat()}) on Facebook Reels and YouTube Shorts in Bangladesh, in Bangla: '
         'subjects, the first line or moment that hooks people, formats (story, explainer, what-if, facts, funny), length, and the hashtags those videos use. '
         + (f'Here are this week\'s most viewed Bangla short videos on YouTube, real data with views: {json.dumps(yt[:30], ensure_ascii=False)}. Base your answer mainly on these. ' if yt else '')
         + (f'And today\'s top Google searches in Bangladesh (what people talk about): {json.dumps(gt[:15], ensure_ascii=False)}. ' if gt else '') +
         'Return JSON only: {"subjects": 8 short English phrases, "hooks": 6 example opening lines in Bangla written in that style (new, not copied), "formats": 4 short English phrases, '
         '"hashtags": 15 hashtags without # that such viral videos use, Bangla and English, no brand or person names, "avoid": 3 short English phrases about what does not work}')
    try: TRENDS.update(searched(q, .7))
    except Exception as e: print('Trend search could not be done:', str(e)[:150])
    if yt: TRENDS.setdefault('hashtags', []); TRENDS['hashtags'] += [g for x in yt[:10] for g in x.get('tags', [])[:3]]
    TRENDS['top'] = yt[:30]; TRENDS['searches'] = gt[:15]
    if TRENDS: say('এখনকার ভাইরাল ধরন: ' + ', '.join(TRENDS.get('subjects', [])[:4]))
    TRENDS.setdefault('_', True); return TRENDS
def lessons():
    """A short note for the story writer: what goes viral right now among Bangla shorts, and what our own viewers liked."""
    t = trends(); note = ''
    if t.get('subjects'):
        note = ('What is going viral right now in Bangla Facebook Reels and YouTube Shorts. Subjects: ' + '; '.join(t.get('subjects', [])) + '. Formats: ' + '; '.join(t.get('formats', [])) +
                '. Openings in that style (write a new one of your own, never copy): ' + ' | '.join(t.get('hooks', [])) + '. Does not work: ' + '; '.join(t.get('avoid', [])) +
                '. Use a subject and an opening close to these trends, while the story, characters and words stay completely original. Put some of these in "tags": ' + ', '.join(t.get('hashtags', [])[:15]) + '. ')
    return note + own_lessons()
def write_story(topic, note, fmt, minutes=1):
    if fmt == 'long' and minutes >= 4: return write_long(topic, note, minutes)
    old = titles(); n = '13 to 15' if fmt == 'short' else '22 to 28'   # a short is never under one minute; LESSONS.setdefault('text', lessons())
    p = f'''You write original anime style stories in natural spoken Bangla for the YouTube channel Shakynto.
Topic: {topic or "choose a fresh one from everyday life, folklore, friendship, courage or curiosity"}.
The creator's own idea, which must shape the story: {note or "none given"}.
Form this time: {random.choice(FORMS)}. Do not reuse these earlier titles or their plots: {old}.
{LESSONS.get('text', '')}
Rules: every character is new. Never use or imitate an existing anime, film, game, celebrity, brand or studio. No gore, no romance with minors.
The first line is heard in the first two seconds and decides whether people scroll away: make it a surprising fact, a sharp question or a moment of trouble, never a slow introduction. The ending must pay it off and make people want to comment or share. {n} scenes, one or two short sentences each.
Return JSON only: {{"title": Bangla title under 70 characters, honest to the story, "thumb_text": 2 to 4 Bangla words,
"thumb_art": English picture description, "description": 3 to 5 Bangla sentences about this very story, "tags": 12 to 18 tags in Bangla and English,
"mood": "calm|happy|sad|tense|mystery", "character": English description of the main character's face, hair, clothes and colours,
"scenes": [{{"say": Bangla narration, "art": English picture description with place, light, camera angle and what happens,
"cast": "main" if only the main character is seen, "other" if other people are seen (then describe each one's age, face, hair and clothes in "art"), "none" if no person is seen,
"move": "push|pull|left|right|up|down|impact", "fx": "none|petals|rain|snow|dust|rays|speed"}}]}}'''
    s = ask_json(p, 1.1)
    if not s.get('scenes'): raise RuntimeError('The story came back empty. Try again.')
    s = edit(s); s['format'] = fmt; return s
EDITOR = '''You are a strict Bangla story editor. Read this story as a first-time viewer. Find every hole: things nobody explained, people who know what they cannot know, ages or times that do not fit, an ending that does not follow, stiff or bookish Bangla. Fix them with the smallest changes, prefer a simple human ending to a lucky fortune, and change "art" wherever the words change. Keep the same JSON keys and about the same number of scenes. Return the whole corrected JSON only.\n'''
def edit(s):
    say('গল্পের ফাঁক খোঁজা হচ্ছে')
    try:
        b = ask_json(EDITOR + json.dumps(s, ensure_ascii=False), .5)
        if len(b.get('scenes', [])) >= .7 * len(s['scenes']) and all(x.get('say') and x.get('art') for x in b['scenes']): s = {**s, **b}
    except (RuntimeError, ValueError, KeyError) as e: print('Editing step skipped:', e)
    return s
def write_long(topic, note, minutes):
    """A long story is planned first and then written part by part, so the end still answers the beginning."""
    total = scenes_for(minutes); acts = max(3, round(total / 9)); each = round(total / acts); words = round(minutes * 125 / total)
    plan = ask_json(f'''You plan original anime style stories in Bangla for the YouTube channel Shakynto. The film lasts {minutes} minutes.
Topic: {topic or "choose a fresh one from everyday life, folklore, friendship, courage or curiosity"}. The creator's own idea, which must shape the story: {note or "none given"}.
Form: {random.choice(FORMS)}. Do not reuse these earlier titles or their plots: {titles()}.
{LESSONS.setdefault('text', lessons())}
The first sentence is heard in the first two seconds: make it a surprising fact, a sharp question or a moment of trouble, never a slow introduction.
Rules: every character is new. Never use or imitate an existing anime, film, game, celebrity, brand or studio. No gore, no romance with minors, no real people, no party politics, no religious dispute.
Give one person a clear wish, something that stands in the way, a cost, a turn nobody expects that was prepared earlier, and an ending that follows from it.
Return JSON only: {{"title": Bangla title under 70 characters, "thumb_text": 2 to 4 Bangla words, "thumb_art": English picture description, "description": 3 to 5 Bangla sentences without the ending, "tags": 12 to 18 tags in Bangla and English,
"mood": "calm|happy|sad|tense|mystery", "character": English description of the main character's face, hair, clothes and colours, "people": English list of every other person with age, face, hair and clothes,
"acts": [exactly {acts} English paragraphs, each says what happens, what we learn and the question that pulls us into the next one]}}''', 1.1)
    s = {k: v for k, v in plan.items() if k != 'acts'}; s['scenes'] = []
    for i, act in enumerate(plan['acts'][:acts]):
        say(f'গল্প লেখা হচ্ছে: অংশ {i + 1}/{acts}'); so_far = ' '.join(x['say'] for x in s['scenes'])[-2500:]
        part = ask_json(f'''Write part {i + 1} of {acts} of a story in natural spoken Bangla, for one narrator's voice. Whole plan: {json.dumps(plan, ensure_ascii=False)}
This part: {act}
Already told, do not repeat it: {so_far or "nothing yet, so the first line must make people want to know more"}
Write exactly {each} scenes of about {words} Bangla words each. Mix short and long sentences, let people speak, show small true details of the place. No summary, no moral at the end.
Return JSON only: {{"scenes": [{{"say": Bangla narration, "art": English picture description with place, light, camera angle and what happens,
"cast": "main" if only the main character is seen, "other" if other people are seen (then describe each one again in "art"), "none" if no person is seen,
"move": "push|pull|left|right|up|down|impact", "fx": "none|petals|rain|snow|dust|rays|speed"}}]}}''', 1.0)
        s['scenes'] += [x for x in part['scenes'] if x.get('say') and x.get('art')]
    if len(s['scenes']) < .6 * total: raise RuntimeError('The story came back too short. Try again.')
    s['scenes'] = s['scenes'][:75]; s = edit(s); s.update(format='long', minutes=minutes); return s
def safe(s):
    """A last look before anything is published without a person seeing it."""
    r = ask_json('Check this Bangla story for a public YouTube channel. Answer "no" if it names or clearly points to a real person, brand or existing film/anime/game character, takes sides in politics or religion, insults a group, shows gore, sexual content, self-harm or a child in real danger, gives medical or money advice, or simply does not make sense as a story. Return JSON only: {"publish": "yes|no", "why": short reason}.\n' + json.dumps({k: s.get(k) for k in ('title', 'description', 'character', 'scenes')}, ensure_ascii=False), .1)
    if r.get('publish') != 'yes': say('প্রকাশ করা হবে না: ' + str(r.get('why')))
    return r.get('publish') == 'yes'
def ask_json(p, heat):
    """Ask for JSON; a broken answer (it happens when a spare model steps in) is asked for again, up to three times."""
    for k in range(3):
        r = gemini(f'models/{settings()["text_model"]}:generateContent', {'contents': [{'parts': [{'text': p}]}], 'generationConfig': {'responseMimeType': 'application/json', 'temperature': heat, 'thinkingConfig': {'thinkingLevel': 'low'}}})
        try:
            t = ''.join(x.get('text', '') for x in r['candidates'][0]['content']['parts'])
            return json.loads(t[t.index('{'):t.rindex('}') + 1])
        except (ValueError, KeyError, IndexError) as e:
            err = e; heat = max(.6, heat - .2); say(f'উত্তরটা ঠিকমতো আসেনি, আবার চাওয়া হচ্ছে ({k + 1}/3)')
    raise RuntimeError(f'Gemini gave a broken answer three times: {str(err)[:120]}')

# ---------- pictures ----------
STYLE = 'Original 2D anime film still, clean line art, soft cel shading, richly painted background, cinematic light, strong depth. No text, no letters, no logo, no watermark. '
def save(path, b):
    path.write_bytes(b)
def load(path):
    im = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), 1)
    if im is None: raise RuntimeError(f'{path.name} is not a picture')
    return im
def picture(prompt, w, h, path, ref=None):
    if path.exists(): return
    c = settings(); b = uuid.uuid4().hex; parts = []
    for k, v in dict(prompt=STYLE + prompt, width=w, height=h).items():
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    if ref: parts.append(f'--{b}\r\nContent-Disposition: form-data; name="input_image_0"; filename="ref.png"\r\nContent-Type: image/png\r\n\r\n'.encode() + ref + b'\r\n')
    if not JOB.get('cf_out'):
        try:
            r = json.loads(http(f'https://api.cloudflare.com/client/v4/accounts/{c["cf_account"]}/ai/run/{c["image_model"]}',
                {'Authorization': 'Bearer ' + c['cf_token'], 'Content-Type': f'multipart/form-data; boundary={b}'}, b''.join(parts) + f'--{b}--\r\n'.encode()))
            return save(path, base64.b64decode((r.get('result') or r)['image']))
        except RuntimeError as e:
            if ' 429' not in str(e) and 'neurons' not in str(e): raise
            JOB['cf_out'] = True; say('Cloudflare-এর আজকের ফ্রি সীমা শেষ, অন্য ফ্রি ছবি সার্ভিস দিয়ে আঁকা হচ্ছে')
    free_picture(STYLE + prompt, w, h, path)
def free_picture(prompt, w, h, path):
    """Fallback when the Cloudflare daily allowance is used up: the free Pollinations image service, no key needed."""
    url = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(prompt[:1500]) + f'?width={w}&height={h}&nologo=true&model=flux&seed={JOB.setdefault("seed", uuid.uuid4().int % 99999)}'
    for k in range(6):
        wait = 47 - (time.time() - JOB.get('free_at', 0))   # the free service allows one picture every 45 seconds
        if wait > 0: time.sleep(wait)
        JOB['free_at'] = time.time()
        try:
            b = http(url, {'User-Agent': 'shakynto-studio'}, None)
            if b[:3] == b'\xff\xd8\xff' or b[:8] == b'\x89PNG\r\n\x1a\n':
                im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)   # the free service stamps its logo in the bottom corner: cut that strip off
                if im is not None: im = cv2.resize(im[:int(im.shape[0] * .92)], (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC); b = cv2.imencode('.png', im)[1].tobytes()
                return save(path, b)
            raise RuntimeError('not a picture')
        except RuntimeError as e:
            if k == 5: raise
            say(f'ছবি আবার চেষ্টা হচ্ছে ({e})'[:120]); JOB['free_at'] = time.time() + 10 * k
def pictures(s, d):
    (d / 'img').mkdir(exist_ok=True); W, H = (768, 1344) if s['format'] == 'short' else (1344, 768)
    ref = d / 'img' / 'character.png'; n = len(s['scenes'])
    need = [i for i in range(n) if not (d / 'img' / f'{i:02}.png').exists()]
    if need: picture('Character sheet, full body and face, plain background. ' + s.get('character', ''), 512, 512, ref)
    rb = ref.read_bytes() if ref.exists() else None
    for i in need:
        say(f'ছবি আঁকা হচ্ছে: {i + 1}/{n}')
        x = s['scenes'][i]; main = x.get('cast', 'main') == 'main'
        picture(x['art'] + (f' Main character, same as the reference picture: {s.get("character", "")}' if main else ' No people, only the object or place.' if x['cast'] == 'none' else ' Every person looks clearly different.'), W, H, d / 'img' / f'{i:02}.png', rb if main else None)
    picture(f'{s.get("thumb_art", s["title"])} Main character on the right, face clear, empty space on the left. {s.get("character", "")}', 1280, 720, d / 'img' / 'thumb.png', rb)

# ---------- voice ----------
def find_audio(x):
    best = ''
    for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else []):
        c = v if isinstance(v, str) else find_audio(v)
        if len(c) > len(best): best = c
    return best
def read_wav(p):
    with wave.open(str(p)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1) / 32768; r = w.getframerate()
    return np.interp(np.arange(int(len(a) * SR / r)) * r / SR, np.arange(len(a)), a)
def write_wav(p, a, r=SR):
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(1 if a.ndim == 1 else 2); w.setsampwidth(2); w.setframerate(r); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
def voice(s, d):
    p = d / 'voice.wav'                       # put your own recording here to use your own voice
    if p.exists(): return read_wav(p)
    c = settings()
    if not c['gemini_key'] or s.get('silent'): return None
    parts, cur = [], []
    for i, x in enumerate(s['scenes']):      # a long text is read in parts of about a minute and a half
        cur.append(i)
        if sum(len(s['scenes'][k]['say']) for k in cur) > 1100: parts.append(cur); cur = []
    if cur: parts.append(cur)
    if len(parts) > 1 and len(parts[-1]) < 3: last = parts.pop(); parts[-1] += last
    out = []; s['voice_parts'] = []
    for n, p1 in enumerate(parts):
        f = d / f'voice_{n:02}.wav'
        if not f.exists(): say(f'কণ্ঠ তৈরি হচ্ছে: {n + 1}/{len(parts)}'); speak('\n\n'.join(s['scenes'][k]['say'] for k in p1), f, c)
        a = read_wav(f); loud = np.flatnonzero(np.abs(a) > .01); a = a[:loud[-1] + int(.35 * SR)] if len(loud) else a
        out.append(a); s['voice_parts'].append([len(p1), len(a)])
    v = np.concatenate(out); write_wav(p, v); return v
def speak(text, p, c):
    try: return speak_gemini(text, p, c)
    except RuntimeError as e:                  # Gemini এর ফ্রি সীমা শেষ হলে Microsoft এর ছেলের বাংলা কণ্ঠ, যাতে ভিডিও থেমে না যায়
        say('Gemini কণ্ঠ পাওয়া যায়নি, Microsoft এর কণ্ঠে বানানো হচ্ছে: ' + str(e)[:80])
        import asyncio, edge_tts
        mp3 = Path(str(p) + '.mp3')
        asyncio.run(edge_tts.Communicate(text, 'bn-BD-PradeepNeural', rate='+5%').save(str(mp3)))
        subprocess.run([FF, '-y', '-loglevel', 'error', '-i', str(mp3), '-ac', '1', '-ar', '24000', str(p)], check=True); mp3.unlink()
def speak_gemini(text, p, c):
    try:
        r = gemini('interactions', dict(model=c['voice_model'], input=[dict(type='user_input', content=[dict(type='text', text=text)])],
            response_format=dict(type='audio'), generation_config=dict(speech_config=[dict(voice=c['voice'])])))
    except RuntimeError as e:
        print(e); r = gemini(f'models/{c["voice_model"]}:generateContent', dict(contents=[dict(parts=[dict(text=text)])],
            generationConfig=dict(responseModalities=['AUDIO'], speechConfig=dict(voiceConfig=dict(prebuiltVoiceConfig=dict(voiceName=c['voice']))))))
    b = base64.b64decode(find_audio(r))
    if b[:4] == b'RIFF': save(p, b)
    else: write_wav(p, np.frombuffer(b[:len(b) // 2 * 2], np.int16) / 32768, 24000)
def timing(s, v):
    L = [len(x['say']) + 6 for x in s['scenes']]
    if v is None: return [max(2.8, n * .075 + .9) for n in L]
    parts = s.get('voice_parts') or [[len(L), len(v)]]; k = int(.08 * SR); en = np.convolve(v ** 2, np.ones(k) / k, 'same'); cuts, t0, j = [0], 0, 0
    for m, size in parts:                    # inside each part, cut at the quietest moment near the expected place
        T, l = size / SR, L[j:j + m]
        for i in range(1, m):
            c = t0 + T * sum(l[:i]) / sum(l); a, b = int(max(cuts[-1] + .8, c - 1.2) * SR), int(min(t0 + T - .3, c + 1.2) * SR)
            cuts.append((a + int(np.argmin(en[a:b]))) / SR if b > a else max(c, cuts[-1] + .5))
        t0 += T; j += m
        if j < len(L): cuts.append(t0)
    return list(np.diff(cuts + [len(v) / SR + 1.2]))

# ---------- music, made from scratch every time ----------
def tone(f, d, pad):
    t = np.arange(int(SR * d)) / SR
    if pad: return .12 * np.minimum(1, t / .8) * np.minimum(1, (d - t) / .9) * sum(np.sin(2 * np.pi * f * k * (1 + .0015 * q) * t + q) / k ** 1.8 for k in (1, 2, 3, 4) for q in (-1, 1))
    return .24 * np.minimum(1, t / .004) * sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2 + k * 1.3)) / k for k in (1, 2, 3, 5))
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F / (1 + (f / hi) ** 4) * (f > lo), len(x))
def music(dur, mood, seed):
    R, G = random.Random(seed), np.random.default_rng(abs(hash(seed)) % 2 ** 32); n = int(SR * (dur + 3)); a = np.zeros(n)
    minor = mood in ('sad', 'tense', 'mystery'); beat = 60 / dict(calm=74, happy=92, sad=66, tense=100, mystery=78).get(mood, 78)
    root, scale = R.choice([45, 47, 48, 50, 52]), [0, 2, 3, 5, 7, 8, 10] if minor else [0, 2, 4, 5, 7, 9, 11]
    prog = R.choice([[0, 5, 2, 6], [0, 3, 5, 4], [0, 5, 3, 4], [5, 3, 0, 4]]); motif = [R.choice([0, 2, 4, 7, 9, None]) for _ in range(8)]
    hz = lambda deg, o=0: 440 * 2 ** ((root + scale[deg % 7] + 12 * (deg // 7 + o) - 69) / 12)
    def put(x, t, g=1.):
        i = int(t * SR)
        if i < n: a[i:i + len(x)] += x[:n - i] * g
    tt = np.arange(int(.3 * SR)) / SR; kick = np.sin(2 * np.pi * (48 * tt + 9 * (1 - np.exp(-tt * 30)))) * np.exp(-tt * 14) * .5
    hat = band(G.normal(size=3000), 5000, 11000) * np.exp(-np.arange(3000) / 500) * .1; rim = band(G.normal(size=6000), 900, 5000) * np.exp(-np.arange(6000) / 900) * .2
    for b in range(int(dur / beat / 4) + 1):
        T, dg = b * 4 * beat, prog[b % 4]
        for j in (0, 2, 4, 6): put(tone(hz(dg + j), 4 * beat + .7, 1), T, .7)
        put(tone(hz(dg, -1), 4 * beat, 1), T, 1.1)
        for k, m in enumerate(motif):
            if m is not None and R.random() < .85: put(tone(hz(dg + m, 1), 1.8, 0), T + k * beat / 2 + R.uniform(0, .012), R.uniform(.45, .85))
        if b and mood != 'sad':
            for k in range(4): put(kick if k % 2 == 0 else rim, T + k * beat, .8); put(hat, T + (k + .5) * beat)
    ir = np.stack([G.normal(size=int(1.8 * SR)) * np.exp(-np.arange(int(1.8 * SR)) / SR * 3.2) for _ in 'LR']); m = n + ir.shape[1]
    wet = np.fft.irfft(np.fft.rfft(a, m) * np.fft.rfft(ir, m), m)[:, :n]
    x = a + wet / np.abs(wet).max() * np.abs(a).max() * .5
    return (x / np.abs(x).max()).T
def soundtrack(s, v, du, d):
    total = sum(du); n = int(total * SR); x = music(total, s.get('mood', 'calm'), s['title'])[:n] * (.16 if v is not None else .5); t = 0
    G = np.random.default_rng(3); wh = band(G.normal(size=int(.6 * SR)), 250, 2600) * np.hanning(int(.6 * SR)) ** 2 * .22
    for sc, q in zip(s['scenes'], du):
        i, j = int(t * SR), min(n, int((t + q) * SR))
        if t: a = max(0, i - len(wh) // 2); z = wh[:n - a]; x[a:a + len(z)] += z[:, None]
        if sc.get('fx') == 'rain':
            e = np.minimum(1, np.minimum(np.arange(j - i), np.arange(j - i)[::-1]) / (.4 * SR)); x[i:j] += (band(G.normal(size=j - i), 400, 6000) * e * .035)[:, None]
        t += q
    if v is not None: v = v[:n]; x[:len(v)] += (v / max(.05, np.abs(v).max()) * .85)[:, None]
    f = int(.9 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; write_wav(d / 'sound.wav', np.tanh(x * 1.05))

# ---------- captions ----------
def ts(t, srt=0):
    ms = int(round(t * 1000)); h, r = divmod(ms, 3600000); m, r = divmod(r, 60000); q, r = divmod(r, 1000)
    return f'{h:02}:{m:02}:{q:02},{r:03}' if srt else f'{h}:{m:02}:{q:02}.{r // 10:02}'
def ass(W, H, size, mv, events):
    return f'''[Script Info]\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: C,ShakyntoBangla,{size},&H00FFFFFF,&H001F1317,&H80000000,0,1,{size // 12},{size // 26},2,{W // 12},{W // 12},{mv},1
Style: H,ShakyntoBangla,{size // 3},&H60FFFFFF,&H901F1317,&H80000000,0,1,2,0,8,20,20,{H // 14},1\n\n[Events]\nFormat: Layer,Start,End,Style,Text\n''' + '\n'.join(events)
def captions(s, du, d, W, H):
    ev, srt, t = [f'Dialogue: 0,0:00:00.00,{ts(sum(du))},H,@Shakynto'], [], 0
    for i, (sc, q) in enumerate(zip(s['scenes'], du)):
        w = sc['say'].replace('{', '').replace('}', '').split(); span = q - (.5 if i < len(du) - 1 else 1.1); tot = sum(len(x) + 2 for x in w); groups, g = [], []
        for x in w:
            if g and (len(g) == 4 or sum(map(len, g)) + len(x) > 19): groups.append(g); g = []
            g.append(x)
        groups.append(g); p = t + .1
        for g in groups:
            for k, x in enumerate(g):
                e = p + span * (len(x) + 2) / tot; pop = r'{\fscx86\fscy86\t(0,110,\fscx100\fscy100)}' if k == 0 else ''
                ev.append(f'Dialogue: 1,{ts(p)},{ts(e)},C,{pop}' + ' '.join((r'{\c&H2AD3FF&}' + y + r'{\c&HFFFFFF&}') if m == k else y for m, y in enumerate(g))); p = e
        srt.append(f'{i + 1}\n{ts(t + .1, 1)} --> {ts(p, 1)}\n{sc["say"]}\n'); t += q
    (d / 'captions.ass').write_text(ass(W, H, 92 if H > W else 78, 430 if H > W else 90, ev), 'utf8'); (d / 'captions.srt').write_text('\n'.join(srt), 'utf8')

# ---------- camera, weather and light ----------
def camera(im, move, u, t, W, H):
    h, w = im.shape[:2]; e = .7 * u + .3 * u * u * (3 - 2 * u); z, cx, cy = 1.2, 0, 0
    if move in ('push', 'impact'): z = 1.05 + .2 * e
    elif move == 'pull': z = 1.26 - .2 * e
    elif move in ('left', 'right'): cx = (e - .5) * (1.8 if move == 'left' else -1.8)
    else: cy = (e - .5) * (1.8 if move == 'up' else -1.8)
    k = max(W / w, H / h) * z; ax, ay = (w * k - W) / 2, (h * k - H) / 2; q = 24 * math.exp(-5 * t) if move == 'impact' else 0
    dx = np.clip(cx * ax + 5 * math.sin(t * .9) + q * math.sin(t * 71), -ax, ax); dy = np.clip(cy * ay + 5 * math.cos(t * .7) + q * math.cos(t * 83), -ay, ay)
    return cv2.warpAffine(im, np.float32([[1 / k, 0, w / 2 - (W / 2 + dx) / k], [0, 1 / k, h / 2 - (H / 2 + dy) / k]]), (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
RAY = {}
def weather(f, name, t, seed, W, H):
    P = np.random.default_rng(seed).random((90, 5)); u = W / 1080 if H > W else H / 1080
    if name == 'petals':
        for a, b, c, d, e in P[:36]:
            x = int((a * W + t * (90 + 90 * c) + 50 * math.sin(t * 1.6 + e * 9)) % (W + 80)) - 40; y = int((b * H + t * (110 + 130 * d)) % (H + 80)) - 40; r = int((9 + 13 * c) * u)
            cv2.ellipse(f, (x, y), (r, max(2, int(r * .55 * abs(math.cos(t * 2 + e * 7))))), (t * 90 + e * 360) % 360, 0, 360, (int(190 + 40 * d), int(170 + 50 * c), 252), -1, cv2.LINE_AA)
    elif name in ('rain', 'speed'):
        o = np.zeros_like(f)
        if name == 'rain':
            for a, b, c, d, _ in P:
                y = int((b * H + t * (2300 + 1100 * c)) % (H + 260)) - 130; x = int(a * W * 1.2 - y * .16); n = int(70 + 90 * d); cv2.line(o, (x, y), (x - int(n * .16), y + n), (95, 85, 70), 1 + int(2 * c), cv2.LINE_AA)
        elif t < .9:
            G = np.random.default_rng(int(t * 15) + seed)
            for g in G.random((70, 3)):
                a, r0, R = g[0] * 6.283, (.36 + .2 * g[1]) * H, H; w = .006 + .014 * g[2]; c = int(150 * (1 - t / .9))
                cv2.fillPoly(o, [np.int32([[W / 2 + r0 * math.cos(a), H / 2 + r0 * math.sin(a)], [W / 2 + R * math.cos(a - w), H / 2 + R * math.sin(a - w)], [W / 2 + R * math.cos(a + w), H / 2 + R * math.sin(a + w)]])], (c, c, c), cv2.LINE_AA)
        cv2.add(f, o, f)
    elif name in ('dust', 'snow'):
        for a, b, c, d, e in P[:60]:
            up = name == 'dust'; x = int((a * W + 40 * math.sin(t * .8 + e * 9)) % W); y = int((b * H + t * (-35 - 40 * c if up else 90 + 120 * c)) % H); r = int((3 + 6 * d) * u)
            if up:
                g = .5 + .5 * math.sin(t * 2.2 + e * 12); y0, y1, x0, x1 = max(0, y - r * 4), min(H, y + r * 4), max(0, x - r * 4), min(W, x + r * 4)
                if y1 > y0 and x1 > x0:
                    yy, xx = np.mgrid[y0:y1, x0:x1]; m = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2. * r * r)) * g
                    f[y0:y1, x0:x1] = np.clip(f[y0:y1, x0:x1] + m[..., None] * (90, 215, 255), 0, 255)
            else: cv2.circle(f, (x, y), r, (255, 250, 245), -1, cv2.LINE_AA)
    elif name == 'rays':
        if (W, H) not in RAY:
            o = np.zeros((H // 4, W // 2, 3), np.uint8)
            for k in range(6): cv2.fillPoly(o, [np.int32([[W // 6 + k * 14, -10], [W // 6 + k * 18, -10], [W // 14 + k * W // 14, H // 4 + 9], [k * W // 14, H // 4 + 9]])], (45, 62, 72))
            RAY[W, H] = cv2.resize(cv2.GaussianBlur(o, (0, 0), 7), (W * 2, H))
        k = int(W * .5 + W * .25 * math.sin(t * .35)); cv2.add(f, RAY[W, H][:, k:k + W], f)
    return f
def run(cmd, d, feed=None):
    with open(d / 'ffmpeg.log', 'ab') as log:
        p = subprocess.Popen([FF, '-y', '-hide_banner', '-loglevel', 'warning'] + cmd, stdin=subprocess.PIPE if feed else subprocess.DEVNULL, stderr=log, cwd=HERE)
        if feed:
            try:
                for x in feed: p.stdin.write(x)
                p.stdin.close()
            except BrokenPipeError: pass
        if p.wait(): raise RuntimeError(f'ভিডিও বানানো আটকে গেছে, {d / "ffmpeg.log"} দেখুন')
def render(s, d, du, W, H):
    im = [load(next((d / 'img').glob(f'{i:02}.*'))) for i in range(len(du))]; N = sum(max(1, round(q * FPS)) for q in du); rel = d.relative_to(HERE).as_posix()
    def frame(i, t):
        sc = s['scenes'][i]; p, u, mv = im[i], t / du[i], sc.get('move', 'push')
        if du[i] > 9 and u > .52:             # a long scene changes to a closer shot of the same picture
            h, w = p.shape[:2]; side = i % 3; x0 = int(w * (.17, .06, .28)[side]); p = p[int(h * .08):int(h * .74), x0:x0 + int(w * .66)]; u = (u - .52) / .48; mv = ('pull', 'left', 'right')[side]
        return weather(camera(p, mv, min(1.12, u), t, W, H), sc.get('fx', 'none'), t, i * 7 + 1, W, H)
    def frames():
        c = 0; K = 9
        for i, q in enumerate(du):
            for k in range(max(1, round(q * FPS))):
                f = frame(i, k / FPS)
                if i and k < K:
                    a = (k + 1) / (K + 1); kind = s['scenes'][i].get('move')
                    if kind == 'impact': f = cv2.addWeighted(f, 1, np.full_like(f, 255), (1 - a) ** 2, 0)
                    else:
                        g = frame(i - 1, du[i - 1] + k / FPS)
                        if kind in ('left', 'right'):
                            b = int(1 + 90 * math.sin(a * math.pi)); g, f = cv2.blur(g, (b, 1)), cv2.blur(f, (b, 1))
                        f = cv2.addWeighted(g, 1 - a, f, a, 0)
                c += 1
                if c % 150 == 0: say(f'ভিডিও তৈরি হচ্ছে: {100 * c // N}%')
                yield f.tobytes()
    run(['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(d / 'sound.wav'), '-vf', f'vignette=PI/5.5,ass={rel}/captions.ass:fontsdir=fonts',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(d / 'video.mp4')], d, frames())
def thumbnail(s, d):
    im = load(next((d / 'img').glob('thumb.*'))); f = camera(im, 'none', .5, 0, 1280, 720); g = np.linspace(.45, 1, 1280)[None, :, None] ** .8; f = (f * g).astype(np.uint8); save(d / 'thumb_base.png', cv2.imencode('.png', f)[1].tobytes())
    w = s.get('thumb_text', s['title']).split(); mid = (len(w) + 1) // 2; txt = ' '.join(w[:mid]) + (r'\N{\c&H2AD3FF&}' + ' '.join(w[mid:]) if w[mid:] else '')
    L = max(len(' '.join(w[:mid])), len(' '.join(w[mid:])), 1); size = int(min(190, 1500 / L))
    (d / 'thumb.ass').write_text(ass(1280, 720, size, 0, [r'Dialogue: 0,0:00:00.00,0:00:09.00,C,{\an4\pos(56,360)}' + txt]), 'utf8'); rel = d.relative_to(HERE).as_posix()
    run(['-i', str(d / 'thumb_base.png'), '-vf', f'ass={rel}/thumb.ass:fontsdir=fonts', '-frames:v', '1', '-q:v', '2', str(d / 'thumbnail.jpg')], d); (d / 'thumb_base.png').unlink(); (d / 'thumb.ass').unlink()
def seo(s, d):
    tags, n = [], 0
    for x in s.get('tags', []):
        x = str(x).replace('#', '').replace(',', ' ').strip()
        if x and n + len(x) + 3 < 480: tags.append(x); n += len(x) + 3
    hl, seen = [], set()                     # the story's own tags first (YouTube shows three above the title), then the channel's own
    for x in tags[:10] + [str(h) for h in TRENDS.get('hashtags', [])[:5]] + ['Shakynto', 'BanglaStory', 'BanglaAnime'] + (['Shorts'] if s.get('format') == 'short' else []):
        h = re.sub(r"[\s#,.!?'\"()\-–:;।]+", '', x)
        if h and h.lower() not in seen: seen.add(h.lower()); hl.append('#' + h)
    hs = ' '.join(hl[:15]); s['yt'] = dict(title=s['title'][:98], description=f'{s.get("description", "")}\n\nগল্প ও ভিডিও: Shakynto\n{hs}', tags=', '.join(tags))
    (d / 'youtube.txt').write_text('TITLE\n{title}\n\nDESCRIPTION\n{description}\n\nTAGS\n{tags}\n'.format(**s['yt']), 'utf8')
def make(s, d=None):
    d = d or OUT / datetime.datetime.now().strftime('%Y-%m-%d-%H%M%S'); d.mkdir(parents=True, exist_ok=True); s.setdefault('format', 'short'); W, H = SIZES[s['format']]
    put = lambda: (d / 'story.json').write_text(json.dumps(s, ensure_ascii=False, indent=1), 'utf8')
    if s.get('minutes', 1) >= 4: W, H = 1920, 1080
    put(); pictures(s, d); v = voice(s, d); du = timing(s, v); say('গান তৈরি হচ্ছে'); soundtrack(s, v, du, d); captions(s, du, d, W, H); render(s, d, du, W, H); say('থাম্বনেল আর SEO'); thumbnail(s, d); seo(s, d); put(); say('হয়ে গেছে। নিচে দেখুন।'); return d
def job(fn):
    if JOB['on']: return False
    JOB.update(on=True, log=[], error='')
    def go():
        try: fn()
        except Exception as e: JOB['error'] = str(e); print('ERROR', e)
        JOB['on'] = False
    threading.Thread(target=go, daemon=True).start(); return True

# ---------- YouTube ----------
def yt_token(c):
    y = c['yt']; b = urllib.parse.urlencode(dict(client_id=y['id'], client_secret=y['secret'], refresh_token=y['refresh'], grant_type='refresh_token')).encode()
    return json.loads(http('https://oauth2.googleapis.com/token', {'Content-Type': 'application/x-www-form-urlencoded'}, b))['access_token']
def at_least_a_minute(f):
    """Shanto's rule: no video under one minute goes anywhere. A video of 45 to 60 seconds is slowed a little (picture and sound
    together, pitch kept) to just over a minute; anything shorter is not posted."""
    import subprocess
    f = Path(f)
    try: secs = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.strip() or 0)
    except Exception: return
    if secs >= 60 or not secs: return
    if secs < 45: raise RuntimeError(f'video is only {secs:.0f} seconds, under one minute, so it is not posted')
    k = 61.0 / secs; tmp = f.with_name('stretched.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(f), '-filter_complex', f'[0:v]setpts={k:.4f}*PTS[v];[0:a]atempo={1 / k:.4f}[a]',
                    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', str(tmp)], check=True)
    tmp.replace(f); print(f'Made the video one minute long ({secs:.1f}s -> 61s)')


def upload(d, s, public_at):
    """Send the video as private with a time at which YouTube makes it public. Until then it can be stopped in YouTube Studio."""
    at_least_a_minute(d / 'video.mp4')
    tok = yt_token(settings()); f = d / 'video.mp4'; y = s['yt']
    meta = dict(snippet=dict(title=y['title'], description=y['description'] + '\n\nছবি আর কণ্ঠ AI দিয়ে তৈরি।', tags=y['tags'].split(', '), categoryId='1', defaultLanguage='bn', defaultAudioLanguage='bn'),
        status=dict(privacyStatus='private', publishAt=public_at, selfDeclaredMadeForKids=False, containsSyntheticMedia=True))
    q = urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', json.dumps(meta).encode(),
        {'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json; charset=utf-8', 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(f.stat().st_size)})
    try:
        with urllib.request.urlopen(q, timeout=100) as a: place = a.headers['Location']
        with open(f, 'rb') as fh, urllib.request.urlopen(urllib.request.Request(place, fh, {'Content-Type': 'video/mp4', 'Content-Length': str(f.stat().st_size)}, method='PUT'), timeout=1800) as a: vid = json.loads(a.read())['id']
    except urllib.error.HTTPError as e: raise RuntimeError(f'YouTube {e.code}: {e.read()[:400].decode("utf8", "ignore")}')
    if s['format'] == 'long':
        try: http(f'https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}', {'Authorization': 'Bearer ' + tok, 'Content-Type': 'image/jpeg'}, (d / 'thumbnail.jpg').read_bytes())
        except RuntimeError as e: print('Thumbnail not set:', e)
    say(f'YouTube-এ গেছে: https://youtu.be/{vid}, প্রকাশ হবে {public_at}'); return vid
TIMES = [10, 16, 20]  # hours in Dhaka at which the day's shorts go public, one short for each
LONG = (5, 21)        # one long video a day: (minutes, hour in Dhaka it goes public); None turns it off
def cloud_day(minutes=None):
    """One day's work in the cloud: write, check, make, send, remember."""
    c = settings()
    if not (c['gemini_key'] and c['cf_token'] and c['yt']): return print('The secret SHAKYNTO_SETTINGS is missing or not finished. Nothing was made.')
    now = datetime.datetime.now(datetime.timezone.utc); dhaka = now + datetime.timedelta(hours=6); log = json.loads(LOG.read_text('utf8')) if LOG.exists() else []
    if minutes is None:
        while sum(x['day'] == dhaka.date().isoformat() for x in log) < len(TIMES): log.append(one(1, TIMES[sum(x['day'] == dhaka.date().isoformat() for x in log)], now, dhaka, log))
        if LONG and not any(x['day'] == dhaka.date().isoformat() + ' long' for x in log): log.append(one(LONG[0], LONG[1], now, dhaka, log, ' long'))
        return print('Today is done.')
    one(minutes, TIMES[-1], now, dhaka, log, ' extra')
# ---------- Facebook Page ----------
FB = 'https://graph.facebook.com/v25.0/'
def fb_settings():
    """{"page": Page ID, "token": Page access token}: from the FB_PAGE_ID and FB_PAGE_TOKEN secrets, the SHAKYNTO_FB secret, or "fb" in settings.json."""
    x = os.environ.get('SHAKYNTO_FB')
    if x: return json.loads(x)
    if os.environ.get('FB_PAGE_TOKEN'): return dict(page=os.environ.get('FB_PAGE_ID', ''), token=os.environ['FB_PAGE_TOKEN'])
    return settings().get('fb')
def fb_call(url, fields, body=None, headers=None):
    if body is None: return json.loads(http(url, {'Content-Type': 'application/x-www-form-urlencoded'}, urllib.parse.urlencode(fields).encode()))
    return json.loads(http(url + '?' + urllib.parse.urlencode(fields), headers or {}, body))
def facebook(d, s, when, now=False):
    """Send the same video to the Facebook Page: a short as a Reel, a long video as a Page video, going public at `when` where Facebook allows it."""
    c = fb_settings()
    if not (c and c.get('page') and c.get('token')): return ''
    page, tok, f = c['page'], c['token'], d / 'video.mp4'; y = s['yt']
    at_least_a_minute(f)
    text = f"{y['title']}\n\n{y['description']}"
    at = int(datetime.datetime.strptime(when, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp())
    if s['format'] == 'short':
        r = fb_call(FB + f'{page}/video_reels', dict(upload_phase='start', access_token=tok)); vid = r['video_id']
        size = f.stat().st_size
        with open(f, 'rb') as fh:
            http(r.get('upload_url') or f'https://rupload.facebook.com/video-upload/v25.0/{vid}', {'Authorization': 'OAuth ' + tok, 'offset': '0', 'file_size': str(size), 'Content-Type': 'application/octet-stream'}, fh.read())
        base = dict(access_token=tok, video_id=vid, upload_phase='finish', description=text, title=y['title'])
        try:
            if now: raise RuntimeError('asked to post now')
            fb_call(FB + f'{page}/video_reels', dict(base, video_state='SCHEDULED', scheduled_publish_time=at))
        except RuntimeError as e:
            if not now: print('Facebook would not schedule the Reel, so it goes public now:', e)
            fb_call(FB + f'{page}/video_reels', dict(base, video_state='PUBLISHED'))
    else:
        b = uuid.uuid4().hex; parts = []
        for k, v in (dict(access_token=tok, title=y['title'], description=text) if now else dict(access_token=tok, title=y['title'], description=text, published='false', scheduled_publish_time=at)).items():
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="source"; filename="video.mp4"\r\nContent-Type: video/mp4\r\n\r\n'.encode() + f.read_bytes() + b'\r\n')
        vid = json.loads(http(f'https://graph-video.facebook.com/v25.0/{page}/videos', {'Content-Type': f'multipart/form-data; boundary={b}'}, b''.join(parts) + f'--{b}--\r\n'.encode()))['id']
    say(f'Facebook Page-এ গেছে: {vid}')
    th = d / 'thumbnail.jpg'
    if th.exists():                                              # our own thumbnail as the cover, right away
        try:
            bd = uuid.uuid4().hex; parts = [f'--{bd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in dict(access_token=tok, is_preferred='true').items()]
            parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="source"; filename="thumb.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + th.read_bytes() + b'\r\n')
            http(FB + f'{vid}/thumbnails', {'Content-Type': f'multipart/form-data; boundary={bd}'}, b''.join(parts) + f'--{bd}--\r\n'.encode()); say('Facebook থাম্বনেল বসানো হয়েছে')
        except Exception as e: print('Facebook thumbnail skipped:', str(e)[:200])
    if os.environ.get('IG_CROSSPOST'): instagram(page, tok, vid, text, f)   # off: @shakynto Instagram gets its own reels (zachd/vibe)
    return vid
def instagram(page, tok, vid, text, path=None, thumb_ms=None):
    """Post the same video as an Instagram Reel on the Instagram profile linked to this Facebook Page (if there is one).
    The file is uploaded straight to Instagram (resumable upload). Without a local file, the Facebook copy is downloaded first. Any problem is only printed."""
    try:
        ig = json.loads(urllib.request.urlopen(FB + f'{page}?fields=instagram_business_account&access_token={tok}', timeout=60).read()).get('instagram_business_account', {}).get('id')
        if not ig: return ''
        if not path:
            src = ''
            for _ in range(60):                                    # wait up to ~15 minutes for Facebook to finish processing
                src = json.loads(urllib.request.urlopen(FB + f'{vid}?fields=source&access_token={tok}', timeout=60).read()).get('source') or ''
                if src: break
                time.sleep(15)
            if not src: return print('Instagram: the Facebook copy was not ready, skipped')
            path = Path('/tmp/ig.mp4'); path.write_bytes(urllib.request.urlopen(src, timeout=300).read())
        at_least_a_minute(path)
        data = Path(path).read_bytes()
        r = fb_call(FB + f'{ig}/media', dict(media_type='REELS', upload_type='resumable', caption=text[:2150], share_to_feed='true', access_token=tok, **({'thumb_offset': str(thumb_ms)} if thumb_ms is not None else {})))
        up = urllib.request.Request(r.get('uri') or f"https://rupload.facebook.com/ig-api-upload/v25.0/{r['id']}", data=data, method='POST',
                                    headers={'Authorization': f'OAuth {tok}', 'offset': '0', 'file_size': str(len(data))})
        print('Instagram upload:', urllib.request.urlopen(up, timeout=600).read()[:200])
        m = r['id']
        for _ in range(90):
            st = json.loads(urllib.request.urlopen(FB + f'{m}?fields=status_code,status&access_token={tok}', timeout=60).read())
            if st.get('status_code') == 'FINISHED': break
            if st.get('status_code') == 'ERROR': return print('Instagram could not process the video:', st.get('status'))
            time.sleep(10)
        p = fb_call(FB + f'{ig}/media_publish', dict(creation_id=m, access_token=tok))
        say(f"Instagram-এ গেছে: {p.get('id')}"); return p.get('id')
    except Exception as e:
        print('Instagram post skipped:', str(e)[:300]); return ''
def one(minutes, hour, now, dhaka, log, mark=''):
    for _ in range(3):
        s = write_story('', '', 'long' if minutes >= 4 else 'short', minutes)
        if safe(s): break
    else: raise RuntimeError('No story passed the check today.')
    d = make(s); at = dhaka.replace(hour=hour, minute=0, second=0, microsecond=0) - datetime.timedelta(hours=6)
    if at < now + datetime.timedelta(hours=1): at = now + datetime.timedelta(hours=2)
    vid = upload(d, s, at.strftime('%Y-%m-%dT%H:%M:%SZ')) if settings()['yt'] else ''
    try: fb = facebook(d, s, at.strftime('%Y-%m-%dT%H:%M:%SZ'))   # a Facebook problem never stops YouTube
    except Exception as e: fb = ''; print('Facebook problem, YouTube is fine:', e)
    new = dict(day=dhaka.date().isoformat() + mark, title=s['title'], video=vid, **({'fb': fb} if fb else {})); LOG.write_text(json.dumps(log + [new], ensure_ascii=False, indent=1), 'utf8'); return new

# ---------- page ----------
class Web(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, b, ct='application/json; charset=utf-8', code=200):
        b = b if isinstance(b, bytes) else json.dumps(b, ensure_ascii=False).encode(); self.send_response(code); self.send_header('Content-Type', ct); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); self.end_headers()
        try: self.wfile.write(b)
        except ConnectionError: pass
    def ok(self): return self.headers.get('Host', '') in (f'localhost:{PORT}', f'127.0.0.1:{PORT}')
    def do_GET(self):
        if not self.ok(): return self.out({}, code=403)
        if self.path == '/': return self.out((HERE / 'page.html').read_bytes(), 'text/html; charset=utf-8')
        if self.path == '/state':
            c = settings(); vids = []
            for p in sorted(OUT.glob('*/video.mp4'), reverse=True)[:20]:
                try: vids.append(dict(id=p.parent.name, **json.loads((p.parent / 'story.json').read_text('utf8'))['yt']))
                except (KeyError, ValueError, OSError): pass
            return self.out(dict(job=JOB, videos=vids, story=JOB.get('story'), keys=dict(gemini=bool(c['gemini_key']), cf=bool(c['cf_token'])), auto=c['auto'], cf_account=c['cf_account'], voice=c['voice']))
        m = re.fullmatch(r'/v/([\w-]+)/(video\.mp4|thumbnail\.jpg)', self.path)
        p = OUT / m[1] / m[2] if m else None
        return self.out(p.read_bytes(), 'video/mp4' if m[2][0] == 'v' else 'image/jpeg') if p and p.exists() else self.out({}, code=404)
    def do_POST(self):
        if not self.ok() or self.headers.get('X-Studio') != '1': return self.out({}, code=403)
        q = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}')
        if self.path == '/settings':
            c = settings(); c.update({k: v.strip() if isinstance(v, str) else v for k, v in q.items() if k in DEF and v != ''}); SET.write_text(json.dumps(c, indent=1), 'utf8'); return self.out({'ok': 1})
        if self.path == '/story':
            def f(): say('গল্প লেখা হচ্ছে'); JOB['story'] = write_story(q.get('topic', ''), q.get('note', ''), q.get('format', 'short'), float(q.get('minutes') or 5)); say('গল্প তৈরি। পড়ে নিজের মতো বদলান।')
            JOB['story'] = None; return self.out({'ok': job(f)})
        if self.path == '/video':
            JOB['story'] = None; old = OUT / q['id'] if re.fullmatch(r'[\w-]+', q.get('id', '')) and (OUT / q['id']).is_dir() else None   # an id makes that video again and keeps its finished parts
            return self.out({'ok': job(lambda: make(q.get('story') or json.loads((old / 'story.json').read_text('utf8')), old))})
        if self.path == '/open' and re.fullmatch(r'[\w-]+', q.get('id', '')) and (OUT / q['id']).is_dir() and hasattr(os, 'startfile'): os.startfile(OUT / q['id'])
        self.out({'ok': 1})
def daily():
    while True:
        c = settings(); today = datetime.date.today().isoformat()
        tried = JOB.get('tried', ('', 0, 0)); n = tried[1] if tried[0] == today else 0   # up to three tries a day, an hour apart
        if c['auto'] and c['gemini_key'] and c['cf_token'] and not JOB['on'] and n < 3 and (n == 0 or time.time() - tried[2] > 3600) and not list(OUT.glob(today + '*/video.mp4')):
            JOB['tried'] = (today, n + 1, time.time()); job(lambda: make(write_story('', '', c['format'], c['minutes'])))
        time.sleep(60)
def fb_check():
    """Check the Facebook secrets without posting anything: which Page, and whether the key lasts and may post."""
    c = fb_settings()
    if not (c and c.get('page') and c.get('token')): sys.exit('FB_PAGE_ID or FB_PAGE_TOKEN is missing.')
    p = json.loads(http(FB + c['page'] + '?' + urllib.parse.urlencode(dict(fields='name', access_token=c['token'])), {}, None))
    print('Page:', p.get('name'), p.get('id'))
    try:
        t = json.loads(http(FB + 'debug_token?' + urllib.parse.urlencode(dict(input_token=c['token'], access_token=c['token'])), {}, None))['data']
        print('Key type:', t.get('type'), '| valid:', t.get('is_valid'), '| expires:', 'never' if not t.get('expires_at') else datetime.datetime.fromtimestamp(t['expires_at'], datetime.timezone.utc).date(), '| may post:', 'pages_manage_posts' in t.get('scopes', []))
    except RuntimeError as e: print('Could not read the key details:', e)
FB_TOPIC = 'a heart-touching everyday Bangladeshi family story with a surprise at the end, about a quiet sacrifice by a father, mother or sibling'
FB_NOTE = 'Made for Facebook Reels: the very first sentence must stop people from scrolling; the last line should make people want to share it and write in the comments, and end with a short spoken ask to follow Shakynto (ফলো করো শাকিন্তো).'
FB_NOTE_LONG = ('Made for a Facebook Page video of a few minutes: the very first sentence must stop people from scrolling, every minute must open a new question '
    'so people keep watching to the end, a real surprise near the end that was prepared earlier, and the last line should make people want to share it and write in the comments, and end with a short spoken ask to follow Shakynto (ফলো করো শাকিন্তো).')
def facebook_now():
    """Make one video for the Facebook Page only and post it at once: a Reel, or a longer video when MINUTES is given."""
    c = settings()
    if not (c['gemini_key'] and c['cf_token']): sys.exit('The secret SHAKYNTO_SETTINGS is missing.')
    minutes = float(os.environ.get('MINUTES') or 1); fmt = 'long' if minutes >= 3 else 'short'   # minutes filled in: a longer Page video
    for _ in range(3):
        st = write_story(os.environ.get('TOPIC') or FB_TOPIC, FB_NOTE if fmt == 'short' else FB_NOTE_LONG, fmt, minutes)
        if safe(st): break
    else: raise RuntimeError('No story passed the check.')
    d = make(st); now = datetime.datetime.now(datetime.timezone.utc)
    fb = facebook(d, st, now.strftime('%Y-%m-%dT%H:%M:%SZ'), now=True)
    if not fb: sys.exit('FB_PAGE_ID or FB_PAGE_TOKEN is missing, nothing was posted.')
    log = json.loads(LOG.read_text('utf8')) if LOG.exists() else []
    LOG.write_text(json.dumps(log + [dict(day=(now + datetime.timedelta(hours=6)).date().isoformat() + ' facebook', title=st['title'], video='', fb=fb)], ensure_ascii=False, indent=1), 'utf8')
COVER_ART = ('Wide anime key visual for a page banner. One single original young man, about 20, handsome, short tousled jet-black hair, warm brown eyes, '
    'a calm confident half-smile, open dark bomber jacket over a plain white t-shirt, seen from the waist up, standing on the right side of the frame and looking at the viewer. '
    'City rooftop at dusk, glowing purple, pink and orange sky, soft clouds, city lights far below, small floating light particles. '
    'The left half of the picture is open sky with nothing in it. Highly detailed, artistic, beautiful rim light on his hair.')
COVER_LIGHT = ['', ' Golden hour, warm sunset glow on his face.', ' Night just begun, neon city glow and a big moon.']
def cover_art():
    """Make three wide cover pictures for the Facebook Page and keep them in the repo (topic starting with 'cover:')."""
    d = HERE / 'cover'; d.mkdir(exist_ok=True)
    p = os.environ.get('TOPIC', '')[6:].strip() or COVER_ART
    for i, light in enumerate(COVER_LIGHT):
        f = d / f'art{i + 1}.png'
        if f.exists(): f.unlink()
        for w, h in ((1680, 640), (1280, 720)):
            try: picture(p + light, w, h, f); print('made', f.name, w, h); break
            except Exception as e: print('size', w, h, 'did not work:', e)
    subprocess.run(['git', 'add', '-f', 'cover'], cwd=HERE)
def youtube_from_facebook(fb_id):
    """Send a video that is already on the Facebook Page to the YouTube channel too (topic 'youtube:<Facebook video id>'). It goes public in about 15 minutes."""
    c = fb_settings(); tok = c['token']
    v = json.loads(http(FB + fb_id + '?' + urllib.parse.urlencode(dict(fields='source,title,description,thumbnails{uri,is_preferred,width}', access_token=tok)), {}, None))
    if not v.get('source'): sys.exit('Facebook gave no download link for this video.')
    d = OUT / ('facebook-' + fb_id); d.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(v['source'], timeout=300) as r, open(d / 'video.mp4', 'wb') as fh:
        while b := r.read(1 << 20): fh.write(b)
    th = sorted(v.get('thumbnails', {}).get('data', []), key=lambda t: (not t.get('is_preferred'), -t.get('width', 0)))
    if th:
        with urllib.request.urlopen(th[0]['uri'], timeout=100) as r: (d / 'thumbnail.jpg').write_bytes(r.read())
    log = json.loads(LOG.read_text('utf8')) if LOG.exists() else []
    title = next((x['title'] for x in log if x.get('fb') == fb_id), v.get('title') or '')
    text = v.get('description', ''); body = text.split('\n\n', 1)[1] if text.startswith(title) and '\n\n' in text else text
    tags = ', '.join(dict.fromkeys(re.findall(r'#(\S+)', body)))
    st = dict(format='long' if (d / 'thumbnail.jpg').exists() else 'short', yt=dict(title=title[:98], description=body, tags=tags))
    at = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=15)).strftime('%Y-%m-%dT%H:%M:%SZ')
    vid = upload(d, st, at)
    for x in log:
        if x.get('fb') == fb_id: x['video'] = vid
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1), 'utf8')
def gh_get(url):
    """GET from the GitHub API with this run's own token. A download link is followed without the token, as the file store wants."""
    class Stay(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a): return None
    try:
        with urllib.request.build_opener(Stay).open(urllib.request.Request(url, headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Accept': 'application/vnd.github+json'}), timeout=100) as r: return r.read()
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307, 308):
            with urllib.request.urlopen(e.headers['Location'], timeout=600) as r: return r.read()
        raise RuntimeError(f'GitHub {e.code}: {e.read()[:200].decode("utf8", "ignore")}')
def length(f):
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', subprocess.run([FF, '-i', str(f)], capture_output=True, text=True).stderr)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0
def facebook_today(plan=''):
    """Put YouTube videos made before Facebook was connected on the Page too (topic 'facebook:...'). The YouTube key may only upload, so the files come from the run artifacts.
    'facebook:list' prints the files found with their run, time and length. 'facebook:<folder>=<YouTube id>@<Dhaka hour>;...' posts each file: a past hour goes up now, a later one is set for that hour."""
    import io, zipfile
    now = datetime.datetime.now(datetime.timezone.utc); want = dict(x.split('=', 1) for x in plan.replace(',', ';').split(';') if '=' in x)
    repo = os.environ.get('GH_REPO', 'shanto070/shakynto-studio'); found = {}
    for a in json.loads(gh_get(f'https://api.github.com/repos/{repo}/actions/artifacts?per_page=60'))['artifacts']:
        if a['expired'] or now - datetime.datetime.fromisoformat(a['created_at'].replace('Z', '+00:00')) > datetime.timedelta(hours=30): continue
        z = zipfile.ZipFile(io.BytesIO(gh_get(a['archive_download_url'])))
        for n in z.namelist():
            m = re.search(r'(\d{4}-\d\d-\d\d-\d{6})/video\.mp4$', n)
            if not m or (want and m[1] not in want): continue
            d = OUT / 'from-artifacts' / m[1]; d.mkdir(parents=True, exist_ok=True); (d / 'video.mp4').write_bytes(z.read(n)); found[m[1]] = d
            print(f"run {a['workflow_run']['id']} | made {m[1]} UTC | {length(d / 'video.mp4'):.1f} s")
    if not want: return
    log = json.loads(LOG.read_text('utf8')) if LOG.exists() else []
    for folder, rest in want.items():
        vid, hour = (rest.split('@') + [''])[:2]; x = next((e for e in log if e.get('video') == vid.strip()), None); d = found.get(folder.strip())
        if not (x and d): print('Skipped', folder, rest, '(no such file or YouTube id)'); continue
        if x.get('fb'): print('Already on Facebook:', x['title']); continue
        st = dict(title=x['title'], format='long' if x['day'].endswith('long') else 'short')
        st.update(ask_json(f'Write for a Bangla anime-style story video titled "{x["title"]}". Return JSON only: {{"description": 2 or 3 natural Bangla sentences that make people want to watch, without the ending, "tags": 12 to 15 short tags in Bangla and English}}', .8))
        seo(st, d); at = (now + datetime.timedelta(hours=6)).replace(hour=int(hour or 0), minute=0, second=0, microsecond=0) - datetime.timedelta(hours=6)
        try: x['fb'] = facebook(d, st, at.strftime('%Y-%m-%dT%H:%M:%SZ'), now=at < now + datetime.timedelta(minutes=20))
        except Exception as e: print('Facebook problem with', x['title'], e)
        LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1), 'utf8')
if __name__ == '__main__' and '--facebook-now' in sys.argv and os.environ.get('TOPIC', '').strip().lower().startswith('facebook:'):
    facebook_today(os.environ['TOPIC'].split(':', 1)[1].strip().replace('list', ''))
elif __name__ == '__main__' and '--facebook-now' in sys.argv and os.environ.get('TOPIC', '').strip().lower().startswith('youtube:'):
    youtube_from_facebook(os.environ['TOPIC'].split(':', 1)[1].strip())
elif __name__ == '__main__' and '--facebook-now' in sys.argv and os.environ.get('TOPIC', '').strip().lower().startswith('cover:'):
    cover_art()
elif __name__ == '__main__' and '--facebook-now' in sys.argv:
    OUT.mkdir(exist_ok=True); facebook_now()
elif __name__ == '__main__' and '--fb-check' in sys.argv:
    fb_check()
elif __name__ == '__main__' and '--daily' in sys.argv:
    OUT.mkdir(exist_ok=True); m = os.environ.get('MINUTES'); cloud_day(float(m) if m else None)
elif __name__ == '__main__':
    OUT.mkdir(exist_ok=True); threading.Thread(target=daily, daemon=True).start(); srv = ThreadingHTTPServer(('127.0.0.1', PORT), Web); print(f'Shakynto Studio: http://localhost:{PORT}\nKeep this window open while you work.')
    if '--quiet' not in sys.argv: webbrowser.open(f'http://localhost:{PORT}')
    srv.serve_forever()
