// পৃথিবীর এপার-ওপার গর্ত খুঁড়ে লাফ দিলে কী হবে? (written by Claude)
import { THREE, V, cam, place, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, shake, mat, glow, box, ball, cyl, group, person, pose,
  skyLook, noGround, floor, tree, water, earth, earthCut, forceArrow, aim, orbit, push, dofAt, sparks, glowSprite, splash } from './bkit.js';

export const DURATION = 101.0;
export const CAPTIONS = [];
export const FADES = [[52.8, 53.0, 53.1, 53.3]];

const R = 10;                                           // Earth radius in scene units
const hx = (p) => Math.cos(Math.PI * p);                // position along the tunnel: +1 (Bangladesh) .. -1 (other side), p = 0..1 per one-way trip

function space(makeStage) {
  const scene = makeStage({ shadowSize: 20, sunDir: [-20, 10, 15], sun: 3 }); skyLook(scene, 'night'); noGround(scene);
  const st = new THREE.Group(); for (let i = 0; i < 400; i++) { const a = i * 2.399, z = (i * 0.618) % 1 * 2 - 1, r = Math.sqrt(1 - z * z); const s = ball(0.15 + (i % 3) * 0.08, glow(0xffffff, 0.5 + (i % 4) * 0.12), [Math.cos(a) * r * 150, z * 150, Math.sin(a) * r * 150], 6); s.castShadow = false; st.add(s); }
  scene.add(st); scene.environmentIntensity = 0.6; scene.userData.key.intensity = 3; return scene;
}
// the globe cut open with a glowing tunnel from Bangladesh (top) straight through the centre
function cutGlobe(scene) {
  const g = earthCut(R); g.rotation.y = -0.6; scene.add(g);
  const tunnel = cyl(0.25, 0.25, 2 * R + 0.2, glow(0x111418), [0, 0, 0], 16); scene.add(tunnel);
  const rim = cyl(0.3, 0.3, 2 * R + 0.1, glow(0x6fd3ff, 0.25), [0, 0, 0], 16); scene.add(rim);
  const me = ball(0.35, glow(0xffd23f), [0, R, 0]); scene.add(me); const halo = glowSprite(0xffd23f, 1.6); scene.add(halo);
  return { g, tunnel, rim, me, halo, at(y) { me.position.set(0, y, 0.0); halo.position.copy(me.position); },
    face(c, extra = 0) { g.rotation.y = Math.atan2(c.position.x, c.position.z) + Math.PI * 0.75 + extra; } };
}
function ground(makeStage, look = 'day') {
  const scene = makeStage({ shadowSize: 6 }); skyLook(scene, look); floor(scene, 0x6f9a4a, 200);
  const hole = cyl(1.1, 1.1, 0.04, mat(0x050505, { rough: 1 }), [0, 0.01, 0], 48); hole.castShadow = false; scene.add(hole);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.15, 0.12, 12, 48), mat(0x6b4a2e, { rough: 0.9 })); rim.rotation.x = Math.PI / 2; rim.position.y = 0.05; scene.add(rim);
  for (let i = 0; i < 6; i++) { const tr = tree(3.4, i); tr.position.set(Math.sin(i * 1.7) * 12, 0, -8 - (i % 3) * 5); scene.add(tr); }
  for (let i = 0; i < 5; i++) scene.add(ball(0.3 + (i % 2) * 0.15, mat(0x7a5a3a, { rough: 1 }), [Math.cos(i * 1.3) * 1.9, 0.1, Math.sin(i * 1.3) * 1.9], 10));
  return scene;
}

// 1. a man at the edge of the hole jumps in
function s1({ makeStage }) {
  const scene = ground(makeStage); const man = person({ shirt: 0x2f9e5b }); scene.add(man.root); const c = cam(40);
  return { scene, camera: c, update(t) {
    const J = 4.2;
    if (t < J) { man.root.position.set(0, 0.05, 1.35); man.root.rotation.y = Math.PI; pose(man, t, 'stand', 'crouch', range(t, 3.2, J) * 0.7, { talk: t < 2.5 ? 0.6 : 0, look: [0, 0.3] }); }
    else { const a = t - J; man.root.position.set(0, 0.6 * Math.sin(Math.min(1, a / 0.5) * Math.PI / 2) - 5 * Math.max(0, a - 0.4) ** 2, 1.35 - Math.min(1.35, a * 2.5)); pose(man, t, 'jump'); }
    push(c, t, 6.5, [2.5, 2.6, 5.5], [1.6, 3.6, 3.2], [0, 0.9, 0.9], [0, -0.5, 0]);
    return { bloom: 0.3 };
  } };
}
// 2. the whole planet; the tunnel glows from side to side
function s2({ makeStage }) {
  const scene = space(makeStage); const e = earth(R); scene.add(e);
  const line = cyl(0.12, 0.12, 2 * R * 1.1, glow(0xffd23f), [0, 0, 0], 12); scene.add(line); const c = cam(40);
  return { scene, camera: c, update(t) {
    e.rotation.y = t * 0.08; e.material.opacity = 1; line.scale.y = Math.max(0.001, easeOut(range(t, 1, 4)));
    e.material.transparent = true; e.material.opacity = lerp(1, 0.55, range(t, 1, 3)); e.material.depthWrite = t < 1;
    orbit(c, [0, 0, 0], 48, 0.3 + t * 0.04, 6, t, 0.2);
    return { bloom: 0.8 };
  } };
}
// 3, 4, 5, 6: the trip through the cut-open planet. p = 0..1 of the one-way trip
function trip(from, to, opts = {}) {
  return ({ makeStage }) => {
    const scene = space(makeStage); const G = cutGlobe(scene); const c = cam(40);
    const arr = forceArrow(opts.arrowColor || 0xff4a3d, 1, 0.2); scene.add(arr);
    const trail = []; for (let i = 0; i < 12; i++) { const s = glowSprite(0xffd23f, 0.6); scene.add(s); trail.push(s); }
    return { scene, camera: c, update(t) {
      const T = opts.T || 6; const p = lerp(from, to, opts.ease ? opts.ease(range(t, 0, T)) : range(t, 0, T));
      const y = R * hx(p); G.at(y);
      trail.forEach((s, i) => { const q = Math.max(from, p - (i + 1) * 0.012 * Math.sign(to - from)); s.position.set(0, R * hx(q), 0); s.material.opacity = 0.35 * (1 - i / 12); });
      const vel = Math.sin(Math.PI * p);                     // speed, biggest at the centre
      if (opts.arrow === 'speed') { aim(arr, V(1.2, y, 0), V(0, -Math.sign(to - from), 0)); arr.userData.set(0.3 + vel * 6); }
      else if (opts.arrow === 'pull') { aim(arr, V(1.2, y, 0), V(0, -Math.sign(y || 1), 0)); arr.userData.set(Math.abs(y) / R * 5 + 0.2); }
      else arr.visible = false;
      const cy = opts.follow ? y * 0.7 : 0;
      orbit(c, [0, cy, 0], opts.dist || 40, (opts.ang || 0.9) + t * 0.03, opts.h || 4, t, 0.3);
      G.face(c); return { bloom: 0.9 };
    } };
  };
}
// 7. 42 minutes: a ring clock fills around the globe while the dot makes the trip
function s7({ makeStage }) {
  const scene = space(makeStage); const G = cutGlobe(scene); const c = cam(40); let ring = null;
  return { scene, camera: c, update(t) {
    const p = easeInOut(range(t, 0.3, 5.5)); G.at(R * hx(p));
    if (ring) scene.remove(ring); ring = new THREE.Mesh(new THREE.TorusGeometry(R * 1.35, 0.3, 10, 120, Math.max(0.01, p * Math.PI * 2)), glow(0xffd23f)); ring.rotation.set(0, 0, Math.PI / 2); scene.add(ring);
    orbit(c, [0, 0, 0], 52, 0.2, 2, t, 0.2);
    G.face(c); return { bloom: 0.9 };
  } };
}
// 8. back and forth forever
function s8({ makeStage }) {
  const scene = space(makeStage); const G = cutGlobe(scene); const c = cam(40);
  return { scene, camera: c, update(t) { G.at(R * Math.cos(t * 1.4)); orbit(c, [0, 0, 0], 42, 1.2 + t * 0.05, 5, t, 0.2); G.face(c); return { bloom: 0.9 }; } };
}
// 9. the core is as hot as the Sun's surface
function s9({ makeStage }) {
  const scene = space(makeStage); const G = cutGlobe(scene); const c = cam(40); const heat = glowSprite(0xff9a30, 8); scene.add(heat);
  return { scene, camera: c, update(t) {
    G.at(R * 0.35 * (1 - easeOut(range(t, 0, 4)))); heat.material.opacity = 0.35 + 0.2 * Math.sin(t * 6);
    push(c, t, 8, [16, 6, 22], [7, 2.5, 9], [0, 0, 0]);
    G.face(c); return { bloom: 1.2, exposure: 1.1 };
  } };
}
// 10. the pressure squeezes the tunnel shut
function s10({ makeStage }) {
  const scene = space(makeStage); const G = cutGlobe(scene); const c = cam(40); const molten = cyl(0.3, 0.3, 2 * R, glow(0xff7a20, 0.9), [0, 0, 0], 16); scene.add(molten);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 1, 4.5)); G.tunnel.scale.set(1 - k * 0.99, 1, 1 - k * 0.99); G.rim.scale.set(1 - k * 0.99, 1, 1 - k * 0.99);
    molten.scale.set(Math.max(0.001, k), 1, Math.max(0.001, k)); molten.material.opacity = k; G.at(R * 0.5); G.me.visible = G.halo.visible = k < 0.6;
    orbit(c, [0, 0, 0], 30, 1.0 + t * 0.04, 3, t, 0.2);
    G.face(c); return { bloom: 1.0 };
  } };
}
// 11. air drag: the swings shrink until you stop at the centre
function s11({ makeStage }) {
  const scene = space(makeStage); const G = cutGlobe(scene); const c = cam(40);
  return { scene, camera: c, update(t) { G.at(R * Math.cos(t * 2.2) * Math.exp(-t * 0.45)); orbit(c, [0, 0, 0], 40, 0.7 - t * 0.04, 4, t, 0.2); G.face(c); return { bloom: 0.9 }; } };
}
// 12. the planet spins: the dot drifts sideways and scrapes the wall (sparks)
function s12({ makeStage }) {
  const scene = space(makeStage); const G = cutGlobe(scene); const c = cam(40); const sp = sparks(120, { speed: 1.5, spread: 1.8, gravity: 0, life: 0.6, size: 0.12, seed: 4, color: [1, 0.7, 0.3], dir: V(-1, 0, 0) }); scene.add(sp);
  const wide = cyl(0.9, 0.9, 2 * R, glow(0x6fd3ff, 0.12), [0, 0, 0], 24); scene.add(wide);
  return { scene, camera: c, update(t) {
    const p = range(t, 0, 7) * 0.45; const y = R * hx(p); const drift = Math.min(0.8, p * 4);
    G.me.position.set(drift, y, 0); G.halo.position.copy(G.me.position);
    sp.position.set(0.85, y, 0); sp.update(drift >= 0.8 ? (t % 0.6) : -1);
    orbit(c, [0, y * 0.8, 0], 16, 0.2 + t * 0.03, 2, t, 0.3);
    G.face(c); return { bloom: 1.0 };
  } };
}
// 13. Bangladesh and its opposite point: the Pacific Ocean
function s13({ makeStage }) {
  const scene = space(makeStage); const e = earth(R); scene.add(e); const c = cam(40);
  const bd = ball(0.45, glow(0x34d058), [0, R * 1.01, 0]); const op = ball(0.45, glow(0x4fb3ff), [0, -R * 1.01, 0]); e.add(bd, op);
  const line = cyl(0.08, 0.08, 2 * R * 1.02, glow(0xffd23f, 0.8), [0, 0, 0], 8); e.add(line);
  e.material.transparent = true; e.material.opacity = 0.75;
  return { scene, camera: c, update(t) {
    e.rotation.z = lerp(0.3, 1.25, easeInOut(range(t, 0, 7))); e.rotation.y = t * 0.05;
    const s = 1 + 0.25 * Math.sin(t * 5); bd.scale.setScalar(s); op.scale.setScalar(s);
    orbit(c, [0, 0, 0], 40, 0.2, 0, t, 0.2);
    return { bloom: 0.9 };
  } };
}
// 14. popping out in the middle of the ocean
function s14({ makeStage }) {
  const scene = makeStage({ shadowSize: 6 }); skyLook(scene, 'sea'); noGround(scene);
  const w = water(80, 0x0f5fa8); scene.add(w); const man = person({ shirt: 0x2f9e5b }); scene.add(man.root); const sp = splash(160, 3); scene.add(sp); const c = cam(40);
  return { scene, camera: c, update(t) {
    w.userData.update(t, 0.08); const k = easeOut(range(t, 0.6, 1.6));
    man.root.position.set(0, lerp(-1.9, -0.9, k) + Math.sin(t * 2) * 0.05, 0); pose(man, t, 'armsUp', 'scared', range(t, 2.5, 3.5), { look: [Math.sin(t * 1.5) * 0.6, 0] });
    sp.position.set(0, 0.05, 0); sp.update(t - 0.6);
    orbit(c, [0, 0.5, 0], 6.5, 0.3 + t * 0.06, 0.6, t);
    return { bloom: 0.5 };
  } };
}
// 15. back home at the edge of the hole, a shrug, the camera rises
function s15({ makeStage }) {
  const scene = ground(makeStage, 'dusk'); const man = person({ shirt: 0x2f9e5b }); man.root.position.set(1.6, 0, 1.2); man.root.rotation.y = 0.5; scene.add(man.root); const c = cam(40);
  return { scene, camera: c, update(t) {
    pose(man, t, 'stand', 'shrug', range(t, 0.8, 1.8), { talk: 0.6 });
    const k = easeInOut(range(t, 2, 7));
    place(c, [lerp(3.5, 6, k), lerp(1.7, 9, k), lerp(5.5, 9, k)], [0.8, lerp(1.2, 0, k), 0.6]);
    return { bloom: 0.4 };
  } };
}

export const SHOTS = [
  { start: 0, end: 6.5, build: s1 }, { start: 6.5, end: 12.5, build: s2 },
  { start: 12.5, end: 20, build: trip(0, 0.35, { T: 7.5, ease: easeIn, arrow: 'pull', arrowColor: 0xffd23f, dist: 44, ang: 0.9 }) },
  { start: 20, end: 27, build: trip(0.38, 0.55, { T: 7, arrow: 'speed', dist: 26, ang: 1.1, h: 2 }) },
  { start: 27, end: 34, build: trip(0.55, 0.9, { T: 7, ease: easeOut, arrow: 'pull', arrowColor: 0xffd23f, dist: 44, ang: 1.3 }) },
  { start: 34, end: 40, build: trip(0.9, 1, { T: 3, ease: easeOut, dist: 20, ang: 0.8, follow: true, h: -2 }) },
  { start: 40, end: 46, build: s7 }, { start: 46, end: 53, build: s8 }, { start: 53, end: 61, build: s9 }, { start: 61, end: 67, build: s10 },
  { start: 67, end: 74, build: s11 }, { start: 74, end: 81, build: s12 }, { start: 81, end: 88, build: s13 }, { start: 88, end: 94, build: s14 },
  { start: 94, end: DURATION + 1, build: s15 },
];
