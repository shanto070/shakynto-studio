"""সকালের লম্বা ভিডিও: গতকালের সব "ভাবো তো যদি" ভিডিও একসাথে, মাঝে মাঝে বাংলা শিরোনাম কার্ড, শুরুতে আর শেষে ফলো করার অনুরোধ।
ভিডিওগুলো পেজ থেকেই নামানো হয় (নতুন রেন্ডার লাগে না)। পেজে "লম্বা ভিডিও" হিসেবে যায়।"""
import datetime, json, os, subprocess, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path[:0] = [str(ROOT)]
FONT = HERE / 'engine' / 'fonts' / 'hind-siliguri-bengali-700-normal.woff2'


def card(text, sub, out, secs=2.2):
    """A Bangla title card (HTML in the browser, so the Bangla letters join properly) turned into a short clip with silence."""
    import re; sub = re.sub(r'[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F]', '', sub).strip()   # no emoji (the server has no emoji font)
    html = out.with_suffix('.html')
    html.write_text(f'''<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:H;src:url({FONT.as_uri()})}}
body{{margin:0;width:1080px;height:1920px;display:flex;flex-direction:column;align-items:center;justify-content:center;
background:radial-gradient(circle at 50% 35%,#2f4bd6,#1b1f6b 55%,#0b0d2b);font-family:H;color:#fff;text-align:center}}
h1{{font-size:96px;line-height:1.25;margin:0 70px}} p{{font-size:60px;color:#ffd23f;margin:40px 70px 0}}</style>
<h1>{text}</h1><p>{sub}</p>''', 'utf8')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.goto(html.as_uri())
        pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(out.with_suffix('.png'))); b.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', str(out.with_suffix('.png')), '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
                    '-t', str(secs), '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-c:a', 'aac', '-shortest', str(out)], check=True)


def main():
    import studio as S
    c = {'page': os.environ['BHABO_PAGE_ID'], 'token': os.environ['BHABO_PAGE_TOKEN']}
    os.environ['SHAKYNTO_FB'] = json.dumps(c)
    day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).date()
    want = (day - datetime.timedelta(days=1)).isoformat()
    log = json.loads(S.LOG.read_text('utf8'))
    items = sorted([x for x in log if str(x.get('day', '')).startswith(want + ' bhabo') and x.get('fb') and 'long' not in x['day']], key=lambda x: 'night' not in x['day'])   # the longer night videos first
    if len(items) < 2: return print('Not enough videos from yesterday for a long video:', len(items))
    d = ROOT / 'videos' / ('bhabo-long-' + day.isoformat()); d.mkdir(parents=True, exist_ok=True)
    parts, used, total = [], [], 5.2
    card('ভাবো তো যদি', 'গতকালের অবাক করা "যদি" একসাথে', d / 'c0.mp4'); parts.append(d / 'c0.mp4')
    for i, x in enumerate(items):
        r = json.loads(urllib.request.urlopen(f"https://graph.facebook.com/v25.0/{x['fb']}?fields=source&access_token={c['token']}").read())
        f = d / f'v{i}.mp4'; f.write_bytes(urllib.request.urlopen(r['source']).read())
        secs = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout or 0)
        if total + secs > 235 and total > 60: break               # about 4 minutes in all
        total += secs + 1.8; used.append(x)
        card(f'{len(used)} নম্বর', x['title'], d / f'c{i + 1}.mp4', 1.8); parts += [d / f'c{i + 1}.mp4', f]
    card('ভালো লাগলে শেয়ার করো', 'আরও জানতে ফলো করো ভাবো তো যদি', d / 'end.mp4', 3); parts.append(d / 'end.mp4')
    norm = []
    for k, f in enumerate(parts):                    # same size, fps and sound format, so they join cleanly
        o = d / f'n{k}.mp4'; norm.append(o)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(f), '-vf', 'scale=1080:1920,fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast',
                        '-crf', '20', '-c:a', 'aac', '-ar', '44100', '-ac', '2', str(o)], check=True)
    (d / 'list.txt').write_text(''.join(f"file '{f}'\n" for f in norm))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(d / 'list.txt'), '-c', 'copy', '-movflags', '+faststart', str(d / 'video.mp4')], check=True)
    title = f'ভাবো তো যদি: {len(used)}টা অবাক করা প্রশ্নের উত্তর একসাথে 🤯'
    desc = '\n'.join(f'{i + 1}. {x["title"]}' for i, x in enumerate(used)) + '\n\nআরও জানতে ফলো করো ভাবো তো যদি।\n#ভাবোতোযদি #BanglaFacts #WhatIf #3DAnimation'
    s = {'title': title, 'format': 'long', 'yt': {'title': title, 'description': desc, 'tags': ''}}
    now = datetime.datetime.now(datetime.timezone.utc)
    fb = S.facebook(d, s, now.strftime('%Y-%m-%dT%H:%M:%SZ'), now=True)
    S.LOG.write_text(json.dumps(log + [dict(day=day.isoformat() + ' bhabo-long', title=title, video='', fb=fb)], ensure_ascii=False, indent=1), 'utf8')


if __name__ == '__main__':
    main()
