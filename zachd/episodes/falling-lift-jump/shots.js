// ছিঁড়ে পড়া লিফটে শেষ মুহূর্তে লাফ দিলে কি বাঁচা যায়? (written by Claude)
import { THREE, V, cam, place, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, shake, mat, glow, box, ball, cyl, group, person, pose,
  skyLook, floor, building, forceArrow, aim, orbit, push, dofAt, sparks, glowSprite } from './bkit.js';

export const DURATION = 103.0;
export const CAPTIONS = [];
export const FADES = [[57.8, 58.0, 58.1, 58.3], [86.8, 87.0, 87.1, 87.3]];

const TOP = 27;                       // cabin floor height on the 10th floor (m)
const G = 9.8;
const fallY = (t) => Math.max(0, TOP - 0.5 * G * t * t);   // t = seconds since the cable snapped

// the lift shaft in a glass tower, the cabin, its cables and a man inside
function world(makeStage, { look = 'day', cables = 1 } = {}) {
  const scene = makeStage({ shadowSize: 10 }); skyLook(scene, look);
  floor(scene, 0x9aa0a6, 200);
  const frame = mat(0x5a6470, { rough: 0.4, metal: 0.7 });
  for (const x of [-1.1, 1.1]) for (const z of [-1.1, 1.1]) scene.add(box(0.12, TOP + 6, 0.12, frame, [x, (TOP + 6) / 2, z]));
  for (let y = 0; y <= TOP + 3; y += 3) { scene.add(box(2.3, 0.1, 0.12, frame, [0, y, 1.1])); scene.add(box(2.3, 0.1, 0.12, frame, [0, y, -1.1])); scene.add(box(0.12, 0.1, 2.3, frame, [1.1, y, 0])); scene.add(box(0.12, 0.1, 2.3, frame, [-1.1, y, 0])); }
  scene.add(box(2.4, 0.3, 2.4, frame, [0, TOP + 6, 0]));
  const bg = building(10, 36, 6, 0xb9c4cf, 3); bg.position.set(0, 0, -5); scene.add(bg);
  const rails = [-0.95, 0.95].map(x => { const r = box(0.06, TOP + 6, 0.1, mat(0x9ea6ae, { rough: 0.3, metal: 1 }), [x, (TOP + 6) / 2, 0]); scene.add(r); return r; });
  // cabin, open at the front
  const cab = new THREE.Group(); const wall = mat(0xd7c39a, { rough: 0.5, metal: 0.3 });
  cab.add(box(1.7, 0.1, 1.7, mat(0x6b6f76, { rough: 0.6 }), [0, 0.05, 0]));
  cab.add(box(1.7, 0.1, 1.7, wall, [0, 2.35, 0]));
  cab.add(box(1.7, 2.4, 0.06, wall, [0, 1.2, -0.82])); cab.add(box(0.06, 2.4, 1.7, wall, [0.82, 1.2, 0])); cab.add(box(0.06, 2.4, 1.7, wall, [-0.82, 1.2, 0]));
  const lamp = box(0.8, 0.03, 0.3, glow(0xfff4d8), [0, 2.29, 0]); cab.add(lamp);
  const inLight = new THREE.PointLight(0xfff0d0, 2.5, 4); inLight.position.set(0, 1.9, 0.75); cab.add(inLight);
  const brakes = [-0.86, 0.86].map(x => { const b = box(0.12, 0.3, 0.2, mat(0xd6b020, { rough: 0.4, metal: 0.6 }), [x, 0.3, 0]); cab.add(b); return b; });
  scene.add(cab);
  const man = person({ shirt: 0x3a7bd5 }); cab.add(man.root); man.root.position.set(0, 0.1, 0.1);
  const cbl = []; for (let i = 0; i < cables; i++) { const c = cyl(0.018, 0.018, 1, mat(0x2a2a2e, { rough: 0.4, metal: 1 }), [0, 0, 0], 8); scene.add(c); cbl.push(c); }
  const setCables = (yCab, snapped = 0) => cbl.forEach((c, i) => {
    const x = (i - (cables - 1) / 2) * 0.18, top = TOP + 6, bot = yCab + 2.4;
    const cut = i < snapped; const lo = cut ? Math.max(bot, top - 3) : bot;
    c.scale.y = Math.max(0.01, top - lo); c.position.set(x, (top + lo) / 2, 0);
  });
  return { scene, cab, man, lamp, inLight, brakes, rails, setCables };
}
const snapFx = (scene) => { const s = sparks(120, { speed: 3, spread: 1.6, gravity: -8, life: 0.9, size: 0.03, seed: 2, color: [1, 0.75, 0.3], dir: V(0, -1, 0) }); scene.add(s); return s; };
const speedLines = (scene, n = 40) => { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const m = box(0.02, 1.5 + (i % 5) * 0.4, 0.02, glow(0xffffff, 0.35), [Math.sin(i * 7.1) * 1.8, 0, Math.cos(i * 3.3) * 1.8 + 1.5]); g.add(m); } scene.add(g); return g; };

// 1. outside: the lift waits on the 10th floor, the cable snaps
function s1({ makeStage }) {
  const W = world(makeStage); const sp = snapFx(W.scene); const c = cam(40); const TS = 4.2;
  return { scene: W.scene, camera: c, update(t) {
    const f = Math.max(0, t - TS); const y = fallY(f * 0.35);
    W.cab.position.y = y; W.setCables(y, t > TS ? 1 : 0);
    pose(W.man, t, 'stand', 'scared', range(t, TS, TS + 0.6), { look: [0, -0.2] });
    sp.position.set(0, TOP + 5, 0); sp.update(t - TS);
    const k = easeInOut(range(t, 0, 4));
    place(c, [lerp(3, 4.5, k) + shake(t)[0], lerp(8, TOP + 2.2, k), lerp(14, 7.5, k)], [0, lerp(6, y + 1.5, k), 0]);
    return { bloom: 0.5 };
  } };
}
// 2. inside the falling cabin: red alarm light, shaking
function s2({ makeStage }) {
  const W = world(makeStage); const lines = speedLines(W.scene); const c = cam(44);
  return { scene: W.scene, camera: c, update(t) {
    const y = fallY(0.6 + t * 0.18); W.cab.position.y = y; W.setCables(y, 1);
    W.inLight.color.set(Math.sin(t * 14) > 0 ? 0xff3020 : 0xffe0c0); W.lamp.material.color.set(Math.sin(t * 14) > 0 ? 0xff3020 : 0xfff4d8);
    pose(W.man, t, 'scared', null, 0, { talk: 0.3, look: [Math.sin(t * 3) * 0.3, -0.3] });
    lines.position.y = y + ((t * 30) % 6) - 0;
    const s = shake(t * 3, 4);
    place(c, [0.5 + s[0] * 4, y + 1.6 + s[1] * 4, 2.6], [0, y + 1.45, 0]);
    return { dof: dofAt(c, [0, y + 1.5, 0.1]), bloom: 0.5 };
  } };
}
// 3. the myth: "jump at the last moment" (man crouches, ready)
function s3({ makeStage }) {
  const W = world(makeStage); const c = cam(40);
  const up = forceArrow(0xffd23f, 1, 0.08); W.scene.add(up);
  return { scene: W.scene, camera: c, update(t) {
    const y = 6; W.cab.position.y = y; W.setCables(y, 1);
    const k = range(t, 1.5, 3.5), j = range(t, 4.5, 5.2);
    pose(W.man, t, j > 0 ? 'jump' : 'stand', j > 0 ? null : 'crouch', k, { talk: t < 1.5 ? 0.6 : 0 });
    W.man.root.position.y = 0.1 + Math.sin(Math.PI * j) * 0.45;
    aim(up, V(0.5, y + 0.4, 0.5), V(0, 1, 0)); up.userData.set(0.9 * easeOut(range(t, 4.4, 5.2))); up.visible = t > 4.4;
    push(c, t, 7, [2.8, y + 1.5, 4.5], [1.8, y + 1.2, 3.2], [0, y + 1.1, 0]);
    return { dof: dofAt(c, [0, y + 1.1, 0.1]), bloom: 0.5 };
  } };
}
// 4. "let's check": a slow orbit around the tower
function s4({ makeStage }) {
  const W = world(makeStage, { look: 'dusk' }); const c = cam(40);
  return { scene: W.scene, camera: c, update(t) {
    W.cab.position.y = TOP; W.setCables(TOP, 0); pose(W.man, t, 'point', null, 0, { talk: 0.6 });
    orbit(c, [0, TOP - 2, 0], 13, 0.4 + t * 0.12, 2, t);
    return { bloom: 0.4 };
  } };
}
// 5. the speed: 90 km/h at the bottom (growing red arrow, streaks)
function s5({ makeStage }) {
  const W = world(makeStage); const arr = forceArrow(0xff4a3d, 1, 0.16); W.scene.add(arr); const c = cam(40);
  return { scene: W.scene, camera: c, update(t) {
    const f = Math.min(2.45, t * 0.33); const y = fallY(f); W.cab.position.y = y; W.setCables(y, 1);
    pose(W.man, t, 'scared');
    const v = G * f / 24.3;                                     // 0..1 of the final speed
    aim(arr, V(1.7, y + 2.2, 0.6), V(0, -1, 0)); arr.userData.set(0.3 + v * 3);
    place(c, [5.5 + shake(t)[0], y + 1.2, 6.5], [0.5, y + 0.6, 0]);
    return { bloom: 0.7 };
  } };
}
// 6. you fall together with the lift: two equal arrows
function s6({ makeStage }) {
  const W = world(makeStage); const a1 = forceArrow(0xff4a3d, 2, 0.12), a2 = forceArrow(0xff4a3d, 2, 0.12); W.scene.add(a1, a2); const c = cam(40);
  return { scene: W.scene, camera: c, update(t) {
    const y = 14 + Math.sin(t) * 0.05; W.cab.position.y = y; W.setCables(y, 1);
    pose(W.man, t, 'scared'); W.man.root.position.y = 0.16;
    aim(a1, V(1.2, y + 2.3, 0.5), V(0, -1, 0)); a1.userData.set(2 * easeOut(range(t, 0.5, 1.5)));
    aim(a2, V(0.25, y + 2.0, 0.6), V(0, -1, 0)); a2.userData.set(1.6 * easeOut(range(t, 1.8, 2.8))); a2.visible = t > 1.8;
    orbit(c, [0.3, y + 1.2, 0], 6.5, 0.5 - t * 0.04, 0.6, t);
    return { bloom: 0.7 };
  } };
}
// 7. a real jump on the ground: only ~10-12 km/h upward
function s7({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 }); skyLook(scene, 'day'); floor(scene, 0x8c9a6a, 100);
  const man = person({ shirt: 0x3a7bd5 }); scene.add(man.root);
  const up = forceArrow(0xffd23f, 1, 0.08); scene.add(up); const c = cam(40);
  return { scene, camera: c, update(t) {
    const T = (t % 3.2), k = range(T, 0.8, 1.1), air = T > 1.1 && T < 1.75 ? Math.sin((T - 1.1) / 0.65 * Math.PI) : 0;
    pose(man, t, T < 1.1 ? 'crouch' : 'jump', T < 1.1 ? null : 'stand', T < 1.1 ? 0 : range(T, 1.6, 1.9));
    if (T < 0.8) pose(man, t, 'stand', 'crouch', range(T, 0.2, 0.8));
    man.root.position.y = air * 0.5;
    aim(up, V(0.6, 0.3, 0), V(0, 1, 0)); up.userData.set(0.75 * air + 0.001); up.visible = air > 0.05;
    orbit(c, [0, 1.0, 0], 5.5, 0.6, 0.3, t);
    return { bloom: 0.5 };
  } };
}
// 8. 90 minus 12: the big red arrow hardly shrinks
function s8({ makeStage }) {
  const W = world(makeStage); const down = forceArrow(0xff4a3d, 1, 0.16), up = forceArrow(0xffd23f, 1, 0.1); W.scene.add(down, up); const c = cam(40);
  return { scene: W.scene, camera: c, update(t) {
    const y = 8; W.cab.position.y = y; W.setCables(y, 1); pose(W.man, t, 'jump', 'stand', 0.5); W.man.root.position.y = 0.4;
    const L = 3 - 0.4 * easeInOut(range(t, 2.5, 4));
    aim(down, V(1.7, y + 3.2, 0.6), V(0, -1, 0)); down.userData.set(L);
    aim(up, V(2.2, y - 0.2, 0.6), V(0, 1, 0)); up.userData.set(0.4 * easeOut(range(t, 0.8, 1.8)) + 0.001); up.visible = t > 0.8;
    place(c, [6 + shake(t)[0], y + 1.6, 6.8], [1.2, y + 1.3, 0]);
    return { bloom: 0.7 };
  } };
}
// 9. the crash at the bottom
function s9({ makeStage }) {
  const W = world(makeStage); const dust = sparks(200, { speed: 4, spread: 2, gravity: -5, life: 1.6, size: 0.05, seed: 6, color: [0.7, 0.66, 0.6], dir: V(0, 1, 0) }); W.scene.add(dust);
  const flash = glowSprite(0xffffff, 1); W.scene.add(flash); const c = cam(42); const TI = 2.4;
  return { scene: W.scene, camera: c, update(t) {
    const y = t < TI ? 6 * (1 - (t / TI) ** 2) : 0; W.cab.position.y = y; W.setCables(y, 1);
    W.cab.scale.y = t < TI ? 1 : lerp(0.82, 1, easeOut(range(t, TI, TI + 0.5)));
    pose(W.man, t, 'scared');
    dust.position.set(0, 0.1, 0); dust.update(t - TI);
    flash.position.set(0, 0.5, 1.2); flash.scale.setScalar(4); flash.material.opacity = t > TI ? Math.max(0, 1 - (t - TI) * 3) * 0.8 : 0;
    const s = shake(t * 4, t > TI ? Math.max(0, 6 - (t - TI) * 6) : 0.5);
    place(c, [4 + s[0] * 3, 1.5 + s[1] * 3, 7], [0, 1.0, 0]);
    return { bloom: 0.6 };
  } };
}
// 10. weightless: the man floats, his feet can't push
function s10({ makeStage }) {
  const W = world(makeStage); const lines = speedLines(W.scene); const c = cam(44);
  return { scene: W.scene, camera: c, update(t) {
    const y = 12; W.cab.position.y = y; W.setCables(y, 1);
    W.man.root.position.y = 0.35 + Math.sin(t * 1.3) * 0.12; W.man.root.rotation.z = Math.sin(t * 0.7) * 0.15;
    pose(W.man, t, 'fall', 'jump', Math.sin(t * 1.1) * 0.5 + 0.5);
    lines.position.y = y + ((t * 30) % 6);
    orbit(c, [0, y + 1.2, 0], 3.6, Math.sin(t * 0.3) * 0.5, 0.2, t);
    return { dof: dofAt(c, [0, y + 1.2, 0.1]), bloom: 0.5 };
  } };
}
// 11. under 2.5 seconds: a glowing ring timer empties beside the falling cabin
function s11({ makeStage }) {
  const W = world(makeStage, { look: 'dusk' }); const c = cam(40);
  const ringBg = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.07, 12, 80), glow(0x334455, 0.6)); W.scene.add(ringBg);
  let ring = null;
  return { scene: W.scene, camera: c, update(t) {
    const f = (t % 4) * 0.62; const y = fallY(Math.min(2.47, f)); W.cab.position.y = y; W.setCables(y, 1);
    pose(W.man, t, 'scared');
    const left = 1 - Math.min(1, f / 2.47);
    if (ring) W.scene.remove(ring);
    ring = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.09, 12, 80, Math.max(0.01, left * Math.PI * 2)), glow(left > 0.3 ? 0xffd23f : 0xff4a3d)); W.scene.add(ring);
    for (const r of [ring, ringBg]) { r.position.set(2.6, y + 1.3, 0.8); r.rotation.set(0, -0.35, Math.PI / 2); }
    place(c, [6.5 + shake(t)[0], y + 1.4, 7.5], [1.3, y + 1.2, 0]);
    return { bloom: 0.8 };
  } };
}
// 12. the better way: lie flat on the floor
function s12({ makeStage }) {
  const W = world(makeStage); const c = cam(42);
  return { scene: W.scene, camera: c, update(t) {
    const y = 10; W.cab.position.y = y; W.setCables(y, 1);
    const k = easeInOut(range(t, 0.8, 3));
    W.man.root.rotation.x = -Math.PI / 2 * k; W.man.root.position.set(0, 0.1 + 0.12 * k, 0.65 * k);
    pose(W.man, t, 'stand', { lSh: [-0.2, 0, 0.5], rSh: [-0.2, 0, -0.5], lHip: [0, 0, 0.12], rHip: [0, 0, -0.12] }, k);
    push(c, t, 6, [1.2, y + 3.3, 2.6], [0.6, y + 3.0, 1.6], [0, y + 0.3, 0.1]);
    return { bloom: 0.4 };
  } };
}
// 13. the shock spreads over the whole body (expanding glow)
function s13({ makeStage }) {
  const W = world(makeStage); const c = cam(42);
  const spread = new THREE.Mesh(new THREE.CircleGeometry(1, 48), glow(0xff7040, 0.5)); spread.rotation.x = -Math.PI / 2; W.cab.add(spread);
  return { scene: W.scene, camera: c, update(t) {
    const y = 0; W.cab.position.y = y; W.setCables(y, 1);
    W.man.root.rotation.x = -Math.PI / 2; W.man.root.position.set(0, 0.22, 0.65);
    pose(W.man, t, { lSh: [-0.2, 0, 0.5], rSh: [-0.2, 0, -0.5], lHip: [0, 0, 0.12], rHip: [0, 0, -0.12] });
    const p = (t % 2.2) / 2.2; spread.position.set(0, 0.12, -0.1); spread.scale.set(0.2 + p * 0.55, 0.2 + p * 1.0, 1); spread.material.opacity = 0.6 * (1 - p);
    orbit(c, [0, 0.4, 0], 3.2, 0.3 + t * 0.05, 2.4, t);
    return { bloom: 0.8 };
  } };
}
// 14. emergency brakes grip the rails: sparks, the cabin stops
function s14({ makeStage }) {
  const W = world(makeStage); const sp = [0, 1].map(i => { const s = sparks(90, { speed: 2.2, spread: 1.2, gravity: -6, life: 0.6, size: 0.025, seed: 3 + i, color: [1, 0.7, 0.25], dir: V(0, 1, 0) }); W.scene.add(s); return s; });
  const c = cam(40); const TB = 2.2;
  return { scene: W.scene, camera: c, update(t) {
    const yb = 18; let y;
    if (t < TB) y = yb + 4 - 4 * (t / TB) ** 2 * 0.8 - (t / TB) * 0.8; else y = yb - Math.min(0.8, 0.8 * easeOut(range(t, TB, TB + 1.2)));
    W.cab.position.y = y; W.setCables(y, 1);
    W.brakes.forEach((b, i) => { b.position.x = (i ? 1 : -1) * lerp(0.86, 0.93, range(t, TB - 0.2, TB)); b.material.emissive?.set(t > TB && t < TB + 1.3 ? 0xff6a20 : 0x000000); b.material.emissiveIntensity = 0.8; });
    sp.forEach((s, i) => { s.position.set(i ? 0.95 : -0.95, y + 0.3, 0); s.update(t > TB && t < TB + 1.3 ? ((t - TB) % 0.6) : -1); });
    pose(W.man, t, 'scared', 'stand', range(t, TB + 1.5, TB + 2.5));
    place(c, [3.2 + shake(t)[0], y + 0.8, 3.8], [0.5, y + 0.5, 0]);
    return { bloom: 0.7 };
  } };
}
// 15. many thick cables: one snaps, the rest hold. The man relaxes and waves.
function s15({ makeStage }) {
  const W = world(makeStage, { cables: 5 }); const sp = snapFx(W.scene); const c = cam(40);
  return { scene: W.scene, camera: c, update(t) {
    const y = TOP - 6 + Math.sin(Math.max(0, t - 1.5) * 6) * 0.05 * Math.exp(-Math.max(0, t - 1.5)); W.cab.position.y = y;
    W.setCables(y, t > 1.5 ? 1 : 0); sp.position.set(-0.36, TOP + 3, 0); sp.update(t - 1.5);
    pose(W.man, t, 'stand', 'point', range(t, 3, 4), { talk: 0.5 });
    orbit(c, [0, y + 3.5, 0], lerp(8, 12, easeInOut(range(t, 0, 8))), 0.5 + t * 0.03, lerp(0.5, 2.5, easeInOut(range(t, 0, 8))), t);
    return { bloom: 0.5 };
  } };
}

export const SHOTS = [
  { start: 0, end: 6.5, build: s1 }, { start: 6.5, end: 12, build: s2 }, { start: 12, end: 19, build: s3 }, { start: 19, end: 23, build: s4 },
  { start: 23, end: 31, build: s5 }, { start: 31, end: 37, build: s6 }, { start: 37, end: 45, build: s7 }, { start: 45, end: 52, build: s8 },
  { start: 52, end: 58, build: s9 }, { start: 58, end: 66, build: s10 }, { start: 66, end: 74, build: s11 }, { start: 74, end: 80, build: s12 },
  { start: 80, end: 87, build: s13 }, { start: 87, end: 95, build: s14 }, { start: 95, end: DURATION + 1, build: s15 },
];
