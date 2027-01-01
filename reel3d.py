"""Reel 3D: "কেন?" ধাঁচের 3D Reels, ভাইরাল ট্রান্সফরমার ভিডিওর (১০ হাজার+ রিঅ্যাকশন) গঠন মেনে।
হুক প্রশ্ন + চমকের দ্বিতীয় লাইন → জিনিসটা ধাপে ধাপে তৈরি হয় → "যদি পানি দিই?" পরীক্ষা → আসল কারণ → শুরুতে বলা চমকের উত্তর → কমেন্টের প্রশ্ন।
হলুদ হুডির একই ছেলে সঞ্চালক, ঢাকার রাস্তা, মূল শব্দ হলুদ রঙের ক্যাপশন, ৬টা নির্দিষ্ট হ্যাশট্যাগ।
ছবি আঁকে Studio এর 3D explainer ইঞ্জিন দিয়েই; পোস্ট হয় Studio এর একই YouTube আর Facebook দিয়ে।
চালানো: python reel3d.py  (TOPIC=draft হলে শুধু বানায়, পোস্ট করে না)"""
import datetime, json, os, re, sys
import studio as S
import cartoon as C

MARK = 'reel3d'
HOST = ('Host: a cheerful Bangladeshi boy about 12 years old, messy black hair, big brown eyes, a bright yellow hoodie, blue jeans, white sneakers, '
        'stylized 3D cartoon kid like a modern animated series, always the same look.')
STYLE = ('Clean stylized 3D cartoon render like a modern kids animated series: smooth rounded shapes, bright cheerful colours, soft daylight, gentle shadows, '
         'a Dhaka street behind with small shops, tea stall, pharmacy, electric wires and trees, signboards blank. '
         'The object is shown big and clear in the middle, like a toy model being assembled. No text, no letters, no numbers, no logo, no watermark. ')
OBJECTS = ('an electric transformer on a pole, a pressure cooker, a rice cooker, a ceiling fan, a refrigerator, an air conditioner, an electric meter, '
           'a water pump and roof tank, a mobile phone tower, a CNG auto rickshaw engine, a rickshaw brake, a gas cylinder, a solar panel, a power bank, '
           'a microwave oven, a washing machine, an IPS battery, a bridge, a lift, a train track, a ship, a plane wing, a tube light, a voltage stabilizer')
PROMPT = '''You write one viral Bangla 3D Facebook Reel / YouTube Short for the channel Shakynto, copying the shape of a Bangla reel that got over ten thousand reactions:
"ট্রান্সফরমার ঠান্ডা করতে পানি না দিয়ে তেল ব্যবহার করা হয় কেন? 🤯⚡" with the teaser line "আর জানো কি, ট্রান্সফরমারও তোমার মতো শ্বাস নেয়! 😳".
Pick ONE object people in Bangladesh see every day and ask a surprising "কেন" question about it. Choose from these or similar: {objects}.
Do not repeat these earlier titles: {old}.
Shape, {n} scenes, each "say" one short spoken Bangla sentence, lively like a friend talking to a friend:
1. Hook: the question itself, said so people stop scrolling.
2. The object is built in front of the viewer part by part: each scene adds ONE part and says what it does in very simple words (this is most of the video).
3. The silly test: "what if we used X instead?" and the dramatic thing that would happen.
4. The real reason, simple enough for a 12-year-old.
5. The surprising bonus fact promised in the teaser line, paid off near the end.
6. Last line: a question that makes people comment, then "ফলো করো শাকিন্তো".
Facts must be correct. If something is dangerous, say so and set "warn": true for that scene.
For every scene give "key": the one or two most important Bangla words of that sentence (copied exactly from "say"), to show in yellow.
Return JSON only: {{"title": Bangla question title under 70 characters ending with two fitting emoji like 🤯⚡,
"teaser": one Bangla line "আর জানো কি, ..." with a surprising fact and one emoji,
"object": the object in English, "thumb_text": 2 to 4 Bangla words, "thumb_art": English thumbnail idea with the boy host and the object,
"hashtags": exactly 6 hashtags: #BanglaFacts, #ScienceBangla, one English hashtag of the object, #BanglaReels, #3DAnimation, one Bangla hashtag of the topic,
"mood": "happy|tense|mystery|calm",
"scenes": [{{"say": Bangla, "key": Bangla words from say, "art": English description of one 3D shot of this step (what part is added or what happens, camera angle; the boy host may appear),
"cast": "main" if the boy is seen, else "none", "move": "push|pull|left|right|up|down|impact",
"mark": "none|arrow|ring|sparks|splash|check|cross|question|heat|smoke|fire", "at": "center|top|bottom|left|right", "warn": true or false}}]}}'''


def write(minutes):
    n = max(10, min(40, round(minutes * 60 / 4.2)))
    s = S.ask_json(PROMPT.format(objects=OBJECTS, old=S.titles(), n=f'{n - 2} to {n + 2}'), 1.0)
    if not s.get('scenes') or not s.get('title'): raise RuntimeError('The script came back empty.')
    s['character'] = HOST; s['format'] = 'long' if minutes >= 3 else 'short'
    tags = [t if t.startswith('#') else '#' + t for t in s.get('hashtags', [])][:6] or ['#BanglaFacts', '#ScienceBangla', '#BanglaReels', '#3DAnimation']
    s['hashtags'] = tags; s['tags'] = [t.lstrip('#') for t in tags] + ['Shakynto']
    s['description'] = s.get('teaser', '')
    for x in s['scenes']:
        x['cast'] = x.get('cast') if x.get('cast') in ('main', 'none') else 'none'; x.setdefault('fx', 'none')
    return s


def yellow_keys(s, d):
    """মূল শব্দগুলো ক্যাপশনে গোলাপি করে দেয় (ভাইরাল ভিডিওর মতো); যে শব্দ এখন বলা হচ্ছে সেটা আগের মতোই হলুদ থাকে।"""
    f = d / 'captions.ass'; lines = f.read_text('utf8').split('\n')
    strip = lambda w: w.strip('।,?!.:;"\'()')
    keys = {strip(w) for x in s['scenes'] for w in str(x.get('key', '')).split() if len(strip(w)) > 1}
    for i, line in enumerate(lines):
        if line.startswith('Dialogue: 1,'):
            head, text = ','.join(line.split(',', 4)[:4]), line.split(',', 4)[4]
            tokens = text.split(' ')
            tokens = [r'{\c&HB469FF&}' + t + r'{\c&HFFFFFF&}' if '{' not in t and strip(t) in keys else t for t in tokens]
            lines[i] = head + ',' + ' '.join(tokens)
    f.write_text('\n'.join(lines), 'utf8')


def make(s, d):
    old_host, old_caps = C.HOST, S.captions
    def caps(s2, du, d2, W, H):
        old_caps(s2, du, d2, W, H); yellow_keys(s2, d2)
    C.HOST, S.captions = HOST, caps
    old_style = C.STYLE3D; C.STYLE3D = STYLE
    try: C.explainer_make(s, d)
    finally: C.HOST, S.captions, C.STYLE3D = old_host, old_caps, old_style
    # ভাইরাল ভিডিওর মতো ছোট ক্যাপশন: প্রশ্ন, চমকের লাইন, ঠিক ৬টা হ্যাশট্যাগ
    y = s.setdefault('yt', {})
    y['title'] = s['title'][:95]
    y['description'] = f"{s.get('teaser', '')}\n\n{' '.join(s['hashtags'])} #Shakynto"


def done_today():
    day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).date().isoformat()
    log = json.loads(S.LOG.read_text('utf8')) if S.LOG.exists() else []
    return sum(1 for x in log if x.get('day') == f'{day} {MARK}' and (x.get('fb') or x.get('video')))


def main():
    draft = os.environ.get('TOPIC', '').lower().startswith('draft')
    if not draft and os.environ.get('DAILY_MAX'):
        hour = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).hour
        due = min(int(os.environ['DAILY_MAX']), sum(hour >= int(h) for h in os.environ.get('SLOTS', '6').split(',')))
        if done_today() >= due: return print(f'Today already has {done_today()} Reel 3D videos; {due} due by now.')
    minutes = float(os.environ.get('MINUTES') or 2)
    for _ in range(3):
        s = write(minutes)
        if S.safe(s): break
    else: sys.exit('The script did not pass the safety check three times.')
    S.say('Reel 3D: ' + s['title'])
    d = S.OUT / ('reel3d-' + datetime.datetime.now().strftime('%Y-%m-%d-%H%M%S')); d.mkdir(parents=True, exist_ok=True)
    make(s, d)
    if draft: return print('Draft only:', d / 'video.mp4')
    now = datetime.datetime.now(datetime.timezone.utc)
    x = dict(day=(now + datetime.timedelta(hours=6)).date().isoformat() + ' ' + MARK, title=s['title'], video='')
    try:
        if S.settings().get('yt'): x['video'] = S.upload(d, s, (now + datetime.timedelta(minutes=15)).strftime('%Y-%m-%dT%H:%M:%SZ'))
    except Exception as e: print('YouTube problem:', e)
    try: x['fb'] = S.facebook(d, s, now.strftime('%Y-%m-%dT%H:%M:%SZ'), now=True)
    except Exception as e: print('Facebook problem:', e)
    log = json.loads(S.LOG.read_text('utf8')) if S.LOG.exists() else []
    S.LOG.write_text(json.dumps(log + [x], ensure_ascii=False, indent=1), 'utf8'); S.say('Reel 3D শেষ: ' + s['title'])


if __name__ == '__main__':
    main()
