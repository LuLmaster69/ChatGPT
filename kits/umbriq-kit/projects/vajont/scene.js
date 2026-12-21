const noiseData = Float32Array.from({ length: 65536 }, () => rnd() * 2 - 1);
function noise(u, v) {
  let x = floor(u),
    y = floor(v),
    a = smooth(u - x),
    b = smooth(v - y),
    n = (x, y) => noiseData[(x & 255) + ((y & 255) << 8)];
  return lerp(lerp(n(x, y), n(x + 1, y), a), lerp(n(x, y + 1), n(x + 1, y + 1), a), b);
}
function fb(x, y) {
  return (
    noise(x, y) * 0.58 +
    noise(2.2 * x, 2.2 * y) * 0.25 +
    noise(5 * x, 5 * y) * 0.12 +
    noise(x * 11, y * 11) * 0.05
  );
}
function sideX(s, y, z) {
  let a = max(0, y),
    q = a / 262,
    d = S(z, 0, -730),
    j = S(abs(z), 18, 240),
    u = z + 355 * s;
  let w =
    9 +
    82 * min(1, q) ** 1.7 +
    max(0, y - 262) * (0.87 + 0.31 * noise(z / 300, s * 5)) +
    (210 * d + max(0, z - 120) * 0.11) * q ** 0.62;
  let w2 =
    fb((y + z * 0.27) / 49, u / 96) * 19 +
    fb(u / 85, y / 165) * 47 +
    fb(y / 11 + z / 41, u / 56) * 5 +
    fb(u / 230, y / 280) * 74;
  return s * (w + w2 * (0.09 + 0.91 * j) * min(1, q + 0.1) + fb(z / 12, y / 6) * min(q, 1) * 4);
}
function rockY(z, s) {
  return (
    615 +
    110 * sin((z + 472 * s) * 0.006) +
    175 * fb(0.0035 * z, s * 3) +
    65 * fb(z * 0.02, 33 * s) +
    max(0, -z * 0.08)
  );
}
let bank = [],
  crest = [],
  slide,
  lake,
  waterMat,
  waterMap,
  foam,
  fall,
  spray,
  torch,
  cone,
  treeMesh,
  glows = [],
  waveGroup,
  damlights = [],
  lakeGeo,
  seaLevel,
  sky,
  lit;
const damZ = (x, y = 262) => -31 + 0.00365 * x * x + (262 - y) * 0.083;
function buildValley() {
  scene.background = col("#668196");
  scene.fog = new T.FogExp2(0x4b6477, 0.00087);
  let sun = add(new T.DirectionalLight(0xfff1d6, 1.07));
  sun.position.set(-400, 470, 190);
  let rim = add(new T.DirectionalLight(0x8bd6ff, 0.42));
  rim.position.set(300, 280, -440);
  add(new T.HemisphereLight(0xb6d6ff, 0x71899c, 0.49));
  let stone = tex("stone"),
    water = tex("water", 1.34, 2.6);
  waterMap = water;
  const skyTex = tex(
    canv(1024, 512, (d, w, h) => {
      const g = d.createLinearGradient(0, 0, 0, h);
      g.addColorStop(0, "#01050c");
      g.addColorStop(0.33, "#112130");
      g.addColorStop(0.49, "#527588");
      g.addColorStop(0.6, "#1b3448");
      g.addColorStop(1, "#080d14");
      d.fillStyle = g;
      d.fillRect(0, 0, w, h);
      for (let i = 0; i < 530; i++) {
        d.fillStyle = "rgba(220,242,255," + rnd() * 0.51 + ")";
        d.fillRect(rnd() * w, rnd() * 220, rnd() * 1.1, 0.72);
      }
      for (let j = 0; j < 3; j++) {
        d.fillStyle = ["#243f52", "#192d41", "#0b1926"][j];
        d.beginPath();
        d.moveTo(0, h);
        for (let i = 0; i <= w; i++)
          d.lineTo(i, 238 + j * 13 + fb(i * 0.037, j + 1) * 21 + fb(i * 0.28, j) * 5);
        d.lineTo(w, h);
        d.fill();
      }
    }),
  );
  sky = mesh(new T.SphereGeometry(3900, 40, 26), basic({ map: skyTex, side: T.BackSide, fog: false }));
  for (let s of [-1, 1]) {
    let g = grid(212, 65, (u, v, i, j) => {
      let z = -2160 + u * 3060 + (i == 212 || i == 0 ? 0 : (rnd() - 0.5) * 5);
      let y = -6 + v * rockY(z, s) + (j == 65 || j == 0 ? 0 : (rnd() - 0.5) * 4);
      let x = sideX(s, y, z),
        k = (0.085 + 0.34 * S(y, 0, 410)) * (0.76 + 0.39 * fb(z / 81, y / 100) + 0.055 * rnd());
      return [x, y, z, z / 246 + x / 566, y / 226 + z / 880, k * 0.69, k * 0.94, k * 1.1];
    });
    bank.push(mesh(g, lambert({ map: stone, vertexColors: true, side: T.DoubleSide })));
    let pp = g.attributes.position,
      gg = grid(212, 3, (u, v, i) => {
        let j = 65 * 213 + i,
          x = pp.getX(j),
          y = pp.getY(j),
          z = pp.getZ(j);
        return [
          x + v * 170 * s,
          y * (1 - v) - v * 90,
          z,
          z / 300,
          (y * (1 - v)) / 200,
          0.05,
          0.08,
          0.12,
        ];
      });
    mesh(gg, basic({ map: stone, vertexColors: true, side: T.DoubleSide }));
  }
  for (let k = 0; k < 3; k++) {
    mesh(
      grid(156, 1, (u, v) => {
        let x = (u - 0.5) * 5700,
          z = -2130 - 330 * k;
        return [
          x,
          33 + v * (617 + 220 * k + 370 * fb(u * 13, k + 7) + 100 * noise(u * 47, k)),
          z,
          u,
          v,
        ];
      }),
      basic({ side: T.DoubleSide, color: [0x102130, 0x162f43, 0x23384a][k] }),
    );
  }
  let treeGeo = new T.LatheGeometry(
      [
        [0, -0.5],
        [0.97, -0.47],
        [0.48, -0.16],
        [0.83, -0.21],
        [0.34, 0.11],
        [0.61, 0.05],
        [0, 0.58],
      ].map((x) => new T.Vector2(...x)),
      5,
    ),
    trees = [];
  for (let i = 0; i < 2100; i++) {
    let s = rnd() < 0.5 ? -1 : 1,
      z = -1890 + 2490 * rnd(),
      y = 284 + 370 * rnd();
    if (y > rockY(z, s) - 10 || noise(z * 0.017, y * 0.018) < -0.24 || (y < 276 && abs(z) < 30))
      continue;
    let x = sideX(s, y, z);
    if (abs(sideX(s, y + 3, z)) - abs(x) < 2.6) continue;
    trees.push([x, y, z, 3 + rnd() * 10]);
  }
  treeMesh = add(new T.InstancedMesh(treeGeo, lambert({ color: 0x172c2b }), trees.length));
  let obj = new T.Object3D();
  trees.forEach(([x, y, z, h], i) => {
    obj.position.set(x, y + h * 0.25, z);
    obj.scale.set(h * 0.19, h, h * 0.19);
    obj.rotation.set(rnd() * 0.25 - 0.12, rnd() * 3, 0.1 * rnd());
    obj.updateMatrix();
    treeMesh.setMatrixAt(i, obj.matrix);
    treeMesh.setColorAt(i, col(0xb9d6c9).multiplyScalar(0.46 + 0.85 * rnd()));
  });
  let stream = mesh(new T.PlaneGeometry(80, 1150), basic({ map: water, color: 0x273c48 }));
  stream.rotation.x = -PI / 2;
  stream.position.set(0, 3, 482);
  // Concrete arch, horizontal construction lifts, spillways, crest roadway and balustrades
  for (let face of [1, -1]) {
    let g = grid(80, 45, (u, v) => {
      let x = (u - 0.5) * 238,
        y = v * 261.6,
        z = damZ(x, y) - (face == 1 ? 0 : 3.6 + 17 * (1 - v)),
        a = (0.35 + 1.12 * v ** 0.72) * (1 - 0.4 * S(abs(x), 45, 105));
      return [x, y, z, u, v, a * 0.92, a, a * 1.06];
    });
    mesh(g, lambert({ map: tex("concrete"), vertexColors: true, side: T.DoubleSide }));
  }
  let pale = lambert({ color: 0x86929a }),
    metal = std({ color: 0x637787, roughness: 0.45, metalness: 0.4 }),
    dark = lambert({ color: 0x24333d }),
    em = basic({ color: 0xffdd9d });
  let road = tex("stone", 2.4, 32);
  mesh(
    grid(120, 5, (u, v) => {
      let x = u * 194 - 97;
      return [x, 262, damZ(x) - 4.8 + v * 7.9, v, u];
    }),
    std({ map: road, color: 0x3a4654, side: T.DoubleSide, roughness: 0.67 }),
  );
  let groups = new Map();
  function beam(x, y, z, w, h, d, mat, ry = 0) {
    if (!groups.has(mat)) groups.set(mat, []);
    obj.position.set(x, y, z);
    obj.rotation.set(0, ry, 0);
    obj.scale.set(w, h, d);
    obj.updateMatrix();
    groups.get(mat).push(obj.matrix.clone());
  }
  for (let i = 0; i <= 64; i++) {
    let x = (i - 32) * 3,
      ang = -Math.atan(x * 0.0073),
      z = damZ(x),
      dx = 3.08 / cos(ang);
    for (let side of [2.74, -4.5]) {
      beam(x, 262.02, z + side, dx, 0.36, 0.41, pale, ang);
      beam(x, 262.67, z + side, 0.09, 1.29, 0.09, metal, ang);
      for (let y of [262.54, 263.13]) beam(x, y, z + side, dx, 0.062, 0.074, metal, ang);
    }
    beam(x, 260.7, z + 1.5, dx, 1.32, 3.2, pale, ang);
    beam(x, 256.2, z + 0.9, 0.59, 9.6, 1.45, pale, ang);
    if (i % 6 === 2) {
      beam(x, 264.9, z + 2.68, 0.128, 5.62, 0.128, dark);
      beam(x, 267.64, z + 2.15, 0.12, 0.12, 1.26, dark);
      beam(x, 267.5, z + 1.56, 0.33, 0.24, 0.72, em);
      glows.push(V(x, 267.48, z + 1.56));
    }
  }
  // Maintenance building at the far abutment
  for (let k of [-1, 1]) {
    let x = 85 * k,
      z = damZ(x);
    beam(x, 265.2, z - 9.5, 14, 8.4, 7, pale, -0.52 * k);
    beam(x, 269.58, z - 9.5, 15.2, 0.59, 8.2, dark, -0.52 * k);
    for (let i = -2; i <= 2; i++) {
      let xx = x + i * 2.2;
      beam(
        xx,
        266,
        z - 5.1 + (xx - x) * 0.575 * k,
        1.64,
        2,
        0.25,
        i == 1 || i == -2 ? em : dark,
        -0.52 * k,
      );
    }
  }
  for (let [m, arr] of groups) {
    let o = add(new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), m, arr.length));
    arr.forEach((e, i) => o.setMatrixAt(i, e));
  }
  torch = add(new T.SpotLight(0xffdcac, 6.35, 36, 0.465, 0.85, 1.1));
  add(torch.target);
  for (let x of [-36, -18, 0, 18, 36, 54]) {
    let l = add(new T.PointLight(0xffc380, 0.98, 11, 1.7));
    l.position.set(x, 266, damZ(x));
    damlights.push(l);
  }
  // Water surface with raised travelling bore
  lakeGeo = grid(63, 104, (u, v) => {
    let z = -2210 + v * 2210,
      x = (u - 0.5) * min(960, 360 + abs(z) * 0.93);
    return [x, 0, min(z, damZ(x) - 4), x / 460, z / 540];
  });
  let wp = lakeGeo.attributes.position;
  for (let i = 0; i < wp.count; i++) {
    let z = wp.getZ(i);
    if (z > -4 && abs(wp.getX(i)) < 100) wp.setZ(i, damZ(wp.getX(i)) - 3.6);
  }
  waterMat = basic({ map: water, side: T.DoubleSide, vertexColors: true });
  lakeGeo.setAttribute("color", new T.BufferAttribute(new Float32Array(wp.count * 3), 3));
  lake = mesh(lakeGeo, waterMat);
  lake.frustumCulled = false;
  // Right bank rock mass. Its front crosses the near shoreline, lifting water ahead of it.
  let sg = grid(110, 61, (u, v) => {
    let z = -1250 + u * 1120,
      th = sin(PI * u) ** 0.6;
    let a = 205 + min(1, v * 1.38) * (282 + 46 * sin(u * 11) + 16 * noise(z / 42, 66)) * th;
    let y = a + fb(z * 0.046, a * 0.07) * 10;
    let x =
      sideX(1, y, z) - 2 - 43 * th * sin(v * PI) ** 0.7 + S(v, 0.68, 1) * 465 + 5 * fb(z / 61, a / 29);
    let k = 0.77 + 0.25 * noise(z * 0.01, y * 0.016) + 0.26 * rnd();
    return [x, y, z, z / 310 + x / 680, y / 225 + z / 855, k, k * 0.86, k * 0.73];
  });
  slide = mesh(sg, lambert({ map: stone, vertexColors: true, side: T.DoubleSide }));
  fall = mesh(
    grid(120, 52, (u, v) => {
      let x = (u - 0.5) * 315;
      return [x, 280, damZ(x), u, v];
    }),
    basic({ map: tex("foam", 2, 1.9), side: T.DoubleSide, vertexColors: true }),
  );
  fall.geometry.setAttribute(
    "color",
    new T.BufferAttribute(new Float32Array(fall.geometry.attributes.position.count * 3), 3),
  );
  fall.frustumCulled = false;
  foam = mesh(
    grid(88, 25, (u, v) => {
      let x = (u - 0.5) * 395;
      return [x, 0, -46 - 12 * v + 11 * noise(x / 26, v * 4), u, v];
    }),
    basic({ map: tex("foam", 2, 0.9), color: 0xc2e9ee, side: T.DoubleSide }),
  );
  foam.frustumCulled = false;
  let parts = Array.from({ length: 6100 }, () => [rnd(), rnd(), rnd(), rnd()]);
  let gp = new T.BufferGeometry();
  gp.setAttribute("position", new T.BufferAttribute(new Float32Array(parts.length * 3), 3));
  spray = add(
    new T.Points(
      gp,
      new T.PointsMaterial({
        size: 2.55,
        color: 0xd4eff4,
        transparent: true,
        opacity: 0.48,
        depthWrite: false,
        blending: T.AdditiveBlending,
      }),
    ),
  );
  spray.userData.parts = parts;
  spray.frustumCulled = false;
}
function waveUpdate(t, level, motion, spill) {
  lake.visible = !(motion > 0.82 && camera.position.z > 330);
  let p = lakeGeo.attributes.position,
    cc = lakeGeo.attributes.color;
  const impact = S(motion, 0.22, 0.6),
    front = -685 + motion * 653;
  for (let i = 0; i < p.count; i++) {
    let x = p.getX(i),
      z = p.getZ(i);
    let nf = sin(x * 0.06 + z * 0.05 + t * 2) + noise(x / 27 + t, z / 25),
      q = abs(z) > 50 ? z : lerp(z, z - damZ(x), S(z, -50, -15));
    let dh = (q - front + 0.035 * x + nf * 7) / 154;
    let peak = impact * exp(-dh * dh) * 103 * (1 - spill) + spill * 117 * S(z, -565, -72);
    let sprayhi = peak / 121;
    let a = 0.47 + noise(x * 0.04 + 2 * t, z * 0.07) * 0.36 + 0.13 * sin(z * 0.4 + 2 * t + x * 0.05);
    p.setY(i, level + peak + nf * (0.26 + sprayhi * 8));
    cc.setXYZ(
      i,
      0.14 + a * sprayhi * 1.9,
      0.75 + (z / -2400) * 0.38 + sprayhi * a * 1.65,
      0.93 + a * sprayhi * 1.52,
    );
  }
  p.needsUpdate = cc.needsUpdate = true;
  waterMap.offset.set(t * 0.009, -t * 0.013);
  slide.visible = motion > 0;
  slide.position.set(-342 * smooth(motion), -137 * smooth(motion), 40 * motion);
  let push = lin(spill, 0, 1);
  foam.visible = motion > 0.23;
  let dp = foam.geometry.attributes.position;
  if (foam.visible) {
    for (let i = 0; i < dp.count; i++) {
      let u = foam.geometry.attributes.uv.getX(i),
        v = foam.geometry.attributes.uv.getY(i),
        x = dp.getX(i);
      let q = -68 - front + noise(t * 1.65, x / 31) * 16;
      let l = level + 119 * impact * exp(-(q * q) / 23716) * (1 - spill) + spill * 111;
      dp.setY(i, 155 + (l - 151) * v + v * noise(x / 18, t * 3) * 9);
    }
    dp.needsUpdate = true;
    foam.material.map.offset.y = t * 0.36;
  }
  fall.visible = spray.visible = push > 0;
  if (push > 0) {
    p = fall.geometry.attributes.position;
    cc = fall.geometry.attributes.color;
    let uv = fall.geometry.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      let u = uv.getX(i),
        v = uv.getY(i),
        x = (u - 0.5) * (187 + 96 * push);
      let a = noise(x / 16 + 2, v * 8 - t * 2),
        b = noise(x / 6, v * 19 + t * 3),
        l = v * push;
      let y =
        level +
        105 * push +
        5 * (a + b) * push -
        (412 + 49 * noise(x / 11, t) + 27 * b + 36 * noise(x / 59, t)) * l * l +
        23 * sin(l * 3) +
        4 * push * b;
      let z = damZ(x) - 32 + 143 * l + 10 * (a + b) * l;
      p.setXYZ(i, x, y, z);
      cc.setXYZ(i, 1.07 + a * 0.23 + b * 0.16, 1.33 + a * 0.24, 1.45 + a * 0.21);
    }
    p.needsUpdate = cc.needsUpdate = true;
    fall.material.map.offset.y = t * 1.42;
    let pts = spray.geometry.attributes.position;
    spray.userData.parts.forEach(([a, b, d, e], i) => {
      let x = (a - 0.5) * (180 + 96 * push),
        v = ((b + t * 0.96) % 1) * push;
      pts.setXYZ(
        i,
        x,
        level + 105 * push - 435 * v * v + sin(PI * v) * (67 + 111 * d) + e * 28,
        damZ(x) + v * (100 + 119 * d) + e * 14 - 8,
      );
    });
    pts.needsUpdate = true;
  }
}
function frame3D(t, mode, level = 240, motion = 0, spill = 0) {
  const pov = mode === "walk";
  scene.fog.density = pov ? 0.0068 : mode === "wide" ? 0.00057 : 0.00114;
  scene.fog.color.set(pov ? 0x142837 : mode === "wide" ? 0x1d3549 : 0x1a3245);
  scene.background.copy(scene.fog.color);
  scene.children[0].intensity = pov ? 0.124 : 1.07;
  scene.children[1].intensity = pov ? 0.19 : 0.42;
  scene.children[2].intensity = pov ? 0.21 : 0.49;
  sky.position.copy(camera.position);
  sky.material.color.set(pov ? 0x7090b0 : 0xffffff);
  torch.visible = pov;
  damlights.forEach((d) => (d.visible = pov));
  if (pov) {
    torch.position.copy(camera.position).add(V(0, -0.34, 0.18));
    torch.target.position.copy(camera.position).add(V(8, -1.82, sin(t * 1.6) * 1.7 + 1.33));
  }
  waveUpdate(t, level, motion, spill);
  paint();
  for (let m of glows) {
    let pt = m.clone().project(camera);
    if (pt.z > 1 || pt.z < 0 || abs(pt.x) > 1.18 || abs(pt.y) > 1.1) continue;
    let [x, y] = worldToScreen(m),
      r = min(184, 4 + 2300 / camera.position.distanceTo(m));
    let g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, "#fff7dc");
    g.addColorStop(0.075, "#ffd186c2");
    g.addColorStop(0.18, "#ffac5359");
    g.addColorStop(0.55, "#ff8a2215");
    g.addColorStop(1, "#ff9d3700");
    c.save();
    c.globalCompositeOperation = "lighter";
    rect(x - r, y - r, 2 * r, 2 * r, g);
    c.restore();
  }
}

let softPuff,
  billows = Array.from({ length: 462 }, () => [rnd(), rnd(), rnd(), rnd(), rnd()]);
function mist(t) {
  if (!softPuff)
    softPuff = canv(128, 128, (d) => {
      let q = d.createImageData(128, 128);
      for (let y = 0; y < 128; y++)
        for (let x = 0; x < 128; x++) {
          let i = (x + y * 128) * 4,
            f = max(0, 1 - hypot((x - 64) / 64, (y - 64) / 64));
          q.data[i] = 198;
          q.data[i + 1] = 225;
          q.data[i + 2] = 237;
          q.data[i + 3] = max(0, (0.68 + fb(x / 22, y / 22) * 0.96) * f ** 1.6 * 250);
        }
      d.putImageData(q, 0, 0);
    });
  c.save();
  c.globalCompositeOperation = "screen";
  let a = S(t, 41.3, 42.22),
    b = S(t, 41.8, 43.21);
  for (let [u, v, w, r, j] of billows) {
    let h = (v + t * (0.6 + 0.37 * j)) % 1,
      k = (u - 0.5) * 2,
      xx = (j < 0.65 ? 320 : 390) * k;
    let y0 = 225 - 95 * a - 41 * b + 46 * sin(u * 14 + r);
    let y = y0 + 80 * r + h * (w - 0.59) * 319;
    if (j > 0.65) y = 260 + sin(u * 27) * 36 + 920 * b - h * r * 309;
    if (j > 0.65 && b < 0.01) continue;
    let x = W * 0.5 + xx * (1 + 0.49 * h) + h * 45 * sin(w * 22),
      sz = 86 + 164 * h + 70 * r;
    c.globalAlpha = 0.235 * sin(h * PI) * a * (j < 0.65 ? 1 : b);
    c.drawImage(softPuff, x - sz / 2, y - sz / 2, sz, sz);
  }
  c.restore();
}

function prepare() {
  buildValley();
}
function draw(s, p, t, local) {
  if (s.kind === "walk") {
    const phi = ((t - 0.12) * PI) / 0.567,
      x = -13.5 + t * 1.89;
    cam(
      [x, 263.675 - 0.044 * cos(2 * phi), damZ(x) + 0.25 + 0.05 * sin(phi)],
      [
        x + 20,
        263.66 - 0.76 * cos(t * 0.86) - 0.09 * cos(2 * phi),
        damZ(x + 20) - 1.8 - 2.2 * sin(t * 1.52),
      ],
      46,
      0.009 * sin(phi),
    );
    frame3D(t, "walk", 237);
  } else if (s.kind === "slide") {
    cam(
      [-661 + 125 * p, 904 + 23 * p, 159 + 130 * p],
      [135 - 172 * p, 260 - 38 * p, -632 + 221 * p],
      vertical ? 68 : 42,
      -0.03,
    );
    frame3D(t, "wide", 237, p * 0.85);
  } else if (s.kind === "wave") {
    cam(
      [-36 + 72 * p, 316 - 118 * p, 351 + 83 * p],
      [0, 195 + 26 * sin(p * PI), -17],
      vertical ? 57 : 44,
      0.018 * p,
    );
    frame3D(t, "face", 237, 0.85 + 0.15 * S(p, 0, 0.24), S(p, 0.09, 0.78));
    mist(41.27 + p * 2.73);
  } else {
    cam(
      [-31 + p * 43, 177 + 81 * p, 382 - 67 * p],
      [0, 184 + 19 * p, 0],
      vertical ? 56 : 43,
      -0.026 + 0.026 * p,
    );
    frame3D(t, "face", 237);
  }
  shade(0.43, 0.74);
  stamp("3D RECONSTRUCTION");
  if (s.kind === "walk") caption(s.label, s.title, warm);
  if (s.kind === "face") opacity(S(local, 1.52, 1.91), () => caption(s.label, s.title));
  opacity(S(t, 8.62, 9), () => rect(0, 0, W, H, "#04070b"));
}
