// Shakynto 3D kit: reusable toon 3D pieces (street, boy host, particles, arrows) + a deterministic timeline.
// Every frame is drawn by renderAt(t), so the same code always gives the same video.
(function () {
const T = THREE;
const K = window.K = {};
const W = 720, H = 1280;
K.W = W; K.H = H;

// ---------- helpers ----------
K.clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
K.ease = x => { x = K.clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
K.out = x => 1 - Math.pow(1 - K.clamp(x), 3);
K.back = x => { x = K.clamp(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
K.bounce = x => { x = K.clamp(x); const n = 7.5625, d = 2.75;
  if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + .75;
  if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + .9375; return n * (x -= 2.625 / d) * x + .984375; };
K.lerp = (a, b, u) => a + (b - a) * u;
K.rand = seed => () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

// ---------- renderer, scene, toon look ----------
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
renderer.outputColorSpace = T.SRGBColorSpace;
document.getElementById('stage').appendChild(renderer.domElement);
const scene = K.scene = new T.Scene();
const camera = K.camera = new T.PerspectiveCamera(38, W / H, .1, 400);
{ // sky gradient
  const c = document.createElement('canvas'); c.width = 2; c.height = 256; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#6ec3ff'); gr.addColorStop(.6, '#bfe6ff'); gr.addColorStop(1, '#fff4dc');
  g.fillStyle = gr; g.fillRect(0, 0, 2, 256); const tx = new T.CanvasTexture(c); tx.colorSpace = T.SRGBColorSpace; scene.background = tx;
}
scene.fog = new T.Fog(0xdcefff, 38, 90);
const grad = (() => { const d = new Uint8Array([90, 170, 255]); const t = new T.DataTexture(d, 3, 1, T.RedFormat); t.needsUpdate = true; return t; })();
const mats = {};
K.mat = (color, o = {}) => { const k = color + JSON.stringify(o); if (!mats[k]) mats[k] = new T.MeshToonMaterial(Object.assign({ color, gradientMap: grad }, o)); return mats[k]; };
const lineMat = new T.MeshBasicMaterial({ color: 0x1a1a2e, side: T.BackSide });
K.outline = (mesh, w = 1.04) => { const o = new T.Mesh(mesh.geometry, lineMat); o.scale.setScalar(w); mesh.add(o); return mesh; };
K.mesh = (geo, color, o = {}) => { const m = new T.Mesh(geo, K.mat(color, o.mat || {})); m.castShadow = o.shadow !== false; m.receiveShadow = true;
  if (o.line) K.outline(m, o.line === true ? 1.04 : o.line); if (o.pos) m.position.set(...o.pos); if (o.rot) m.rotation.set(...o.rot); if (o.scale) m.scale.set(...[].concat(o.scale, o.scale, o.scale).slice(0, 3)); return m; };
scene.add(new T.HemisphereLight(0xdff2ff, 0x9a8468, 1.5));
const sun = new T.DirectionalLight(0xfff1d6, 2.2); sun.position.set(12, 22, 14); sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024); Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 60 }); sun.shadow.bias = -.0005;
scene.add(sun);

// ---------- Dhaka street ----------
K.street = function () {
  const g = new T.Group(); scene.add(g); const R = K.rand(7);
  g.add(K.mesh(new T.PlaneGeometry(120, 80), 0x5b5f66, { rot: [-Math.PI / 2, 0, 0], shadow: false }));            // road
  g.add(K.mesh(new T.BoxGeometry(120, .3, 8), 0xd9d2c3, { pos: [0, .15, -6] }));                                    // footpath
  for (let i = -30; i < 30; i++) g.add(K.mesh(new T.BoxGeometry(1, .32, .35), i % 2 ? 0xffd23f : 0x222222, { pos: [i + .5, .16, -1.9] })); // striped curb
  for (let i = -6; i < 7; i++) g.add(K.mesh(new T.BoxGeometry(2.2, .02, .25), 0xf3f3f3, { pos: [i * 5, .01, 5] }));     // lane marks
  const cols = [0xf6c9a8, 0xbfe3d0, 0xf2e6a5, 0xc9d6f2, 0xf0b8b8, 0xe8e0d0];
  const awn = [0xe84a5f, 0x2a9d8f, 0xf4a261, 0x457b9d, 0x8d5cf6];
  for (let i = -5; i <= 5; i++) {                                                                                     // buildings with shops
    const w = 6.4, h = 9 + R() * 8, x = i * 6.6, b = new T.Group(); b.position.set(x, 0, -14);
    b.add(K.mesh(new T.BoxGeometry(w, h, 5), cols[(i + 6) % cols.length], { pos: [0, h / 2, 0] }));
    for (let fl = 1; fl < h / 3 - .5; fl++) for (let k = -1; k <= 1; k++) {
      b.add(K.mesh(new T.BoxGeometry(1.2, 1.5, .2), 0x5f7fa6, { pos: [k * 1.9, 3.6 + fl * 3 - 1.5, 2.55], shadow: false }));
      b.add(K.mesh(new T.BoxGeometry(1.5, .15, .4), 0xffffff, { pos: [k * 1.9, 2.75 + fl * 3 - 1.5, 2.6], shadow: false }));
    }
    b.add(K.mesh(new T.BoxGeometry(w - .6, 2.6, .3), 0x3b3b46, { pos: [0, 1.3, 2.55] }));                          // shop opening
    const a = K.mesh(new T.BoxGeometry(w - .2, .25, 1.8), awn[(i + 6) % awn.length], { pos: [0, 3.1, 3.3], rot: [.35, 0, 0] }); b.add(a);
    b.add(K.mesh(new T.BoxGeometry(w - 1.2, .9, .2), 0xfaf3e0, { pos: [0, 3.9, 2.62], shadow: false }));            // blank signboard
    g.add(b);
  }
  for (let i = -3; i <= 3; i++) {                                                                                     // trees
    const x = i * 11 + 3.2, tr = new T.Group(); tr.position.set(x, 0, -8.5);
    tr.add(K.mesh(new T.CylinderGeometry(.22, .3, 3.4, 8), 0x7a5230, { pos: [0, 1.7, 0] }));
    [[0, 4, 0, 1.6], [.9, 3.6, .3, 1.1], [-.8, 3.7, -.2, 1.2]].forEach(([a, b2, c, r]) => tr.add(K.mesh(new T.IcosahedronGeometry(r, 1), 0x4caf50, { pos: [a, b2, c] })));
    g.add(tr);
  }
  for (let i = -2; i <= 2; i++) {                                                                                     // electric poles + wires
    const x = i * 14 - 5; g.add(K.mesh(new T.CylinderGeometry(.14, .18, 11, 8), 0x8d8d8d, { pos: [x, 5.5, -4.6] }));
    g.add(K.mesh(new T.BoxGeometry(2.4, .15, .15), 0x6b6b6b, { pos: [x, 10.2, -4.6] }));
  }
  for (const y of [10.1, 9.7, 9.3]) { const wire = K.mesh(new T.CylinderGeometry(.025, .025, 70, 4), 0x222222, { rot: [0, 0, Math.PI / 2], pos: [0, y, -4.6], shadow: false }); g.add(wire); }
  const stall = new T.Group(); stall.position.set(-9, 0, -5.2);                                                       // tea stall
  stall.add(K.mesh(new T.BoxGeometry(2.6, 1.1, 1.2), 0x8d5a2b, { pos: [0, .85, 0] }));
  stall.add(K.mesh(new T.CylinderGeometry(.3, .3, .5, 12), 0xc0c0c0, { pos: [-.6, 1.65, 0] }));
  for (let k = 0; k < 4; k++) stall.add(K.mesh(new T.CylinderGeometry(.08, .07, .2, 8), 0xffffff, { pos: [.2 + k * .25, 1.5, .2] }));
  g.add(stall);
  return g;
};

// ---------- the host: boy in a yellow hoodie ----------
K.boy = function () {
  const b = new T.Group(); scene.add(b);
  const skin = 0xc68a5e, hood = 0xffc928, jean = 0x3f6fb5;
  const body = new T.Group(); b.add(body);
  const legL = K.mesh(new T.CapsuleGeometry(.2, .9, 4, 10), jean, { pos: [-.23, .75, 0], line: 1.06 }), legR = legL.clone(); legR.position.x = .23;
  const shoe = x => K.mesh(new T.BoxGeometry(.32, .22, .56), 0xffffff, { pos: [x, .12, .08], line: 1.08 });
  b.add(legL, legR, shoe(-.23), shoe(.23));
  body.add(K.mesh(new T.CapsuleGeometry(.48, .75, 6, 14), hood, { pos: [0, 1.95, 0], line: 1.04 }));                  // hoodie
  body.add(K.mesh(new T.BoxGeometry(.56, .22, .1), 0xf0b400, { pos: [0, 1.7, .46] }));                                 // pocket
  body.add(K.mesh(new T.SphereGeometry(.5, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2), hood, { pos: [0, 2.55, -.22], rot: [-.5, 0, 0] })); // hood
  for (const x of [-.12, .12]) body.add(K.mesh(new T.CylinderGeometry(.025, .025, .35, 6), 0xffffff, { pos: [x, 2.25, .45], shadow: false }));
  const arm = side => { const a = new T.Group(); a.position.set(side * .55, 2.35, 0);
    a.add(K.mesh(new T.CapsuleGeometry(.15, .62, 4, 10), hood, { pos: [0, -.42, 0], line: 1.07 }));
    a.add(K.mesh(new T.SphereGeometry(.15, 12, 10), skin, { pos: [0, -.86, 0] })); body.add(a); return a; };
  const armL = arm(-1), armR = arm(1);
  const head = new T.Group(); head.position.set(0, 3.15, 0); body.add(head);
  head.add(K.mesh(new T.SphereGeometry(.62, 24, 18), skin, { line: 1.03 }));
  const hair = K.mesh(new T.SphereGeometry(.66, 20, 14, 0, Math.PI * 2, 0, Math.PI / 2.2), 0x1e1410, { pos: [0, .08, -.04], rot: [-.25, 0, 0] }); head.add(hair);
  for (let k = 0; k < 5; k++) head.add(K.mesh(new T.ConeGeometry(.13, .32, 6), 0x1e1410, { pos: [-.34 + k * .17, .58, .3], rot: [.9, 0, (k - 2) * .25] }));
  for (const x of [-.6, .6]) head.add(K.mesh(new T.SphereGeometry(.13, 10, 8), skin, { pos: [x, 0, 0] }));
  const eyes = [];
  for (const x of [-.22, .22]) { const e = new T.Group(); e.position.set(x, .06, .52); head.add(e);
    e.add(K.mesh(new T.SphereGeometry(.15, 14, 12), 0xffffff, { scale: [1, 1.15, .6] }));
    e.add(K.mesh(new T.SphereGeometry(.085, 12, 10), 0x2b1a10, { pos: [0, -.01, .07], scale: [1, 1.1, .6] }));
    e.add(K.mesh(new T.SphereGeometry(.03, 8, 6), 0xffffff, { pos: [.03, .03, .12] })); eyes.push(e); }
  for (const x of [-.22, .22]) head.add(K.mesh(new T.BoxGeometry(.2, .04, .04), 0x1e1410, { pos: [x, .28, .55], rot: [0, 0, x > 0 ? -.15 : .15] }));
  head.add(K.mesh(new T.SphereGeometry(.07, 10, 8), 0xb57448, { pos: [0, -.07, .62] }));
  const mouth = K.mesh(new T.TorusGeometry(.11, .03, 6, 14, Math.PI), 0x5a1f1f, { pos: [0, -.24, .56], rot: [0, 0, Math.PI] }); head.add(mouth);
  b.userData = { body, armL, armR, head, eyes, mouth };
  // pose(t, o): o.wave, o.point (0..1), o.talk (0..1), o.look ( -1..1 ), o.jump
  b.pose = (t, o = {}) => {
    const u = b.userData; body.position.y = Math.sin(t * 2.2) * .03 + (o.jump ? Math.abs(Math.sin(t * 9)) * .35 * o.jump : 0);
    u.armL.rotation.set(0, 0, -.12 + Math.sin(t * 1.7) * .04); u.armR.rotation.set(0, 0, .12 - Math.sin(t * 1.7) * .04);
    if (o.wave) { u.armR.rotation.z = K.lerp(.12, 2.6, o.wave) + Math.sin(t * 10) * .3 * o.wave; }
    if (o.point) { u.armL.rotation.z = K.lerp(-.12, -1.45, o.point); u.armL.rotation.y = -.3 * o.point; }
    if (o.shock) { u.armL.rotation.z = -2.5 * o.shock; u.armR.rotation.z = 2.5 * o.shock; }
    u.head.rotation.y = (o.look || 0) * .5 + Math.sin(t * .9) * .06; u.head.rotation.z = Math.sin(t * 1.3) * .04;
    const blink = (t % 3.1) < .12 ? .1 : 1; u.eyes.forEach(e => e.scale.y = blink * (o.shock ? 1.25 : 1));
    const m = o.talk ? .45 + .55 * Math.abs(Math.sin(t * 13) * Math.sin(t * 7.3)) : .4; u.mouth.scale.set(1, o.shock ? 1.5 : m * 1.1 + .25, 1);
  };
  return b;
};

// ---------- particles, arrows, glow ----------
K.steam = function (n = 60, seed = 3) {
  const g = new T.Group(); scene.add(g); const R = K.rand(seed); const m = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .75, depthWrite: false });
  const ps = []; for (let i = 0; i < n; i++) { const s = new T.Mesh(new T.SphereGeometry(1, 8, 6), m.clone()); g.add(s); ps.push({ s, o: R(), a: R() * 6.28, sp: .6 + R() * .8, sz: .12 + R() * .18 }); }
  // draw(t, power 0..1, dir 'up' | 'side', spread)
  g.draw = (t, power, spread = .25, height = 3) => ps.forEach(p => { const f = ((t * p.sp + p.o) % 1);
    p.s.visible = power > .02; const r = spread * f * 3;
    p.s.position.set(Math.cos(p.a) * r, f * height * (.5 + power), Math.sin(p.a) * r);
    p.s.scale.setScalar(p.sz * (1 + f * 2.5) * Math.max(.3, power)); p.s.material.opacity = (1 - f) * .8 * power; });
  return g;
};
K.arrow = function (color = 0xff4d5e, len = 1.6) {
  const g = new T.Group(); scene.add(g);
  g.add(K.mesh(new T.CylinderGeometry(.09, .09, len, 10), color, { pos: [0, len / 2, 0], line: 1.15 }));
  g.add(K.mesh(new T.ConeGeometry(.24, .5, 14), color, { pos: [0, len + .22, 0], line: 1.1 }));
  return g;
};
K.flame = function () {
  const g = new T.Group(); scene.add(g);
  const cones = []; for (let i = 0; i < 10; i++) { const a = i / 10 * 6.28; const c = K.mesh(new T.ConeGeometry(.16, .6, 8), 0x3d8bff, { pos: [Math.cos(a) * .8, .3, Math.sin(a) * .8], shadow: false, mat: { emissive: 0x1f5fff } }); g.add(c); cones.push(c); }
  g.draw = (t, on) => cones.forEach((c, i) => { c.visible = on > .01; c.scale.set(on, on * (.8 + .4 * Math.abs(Math.sin(t * 17 + i * 1.7))), on); });
  return g;
};

// ---------- camera keys ----------
// cam(t, keys): keys = [[time, [px,py,pz], [tx,ty,tz]], ...] eased between
K.cam = (t, keys) => {
  let i = 0; while (i < keys.length - 1 && t > keys[i + 1][0]) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)]; const u = b === a ? 0 : K.ease((t - a[0]) / Math.max(.001, b[0] - a[0]));
  camera.position.set(...a[1].map((v, k) => K.lerp(v, b[1][k], u))); camera.lookAt(...a[2].map((v, k) => K.lerp(v, b[2][k], u)));
};

// ---------- captions (karaoke, key words pink) ----------
const cap = document.getElementById('cap'); let lastCap = '';
K.caption = (t, lines) => {
  let html = '';
  for (const L of lines) { if (t < L.at || t > L.at + L.dur + .15) continue;
    const words = L.say.split(/\s+/); const tot = words.reduce((a, w) => a + w.length + 2, 0); let acc = 0;
    const tm = words.map(w => { const s = acc / tot * L.dur; acc += w.length + 2; return { w, s: L.at + s, e: L.at + acc / tot * L.dur }; });
    const chunks = []; for (let k = 0; k < tm.length; k += 3) chunks.push(tm.slice(k, k + 3));
    const ch = chunks.find(c => t < c[c.length - 1].e + .05) || chunks[chunks.length - 1];
    const keys = (L.key || '').split(/\s+/).filter(Boolean);
    html = ch.map(x => { const now = t >= x.s && t < x.e; const key = keys.some(k => x.w.replace(/[।,?!.]/g, '') === k.replace(/[।,?!.]/g, ''));
      return `<span class="${now ? 'now' : key ? 'key' : ''}">${x.w}</span>`; }).join(' ');
  }
  if (html !== lastCap) { cap.innerHTML = html; lastCap = html; }
};
K.render = () => renderer.render(scene, camera);
})();
