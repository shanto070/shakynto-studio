"""নতুন "ভাবো তো যদি" পর্ব লেখায়: Gemini বাংলা স্ক্রিপ্ট (episode.json) আর zach-d-films ইঞ্জিনের নতুন 3D শট (shots.js) লেখে।
লেখার পর কয়েকটা স্থির ফ্রেম এঁকে দেখা হয়: কোডে ভুল থাকলে ভুলটা দেখিয়ে আবার লেখায়, দেখতে দুর্বল হলে উন্নত করায়, খুব দুর্বল হলে বাদ।"""
import base64, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]
import studio as S  # noqa: E402

ENGINE = HERE / 'engine'
IDEAS = ('what if you jumped at the last second in a falling lift; what if you wrapped a rope around the Earth and lifted it one foot; '
         'could a cricket helmet stop a cricket ball at 150 km/h; what if a rickshaw had no brakes downhill; could an umbrella slow a fall; '
         'what if you stood under a coconut tree in a storm; why a bullet train does not fly off the track; could a steel plate stop a thunderbolt; '
         'what if you sneezed with open eyes; why ships made of iron float; could a fan cut your finger; what if a football was made of steel; '
         'could a kite lift a child; what if lightning hit a car; why a glass breaks in boiling water; what if you fell into a well of honey')

SPEC = '''You write ONE new episode for the Bangla Facebook Page "ভাবো তো যদি" (Bhabo To Jodi): a {secs} second vertical 3D cartoon "what if / could X stop Y" short
in the style of Zack D. Films, made with the three.js engine below. Pick a NEW idea (examples: {ideas}). Do not repeat: {old}.
Script format (Bangla, spoken, natural, like a friend): a "যদি..." hook, "অনেকে ভাবে..." misconception, a "কিন্তু" twist, examples that build, the mechanism, a payoff that answers the hook,
and the last line ends with "আরও জানতে ফলো করো ভাবো তো যদি।". {nlines} lines, each one or two short sentences (about 2.3 Bangla words a second in total). Facts must be correct; nothing that teaches real harm.

Engine (read carefully, use only what exists):
- src/human.js: makeHuman(outfit) with outfits 'vest','chainmail','plate','knight','archer' -> {{root, setPose({{joint:[x,y,z]}}), setMouth(0..1)}}; joints pelvis spine chest neck head lSh lEl lWr rSh rEl rWr lHip lKn lAn rHip rKn rAn (+ drop). lerpPose(a,b,t). standArmor(kind).
- src/props.js: pistol, gunArm, bullet(scale) (with flatten morph), sword, shield, mace, arrow, bow, stand, glowSprite(color,size), sparks(count,opts) (has .update), streak, rippleOverlay(targetMesh), and the helpers box, shadow. You MAY add new small props at the top of shots.js as functions returning a THREE.Group built from three.js geometries and MeshStandardMaterial (no textures, no files).
- src/anim.js: kf(t, keys), lerp, smooth, easeOut, easeIn, easeInOut, range(t,a,b), clamp, V(x,y,z), cam(fov), place(camera,pos,look), shake(t,amp,seed), ikArm.
- src/materials.js: materials().
- A shot is function shotN({{ makeStage }}) returning {{ scene, camera, update(t) }}; update(t) gets time inside the shot, must depend only on t, may return {{dof, bloom, exposure}}.
- Export DURATION (story seconds), CAPTIONS = [] (captions come from the Bangla voice, leave it empty), FADES (one dip to black around the "কিন্তু" cut, or []), SHOTS = [{{start, end, build}}].
- 9:16 frame is narrow (~19 degrees wide at fov 34): keep the subject centred, keep faces and key props out of the lower caption band, ride behind fast projectiles.
- Style: bright blue studio sky, soft daylight, slow motion on impacts, short camera shake, sparks, bloom on hot things, red ripple for force, a cut every 2 to 4 seconds.

Here is the engine's complete working example (shots.js). Copy its structure and helpers, reuse its people/props/effects where they fit, and write new shots for your idea:
```js
{example}
```

Return exactly two fenced blocks, nothing else:
1) ```json {{"id": "english-slug", "title": "Bangla question title under 70 characters with two emoji", "teaser": "one Bangla line that makes people watch",
"hashtags": ["#ভাবোতোযদি", "#BanglaFacts", "#WhatIf", "#3DAnimation", "#BanglaReels", "one Bangla topic hashtag"],
"lines": [{{"say": "Bangla line", "key": "1-2 important words copied from say", "start": story second where its shots begin, "end": story second where they end}}]}} ```
   The lines must cover 0 to DURATION in order without gaps, and each line's start/end must match the SHOTS that show it.
2) ```js the complete new shots.js ```'''

FIX = '''The episode below failed when drawn: {err}
Return the corrected versions in the same two fenced blocks (```json then ```js), nothing else.
```json
{ep}
```
```js
{code}
```'''

LOOK = '''These are stills from a vertical 3D cartoon short for Bangla viewers (style of Zack D. Films). Judge strictly like a viral-reels viewer:
is the subject clearly visible, well framed and centred, do people and props look right (not floating, not inside each other, not cut off), is the camera pointed at the action,
does each frame match its line? Lines: {lines}
Return JSON only: {{"score": 1 to 10, "problems": "short, concrete list of code fixes, or empty"}}.'''

IMPROVE = '''Improve this episode so it looks better. A strict viewer found: {problems}
Keep the same idea and lines. Return the two fenced blocks (```json then ```js), nothing else.
```json
{ep}
```
```js
{code}
```'''

# ---------- @shakynto Instagram (Muse daily reel system) ----------
NICHE = 'funny, relatable and surprising everyday Bangladeshi life told with a 3D cartoon character (family, school, exams, jobs, food, bus, rickshaw, load-shedding, Eid, friends), plus one surprising fact or twist'
RESEARCH = """You are the research step of a daily Instagram reel system for @shakynto (Bangladesh, Bangla). Niche: {niche}.
Search the web for what people in this niche watched, asked, searched or shared in the last 30 days (Instagram/Facebook reels, YouTube Shorts titles, news, Reddit, Google).
List up to 30 viral reel ideas with: link, topic, the hook of the first 3 seconds, why it went viral. If a number is not available write "not in the data", never invent numbers.
Then: the 5 best as reference for PATTERN ONLY (hook pattern, structure, pacing, CTA), never to copy lines.
End with 7 new topic ideas for @shakynto in Bangla, each with a hook under 10 words. Do not repeat: {old}."""
IG_SPEC = """You write ONE new Instagram Reel for @shakynto: a {secs} second vertical 3D cartoon, made with the three.js engine below. Niche: {niche}.
Research (patterns only; NEVER copy anyone's lines or video):
{research}

Pick the strongest NEW topic from the research (not any of: {old}). Script in natural spoken Bangla, like friends talk, short lines:
- 0-1.5s HOOK: a result or a conflict, max 7-9 words, no greeting, no name first.
- 1.5-3s the stakes or the real catch (a real question, no fake suspense).
- 3-6s proof / demo on screen, then a new fact or visual change every 3-4 seconds.
- a TWIST (the surprising part people save), then the result.
- last line: CTA with ONE job: "কমেন্টে লেখো <one word>, আর ফলো করো শাকিন্তো।"
Score your hook /5 (conflict or result? number/free/deadline? personal? visual action? curiosity gap?) and rewrite it if under 4.
{nlines} lines, each one or two short sentences (about 2.3 Bangla words a second in total). Facts must be correct; nothing harmful, no politics, religion or insults, no real people.

Engine (use only what exists). Import everything from './bkit.js' exactly like the example below does:
- person({{shirt, pants, skin, hair}}) -> a cartoon person (root, setPose, setMouth); pose(h, t, a, b, k, {{talk, look}}) blends named poses: stand shrug point armsUp crouch jump run1 run2 fall sit scared; runCycle(h, t).
- props: bus(color) car(color) tree(h,seed) building(w,h,d,color,seed) water(size,color) ship(color) earth(r) earthCut(r) box/cyl/ball/group(...) mat(color,{{rough,metal,emissive,ei,opacity}}) glow(color,opacity)
- effects: forceArrow(color,len,w) + aim(obj, from, dir), lightning(a,b,seed,width), splash(), sparks(n,opts), glowSprite(color,size)
- stage: makeStage() then skyLook(scene, 'day'|'dusk'|'night'|'storm'|'sea'), floor(scene,color,size), road(scene,len), noGround(scene)
- camera: cam(fov), place(c,pos,look), orbit(c,center,radius,angle,height,t), push(c,t,T,from,to,look,lookTo), dofAt(c,point), shake(t,amp)
- You MAY add small props at the top of shots.js built from three.js geometries (no textures, no files).
- A shot is function sN({{ makeStage }}) returning {{ scene, camera, update(t) }}; update(t) must depend only on t (time inside the shot).
- Export DURATION, CAPTIONS = [], FADES = [] (or one short dip), SHOTS = [{{start, end, build}}]. A new shot every 2-4 seconds.
- 9:16 frame is narrow (fov 40 is about 23 degrees wide): keep the subject centred and the camera far enough (people ~1.8 m tall: 4-7 m away for full body; a bus 9 m long: 14+ m). Keep faces and key props out of the top 250px and the bottom 385px.

The engine's working example (Claude wrote it; copy its structure and camera distances):
```js
{example}
```

Return exactly two fenced blocks, nothing else:
1) ```json {{"id": "english-slug", "kind": "ig", "title": "Bangla hook title under 60 characters with one emoji", "teaser": "one Bangla line for the caption",
"cta": "the CTA line", "cover_ms": millisecond of the most eye-catching moment in the first 3 seconds,
"hashtags": [exactly 5 hashtags, mix of Bangla and English, niche-specific],
"lines": [{{"say": "Bangla line", "key": "1-2 important words copied from say", "start": story second where its shots begin, "end": story second where they end}}]}} ```
   The lines must cover 0 to DURATION in order without gaps, and match the SHOTS.
2) ```js the complete new shots.js ```"""


def research():
    """Web research with Google Search (Gemini grounding). Returns the notes and the source links."""
    body = {'contents': [{'parts': [{'text': RESEARCH.format(niche=NICHE, old=S.titles())}]}], 'tools': [{'google_search': {}}],
            'generationConfig': {'temperature': .6}}
    try:
        r = S.gemini(f'models/{S.settings()["text_model"]}:generateContent', body)
        c = r['candidates'][0]; t = ''.join(x.get('text', '') for x in c['content']['parts'])
        links = [g.get('web', {}).get('uri', '') for g in c.get('groundingMetadata', {}).get('groundingChunks', [])][:30]
        return t[:9000], links
    except Exception as e:
        print('Research failed, writing without it:', str(e)[:200]); return 'not in the data', []


def gem(parts, json_out=False, think='high'):
    cfg = {'temperature': .7, 'thinkingConfig': {'thinkingLevel': think}}
    if json_out: cfg['responseMimeType'] = 'application/json'
    r = S.gemini(f'models/{S.settings()["text_model"]}:generateContent', {'contents': [{'parts': parts}], 'generationConfig': cfg})
    return ''.join(x.get('text', '') for x in r['candidates'][0]['content']['parts'])


def split(t):
    j = re.search(r'```json\s*\n(.*?)```', t, re.S); c = re.search(r'```(?:js|javascript)\s*\n(.*?)```', t, re.S)
    if not (j and c): raise ValueError('answer did not have both blocks')
    return json.loads(j.group(1)), c.group(1).strip()


def check(ep, code):
    """Draw stills in the middle of every line; returns (error or '', still files)."""
    for k in ('id', 'title', 'lines'):
        if not ep.get(k): return f'episode.json has no {k}', []
    (ENGINE / 'src' / 'shots.js').write_text(code, 'utf8')
    (ENGINE / 'bn.json').unlink(missing_ok=True)
    times = ','.join(f"{(L['start'] + L['end']) / 2:.2f}" for L in ep['lines'])
    out = HERE / 'check'; subprocess.run(['rm', '-rf', str(out)])
    r = subprocess.run(['node', 'render.mjs', 'stills', times, str(out)], cwd=ENGINE, env=dict(os.environ, GL='swiftshader'), capture_output=True, text=True, timeout=900)
    log = r.stdout + r.stderr
    m = re.search(r'\[pageerror\].*|SyntaxError.*|Error:.*', log)
    if m or r.returncode: return (m.group(0) if m else log[-400:])[:500], []
    files = sorted(out.glob('*.png'), key=lambda f: float(f.stem[2:]))
    return ('' if len(files) == len(ep['lines']) else 'stills missing'), files


def score(ep, files):
    parts = [{'text': LOOK.format(lines=' | '.join(L['say'] for L in ep['lines']))}]
    for f in files: parts.append({'inline_data': {'mime_type': 'image/png', 'data': base64.b64encode(f.read_bytes()).decode()}})
    t = gem(parts, json_out=True, think='low'); j = json.loads(t[t.index('{'):t.rindex('}') + 1])
    return int(j.get('score', 0)), str(j.get('problems', ''))


def main():
    ex = (HERE / 'episodes' / 'armour-vs-bullet' / 'shots.js').read_text('utf8')
    secs = int(os.environ.get('SECONDS_LONG') or 32)
    area = {'night1': 'the human body or animals', 'night2': 'history, armour or weapons of the past', 'night3': 'space, the Earth or weather',
            'noon1': 'everyday Bangladeshi things (rickshaw, pressure cooker, fan, tubewell)', 'noon2': 'machines, vehicles or engineering'}.get(os.environ.get('SLOT', ''))
    if area: secs_note = f' Other episodes are being written at the same time, so this one MUST be about {area}.'
    else: secs_note = ''
    if os.environ.get('PROFILE') == 'ig':
        notes, links = research(); print('Research sources:', len(links))
        (HERE / 'check').mkdir(exist_ok=True); (HERE / 'check' / 'research.md').write_text(notes + '\n\n' + '\n'.join(links), 'utf8')
        ex2 = (HERE / 'episodes' / 'jump-from-bus' / 'shots.js').read_text('utf8')
        first = IG_SPEC.format(niche=NICHE, research=notes, old=S.titles(), example=ex2, secs=f'{secs - 4} to {secs + 4}', nlines=f'{max(5, secs // 6)} to {max(7, secs // 5)}')
    else:
        first = secs_note + SPEC.format(ideas=IDEAS, old=S.titles(), example=ex, secs=f'{secs - 5} to {secs + 5}', nlines=f'{max(5, secs // 6)} to {max(7, secs // 5)}')
    ep, code = split(gem([{'text': first}]))
    if False: ep, code = split(gem([{'text': secs_note + SPEC.format(ideas=IDEAS, old=S.titles(), example=ex, secs=f'{secs - 5} to {secs + 5}', nlines=f'{max(5, secs // 6)} to {max(7, secs // 5)}')}]))
    for k in range(3):
        err, files = check(ep, code)
        if not err: break
        print(f'Problem ({k + 1}/3):', err[:200])
        ep, code = split(gem([{'text': FIX.format(err=err, ep=json.dumps(ep, ensure_ascii=False), code=code)}]))
    else: sys.exit('Could not get a working episode three times.')
    for k in range(2):
        sc, problems = score(ep, files); print(f'Look score {sc}/10: {problems[:200]}')
        if sc >= 7: break
        try:
            ep2, code2 = split(gem([{'text': IMPROVE.format(problems=problems, ep=json.dumps(ep, ensure_ascii=False), code=code)}]))
            err, files2 = check(ep2, code2)
            if not err: ep, code, files = ep2, code2, files2
            else: files = check(ep, code)[1]              # the better-looking try failed: draw the kept one again
        except Exception as ex: print('Improve failed:', str(ex)[:120]); files = check(ep, code)[1]
    else:
        sc, problems = score(ep, files)
        if sc < 6: sys.exit(f'Still weak ({sc}/10), not using it: {problems[:200]}')
    if not S.safe({'title': ep['title'], 'description': ep.get('teaser', ''), 'character': 'cartoon people', 'scenes': ep['lines']}): sys.exit('Safety check said no.')
    if os.environ.get('PROFILE') == 'ig': ep['kind'] = 'ig'
    eid = re.sub(r'[^a-z0-9-]', '', ep['id'].lower())[:50] or 'episode'
    d = HERE / 'episodes' / eid; d.mkdir(parents=True, exist_ok=True)
    (d / 'shots.js').write_text(code, 'utf8'); (d / 'episode.json').write_text(json.dumps(ep, ensure_ascii=False, indent=1), 'utf8')
    print('New episode:', ep['title'])
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as g: g.write(f'episode={eid}\n')


if __name__ == '__main__':
    main()
