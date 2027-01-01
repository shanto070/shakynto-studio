// চলন্ত গাড়িতে বাজ পড়লে ভেতরের মানুষের কী হয়? (written by Claude)
import { THREE, V, cam, place, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, shake, mat, glow, box, ball, cyl, group, person, pose,
  skyLook, floor, road, tree, car, lightning, forceArrow, aim, orbit, push, dofAt, sparks, glowSprite } from './bkit.js';

export const DURATION = 102.0;
export const CAPTIONS = [];
export const FADES = [[20.8, 21.0, 21.1, 21.3], [72.8, 73.0, 73.1, 73.3]];

function rain(scene, n = 500, area = 16) {
  const g = new THREE.Group(); const m = glow(0xaac4ff, 0.35);
  for (let i = 0; i < n; i++) { const d = box(0.01, 0.45, 0.01, m, [((i * 97) % 100) / 100 * area - area / 2, ((i * 57) % 100) / 100 * 10, ((i * 31) % 100) / 100 * area - area / 2]); d.castShadow = false; g.add(d); }
  scene.add(g); g.userData.update = (t, z = 0) => { g.children.forEach((d, i) => { d.position.y = 10 - ((t * 14 + i * 0.37) % 10); }); g.position.z = z; };
  return g;
}
function storm(makeStage, { fieldOnly = false } = {}) {
  const scene = makeStage({ shadowSize: 8 }); skyLook(scene, 'storm');
  floor(scene, 0x3c4a34, 300); if (!fieldOnly) road(scene, 240);
  for (let i = 0; i < 14; i++) { const tr = tree(3.5, i); tr.position.set(i % 2 ? 14 : -14, 0, -100 + i * 15); scene.add(tr); }
  const r = rain(scene); const flash = new THREE.PointLight(0xcfe0ff, 0, 60); scene.add(flash);
  return { scene, r, flash };
}
// a car with a driver sitting inside; side window can be removed to look in
function carWithDriver(scene, { color = 0x2f6fd6, openSide = false, roof = true } = {}) {
  const c = car(color); scene.add(c);
  const man = person({ shirt: 0xe4572e }); man.root.scale.setScalar(0.82); man.root.position.set(0.35, 0.36, -0.15); c.add(man.root);
  pose(man, 0, 'sit');
  if (openSide) c.children.filter(o => o.position.y > 1.0 && !o.material.isMeshBasicMaterial).forEach(o => { if (Math.abs(o.position.x) > 0.7 || Math.abs(o.position.z) > 0.8) o.visible = false; else { o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0.15; o.material.depthWrite = false; o.castShadow = false; } });
  if (!roof) c.children.filter(o => o.position.y > 1.0).forEach(o => o.visible = false);
  return { c, man };
}
// points that run over the car's shell: roof -> sides -> down to the ground near the tyres
function shellPath(i, k) {
  const side = i % 2 ? 1 : -1, zz = ((i * 37) % 10) / 10 * 3.2 - 1.6;
  if (k < 0.35) { const a = k / 0.35; return V(side * 0.8 * a, 1.48 - 0.05 * a, zz * a * 0.6); }
  if (k < 0.8) { const a = (k - 0.35) / 0.45; return V(side * (0.82 + 0.1 * a), 1.43 - 1.0 * a, zz * 0.6 + (zz > 0 ? 1.35 - zz * 0.6 : -1.35 - zz * 0.6) * a); }
  const a = (k - 0.8) / 0.2; return V(side * 0.92, 0.43 - 0.43 * a, zz > 0 ? 1.35 : -1.35);
}
function current(scene, n = 40) {
  const g = new THREE.Group(); for (let i = 0; i < n; i++) { const s = glowSprite(0xbfe0ff, 0.28); g.add(s); } scene.add(g);
  g.userData.update = (t, on = 1) => g.children.forEach((s, i) => { const k = ((t * 0.55 + i / n) % 1); s.position.copy(shellPath(i, k)); s.material.opacity = on; });
  return g;
}
const boltFlash = (f, t, T) => { const a = t > T ? Math.max(0, 1 - (t - T) * 2.5) : 0; f.intensity = 400 * a; return a; };

// 1. storm night, the car drives, a bolt strikes the roof
function s1({ makeStage }) {
  const S = storm(makeStage); const { c } = carWithDriver(S.scene); const c0 = cam(40); const TB = 4.0;
  const bolt = lightning(V(0, 40, 0), V(0, 1.5, 0), 3, 0.08); S.scene.add(bolt);
  return { scene: S.scene, camera: c0, update(t) {
    const z = t * 8; c.position.z = z; S.r.userData.update(t, z);
    bolt.position.z = z; const a = boltFlash(S.flash, t, TB); bolt.visible = a > 0.2 && Math.sin(t * 40) > -0.3; S.flash.position.set(0, 8, z);
    place(c0, [7 + shake(t * 2, a * 6)[0], 3.0, z + 14], [0, 1.5, z + 1]);
    return { bloom: 0.9, exposure: 1 + a * 1.5 };
  } };
}
// 2. the raw power: a huge bolt, the camera circles it
function s2({ makeStage }) {
  const S = storm(makeStage); const { c } = carWithDriver(S.scene); const c0 = cam(40);
  const bolts = [1, 2, 3].map(s => { const b = lightning(V(0, 60, 0), V(0, 1.5, 0), s + 10, 0.1); S.scene.add(b); return b; });
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); bolts.forEach((b, i) => b.visible = Math.floor(t * 12) % 3 === i); S.flash.intensity = 250 + Math.sin(t * 30) * 80; S.flash.position.set(0, 10, 0);
    orbit(c0, [0, lerp(3, 14, easeInOut(range(t, 0, 8))), 0], 14, t * 0.25, 0, t, 2);
    return { bloom: 1.0, exposure: 1.4 };
  } };
}
// 3. a man in an open field: the current passes through his body (glowing outline)
function s3({ makeStage }) {
  const S = storm(makeStage, { fieldOnly: true }); const man = person({ shirt: 0x7a7a7a }); S.scene.add(man.root); const c0 = cam(40); const TB = 2.5;
  const bolt = lightning(V(0.5, 50, 0), V(0, 1.85, 0), 5, 0.07); S.scene.add(bolt);
  const ghost = person({ shirt: 0x7a7a7a }); ghost.root.traverse(o => { if (o.isMesh) { o.material = glow(0x9fd0ff, 0.45); o.castShadow = false; } }); ghost.root.scale.setScalar(1.03); S.scene.add(ghost.root);
  const down = forceArrow(0x9fd0ff, 1.6, 0.06); S.scene.add(down);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); pose(man, t, 'stand', 'scared', range(t, 0, 1)); pose(ghost, t, 'stand', 'scared', range(t, 0, 1));
    const a = boltFlash(S.flash, t, TB); S.flash.position.set(0, 6, 2); bolt.visible = a > 0.2; ghost.root.visible = t > TB && t < TB + 2.5;
    aim(down, V(0, 1.7, 0.3), V(0, -1, 0)); down.userData.set(1.6 * easeOut(range(t, TB + 0.2, TB + 1.6))); down.visible = t > TB && t < TB + 3;
    push(c0, t, 6.5, [4.5, 2.0, 10], [3.2, 1.6, 7], [0, 1.6, 0]);
    return { bloom: 0.9, exposure: 1 + a };
  } };
}
// 4. inside the car: the driver is fine
function s4({ makeStage }) {
  const S = storm(makeStage); const { c, man } = carWithDriver(S.scene, { openSide: true }); const c0 = cam(44);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); pose(man, t, 'sit', { ...{ lSh: [-0.9, 0, 0.2], rSh: [-1.6, 0.3, -0.3], lEl: [-0.8, 0, 0], rEl: [-0.6, 0, 0], lHip: [-1.55, 0, 0.08], rHip: [-1.55, 0, -0.08], lKn: [1.55, 0, 0], rKn: [1.55, 0, 0], drop: -0.44 } }, range(t, 1.5, 2.5), { talk: 0.6, look: [0.8, 0] });
    push(c0, t, 5, [4.2, 1.9, 1.8], [3.2, 1.6, 0.9], [0.3, 1.0, -0.1]);
    return { dof: dofAt(c0, [0.35, 1.0, -0.1]), bloom: 0.4 };
  } };
}
// 5. the tyre myth: a red cross over the tyre
function s5({ makeStage }) {
  const S = storm(makeStage); const { c } = carWithDriver(S.scene); const c0 = cam(38);
  const x = group(box(0.08, 1.0, 0.04, glow(0xff3b30), [0, 0, 0]), box(0.08, 1.0, 0.04, glow(0xff3b30), [0, 0, 0])); x.children[0].rotation.z = 0.8; x.children[1].rotation.z = -0.8; S.scene.add(x);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); const k = easeOut(range(t, 3.2, 3.8)); x.scale.setScalar(Math.max(0.001, k)); x.position.set(1.15, 0.38, 1.35); x.rotation.y = Math.PI / 2;
    push(c0, t, 7, [5.5, 1.0, 5.0], [3.8, 0.7, 3.2], [0.9, 0.45, 1.35]);
    return { dof: dofAt(c0, [0.9, 0.38, 1.35]), bloom: 0.7 };
  } };
}
// 6. kilometres of air vs inches of rubber: pull up from the tyre to the clouds along the bolt
function s6({ makeStage }) {
  const S = storm(makeStage); const { c } = carWithDriver(S.scene); const c0 = cam(40);
  const bolt = lightning(V(0, 120, 0), V(0, 1.5, 0), 9, 0.25); S.scene.add(bolt);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); bolt.visible = Math.sin(t * 25) > -0.5; S.flash.intensity = 200; S.flash.position.set(0, 10, 3);
    const k = easeInOut(range(t, 0, 8));
    place(c0, [lerp(3, 60, k), lerp(0.6, 55, k), lerp(3, 80, k)], [0, lerp(0.5, 50, k), 0]);
    return { bloom: 0.9, exposure: 1.3 };
  } };
}
// 7. the metal body: it shines as the camera slides along it
function s7({ makeStage }) {
  const S = storm(makeStage); const { c } = carWithDriver(S.scene, { color: 0x9aa4b0 }); const c0 = cam(40);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); const b = c.userData.body; b.emissive.set(0x5aa0ff); b.emissiveIntensity = 0.25 + 0.25 * Math.sin(t * 4);
    orbit(c0, [0, 0.8, 0], 10, -0.6 + t * 0.25, 1.5, t);
    return { bloom: 0.8 };
  } };
}
// 8. the easiest path: current dots run over the shell
function s8({ makeStage }) {
  const S = storm(makeStage); const { c } = carWithDriver(S.scene, { color: 0x9aa4b0 }); const cur = current(S.scene, 50); const c0 = cam(40);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); cur.userData.update(t, clamp(t - 0.5));
    orbit(c0, [0, 0.8, 0], 11, 0.9 + t * 0.08, 3.5, t);
    return { bloom: 1.0 };
  } };
}
// 9. from the roof, around the outside: a bolt hits, the current flows down the sides
function s9({ makeStage }) {
  const S = storm(makeStage); const { c } = carWithDriver(S.scene, { color: 0x9aa4b0 }); const cur = current(S.scene, 80); const c0 = cam(40);
  const bolt = lightning(V(0, 30, 0), V(0, 1.5, 0), 21, 0.06); S.scene.add(bolt);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); bolt.visible = (t % 2.5) < 0.5; cur.userData.update(t * 1.4, 1); S.flash.intensity = bolt.visible ? 200 : 0; S.flash.position.set(0, 6, 2);
    orbit(c0, [0, 1.5, 0], 13, -0.5 - t * 0.08, 2.5, t);
    return { bloom: 1.0 };
  } };
}
// 10. little arcs jump from the body to the wet road near the tyres
function s10({ makeStage }) {
  const S = storm(makeStage); const { c } = carWithDriver(S.scene, { color: 0x9aa4b0 }); const c0 = cam(38);
  const arcs = []; for (let i = 0; i < 4; i++) { const z = i < 2 ? 1.35 : -1.35, x = i % 2 ? 0.95 : -0.95; for (let s = 0; s < 3; s++) { const a = lightning(V(x, 0.45, z), V(x * 1.25, 0, z + (s - 1) * 0.15), 30 + i * 3 + s, 0.012); S.scene.add(a); arcs.push(a); } }
  const sp = sparks(80, { speed: 1.2, spread: 1.5, gravity: -5, life: 0.5, size: 0.015, seed: 5, color: [0.7, 0.85, 1], dir: V(0, 1, 0) }); S.scene.add(sp);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); arcs.forEach((a, i) => a.visible = Math.floor(t * 10 + i) % 3 === 0);
    sp.position.set(1.15, 0.02, 1.35); sp.update((t * 1.7) % 0.5);
    push(c0, t, 6, [5.5, 0.8, 6.0], [4.0, 0.6, 4.4], [0.9, 0.35, 1.3]);
    return { dof: dofAt(c0, [1, 0.3, 1.35]), bloom: 1.0 };
  } };
}
// 11. the Faraday cage: a glowing cage wraps the car, the driver sits calmly inside
function s11({ makeStage }) {
  const S = storm(makeStage); const { c, man } = carWithDriver(S.scene, { color: 0x9aa4b0, openSide: true }); const c0 = cam(40);
  const cage = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(2.0, 1.6, 4.4, 4, 3, 8)), new THREE.LineBasicMaterial({ color: 0x6fd3ff, transparent: true, toneMapped: false }));
  const grid = new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.BoxGeometry(2.0, 1.6, 4.4, 5, 4, 10)), new THREE.LineBasicMaterial({ color: 0x6fd3ff, transparent: true, opacity: 0.5, toneMapped: false }));
  cage.position.y = grid.position.y = 0.85; S.scene.add(cage, grid); const cur = current(S.scene, 50);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); const k = easeOut(range(t, 0.5, 2)); cage.material.opacity = k; grid.material.opacity = 0.5 * k; cur.userData.update(t, 1);
    pose(man, t, 'sit', null, 0, { look: [0.6, 0.1] });
    orbit(c0, [0, 0.9, 0], lerp(8, 12, easeInOut(range(t, 0, 7))), 0.9 + t * 0.06, 2.0, t);
    return { bloom: 0.9 };
  } };
}
// 12. the same inside an aeroplane
function s12({ makeStage }) {
  const scene = makeStage({ shadowSize: 8 }); skyLook(scene, 'storm'); scene.children.forEach(o => { if (o.material && o.material.isShadowMaterial) o.visible = false; });
  const body = mat(0xe8ecf0, { rough: 0.3, metal: 0.6 });
  const plane = group(cyl(0.9, 0.9, 12, body, [0, 0, 0]), ball(0.9, body, [0, 6, 0]), box(14, 0.12, 2.2, body, [0, 0.5, 0]), box(0.12, 2.6, 1.4, body, [0, -5.4, -1.2]), box(4.5, 0.1, 1.2, body, [0, -5.5, 0]));
  plane.rotation.x = Math.PI / 2; plane.position.y = 20; scene.add(plane);
  for (let i = 0; i < 8; i++) plane.add(box(0.05, 0.3, 0.22, glow(0xfff0c0, 0.8), [0.9, 3 - i * 0.8, 0.25]));
  const bolt = lightning(V(0, 60, 0), V(0, 20.9, 1), 41, 0.12); scene.add(bolt); const bolt2 = lightning(V(0, 19.2, -5.5), V(0, -20, -9), 43, 0.1); scene.add(bolt2);
  const cl = []; for (let i = 0; i < 14; i++) { const b = ball(3 + (i % 4), mat(0x4a5262, { rough: 1 }), [Math.sin(i * 2.1) * 25, 12 + (i % 3) * 4, -20 + Math.cos(i * 1.3) * 25], 16); scene.add(b); cl.push(b); }
  const c0 = cam(40);
  return { scene, camera: c0, update(t) {
    plane.position.z = t * 3; bolt.position.z = bolt2.position.z = t * 3; bolt.visible = bolt2.visible = (t % 2.2) < 0.35;
    orbit(c0, [0, 20, t * 3], 48, 0.8 + t * 0.05, 8, t);
    return { bloom: 0.9, exposure: bolt.visible ? 1.6 : 1 };
  } };
}
// 13. no roof, no protection: an open car with a red warning glow
function s13({ makeStage }) {
  const S = storm(makeStage); const { c, man } = carWithDriver(S.scene, { color: 0xd8a020, roof: false }); const c0 = cam(40);
  const warn = new THREE.Mesh(new THREE.RingGeometry(1.9, 2.1, 64), glow(0xff3b30, 0.8)); warn.rotation.x = -Math.PI / 2; warn.position.y = 0.03; S.scene.add(warn);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); pose(man, t, 'sit', null, 0, { look: [0, -0.3] });
    const p = (t % 1.2) / 1.2; warn.scale.setScalar(1 + p * 0.6); warn.material.opacity = 0.9 * (1 - p);
    orbit(c0, [0, 0.8, 0], 11, 0.5 + t * 0.07, 4, t);
    return { bloom: 0.8 };
  } };
}
// 14. don't hold the door: a red glow where the hand would touch the metal
function s14({ makeStage }) {
  const S = storm(makeStage); const { c, man } = carWithDriver(S.scene, { openSide: true }); const c0 = cam(44);
  const spot = glowSprite(0xff3b30, 0.5); S.scene.add(spot);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t);
    const reach = Math.sin(clamp(t / 3) * Math.PI);
    pose(man, t, 'sit', { rSh: [-1.0, 0, -0.9], rEl: [-0.4, 0, 0], lHip: [-1.55, 0, 0.08], rHip: [-1.55, 0, -0.08], lKn: [1.55, 0, 0], rKn: [1.55, 0, 0], drop: -0.44 }, reach, { look: [-0.5, 0] });
    spot.position.set(0.82, 0.95, 0.1); spot.material.opacity = 0.5 + 0.4 * Math.sin(t * 8); spot.scale.setScalar(0.5);
    push(c0, t, 7, [3.8, 1.8, 1.8], [2.9, 1.5, 1.0], [0.5, 0.95, -0.05]);
    return { dof: dofAt(c0, [0.5, 0.95, 0]), bloom: 0.7 };
  } };
}
// 15. parked safely with the windows shut; the camera rises into the rain
function s15({ makeStage }) {
  const S = storm(makeStage); const { c, man } = carWithDriver(S.scene); const c0 = cam(40); const bolt = lightning(V(30, 60, -40), V(30, 0, -40), 55, 0.15); S.scene.add(bolt);
  return { scene: S.scene, camera: c0, update(t) {
    S.r.userData.update(t); bolt.visible = (t % 3) < 0.3; S.flash.intensity = bolt.visible ? 120 : 0; S.flash.position.set(10, 10, -10);
    const k = easeInOut(range(t, 0, 8));
    place(c0, [lerp(6, 14, k), lerp(1.8, 8, k), lerp(8, 18, k)], [0, 0.9, 0]);
    return { bloom: 0.6 };
  } };
}

export const SHOTS = [
  { start: 0, end: 6.5, build: s1 }, { start: 6.5, end: 14.5, build: s2 }, { start: 14.5, end: 21, build: s3 }, { start: 21, end: 26, build: s4 },
  { start: 26, end: 33, build: s5 }, { start: 33, end: 41, build: s6 }, { start: 41, end: 46, build: s7 }, { start: 46, end: 53, build: s8 },
  { start: 53, end: 60, build: s9 }, { start: 60, end: 66, build: s10 }, { start: 66, end: 73, build: s11 }, { start: 73, end: 80, build: s12 },
  { start: 80, end: 87, build: s13 }, { start: 87, end: 94, build: s14 }, { start: 94, end: DURATION + 1, build: s15 },
];
