// Episode: "প্রেশার কুকার শিস দেয় কেন?" — this is the part Claude writes fresh for every video.
window.EPISODE = {
  id: 'pressure-cooker-whistle',
  title: 'প্রেশার কুকার শিস দেয় কেন? 🤯🔥',
  teaser: 'আর জানো কি, শিসটা আসলে কুকারের জীবন বাঁচায়! 😳',
  hashtags: ['#BanglaFacts', '#ScienceBangla', '#PressureCooker', '#BanglaReels', '#3DAnimation', '#রান্নাঘর'],
  lines: [
    { say: 'প্রেশার কুকার রান্নার সময় শিস দেয় কেন?', key: 'শিস' },
    { say: 'আর জানো কি, এই শিসটাই কুকারের জীবন বাঁচায়!', key: 'জীবন বাঁচায়' },
    { say: 'চলো, একটা কুকার বানিয়ে দেখি। প্রথমে মোটা অ্যালুমিনিয়ামের পাত্র।', key: 'অ্যালুমিনিয়ামের পাত্র', pops: 1 },
    { say: 'তারপর লাল রাবারের রিং, যেটা ঢাকনার সব ফাঁক বন্ধ করে দেয়।', key: 'রাবারের রিং', pops: 1 },
    { say: 'এবার ঢাকনা বসিয়ে ঘুরিয়ে লক করে দিলাম।', key: 'লক', pops: 1 },
    { say: 'ঢাকনার মাথায় ছোট্ট একটা নল, তার ওপর বসে ভারী শিস।', key: 'ভারী শিস', pops: 1 },
    { say: 'চুলা জ্বালালে ভেতরের পানি বাষ্প হয়, কিন্তু বাইরে যেতে পারে না।', key: 'বাষ্প' },
    { say: 'বাষ্প যত জমে, ভেতরের চাপ তত বাড়ে।', key: 'চাপ' },
    { say: 'চাপের কারণে পানি একশো ডিগ্রিতে না ফুটে, প্রায় একশো বিশ ডিগ্রি পর্যন্ত গরম হয়।', key: 'একশো বিশ' },
    { say: 'তাই ডাল মাংস অনেক তাড়াতাড়ি সেদ্ধ হয়।', key: 'তাড়াতাড়ি' },
    { say: 'চাপ একটা সীমা পার হলেই বাষ্প শিসটাকে ঠেলে তোলে, আর বাড়তি বাষ্প বেরিয়ে যায়!', key: 'ঠেলে তোলে' },
    { say: 'কিন্তু নলটা যদি ডাল দিয়ে আটকে যায়? চাপ বাড়তেই থাকবে!', key: 'আটকে' },
    { say: 'এজন্য ঢাকনায় আরেকটা সেফটি ভালভ থাকে, যেটা গলে গিয়ে চাপ ছেড়ে দেয়।', key: 'সেফটি ভালভ', warn: true },
    { say: 'তোমাদের বাসায় কুকার কয়টা শিস দিলে নামাও? কমেন্টে লেখো, আর ফলো করো শাকিন্তো!', key: 'কমেন্টে' }
  ]
};

window.buildEpisode = function () {
  const T = THREE, E = window.EPISODE;
  K.street();
  const boy = K.boy(); boy.position.set(-1.15, 0, .9); boy.rotation.y = .45;
  // stove (a small gas stove on a wooden table, on the footpath)
  const table = new T.Group(); table.position.set(1.2, 0, 0); K.scene.add(table);
  table.add(K.mesh(new T.BoxGeometry(3.4, .2, 2.2), 0xa0683a, { pos: [0, 1.6, 0], line: 1.02 }));
  for (const [x, z] of [[-1.5, -.9], [1.5, -.9], [-1.5, .9], [1.5, .9]]) table.add(K.mesh(new T.BoxGeometry(.18, 1.6, .18), 0x7a4a24, { pos: [x, .8, z] }));
  table.add(K.mesh(new T.BoxGeometry(2.2, .35, 1.6), 0x2e2e33, { pos: [0, 1.88, 0], line: 1.03 }));
  table.add(K.mesh(new T.CylinderGeometry(.9, .9, .08, 24), 0x111111, { pos: [0, 2.08, 0] }));
  const flame = K.flame(); flame.position.set(1.2, 2.1, 0);
  // the cooker, built from parts
  const base = new T.Vector3(1.2, 2.13, 0);
  const potPts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; potPts.push(new T.Vector2(1.15 + Math.sin(u * Math.PI) * .06 - (u < .08 ? (.08 - u) * 4 : 0), u * 1.6)); }
  const pot = K.mesh(new T.LatheGeometry(potPts, 40), 0xcfd6dc, { mat: { side: T.DoubleSide, transparent: true } }); K.scene.add(pot);
  pot.add(K.mesh(new T.TorusGeometry(1.19, .05, 8, 40), 0xaab3bb, { pos: [0, 1.6, 0], rot: [Math.PI / 2, 0, 0] }));
  const handle = K.mesh(new T.BoxGeometry(.3, .22, 1.3), 0x1c1c1c, { pos: [0, 1.45, -1.75], line: 1.06 }); pot.add(handle);
  const water = K.mesh(new T.CylinderGeometry(1.08, 1.08, .8, 36), 0x6cc3ff, { pos: [0, .45, 0], mat: { transparent: true, opacity: .85 } }); pot.add(water); water.visible = false;
  const ring = K.mesh(new T.TorusGeometry(1.12, .09, 10, 40), 0xe63946, { rot: [Math.PI / 2, 0, 0], line: 1.05 }); K.scene.add(ring);
  const lidPts = [new T.Vector2(0, .42), new T.Vector2(.5, .4), new T.Vector2(.95, .25), new T.Vector2(1.22, .05), new T.Vector2(1.22, 0)];
  const lid = K.mesh(new T.LatheGeometry(lidPts, 40), 0xdfe5ea, { mat: { side: T.DoubleSide, transparent: true } }); K.scene.add(lid);
  lid.add(K.mesh(new T.BoxGeometry(.28, .2, 1.3), 0x1c1c1c, { pos: [0, .12, -1.65], line: 1.06 }));
  const vent = K.mesh(new T.CylinderGeometry(.09, .12, .45, 12), 0x9aa3ab, { pos: [0, .62, 0] }); lid.add(vent);
  const safety = K.mesh(new T.CylinderGeometry(.13, .13, .14, 14), 0xe63946, { pos: [-.55, .36, .25], line: 1.1 }); lid.add(safety);
  const whistle = new T.Group(); K.scene.add(whistle);
  whistle.add(K.mesh(new T.CylinderGeometry(.24, .3, .42, 16), 0x222222, { line: 1.06 }));
  whistle.add(K.mesh(new T.SphereGeometry(.16, 12, 10), 0x222222, { pos: [0, .3, 0] }));
  const steam = K.steam(70, 5); const inner = K.steam(50, 13); const steamSafety = K.steam(40, 9);
  const arrows = [0, 1, 2, 3].map(i => { const a = K.arrow(0xff4d5e, .9); a.visible = false; return a; });
  const heat = K.mesh(new T.SphereGeometry(1, 20, 14), 0xff3b1f, { mat: { transparent: true, opacity: .0, emissive: 0xff2a00 }, shadow: false }); K.scene.add(heat);

  // timeline: each line gets a scene; times come from the voice (E.lines[i].at/dur)
  const L = i => E.lines[i]; const inL = (t, i) => t >= L(i).at && t < L(i).at + L(i).dur;
  const since = (t, i) => t - L(i).at;
  window.renderAt = function (t) {
    const s = i => since(t, i);
    // parts arrive
    const potIn = K.bounce(s(2) / .9), ringIn = K.out(s(3) / .8), lidIn = K.out(s(4) / .8), lidTurn = K.ease((s(4) - .9) / .6), wIn = K.bounce((s(5) - .6) / .8);
    const shown = (x, u) => { x.visible = u > 0; };
    pot.position.set(base.x, base.y + (1 - potIn) * 9, base.z); shown(pot, s(2));
    ring.position.set(base.x, base.y + 1.62 + (1 - ringIn) * 5, base.z + (1 - ringIn) * 3); ring.rotation.z = (1 - ringIn) * 4; shown(ring, s(3));
    lid.position.set(base.x, base.y + 1.62 + (1 - lidIn) * 6, base.z); lid.rotation.y = -1.2 + lidTurn * 1.2; shown(lid, s(4));
    const pressure = K.clamp((s(6) - .5) / 8);                                    // 0..1 rising while heating
    const lift = t > L(10).at && t < L(11).at ? Math.abs(Math.sin(s(10) * 9)) * .35 : 0;
    const stuck = K.clamp(s(11) / 2) * (t < L(12).at + 1.2 ? 1 : 0);
    const shake = stuck ? Math.sin(t * 60) * .05 * stuck : 0;
    pot.position.x += shake; lid.position.x += shake;
    whistle.position.set(base.x + shake, base.y + 1.62 + 1.06 + (1 - wIn) * 6 + lift, base.z); shown(whistle, s(5) - .6);
    water.visible = t > L(6).at; water.material.opacity = .85;
    flame.draw(t, K.clamp(s(6) / .5));
    // steam jets
    steam.position.set(base.x, whistle.position.y + .35, base.z);
    const jet = (t > L(10).at && t < L(11).at) ? 1 : (t > L(13).at ? .35 : 0);
    steam.draw(t, jet, .18, 4);
    steamSafety.position.set(base.x - .55, base.y + 2.05, base.z + .25);
    steamSafety.draw(t, t > L(12).at + 1.2 && t < L(13).at ? 1 : 0, .15, 3);
    // pressure arrows inside (see-through lid moment)
    const showArrows = t > L(7).at && t < L(10).at;
    arrows.forEach((a, i) => { a.visible = showArrows; const ang = i / 4 * 6.28 + t * .6; const k = .9 + .15 * Math.sin(t * 6 + i);
      a.position.set(base.x + Math.cos(ang) * .25, base.y + .9, base.z + Math.sin(ang) * .25); a.rotation.set(0, -ang, -Math.PI / 2); a.scale.setScalar(k * (.45 + .35 * pressure)); });
    const see = (t > L(6).at + 1 && t < L(10).at) ? .35 : 1; pot.material.opacity = see; lid.material.opacity = see; pot.material.depthWrite = see > .9; lid.material.depthWrite = see > .9;
    inner.position.set(base.x, base.y + .95, base.z); inner.draw(t, t > L(6).at + 1 && t < L(10).at ? .4 + pressure * .6 : 0, .35, .9);
    // heat glow when the vent is blocked
    heat.position.set(base.x, base.y + 1.1, base.z); heat.scale.setScalar(1.45); heat.material.opacity = .35 * stuck * (0.7 + .3 * Math.sin(t * 12));
    // host acting
    const talkNow = E.lines.some(l => t >= l.at && t < l.at + l.dur);
    boy.pose(t, { wave: inL(t, 0) ? K.out(s(0) / .4) : (t > L(13).at ? K.out(s(13) / .4) : 0),
      point: [2, 3, 4, 5, 8, 10, 12].some(i => inL(t, i)) ? .9 : 0, talk: talkNow ? 1 : 0,
      shock: (inL(t, 1) || inL(t, 11)) ? .8 : 0, jump: inL(t, 10) ? .4 : 0, look: [6, 7, 8].some(i => inL(t, i)) ? .6 : 0 });
    // camera
    const C = [];
    const key = (i, p, q, off = 0) => C.push([L(i).at + off, p, q]);
    key(0, [0.2, 3.6, 10.5], [0.3, 2.9, 0]); key(0, [0.2, 3.9, 12], [0.3, 2.8, 0], L(0).dur);
    key(1, [-1.0, 3.7, 5.2], [-1.0, 3.2, .9], .3);
    key(2, [1.2, 5.4, 9.5], [1.2, 2.9, 0], .2); key(3, [1.6, 6.2, 7.5], [1.2, 3.3, 0], .2); key(4, [0.6, 6.4, 8.2], [1.2, 3.4, 0], .2);
    key(5, [1.8, 5.6, 6.2], [1.2, 4.0, 0], .2); key(6, [2.6, 3.6, 8.6], [1.0, 2.7, 0], .2); key(7, [1.2, 5.8, 6.4], [1.2, 3.0, 0], .2);
    key(8, [0.4, 4.2, 9.0], [0.6, 3.0, 0], .2); key(9, [0.2, 3.9, 11], [0.3, 2.9, 0], .2); key(10, [1.5, 5.4, 7.2], [1.2, 4.3, 0], .2);
    key(11, [1.2, 4.6, 6.6], [1.2, 3.6, 0], .2); key(12, [0.5, 5.6, 6.0], [0.9, 3.9, 0], .2); key(13, [0.2, 3.6, 11], [0.3, 2.8, 0], .2);
    key(13, [0.2, 3.9, 13], [0.3, 2.8, 0], L(13).dur);
    K.cam(t, C);
    document.getElementById('warn').style.opacity = (t > L(12).at && t < L(13).at) ? 1 : 0;
    document.getElementById('temp').style.opacity = inL(t, 8) ? 1 : 0;
    document.getElementById('tempv').textContent = Math.round(100 + 20 * K.out(s(8) / 2.5)) .toString().replace(/\d/g, d => '০১২৩৪৫৬৭৮৯'[d]) + '°C';
    document.getElementById('title').style.opacity = t < L(1).at + L(1).dur ? 1 : 0;
    K.caption(t, E.lines);
    K.render();
  };
};
