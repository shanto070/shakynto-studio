"""Shakynto Cartoon: a moving 2D cartoon story video, all in one go and free.
Gemini writes the Bangla story and a staging plan, the voice and captions come from studio.py,
and the people and places below are drawn by code, frame by frame: they walk, blink, talk and show feelings.
Run once in the cloud: python cartoon.py  (TOPIC and MINUTES come from the run form)."""
import datetime, json, math, os, random, sys
from pathlib import Path
import numpy as np, skia
import studio as S

# ---------- small helpers ----------
def C(h, a=255):
    h = h.lstrip('#'); return skia.ColorSetARGB(a, int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
def mix(a, b, u):
    a, b = a.lstrip('#'), b.lstrip('#')
    return '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - u) + int(b[i:i + 2], 16) * u):02x}' for i in (0, 2, 4))
def P(color, stroke=0, a=255):
    p = skia.Paint(AntiAlias=True, Color=C(color, a) if isinstance(color, str) else color)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def grad(x0, y0, x1, y1, cols):
    p = skia.Paint(AntiAlias=True); p.setShader(skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], [C(c) for c in cols])); return p
def path(pts, close=True):
    q = skia.Path(); q.moveTo(*pts[0])
    for x in pts[1:]: q.lineTo(*x)
    if close: q.close()
    return q
def rrect(cv, x, y, w, h, r, paint): cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), paint)
def ink(cv, q, fill, line='#2b2230', lw=1.6):
    cv.drawPath(q, P(fill)); cv.drawPath(q, P(line, lw))
INK = '#2b2230'
def noise(i, k=0): return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1

# ---------- places ----------
SKY = dict(day=('#8fd3ff', '#dff4ff'), evening=('#ff9a6b', '#ffd9a0'), night=('#141a3a', '#2c3a6b'))
def sky(cv, W, H, tod, t, top=0, bottom=None):
    bottom = bottom or H; a, b = SKY.get(tod, SKY['day']); cv.drawRect(skia.Rect(0, top, W, bottom), grad(0, top, 0, bottom, [a, b]))
    if tod == 'night':
        for i in range(60):
            x, y = noise(i) * W, top + noise(i, 1) * (bottom - top) * .8; tw = .5 + .5 * math.sin(t * 2 + i)
            cv.drawCircle(x, y, 1.2 + 1.6 * noise(i, 2), P('#ffffff', 0, int(120 + 120 * tw)))
        cv.drawCircle(W * .82, top + (bottom - top) * .22, H * .045, P('#fff6cf')); cv.drawCircle(W * .82 + H * .018, top + (bottom - top) * .2, H * .04, P(a))
    else:
        sun = '#fff3b0' if tod == 'day' else '#ffe08a'; cv.drawCircle(W * .8, top + (bottom - top) * (.25 if tod == 'day' else .62), H * .05, P(sun, 0, 230))
    for i in range(4):                         # clouds drift
        x = ((noise(i, 3) * W * 1.4 + t * (8 + 6 * noise(i, 4))) % (W * 1.4)) - W * .2; y = top + (bottom - top) * (.12 + .3 * noise(i, 5)); s = H * (.03 + .02 * noise(i, 6))
        col = '#ffffff' if tod == 'day' else '#ffe2c4' if tod == 'evening' else '#3a4778'
        for dx, dy, r in ((0, 0, 1.4), (1.3, .3, 1), (-1.3, .3, 1), (.6, -.6, 1.1)): cv.drawCircle(x + dx * s, y + dy * s, r * s, P(col, 0, 220))
def light(cv, W, H, tod):
    if tod == 'night': cv.drawRect(skia.Rect(0, 0, W, H), P('#0b1030', 0, 95))
    elif tod == 'evening': cv.drawRect(skia.Rect(0, 0, W, H), P('#ff7a3d', 0, 28))

def window(cv, x, y, w, h, tod, t, W, H):
    rrect(cv, x - 8, y - 8, w + 16, h + 16, 6, P('#e9e1d3')); cv.save(); cv.clipRect(skia.Rect(x, y, x + w, y + h)); sky(cv, W, H, tod, t, y, y + h)
    for i in range(5): cv.drawRect(skia.Rect(x + i * w / 5, y + h * (.55 + .2 * noise(i, 9)), x + (i + .8) * w / 5, y + h), P('#6b7aa6' if tod != 'night' else '#1d2448'))
    cv.restore(); cv.drawRect(skia.Rect(x + w / 2 - 3, y, x + w / 2 + 3, y + h), P('#e9e1d3')); cv.drawRect(skia.Rect(x, y + h / 2 - 3, x + w, y + h / 2 + 3), P('#e9e1d3'))
    cv.drawRect(skia.Rect(x - 18, y - 14, x + 26, y + h + 30), P('#e86a5c', 0, 235)); cv.drawRect(skia.Rect(x + w - 26, y - 14, x + w + 18, y + h + 30), P('#e86a5c', 0, 235))

def place_room(cv, W, H, g, tod, t):
    cv.drawRect(skia.Rect(0, 0, W, g), grad(0, 0, 0, g, ['#f6d7a7', '#efc690'])); cv.drawRect(skia.Rect(0, g, W, H), grad(0, g, 0, H, ['#b77b4f', '#8c5a39']))
    for i in range(0, int(W), 90): cv.drawLine(i, g, i - 60, H, P('#7a4c2f', 2, 120))
    window(cv, W * .58, H * .14, W * .2, H * .3, tod, t, W, H)
    rrect(cv, W * .08, g - H * .22, W * .26, H * .14, 10, P('#5d7fb8')); rrect(cv, W * .08, g - H * .26, W * .07, H * .07, 12, P('#ffffff'))   # bed
    rrect(cv, W * .06, g - H * .1, W * .3, H * .1, 6, P('#7a4c2f'))
    rrect(cv, W * .82, g - H * .2, W * .14, H * .03, 4, P('#7a4c2f')); cv.drawRect(skia.Rect(W * .835, g - H * .17, W * .845, g), P('#5e3a24')); cv.drawRect(skia.Rect(W * .935, g - H * .17, W * .945, g), P('#5e3a24'))
    cv.drawRect(skia.Rect(W * .9, g - H * .29, W * .905, g - H * .2), P('#444444')); cv.drawPath(path([(W * .875, g - H * .29), (W * .93, g - H * .29), (W * .915, g - H * .34), (W * .89, g - H * .34)]), P('#ffcf5a'))
    rrect(cv, W * .4, H * .12, W * .09, H * .14, 4, P('#8fb996')); rrect(cv, W * .41, H * .135, W * .07, H * .11, 3, P('#f4efe2'))   # poster
    cx = W * .5; cv.drawLine(cx, 0, cx, H * .05, P('#555555', 4)); a = t * 7                                            # fan turns
    for k in range(3):
        ang = a + k * 2.094; cv.drawLine(cx, H * .05, cx + math.cos(ang) * W * .09, H * .05 + math.sin(ang) * H * .012, P('#6b6b6b', 10))
    cv.drawCircle(cx, H * .05, 10, P('#444444'))
def place_home(cv, W, H, g, tod, t):
    cv.drawRect(skia.Rect(0, 0, W, g), grad(0, 0, 0, g, ['#cfe3d2', '#b9d3bf'])); cv.drawRect(skia.Rect(0, g, W, H), P('#d9c3a3'))
    for i in range(0, int(W), 120):
        for j in range(int(g), int(H), 60): cv.drawRect(skia.Rect(i + (j // 60 % 2) * 60, j, i + (j // 60 % 2) * 60 + 118, j + 58), P('#cdb492', 0, 120))
    window(cv, W * .1, H * .14, W * .17, H * .3, tod, t, W, H)
    rrect(cv, W * .55, g - H * .16, W * .34, H * .12, 16, P('#c2584b')); rrect(cv, W * .53, g - H * .2, W * .05, H * .16, 14, P('#a94a3f')); rrect(cv, W * .86, g - H * .2, W * .05, H * .16, 14, P('#a94a3f'))
    rrect(cv, W * .57, g - H * .25, W * .3, H * .1, 16, P('#b24f43'))
    cx, cy, r = W * .72, H * .2, H * .06; cv.drawCircle(cx, cy, r, P('#ffffff')); cv.drawCircle(cx, cy, r, P(INK, 4))      # wall clock
    for ang, L in ((t * .5, .75), (t * 6, .9)): cv.drawLine(cx, cy, cx + math.sin(ang) * r * L, cy - math.cos(ang) * r * L, P(INK, 4))
    rrect(cv, W * .35, g - H * .06, W * .12, H * .06, 6, P('#7a4c2f'))
def place_street(cv, W, H, g, tod, t):
    sky(cv, W, H, tod, t, 0, g)
    for i in range(9):
        x = i * W / 8 - W * .05; w = W * (.1 + .05 * noise(i, 1)); h = H * (.3 + .35 * noise(i, 2)); col = ['#e8a87c', '#c38d9e', '#85cdca', '#e27d60', '#a3b8c8', '#f2c57c'][i % 6]
        cv.drawRect(skia.Rect(x, g - h, x + w, g), P(col if tod != 'night' else mix(col, '#1a1f3d', .6)))
        for yy in range(int(g - h + 20), int(g - 40), 46):
            for xx in range(int(x + 14), int(x + w - 20), 40):
                lit = tod == 'night' and noise(xx, yy) > .35; rrect(cv, xx, yy, 22, 28, 3, P('#ffe27a' if lit else '#5a6b8c', 0, 230))
    cv.drawRect(skia.Rect(0, g, W, H), P('#5b5f6b')); cv.drawRect(skia.Rect(0, g, W, g + H * .03), P('#a8a29a'))
    for i in range(0, int(W) + 200, 200): cv.drawRect(skia.Rect(i - (t * 60) % 200, g + H * .1, i - (t * 60) % 200 + 100, g + H * .11), P('#e9e9e9', 0, 160))
    for x in (W * .2, W * .78):
        cv.drawRect(skia.Rect(x, g - H * .42, x + 8, g), P('#3c3f48')); cv.drawLine(x + 4, g - H * .42, x + 40, g - H * .44, P('#3c3f48', 6))
        cv.drawCircle(x + 42, g - H * .43, 12, P('#fff2a8' if tod == 'night' else '#d9d9d9'))
        if tod == 'night': cv.drawCircle(x + 42, g - H * .43, 60, P('#fff2a8', 0, 40))
    x = (t * W * .06) % (W * 1.6) - W * .3; y = g + H * .02                       # a rickshaw rolls by far away
    for wx in (x, x + W * .06): cv.drawCircle(wx, y, H * .025, P(INK, 5))
    cv.drawRect(skia.Rect(x - W * .005, y - H * .07, x + W * .03, y - H * .02), P('#2e86de')); cv.drawPath(path([(x - W * .01, y - H * .07), (x + W * .035, y - H * .07), (x + W * .02, y - H * .1), (x, y - H * .1)]), P('#e74c3c'))
def place_village(cv, W, H, g, tod, t):
    sky(cv, W, H, tod, t, 0, g)
    for i in range(7):
        x = i * W / 6; cv.drawCircle(x, g, W * .1, P('#5c9e5a' if tod != 'night' else '#22402e'))
    cv.drawRect(skia.Rect(0, g, W, H), grad(0, g, 0, H, ['#8cc84b', '#5f9e3a'] if tod != 'night' else ['#2c4a2a', '#1d321c']))
    for r in range(6):
        y = g + (H - g) * (r + .5) / 6
        for i in range(0, int(W), 26): cv.drawLine(i + r * 9, y, i + r * 9 + 4 + 3 * math.sin(t * 2 + i * .1), y - 12, P('#4f8a2e', 3, 200))
    hx = W * .7; cv.drawRect(skia.Rect(hx, g - H * .2, hx + W * .16, g), P('#c98f5a')); cv.drawPath(path([(hx - W * .02, g - H * .2), (hx + W * .18, g - H * .2), (hx + W * .14, g - H * .3), (hx + W * .02, g - H * .3)]), P('#8f9aa6'))
    rrect(cv, hx + W * .06, g - H * .12, W * .04, H * .12, 3, P('#6b4226'))
    for tx in (W * .12, W * .9):                                                   # palms sway
        sw = math.sin(t * 1.3 + tx) * 6; cv.drawPath(path([(tx, g), (tx + 14, g), (tx + 10 + sw, g - H * .45), (tx + 4 + sw, g - H * .45)]), P('#7a5230'))
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * .45 + math.sin(t * 1.5 + k) * .05; L = W * .08
            cv.drawLine(tx + 7 + sw, g - H * .45, tx + 7 + sw + math.cos(a) * L, g - H * .45 + math.sin(a) * L * .6 + L * .25, P('#3f8f3a', 14))
    cv.drawOval(skia.Rect(W * .3, g + H * .04, W * .55, g + H * .1), P('#5fb3d9', 0, 220))
def place_office(cv, W, H, g, tod, t):
    cv.drawRect(skia.Rect(0, 0, W, g), P('#e8edf3')); cv.drawRect(skia.Rect(0, g, W, H), P('#9aa5b5'))
    for i in range(3): window(cv, W * (.08 + i * .3), H * .1, W * .2, H * .32, tod, t, W, H) if False else None
    rrect(cv, W * .05, H * .08, W * .9, H * .34, 6, P('#d5dde8')); cv.save(); cv.clipRect(skia.Rect(W * .06, H * .09, W * .94, H * .41)); sky(cv, W, H, tod, t, H * .09, H * .41)
    for i in range(12): cv.drawRect(skia.Rect(W * (.06 + i * .075), H * (.2 + .15 * noise(i, 7)), W * (.12 + i * .075), H * .41), P('#7f8fb0' if tod != 'night' else '#28305a'))
    cv.restore()
    for i in range(1, 6): cv.drawRect(skia.Rect(W * (.05 + i * .15), H * .08, W * (.05 + i * .15) + 6, H * .42), P('#d5dde8'))
    for x in (W * .12, W * .7):
        rrect(cv, x, g - H * .1, W * .22, H * .025, 4, P('#c7a27c')); cv.drawRect(skia.Rect(x + 10, g - H * .075, x + 22, g), P('#8c6a4a')); cv.drawRect(skia.Rect(x + W * .22 - 22, g - H * .075, x + W * .22 - 10, g), P('#8c6a4a'))
        rrect(cv, x + W * .06, g - H * .2, W * .1, H * .09, 6, P('#2f3640')); rrect(cv, x + W * .065, g - H * .192, W * .09, H * .072, 4, P('#74b9ff' if (t * 2 + x) % 6 > 1 else '#a29bfe'))
    cv.drawCircle(W * .93, g - H * .14, H * .05, P('#3f8f3a')); rrect(cv, W * .91, g - H * .1, W * .04, H * .1, 4, P('#c0703a'))
def place_cafe(cv, W, H, g, tod, t):
    cv.drawRect(skia.Rect(0, 0, W, g), grad(0, 0, 0, g, ['#ffeaa7', '#fdd9a0'])); cv.drawRect(skia.Rect(0, g, W, H), P('#a0816c'))
    for i in range(0, int(W), 70): cv.drawRect(skia.Rect(i, g, i + 68, H), P('#967662', 0, 90 if (i // 70) % 2 else 0))
    rrect(cv, W * .06, H * .1, W * .18, H * .3, 6, P('#636e72')); window(cv, W * .07, H * .12, W * .16, H * .26, tod, t, W, H)
    for k, x in enumerate((W * .32, W * .52, W * .72)):
        rrect(cv, x, H * .12, W * .12, H * .14, 4, P(['#fd79a8', '#74b9ff', '#55efc4'][k])); rrect(cv, x + W * .01, H * .135, W * .1, H * .11, 3, P('#ffffff', 0, 120))
    rrect(cv, 0, g - H * .26, W, H * .03, 4, P('#6c5ce7', 0, 60))
    for k in range(4):
        x = W * (.3 + k * .18); rrect(cv, x, g - H * .2, W * .1, H * .08, 4, P('#2f3640')); rrect(cv, x + W * .006, g - H * .192, W * .088, H * .064, 3, P('#81ecec' if (t + k) % 5 > .5 else '#a29bfe'))
        cv.drawRect(skia.Rect(x + W * .045, g - H * .12, x + W * .055, g - H * .1), P('#2f3640'))
    rrect(cv, W * .26, g - H * .1, W * .74, H * .025, 4, P('#b88a5a')); cv.drawRect(skia.Rect(W * .28, g - H * .075, W * .29, g), P('#7a5230')); cv.drawRect(skia.Rect(W * .97, g - H * .075, W * .98, g), P('#7a5230'))
    cx = W * .9; cv.drawLine(cx, 0, cx, H * .05, P('#555555', 4))
    for k in range(3): ang = t * 7 + k * 2.094; cv.drawLine(cx, H * .05, cx + math.cos(ang) * W * .06, H * .05 + math.sin(ang) * H * .01, P('#6b6b6b', 8))
def place_station(cv, W, H, g, tod, t):
    sky(cv, W, H, tod, t, 0, g * .8); cv.drawRect(skia.Rect(0, H * .1, W, H * .16), P('#7d4e3a'))
    for x in range(int(W * .08), int(W), int(W * .28)): cv.drawRect(skia.Rect(x, H * .16, x + 18, g), P('#8e5b43'))
    cv.drawRect(skia.Rect(0, g * .8, W, g), P('#6c7a89')); tx = ((t * W * .5) % (W * 4)) - W * 1.6                  # a train passes now and then
    if -W * 1.5 < tx < W:
        rrect(cv, tx, g * .8 - H * .02, W * 1.4, H * .17, 14, P('#2e7d5b'))
        for i in range(10): rrect(cv, tx + 40 + i * W * .13, g * .8 + H * .015, W * .08, H * .06, 6, P('#ffe9a8' if tod == 'night' else '#bfe3ff'))
    cv.drawRect(skia.Rect(0, g, W, H), P('#b9b2a5')); cv.drawRect(skia.Rect(0, g, W, g + 10), P('#f1c40f'))
    rrect(cv, W * .62, g - H * .08, W * .2, H * .025, 5, P('#7a4c2f')); cv.drawRect(skia.Rect(W * .63, g - H * .06, W * .64, g), P('#5e3a24')); cv.drawRect(skia.Rect(W * .8, g - H * .06, W * .81, g), P('#5e3a24'))
    cx, cy, r = W * .5, H * .22, H * .055; cv.drawLine(cx, H * .16, cx, cy - r, P('#333333', 5)); cv.drawCircle(cx, cy, r, P('#fffdf3')); cv.drawCircle(cx, cy, r, P(INK, 5))
    for ang, L in ((t * .2, .6), (t * 3, .85)): cv.drawLine(cx, cy, cx + math.sin(ang) * r * L, cy - math.cos(ang) * r * L, P(INK, 4))
    if tod != 'day': cv.drawCircle(W * .3, H * .2, 70, P('#fff2a8', 0, 40))
def place_school(cv, W, H, g, tod, t):
    cv.drawRect(skia.Rect(0, 0, W, g), P('#f3e6c8')); cv.drawRect(skia.Rect(0, g, W, H), P('#c49a6c'))
    rrect(cv, W * .2, H * .1, W * .45, H * .3, 8, P('#7a5230')); rrect(cv, W * .215, H * .12, W * .42, H * .26, 4, P('#2f5d4a'))
    for i in range(4): cv.drawLine(W * .25, H * (.17 + i * .05), W * (.32 + .2 * noise(i, 3)), H * (.17 + i * .05), P('#e8f0e8', 4, 180))
    window(cv, W * .75, H * .14, W * .16, H * .26, tod, t, W, H)
    for x in (W * .05, W * .4, W * .75): rrect(cv, x, g - H * .08, W * .18, H * .02, 4, P('#a87a4f')); cv.drawRect(skia.Rect(x + 12, g - H * .06, x + 22, g), P('#7a5230'))
def place_stage(cv, W, H, g, tod, t):
    cv.drawRect(skia.Rect(0, 0, W, H), P('#2a1633')); cv.drawRect(skia.Rect(0, g, W, H), P('#6b3b2a'))
    for side in (0, 1):
        x0 = 0 if side == 0 else W * .82
        for i in range(6): cv.drawRect(skia.Rect(x0 + i * W * .03, 0, x0 + i * W * .03 + W * .03, g), P('#a0182e' if i % 2 else '#c0243c'))
    cv.drawRect(skia.Rect(0, 0, W, H * .07), P('#c0243c'))
    sp = skia.Paint(AntiAlias=True); sp.setShader(skia.GradientShader.MakeRadial(skia.Point(W * .5, g), W * .3, [C('#fff6c8', 120), C('#fff6c8', 0)])); cv.drawRect(skia.Rect(0, 0, W, H), sp)
    rrect(cv, W * .62, g - H * .2, W * .08, H * .2, 6, P('#7a4c2f'))
    for r in range(3):
        for i in range(14): cv.drawCircle(W * (i + .5) / 14 + (r % 2) * 30, H - H * .02 - r * H * .045 + math.sin(t * 2 + i + r) * 1.5, H * .035, P('#130a18'))
def place_market(cv, W, H, g, tod, t):
    sky(cv, W, H, tod, t, 0, g)
    for i in range(4):
        x = W * (.02 + i * .25); cols = ['#e74c3c', '#f39c12', '#27ae60', '#2980b9'][i]
        cv.drawRect(skia.Rect(x, g - H * .35, x + W * .22, g), P('#c8a27a'))
        for k in range(6): cv.drawPath(path([(x + k * W * .22 / 6, g - H * .38), (x + (k + 1) * W * .22 / 6, g - H * .38), (x + (k + 1) * W * .22 / 6, g - H * .32), (x + k * W * .22 / 6, g - H * .32)]), P(cols if k % 2 else '#ffffff'))
        for k in range(9): cv.drawCircle(x + W * .03 + (k % 5) * W * .035, g - H * .08 - (k // 5) * H * .03, H * .018, P(['#e67e22', '#c0392b', '#f1c40f', '#27ae60'][(k + i) % 4]))
        rrect(cv, x, g - H * .06, W * .22, H * .06, 4, P('#8c5a39'))
    cv.drawRect(skia.Rect(0, g, W, H), P('#b5a58c'))
def place_rooftop(cv, W, H, g, tod, t):
    sky(cv, W, H, tod, t, 0, g)
    for i in range(14):
        x = i * W / 13 - 20; h = H * (.1 + .25 * noise(i, 4)); cv.drawRect(skia.Rect(x, g - h, x + W / 14, g), P('#3b4a6b' if tod != 'night' else '#141a33'))
        if tod == 'night':
            for k in range(4): cv.drawRect(skia.Rect(x + 10 + (k % 2) * 30, g - h + 20 + (k // 2) * 40, x + 24 + (k % 2) * 30, g - h + 36 + (k // 2) * 40), P('#ffd56b', 0, 200 if noise(i, k) > .3 else 40))
    cv.drawRect(skia.Rect(0, g - H * .05, W, g), P('#8d8d8d')); cv.drawRect(skia.Rect(0, g, W, H), P('#6d6d6d'))
    cv.drawLine(0, g - H * .12, W * .3, g - H * .12, P('#555555', 3)); cv.drawLine(W * .7, g - H * .12, W, g - H * .12, P('#555555', 3))
    for k in range(5): rrect(cv, W * .74 + k * 40, g - H * .12, 30, H * .06, 4, P(['#e84393', '#0984e3', '#fdcb6e', '#00b894', '#ffffff'][k]))
PLACES = dict(room=place_room, home=place_home, street=place_street, village=place_village, office=place_office, cafe=lambda cv, W, H, g, tod, t: place_cafe(cv, W, H, g, tod, t), station=place_station, school=place_school, stage=place_stage, market=place_market, rooftop=place_rooftop)

# painted places: one picture per place and time, made once per story; the drawn places above are the fallback
PLACE_ART = dict(
    room='a small bedroom in a Dhaka flat: a single bed with a blue sheet, a study table with books and a lamp, a window with curtains, a ceiling fan, painted walls, a tiled floor',
    home='a modest Bangladeshi living room: a wooden sofa with cushions, a wall clock, a glass showcase cabinet, a window with curtains, a tiled floor',
    street='a lively Dhaka street: colourful old buildings, shop fronts with blank signboards, tangled electric wires, parked rickshaws far away, a footpath and the road in front',
    village='a Bangladeshi village: a mud path, green paddy fields, a tin-roof house, banana and coconut trees, a small pond',
    office='a modern office in Dhaka: desks with computers, office chairs, big glass windows with the city outside, potted plants',
    cafe='a small cyber cafe in Dhaka: a row of old computers on wooden desks, plastic chairs, plain posters on the wall, a ceiling fan',
    station='a Bangladeshi railway station platform: a yellow edge line, pillars and a curved roof, a bench, rail tracks, a train far away',
    school='a Bangladeshi school classroom: wooden benches, a green chalkboard, windows, a ceiling fan',
    stage='a school auditorium stage: red curtains, a wooden podium, warm spotlights, rows of empty seats at the side',
    market='a Bangladeshi bazaar: fruit and vegetable stalls under tarpaulin roofs, baskets, hanging bananas',
    rooftop='a Dhaka rooftop: a water tank, potted plants, a clothes line, the city skyline behind')
LIGHT_ART = dict(day='bright soft daylight', evening='warm golden evening light, orange sky', night='night, warm lamps and blue moonlight')
def bg_key(sc):
    """Which painted background a scene uses: its own setting (what the words talk about), else its place."""
    return (str(sc.get('setting') or sc.get('place')).strip(), sc.get('time', 'day'))
def painted(plan, d, tall):
    """Paint every setting the story uses; returns {(setting or place, time): skia image}. One that fails falls back to the place picture, then to the drawn place."""
    out = {}; w, h = (896, 1088) if tall else (1344, 768); (d / 'bg').mkdir(exist_ok=True)
    keys = list(dict.fromkeys(bg_key(x) for x in plan['scenes']))
    if len(keys) > 6:                                   # keep the painting count small: later scenes reuse the nearest earlier setting of the same place
        keep, last = keys[:6], None
        for x in plan['scenes']:
            if bg_key(x) in keep: last = bg_key(x)
            elif last: x['setting'], x['time'] = last
        keys = list(dict.fromkeys(bg_key(x) for x in plan['scenes']))
    for key, tod in keys:
        art = PLACE_ART.get(key) or (key if len(key) > 20 else None)
        if not art: continue
        f = d / 'bg' / f'{abs(hash(key)) % 10**8}-{tod}.png'
        try:
            S.say(f'পটভূমি আঁকা হচ্ছে: {key[:60]}, {tod}')
            S.picture(f'Empty background plate for a 2D animated film, no people, no text. Only the animals and objects named here: {art}. {LIGHT_ART.get(tod, "")}. '
                      f'Eye-level wide shot, straight on; the floor or ground fills the bottom {"third" if tall else "fifth"} of the picture, open empty space in the middle.', w, h, f)
            im = S.load(f); im = S.cv2.GaussianBlur(im, (0, 0), 1.1); im = (im.astype(np.float32) * .94 + 6).clip(0, 255).astype(np.uint8)
            out[(key, tod)] = skia.Image.fromarray(np.dstack([im[:, :, ::-1], np.full(im.shape[:2], 255, np.uint8)]).copy(), colorType=skia.kRGBA_8888_ColorType)
        except Exception as e: print('Background not painted:', key[:60], tod, e)
    return out

# ---------- people ----------
SKIN = dict(light='#f6cfa9', medium='#e0a979', tan='#c98b5e', dark='#9c6644')
HAIR = dict(black='#1d1a22', brown='#5a3a26', grey='#b8b8bd', white='#e8e8ea')
def hexc(x, d):
    x = str(x or '').strip(); return ('#' + x.lstrip('#')) if len(x.lstrip('#')) == 6 and all(c in '0123456789abcdefABCDEF' for c in x.lstrip('#')) else d
def look(p):
    """Fill in a person from the plan: gender, age, skin, hair, outfit, colours."""
    g = 'f' if str(p.get('gender', 'm')).lower().startswith('f') else 'm'; age = p.get('age', 'young')
    if age not in ('child', 'young', 'adult', 'old'): age = 'young'
    hair = p.get('hair') if p.get('hair') in ('short', 'side', 'spiky', 'curly', 'long', 'ponytail', 'bun', 'hijab', 'bald') else ('long' if g == 'f' else 'short')
    return dict(g=g, age=age, skin=SKIN.get(p.get('skin'), SKIN['medium']), hairc=HAIR.get(p.get('hair_color'), HAIR['grey' if age == 'old' else 'black']), hair=hair,
                outfit=p.get('outfit') if p.get('outfit') in ('shirt', 'tshirt', 'suit', 'school', 'panjabi', 'lungi', 'kameez', 'saree', 'dress') else ('kameez' if g == 'f' else 'shirt'),
                top=hexc(p.get('top_color'), '#e17055' if g == 'f' else '#0984e3'), bottom=hexc(p.get('bottom_color'), '#2d3436'),
                glasses=bool(p.get('glasses')), beard=bool(p.get('beard')) or (g == 'm' and age == 'old'), mustache=bool(p.get('mustache')), name=p.get('name', ''))

def limb(cv, x, y, a1, l1, a2, l2, col, w, out=INK):
    """Two-part arm or leg from (x, y); angles in radians from straight down, positive = forward."""
    kx, ky = x + math.sin(a1) * l1, y + math.cos(a1) * l1; ex, ey = kx + math.sin(a1 + a2) * l2, ky + math.cos(a1 + a2) * l2
    q = path([(x, y), (kx, ky), (ex, ey)], False); cv.drawPath(q, P(out, w + 2.4)); cv.drawPath(q, P(col, w)); return (kx, ky), (ex, ey)

POSE = dict(   # upper and lower arm angles (degrees) for the front and back arm
    idle=((10, 12), (-8, 10)), talk=((25, 55), (-8, 10)), walk=((0, 15), (0, 15)), run=((0, 70), (0, 70)), wave=((118, 52), (-6, 10)),
    point=((88, 4), (-8, 10)), phone=((22, 118), (14, 112)), think=((30, 150), (12, 75)), sad=((3, 4), (-3, 4)), cry=((38, 150), (30, 152)),
    shocked=((100, 70), (95, 70)), happy=((115, 40), (128, 30)), angry=((-35, 120), (-35, 120)), give=((70, 10), (-6, 10)), sit=((28, 60), (18, 60)),
    hold=((30, 85), (24, 85)), sleep=((5, 5), (-5, 5)))
FACE = dict(neutral=(0, 'line'), happy=(0, 'smile'), sad=(-1, 'frown'), angry=(1, 'frown'), surprised=(-.6, 'o'), scared=(-1, 'o'), thinking=(.3, 'side'),
            crying=(-1, 'frown'), love=(0, 'smile'), proud=(.2, 'smile'), nervous=(-.7, 'wave'), confused=(.4, 'side'), sleepy=(0, 'line'))

def shade(c, k): return mix(c, '#1b1020', k)
def soft(cv, x, y, w, h, a=60):
    p = P('#000000', 0, a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, h * .5)); cv.drawOval(skia.Rect(x - w, y - h, x + w, y + h), p)
def fillpath(cv, q, col, lw=1.0, line=None):
    cv.drawPath(q, P(col)); cv.drawPath(q, P(line or shade(col, .62), lw))
def shadeclip(cv, q, x0, x1, y0, y1, cols):
    cv.save(); cv.clipPath(q, skia.ClipOp.kIntersect, True); cv.drawRect(skia.Rect(x0, y0, x1, y1), grad(x0, 0, x1, 0, cols)); cv.restore()
def arm2(cv, x, y, a1, l1, a2, l2, skin, sleeve, slen, w=5.4):
    """An arm with a sleeve over the first slen of it; returns the hand position."""
    kx, ky = x + math.sin(a1) * l1, y + math.cos(a1) * l1; ex, ey = kx + math.sin(a1 + a2) * l2, ky + math.cos(a1 + a2) * l2
    q = path([(x, y), (kx, ky), (ex, ey)], False); cv.drawPath(q, P(shade(skin, .55), w + 1.6)); cv.drawPath(q, P(skin, w))
    sx, sy = (x + math.sin(a1) * min(slen, l1), y + math.cos(a1) * min(slen, l1)) if slen <= l1 else (kx + math.sin(a1 + a2) * (slen - l1), ky + math.cos(a1 + a2) * (slen - l1))
    q2 = path([(x, y), (sx, sy)] if slen <= l1 else [(x, y), (kx, ky), (sx, sy)], False); cv.drawPath(q2, P(shade(sleeve, .5), w + 2.6)); cv.drawPath(q2, P(sleeve, w + 1.2))
    cv.drawPath(path([(x - .6, y + .6), (sx - .6, sy + .6)], False), P(shade(sleeve, .18), 1.6, 160))
    cv.save(); cv.translate(ex, ey); cv.rotate(-math.degrees(a1 + a2)); cv.drawOval(skia.Rect(-2.5, -1, 2.5, 5), P(skin)); cv.drawOval(skia.Rect(-2.5, -1, 2.5, 5), P(shade(skin, .55), .8)); cv.drawLine(1.8, .5, 3.2, 2.6, P(shade(skin, .5), 1.4)); cv.restore()
    return ex, ey

def person(cv, who, x, gy, h, facing, pose, emo, t, talk=0., walk=None, prop=None, seed=0, desk=False):
    """Draw one person, a little realistic: about five heads tall, soft shading, real eyes. Feet on (x, gy), h pixels tall."""
    L = who; kid = L['age'] == 'child'; old = L['age'] == 'old'; fem = L['g'] == 'f'
    cv.save(); cv.translate(x, gy); s = h / 100; cv.scale(facing * s, s)
    breathe = math.sin(t * 2.2 + seed) * .5; bob = abs(math.sin(walk)) * -1.8 if walk is not None else 0
    jump = -abs(math.sin(t * 6)) * 6 if pose == 'happy' and walk is None else 0; shake = math.sin(t * 40) * .6 if emo in ('angry', 'scared') else 0
    soft(cv, 0, 0, 15, 2.6, 70)
    leg, torso, hr = (36, 25, 12.2) if kid else (46, 31, 10.4)
    seat = leg * .55
    if prop == 'rickshaw': rickshaw(cv, -58, 0, t)
    if pose == 'sit':
        if desk:
            rrect(cv, 14, -seat - 14, 40, 3.5, 1.2, P('#a87a4f')); cv.drawRect(skia.Rect(48, -seat - 11, 51, 0), P('#7a5230'))
            rrect(cv, 22, -seat - 34, 26, 18, 2, P('#2f3640')); rrect(cv, 24, -seat - 32, 22, 14, 1, P('#74b9ff' if (t * 1.5) % 4 > .4 else '#81ecec')); cv.drawRect(skia.Rect(33, -seat - 16, 36, -seat - 14), P('#2f3640'))
            [cv.drawLine(26, -seat - 29 + k * 3, 26 + 8 + 10 * noise(k, int(t * 2)), -seat - 29 + k * 3, P('#ffffff', .8, 200)) for k in range(4)]
        rrect(cv, -13, -seat, 24, 3.5, 1.2, P('#8c5a39')); cv.drawRect(skia.Rect(-12, -seat, -9.5, 0), P('#5e3a24')); cv.drawRect(skia.Rect(7.5, -seat, 10, 0), P('#5e3a24')); rrect(cv, -14, -seat - 26, 3.5, 27, 1.2, P('#8c5a39'))
        cv.translate(0, leg - seat)
    cv.translate(shake, bob + jump + (breathe * .3 if walk is None else 0))
    hip = -leg; sho = hip - torso; hy = sho - 3.2 - hr * 1.02
    slump = 2.5 if emo in ('sad', 'crying') or pose == 'sad' else 0
    if old: sho += 1.5; hy += 2
    skin = L['skin']; top = L['top']; o = L['outfit']
    pants = '#f4f1e8' if o == 'kameez' else L['bottom']
    long = o in ('kameez', 'panjabi', 'dress'); shoe = '#3a2f2f' if not kid else ('#e84393' if fem else '#2d6cdf')
    sw = 9.6 if fem else 11.2; ww = 7.2 if fem else 8.6; hw = 9.4 if fem else 8.8
    # legs
    def foot(e):
        q = skia.Path(); q.moveTo(e[0] - 3, e[1] - 2.2); q.cubicTo(e[0] + 4, e[1] - 3.4, e[0] + 8, e[1] - 1.5, e[0] + 7.5, e[1] + .6); q.lineTo(e[0] - 3, e[1] + .6); q.close(); fillpath(cv, q, shoe, .8)
        cv.drawLine(e[0] - 3, e[1] + .4, e[0] + 7.5, e[1] + .4, P('#d9d2c5', .8))
    legcol = skin if o == 'lungi' else pants
    if pose == 'sit':
        for dx in (-2, 2): k, e = limb(cv, dx, hip, math.radians(90), leg * .5, math.radians(-90), seat, legcol, 6.6, out=shade(legcol, .55)); foot(e)
    elif o != 'saree':
        for side, dx in ((1, 3), (-1, -3)):
            if walk is not None: a = math.sin(walk + (0 if side > 0 else math.pi)) * (.55 if pose == 'run' else .36); b = max(0, -math.sin(walk + (0 if side > 0 else math.pi))) * .9
            else: a, b = (.05 * side, 0)
            k, e = limb(cv, dx, hip, a, leg * .52, -b, leg * .48, legcol if side > 0 else shade(legcol, .12), 6.6, out=shade(legcol, .55)); foot(e)
    else:
        for dx in (-3, 3): foot((dx, 0))
    # back arm
    pa = POSE.get(pose, POSE['idle']); wig = math.sin(t * 3 + seed) * 6
    if walk is not None: fa, ba = ((math.degrees(-math.sin(walk)) * (1.4 if pose == 'run' else .9), pa[0][1]), (math.degrees(math.sin(walk)) * (1.4 if pose == 'run' else .9), pa[1][1]))
    else: fa, ba = pa
    slen = 7 if o in ('tshirt',) or (o == 'school' and not fem) else 12 if o in ('saree',) else 27
    def arm(a, sx, front):
        u, f = a; f2 = f + (wig if pose in ('talk', 'wave') and front else 0)
        return arm2(cv, sx, sho + 2.4, math.radians(u), 14.5, math.radians(f2), 13.5, skin if front else shade(skin, .1), top if front else shade(top, .12), slen)
    arm(ba, -5, False)
    # body
    q = skia.Path(); q.moveTo(-sw, sho + 1.5); q.cubicTo(-sw + 1, sho - 1, sw - 1, sho - 1, sw, sho + 1.5)
    if o == 'saree':
        q.cubicTo(sw + 1, sho + 10, ww + .5, hip - 8, hw + 2, hip + 2); q.lineTo(hw + 4, -1.5); q.lineTo(-hw - 4, -1.5); q.lineTo(-hw - 2, hip + 2); q.cubicTo(-ww - .5, hip - 8, -sw - 1, sho + 10, -sw, sho + 1.5)
    elif long:
        q.cubicTo(sw + 1, sho + 10, ww + .5, hip - 8, hw + 1, hip + 2); q.lineTo(hw + 3.5, hip + leg * .55); q.lineTo(-hw - 3.5, hip + leg * .55); q.lineTo(-hw - 1, hip + 2); q.cubicTo(-ww - .5, hip - 8, -sw - 1, sho + 10, -sw, sho + 1.5)
    else:
        q.cubicTo(sw + 1, sho + 10, ww + .5, hip - 8, hw, hip + 3); q.lineTo(-hw, hip + 3); q.cubicTo(-ww - .5, hip - 8, -sw - 1, sho + 10, -sw, sho + 1.5)
    q.close()
    if o == 'lungi':
        lq = path([(-hw - .5, hip), (hw + .5, hip), (hw + 2.5, hip + leg * .88), (-hw - 2.5, hip + leg * .88)]); fillpath(cv, lq, L['bottom'])
        cv.save(); cv.clipPath(lq, skia.ClipOp.kIntersect, True)
        for i in range(-12, 13, 4): cv.drawLine(i, hip, i, hip + leg, P('#ffffff', .9, 110))
        for j in range(0, 44, 5): cv.drawLine(-14, hip + j, 14, hip + j, P(shade(L['bottom'], .3), .9, 140))
        cv.restore()
    fillpath(cv, q, top); shadeclip(cv, q, -sw - 2, sw + 2, sho - 2, 0, [shade(top, .28), top, top, mix(top, '#ffffff', .18)])
    if o in ('shirt', 'school'):
        cv.drawPath(path([(-3.8, sho - .2), (0, sho + 4.6), (3.8, sho - .2)], False), P(shade(top, .5), 1)); cv.drawPath(path([(-4.5, sho - .5), (-1, sho + 4), (-5.5, sho + 3.4)]), P(mix(top, '#ffffff', .25)))
        cv.drawPath(path([(4.5, sho - .5), (1, sho + 4), (5.5, sho + 3.4)]), P(mix(top, '#ffffff', .25))); [cv.drawCircle(.4, sho + 8 + k * 6.5, .7, P(shade(top, .4))) for k in range(4)]
        if o == 'school' and not fem: cv.drawPath(path([(-1.3, sho + 4), (1.3, sho + 4), (1.8, hip - 8), (0, hip - 5.5), (-1.8, hip - 8)]), P('#2d3436'))
    elif o == 'tshirt': cv.drawPath(path([(-4, sho - .2), (0, sho + 3), (4, sho - .2)], False), P(shade(top, .45), 1.2))
    elif o == 'suit':
        cv.drawPath(path([(-3, sho), (3, sho), (0, sho + 12)]), P('#ffffff')); cv.drawPath(path([(-1.3, sho + 1.5), (1.3, sho + 1.5), (1.9, hip - 6), (0, hip - 3.5), (-1.9, hip - 6)]), P('#c0392b'))
        cv.drawPath(path([(-3.5, sho), (-1, sho + 13), (-6, sho + 6)]), P(shade(top, .25))); cv.drawPath(path([(3.5, sho), (1, sho + 13), (6, sho + 6)]), P(shade(top, .25)))
    elif o == 'panjabi': cv.drawLine(.5, sho + 1, .5, sho + 13, P(shade(top, .35), 1)); [cv.drawCircle(.5, sho + 3 + k * 4, .6, P('#d4af37')) for k in range(3)]
    elif o == 'kameez': cv.drawPath(path([(-sw + 1, sho + 2), (sw - 2, hip - 2), (sw, hip + 4)], False), P(mix(top, '#ffffff', .4), 4.5, 200))
    elif o == 'saree':
        cv.drawRect(skia.Rect(-hw - 4, -6, hw + 4, -2), P(mix(top, '#fdcb6e', .55))); cv.drawPath(path([(-sw + .5, sho + 1), (sw - 1, hip - 4), (hw + 3, -6)], False), P(mix(top, '#ffffff', .3), 6, 220))
        cv.drawPath(path([(-sw + .5, sho + 1), (sw - 1, hip - 4)], False), P(mix(top, '#fdcb6e', .6), 1.4))
    cv.drawRect(skia.Rect(-2.4, sho - 4.5, 2.4, sho + 1), P(skin)); cv.drawRect(skia.Rect(-2.4, sho - 1.8, 2.4, sho + .6), P(shade(skin, .22)))
    # head
    cv.save(); cv.translate(0, hy + slump); cv.rotate(-7 if slump else (-3 if old else 0))
    hc = L['hairc']; hs = L['hair']; hl = mix(hc, '#ffffff', .35)
    if hs in ('long', 'ponytail'):
        q = skia.Path(); q.moveTo(-hr - 1.2, -1); q.cubicTo(-hr - 3, hr * 1.2, -hr, hr * 1.9, -hr * .2, hr * 1.95); q.lineTo(hr * .5, hr * .6); q.lineTo(hr * .2, -hr * .8); q.close(); fillpath(cv, q, shade(hc, .1), .8)
    if hs == 'hijab':
        q = skia.Path(); q.addCircle(0, -.5, hr + 2.6); cv.drawPath(q, P(top)); q2 = path([(-hr - 2.6, 0), (hr + 2.6, 0), (hr + 5, hr + 9), (-hr - 5, hr + 9)]); fillpath(cv, q2, top, .9)
    head = skia.Path(); head.moveTo(-hr, -1); head.cubicTo(-hr, -hr * 1.35, hr, -hr * 1.35, hr, -1); head.cubicTo(hr, hr * .55, hr * .45, hr * 1.08, 1.5, hr * 1.1); head.cubicTo(-hr * .5, hr * 1.08, -hr, hr * .55, -hr, -1); head.close()
    cv.drawOval(skia.Rect(-hr * .92, -2.6, -hr * .58, 3.4), P(skin)); cv.drawOval(skia.Rect(-hr * .92, -2.6, -hr * .58, 3.4), P(shade(skin, .5), .7))
    fillpath(cv, head, skin, .9); shadeclip(cv, head, -hr, hr, -hr * 1.4, hr * 1.2, [shade(skin, .2), skin, skin, mix(skin, '#ffffff', .12)])
    cv.save(); cv.clipPath(head, skia.ClipOp.kIntersect, True); cv.drawRect(skia.Rect(-hr, hr * .45, hr, hr * 1.2), P(shade(skin, .08), 0, 120)); cv.restore()
    def hairpath(pts):
        q = path(pts); fillpath(cv, q, hc, .8, shade(hc, .5)); return q
    if hs in ('short', 'side'):
        q = hairpath([(-hr - .8, 2), (-hr * .95, -hr * .9), (-hr * .3, -hr * 1.3), (hr * .5, -hr * 1.22), (hr + .6, -hr * .45), (hr * .9, -hr * .62), (hr * .2, -hr * .72), (-hr * .3, -hr * .5) if hs == 'short' else (-hr * .1, -hr * .9), (-hr * .62, -hr * .12)])
        cv.drawPath(path([(-hr * .4, -hr * 1.05), (hr * .3, -hr * 1.08)], False), P(hl, 1.1, 170))
    elif hs == 'spiky':
        pts = [(-hr - .6, 2)] + [(-hr + i * hr / 3.6, -hr * 1.1 - (4.5 if i % 2 else 0)) for i in range(8)] + [(hr + .6, -hr * .4), (hr * .3, -hr * .7), (-hr * .5, -hr * .4)]; hairpath(pts)
    elif hs == 'curly':
        for i in range(10): cv.drawCircle(-hr + i * hr / 4.5, -hr * .95 - 1.6 * math.sin(i * 1.7), 3.6, P(hc)); cv.drawCircle(-hr + i * hr / 4.5 - .6, -hr * .95 - 1.6 * math.sin(i * 1.7) - .8, 1.2, P(hl, 0, 150))
        cv.drawCircle(-hr * .9, -hr * .3, 3.4, P(hc))
    elif hs in ('long', 'ponytail', 'bun'):
        hairpath([(-hr - 1, 4), (-hr * .95, -hr * .95), (0, -hr * 1.35), (hr * .9, -hr * .95), (hr + 1, 1), (hr * .55, -hr * .55), (hr * .1, -hr * .75), (-hr * .15, -hr * .45), (-hr * .75, -hr * .05)])
        cv.drawPath(path([(-hr * .5, -hr * 1.08), (hr * .35, -hr * 1.1)], False), P(hl, 1, 170))
        if hs == 'bun': cv.drawCircle(-hr * .55, -hr * 1.25, 4.6, P(hc)); cv.drawCircle(-hr * .55, -hr * 1.25, 4.6, P(shade(hc, .5), .8))
        if hs == 'ponytail': fillpath(cv, path([(-hr * .9, -hr * .5), (-hr - 8, 5 + math.sin(t * 3) * 1.5), (-hr - 4, 12), (-hr + 1.5, 0)]), hc, .8)
    elif hs == 'bald': [cv.drawCircle(-hr * .82 + dx, -2 + dy, 2.8, P(hc)) for dx, dy in ((0, 0), (1.4, -3), (1, 2.6))]
    elif hs == 'hijab': fillpath(cv, path([(-hr - 2.6, 4), (-hr * .95, -hr * 1.25), (hr * .95, -hr * 1.3), (hr + 2.8, 3), (hr * .85, -hr * .62), (-hr * .7, -hr * .62)]), top, .9)
    # face, turned a little towards where the person looks
    fx = 2.6; br, mouth = FACE.get(emo, FACE['neutral'])
    blink = (t + seed * 1.7) % 3.6 < .12 or pose == 'sleep' or emo == 'sleepy'
    for ex, near in ((fx - 3.9, 0), (fx + 3.6, 1)):
        ey = -.4; ew = 2.3 if near else 2.0
        if blink: cv.drawPath(path([(ex - ew, ey), (ex, ey + .7), (ex + ew, ey)], False), P('#2b1d16', 1))
        elif emo in ('happy', 'love', 'proud') and pose == 'happy': cv.drawPath(path([(ex - ew, ey + .6), (ex, ey - 1.2), (ex + ew, ey + .6)], False), P('#2b1d16', 1.1))
        else:
            big = 1.3 if emo in ('surprised', 'scared') else 1; eh = 1.75 * big
            cv.drawOval(skia.Rect(ex - ew, ey - eh, ex + ew, ey + eh), P('#ffffff'))
            lx = .6 if emo != 'thinking' else 1; ly = .5 if emo in ('sad', 'crying') else -.7 if emo == 'thinking' else 0
            cv.save(); cv.clipRect(skia.Rect(ex - ew, ey - eh, ex + ew, ey + eh)); cv.drawCircle(ex + lx, ey + ly, 1.35, P('#5b3a1e')); cv.drawCircle(ex + lx, ey + ly, .75, P('#140c08')); cv.restore()
            cv.drawCircle(ex + lx + .45, ey + ly - .5, .38, P('#ffffff'))
            cv.drawPath(path([(ex - ew - .2, ey - .2), (ex - ew * .3, ey - eh - .2), (ex + ew * .6, ey - eh - .1), (ex + ew + .3, ey - .4)], False), P('#2b1d16', 1.05))
            if fem: cv.drawLine(ex + ew + .1, ey - .7, ex + ew + 1.3, ey - 1.6, P('#2b1d16', .7))
        tilt = br * (1 if near else -1) * .5; up = 1.4 if emo in ('surprised', 'scared') else 0
        cv.drawPath(path([(ex - 2.2, -3.6 + tilt - up), (ex, -4.3 - up), (ex + 2.2, -3.6 - tilt - up)], False), P(hc if hs not in ('bald',) else '#8a7a70', 1.3 if not fem else .9))
    if L['glasses']:
        for ex in (fx - 3.9, fx + 3.6): cv.drawRoundRect(skia.Rect(ex - 2.8, -2.6, ex + 2.8, 2), 1.2, 1.2, P('#3d3d3d', .75))
        cv.drawLine(fx - 1.1, -.6, fx + 1, -.6, P('#3d3d3d', .7))
    cv.drawPath(path([(fx + .4, .6), (fx + 1.7, 3.6), (fx + .2, 4.1)], False), P(shade(skin, .4), .8)); cv.drawCircle(fx + .4, 4.2, .9, P(shade(skin, .15), 0, 120))
    my = 6.6; mx = fx + .2; bc = L['hairc'] if not old else '#e6e6ea'
    if L['beard']:
        q = skia.Path(); q.moveTo(-hr * .78, 2); q.cubicTo(-hr * .7, hr * .9, fx + 3, hr * 1.25, hr * .95, 2); q.lineTo(hr * .8, 4.5); q.cubicTo(fx + 3, my + 2, mx - 3, my + 2, -hr * .55, 4.5); q.close(); fillpath(cv, q, bc, .7)
    if L['mustache'] or L['beard']:
        q = skia.Path(); q.moveTo(mx - 3.8, my - .7); q.cubicTo(mx - 2.4, my - 2.8, mx + 2.4, my - 2.8, mx + 3.8, my - .7); q.cubicTo(mx + 1.6, my - 1.4, mx - 1.6, my - 1.4, mx - 3.8, my - .7); cv.drawPath(q, P(bc))
    lip = mix(skin, '#b03a48', .35 if fem else .2)
    if talk > .08:
        oh = .6 + talk * 3.2; cv.drawOval(skia.Rect(mx - 2.3, my - .5, mx + 2.3, my + oh), P('#6b1f2a')); cv.drawRect(skia.Rect(mx - 1.6, my - .5, mx + 1.6, my + .3), P('#ffffff', 0, 220)); cv.drawOval(skia.Rect(mx - 2.3, my - .5, mx + 2.3, my + oh), P(lip, .8))
    elif mouth == 'smile':
        q = skia.Path(); q.moveTo(mx - 2.9, my - .6); q.cubicTo(mx - 1.4, my + 2.2, mx + 1.4, my + 2.2, mx + 2.9, my - .6); q.cubicTo(mx + 1, my + .1, mx - 1, my + .1, mx - 2.9, my - .6); cv.drawPath(q, P('#7a2a35')); cv.drawPath(q, P(lip, .7))
    elif mouth == 'frown': cv.drawPath(path([(mx - 2.5, my + 1.1), (mx, my - .4), (mx + 2.5, my + 1.1)], False), P(shade(lip, .3), 1))
    elif mouth == 'o': cv.drawOval(skia.Rect(mx - 1.5, my - 1.2, mx + 1.5, my + 2), P('#6b1f2a'))
    elif mouth == 'wave': cv.drawPath(path([(mx - 2.6, my), (mx - 1.3, my - .7), (mx, my), (mx + 1.3, my - .7), (mx + 2.6, my)], False), P(shade(lip, .3), .9))
    elif mouth == 'side': cv.drawLine(mx - .8, my + .5, mx + 2.6, my - .3, P(shade(lip, .3), 1))
    else: cv.drawLine(mx - 2, my, mx + 2, my, P(shade(lip, .3), 1)); cv.drawLine(mx - 1.2, my + 1, mx + 1.2, my + 1, P(lip, .9, 160))
    if emo in ('happy', 'love', 'proud') or kid or fem: [cv.drawCircle(ex, 3.2, 1.8, P('#ff7675', 0, 70 if not emo in ('happy', 'love') else 110)) for ex in (fx - 5.6, fx + 5.8)]
    if old: [cv.drawLine(fx - 6.5 + k * 12.5, -.2, fx - 5 + k * 12.5, .8, P(shade(skin, .35), .5)) for k in range(2)]; cv.drawLine(-3, -6.5, 4, -6.8, P(shade(skin, .3), .5, 140))
    if emo == 'crying':
        for k in range(2): u = (t * 1.3 + k * .5) % 1; cv.drawCircle(fx - 3.9 + k * 7.5, 2 + u * 9, 1.1, P('#74b9ff', 0, int(255 * (1 - u))))
    if emo == 'nervous': cv.drawPath(path([(hr - 1, -hr * .5), (hr + 1.5, -hr * .2), (hr + .5, -hr * .05)]), P('#74b9ff'))
    cv.restore()
    e = arm(fa, 5, True)
    if prop or pose == 'phone':
        it = prop or 'phone'; cv.save(); cv.translate(*e); cx = cy = 0
        if it == 'phone': rrect(cv, -2.6, -8.5, 5.2, 9, 1.1, P('#2d3436')); rrect(cv, -1.9, -7.8, 3.8, 7, .7, P('#74b9ff' if (t * 2) % 3 > .3 else '#a29bfe'))
        elif it in ('letter', 'paper', 'ticket'): cv.rotate(-10); rrect(cv, -6, -8, 12, 8, .6, P('#fff7e0' if it != 'ticket' else '#ffeaa7')); rrect(cv, -6, -8, 12, 8, .6, P(INK, .6)); cv.drawLine(-4, -5, 3, -5, P('#b2bec3', .6)); cv.drawLine(-4, -3, 2, -3, P('#b2bec3', .6))
        elif it == 'book': rrect(cv, -6, -9, 12, 9, 1, P('#d63031')); cv.drawLine(0, -9, 0, 0, P('#ffffff', .8))
        elif it == 'gift': rrect(cv, -5.5, -10, 11, 10, 1, P('#e84393')); cv.drawLine(0, -10, 0, 0, P('#fdcb6e', 1.6)); cv.drawLine(-5.5, -5, 5.5, -5, P('#fdcb6e', 1.6))
        elif it == 'money': rrect(cv, -7, -5, 14, 7, 1, P('#55a868')); cv.drawCircle(0, -1.5, 1.8, P('#2e7d32'))
        elif it == 'flower': cv.drawLine(0, 0, 1, -11, P('#2e7d32', 1)); [cv.drawCircle(1 + math.cos(k) * 2.2, -12 + math.sin(k) * 2.2, 1.7, P('#ff7675')) for k in range(6)]; cv.drawCircle(1, -12, 1.2, P('#fdcb6e'))
        elif it == 'cup': rrect(cv, -3, -7, 6, 7, 1, P('#ffffff')); rrect(cv, -3, -7, 6, 7, 1, P(INK, .6)); cv.drawLine(-1, -9, 0, -12 - math.sin(t * 3), P('#dfe6e9', .8, 160))
        elif it == 'bag': rrect(cv, -5, -1, 10, 11, 2, P('#6c5ce7')); cv.drawPath(path([(-3, -1), (-2, -5), (2, -5), (3, -1)], False), P('#4834d4', 1))
        cv.restore()
    cv.restore()

def rickshaw(cv, x, y, t):
    """A Dhaka cycle rickshaw standing behind a person, in that person's units (100 = their height)."""
    cv.save(); cv.translate(x, y)
    for wx, r in ((-30, 15), (26, 11)):
        cv.drawCircle(wx, -r, r, P(INK, 2.4)); [cv.drawLine(wx, -r, wx + math.cos(a + t) * r, -r + math.sin(a + t) * r, P('#7f8c8d', .6)) for a in np.linspace(0, 6.28, 9)]
    cv.drawPath(path([(-30, -15), (26, -11), (14, -36)], False), P('#c0392b', 2.6)); rrect(cv, -44, -44, 30, 7, 2, P('#e74c3c')); rrect(cv, -44, -40, 30, 4, 1, P('#f1c40f'))
    q = skia.Path(); q.moveTo(-46, -44); q.cubicTo(-48, -78, -14, -80, -12, -60); q.lineTo(-16, -44); q.close(); cv.drawPath(q, P('#2980b9')); cv.drawPath(q, P(INK, 1.2))
    for k in range(3): cv.drawLine(-44 + k * 4, -70 + k * 6, -20 + k * 2, -66 + k * 5, P('#f1c40f', 1.4))
    cv.drawLine(14, -36, 12, -46, P(INK, 2)); cv.drawLine(8, -46, 18, -46, P(INK, 2.2)); cv.restore()

def bubble(cv, x, y, s, kind, t):
    """A small sign above a head: ! ? heart anger zzz idea."""
    pop = min(1, (t % 99) * 4); cv.save(); cv.translate(x, y); cv.scale(s * pop, s * pop)
    if kind == '!': rrect(cv, -2.2, -14, 4.4, 10, 2, P('#e74c3c')); cv.drawCircle(0, -1, 2.3, P('#e74c3c'))
    elif kind == '?': cv.drawPath(path([(-4, -10), (0, -14), (4, -10), (0, -6), (0, -3)], False), P('#0984e3', 2.6)); cv.drawCircle(0, 1, 1.6, P('#0984e3'))
    elif kind == 'heart':
        b = 1 + .1 * math.sin(t * 8); cv.scale(b, b); q = skia.Path(); q.moveTo(0, 2); q.cubicTo(-9, -5, -4, -13, 0, -7); q.cubicTo(4, -13, 9, -5, 0, 2); cv.drawPath(q, P('#e84393'))
    elif kind == 'anger':
        for a in range(4): cv.save(); cv.rotate(a * 90); cv.drawPath(path([(1.5, -1.5), (1.5, -7), (4, -4.5)], False), P('#d63031', 1.8)); cv.restore()
    elif kind == 'zzz':
        for k in range(3): u = (t * .7 + k / 3) % 1; cv.drawPath(path([(k * 4 - 3, -u * 14), (k * 4 + 1, -u * 14), (k * 4 - 3, -u * 14 + 4), (k * 4 + 1, -u * 14 + 4)], False), P('#6c5ce7', 1.4, int(255 * (1 - u))))
    elif kind == 'idea': cv.drawCircle(0, -8, 5, P('#fdcb6e')); rrect(cv, -2, -3.5, 4, 3, .8, P('#b2bec3')); [cv.drawLine(math.cos(a) * 7, -8 + math.sin(a) * 7, math.cos(a) * 9.5, -8 + math.sin(a) * 9.5, P('#fdcb6e', 1)) for a in np.linspace(0, 6.28, 9)]
    cv.restore()
SIGN = dict(surprised='!', scared='!', confused='?', love='heart', angry='anger', sleepy='zzz', thinking='idea')

def weather(cv, W, H, fx, t):
    if fx == 'rain':
        for i in range(120):
            x = (noise(i) * W + t * 120) % W; y = (noise(i, 2) * H + t * 900) % H; cv.drawLine(x, y, x - 6, y + 26, P('#cfe3ff', 2, 150))
        cv.drawRect(skia.Rect(0, 0, W, H), P('#2c3e50', 0, 40))
    elif fx in ('sparkle', 'hearts'):
        for i in range(24):
            u = (t * .25 + noise(i)) % 1; x = noise(i, 3) * W; y = H * (1 - u); a = int(255 * math.sin(u * math.pi))
            if fx == 'sparkle': cv.drawPath(path([(x, y - 9), (x + 3, y), (x, y + 9), (x - 3, y)]), P('#fff3a0', 0, a))
            else: bubble(cv, x, y, H / 500, 'heart', t + i)
    elif fx == 'snow':
        for i in range(90): x = (noise(i) * W + math.sin(t + i) * 20) % W; y = (noise(i, 2) * H + t * 80) % H; cv.drawCircle(x, y, 3 + 2 * noise(i, 4), P('#ffffff', 0, 200))
    elif fx == 'flash': cv.drawRect(skia.Rect(0, 0, W, H), P('#ffffff', 0, int(120 * max(0, 1 - t * 3))))

# ---------- one scene ----------
SPOT = dict(left=.28, center=.5, right=.72, far_left=.14, far_right=.86)
TINT = dict(night=[.72, 0, 0, 0, .01, 0, .77, 0, 0, .02, 0, 0, .95, 0, .06, 0, 0, 0, 1, 0], evening=[1.02, 0, 0, 0, .03, 0, .9, 0, 0, .01, 0, 0, .78, 0, 0, 0, 0, 0, 1, 0])   # people take the light of a painted place
OUTDOOR = ('street', 'village', 'station', 'market', 'rooftop')
def stage_frame(cv, W, H, plan, sc, t, T, env, cast, bgs=None):
    """Draw scene sc at time t of its T seconds. env: loudness of the voice (0..1) at this moment.
    The world is wider than a tall video, and the camera follows the people in it."""
    tall = H > W; Wd = W * 1.45 if tall else W; g = H * (.66 if tall else .84); hh = H * (.36 if tall else .56)
    cam = sc.get('camera', 'wide'); u = t / max(T, .1); z = 1.
    who = [x for x in sc.get('people', []) if x.get('id') in cast][:4]
    spk = sc.get('speaker'); focus = next((x for x in who if x.get('id') == spk), who[0] if who else None)
    xs = [Wd * SPOT.get(x.get('at', 'center'), .5) for x in who]
    cx = sum(xs) / len(xs) if xs else Wd * .5; cy = H * .5
    if cam == 'close' and focus: z = 1.45 + .05 * u; cx = Wd * SPOT.get(focus.get('at', 'center'), .5); cy = g - hh * .72
    elif cam == 'push': z = 1 + .18 * u; cy = H * .5 + (g - hh * .6 - H * .5) * .5 * u
    elif cam == 'pull': z = 1.2 - .18 * u
    elif cam == 'pan': cx += (u - .5) * W * .12
    hw, hh2 = W / 2 / z, H / 2 / z; cx = min(max(cx, hw), Wd - hw); cy = min(max(cy, hh2), H - hh2)
    cv.save(); cv.scale(z, z); cv.translate(-(cx - hw), -(cy - hh2))
    place, tod = sc.get('place'), sc.get('time', 'day')
    pic = (bgs or {}).get(bg_key(sc)) or (bgs or {}).get((place, tod))
    if pic is not None:
        r = max(Wd / pic.width(), H / pic.height()); pw, ph = pic.width() * r, pic.height() * r
        cv.drawImageRect(pic, skia.Rect((Wd - pw) / 2, H - ph, (Wd + pw) / 2, H), skia.SamplingOptions(skia.FilterMode.kLinear))
    else:
        PLACES.get(place, place_room)(cv, Wd, H, g, tod, t)
        if place in OUTDOOR: light(cv, Wd, H, tod)
        elif tod == 'night': cv.drawRect(skia.Rect(0, 0, Wd, H), P('#ffb46b', 0, 18))
    for k, p in enumerate(who):
        L = cast[p['id']]; pos = xs[k]; act = p.get('action', 'idle'); emo = p.get('emotion', 'neutral'); walk = None; xx = pos
        if act in ('walk_in', 'run_in'):
            side = -1 if pos < Wd * .5 else 1; v = min(1, u / .45); xx = pos + side * (1 - v) * W * .75; walk = t * (11 if act == 'run_in' else 7.5) if v < 1 else None
        elif act in ('walk_out', 'run_out'):
            side = -1 if pos < Wd * .5 else 1; v = max(0, (u - .35) / .65); xx = pos + side * v * W * .8; walk = t * (11 if act == 'run_out' else 7.5) if v > 0 else None
        elif act in ('walk', 'run'): walk = t * (11 if act == 'run' else 7.5); xx = pos + math.sin(u * math.pi * 2) * W * .03
        others = [xs[j] for j in range(len(who)) if j != k]
        face = p.get('facing') or ('right' if (sum(others) / len(others) if others else pos + (1 if pos <= Wd * .5 else -1)) > pos else 'left')
        if act in ('walk_in', 'run_in') and walk is not None: face = 'right' if xx < pos else 'left'
        if act in ('walk_out', 'run_out') and walk is not None: face = 'right' if pos >= Wd * .5 else 'left'
        pose = act if act in POSE else ('run' if 'run' in act else 'walk' if 'walk' in act else 'idle')
        if walk is None and pose in ('walk', 'run'): pose = 'idle'
        talking = p.get('id') == spk and env > .06
        if talking and pose == 'idle': pose = 'talk'
        size = hh * dict(child=.72, young=1, adult=1.02, old=.95)[L['age']]
        tint = TINT.get(tod) if pic is not None else None
        if tint: tp = skia.Paint(); tp.setColorFilter(skia.ColorFilters.Matrix(tint)); cv.saveLayer(None, tp)
        person(cv, L, xx, g, size, 1 if face == 'right' else -1, pose, emo, t, min(1, env * 2.2) if talking else 0, walk, p.get('holds'), seed=k * 3 + 1, desk=place in ('office', 'school', 'cafe'))
        if tint: cv.restore()
        if place in OUTDOOR and tod == 'night': cv.drawRect(skia.Rect(xx - size * .35, g - size * 1.15, xx + size * .35, g + 5), P('#0b1030', 0, 0))
        sign = SIGN.get(emo)
        if sign and t > .3: bubble(cv, xx + (size * .14 if face == 'right' else -size * .14), g - size * 1.13, size / 55, sign, t - .3)
    cv.restore()
    weather(cv, W, H, sc.get('fx', 'none'), t)

def frames(plan, du, env_at, W, H, cast, bgs=None):
    """Every frame of the film as raw BGRA bytes; a short soft cut between scenes."""
    surf = skia.Surface(W, H); cv = surf.getCanvas(); FPS = S.FPS; start = 0.
    def shot(i, t):
        cv.clear(C('#000000')); stage_frame(cv, W, H, plan, plan['scenes'][i], t, du[i], env_at(start + t), cast, bgs); return surf.makeImageSnapshot().toarray()
    total = sum(max(1, round(q * FPS)) for q in du); c = 0
    for i, q in enumerate(du):
        n = max(1, round(q * FPS)); same = i and bg_key(plan['scenes'][i]) == bg_key(plan['scenes'][i - 1])
        for k in range(n):
            f = shot(i, k / FPS)
            if i and k < 8 and not same:
                prev = start; start -= du[i - 1]; g = shot(i - 1, du[i - 1] + k / FPS); start = prev; a = (k + 1) / 9; f = (g * (1 - a) + f * a).astype(np.uint8)
            c += 1
            if c % 300 == 0: S.say(f'কার্টুন আঁকা হচ্ছে: {100 * c // total}%')
            yield f.tobytes()
        start += q

# ---------- the story and its staging ----------
PLAN = '''You turn a Bangla story into a moving 2D cartoon. Here is the story as JSON: {story}
Make one cast for the whole film and stage every scene. Use only these words:
place: room, home, street, village, office, cafe, station, school, stage, market, rooftop (cafe is a small cyber cafe or shop with computers). time: day, evening, night.
action: idle, talk, walk_in, walk_out, walk, run_in, run_out, wave, point, phone, think, sad, cry, shocked, happy, angry, give, sit, hold, sleep. A rickshaw puller can stand by his rickshaw with holds "rickshaw".
emotion: neutral, happy, sad, angry, surprised, scared, thinking, crying, love, proud, nervous, confused, sleepy.
at: far_left, left, center, right, far_right. camera: wide, close, push, pull, pan. fx: none, rain, sparkle, hearts, snow, flash. holds: none, phone, letter, ticket, book, gift, money, flower, cup, bag, rickshaw.
People: gender m or f; age child, young, adult or old; skin light, medium, tan or dark; hair short, side, spiky, curly, long, ponytail, bun, hijab or bald;
hair_color black, brown, grey or white; outfit shirt, tshirt, suit, school, panjabi, lungi, kameez, saree or dress; top_color and bottom_color as hex colours that suit them; glasses, beard, mustache true or false.
Rules: one to three people in a scene, never two at the same "at"; the main character is in most scenes; "speaker" is the id (not the name) of the person whose own words are said in that scene, or "narrator";
choose actions and emotions that show what the words say; use "close" when feelings matter, "wide" when a place is new; keep the same place for scenes that happen in one place.
"setting": an English description (15 to 30 words) of the background picture for the scene, showing the exact place, season and the objects and animals the words talk about, drawn as part of the background
(for example "a village courtyard on a foggy winter night, a date palm tree with a clay pot tied under the cut, a red rooster standing on a bamboo fence, a mud house with a tin roof").
Use the very same setting text for scenes that happen in the same spot, so the story uses at most 5 different settings. No people in the setting, no text.
Return JSON only: {{"cast": [{{"id": short English id, "name": Bangla name, "gender", "age", "skin", "hair", "hair_color", "outfit", "top_color", "bottom_color", "glasses", "beard", "mustache"}}],
"scenes": [{{"place", "setting", "time", "camera", "fx", "speaker", "people": [{{"id", "at", "action", "emotion", "holds"}}]}}]}} with exactly {n} scenes, in story order.'''
def stage(s):
    st = S.ask_json(PLAN.format(story=json.dumps(dict(title=s['title'], scenes=[x['say'] for x in s['scenes']]), ensure_ascii=False), n=len(s['scenes'])), .7)
    cast = {p['id']: look(p) for p in st.get('cast', []) if p.get('id')}
    names = {str(p.get('name', '')).strip(): p['id'] for p in st.get('cast', []) if p.get('id')}
    sc = st.get('scenes', [])[:len(s['scenes'])]
    for x in sc:
        k = str(x.get('speaker', '')).strip()
        if k and k not in cast: x['speaker'] = names.get(k) or next((i for n, i in names.items() if n and (n in k or k in n)), 'narrator')
    while len(sc) < len(s['scenes']): sc.append(dict(sc[-1]) if sc else dict(place='room', people=[]))
    for a, b in zip(s['scenes'], sc): a.update(stage=b)
    return dict(cast=cast, scenes=sc)

def envelope(v, total):
    """Loudness of the voice for every frame, 0..1, so mouths move with the words."""
    if v is None: return lambda t: 0.
    k = S.SR // S.FPS; n = len(v) // k; e = np.sqrt((v[:n * k].reshape(n, k) ** 2).mean(1)); e = e / max(1e-6, np.percentile(e, 95))
    return lambda t: float(e[min(n - 1, max(0, int(t * S.FPS)))]) if n else 0.

def make(s, d):
    """story -> cartoon video.mp4 in folder d, with voice, music, captions, thumbnail and SEO text."""
    W, H = S.SIZES[s['format']]
    if s.get('minutes', 1) >= 4 or s['format'] == 'long': W, H = 1920, 1080
    S.say('কার্টুনের দৃশ্য সাজানো হচ্ছে'); plan = stage(s); (d / 'story.json').write_text(json.dumps(s, ensure_ascii=False, indent=1), 'utf8'); bgs = painted(plan, d, H > W)
    v = S.voice(s, d); du = S.timing(s, v); S.say('গান তৈরি হচ্ছে'); S.soundtrack(s, v, du, d); S.captions(s, du, d, W, H)
    env = envelope(v, sum(du)); rel = d.relative_to(S.HERE).as_posix()
    S.run(['-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(S.FPS), '-i', '-', '-i', str(d / 'sound.wav'), '-vf', f'ass={rel}/captions.ass:fontsdir=fonts',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(d / 'video.mp4')], d, frames(plan, du, env, W, H, plan['cast'], bgs))
    (d / 'img').mkdir(exist_ok=True); k = min(len(du) - 1, max(1, len(du) // 3)); surf = skia.Surface(1280, 720)
    stage_frame(surf.getCanvas(), 1280, 720, plan, plan['scenes'][k], 1.2, du[k], 0, plan['cast'], bgs); surf.makeImageSnapshot().save(str(d / 'img' / 'thumb.png'), skia.kPNG)
    S.say('থাম্বনেল আর SEO'); S.thumbnail(s, d); S.seo(s, d); return d

# ---------- 3D "why / what if" explainers, like popular Bangla Reels ----------
STYLE3D = ('Stylized 3D cartoon render like a cheerful animated short or mobile game: smooth rounded shapes, bright saturated colours, soft global illumination, gentle shadows, '
           'clean simple textures, everyday Dhaka Bangladesh setting, signboards blank. No text, no letters, no numbers, no logo, no watermark. ')
HOST = ('Host: a cheerful young Bangladeshi man in his twenties, short wavy black hair, round glasses, a teal t-shirt with a small yellow lightning bolt, khaki trousers, '
        'big expressive eyes, stylized 3D cartoon character.')
CURIOUS = 'a "why" or "what if" question about something everyone in Bangladesh sees every day: a vehicle, a machine, electricity, water, food, the weather, a building or a road'
EXPLAIN = '''You write short Bangla curiosity videos for Facebook Reels and YouTube, the kind that go viral in Bangladesh.
Topic: {topic}. Do not reuse these earlier titles: {old}.
Shape: open with the question in a way that stops scrolling; try a funny or silly idea first ("what if we just ...?") and show, step by step, what really happens
(the dramatic moment), then explain the real reason in simple words a 12-year-old gets, then a satisfying last line that asks people to comment, and ends with "ফলো করো শাকিন্তো!" so they follow the Page.
Facts must be correct and simple. If something is dangerous, say so and mark that scene "warn": true. Spoken Bangla, lively, like a friend talking. {n} scenes; each "say" is one short sentence.
Return JSON only: {{"title": Bangla title under 70 characters that is itself the question, "thumb_text": 2 to 4 Bangla words, "thumb_art": English picture idea for the thumbnail with the host and the object,
"description": 3 to 5 Bangla sentences, "tags": 12 to 18 tags in Bangla and English, "mood": "happy|tense|mystery|calm",
"scenes": [{{"say": Bangla narration, "art": English description of one 3D cartoon shot: the object or place, what happens, camera angle (the host may appear),
"cast": "main" if the host is seen, else "none", "move": "push|pull|left|right|up|down|impact", "mark": "none|arrow|ring|sparks|splash|check|cross|question|heat|smoke|fire",
"at": "center|top|bottom|left|right" (where the mark points), "warn": true or false}}]}}'''
def write_explainer(topic, minutes):
    n = max(17, min(40, round(minutes * 60 / 4.2)))   # never under one minute
    s = S.ask_json(EXPLAIN.format(topic=topic or CURIOUS, old=S.titles(), n=f'{n - 2} to {n + 2}') + '\n' + S.LESSONS.setdefault('text', S.lessons()), 1.0)
    if not s.get('scenes'): raise RuntimeError('The explainer came back empty.')
    s['character'] = HOST; s['format'] = 'long' if minutes >= 3 else 'short'
    for x in s['scenes']: x['cast'] = x.get('cast') if x.get('cast') in ('main', 'none') else 'none'; x.setdefault('fx', 'none')
    return s

AT = dict(center=(.5, .48), top=(.5, .3), bottom=(.5, .66), left=(.3, .48), right=(.7, .48))
def mark(cv, W, H, kind, at, t):
    """Moving signs on top of a picture: arrows, a ring, sparks, a splash, a tick or a cross, heat, smoke or fire."""
    x, y = AT.get(at, AT['center']); x, y = x * W, y * H; m = min(W, H); pop = min(1, t * 5) ** .6
    if kind == 'arrow':
        b = math.sin(t * 7) * m * .015; cv.save(); cv.translate(x - m * .16 + b, y - m * .16 + b); cv.rotate(45); cv.scale(pop, pop)
        q = path([(-m * .02, -m * .09), (m * .02, -m * .09), (m * .02, 0), (m * .05, 0), (0, m * .06), (-m * .05, 0), (-m * .02, 0)]); cv.drawPath(q, P('#ff9f1a')); cv.drawPath(q, P('#ffffff', m * .006)); cv.restore()
    elif kind == 'ring':
        r = m * (.13 + .015 * math.sin(t * 6)) * pop; cv.drawCircle(x, y, r, P('#ffd32a', m * .012)); cv.drawCircle(x, y, r * 1.12, P('#ffd32a', m * .004, 120))
    elif kind == 'sparks':
        R = random.Random(int(t * 12))
        for k in range(6):
            a = R.uniform(0, 6.28); r0, r1 = m * .05, m * R.uniform(.12, .2); pts = [(x + math.cos(a) * r0, y + math.sin(a) * r0)]
            for j in range(1, 5): rr = r0 + (r1 - r0) * j / 4; aa = a + R.uniform(-.25, .25); pts.append((x + math.cos(aa) * rr, y + math.sin(aa) * rr))
            q = path(pts, False); cv.drawPath(q, P('#74b9ff', m * .012, 160)); cv.drawPath(q, P('#ffffff', m * .004))
        if int(t * 12) % 3 == 0: cv.drawRect(skia.Rect(0, 0, W, H), P('#dff3ff', 0, 60))
    elif kind == 'splash':
        for k in range(16):
            a = k / 16 * 6.28 + .2; u = (t * 1.4) % 1; r = m * (.04 + .22 * u); cv.drawCircle(x + math.cos(a) * r, y + math.sin(a) * r * .7 - m * .1 * math.sin(u * math.pi), m * .012 * (1 - u * .6), P('#4aa3ff', 0, int(230 * (1 - u))))
    elif kind in ('check', 'cross'):
        cx, cy, r = W * .82, H * .2, m * .07 * (1 + .25 * max(0, 1 - t * 4)) * pop; cv.drawCircle(cx, cy, r, P('#2ecc71' if kind == 'check' else '#e74c3c')); cv.drawCircle(cx, cy, r, P('#ffffff', m * .008))
        if kind == 'check': cv.drawPath(path([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)], False), P('#ffffff', m * .016))
        else: cv.drawLine(cx - r * .4, cy - r * .4, cx + r * .4, cy + r * .4, P('#ffffff', m * .016)); cv.drawLine(cx + r * .4, cy - r * .4, cx - r * .4, cy + r * .4, P('#ffffff', m * .016))
    elif kind == 'question':
        b = -abs(math.sin(t * 5)) * m * .03; cv.save(); cv.translate(W * .8, H * .22 + b); cv.scale(m / 140 * pop, m / 140 * pop); bubble(cv, 0, 0, 1, '?', t); cv.restore()
    elif kind == 'heat':
        for k in range(5):
            u = (t * .6 + k / 5) % 1; xx = x + (k - 2) * m * .05; pts = [(xx + math.sin(u * 9 + j) * m * .012, y - m * .04 - u * m * .18 - j * m * .02) for j in range(6)]
            cv.drawPath(path(pts, False), P('#ff6b6b', m * .007, int(200 * math.sin(u * math.pi))))
    elif kind in ('smoke', 'fire'):
        for k in range(9 if kind == 'smoke' else 14):
            u = (t * (.5 if kind == 'smoke' else 1.4) + noise(k)) % 1; xx = x + (noise(k, 2) - .5) * m * .14 + math.sin(t * 3 + k) * m * .01; yy = y - u * m * (.25 if kind == 'smoke' else .12); r = m * (.03 + .05 * u) if kind == 'smoke' else m * .035 * (1 - u)
            cv.drawCircle(xx, yy, r, P('#8d8d8d' if kind == 'smoke' else ['#ff4d00', '#ff9500', '#ffd000'][k % 3], 0, int((150 if kind == 'smoke' else 230) * (1 - u))))

def explainer_make(s, d):
    """3D-style curiosity video: painted 3D cartoon shots, camera moves, moving signs, voice, music and captions."""
    W, H = S.SIZES[s['format']]; old_style = S.STYLE; S.STYLE = STYLE3D
    try: S.pictures(s, d)
    finally: S.STYLE = old_style
    (d / 'story.json').write_text(json.dumps(s, ensure_ascii=False, indent=1), 'utf8')
    v = S.voice(s, d); du = S.timing(s, v); S.say('গান তৈরি হচ্ছে'); S.soundtrack(s, v, du, d); S.captions(s, du, d, W, H)
    a = (d / 'captions.ass').read_text('utf8'); size = 64 if H > W else 54
    a = a.replace('\n\n[Events]', f'\nStyle: Wn,ShakyntoBangla,{size},&H00FFFFFF,&H003030E0,&H003030E0,0,3,{size // 6},0,8,20,20,{H // 9},1\n\n[Events]', 1); t0 = 0; extra = []
    for x, q in zip(s['scenes'], du):
        if x.get('warn'): extra.append(f'Dialogue: 2,{S.ts(t0 + .1)},{S.ts(t0 + q)},Wn,' + r'{\fad(120,120)}বিপজ্জনক • বাড়িতে চেষ্টা করবেন না')
        t0 += q
    (d / 'captions.ass').write_text(a + ('\n' + '\n'.join(extra) if extra else ''), 'utf8')
    im = [S.load(next((d / 'img').glob(f'{i:02}.*'))) for i in range(len(du))]; N = sum(max(1, round(q * S.FPS)) for q in du); rel = d.relative_to(S.HERE).as_posix()
    buf = np.zeros((H, W, 4), np.uint8); surf = skia.Surface(buf); cv = surf.getCanvas()
    def frame(i, t):
        x = s['scenes'][i]; f = S.camera(im[i], x.get('move', 'push'), min(1.12, t / du[i]), t, W, H); buf[:, :, :3] = f[:, :, ::-1]; buf[:, :, 3] = 255
        if x.get('mark', 'none') != 'none' and t > .25: mark(cv, W, H, x['mark'], x.get('at', 'center'), t - .25)
        surf.flushAndSubmit(); return buf[:, :, [2, 1, 0]].copy()
    def frames():
        c = 0
        for i, q in enumerate(du):
            for k in range(max(1, round(q * S.FPS))):
                f = frame(i, k / S.FPS)
                if i and k < 7: g = frame(i - 1, du[i - 1] + k / S.FPS); a2 = (k + 1) / 8; f = (g * (1 - a2) + f * a2).astype(np.uint8)
                c += 1
                if c % 300 == 0: S.say(f'ভিডিও তৈরি হচ্ছে: {100 * c // N}%')
                yield f.tobytes()
    S.run(['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(S.FPS), '-i', '-', '-i', str(d / 'sound.wav'), '-vf', f'ass={rel}/captions.ass:fontsdir=fonts',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(d / 'video.mp4')], d, frames())
    S.say('থাম্বনেল আর SEO'); S.thumbnail(s, d); S.seo(s, d); return d

TOPIC = 'a funny or heart-touching everyday Bangladeshi story that people share: a dream, a family, friends, a small win against the odds, with a twist at the end'
NOTE = ('Made as a 2D cartoon for YouTube and Facebook. A believable everyday story from Bangladesh, no science fiction, no magic, no disasters. '
        'The first sentence must stop people from scrolling, people should feel something, and the last line should make them share it and comment. '
        'Mostly a narrator plus a few short spoken lines by the people, easy to show with people acting in a room, home, street, village, office, cafe, station, school, stage, market or rooftop.')
def preview(d):
    """A small copy and a few stills in the repo's preview folder, to look at before anything is posted."""
    p = S.HERE / 'preview'; p.mkdir(exist_ok=True)
    for f in p.glob('*'): f.unlink()
    S.run(['-i', str(d / 'video.mp4'), '-vf', 'scale=-2:540', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-c:a', 'aac', '-b:a', '64k', str(p / 'cartoon.mp4')], d)
    total = S.length(d / 'video.mp4') or 30
    for k in range(8): S.run(['-ss', f'{total * (k + .5) / 8:.2f}', '-i', str(d / 'video.mp4'), '-frames:v', '1', '-vf', 'scale=-2:720', '-q:v', '4', str(p / f'still{k}.jpg')], d)
    (p / 'story.json').write_text((d / 'story.json').read_text('utf8'), 'utf8'); S.subprocess.run(['git', 'add', '-f', 'preview'], cwd=S.HERE)
def cartoon_now():
    """Write, make and post one cartoon video now: Facebook at once, YouTube public in about 15 minutes.
    A story idea starting with 'draft:' only makes the video and puts a small copy in the preview folder."""
    if os.environ.get('DAILY_MAX'):           # scheduled runs: stop once today's number of videos of this kind is out
        day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).date().isoformat(); kind = os.environ.get('MARK') or ('explainer' if os.environ.get('KIND', '').lower().startswith('3d') else 'cartoon')
        done = sum(1 for x in (json.loads(S.LOG.read_text('utf8')) if S.LOG.exists() else []) if x.get('day') == f'{day} {kind}' and (x.get('fb') or x.get('video')))
        hour = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).hour; due = sum(hour >= int(h) for h in os.environ.get('SLOTS', '14,18,21').split(','))
        if done >= min(int(os.environ['DAILY_MAX']), due): return print(f'Today already has {done} {kind} videos; {due} are due by now.')
    minutes = float(os.environ.get('MINUTES') or 1); fmt = 'long' if minutes >= 3 else 'short'; topic = os.environ.get('TOPIC', '').strip(); draft = topic.lower().startswith('draft:')
    if draft: topic = topic[6:].strip()
    three_d = os.environ.get('KIND', '').lower().startswith('3d')
    for _ in range(3):
        s = write_explainer(topic, minutes) if three_d else S.write_story(topic or TOPIC, NOTE, fmt, minutes)
        if S.safe(s): break
    else: sys.exit('The story did not pass the safety check three times.')
    s['minutes'] = minutes; d = S.OUT / (('explain-' if three_d else 'cartoon-') + datetime.datetime.now().strftime('%Y-%m-%d-%H%M%S')); d.mkdir(parents=True, exist_ok=True)
    explainer_make(s, d) if three_d else make(s, d)
    if draft: return preview(d)
    now = datetime.datetime.now(datetime.timezone.utc); log = json.loads(S.LOG.read_text('utf8')) if S.LOG.exists() else []
    x = dict(day=(now + datetime.timedelta(hours=6)).date().isoformat() + ' ' + (os.environ.get('MARK') or ('explainer' if three_d else 'cartoon')), title=s['title'], video='')
    try:
        if S.settings().get('yt'): x['video'] = S.upload(d, s, (now + datetime.timedelta(minutes=15)).strftime('%Y-%m-%dT%H:%M:%SZ'))
    except Exception as e: print('YouTube problem:', e)
    try: x['fb'] = S.facebook(d, s, now.strftime('%Y-%m-%dT%H:%M:%SZ'), now=True)
    except Exception as e: print('Facebook problem:', e)
    log.append(x); S.LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1), 'utf8'); S.say('কার্টুন ভিডিও শেষ: ' + s['title'])

if __name__ == '__main__':
    S.OUT.mkdir(exist_ok=True); cartoon_now()
