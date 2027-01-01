// চলন্ত বাস থেকে লাফ দিলে কেন মুখ থুবড়ে পড়ো? (written by Claude)
import { THREE, V, cam, place, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, shake, mat, glow, box, ball, group, person, pose, runCycle,
  skyLook, floor, road, tree, building, bus, forceArrow, aim, orbit, push, dofAt, sparks } from './bkit.js';

export const DURATION = 31.0;
export const CAPTIONS = [];
export const FADES = [[16.85, 17.0, 17.05, 17.2]];

const SPEED = 6; // m/s, the bus (and the man's body) moving along +z
function street(makeStage, look = 'day') {
  const scene = makeStage({ shadowSize: 8 }); skyLook(scene, look);
  floor(scene, 0x8c9a6a, 400); road(scene, 200);
  for (let i = 0; i < 16; i++) { const z = -100 + i * 13; scene.add(Object.assign(tree(3.2, i), {}).translateX(-6.5).translateZ(z)); const b = building(5, 8 + (i % 4) * 3, 5, [0xc9b8a0, 0xa8c0c8, 0xd8c090, 0xb8a8c8][i % 4], i); b.position.set(-12, 0, z + 5); scene.add(b); }
  return scene;
}
// the jump: body leaves the door with the bus's speed, feet stop at touch-down (tl = time since the jump)
function jumper(h, tl, { run = false } = {}) {
  const TD = 0.55;                                   // touch-down
  if (tl < TD) {                                     // in the air, moving with the bus
    const k = tl / TD;
    h.root.position.set(1.6 + 1.2 * k, 1.1 * (1 - k) + 0.5 * Math.sin(k * Math.PI), SPEED * tl);
    h.root.rotation.set(0, 0.2, 0); pose(h, tl, 'jump', 'stand', k);
    return;
  }
  const zTD = SPEED * TD, a = tl - TD;
  if (run) {                                          // runs a few steps and slows down safely
    const v = SPEED * Math.exp(-a * 0.9), z = zTD + (SPEED / 0.9) * (1 - Math.exp(-a * 0.9));
    h.root.position.set(2.8, 0, z); h.root.rotation.set(0, 0, 0); runCycle(h, a * (0.4 + v / SPEED));
    return;
  }
  const f = easeIn(range(a, 0, 0.75));                // feet stuck, body pivots forward onto the face
  h.root.position.set(2.8, 0, zTD + f * 0.35); h.root.rotation.set(f * 1.45, 0, 0);
  pose(h, a, 'stand', 'fall', range(a, 0, 0.5));
}

// 1. the moving bus; the man at the door jumps
function s1({ makeStage }) {
  const scene = street(makeStage);
  const b = bus(); b.position.set(0, 0, 0); scene.add(b);
  const man = person({ shirt: 0x2f9e5b }); scene.add(man.root);
  const c = cam(42); const TJ = 3.2;
  return { scene, camera: c, update(t) {
    b.position.z = SPEED * t; b.userData.wheels.forEach(w => w.rotation.x = SPEED * t / 0.5);
    if (t < TJ) { man.root.position.set(1.5, 0.75, SPEED * t + 3.2); man.root.rotation.set(0, Math.PI / 2, 0); pose(man, t, 'stand', 'crouch', range(t, 2.5, TJ) * 0.6); }
    else { jumper(man, t - TJ); man.root.position.z += SPEED * TJ + 3.2; }
    const z = SPEED * t;
    place(c, [7.5, 2.0, z + 10 + shake(t)[0]], [2.0, 1.3, z + 4.5]);
    return { bloom: 0.3 };
  } };
}
// 2. slow motion: the feet hit the ground and stop, the body still flies forward (yellow arrow)
function s2({ makeStage }) {
  const scene = street(makeStage);
  const man = person({ shirt: 0x2f9e5b }); scene.add(man.root);
  const arr = forceArrow(0xffd23f, 1, 0.1); scene.add(arr);
  const stop = forceArrow(0xff4a3d, 1, 0.08); scene.add(stop);
  const dust = sparks(80, { speed: 0.8, spread: 1.4, gravity: -2, life: 1, size: 0.02, seed: 4, color: [0.75, 0.68, 0.55], dir: V(0, 1, 0) }); scene.add(dust);
  const c = cam(38);
  return { scene, camera: c, update(t) {
    const tl = 0.3 + t * 0.16;                       // slow motion
    jumper(man, tl);
    const p = man.root.position;
    aim(arr, V(2.8, 1.35, p.z + 0.25), V(0, 0, 1)); arr.userData.set(0.3 + range(t, 2.2, 3.6) * 1.2);
    arr.visible = t > 2.2;
    aim(stop, V(2.8, 0.08, p.z + 0.5), V(0, 0, -1)); stop.userData.set(0.6 * range(t, 1.5, 2.4)); stop.visible = t > 1.5;
    dust.position.set(2.8, 0.02, 3.3); dust.update(t - 1.5);
    place(c, [7.5 + shake(t)[0], 1.3, p.z + 0.2], [2.6, 0.9, p.z + 0.2]);
    return { dof: dofAt(c, [2.8, 0.9, p.z]), bloom: 0.55 };
  } };
}
// 3. inertia: a ghost trail of the body keeps going while the feet stay
function s3({ makeStage }) {
  const scene = street(makeStage, 'dusk');
  const man = person({ shirt: 0x2f9e5b }); scene.add(man.root);
  const ghosts = [0, 1, 2].map(i => { const g = person({ shirt: 0xffd23f }); g.root.traverse(o => { if (o.isMesh) { o.material = glow(0xffd23f, 0.22 - i * 0.06); o.castShadow = false; } }); scene.add(g.root); return g; });
  const arr = forceArrow(0xffd23f, 1.8, 0.12); scene.add(arr);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const tl = 0.55 + Math.min(0.25, t * 0.06);
    jumper(man, tl);
    ghosts.forEach((g, i) => { g.root.position.set(2.8, 0, 3.3 + (i + 1) * 0.55 * easeOut(range(t, 0.5, 2.5))); g.root.rotation.set(0.1, 0, 0); pose(g, t, 'jump', 'stand', 0.8); });
    aim(arr, V(2.8, 1.4, 3.6), V(0, 0, 1)); arr.userData.set(0.2 + 1.6 * easeOut(range(t, 0.3, 2)));
    orbit(c, [2.8, 1.0, 4], 7, lerp(1.9, 1.1, easeInOut(range(t, 0, 6))), 0.6, t);
    return { bloom: 0.7 };
  } };
}
// 4. the fall: feet stuck, face forward onto the road
function s4({ makeStage }) {
  const scene = street(makeStage);
  const man = person({ shirt: 0x2f9e5b }); scene.add(man.root);
  const dust = sparks(120, { speed: 1.2, spread: 1.6, gravity: -3, life: 1.2, size: 0.025, seed: 8, color: [0.75, 0.68, 0.55], dir: V(0, 1, 0) }); scene.add(dust);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const tl = 0.55 + Math.max(0, t - 0.8) * 0.45;
    jumper(man, tl);
    dust.position.set(2.8, 0.05, 4.9); dust.update(t - 3.0);
    push(c, t, 6, [5.8, 0.9, 7.5], [4.6, 0.55, 6.6], [2.8, 0.9, 3.8], [2.8, 0.35, 4.6]);
    return { dof: dofAt(c, [2.8, 0.6, 4.3]), bloom: 0.35 };
  } };
}
// 5. the right way: wait for the bus to stop, or run a few steps forward
function s5({ makeStage }) {
  const scene = street(makeStage);
  const b = bus(); scene.add(b);
  const man = person({ shirt: 0x2f9e5b }); scene.add(man.root);
  const c = cam(42);
  return { scene, camera: c, update(t) {
    const bz = SPEED * 1.2 * (1 - Math.exp(-t * 0.5)) / 0.5 * 0.5; b.position.z = bz - 6;
    b.userData.wheels.forEach(w => w.rotation.x = bz / 0.5);
    jumper(man, Math.max(0, t - 0.4), { run: true });
    pose(man, t, 'stand'); runCycle(man, t * (t < 5 ? 1 : 0.3));
    const z = man.root.position.z;
    place(c, [8 + shake(t)[0], 2.0, z + 6], [2.6, 1.0, z]);
    return { bloom: 0.3 };
  } };
}

export const SHOTS = [
  { start: 0, end: 5, build: s1 },
  { start: 5, end: 11, build: s2 },
  { start: 11, end: 17, build: s3 },
  { start: 17, end: 23, build: s4 },
  { start: 23, end: DURATION + 1, build: s5 },
];
