"""Shakynto Viral: studies what is going viral right now in Bangla Facebook Reels and YouTube Shorts,
picks the genre and subject that fit best, and makes and posts one original video in that style with the trending hashtags.
Genres it looks at: funny cartoon stories, 3D what-if and why videos, business, farming, motivation, history explained, science facts.
Funny, motivational and everyday stories become a moving 2D cartoon; explanations (business, farming, history, science, what-if) become a 3D explainer."""
import datetime, json, os, random, sys
import studio as S

GENRES = ['funny cartoon story', '3D what-if or why explainer', 'business idea or money lesson', 'farming and village skills', 'motivational true-to-life story', 'history explained simply', 'surprising science fact']
STORY = ()   # every viral video is made in 3D now (the 2D drawn cartoon looked too plain)

def pick():
    """Ask Gemini, with a web search, for one fresh idea in the genre that is most viral right now."""
    t = S.trends(); done = S.titles()
    q = (f'Today is {datetime.date.today().isoformat()}. Search the web for the Bangla short videos that are going viral THIS WEEK on Facebook Reels and YouTube Shorts in Bangladesh, in these genres: {GENRES}. '
         f'What we already know about current trends: {json.dumps({k: v for k, v in t.items() if k != "_"}, ensure_ascii=False)}. '
         f'Choose the genre that gets the most views right now, and invent ONE new video idea in it for our channel Shakynto. It must be original, not a copy of any video, no real people, no brands, no politics, no religion disputes, nothing dangerous to copy. '
         f'Do not repeat these earlier titles: {done}. '
         'Return JSON only: {"genre": one of the genres above exactly, "idea": the video idea in 1 or 2 English sentences, with the surprising angle that makes people watch, '
         '"hook": the first line in Bangla, "hashtags": 12 trending hashtags without #, Bangla and English, "why": one English sentence on why this is trending}')
    x = S.searched(q, 1.0)
    if x.get('genre') not in GENRES: x['genre'] = random.choice(GENRES)
    return x

def post_test(run):
    """Post a video that an earlier draft run made: topic 'post:<run id>'. The story (title, text, tags) is kept in post-<run id>.json."""
    import io, zipfile
    s = json.loads((S.HERE / f'post-{run}.json').read_text('utf8')); repo = os.environ.get('GH_REPO', 'shanto070/shakynto-studio')
    arts = json.loads(S.gh_get(f'https://api.github.com/repos/{repo}/actions/runs/{run}/artifacts'))['artifacts']
    z = zipfile.ZipFile(io.BytesIO(S.gh_get(arts[0]['archive_download_url']))); n = next(x for x in z.namelist() if x.endswith('video.mp4'))
    d = S.OUT / f'post-{run}'; d.mkdir(parents=True, exist_ok=True); (d / 'video.mp4').write_bytes(z.read(n)); S.seo(s, d)
    now = datetime.datetime.now(datetime.timezone.utc); x = dict(day=(now + datetime.timedelta(hours=6)).date().isoformat() + ' viral', title=s['title'], video='')
    try: x['video'] = S.upload(d, s, (now + datetime.timedelta(minutes=15)).strftime('%Y-%m-%dT%H:%M:%SZ'))
    except Exception as e: print('YouTube problem:', e)
    try: x['fb'] = S.facebook(d, s, now.strftime('%Y-%m-%dT%H:%M:%SZ'), now=True)
    except Exception as e: print('Facebook problem:', e)
    log = json.loads(S.LOG.read_text('utf8')) if S.LOG.exists() else []; S.LOG.write_text(json.dumps(log + [x], ensure_ascii=False, indent=1), 'utf8'); print('Posted:', x)

if __name__ == '__main__' and os.environ.get('TOPIC', '').strip().lower().startswith('post:'):
    S.OUT.mkdir(exist_ok=True); post_test(os.environ['TOPIC'].split(':', 1)[1].strip())
elif __name__ == '__main__':
    S.OUT.mkdir(exist_ok=True); os.environ['MARK'] = 'viral'
    import cartoon as C
    draft = os.environ.get('TOPIC', '').strip().lower().startswith('draft')
    if os.environ.get('DAILY_MAX'):            # same once-per-slot rule as the other scheduled videos, checked before any work
        day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)); n = sum(1 for v in (json.loads(S.LOG.read_text('utf8')) if S.LOG.exists() else []) if v.get('day') == day.date().isoformat() + ' viral' and (v.get('fb') or v.get('video')))
        if n >= min(int(os.environ['DAILY_MAX']), sum(day.hour >= int(h) for h in os.environ.get('SLOTS', '12,15,18,20,22').split(','))): sys.exit(print(f'Today already has {n} viral videos.'))
    x = pick(); S.say(f"ভাইরাল ধরন: {x['genre']} — {x.get('why', '')}"); print(json.dumps(x, ensure_ascii=False, indent=1))
    S.TRENDS['hashtags'] = list(x.get('hashtags', [])) + [h for h in S.TRENDS.get('hashtags', []) if h not in x.get('hashtags', [])]
    os.environ['KIND'] = '2D story' if x['genre'] in STORY else '3D explainer'
    os.environ['TOPIC'] = ('draft: ' if draft else '') + f"{x['idea']} Genre: {x['genre']}. Start with this kind of line: {x.get('hook', '')}"
    if x['genre'] in STORY: C.NOTE = C.NOTE + ' This is a ' + x['genre'] + '. ' + ('Make it truly funny, with a silly twist at the end.' if 'funny' in x['genre'] else 'Make it moving and end with a lesson people want to share.')
    os.environ.pop('DAILY_MAX', None); C.cartoon_now()
