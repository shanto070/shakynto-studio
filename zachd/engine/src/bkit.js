// bkit.js: shared building blocks for "ভাবো তো যদি" episodes written by Claude.
// Simple people, everyday props made of primitives, force arrows, water, earth, lightning and camera moves.
import * as THREE from 'three';
import { makeHuman, lerpPose } from './human.js';
import { materials } from './materials.js';
import { sparks, glowSprite, streak } from './props.js';
import { rng } from './textures.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';

export { THREE, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, sparks, glowSprite, streak, lerpPose };

// ---------- materials ----------
const cache = {};
export function mat(color, { rough = 0.6, metal = 0, emissive = 0, ei = 0, clear = 0, opacity = 1, side } = {}) {
  const k = [color, rough, metal, emissive, ei, clear, opacity, side].join('|');
  if (cache[k]) return cache[k];
  const m = new THREE.MeshPhysicalMaterial({ color, roughness: rough, metalness: metal, emissive, emissiveIntensity: ei, clearcoat: clear, transparent: opacity < 1, opacity, side: side ?? THREE.FrontSide });
  return (cache[k] = m);
}
export const glow = (color, o = 1) => new THREE.MeshBasicMaterial({ color, transparent: o < 1, opacity: o, toneMapped: false });
function sh(o) { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; }

// ---------- primitives ----------
export function box(w, h, d, m, pos = [0, 0, 0], r = 0) {
  const g = r ? roundedBox(w, h, d, r) : new THREE.BoxGeometry(w, h, d);
  const o = new THREE.Mesh(g, m); o.position.set(...pos); return sh(o);
}
function roundedBox(w, h, d, r, s = 4) {
  const shape = new THREE.Shape(); const x = -w / 2 + r, y = -h / 2 + r, W = w - 2 * r, H = h - 2 * r;
  shape.moveTo(x, y - r); shape.lineTo(x + W, y - r); shape.quadraticCurveTo(x + W + r, y - r, x + W + r, y);
  shape.lineTo(x + W + r, y + H); shape.quadraticCurveTo(x + W + r, y + H + r, x + W, y + H + r);
  shape.lineTo(x, y + H + r); shape.quadraticCurveTo(x - r, y + H + r, x - r, y + H); shape.lineTo(x - r, y); shape.quadraticCurveTo(x - r, y - r, x, y - r);
  const g = new THREE.ExtrudeGeometry(shape, { depth: d - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: r * 0.99, bevelSegments: s, curveSegments: s });
  g.translate(0, 0, -(d - 2 * r) / 2); g.computeVertexNormals(); return g;
}
export function cyl(rt, rb, h, m, pos = [0, 0, 0], seg = 32) { const o = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); o.position.set(...pos); return sh(o); }
export function ball(r, m, pos = [0, 0, 0], seg = 40) { const o = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.7)), m); o.position.set(...pos); return sh(o); }
export function group(...kids) { const g = new THREE.Group(); kids.forEach(k => k && g.add(k)); return g; }

// ---------- people ----------
const SKINS = [0xc98a66, 0xb77a58, 0xd99b7a];
export function person({ shirt = 0x2f6fd6, pants = 0x2b2b33, skin = 0, hair = 0x20140c } = {}) {
  const M = materials();
  const h = makeHuman('plain');
  const shirtM = new THREE.MeshStandardMaterial({ color: shirt, roughness: 0.85, bumpMap: M.cloth.bumpMap, bumpScale: 1.2 });
  const pantsM = new THREE.MeshStandardMaterial({ color: pants, roughness: 0.9, bumpMap: M.cloth.bumpMap, bumpScale: 1.2 });
  const skinM = M.skin.clone(); skinM.color.set(SKINS[skin % SKINS.length]);
  const hairM = M.hair.clone(); hairM.color.set(hair);
  const legs = new Set(); for (const k of ['lHip', 'rHip']) h.j[k].traverse(c => legs.add(c));
  h.root.traverse(c => {
    if (!c.isMesh) return;
    if (c.material === M.cloth) c.material = legs.has(c) ? pantsM : shirtM;
    else if (c.material === M.skin) c.material = skinM;
    else if (c.material === M.hair) c.material = hairM;
  });
  return h;
}
export const POSE = {
  stand: { lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07] },
  shrug: { lSh: [-0.3, 0, 0.55], rSh: [-0.3, 0, -0.55], lEl: [-1.5, 0, 0], rEl: [-1.5, 0, 0], neck: [0, 0, 0.12], head: [0.05, 0, 0.1], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07] },
  point: { rSh: [-1.45, 0.25, -0.2], rEl: [-0.1, 0, 0], lSh: [0.05, 0, 0.16], lEl: [-0.25, 0, 0], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07] },
  armsUp: { lSh: [-2.6, 0, 0.5], rSh: [-2.6, 0, -0.5], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0], lHip: [-0.2, 0, 0.1], rHip: [0.1, 0, -0.1], lKn: [0.4, 0, 0], rKn: [0.2, 0, 0], chest: [-0.1, 0, 0], head: [-0.3, 0, 0] },
  crouch: { lSh: [-0.6, 0, 0.3], rSh: [-0.6, 0, -0.3], lEl: [-0.9, 0, 0], rEl: [-0.9, 0, 0], lHip: [-1.2, 0, 0.1], rHip: [-1.2, 0, -0.1], lKn: [2.0, 0, 0], rKn: [2.0, 0, 0], lAn: [-0.8, 0, 0], rAn: [-0.8, 0, 0], chest: [0.35, 0, 0], drop: -0.32 },
  jump: { lSh: [-2.9, 0, 0.35], rSh: [-2.9, 0, -0.35], lEl: [-0.1, 0, 0], rEl: [-0.1, 0, 0], lHip: [0.15, 0, 0.05], rHip: [0.15, 0, -0.05], lKn: [0.3, 0, 0], rKn: [0.3, 0, 0], lAn: [0.5, 0, 0], rAn: [0.5, 0, 0], chest: [-0.12, 0, 0] },
  run1: { lSh: [0.8, 0, 0.15], rSh: [-0.9, 0, -0.15], lEl: [-1.2, 0, 0], rEl: [-1.4, 0, 0], lHip: [-0.9, 0, 0.05], rHip: [0.5, 0, -0.05], lKn: [0.6, 0, 0], rKn: [1.2, 0, 0], chest: [0.2, 0, 0] },
  run2: { lSh: [-0.9, 0, 0.15], rSh: [0.8, 0, -0.15], lEl: [-1.4, 0, 0], rEl: [-1.2, 0, 0], lHip: [0.5, 0, 0.05], rHip: [-0.9, 0, -0.05], lKn: [1.2, 0, 0], rKn: [0.6, 0, 0], chest: [0.2, 0, 0] },
  fall: { lSh: [-2.2, 0, 1.1], rSh: [-2.2, 0, -1.1], lEl: [-0.6, 0, 0], rEl: [-0.6, 0, 0], lHip: [-0.5, 0, 0.3], rHip: [0.3, 0, -0.3], lKn: [0.9, 0, 0], rKn: [0.5, 0, 0], head: [-0.2, 0, 0] },
  sit: { lSh: [-0.5, 0, 0.2], rSh: [-0.5, 0, -0.2], lEl: [-1.0, 0, 0], rEl: [-1.0, 0, 0], lHip: [-1.55, 0, 0.08], rHip: [-1.55, 0, -0.08], lKn: [1.55, 0, 0], rKn: [1.55, 0, 0], drop: -0.44 },
  scared: { lSh: [-1.6, 0.4, 0.35], rSh: [-1.6, -0.4, -0.35], lEl: [-1.9, 0, 0], rEl: [-1.9, 0, 0], chest: [0.15, 0, 0], head: [0.15, 0, 0], lHip: [0, 0, 0.1], rHip: [0, 0, -0.1] },
};
// pose a person: blend between named poses, breathe, talk
export function pose(h, t, a = 'stand', b = null, k = 0, { talk = 0, look = [0, 0] } = {}) {
  const A = POSE[a] || a, B = b ? (POSE[b] || b) : null;
  const p = B ? lerpPose(A, B, clamp(k)) : { ...A };
  const br = Math.sin(t * 1.6) * 0.012;
  p.chest = [(p.chest?.[0] || 0) + br, p.chest?.[1] || 0, p.chest?.[2] || 0];
  p.neck = [(p.neck?.[0] || 0) + look[1] * 0.5, (p.neck?.[1] || 0) + look[0] * 0.5, p.neck?.[2] || 0];
  p.head = [(p.head?.[0] || 0) + look[1] * 0.5, (p.head?.[1] || 0) + look[0] * 0.5, p.head?.[2] || 0];
  h.setPose(p);
  h.setMouth(talk ? Math.max(0, Math.sin(t * 13) * 0.5 + Math.sin(t * 7.3) * 0.5) * talk : 0);
}
export function runCycle(h, t, speed = 9) { pose(h, t, 'run1', 'run2', Math.sin(t * speed) * 0.5 + 0.5); h.j.pelvis.position.y = 0.95 + Math.abs(Math.sin(t * speed)) * 0.04 - 0.03; }

// ---------- stage looks ----------
export function skyLook(scene, look = 'day') {
  const u = scene.userData.sky.material.uniforms;
  const L = {
    day: [0x2b78d6, 0x5b9fea, 0x92c3f2, 0xa9cdf1],
    storm: [0x1a1f2b, 0x2c3444, 0x4a5466, 0x3a404c],
    dusk: [0x2a2f6b, 0x7a4f8a, 0xf0a070, 0xd89070],
    night: [0x05070f, 0x0b1224, 0x18223a, 0x101828],
    sea: [0x2b78d6, 0x5b9fea, 0xb8dcf5, 0x2a6fb0],
  }[look];
  [u.top, u.mid, u.horizon, u.floorC].forEach((x, i) => x.value.set(L[i]));
  if (look === 'storm' || look === 'night') { scene.userData.key.intensity = look === 'night' ? 0.35 : 0.6; scene.environmentIntensity = 0.45; }
  if (look === 'dusk') scene.userData.key.color.set(0xffc090);
}
export function noGround(scene) { scene.children.forEach(c => { if (c.material && c.material.isShadowMaterial) c.visible = false; }); }
export function floor(scene, color = 0x8f9aa8, size = 40) { const f = new THREE.Mesh(new THREE.PlaneGeometry(size, size), mat(color, { rough: 0.9 })); f.rotation.x = -Math.PI / 2; f.position.y = -0.001; f.receiveShadow = true; scene.add(f); return f; }
export function road(scene, len = 60) {
  const g = group(box(6, 0.02, len, mat(0x3a3d44, { rough: 0.85 }), [0, 0.0, 0]));
  for (let z = -len / 2; z < len / 2; z += 3) g.add(box(0.15, 0.025, 1.4, glow(0xf2f2e8), [0, 0.0, z]));
  g.add(box(1.6, 0.12, len, mat(0xb7b2a8, { rough: 0.9 }), [3.8, 0.05, 0])); g.add(box(1.6, 0.12, len, mat(0xb7b2a8, { rough: 0.9 }), [-3.8, 0.05, 0]));
  scene.add(g); return g;
}

// ---------- props ----------
export function bus(color = 0xd83a2e) {
  const g = new THREE.Group(); const body = mat(color, { rough: 0.35, clear: 0.6 });
  g.add(box(2.5, 2.6, 9, body, [0, 1.75, 0], 0.18));
  const win = mat(0x1d2a38, { rough: 0.08, metal: 0.3, clear: 1 });
  for (let i = 0; i < 6; i++) { g.add(box(0.04, 0.8, 1.15, win, [1.26, 2.35, -3.5 + i * 1.35])); g.add(box(0.04, 0.8, 1.15, win, [-1.26, 2.35, -3.5 + i * 1.35])); }
  g.add(box(2.2, 1.0, 0.04, win, [0, 2.3, 4.51]));
  g.add(box(0.04, 1.9, 0.9, mat(0x222222, { rough: 0.5 }), [1.27, 1.4, 3.2]));       // door (open gap)
  g.add(box(2.52, 0.25, 9.02, mat(0xf2f2f2, { rough: 0.4 }), [0, 1.2, 0]));
  const wheels = [];
  for (const z of [-3, 3]) for (const x of [-1.15, 1.15]) { const w = cyl(0.5, 0.5, 0.35, mat(0x18181a, { rough: 0.8 }), [x, 0.5, z]); w.rotation.z = Math.PI / 2; g.add(w); wheels.push(w); }
  g.userData.wheels = wheels; return sh(g);
}
export function car(color = 0x2f6fd6) {
  const g = new THREE.Group(); const body = mat(color, { rough: 0.25, metal: 0.6, clear: 1 });
  g.add(box(1.8, 0.6, 4.2, body, [0, 0.65, 0], 0.15));
  g.add(box(1.6, 0.55, 2.2, body, [0, 1.2, -0.2], 0.2));
  const win = mat(0x18222c, { rough: 0.05, metal: 0.4, clear: 1 });
  g.add(box(1.5, 0.42, 0.04, win, [0, 1.22, 0.92])); g.add(box(1.5, 0.42, 0.04, win, [0, 1.22, -1.32]));
  g.add(box(0.04, 0.4, 1.9, win, [0.81, 1.22, -0.2])); g.add(box(0.04, 0.4, 1.9, win, [-0.81, 1.22, -0.2]));
  for (const z of [-1.35, 1.35]) for (const x of [-0.85, 0.85]) { const w = cyl(0.36, 0.36, 0.28, mat(0x151515, { rough: 0.8 }), [x, 0.36, z]); w.rotation.z = Math.PI / 2; g.add(w); }
  g.add(box(0.3, 0.12, 0.04, glow(0xfff2c0), [0.6, 0.7, 2.11])); g.add(box(0.3, 0.12, 0.04, glow(0xfff2c0), [-0.6, 0.7, 2.11]));
  g.userData.body = body; return sh(g);
}
export function tree(h = 3, seed = 1) {
  const r = rng(seed); const g = group(cyl(0.12, 0.18, h * 0.5, mat(0x6b4a2e, { rough: 0.9 }), [0, h * 0.25, 0], 12));
  for (let i = 0; i < 5; i++) g.add(ball(h * (0.22 + r() * 0.1), mat(0x3f8f3a, { rough: 0.9 }), [(r() - 0.5) * h * 0.35, h * (0.62 + r() * 0.2), (r() - 0.5) * h * 0.35], 20));
  return g;
}
export function building(w = 4, h = 12, d = 4, color = 0xc9b8a0, seed = 2) {
  const g = group(box(w, h, d, mat(color, { rough: 0.85 }), [0, h / 2, 0]));
  const win = mat(0x2a3a4c, { rough: 0.1, metal: 0.3 }); const r = rng(seed);
  for (let y = 1.2; y < h - 0.8; y += 1.4) for (let x = -w / 2 + 0.7; x < w / 2 - 0.4; x += 1.1) g.add(box(0.6, 0.8, 0.04, r() > 0.8 ? glow(0xffe3a0) : win, [x, y, d / 2 + 0.01]));
  return g;
}
export function water(size = 80, color = 0x0f5fa8) {
  const g = new THREE.PlaneGeometry(size, size, 80, 80); g.rotateX(-Math.PI / 2);
  const base = g.attributes.position.array.slice();
  const m = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color, roughness: 0.08, metalness: 0.1, clearcoat: 1, transparent: true, opacity: 1, depthWrite: true }));
  m.receiveShadow = true; m.renderOrder = 1;
  m.userData.update = (t, amp = 0.05) => {
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = base[i * 3], z = base[i * 3 + 2]; p.setY(i, Math.sin(x * 0.9 + t * 1.5) * amp + Math.sin(z * 1.3 + t * 1.1) * amp * 0.6); }
    p.needsUpdate = true; g.computeVertexNormals();
  };
  m.userData.update(0); return m;
}
// a ship hull (lathe cut in half) with deck and cabin
export function ship(color = 0xb5332b) {
  const g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 12; i++) { const y = i / 12; pts.push(new THREE.Vector2(0.2 + Math.sin(y * Math.PI / 2) * 1.1, y * 1.2)); }
  const hull = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), mat(color, { rough: 0.5, metal: 0.4, side: THREE.DoubleSide }));
  hull.scale.set(1, 1, 3.2); g.add(hull);
  g.add(box(2.4, 0.08, 6.8, mat(0x8a6a4a, { rough: 0.8 }), [0, 1.18, 0]));
  g.add(box(1.4, 0.9, 1.8, mat(0xf2f2f2, { rough: 0.5 }), [0, 1.65, -1.2], 0.08));
  g.add(cyl(0.22, 0.26, 0.9, mat(0x222222, { rough: 0.5 }), [0, 2.5, -1.2]));
  return sh(g);
}
// Earth with procedural continents
export function earth(r = 1) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d');
  x.fillStyle = '#1d5fb8'; x.fillRect(0, 0, 1024, 512); const R = rng(4);
  for (let i = 0; i < 26; i++) { const cx = R() * 1024, cy = 90 + R() * 330; x.fillStyle = R() > 0.3 ? '#3f9a45' : '#c9a76a'; x.beginPath(); for (let k = 0; k < 14; k++) { const a = k / 14 * Math.PI * 2, rr = 30 + R() * 70; x.lineTo(cx + Math.cos(a) * rr * 1.4, cy + Math.sin(a) * rr); } x.fill(); }
  x.fillStyle = '#f4f7fb'; x.fillRect(0, 0, 1024, 34); x.fillRect(0, 478, 1024, 34);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = ball(r, new THREE.MeshStandardMaterial({ map: t, roughness: 0.7 }), [0, 0, 0], 64);
  const air = new THREE.Mesh(new THREE.SphereGeometry(r * 1.04, 48, 32), new THREE.MeshBasicMaterial({ color: 0x7fc4ff, transparent: true, opacity: 0.18, side: THREE.BackSide }));
  m.add(air); return m;
}
// earth cut open: crust, mantle, outer core, inner core (a wedge removed)
export function earthCut(r = 1) {
  const g = new THREE.Group();
  const layers = [[1, 0x3f7fc8], [0.96, 0xc0562a], [0.55, 0xf08a24], [0.2, 0xffe070]];
  layers.forEach(([k, col], i) => {
    const s = new THREE.Mesh(new THREE.SphereGeometry(r * k, 64, 40, 0, Math.PI * 1.5), i === 0 ? mat(col, { rough: 0.7 }) : new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: i * 0.25, roughness: 0.6, side: THREE.DoubleSide }));
    g.add(s);
  });
  return sh(g);
}
// a glowing force arrow (length in metres), pointing along +Y of its group
export function forceArrow(color = 0xffd23f, len = 1, w = 0.08) {
  const g = new THREE.Group(); const m = glow(color);
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(w * 0.45, w * 0.45, 1, 16), m); shaft.position.y = 0.5; g.add(shaft);
  const head = new THREE.Mesh(new THREE.ConeGeometry(w * 1.3, w * 3, 20), m); g.add(head);
  g.userData.set = (L) => { L = Math.max(0.001, L); shaft.scale.y = Math.max(0.001, L - w * 3); shaft.position.y = shaft.scale.y / 2; head.position.y = shaft.scale.y + w * 1.5; };
  g.userData.set(len); return g;
}
export function aim(o, from, dir) { o.position.copy(from); o.quaternion.setFromUnitVectors(V(0, 1, 0), dir.clone().normalize()); }
// jagged lightning bolt from a to b
export function lightning(a, b, seed = 3, width = 0.05) {
  const R = rng(seed); const pts = []; const n = 14;
  for (let i = 0; i <= n; i++) { const p = a.clone().lerp(b, i / n); if (i && i < n) { p.x += (R() - 0.5) * 0.6; p.z += (R() - 0.5) * 0.6; } pts.push(p); }
  const curve = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.1);
  const g = group(new THREE.Mesh(new THREE.TubeGeometry(curve, 80, width, 6), glow(0xeaf2ff)), new THREE.Mesh(new THREE.TubeGeometry(curve, 80, width * 4, 6), glow(0x8fb6ff, 0.35)));
  g.userData.curve = curve; return g;
}
export function splash(count = 90, seed = 5) { return sparks(count, { speed: 2.6, spread: 0.7, gravity: -7, life: 1.1, size: 0.03, seed, color: [0.75, 0.9, 1], dir: V(0, 1, 0) }); }

// ---------- camera moves ----------
export function orbit(c, center, radius, ang, height, t = 0, amp = 0.5) {
  const s = shake(t, amp);
  place(c, [center[0] + Math.sin(ang) * radius + s[0], center[1] + height + s[1], center[2] + Math.cos(ang) * radius + s[2]], center);
}
export function push(c, t, T, from, to, look, lookTo = null, ease = easeInOut) {
  const k = ease(range(t, 0, T)); const s = shake(t, 0.5);
  const L = lookTo ? look.map((v, i) => lerp(v, lookTo[i], k)) : look;
  place(c, from.map((v, i) => lerp(v, to[i], k) + s[i % 3]), L);
}
export const dofAt = (c, p, ap = 0.003) => ({ focus: c.position.distanceTo(V(...p)), aperture: ap, maxblur: 0.008 });
