// The Lighthouse That Had to Move (v2) — Cape Hatteras, 1870 to 1999.
// Illustrative reconstruction. World units are feet. +x points out to sea,
// +z runs south along the beach, y is up. The 1870 site is the origin.
// Event times live in film.json as shot.hits (seconds on the film clock), so
// a new narration take only needs new numbers there.
const PAD = 6;
const DIR = V(-0.515, 0, 0.857).normalize();
const MOVE = 2900;
const NEW = DIR.clone().multiplyScalar(MOVE);
const noiseData = Float32Array.from({ length: 65536 }, () => rnd() * 2 - 1);
function noise(u, v) {
  let x = floor(u),
    y = floor(v),
    a = smooth(u - x),
    b = smooth(v - y),
    n = (x, y) => noiseData[(x & 255) + ((y & 255) << 8)];
  return lerp(lerp(n(x, y), n(x + 1, y), a), lerp(n(x, y + 1), n(x + 1, y + 1), a), b);
}
const fb = (x, y) => noise(x, y) * 0.6 + noise(2.3 * x, 2.3 * y) * 0.28 + noise(6 * x, 6 * y) * 0.12;
const shoreX = (z, s) => s + 60 * sin(z * 0.0012) + 25 * sin(z * 0.004);
function segDist(x, z) {
  const k = max(-40, min(MOVE + 40, x * DIR.x + z * DIR.z));
  return hypot(x - DIR.x * k, z - DIR.z * k);
}
let SHORE = 1500,
  TRACK = false;
function groundY(x, z, s = SHORE, track = TRACK) {
  const d = shoreX(z, s) - x;
  let y;
  if (d < 0) y = max(-10, d * 0.055);
  else {
    const crest = 140 + 25 * fb(z / 260, 4.1);
    y = min(d * 0.05, 4.0);
    y += (7 + 4 * fb(z / 180, 2.2)) * exp(-(((d - crest) / 48) ** 2));
    y += 2.2 * exp(-(((d - crest - 120) / 70) ** 2)) * (0.6 + 0.6 * fb(z / 120, 7.3));
    y += S(d, 260, 560) * (2.4 + 3.2 * fb(x / 420, z / 420) + 1.1 * fb(x / 70, z / 70));
  }
  const site = min(hypot(x, z), hypot(x - NEW.x, z - NEW.z));
  let m = 1 - S(site, 45, 100);
  if (track) m = max(m, 1 - S(segDist(x, z), 38, 85));
  if (d < 20) m *= S(d, -10, 20);
  return lerp(y, PAD, m);
}
// [sand, grass, wet, dirt]
function groundMix(x, z, s = SHORE, track = TRACK) {
  const d = shoreX(z, s) - x;
  const wet = 1 - S(d, 6, 34);
  const patch = 0.5 + 0.5 * fb(x / 150 + 3, z / 150);
  const veg = S(d, 140, 280 + 120 * patch) * (0.6 + 0.4 * S(patch, 0.25, 0.6));
  const site = min(hypot(x, z), hypot(x - NEW.x, z - NEW.z));
  let dirt = 1 - S(site, 34, 70);
  if (track) dirt = max(dirt, 1 - S(segDist(x, z), 30, 70));
  // a worn footpath from the 1870 tower toward the beach
  dirt = max(dirt, (1 - S(abs(z - 20 * sin(x / 140)), 4, 10)) * S(x, 40, 60) * (1 - S(d, 160, 200)) * 0.8);
  const sand = (1 - wet) * (1 - veg);
  return [sand * (1 - dirt), veg * (1 - wet) * (1 - dirt), wet, dirt * (1 - wet)];
}

let ground, water, foam = [], skyM, skies = {}, light, towerG, body, frameG, jacksG,
  crib = [], liftJacks = [], pushG, pushRods = [], clamps = [], trackG, oldFound, newFound,
  beam, lampMat, glassMat, oats, turf, weed, bags, groins, stones, fog;

function warp(u, a0, a1, k0, k1, s0, s1) {
  if (u < s0) return lerp(a0, k0, u / s0);
  if (u > s1) return lerp(k1, a1, (u - s1) / (1 - s1));
  return lerp(k0, k1, (u - s0) / (s1 - s0));
}
const GX = 300,
  GZ = 340;
function buildGround() {
  const geo = grid(GX, GZ, (u, v) => {
    const x = warp(u, -3600, 3000, -1900, 1700, 0.12, 0.9),
      z = warp(v, -2600, 4800, -900, 3400, 0.1, 0.9);
    return [x, 0, z, 0, 0];
  });
  geo.setAttribute("splat", new T.BufferAttribute(new Float32Array(geo.attributes.position.count * 4), 4));
  ground = mesh(geo, splatMaterial(groundSet({
    sand: { light: "#b9a57e", mid: "#a4906a", dark: "#877451" },
    grass: { dry: "#7e7b47", lush: "#4f6a32", deep: "#2e4425" },
  }), { rep: [55, 38, 70, 45], macro: 1300 }));
  ground.receiveShadow = true;
  const back = mesh(new T.PlaneGeometry(14000, 30000), std({ color: ncol("#5d6b3c"), roughness: 1 }));
  back.rotation.x = -PI / 2;
  back.position.set(-3600 - 7000 + 30, 6, 1200);
}
function buildSea() {
  const geo = grid(150, 160, (u, v) => {
    const x = warp(u, -700, 12000, -700, 2800, 0, 0.85),
      z = warp(v, -9000, 11000, -2600, 4800, 0.12, 0.88);
    return [x, 0, z, 0, 0];
  });
  geo.setAttribute("shallow", new T.BufferAttribute(new Float32Array(geo.attributes.position.count), 1));
  water = mesh(geo, waterMaterial({ deep: "#1d4d5e", shallow: "#5c9c96", sky: "#d6dfdf", skyTop: "#8aaac2", sun: [0.35, 0.32, -0.88], rep: 70, chop: 0.5 }));
  water.frustumCulled = false;
  const lace = foamCanvas(1024, 128, 93);
  for (const [off, w, op] of [[-2, 26, 0.95], [40, 30, 0.75], [120, 44, 0.55], [230, 40, 0.35]]) {
    const n = 300,
      pos = [], uv = [], idx = [], zs = [];
    for (let i = 0; i <= n; i++) {
      const z = lerp(-2600, 4800, i / n);
      for (let k = 0; k < 2; k++) {
        pos.push(0, 0.3, z);
        uv.push((i / n) * 40, k);
        zs.push(z);
      }
      if (i < n) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
    }
    const g = new T.BufferGeometry();
    g.setIndex(idx);
    g.setAttribute("position", new T.Float32BufferAttribute(pos, 3));
    g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
    const t = ctex(lace, 1);
    t.wrapT = T.ClampToEdgeWrapping;
    t.repeat.set(1, 1);
    const m = mesh(g, basic({ map: t, transparent: true, opacity: op, depthWrite: false, side: T.DoubleSide }));
    m.userData = { z: zs, off, w, op };
    m.frustumCulled = false;
    m.renderOrder = 2;
    foam.push(m);
  }
}
let lastShore = null;
function setShore(s, track = TRACK, t = 0) {
  SHORE = s;
  TRACK = track;
  const key = s.toFixed(1) + track;
  if (key !== lastShore) {
    lastShore = key;
    const g = ground.geometry,
      p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setY(i, groundY(p.getX(i), p.getZ(i)));
    p.needsUpdate = true;
    g.computeVertexNormals();
    splatAttr(g, (x, y, z) => groundMix(x, z));
    const wp = water.geometry.attributes.position,
      sh = water.geometry.attributes.shallow;
    for (let i = 0; i < wp.count; i++) sh.setX(i, 1 - S(wp.getX(i) - shoreX(wp.getZ(i), s), 0, 520));
    sh.needsUpdate = true;
    for (const f of [oats, turf, weed]) if (f) f.userData.relayout();
  }
  // surf: the lines breathe in and out, the swash runs up the beach
  foam.forEach((f, k) => {
    const p = f.geometry.attributes.position,
      { off, w } = f.userData,
      run = k == 0 ? 9 * sin(t * 0.8) : 6 * sin(t * 0.6 + k * 1.7);
    for (let i = 0; i < p.count; i++) {
      const z = f.userData.z[i];
      p.setXYZ(i, shoreX(z, s) + off + run + (i % 2) * w, 0.3 + (k == 0 ? 0.25 : 0), z);
    }
    p.needsUpdate = true;
    f.material.map.offset.x = t * (0.01 + k * 0.004);
    f.material.opacity = f.userData.op * (0.75 + 0.25 * sin(t * (0.7 + k * 0.3) + k));
  });
}
function buildPlants() {
  // sea oats on the dunes, turf inland and around the sites
  const N1 = 70000,
    N2 = 60000,
    px = new Float32Array(N1 + N2),
    pz = new Float32Array(N1 + N2);
  for (let i = 0; i < N1; i++) {
    const near = i < N1 * 0.55;
    px[i] = near ? lerp(-500, 1700, rnd()) : lerp(-1300, 1700, rnd());
    pz[i] = near ? lerp(-500, 500, rnd()) : lerp(-1400, 3200, rnd());
  }
  for (let i = N1; i < N1 + N2; i++) {
    const k = rnd(),
      a = rnd() * PI * 2,
      r = sqrt(rnd());
    if (k < 0.45) (px[i] = NEW.x + cos(a) * r * 420), (pz[i] = NEW.z + sin(a) * r * 420);
    else if (k < 0.7) (px[i] = cos(a) * r * 360), (pz[i] = sin(a) * r * 360);
    else (px[i] = lerp(-1700, 200, rnd())), (pz[i] = lerp(-600, 3300, rnd()));
  }
  oats = grassField({
    count: N1,
    canvas: bladeCanvas(256, { colors: ["#8e9a55", "#a6a465", "#7a8a45", "#c2b276", "#b9a86a"], blades: 34, seedN: 63, seed_heads: true, base: "#7d7b4d" }),
    size: [3.2, 3.6],
    tint: ["#ffffff", "#f2ead0", "#e6e3c4", "#fff0cc"],
    sway: 0.35,
    place: (i) => {
      const x = px[i], z = pz[i], w = groundMix(x, z), d = shoreX(z, SHORE) - x;
      if (hypot(x - NEW.x, z - NEW.z) < 140) return null;
      const dune = d > 90 && d < 420 ? 0.55 : 0;
      const dens = max(w[1], dune) * (1 - w[3]) * (1 - w[2]);
      return hash2(i, 5, 17) < dens * 0.9 ? [x, z, 0.8 + 0.5 * hash2(i, 6, 17)] : null;
    },
    height: (x, z) => groundY(x, z),
  });
  turf = grassField({
    count: N2,
    canvas: bladeCanvas(256, { colors: ["#5f7a37", "#6f8b40", "#4c6a2c", "#879a4c"], blades: 60, seedN: 67, base: "#55683a" }),
    size: [2.6, 1.5],
    tint: ["#ffffff", "#e7efd2", "#dfe5c4"],
    sway: 0.12,
    place: (i) => {
      i += N1;
      const x = px[i], z = pz[i], w = groundMix(x, z);
      if (hypot(x - NEW.x, z - NEW.z) < 100) return null;
      const dens = w[1] * (1 - w[3]);
      return hash2(i, 7, 19) < dens ? [x, z, 0.8 + 0.6 * hash2(i, 8, 19)] : null;
    },
    height: (x, z) => groundY(x, z),
  });
  // artificial seaweed: dark fronds in the shallows, shown only in the defences shot
  weed = grassField({
    count: 5000,
    canvas: bladeCanvas(256, { colors: ["#2f3b24", "#3b4428", "#24301f"], blades: 22, seedN: 71 }),
    size: [3, 4],
    sway: 0.6,
    place: (i) => {
      if (!weed || !weed.userData.on) return null;
      const z = lerp(-260, 260, hash2(i, 1, 23)),
        x = shoreX(z, SHORE) + 25 + 70 * hash2(i, 2, 23);
      return [x, z, 1];
    },
    height: () => -2.2,
  });
  weed.userData.on = false;
  forest({
    count: 2600,
    kind: "broad",
    scale: 34,
    leaves: ["#ffffff", "#d8dcc8", "#c9cfb8", "#e2dcc4"],
    place: () => {
      for (let tries = 0; tries < 30; tries++) {
        const x = lerp(-3500, -700, rnd()),
          z = lerp(-2400, 4600, rnd());
        if (segDist(x, z) < 160 || hypot(x - NEW.x, z - NEW.z) < 300) continue;
        if (fb(x / 520, z / 520) < -0.1 && x > -1600) continue;
        return [x, z, 0.7 + 0.6 * rnd()];
      }
      return null;
    },
    height: (x, z) => groundY(x, z, 1500, false) - 1,
  });
}
function stripeCanvas() {
  return canv(1024, 4096, (d, w, h) => {
    d.fillStyle = "#efece2";
    d.fillRect(0, 0, w, h);
    const turns = 2.0;
    d.fillStyle = "#17191c";
    for (let y = 0; y < h; y++) {
      const v = 1 - y / h;
      for (let k = -3; k < 6; k++) d.fillRect(((k - turns * v) / 2) * w, y, 0.25 * w + 1, 1);
    }
    // brick courses and joints
    for (let y = 0, r = 0; y < h; y += 9, r++) {
      d.fillStyle = "rgba(0,0,0,.07)";
      d.fillRect(0, y, w, 1.2);
      for (let x = (r % 2) * 12; x < w; x += 24) d.fillRect(x, y, 1, 9);
    }
    // weathering: soft streaks running down from the gallery and windows
    for (let i = 0; i < 260; i++) {
      const x = rnd() * w,
        y0 = rnd() * h * 0.4,
        L = 200 + rnd() * 1400,
        g = d.createLinearGradient(0, y0, 0, y0 + L);
      g.addColorStop(0, "rgba(70,60,50,.10)");
      g.addColorStop(1, "rgba(70,60,50,0)");
      d.fillStyle = g;
      d.fillRect(x, y0, 2 + rnd() * 6, L);
    }
    for (let i = 0; i < 14000; i++) {
      d.fillStyle = rnd() < 0.5 ? "rgba(60,50,40,.06)" : "rgba(255,255,255,.06)";
      d.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 5, 2 + rnd() * 6);
    }
    for (let k = 0; k < 9; k++) {
      const y = h * (0.1 + k * 0.095),
        x = w * (0.5 + 0.08 * (k % 2));
      d.fillStyle = "#c9c2b0";
      d.fillRect(x - 3, y - 3, 34, 70);
      d.fillStyle = "#23272c";
      d.fillRect(x, y, 28, 64);
    }
  });
}
function graniteCanvas(tone = "#a7a39b") {
  const f = fbm(512, { base: 8, octaves: 5, seedN: 131 });
  const cv = rampCanvas(512, f, [[0, "#6f6c66"], [0.5, tone], [1, "#d2cfc6"]], 0.5);
  const d = cv.getContext("2d");
  for (let i = 0; i < 9000; i++) {
    d.fillStyle = rnd() < 0.5 ? "rgba(20,20,20,.35)" : "rgba(255,255,255,.35)";
    d.fillRect(rnd() * 512, rnd() * 512, 1.5, 1.5);
  }
  return cv;
}
function buildTower() {
  towerG = add(new T.Group());
  body = add(new T.Group(), towerG);
  const gran = ctex(graniteCanvas(), 1),
    brickCv = canv(512, 512, (d, w, h) => {
      d.fillStyle = "#94472f";
      d.fillRect(0, 0, w, h);
      for (let y = 0, r = 0; y < h; y += 16, r++)
        for (let x = (r % 2) * 22 - 22; x < w; x += 44) {
          d.fillStyle = `hsl(${12 + rnd() * 8},${45 + rnd() * 15}%,${30 + rnd() * 10}%)`;
          d.fillRect(x + 1, y + 1, 42, 14);
        }
    }),
    brick = std({ map: ctex(brickCv, 1), roughness: 0.9 }),
    granite = std({ map: gran, roughness: 0.92 }),
    iron = std({ color: ncol("#2a2c2f"), roughness: 0.5, metalness: 0.2 }),
    sh = (m) => ((m.castShadow = true), (m.receiveShadow = true), m);
  brick.map.repeat.set(3, 1);
  const plinth = sh(mesh(new T.CylinderGeometry(18, 19, 4, 8), granite, body));
  plinth.position.y = 2;
  const base = sh(mesh(new T.CylinderGeometry(15.6, 16.6, 13, 8), brick, body));
  base.position.y = 10.5;
  const cap = sh(mesh(new T.CylinderGeometry(16.4, 16.4, 1.4, 8), granite, body));
  cap.position.y = 17.7;
  const door = mesh(new T.BoxGeometry(1, 9, 5), iron, body);
  door.position.set(16, 8.5, 0);
  const shaft = sh(mesh(new T.CylinderGeometry(9.4, 14.2, 150, 96, 8, true), std({ map: ctex(stripeCanvas(), 1), roughness: 0.75 }), body));
  shaft.position.y = 18.4 + 75;
  const y0 = 168.4;
  const deck = sh(mesh(new T.CylinderGeometry(12.4, 10, 2.6, 32), iron, body));
  deck.position.y = y0 + 1.3;
  for (let i = 0; i < 48; i++) {
    const a = (i / 48) * PI * 2,
      post = mesh(new T.BoxGeometry(0.22, 3.6, 0.22), iron, body);
    post.position.set(12 * cos(a), y0 + 4.4, 12 * sin(a));
  }
  for (const yy of [y0 + 6.2, y0 + 4.2]) {
    const rail = mesh(new T.TorusGeometry(12, 0.18, 6, 64), iron, body);
    rail.rotation.x = PI / 2;
    rail.position.y = yy;
  }
  const watch = sh(mesh(new T.CylinderGeometry(8, 8.4, 11, 16), iron, body));
  watch.position.y = y0 + 8;
  const deck2 = mesh(new T.CylinderGeometry(9.6, 9.2, 1.2, 32), iron, body);
  deck2.position.y = y0 + 14;
  glassMat = std({ color: ncol("#a8bec2"), roughness: 0.1, metalness: 0.3, emissive: ncol("#000000") });
  const lantern = mesh(new T.CylinderGeometry(6.4, 6.4, 11, 16, 1, true), glassMat, body);
  lantern.position.y = y0 + 20;
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * PI * 2,
      m = mesh(new T.BoxGeometry(0.35, 11, 0.35), iron, body);
    m.position.set(6.45 * cos(a), y0 + 20, 6.45 * sin(a));
  }
  lampMat = basic({ color: ncol("#d8d2bf") });
  const lamp = mesh(new T.SphereGeometry(2.6, 16, 12), lampMat, body);
  lamp.position.y = y0 + 20;
  const dome = sh(mesh(new T.SphereGeometry(7, 24, 12, 0, PI * 2, 0, PI / 2), iron, body));
  dome.position.y = y0 + 25.5;
  const ball = mesh(new T.SphereGeometry(1.4, 12, 8), iron, body);
  ball.position.y = y0 + 33.4;
  const rod = mesh(new T.CylinderGeometry(0.15, 0.15, 6, 6), iron, body);
  rod.position.y = y0 + 37;
  const fade = tex(canv(4, 256, (d, w, h) => {
    const g = d.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, "#000");
    g.addColorStop(0.55, "#2a261d");
    g.addColorStop(1, "#fff6dc");
    d.fillStyle = g;
    d.fillRect(0, 0, w, h);
  }));
  fade.wrapS = fade.wrapT = T.ClampToEdgeWrapping;
  beam = mesh(new T.CylinderGeometry(20, 1.0, 2600, 32, 1, true), basic({ color: ncol("#fff0c0"), map: fade, transparent: true, opacity: 0.15, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, fog: false }), body);
  beam.geometry.translate(0, 1300, 0);
  beam.geometry.rotateZ(-PI / 2);
  beam.position.y = y0 + 20;
  beam.visible = false;
  // steel frame, dollies, jacks
  frameG = add(new T.Group(), towerG);
  const steel = std({ color: ncol("#7a8088"), roughness: 0.5, metalness: 0.15 }),
    yellow = std({ color: ncol("#d4a024"), roughness: 0.5, metalness: 0.3 });
  for (let i = -2; i <= 2; i++) {
    const m = mesh(new T.BoxGeometry(46, 2.6, 2), steel, frameG);
    m.position.set(0, 1.3, i * 7);
    m.castShadow = true;
  }
  for (let i = -3; i <= 3; i++) {
    const m = mesh(new T.BoxGeometry(2, 1.6, 34), steel, frameG);
    m.position.set(i * 6.6, 3.2, 0);
    m.castShadow = true;
  }
  for (let i = -2; i <= 2; i++)
    for (let j = -2; j <= 2; j++) {
      const m = mesh(new T.BoxGeometry(2.4, 1.2, 4), yellow, frameG);
      m.position.set(i * 7.1, -0.55, j * 7);
    }
  jacksG = add(new T.Group(), scene);
  const redM = std({ color: ncol("#a8332a"), roughness: 0.5, metalness: 0.3 }),
    woodCv = canv(256, 256, (d, w, h) => {
      d.fillStyle = "#8a6a45";
      d.fillRect(0, 0, w, h);
      for (let i = 0; i < 90; i++) {
        d.fillStyle = `rgba(${60 + rnd() * 40},${40 + rnd() * 30},20,.25)`;
        d.fillRect(0, rnd() * h, w, 1 + rnd() * 2);
      }
    }),
    timber = std({ map: ctex(woodCv, 1), roughness: 0.95 });
  for (let i = -2; i <= 2; i++)
    for (let j of [-1, 1]) {
      const jack = mesh(new T.CylinderGeometry(0.9, 1.1, 1, 12), redM, jacksG);
      jack.userData = { x: i * 7, z: j * 13 };
      liftJacks.push(jack);
      for (let k = 0; k < 6; k++) {
        const b = mesh(new T.BoxGeometry(5, 0.98, 1.6), timber, jacksG);
        b.position.set(i * 7 + 2.6, PAD + 0.5 + k, j * 13 + (k % 2 ? 1.4 : -1.4));
        b.rotation.y = k % 2 ? PI / 2 : 0;
        b.userData.k = k;
        b.castShadow = true;
        crib.push(b);
      }
    }
  pushG = add(new T.Group(), scene);
  for (let i = -2; i <= 2; i++) {
    const clamp = mesh(new T.BoxGeometry(2.6, 1.6, 2.2), yellow, pushG),
      rod2 = mesh(new T.CylinderGeometry(0.45, 0.45, 1, 10), steel, pushG),
      barrel = mesh(new T.CylinderGeometry(0.75, 0.75, 1, 12), redM, pushG);
    clamps.push(clamp);
    pushRods.push([rod2, barrel, i * 7.1]);
  }
  // track
  trackG = add(new T.Group());
  const L = MOVE + 120,
    mats = mesh(new T.BoxGeometry(46, 1.5, L), std({ map: ctex(woodCv, 1), roughness: 0.95 }), trackG);
  mats.material.map.repeat.set(4, 60);
  mats.position.set(0, PAD + 0.75, L / 2 - 60);
  mats.receiveShadow = true;
  const rail = std({ color: ncol("#6b7179"), roughness: 0.45, metalness: 0.15 });
  for (let i = -2; i <= 2; i++) {
    const r = mesh(new T.BoxGeometry(1.4, 3, L), rail, trackG);
    r.position.set(i * 7.1, PAD + 3, L / 2 - 60);
    r.receiveShadow = r.castShadow = true;
  }
  trackG.rotation.y = Math.atan2(DIR.x, DIR.z);
  // foundations
  oldFound = mesh(new T.CylinderGeometry(19.5, 21, PAD + 0.2, 8), granite);
  oldFound.position.y = PAD / 2 - 0.1;
  oldFound.receiveShadow = true;
  newFound = mesh(new T.CylinderGeometry(21, 22, PAD + 0.2, 8), std({ map: ctex(graniteCanvas("#bdb8ad"), 1), roughness: 0.9 }));
  newFound.position.set(NEW.x, PAD / 2 - 0.1, NEW.z);
  newFound.receiveShadow = true;
}
function buildDefences() {
  // sandbags along the beach in front of the tower
  const bag = new T.SphereGeometry(1, 12, 8);
  bag.scale(5, 1.8, 3);
  bags = new T.InstancedMesh(bag, std({ color: ncol("#b9ab88"), roughness: 1 }), 900);
  bags.castShadow = bags.receiveShadow = true;
  add(bags);
  groins = add(new T.Group());
  const conc = std({ map: ctex(graniteCanvas("#b7b3a8"), 1), roughness: 0.95 });
  for (const z of [-420, -40, 360]) {
    const g = mesh(new T.BoxGeometry(230, 5, 9), conc, groins);
    g.userData.z = z;
    g.castShadow = g.receiveShadow = true;
  }
  // the keepers' stones, set in an arc in front of the new site
  stones = add(new T.Group());
  const sm = std({ map: ctex(graniteCanvas("#9f9b93"), 1), roughness: 0.85 });
  for (let k = 0; k < 13; k++) {
    const a = -0.95 + (k / 12) * 1.9,
      st = mesh(new T.BoxGeometry(2.2, 3.2 + 0.6 * hash2(k, 1, 5), 5.2), sm, stones);
    st.position.set(NEW.x + 62 * cos(a), PAD + 1.4, NEW.z + 62 * sin(a));
    st.rotation.y = -a;
    st.castShadow = st.receiveShadow = true;
  }
}
function layBags(s, show) {
  const m4 = new T.Matrix4(),
    q = new T.Quaternion();
  let n = 0;
  if (show > 0)
    for (let i = 0; i < 300 && n < 900; i++) {
      const z = -240 + i * 5.6,
        x0 = shoreX(z, s) - 42;
      if (z > 240) break;
      for (let r = 0; r < 3; r++) {
        if (hash2(i, r, 3) > show * 1.2) continue;
        q.setFromAxisAngle(V(0, 1, 0), PI / 2 + (hash2(i, r, 9) - 0.5) * 0.25);
        m4.compose(V(x0 + r * 2.5, groundY(x0, z) + 1.5 + r * 3.1, z + (r % 2) * 2.8), q, V(1, 1, 1));
        bags.setMatrixAt(n++, m4);
      }
    }
  bags.count = n;
  bags.instanceMatrix.needsUpdate = true;
}
async function prepare() {
  filmic({ exposure: 0.8 });
  fog = scene.fog = new T.Fog(ncol("#cfd8d6"), 2200, 8200);
  skies.day = skyDome({ stops: [[0, "#4f7fae"], [0.55, "#93b4cf"], [1, "#d2dadb"], [1.2, "#cfd6d6"]], clouds: 0.46, sunAz: 0.62, sunEl: 0.32 });
  skies.storm = skyDome({ stops: [[0, "#3c4652"], [0.7, "#69737a"], [1, "#8f9592"], [1.2, "#7d827f"]], clouds: 0.85, cloudColor: "#9aa1a4", cloudShade: "#3f474e", sunGlow: "#8d9497", seedN: 107 });
  skies.dusk = skyDome({ stops: [[0, "#1d2a45"], [0.5, "#55557a"], [0.86, "#d38b66"], [1, "#f4bb82"], [1.2, "#6b5552"]], clouds: 0.38, cloudColor: "#f1b08a", cloudShade: "#5a4a63", sunAz: 0.3, sunEl: 0.06, sunGlow: "#ffd09a", seedN: 111 });
  skies.gold = skyDome({ stops: [[0, "#4f78a6"], [0.6, "#a7bccb"], [1, "#e3cfae"], [1.2, "#d9c7a8"]], clouds: 0.36, cloudColor: "#fff1da", cloudShade: "#9a9aa8", sunAz: 0.28, sunEl: 0.14, sunGlow: "#ffdca8", seedN: 113 });
  light = daylight({ sun: [0.45, 0.62, -0.55], shadows: true, shadowBox: 300, mapSize: 2048 });
  buildGround();
  buildSea();
  buildTower();
  buildDefences();
  buildPlants();
  camera.near = 0.6;
  camera.far = 9000;
  setShore(1500, false);
}

// ---------- moods ----------
const MOODS = {
  day: { sky: "day", fog: "#d2dadb", near: 2400, sun: [0.45, 0.62, -0.55], sunC: "#fff0d8", sunI: 1.5, hemiS: "#bcd2e2", hemiG: "#6e624a", hemiI: 0.42, deep: "#1d4d5e", shallow: "#5c9c96", wsky: "#dbe3e2", wtop: "#8aaac2", chop: 0.45, sway: 1 },
  storm: { sky: "storm", fog: "#8a908e", near: 600, sun: [0.2, 0.9, -0.3], sunC: "#c9cfd2", sunI: 0.7, hemiS: "#9aa4aa", hemiG: "#4c4a42", hemiI: 1.1, deep: "#22393f", shallow: "#4d6a66", wsky: "#8e9596", wtop: "#5a646b", chop: 1.25, sway: 2.6 },
  grey: { sky: "storm", fog: "#8f9593", near: 1300, sun: [0.3, 0.8, -0.4], sunC: "#e6e6e0", sunI: 1.2, hemiS: "#aab4b9", hemiG: "#5e5a50", hemiI: 0.85, deep: "#27474f", shallow: "#5a7f7a", wsky: "#b3b9b9", wtop: "#7a858c", chop: 0.8, sway: 1.6 },
  dusk: { sky: "dusk", fog: "#cfa08a", near: 1500, sun: [-0.85, 0.16, 0.5], sunC: "#ffb985", sunI: 1.4, hemiS: "#8f86a8", hemiG: "#4a3a35", hemiI: 0.6, deep: "#1f3346", shallow: "#4d6677", wsky: "#e0a58a", wtop: "#4d5577", chop: 0.4, sway: 0.8 },
  gold: { sky: "gold", fog: "#e0cdae", near: 2200, sun: [-0.7, 0.3, 0.55], sunC: "#ffd29a", sunI: 1.6, hemiS: "#b7c8d6", hemiG: "#6e5e44", hemiI: 0.5, deep: "#204a5c", shallow: "#609a94", wsky: "#f0dcc0", wtop: "#7e9fbd", chop: 0.4, sway: 1 },
};
function mood(name, t, near, far) {
  const m = MOODS[name];
  for (const k in skies) skies[k].visible = k == m.sky;
  skyFollow(skies[m.sky]);
  fog.color.copy(ncol(m.fog));
  fog.near = near ?? m.near;
  fog.far = far ?? fog.near + 6200;
  light.sun.color.copy(ncol(m.sunC));
  light.sun.intensity = m.sunI;
  light.hemi.color.copy(ncol(m.hemiS));
  light.hemi.groundColor.copy(ncol(m.hemiG));
  light.hemi.intensity = m.hemiI;
  const s = V(...m.sun).normalize(),
    tp = towerG.position;
  light.sun.position.set(tp.x + s.x * 3000, tp.y + s.y * 3000, tp.z + s.z * 3000);
  light.sun.target.position.copy(tp);
  light.sun.target.updateMatrixWorld();
  const u = water.material.uniforms;
  u.uDeep.value.copy(ncol(m.deep));
  u.uShallow.value.copy(ncol(m.shallow));
  u.uSky.value.copy(ncol(m.wsky));
  u.uSkyTop.value.copy(ncol(m.wtop));
  u.uSun.value.copy(s);
  u.uSunCol.value.copy(ncol(m.sunC));
  u.uChop.value = m.chop;
  u.uGlint.value = name == "storm" ? 0.1 : 1;
  windTime(t * (m.sway > 2 ? 1.7 : 1));
  for (const f of [oats, turf]) {
    const sh = f.material;
    if (sh.userData.sway == null) sh.userData.sway = 1;
  }
  const dusk = name == "dusk";
  lampMat.color.copy(ncol(dusk ? "#fff0c0" : "#d8d2bf"));
  glassMat.emissive.copy(ncol(dusk ? "#7a6a3a" : "#000000"));
  beam.visible = dusk;
  beam.rotation.y = -t * 0.84 + 2.1;
}
function place(pos, lift, frame) {
  towerG.position.set(pos.x, PAD + lift, pos.z);
  frameG.visible = frame;
  body.position.y = frame ? 3.9 : 0;
}
function rig({ jacks = false, lift = 0, push = false, stroke = 0, track = false, along = 0 } = {}) {
  jacksG.visible = jacks;
  pushG.visible = push;
  trackG.visible = track;
  oldFound.visible = along < 60;
  newFound.visible = track || along > 0;
  for (const j of liftJacks) {
    const top = PAD + lift + 0.6;
    j.scale.y = max(0.4, top - PAD - 0.2);
    j.position.set(j.userData.x, PAD + j.scale.y / 2 + 0.2, j.userData.z);
  }
  for (const b of crib) b.visible = b.userData.k < floor(lift + 0.2);
  if (push) {
    const back = along - 28,
      bx = DIR.x * back,
      bz = DIR.z * back,
      perp = V(DIR.z, 0, -DIR.x);
    pushRods.forEach(([rod, barrel, off], i) => {
      const cx = bx + perp.x * off - DIR.x * (5 - stroke * 5),
        cz = bz + perp.z * off - DIR.z * (5 - stroke * 5);
      clamps[i].position.set(cx, PAD + 4, cz);
      clamps[i].rotation.y = Math.atan2(DIR.x, DIR.z);
      const len = 6 + stroke * 5;
      for (const [o, l] of [[rod, len], [barrel, 5]]) {
        o.scale.y = l;
        o.rotation.set(PI / 2, 0, 0);
        o.rotation.y = 0;
        const mid = o === rod ? len / 2 : 2.5;
        o.position.set(cx + DIR.x * mid, PAD + 4, cz + DIR.z * mid);
        o.lookAt(cx + DIR.x * (mid + 1), PAD + 4, cz + DIR.z * (mid + 1));
        o.rotateX(PI / 2);
      }
    });
  }
}
function setDefences(show, s, t) {
  layBags(s, show.bags || 0);
  groins.visible = (show.groins || 0) > 0;
  groins.children.forEach((g, k) => {
    const z = g.userData.z,
      x = shoreX(z, s) + 60,
      e = out(sat((show.groins || 0) * 1.6 - k * 0.25));
    g.position.set(x, -4 + 5.2 * e, z);
  });
  const on = (show.weed || 0) > 0;
  if (on !== weed.userData.on) {
    weed.userData.on = on;
    weed.userData.relayout();
  }
  weed.visible = on;
}

// ---------- 2D helpers ----------
const P = (x, y, z) => worldToScreen(V(x, y, z));
const fmt = (n) => round(n).toLocaleString("en-US");
function rain(t, a) {
  if (a <= 0) return;
  c.save();
  c.globalAlpha = 0.28 * a;
  c.strokeStyle = "#dfe6ea";
  c.lineWidth = 1.2;
  c.beginPath();
  const k = floor(t * 30);
  for (let i = 0; i < 700; i++) {
    const x = hash2(i, k, 7) * (W + 200) - 100,
      y = hash2(i, k, 8) * H,
      L = 26 + 30 * hash2(i, k, 9);
    c.moveTo(x, y);
    c.lineTo(x - L * 0.32, y + L);
  }
  c.stroke();
  c.restore();
}
function tween(t, keys) {
  // keys: [[time, value], ...] eased between
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++)
    if (t <= keys[i][0]) {
      const f = smooth((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])),
        a = keys[i - 1][1],
        b = keys[i][1];
      return Array.isArray(a) ? a.map((v, k) => lerp(v, b[k], f)) : lerp(a, b, f);
    }
  return keys[keys.length - 1][1];
}
const fadeIn = (t, at, d = 0.6) => lin(t, at, at + d);
function fadeEdges(local, dur, t) {
  const a = 1 - lin(local, 0, 0.45),
    b = lin(local, dur - 0.45, dur);
  if (a > 0) rect(0, 0, W, H, `rgba(6,8,10,${a})`);
  if (b > 0 && FILM.shots.at(-1).at - 0.01 > t) rect(0, 0, W, H, `rgba(6,8,10,${b * 0})`);
}

// ---------- shots ----------
async function draw(shot, p, t, local) {
  const h = shot.hits || {},
    dur = (FILM.shots[FILM.shots.indexOf(shot) + 1]?.at ?? FILM.duration) - shot.at,
    k = shot.kind;
  let overlay = () => {};
  if (k == "open") {
    place(V(0, 0, 0), 0, false);
    rig();
    setDefences({}, 1500, t);
    setShore(1500, false, t);
    cam(tween(p, [[0, [-560, 190, -470]], [1, [-380, 135, -300]]]), [420, 30, 90], 42);
    mood("day", t);
    overlay = () => {
      dDate("1870", "Cape Hatteras, North Carolina", fadeIn(t, shot.at + 0.5, 0.9) * (1 - lin(t, h.span - 0.2, h.span + 0.6)));
      const a = fadeIn(t, h.span, 1.1);
      dSpan(P(0, PAD + 2, 0), P(shoreX(0, 1500) - 4, 0.6, 0), "1,500 ft to the sea", a, { offset: [0, -40] });
      dPlace(P(0, 190, 0), "Cape Hatteras Light", "finished 1870", fadeIn(t, shot.at + 1.2, 1.2) * (1 - lin(t, h.span - 0.4, h.span + 0.2)), { rise: 60 });
    };
  } else if (k == "walk") {
    place(V(0, 0, 0), 0, false);
    rig();
    setDefences({}, 1500, t);
    setShore(1500, false, t);
    const z = 30 + 40 * p,
      x = lerp(1395, 1350, p),
      y = groundY(x, z) + 4.8;
    cam([x, y, z], [0, 95, -10], 40);
    mood("day", t);
  } else if (k == "storm") {
    place(V(0, 0, 0), 0, false);
    rig();
    setDefences({}, 1500, t);
    const f = smooth(lin(t, h.from, h.to)),
      s = lerp(1500, 120, f);
    setShore(s, false, t);
    cam(tween(p, [[0, [1900, 560, -1500]], [1, [1500, 420, -1150]]]), [480, 10, 120], 40);
    mood("storm", t);
    overlay = () => {
      rain(t, 1);
      const yr = round(lerp(1870, 1970, f));
      dFigure(W * 0.88, H * 0.16, String(yr), "", fadeIn(t, shot.at + 0.3), { size: 96, align: "right" });
      const a = fadeIn(t, shot.at + 0.6, 0.8);
      const dist = shoreX(0, s) - 0;
      dSpan(P(0, PAD + 2, 0), P(dist - 4, 0.6, 0), fmt(dist >= 300 ? round(dist / 10) * 10 : dist) + " ft", a, { color: f > 0.8 ? PAL.danger : PAL.accent, offset: [0, -38] });
    };
  } else if (k == "defences") {
    place(V(0, 0, 0), 0, false);
    rig();
    const sand = h.sand ? smooth(lin(t, h.sand, h.sand + 1.6)) * (1 - smooth(lin(t, h.fail, h.fail + 2.5))) : 0;
    const s = 120 + 90 * sand - 30 * smooth(lin(t, h.fail, h.fail + 2.5));
    setShore(s, false, t);
    const gone = 1 - smooth(lin(t, h.fail + 0.4, h.fail + 2.6));
    setDefences({ bags: fadeIn(t, h.bags, 1.0) * gone, groins: fadeIn(t, h.groins, 1.1), weed: t > h.weed ? 1 : 0 }, s, t);
    cam(tween(p, [[0, [470, 95, -640]], [1, [400, 80, -560]]]), [30, 14, 60], 38);
    mood("grey", t);
    overlay = () =>
      dLedger(
        [
          { text: "Sandbags", at: h.bags, strike: h.fail },
          { text: "Steel groins", at: h.groins, strike: h.fail + 0.15 },
          { text: "Fresh sand", at: h.sand, strike: h.fail + 0.3 },
          { text: "Artificial seagrass", at: h.weed, strike: h.fail + 0.45 },
        ],
        W * 0.07,
        H * 0.26,
        t,
        { size: 56 },
      );
  } else if (k == "proposal") {
    place(V(0, 0, 0), 0, false);
    rig();
    setDefences({}, 120, t);
    setShore(120, false, t);
    cam(tween(p, [[0, [1000, 980, -1000]], [1, [880, 880, -880]]]), [-80, 0, 330], 44);
    mood("gold", t);
    overlay = () => {
      const a = fadeIn(t, h.move, 1.6);
      const pts = [];
      for (let i = 0; i <= 20; i++) {
        const q = DIR.clone().multiplyScalar((i / 20) * MOVE);
        pts.push(P(q.x, PAD + 4, q.z));
      }
      dArrow(pts, a, { width: 12, color: PAL.accent });
      dTitle("1988 \u00b7 National Academy of Sciences", "Move the lighthouse", fadeIn(t, h.move - 0.2, 1.0));
    };
  } else if (k == "weight") {
    place(V(0, 0, 0), 0, false);
    rig();
    setDefences({}, 120, t);
    setShore(120, false, t);
    const a = -2.2 + 0.25 * p;
    cam([62 * cos(a), 7.5, 62 * sin(a)], [0, 115, 0], 56);
    mood("day", t);
    overlay = () => {
      const a1 = fadeIn(t, h.tons, 0.7) * (1 - lin(t, h.century - 0.3, h.century + 0.3));
      const n = 4830 * out(lin(t, h.tons, h.tons + 1.4));
      dFigure(W * 0.72, H * 0.42, fmt(n), "tons of brick and stone", a1, { size: 150 });
      dFigure(W * 0.72, H * 0.42, "129 years", "in the same spot", fadeIn(t, h.century, 0.8), { size: 120 });
    };
  } else if (k == "lift") {
    const lift = 6 * smooth(lin(t, h.lift, h.lift + 2.6));
    place(V(0, 0, 0), lift, true);
    rig({ jacks: true, lift, track: true });
    setDefences({}, 120, t);
    setShore(120, true, t);
    cam(tween(p, [[0, [78, 24, -84]], [1, [66, 20, -70]]]), [0, 16, 0], 40);
    mood("day", t);
    overlay = () => {
      dDate("June 1999", "Cape Hatteras", fadeIn(t, shot.at + 0.3, 0.8));
      const a = fadeIn(t, h.lift + 0.4, 0.8);
      dSpan(P(-18, PAD, -18), P(-18, PAD + lift, -18), "6 ft", a * sat(lift / 2), { offset: [-70, 0], size: 34 });
    };
  } else if (k == "push") {
    const strokes = floor(max(0, (t - h.push) / 1.25)),
      ph = max(0, (t - h.push) / 1.25) - strokes,
      stroke = smooth(sat(ph * 1.5)),
      along = (strokes + stroke) * 5;
    const pos = DIR.clone().multiplyScalar(along);
    place(pos, 6, true);
    rig({ push: true, stroke, track: true, along });
    setDefences({}, 120, t);
    setShore(120, true, t);
    const side = V(DIR.z, 0, -DIR.x),
      ctr = DIR.clone().multiplyScalar(along - 6);
    const cp = ctr.clone().add(side.clone().multiplyScalar(-95)).add(V(0, 22, 0)).add(DIR.clone().multiplyScalar(-30));
    cam([cp.x, cp.y, cp.z], [ctr.x, 12, ctr.z], 38);
    mood("day", t);
    overlay = () => {
      dFigure(W * 0.86, H * 0.2, "5 ft", "each push", fadeIn(t, h.five, 0.6), { size: 96, align: "right" });
    };
  } else if (k == "travel") {
    const f = smooth(lin(t, shot.at + 0.2, shot.at + dur - 0.5)),
      along = MOVE * f;
    const pos = DIR.clone().multiplyScalar(along);
    place(pos, 6, true);
    rig({ track: true, along });
    setDefences({}, 120, t);
    setShore(120, true, t);
    cam(tween(p, [[0, [900, 1350, -400]], [1, [760, 1250, 120]]]), [NEW.x * 0.42, 0, NEW.z * 0.36], 42);
    mood("day", t);
    overlay = () => {
      dSpan(P(0, PAD + 4, 0), P(pos.x, PAD + 4, pos.z), fmt(round(along / 10) * 10) + " ft", fadeIn(t, shot.at + 0.2, 0.5), { offset: [-60, -40] });
      dFigure(W * 0.88, H * 0.16, "Day " + max(1, round(23 * f)), "", fadeIn(t, shot.at + 0.2), { size: 80, align: "right" });
    };
  } else if (k == "today" || k == "end") {
    place(NEW, 0, false);
    rig();
    setDefences({}, 200, t);
    setShore(200, false, t);
    oldFound.visible = false;
    newFound.visible = true;
    if (k == "today") {
      const q = smooth(lin(t, h.surf - 2.2, h.surf + 0.4));
      const near = [NEW.x + 96 + 10 * p, 16 + 6 * p, NEW.z - 70 - 10 * p],
        nearT = [NEW.x + 10, 30, NEW.z + 8],
        far = [NEW.x - 420, 360, NEW.z + 300],
        farT = [NEW.x + 760, 0, NEW.z - 260];
      cam(near.map((v, i) => lerp(v, far[i], q)), nearT.map((v, i) => lerp(v, farT[i], q)), lerp(44, 40, q));
      mood("gold", t);
      overlay = () => {
        dTitle("Carved with the keepers' names", "The old site's stones", fadeIn(t, h.stones, 1.0) * (1 - lin(t, h.surf - 2.4, h.surf - 1.6)), { size: 60 });
        dSpan(P(NEW.x, PAD + 2, NEW.z), P(shoreX(NEW.z, 200) - 2, 0.6, NEW.z), "about a third of a mile", fadeIn(t, h.surf, 1.2), { offset: [0, -42] });
      };
    } else {
      const a = -0.75 + 0.12 * p;
      cam([NEW.x + 560 * cos(a), 60, NEW.z + 560 * sin(a)], [NEW.x, 120, NEW.z], 34);
      mood("dusk", t);
      overlay = () => {
        opacity(fadeIn(t, shot.at + 0.8, 1.2), () => {
          _soft(() => {
            dScrim(W * 0.15, H * 0.66, W * 0.7, H * 0.3, 1, 0.5);
            textFit(FILM.title, W / 2, H * 0.78, 76, W * 0.8, PAL.ink, "Serif", "center");
            dRule(W / 2 - 60, H * 0.84, W / 2 + 60, H * 0.84, 1, PAL.accent, 1.6);
            tracked("Cape Hatteras National Seashore", W / 2, H * 0.875, 22, PAL.soft, "center");
          }, 18);
        });
      };
    }
  }
  paint();
  shade(0.12, 0.42);
  overlay();
  finish(t, { grain: 0.045, vignette: 0.34 });
  // soft dip to black at the start and end of the film
  const open = 1 - lin(t, 0, 0.8),
    close = lin(t, FILM.duration - 1.6, FILM.duration - 0.1);
  if (open > 0) rect(0, 0, W, H, `rgba(5,7,9,${open})`);
  if (close > 0) rect(0, 0, W, H, `rgba(5,7,9,${close})`);
}
