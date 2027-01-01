// হাজার টন লোহার জাহাজ কেন পানিতে ডোবে না? (written by Claude)
import { THREE, V, cam, place, kf, lerp, easeOut, easeIn, easeInOut, range, clamp, shake, mat, glow, box, ball, cyl, group, person, pose,
  skyLook, noGround, water, ship, forceArrow, aim, splash, orbit, push, dofAt } from './bkit.js';

export const DURATION = 31.0;
export const CAPTIONS = [];
export const FADES = [[23.82, 24.0, 24.05, 24.2]];

function sea(makeStage, look = 'sea') {
  const scene = makeStage({ shadowSize: 6 }); skyLook(scene, look);
  noGround(scene); const w = water(80); scene.add(w); return { scene, w };
}

// 1. a small iron ball drops into the water and sinks (slow motion)
function s1({ makeStage }) {
  const { scene, w } = sea(makeStage);
  w.material.opacity = 0.6; w.material.depthWrite = false;
  const b = ball(0.12, mat(0x55585e, { rough: 0.35, metal: 1 }), [0, 2, 0]); scene.add(b);
  const sp = splash(110, 7); scene.add(sp);
  const c = cam(38); const TI = 2.6;
  return { scene, camera: c, update(t) {
    w.userData.update(t, 0.03);
    const y = t < TI ? 1.6 - 1.6 * ((t / TI) ** 2) : -Math.min(1.4, (t - TI) * 0.6);
    b.position.set(0.1, y, 0.2);
    sp.position.set(0.1, 0.02, 0.2); sp.update(t - TI);
    push(c, t, 5, [1.4, 1.0, 3.6], [1.0, 0.35, 2.4], [0.1, 0.8, 0.2], [0.1, -0.45, 0.2]);
    return { dof: dofAt(c, [0.1, 0, 0.2]), bloom: 0.5 };
  } };
}
// 2. a huge iron ship floats calmly; a confused man on the dock
function s2({ makeStage }) {
  const { scene, w } = sea(makeStage);
  const sh = ship(0xb5332b); sh.scale.setScalar(1.3); sh.position.set(0, -0.6, -3); scene.add(sh);
  const man = person({ shirt: 0xe4572e }); man.root.position.set(1.6, 0.05, 4.2); man.root.rotation.y = Math.PI + 0.4; scene.add(man.root);
  scene.add(box(3, 0.15, 2, mat(0x8a6a4a, { rough: 0.8 }), [1.6, -0.03, 4.4]));
  const c = cam(40);
  return { scene, camera: c, update(t) {
    w.userData.update(t + 5, 0.05);
    sh.position.y = -0.6 + Math.sin(t * 1.2) * 0.06; sh.rotation.z = Math.sin(t * 0.9) * 0.025;
    pose(man, t, 'stand', 'shrug', range(t, 1.2, 2.2), { look: [0.3, -0.2] });
    orbit(c, [0.6, 1.4, -0.5], lerp(17, 14, easeInOut(range(t, 0, 5))), lerp(0.55, 0.2, easeInOut(range(t, 0, 5))), 0.4, t);
    return { bloom: 0.3 };
  } };
}
// 3. cut-away: the hollow hull pushes a big block of water aside
function s3({ makeStage }) {
  const { scene, w } = sea(makeStage);
  w.material.opacity = 0.5; w.material.depthWrite = false;
  const sh = ship(0x9aa0a8); sh.scale.setScalar(1.2); scene.add(sh);
  const vol = box(2.6, 1, 7.8, glow(0x4fd1ff, 0.35), [0, 0, 0]); scene.add(vol);
  const iron = ball(0.35, mat(0x55585e, { rough: 0.35, metal: 1 }), [3.2, 0, 0]); scene.add(iron);
  const ironVol = ball(0.37, glow(0x4fd1ff, 0.35), [3.2, 0, 0]); scene.add(ironVol);
  const c = cam(38);
  return { scene, camera: c, update(t) {
    w.userData.update(t + 10, 0.02);
    const k = easeOut(range(t, 0.6, 3.2));
    sh.position.y = lerp(0.6, -0.55, k);
    vol.scale.y = Math.max(0.001, 0.55 * k * 1.2); vol.position.y = -vol.scale.y / 2;
    vol.material.opacity = 0.15 + 0.3 * k * (0.75 + 0.25 * Math.sin(t * 5));
    iron.position.y = lerp(0.6, -1.4, range(t, 3.6, 6)); ironVol.position.y = iron.position.y; ironVol.visible = t > 3.6;
    orbit(c, [1.2, -0.3, 0], 15, lerp(0.9, 1.25, range(t, 0, 7)), lerp(1.0, 3.5, easeInOut(range(t, 0, 7))), t);
    return { bloom: 0.55 };
  } };
}
// 4. forces: red weight down, yellow push up, equal; the ship bobs and settles
function s4({ makeStage }) {
  const { scene, w } = sea(makeStage);
  w.material.opacity = 0.55; w.material.depthWrite = false;
  const sh = ship(0xb5332b); sh.scale.setScalar(1.2); sh.position.y = -0.55; scene.add(sh);
  const down = forceArrow(0xff4a3d, 1.5, 0.12); scene.add(down);
  const up = forceArrow(0xffd23f, 1.5, 0.12); scene.add(up);
  const c = cam(38);
  return { scene, camera: c, update(t) {
    w.userData.update(t + 17, 0.04);
    const bob = Math.sin(t * 2.2) * 0.12 * Math.exp(-t * 0.35);
    sh.position.y = -0.55 + bob;
    const gw = easeOut(range(t, 0.3, 1.4)), gb = easeOut(range(t, 1.6, 2.8));
    down.userData.set(1.6 * gw + 0.001); aim(down, V(0, 2.2 + bob, 0), V(0, -1, 0));
    up.userData.set((1.6 - bob * 3) * gb + 0.001); aim(up, V(0, -2.4 + bob, 0.3), V(0, 1, 0));
    down.position.y = 2.2 + bob + 1.6 * gw; // arrow tip ends on the deck
    orbit(c, [0, 0.0, 0], 16, 1.3 + t * 0.03, 2.2, t);
    return { bloom: 0.6 };
  } };
}
// 5. a hole: water rushes in, the ship tilts and sinks
function s5({ makeStage }) {
  const { scene, w } = sea(makeStage, 'dusk');
  const sh = ship(0xb5332b); sh.scale.setScalar(1.3); sh.position.set(0, -0.6, 0); scene.add(sh);
  const jet = splash(160, 11); scene.add(jet);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    w.userData.update(t + 24, 0.05);
    const k = easeIn(range(t, 1.2, 6.6));
    sh.position.y = -0.6 - k * 3.2; sh.rotation.x = k * 0.55; sh.rotation.z = Math.sin(t * 0.8) * 0.03 + k * 0.15;
    jet.position.set(1.7, -0.1, 2.4); jet.update(((t * 1.0) % 1.1));
    jet.visible = t < 4.5;
    push(c, t, 7, [11, 2.5, 13], [14, 4.5, 17], [0, -0.3, 0], [0, -1.4, 0]);
    return { bloom: 0.5 };
  } };
}

export const SHOTS = [
  { start: 0, end: 5, build: s1 },
  { start: 5, end: 10, build: s2 },
  { start: 10, end: 17, build: s3 },
  { start: 17, end: 24, build: s4 },
  { start: 24, end: DURATION + 1, build: s5 },
];
