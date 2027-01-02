"""Claude Reel লেখক: প্রতিদিন নতুন একটা পর্ব (episodes/<id>.js) লেখায় — স্ক্রিপ্ট আর পুরো 3D অ্যানিমেশনের কোড।
Studio এর Gemini key দিয়ে লেখা হয় (টাকা লাগে না)। লেখার পর ব্রাউজারে কয়েকটা ফ্রেম এঁকে দেখে; ভুল থাকলে ভুলটা দেখিয়ে আবার লেখায় (৩ বার পর্যন্ত)।"""
import json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]
import studio as S  # noqa: E402

OBJECTS = ('ceiling fan, refrigerator, air conditioner, electric meter, rice cooker, water pump with roof tank, mobile phone tower, CNG auto rickshaw engine, '
           'rickshaw brake, gas cylinder, solar panel, power bank, microwave oven, washing machine, IPS battery, tube light, voltage stabilizer, '
           'electric iron, water filter, thermos flask, bicycle gears, ship float, lift, train brakes, tea kettle whistle, gas stove knob, matchstick, mosquito coil')

KIT = '''Available (global K, THREE r160 as THREE; no other libraries, no files, no network):
K.street() adds the Dhaka street (road, striped curb at z=-1.9, footpath, shops, trees, poles). Keep your object near x 0..2.5, z -1..1.
K.boy() -> group of the host boy (yellow hoodie, ~3.8 units tall). Call boy.pose(t, {wave, point, talk, shock, jump, look}) every frame (values 0..1, look -1..1).
K.mesh(geometry, hexColor, {pos:[x,y,z], rot:[x,y,z], scale:n or [x,y,z], line:true (black outline), mat:{...MeshToonMaterial options}, shadow:false}) -> toon mesh (add it with K.scene.add or parent.add).
K.steam(n, seed) -> particle group; call g.draw(t, power0to1, spread, height) every frame.
K.arrow(hexColor, length) -> arrow group pointing +y.  K.flame() -> ring of blue flames; call f.draw(t, on0to1).
K.cam(t, keys) with keys = [[time, [camX,camY,camZ], [lookX,lookY,lookZ]], ...] eases the camera. Portrait 9:16 frame: an object ~3 units wide needs the camera ~9-11 units away.
K.caption(t, EPISODE.lines) draws the karaoke caption. K.render() draws the frame (call it last).
Easing: K.ease, K.out, K.back, K.bounce (0..1 -> 0..1), K.clamp, K.lerp, K.rand(seed).
HTML overlays you may use: #title (shown automatically), #warn (set style.opacity 0/1 for a danger warning), #temp with inner #tempv (a big orange number badge; set its text and opacity).
Each line i has E.lines[i].at (start second) and .dur (seconds), filled in from the real voice before buildEpisode() runs.'''

PROMPT = '''You are a 3D motion designer and Bangla science writer. Write ONE new episode file for "Claude Reel", a vertical 3D Facebook Reel / YouTube Short for the channel Shakynto.
It copies the shape of a Bangla reel that got over ten thousand reactions: "ট্রান্সফরমার ঠান্ডা করতে পানি না দিয়ে তেল ব্যবহার করা হয় কেন? 🤯⚡", where a toon 3D object is built part by part in front of you on a Dhaka street while a cartoon boy host explains.
Pick one everyday object and a surprising "কেন?" question about it. Ideas: {objects}. Do not repeat these titles: {old}.
Story shape in 22 to 26 lines (the video must be longer than one minute): hook question; teaser "আর জানো কি, ..."; build the object part by part (one part per line, each part flies or drops in with bounce); turn it on and show inside (make the body see-through with opacity if needed, particles, arrows); the silly "what if" test and the dramatic result; the real reason simply; pay off the teaser; last line asks for comments and says "ফলো করো শাকিন্তো!".
Bangla must be natural and spoken, each line one short sentence (max ~14 words), numbers in words. Facts must be correct. Set warn: true on a dangerous idea line. Give each line "key" (1-2 words copied from say) and "pops" (1 when a part lands on that line, else 0).

{kit}

Here is a complete working episode. Follow the same structure exactly (window.EPISODE, then window.buildEpisode that defines window.renderAt(t)), but make a NEW object, NEW models, NEW animation and NEW camera keys:
```js
{example}
```
Rules for the code: build every model from THREE geometries (Box, Cylinder, Sphere, Torus, Cone, Lathe, Capsule, Icosahedron) with K.mesh; nothing may be undefined; renderAt(t) must work for any t from 0 to the end, must set every moving thing from t only (no Date, no random per frame), and must call K.caption(t, E.lines) and then K.render() last.
Return only the JavaScript file in one ```js block.'''

FIX = '''This episode file failed when drawn in the browser with the error below. Return the whole corrected file in one ```js block, nothing else.
Error: {err}
```js
{code}
```'''


def ask_code(p):
    r = S.gemini(f'models/{S.settings()["text_model"]}:generateContent', {'contents': [{'parts': [{'text': p}]}],
                 'generationConfig': {'temperature': .8, 'thinkingConfig': {'thinkingLevel': 'high'}}})
    t = ''.join(x.get('text', '') for x in r['candidates'][0]['content']['parts'])
    m = re.search(r'```(?:js|javascript)?\s*\n(.*?)```', t, re.S)
    return (m.group(1) if m else t).strip()


def check(code):
    """Draw a few frames with made-up timing; returns an error message or ''."""
    f = HERE / 'episode.js'; f.write_text(code, 'utf8')
    js = f"global.window={{}};eval(require('fs').readFileSync({json.dumps(str(f))},'utf8'));console.log(JSON.stringify(window.EPISODE))"
    r = subprocess.run(['node', '-e', js], capture_output=True, text=True)
    if r.returncode: return 'EPISODE data did not load: ' + r.stderr[-400:]
    e = json.loads(r.stdout)
    for k in ('id', 'title', 'teaser', 'hashtags', 'lines'):
        if not e.get(k): return f'EPISODE.{k} is missing'
    if not 20 <= len(e['lines']) <= 28: return 'EPISODE.lines must have 22 to 26 lines'
    t, lines = .35, []
    for L in e['lines']: d = max(1.6, len(L['say']) * .075); lines.append([round(t, 2), round(d, 2)]); t += d + .32
    tm = HERE / 'check-timing.json'; tm.write_text(json.dumps({'lines': lines, 'total': t + 1}))
    r = subprocess.run(['node', str(HERE / 'render.js'), str(tm), str(HERE / 'check'), 'check'], capture_output=True, text=True, timeout=600)
    out = (r.stdout + r.stderr)
    return out[out.index('PAGE ERROR'):][:500] if 'PAGE ERROR' in out else ('' if r.returncode == 0 else out[-500:])


LOOK = '''These are 5 frames (start to end) of a vertical 3D reel for Bangla viewers, drawn from the episode code below.
Judge them like a strict viewer of viral Facebook reels: is the main object clearly visible, big and centred in most frames, built from recognisable parts,
is the camera looking at it (not at empty street or sky), is nothing cut off or floating in the wrong place, does it look clean and appealing?
Return JSON only: {{"score": 1 to 10, "problems": "short list of what to fix in the code, or empty"}}.
```js
{code}
```'''
FIXLOOK = '''Improve this episode file so the video looks better. A viewer found these problems in the rendered frames: {problems}
Keep the same story and lines. Return the whole corrected file in one ```js block, nothing else.
```js
{code}
```'''


def look(code):
    """Show Gemini the test frames and get a quality score; returns (score, problems)."""
    import base64
    parts = [{'text': LOOK.format(code=code)}]
    for f in sorted(HERE.glob('check-*.jpg'), key=lambda f: int(f.stem.split('-')[1])):
        parts.append({'inline_data': {'mime_type': 'image/jpeg', 'data': base64.b64encode(f.read_bytes()).decode()}})
    r = S.gemini(f'models/{S.settings()["text_model"]}:generateContent', {'contents': [{'parts': parts}],
                 'generationConfig': {'responseMimeType': 'application/json', 'temperature': .2}})
    t = ''.join(x.get('text', '') for x in r['candidates'][0]['content']['parts'])
    j = json.loads(t[t.index('{'):t.rindex('}') + 1])
    return int(j.get('score', 0)), str(j.get('problems', ''))


def main():
    ex = (HERE / 'episodes' / 'pressure-cooker-whistle.js').read_text('utf8')
    code = ask_code(PROMPT.format(objects=OBJECTS, old=S.titles(), kit=KIT, example=ex))
    for k in range(3):
        err = check(code)
        if not err: break
        print(f'Episode code problem ({k + 1}/3):', err[:200]); code = ask_code(FIX.format(err=err, code=code))
    else:
        sys.exit('Gemini could not write a working episode three times.')
    for k in range(2):                        # quality: look at the frames, improve the code if they look weak
        try: score, problems = look(code)
        except Exception as ex: print('Could not judge the frames:', str(ex)[:120]); break
        print(f'Frame check score {score}/10: {problems[:200]}')
        if score >= 7: break
        better = ask_code(FIXLOOK.format(problems=problems, code=code))
        if check(better): break               # the improved code broke: keep the working one
        code = better
    else:
        score, problems = look(code)
        if score < 6: sys.exit(f'The episode still looks weak ({score}/10), not posting it: {problems[:200]}')
    check(code)
    e = json.loads(subprocess.run(['node', '-e', f"global.window={{}};eval(require('fs').readFileSync({json.dumps(str(HERE / 'episode.js'))},'utf8'));console.log(JSON.stringify(window.EPISODE))"],
                                  capture_output=True, text=True, check=True).stdout)
    if not S.safe({'title': e['title'], 'description': e.get('teaser', ''), 'character': 'boy host', 'scenes': e['lines']}): sys.exit('Safety check said no.')
    eid = re.sub(r'[^a-z0-9-]', '', e['id'].lower())[:50] or 'episode'
    (HERE / 'episodes' / f'{eid}.js').write_text(code, 'utf8')
    print('New episode:', e['title'], '->', f'episodes/{eid}.js')
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as g: g.write(f'episode={eid}\n')


if __name__ == '__main__':
    main()
