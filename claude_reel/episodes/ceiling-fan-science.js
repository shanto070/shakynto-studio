// Episode: সিলিং ফ্যান বাতাস ঠান্ডা না করে আরাম দেয় কেন? 🤯🌀
window.EPISODE = {
  id: 'ceiling-fan-science',
  title: 'সিলিং ফ্যান বাতাস ঠান্ডা না করে আরাম দেয় কেন? 🤯🌀',
  teaser: 'আর জানো কি, ফ্যান বন্ধ করলে ঘরের তাপমাত্রা আরও বাড়তে পারে! 😳',
  hashtags: ['#BanglaFacts', '#ScienceBangla', '#CeilingFan', '#BanglaReels', '#3DAnimation', '#বিজ্ঞান'],
  lines: [
    { say: 'সিলিং ফ্যান তো বাতাস ঠান্ডা না করে, তবুও গরমে আরাম দেয় কেন?', key: 'ঠান্ডা না করে' },
    { say: 'আর জানো কি, ফ্যান বন্ধ করলে ঘরের তাপমাত্রা আরও বাড়তে পারে!', key: 'তাপমাত্রা' },
    { say: 'চলো, একটা সিলিং ফ্যান বানিয়ে দেখি। প্রথমে ছাদের সাথে লাগানোর মেটাল হুক।', key: 'মেটাল হুক', pops: 1 },
    { say: 'হুকের নিচে শক্তিশালী বৈদ্যুতিক মোটর কেসিং।', key: 'মোটর কেসিং', pops: 1 },
    { say: 'মোটরের ভেতরে তামার তারের কয়েল বা স্টেটর।', key: 'তামার তার', pops: 1 },
    { say: 'মোটরের সাথে যুক্ত হলো ঘূর্ণনের জন্য গোল ক্যাপাসিটর।', key: 'ক্যাপাসিটর', pops: 1 },
    { say: 'এবার একে একে তিনটে বাঁকানো অ্যালুমিনিয়াম ব্লেড লাগালাম।', key: 'ব্লেড', pops: 1 },
    { say: 'নিচে ফ্যানের স্পিড কন্ট্রোল করার জন্য ইলেকট্রনিক রেগুলেটর।', key: 'রেগুলেটর', pops: 1 },
    { say: 'সুইচ অন করতেই ফ্যানটি ঘুরতে শুরু করল!', key: 'ঘুরতে শুরু', pops: 1 },
    { say: 'ফ্যান চালু হলে ব্লেডগুলো বাতাসকে সজোরে নিচের দিকে ঠেলে দেয়।', key: 'নিচের দিকে' },
    { say: 'এই বাতাস আমাদের শরীরের গায়ে লেগে কি ঘটে?', key: 'শরীরের গায়ে' },
    { say: 'আমাদের ত্বকে ঘাম জমে থাকে, যা শরীরকে ঠান্ডা রাখতে চায়।', key: 'ঘাম' },
    { say: 'ফ্যানের বাতাস সেই ঘামকে খুব দ্রুত বাষ্পীভূত করে ফেলে।', key: 'বাষ্পীভূত' },
    { say: 'তরল থেকে বাষ্প হওয়ার সময় ঘাম ত্বক থেকে তাপ শোষণ করে নেয়।', key: 'তাপ শোষণ' },
    { say: 'ফলে আমাদের শরীর সাথে সাথে ঠান্ডা ও আরাম অনুভব করে!', key: 'আরাম অনুভব' },
    { say: 'কি মজার ব্যাপার বলো তো? ফ্যান আসলে বাতাস ঠান্ডা করছে না!', key: 'বাতাস ঠান্ডা' },
    { say: 'ফ্যান শুধু আমাদের শরীরের ঘাম উড়িয়ে দিয়ে তাপমাত্রা কমায়।', key: 'ঘাম উড়িয়ে' },
    { say: 'যদি একটা ফাঁকা ঘরে সারাদিন ফ্যান চালিয়ে রাখা হয়, কী হবে?', key: 'ফাঁকা ঘরে' },
    { say: 'ঘরের তাপমাত্রা কি কমবে? না ভাই, বরং মোটরের উত্তাপে ঘর আরও গরম হবে!', key: 'আরও গরম', warn: true },
    { say: 'কারণ মোটর বিদ্যুৎ শক্তিকে যান্ত্রিক শক্তিতে বদলাতে গিয়ে তাপ তৈরি করে।', key: 'তাপ তৈরি' },
    { say: 'তাই ঘর খালি থাকলে ফ্যান বন্ধ রাখাই বুদ্ধিমানের কাজ।', key: 'বন্ধ রাখাই' },
    { say: 'আজই এই ফিজিক্সের ট্রিকসটা বন্ধুদের সাথে শেয়ার করো।', key: 'শেয়ার করো' },
    { say: 'তোমার ফ্যানের স্পিড কততে চালানো পছন্দ? কমেন্টে জানাও!', key: 'কমেন্টে জানাও' },
    { say: 'বিজ্ঞানভিত্তিক এমন মজার তথ্য পেতে ফলো করো শাকিন্তো!', key: 'ফলো করো' }
  ]
};

window.buildEpisode = function () {
  const T = THREE, E = window.EPISODE;
  K.street();
  const boy = K.boy(); boy.position.set(-1.15, 0, .9); boy.rotation.y = .45;

  // Shop ceiling mount / beam on the right
  const beam = new T.Group(); beam.position.set(1.2, 4.2, 0); K.scene.add(beam);
  beam.add(K.mesh(new T.BoxGeometry(2.2, .3, 2.2), 0x5a3825, { pos: [0, 0, 0], line: 1.02 }));

  // Fan components root
  const fanCenter = new T.Vector3(1.2, 3.4, 0);
  const fanRoot = new T.Group(); fanRoot.position.copy(fanCenter); K.scene.add(fanRoot);

  // Part 1: Hook / Rod
  const hook = K.mesh(new T.CylinderGeometry(.06, .06, .8, 16), 0x94a3b8, { pos: [0, .4, 0] });
  fanRoot.add(hook);

  // Part 2: Motor casing
  const motor = K.mesh(new T.CylinderGeometry(.45, .45, .35, 24), 0x334155, { pos: [0, -.15, 0], line: 1.03 });
  fanRoot.add(motor);

  // Part 3: Copper coil
  const coil = K.mesh(new T.CylinderGeometry(.35, .35, .25, 20), 0xd97706, { pos: [0, -.15, 0], mat: { transparent: true, opacity: 0 } });
  fanRoot.add(coil);

  // Part 4: Capacitor
  const cap = K.mesh(new T.CylinderGeometry(.08, .08, .2, 12), 0xfbbf24, { pos: [.2, .1, 0] });
  fanRoot.add(cap);

  // Part 5: Blades
  const bladeGroup = new T.Group(); bladeGroup.position.set(0, -.25, 0);
  fanRoot.add(bladeGroup);
  for (let i = 0; i < 3; i++) {
    const bRot = (i * Math.PI * 2) / 3;
    const singleBlade = new T.Group(); singleBlade.rotation.y = bRot;
    const bladeMesh = K.mesh(new T.BoxGeometry(1.6, .03, .22), 0xf8fafc, { pos: [.9, 0, 0], rot: [0, 0, .05], line: 1.05 });
    singleBlade.add(bladeMesh);
    bladeGroup.add(singleBlade);
  }

  // Regulator on wall
  const regulator = K.mesh(new T.BoxGeometry(.4, .6, .15), 0x475569, { pos: [0, 1.8, -1.9], line: 1.05 });
  K.scene.add(regulator);

  // Downward air steam particles
  const downAir = K.steam(60, 4); downAir.position.copy(fanCenter);

  // Heat glow for warning line
  const heat = K.mesh(new T.SphereGeometry(.8, 16, 12), 0xff3b1f, { mat: { transparent: true, opacity: 0, emissive: 0xff2a00 }, shadow: false });
  heat.position.copy(fanCenter); K.scene.add(heat);

  const L = i => E.lines[i];
  const inL = (t, i) => t >= L(i).at && t < L(i).at + L(i).dur;
  const since = (t, i) => t - L(i).at;

  window.renderAt = function (t) {
    const s = i => since(t, i);

    // Assembly animations with bounce/out
    const hookIn = K.bounce(s(2) / .7);
    const motorIn = K.bounce(s(3) / .7);
    const coilIn = K.clamp(s(4) / .6);
    const capIn = K.bounce(s(5) / .7);
    const bladeIn = K.out(s(6) / .8);
    const regIn = K.bounce(s(7) / .7);

    hook.scale.setScalar(hookIn);
    motor.scale.setScalar(motorIn);
    coil.material.opacity = coilIn * .9;
    cap.scale.setScalar(capIn);
    bladeGroup.scale.set(bladeIn, bladeIn, bladeIn);
    regulator.scale.setScalar(regIn);

    // Spinning animation starts at line 8
    const spinStart = t > L(8).at ? s(8) : 0;
    const speed = spinStart > 0 ? K.lerp(0, 18, K.clamp(spinStart / 1.5)) : 0;
    bladeGroup.rotation.y = spinStart * speed;

    // See-through motor during coil explanation
    const see = (t > L(4).at && t < L(6).at) ? .4 : 1;
    motor.material.opacity = see; motor.material.transparent = see < 1; motor.material.depthWrite = see > .9;

    // Air stream when running
    const running = t > L(8).at ? 1 : 0;
    downAir.position.set(fanCenter.x, fanCenter.y - .5, fanCenter.z);
    downAir.draw(t, running, .4, 2.5);

    // Heat warning at line 18
    const warningActive = t > L(18).at && t < L(21).at ? 1 : 0;
    heat.material.opacity = warningActive * (.4 + .2 * Math.sin(t * 15));

    // Host animations
    const talkNow = E.lines.some(l => t >= l.at && t < l.at + l.dur);
    boy.pose(t, {
      wave: inL(t, 0) ? K.out(s(0) / .4) : (t > L(23).at ? K.out(s(23) / .4) : 0),
      point: [2, 3, 4, 5, 6, 7, 9, 10, 18].some(i => inL(t, i)) ? .9 : 0,
      talk: talkNow ? 1 : 0,
      shock: (inL(t, 1) || inL(t, 18)) ? .8 : 0,
      jump: inL(t, 14) ? .4 : 0,
      look: [9, 10, 11, 12, 13].some(i => inL(t, i)) ? .6 : 0
    });

    // Camera keyframes
    const C = [];
    const key = (i, p, q, off = 0) => C.push([L(i).at + off, p, q]);

    key(0, [0.2, 3.6, 10.5], [0.3, 2.9, 0]);
    key(0, [0.2, 3.9, 12], [0.3, 2.8, 0], L(0).dur);
    key(1, [-1.0, 3.7, 5.2], [-1.0, 3.2, .9], .3);
    key(2, [1.2, 5.4, 9.5], [1.2, 3.4, 0], .2);
    key(3, [1.6, 5.8, 7.5], [1.2, 3.4, 0], .2);
    key(4, [1.2, 4.4, 6.0], [1.2, 3.4, 0], .2);
    key(5, [1.5, 4.8, 6.5], [1.2, 3.4, 0], .2);
    key(6, [0.6, 5.2, 8.2], [1.2, 3.4, 0], .2);
    key(7, [2.2, 3.2, 6.0], [1.8, 2.2, -1.5], .2);
    key(8, [1.2, 2.8, 6.5], [1.2, 3.2, 0], .2);
    key(9, [1.2, 2.2, 5.5], [1.2, 3.4, 0], .2);
    key(10, [-0.5, 3.2, 6.0], [0.5, 3.0, 0], .2);
    key(11, [0.2, 3.5, 7.0], [0.3, 2.9, 0], .2);
    key(12, [0.8, 4.0, 6.0], [1.0, 3.2, 0], .2);
    key(13, [1.2, 4.5, 7.0], [1.2, 3.4, 0], .2);
    key(14, [0.2, 3.6, 9.0], [0.3, 2.9, 0], .2);
    key(15, [-1.0, 3.7, 5.2], [-1.0, 3.2, .9], .2);
    key(16, [0.2, 3.9, 10], [0.3, 2.9, 0], .2);
    key(17, [0.2, 3.9, 10], [0.3, 2.9, 0], .2);
    key(18, [1.2, 4.2, 6.0], [1.2, 3.4, 0], .2);
    key(19, [0.5, 4.0, 7.0], [0.8, 3.2, 0], .2);
    key(20, [0.2, 3.6, 8.5], [0.3, 2.9, 0], .2);
    key(21, [-1.0, 3.7, 5.2], [-1.0, 3.2, .9], .2);
    key(22, [0.2, 3.6, 9.5], [0.3, 2.9, 0], .2);
    key(23, [0.2, 3.9, 11], [0.3, 2.8, 0], .2);
    key(23, [0.2, 3.9, 13], [0.3, 2.8, 0], L(23).dur);

    K.cam(t, C);

    document.getElementById('warn').style.opacity = (t >= L(18).at && t < L(21).at) ? 1 : 0;
    document.getElementById('temp').style.opacity = 0;
    document.getElementById('title').style.opacity = t < L(1).at + L(1).dur ? 1 : 0;
    K.caption(t, E.lines);
    K.render();
  };
};