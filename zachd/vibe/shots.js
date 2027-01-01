// Vibe reel for @shakynto Instagram: an original cartoon character dancing (bhangra style) on a lit stage.
// The make script fills PARAMS; the beat is BPM, moves change on every beat.
import { THREE, V, cam, place, lerp, easeInOut, easeOut, range, clamp, shake, mat, glow, box, ball, cyl, group, person, pose, skyLook, floor, glowSprite, sparks } from './bkit.js';

const PARAMS = /*PARAMS*/{"dur": 14, "bpm": 100, "shirt": 15024942, "pants": 2829107, "look": "dusk", "stage": 16765503, "seed": 1, "skin": 0}/*END*/;
export const DURATION = PARAMS.dur;
export const CAPTIONS = [];
export const FADES = [];
const BEAT = 60 / PARAMS.bpm;

const MOVES = [
  { lSh: [-2.6, 0, 0.6], rSh: [-2.6, 0, -0.6], lEl: [-0.4, 0, 0], rEl: [-0.4, 0, 0], lHip: [-0.9, 0, 0.1], lKn: [1.2, 0, 0], rHip: [0, 0, -0.08], chest: [-0.1, 0, 0.08] },   // bhangra: arms up, left knee up
  { lSh: [-2.6, 0, 0.6], rSh: [-2.6, 0, -0.6], lEl: [-0.4, 0, 0], rEl: [-0.4, 0, 0], rHip: [-0.9, 0, -0.1], rKn: [1.2, 0, 0], lHip: [0, 0, 0.08], chest: [-0.1, 0, -0.08] },  // right knee up
  { lSh: [-1.5, 0, 1.2], rSh: [-1.5, 0, -1.2], lEl: [-1.2, 0, 0], rEl: [-1.2, 0, 0], lHip: [-0.3, 0, 0.15], rHip: [-0.3, 0, -0.15], lKn: [0.6, 0, 0], rKn: [0.6, 0, 0], drop: -0.1 },  // shoulder shrug bounce
  { lSh: [-3.0, 0, 0.2], rSh: [0.3, 0, -0.3], lEl: [-0.2, 0, 0], rEl: [-0.5, 0, 0], chest: [0, 0.4, 0], lHip: [0, 0, 0.1], rHip: [0, 0, -0.1], head: [0, -0.3, 0] },  // point up
  { rSh: [-3.0, 0, -0.2], lSh: [0.3, 0, 0.3], rEl: [-0.2, 0, 0], lEl: [-0.5, 0, 0], chest: [0, -0.4, 0], lHip: [0, 0, 0.1], rHip: [0, 0, -0.1], head: [0, 0.3, 0] },
];

export const SHOTS = [{ start: 0, end: PARAMS.dur + 1, build({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 }); skyLook(scene, PARAMS.look);
  floor(scene, 0x1c1f2e, 80);
  const stage = cyl(2.2, 2.3, 0.2, mat(0x2b2f45, { rough: 0.3, metal: 0.4, clear: 1 }), [0, 0.1, 0], 64); scene.add(stage);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.25, 0.04, 8, 96), glow(PARAMS.stage)); ring.rotation.x = Math.PI / 2; ring.position.y = 0.21; scene.add(ring);
  const lights = []; for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; const s = glowSprite([0xff4fa3, 0x4fd1ff, 0xffd23f, 0x7dff6a][i % 4], 0.9); s.position.set(Math.sin(a) * 5, 3 + (i % 2), Math.cos(a) * 5 - 3); scene.add(s); lights.push(s); }
  const beams = []; for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.ConeGeometry(0.9, 6, 24, 1, true), glow([0xff4fa3, 0x4fd1ff, 0xffd23f, 0x7dff6a][i], 0.08)); b.position.set(-3 + i * 2, 3.2, -2.5); scene.add(b); beams.push(b); }
  const confetti = sparks(160, { speed: 1.2, spread: 2.5, gravity: -1.2, life: 3, size: 0.03, seed: PARAMS.seed, color: [1, 0.8, 0.3], dir: V(0, 1, 0) }); confetti.position.set(0, 3.5, 0); scene.add(confetti);
  const man = person({ shirt: PARAMS.shirt, pants: PARAMS.pants, skin: PARAMS.skin }); man.root.position.y = 0.2; scene.add(man.root);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const b = t / BEAT, i = Math.floor(b), f = b - i;
    const A = MOVES[(i + PARAMS.seed) % MOVES.length], B = MOVES[(i + 1 + PARAMS.seed) % MOVES.length];
    pose(man, t, A, B, easeInOut(clamp(f * 1.6 - 0.3)), { talk: 0.25 });
    man.root.position.y = 0.2 + Math.abs(Math.sin(b * Math.PI)) * 0.08;
    man.root.rotation.y = Math.sin(t * 0.7) * 0.5;
    const hit = Math.exp(-f * 6);
    lights.forEach((s, k) => { s.material.opacity = 0.35 + 0.65 * ((i + k) % 2 ? hit : 0.3); s.scale.setScalar(0.6 + hit * 0.6); });
    beams.forEach((m, k) => { m.rotation.z = Math.sin(t * 1.3 + k) * 0.5; m.material.opacity = 0.05 + 0.08 * hit; });
    ring.material.color.setHSL((t * 0.08) % 1, 0.9, 0.6);
    confetti.update((t % 3));
    const zoom = 1 - hit * 0.05, s = shake(t, 0.6);
    const ang = Math.sin(t * 0.25) * 0.5;
    place(c, [Math.sin(ang) * 5.2 * zoom + s[0], 1.5 + s[1], Math.cos(ang) * 5.2 * zoom], [0, 1.15, 0]);
    return { bloom: 0.9, dof: { focus: 5, aperture: 0.002, maxblur: 0.006 } };
  } };
} }];
