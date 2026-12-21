// The Tank Nobody Tested — Boston molasses flood, 15 January 1919.
// Illustrative reconstruction. World units are feet. +x runs east along
// Commercial Street, +z points south, away from the harbour. y is up.
// Event times live in film.json as shot.hits (seconds on the film clock).
const TANK = V(0, 0, -95),
  TR = 45,
  TH = 50,
  RINGS = 7,
  STAVES = 24,
  WHARF = -205,
  ELEV_Y = 26;

let light, fog, skies = {}, flood, floodBase, tankG, staves = [], roof, base, tankMat,
  elevG, buckleG, sheds = [], firehouse, ship, pipe, water, field, plaque, fence,
  debris, harbourSide = [], tankTex = new Map(), texSteel, texLeak, texPaint, street, lot;

// ---------- textures ----------
function plateCanvas(kind) {
  // one wrap of the tank: u around, v up. 24 staves by 7 rings of plates.
  return canv(2048, 512, (d, w, h) => {
    const base = kind == "paint" ? "#5c3a22" : "#7f8487";
    d.fillStyle = base;
    d.fillRect(0, 0, w, h);
    for (let i = 0; i < 26000; i++) {
      const v = rnd();
      d.fillStyle = kind == "paint" ? (v < 0.5 ? "#3a22121c" : "#7a50301a") : v < 0.5 ? "#2c30331f" : "#b9bec11a";
      d.fillRect(rnd() * w, rnd() * h, 3 + rnd() * 6, 2 + rnd() * 3);
    }
    const pw = w / STAVES,
      ph = h / RINGS;
    for (let r = 0; r <= RINGS; r++) {
      const y = r * ph;
      d.fillStyle = kind == "paint" ? "#2e1a0dcc" : "#3b3f42cc";
      d.fillRect(0, y - 2, w, 4);
      for (let x = 4; x < w; x += 9) {
        d.fillStyle = kind == "paint" ? "#7a5233" : "#a6abae";
        d.fillRect(x, y - 6, 3, 3);
        d.fillRect(x + 4, y + 4, 3, 3);
      }
    }
    for (let s = 0; s <= STAVES; s++) {
      const x = s * pw + ((s % 2) * pw) / 2;
      for (let r = 0; r < RINGS; r++) {
        const xx = (x + (r % 2) * pw * 0.5) % w;
        d.fillStyle = kind == "paint" ? "#2e1a0daa" : "#3b3f42aa";
        d.fillRect(xx - 1.5, r * ph, 3, ph);
        for (let y = r * ph + 6; y < (r + 1) * ph - 4; y += 9) {
          d.fillStyle = kind == "paint" ? "#7a5233" : "#a6abae";
          d.fillRect(xx - 6, y, 3, 3);
          d.fillRect(xx + 4, y + 4, 3, 3);
        }
      }
    }
  });
}
function streakCanvas() {
  // molasses seeping from the seams and running down the plates
  return canv(2048, 512, (d, w, h) => {
    const ph = h / RINGS;
    for (let i = 0; i < 900; i++) {
      const x = rnd() * w,
        r = floor(rnd() * RINGS),
        y0 = h - (r * ph + (rnd() < 0.6 ? 0 : ph * 0.5)) - 3,
        L = 20 + rnd() ** 2 * (h - y0) * 0.9,
        wd = 2 + rnd() * 6;
      const g = d.createLinearGradient(0, y0, 0, y0 + L);
      g.addColorStop(0, "#2a1406ee");
      g.addColorStop(0.6, "#3d2010aa");
      g.addColorStop(1, "#3d201000");
      d.fillStyle = g;
      d.beginPath();
      d.moveTo(x - wd / 2, y0);
      d.lineTo(x + wd / 2, y0);
      d.lineTo(x + wd * 0.2, y0 + L);
      d.lineTo(x - wd * 0.2, y0 + L);
      d.fill();
    }
  });
}
function tankTexture(leak, paint) {
  const key = round(leak * 12) + ":" + round(paint * 12);
  if (!tankTex.has(key)) {
    const cv = canv(2048, 512, (d) => {
      d.drawImage(texSteel, 0, 0);
      d.globalAlpha = round(leak * 12) / 12;
      d.drawImage(texLeak, 0, 0);
      d.globalAlpha = round(paint * 12) / 12;
      d.drawImage(texPaint, 0, 0);
    });
    const t = ctex(cv, 1);
    t.wrapS = T.RepeatWrapping;
    tankTex.set(key, t);
  }
  return tankTex.get(key);
}
function facadeCanvas(brick, trim, seedN) {
  // one bay (10 ft) by one floor (12 ft)
  return canv(256, 308, (d, w, h) => {
    d.fillStyle = brick;
    d.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 9) {
      const off = (y / 9) % 2 ? 0 : 14;
      for (let x = -28 + off; x < w; x += 28) {
        d.fillStyle = hash2(x, y, seedN) < 0.5 ? "#00000022" : "#ffffff12";
        d.fillRect(x + 1, y + 1, 26, 7);
      }
      d.fillStyle = "#00000030";
      d.fillRect(0, y, w, 1.5);
    }
    // window with sill and lintel
    d.fillStyle = trim;
    d.fillRect(70, 66, 116, 12);
    d.fillRect(64, 236, 128, 12);
    d.fillStyle = "#1b2228";
    d.fillRect(78, 80, 100, 154);
    d.fillStyle = "#56616a";
    d.fillRect(82, 84, 44, 70);
    d.fillRect(130, 84, 44, 70);
    d.fillRect(82, 158, 44, 72);
    d.fillRect(130, 158, 44, 72);
    d.fillStyle = "#9aa8b155";
    d.fillRect(84, 86, 20, 30);
    d.fillRect(132, 86, 20, 30);
  });
}
function cobbleCanvas() {
  return canv(512, 512, (d, w, h) => {
    d.fillStyle = "#5a5650";
    d.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16)
      for (let x = (y / 16) % 2 ? 0 : 10; x < w; x += 20) {
        const v = hash2(x, y, 5);
        d.fillStyle = `rgb(${90 + v * 40},${86 + v * 36},${80 + v * 30})`;
        d.fillRect(x + 1.5, y + 1.5, 17, 13);
      }
    // frost in the joints
    for (let i = 0; i < 3000; i++) {
      d.fillStyle = "#e8ecef22";
      d.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 5, 1 + rnd() * 2);
    }
  });
}
function yardCanvas() {
  return canv(1024, 1024, (d, w, h) => {
    const f = fbm(256, { base: 6, octaves: 5, seedN: 7 });
    const im = d.createImageData(w, h);
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const n = f[(y >> 2) * 256 + (x >> 2)],
          k = (y * w + x) * 4,
          frost = sat((n - 0.62) * 4);
        const r = lerp(96 + n * 40, 214, frost * 0.7),
          g = lerp(88 + n * 34, 220, frost * 0.7),
          b = lerp(76 + n * 26, 226, frost * 0.7);
        im.data[k] = r;
        im.data[k + 1] = g;
        im.data[k + 2] = b;
        im.data[k + 3] = 255;
      }
    d.putImageData(im, 0, 0);
  });
}
function fieldCanvas() {
  // a Little League diamond and outfield seen from above; 300 x 150 ft
  return canv(2048, 1024, (d, w, h) => {
    for (let i = 0; i < 16; i++) {
      d.fillStyle = i % 2 ? "#4f7a35" : "#5a8740";
      d.fillRect((i * w) / 16, 0, w / 16 + 1, h);
    }
    for (let i = 0; i < 40000; i++) {
      d.fillStyle = rnd() < 0.5 ? "#2f4d2014" : "#a6c37a12";
      d.fillRect(rnd() * w, rnd() * h, 3, 3);
    }
    // infield: home plate near the south-west corner
    const hx = w * 0.24,
      hy = h * 0.82,
      s = 0.0068 * w * 60; // 60 ft base paths
    d.save();
    d.translate(hx, hy);
    d.rotate(-PI / 4);
    d.fillStyle = "#a9805a";
    d.beginPath();
    d.arc(0, 0, s * 1.45, -PI / 2, 0);
    d.lineTo(0, 0);
    d.fill();
    d.fillStyle = "#56853c";
    d.fillRect(s * 0.12, -s * 0.88, s * 0.76, s * 0.76);
    d.strokeStyle = "#f4f1e6";
    d.lineWidth = 4;
    d.beginPath();
    d.moveTo(0, 0);
    d.lineTo(s * 2.6, 0);
    d.moveTo(0, 0);
    d.lineTo(0, -s * 2.6);
    d.stroke();
    d.fillStyle = "#f4f1e6";
    for (const [x, y] of [[s, 0], [s, -s], [0, -s]]) d.fillRect(x - 6, y - 6, 12, 12);
    d.restore();
  });
}
function plaqueCanvas() {
  // indistinct cast lettering: an illustration, not the real text
  return canv(512, 340, (d, w, h) => {
    const g = d.createLinearGradient(0, 0, w, h);
    g.addColorStop(0, "#7a5a2e");
    g.addColorStop(0.5, "#9b7840");
    g.addColorStop(1, "#5e4422");
    d.fillStyle = g;
    d.fillRect(0, 0, w, h);
    d.strokeStyle = "#c9a866";
    d.lineWidth = 6;
    d.strokeRect(14, 14, w - 28, h - 28);
    d.fillStyle = "#3a2810";
    d.fillRect(70, 44, w - 140, 26);
    for (let i = 0; i < 9; i++) {
      const L = (w - 90) * (0.7 + 0.3 * hash2(i, 3, 9));
      d.fillRect((w - L) / 2, 100 + i * 22, L, 9);
    }
  });
}

// ---------- world ----------
function uvBox(w, h, dpt, bay = 10, floorH = 12) {
  const g = new T.BoxGeometry(w, h, dpt),
    uv = g.attributes.uv;
  // faces: +x, -x, +y, -y, +z, -z (4 vertices each)
  const dims = [[dpt, h], [dpt, h], [w, dpt], [w, dpt], [w, h], [w, h]];
  for (let f = 0; f < 6; f++)
    for (let k = 0; k < 4; k++) {
      const i = f * 4 + k;
      uv.setXY(i, uv.getX(i) * (dims[f][0] / bay), uv.getY(i) * (dims[f][1] / floorH));
    }
  return g;
}
let facades = [];
function building(x, z, w, dpt, h, kind, list) {
  const fm = facades[kind % facades.length],
    roofM = std({ color: ncol("#4d4b49"), roughness: 0.95 }),
    g = new T.Group();
  const b = mesh(uvBox(w, h, dpt), [fm, fm, roofM, roofM, fm, fm], g);
  b.position.y = h / 2;
  b.castShadow = b.receiveShadow = true;
  const cor = mesh(new T.BoxGeometry(w + 2, 2, dpt + 2), std({ color: ncol("#3b3430"), roughness: 0.8 }), g);
  cor.position.y = h + 1;
  cor.castShadow = true;
  // a thin crust of old snow on the roof
  const snow = mesh(new T.BoxGeometry(w - 1, 0.4, dpt - 1), std({ color: ncol("#d9dde0"), roughness: 1 }), g);
  snow.position.y = h + 2.2;
  g.position.set(x, 0, z);
  scene.add(g);
  if (list) list.push(g);
  return g;
}
function buildGround() {
  const yard = ctex(yardCanvas(), 30);
  const g = mesh(new T.PlaneGeometry(6000, 6000), std({ map: yard, roughness: 0.97 }));
  g.rotation.x = -PI / 2;
  // the plane's north edge sits on the wharf line
  g.position.set(0, 0, WHARF + 3000);
  g.receiveShadow = true;
  street = mesh(new T.PlaneGeometry(3000, 56), std({ map: ctex(cobbleCanvas(), 1), roughness: 0.9 }));
  street.material.map.repeat.set(3000 / 40, 56 / 40);
  street.rotation.x = -PI / 2;
  street.position.set(0, 0.06, 0);
  street.receiveShadow = true;
  for (const z of [-32, 32]) {
    const s = mesh(new T.BoxGeometry(3000, 0.6, 8), std({ color: ncol("#8d8a84"), roughness: 0.9 }));
    s.position.set(0, 0.3, z);
    s.receiveShadow = true;
  }
  // wharf edge
  const bulk = mesh(new T.BoxGeometry(3000, 10, 6), std({ color: ncol("#4a3f33"), roughness: 0.9 }));
  bulk.position.set(0, -4, WHARF);
  bulk.receiveShadow = true;
  const pier = mesh(new T.BoxGeometry(80, 6, 260), std({ map: ctex(yardCanvas(), 3), roughness: 0.95 }));
  pier.position.set(230, -2.6, WHARF - 128);
  pier.receiveShadow = pier.castShadow = true;
}
function buildSea() {
  const geo = grid(120, 80, (u, v) => [lerp(-3000, 3000, u), 0, lerp(-3200, WHARF + 4, v), 0, 0]);
  geo.setAttribute("shallow", new T.BufferAttribute(new Float32Array(geo.attributes.position.count), 1));
  water = mesh(geo, waterMaterial({ deep: "#1f3c48", shallow: "#36575c", sky: "#c8d2d6", skyTop: "#7d95a8", sun: [0.4, 0.4, -0.82], rep: 60, chop: 0.35 }));
  water.position.y = -5;
  water.frustumCulled = false;
}
function buildTown() {
  facades = [
    ctex(facadeCanvas("#7a4434", "#c8b9a0", 1)),
    ctex(facadeCanvas("#8a5a40", "#d5c8ad", 2)),
    ctex(facadeCanvas("#6b3a2c", "#b9ab92", 3)),
    ctex(facadeCanvas("#836d5c", "#d8cdb6", 4)),
  ].map((t) => std({ map: t, roughness: 0.92 }));
  // the North End rising south of Commercial Street
  let x = -900;
  let k = 0;
  while (x < 900) {
    const w = 30 + floor(hash2(k, 1, 3) * 4) * 10,
      h = 36 + floor(hash2(k, 2, 3) * 4) * 12;
    building(x + w / 2, 36 + 30, w, 60, h, k, null);
    const w2 = 30 + floor(hash2(k, 4, 3) * 3) * 10;
    building(x + w2 / 2 + 6, 140, w2, 70, h + 12 + floor(hash2(k, 5, 3) * 2) * 12, k + 1, null);
    x += w + 2;
    k++;
  }
  for (let r = 0; r < 4; r++)
    for (let i = -10; i < 10; i++) {
      const h = 40 + floor(hash2(i, r, 9) * 5) * 12;
      building(i * 90 + 45, 240 + r * 100, 70 + hash2(i, r, 8) * 15, 80, h, i + r, null);
    }
  // harbour side: freight sheds, the paving yard and a firehouse
  const shed = (x, z, w, d, h) => building(x, z, w, d, h, 3, harbourSide);
  shed(-420, -100, 160, 110, 24);
  shed(-260, -110, 90, 90, 22);
  firehouse = building(-150, -80, 46, 60, 34, 0, harbourSide);
  shed(170, -120, 90, 100, 20);
  shed(320, -100, 130, 120, 26);
  shed(520, -110, 170, 120, 24);
  // paving yard: a cleared lot with heaps
  lot = new T.Group();
  for (let i = 0; i < 6; i++) {
    const m = mesh(new T.ConeGeometry(10 + hash2(i, 1, 4) * 8, 6 + hash2(i, 2, 4) * 5, 10), std({ color: ncol("#6d6a64"), roughness: 1 }), lot);
    m.position.set(70 + i * 14, 3, -60 - (i % 3) * 16);
    m.castShadow = m.receiveShadow = true;
  }
  scene.add(lot);
}
function buildElevated() {
  // the Atlantic Avenue elevated over Commercial Street, simplified
  elevG = new T.Group();
  buckleG = new T.Group();
  const steel = std({ color: ncol("#3c4146"), roughness: 0.6, metalness: 0.5 });
  const span = 40;
  for (let x = -900; x <= 900; x += span) {
    const inBuckle = x > -40 && x < 40;
    for (const z of [-11, 11]) {
      const col = mesh(new T.BoxGeometry(1.6, ELEV_Y, 1.6), steel, inBuckle ? buckleG : elevG);
      col.position.set(x, ELEV_Y / 2, z);
      col.castShadow = true;
    }
    const cross = mesh(new T.BoxGeometry(2, 2.4, 26), steel, elevG);
    cross.position.set(x, ELEV_Y + 1.2, 0);
    cross.castShadow = true;
  }
  for (const z of [-11, 11])
    for (let x = -900; x < 900; x += span) {
      const inBuckle = x >= -40 && x < 40;
      const parent = inBuckle ? buckleG : elevG;
      const g = mesh(new T.BoxGeometry(span, 4, 1.4), steel, parent);
      g.position.set(x + span / 2, ELEV_Y + 2.4, z);
      g.castShadow = true;
      // lattice suggestion
      for (let i = 0; i < 8; i++) {
        const b = mesh(new T.BoxGeometry(0.5, 4.6, 0.5), steel, parent);
        b.position.set(x + (i + 0.5) * (span / 8), ELEV_Y + 2.4, z);
        b.rotation.z = i % 2 ? 0.75 : -0.75;
      }
    }
  const deckM = std({ color: ncol("#2e2a26"), roughness: 0.9 });
  for (let x = -900; x < 900; x += span) {
    const parent = x >= -40 && x < 40 ? buckleG : elevG;
    const deck = mesh(new T.BoxGeometry(span, 1.2, 26), deckM, parent);
    deck.position.set(x + span / 2, ELEV_Y + 4.9, 0);
    deck.castShadow = true;
    for (const z of [-6, -3, 3, 6]) {
      const r = mesh(new T.BoxGeometry(span, 0.5, 0.5), steel, parent);
      r.position.set(x + span / 2, ELEV_Y + 5.8, z);
    }
  }
  scene.add(elevG, buckleG);
}
function buildTank() {
  texSteel = plateCanvas("steel");
  texLeak = streakCanvas();
  texPaint = plateCanvas("paint");
  tankMat = std({ map: tankTexture(0, 0), roughness: 0.55, metalness: 0.35, side: T.DoubleSide });
  tankG = new T.Group();
  tankG.position.copy(TANK);
  const dT = (PI * 2) / STAVES,
    rh = TH / RINGS;
  for (let s = 0; s < STAVES; s++) {
    const th = s * dT,
      mid = th + dT / 2,
      px = TR * Math.sin(mid),
      pz = TR * Math.cos(mid);
    const pivot = new T.Group();
    pivot.position.set(px, 2, pz);
    pivot.userData = { mid, rings: [] };
    for (let r = 0; r < RINGS; r++) {
      const g = new T.CylinderGeometry(TR, TR, rh, 6, 1, true, th, dT);
      const uv = g.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setXY(i, (th + uv.getX(i) * dT) / (PI * 2), (r + uv.getY(i)) / RINGS);
      g.translate(-px, rh * (r + 0.5), -pz);
      const m = mesh(g, tankMat, pivot);
      m.castShadow = m.receiveShadow = true;
      pivot.userData.rings.push(m);
    }
    tankG.add(pivot);
    staves.push(pivot);
  }
  roof = mesh(new T.ConeGeometry(TR + 0.6, 7, 48, 1, true), std({ color: ncol("#4a3f37"), roughness: 0.8, metalness: 0.25, side: T.DoubleSide }), tankG);
  roof.position.y = 2 + TH + 3.5;
  roof.castShadow = true;
  base = mesh(new T.CylinderGeometry(TR + 3, TR + 4, 2, 48), std({ color: ncol("#8a857c"), roughness: 0.95 }), tankG);
  base.position.y = 1;
  base.receiveShadow = true;
  scene.add(tankG);
  // the feed pipe from the wharf
  const a = V(225, 4, WHARF - 40),
    b = V(TANK.x + TR * 0.7, 6, TANK.z - TR * 0.7),
    L = a.distanceTo(b);
  pipe = mesh(new T.CylinderGeometry(1.1, 1.1, L, 12), std({ color: ncol("#3d3a37"), roughness: 0.5, metalness: 0.4 }));
  pipe.geometry.rotateX(PI / 2);
  pipe.position.copy(a.clone().add(b).multiplyScalar(0.5));
  pipe.lookAt(b);
  pipe.castShadow = true;
}
function buildShip() {
  ship = new T.Group();
  const hullShape = new T.Shape();
  hullShape.moveTo(-120, -18);
  hullShape.lineTo(95, -18);
  hullShape.quadraticCurveTo(130, -10, 140, 0);
  hullShape.quadraticCurveTo(130, 10, 95, 18);
  hullShape.lineTo(-120, 18);
  hullShape.lineTo(-124, 0);
  hullShape.closePath();
  const hull = mesh(new T.ExtrudeGeometry(hullShape, { depth: 24, bevelEnabled: false }), std({ color: ncol("#2b2d31"), roughness: 0.7 }), ship);
  hull.rotation.x = -PI / 2;
  hull.position.y = -8;
  hull.castShadow = true;
  const band = mesh(new T.BoxGeometry(250, 1.4, 37), std({ color: ncol("#7a2f22"), roughness: 0.7 }), ship);
  band.position.set(5, -7.5, 0);
  const deckH = mesh(new T.BoxGeometry(46, 14, 26), std({ color: ncol("#d8d1c2"), roughness: 0.8 }), ship);
  deckH.position.set(-70, 22, 0);
  deckH.castShadow = true;
  const funnel = mesh(new T.CylinderGeometry(4.5, 5, 26, 20), std({ color: ncol("#1d1d1f"), roughness: 0.6 }), ship);
  funnel.position.set(-62, 40, 0);
  for (const x of [-10, 60]) {
    const mast = mesh(new T.CylinderGeometry(0.8, 1, 46, 8), std({ color: ncol("#4b4036") }), ship);
    mast.position.set(x, 38, 0);
  }
  ship.position.set(305, 0, WHARF - 140);
  ship.rotation.y = PI / 2 - 0.02;
  scene.add(ship);
}
// The flood: one heightfield on the land, reshaped every frame from the time
// since the tank failed. Front speed starts near 35 mph (51 ft/s) and slows.
function buildFlood() {
  const NX = 220,
    NZ = 160;
  const geo = grid(NX, NZ, (u, v) => [lerp(-560, 560, u), 0, lerp(WHARF + 2, 330, v), u * 30, v * 22]);
  floodBase = Float32Array.from(geo.attributes.position.array);
  const sheen = normalCanvas(512, 87, 1.4);
  flood = mesh(
    geo,
    new T.MeshPhysicalMaterial({ color: ncol("#4a2410"), roughness: 0.2, metalness: 0, clearcoat: 0.8, clearcoatRoughness: 0.12, normalMap: ctex(sheen, 1, false), normalScale: new T.Vector2(0.25, 0.25) }),
  );
  flood.material.normalMap.repeat.set(1, 1);
  flood.receiveShadow = true;
  flood.frustumCulled = false;
  flood.visible = false;
}
const FRONT_L = 400;
function frontR(tau) {
  return TR + FRONT_L * (1 - exp((-tau * 51) / FRONT_L));
}
let lastFlood = null;
function setFlood(tau, cool = 0) {
  if (tau <= 0) {
    flood.visible = false;
    return;
  }
  flood.visible = true;
  const key = tau.toFixed(3) + ":" + cool.toFixed(2);
  if (key === lastFlood) return;
  lastFlood = key;
  const p = flood.geometry.attributes.position,
    R = frontR(tau),
    bulge = 16 * exp(-tau / 1.6) + 2.2 * exp(-tau / 7),
    spread = 14 + 9 * tau,
    calm = 1 - sat(cool);
  for (let i = 0; i < p.count; i++) {
    const x = floodBase[i * 3],
      z = floodBase[i * 3 + 2];
    // flow runs a little farther along the street than across it
    const dx = x - TANK.x,
      dz = z - TANK.z,
      ang = Math.atan2(dz, dx),
      reach = R * (1 + 0.12 * cos(2 * ang) + 0.05 * noiseLike(ang * 3.0)),
      r = hypot(dx, dz);
    let h = 0;
    if (r < reach + 8) {
      const depth = 2.6 + 34 * exp(-tau / 0.7) * exp(-((r / 60) ** 2));
      const crest = bulge * exp(-(((r - (reach - spread * 0.6)) / spread) ** 2));
      const rip = calm * 0.35 * sin(r * 0.18 - tau * 5) * exp(-tau / 10);
      h = (depth + crest + rip) * smooth((reach + 8 - r) / 10);
    }
    // the water's edge: molasses spills over the wharf into the harbour
    if (z < WHARF + 6) h = min(h, 1.5);
    p.setY(i, h > 0.05 ? h + 0.15 : -3);
  }
  p.needsUpdate = true;
  flood.geometry.computeVertexNormals();
}
function noiseLike(a) {
  return sin(a * 1.7) * 0.6 + sin(a * 3.1 + 1.3) * 0.4;
}
// Staves fall outward from the base, some thrown far. The south ones strike
// the elevated.
function setBurst(tau) {
  staves.forEach((sv, i) => {
    const mid = sv.userData.mid,
      ox = Math.sin(mid),
      oz = Math.cos(mid),
      k = hash2(i, 3, 41),
      e = tau > 0 ? out(sat(tau / (0.7 + k * 0.7))) : 0,
      south = sat(oz),
      far = (14 + 70 * k + 40 * south) * e;
    sv.position.set(TR * ox + ox * far, 2 + 6 * sin(PI * sat(tau / 1.1)) * (0.4 + k) * (tau > 0 ? 1 : 0), TR * oz + oz * far);
    sv.setRotationFromAxisAngle(V(oz, 0, -ox), (PI / 2) * e * (0.62 + 0.38 * k));
    sv.rotateY(e * (k - 0.5) * 0.9);
  });
  roof.position.y = tau > 0 ? lerp(2 + TH + 3.5, -2.5, out(sat(tau / 1.3))) : 2 + TH + 3.5;
  roof.rotation.z = tau > 0 ? 0.12 * out(sat(tau / 1.3)) : 0;
  roof.rotation.x = tau > 0 ? -0.06 * out(sat(tau / 1.3)) : 0;
}
function setBuilt(f) {
  // rings appear bottom to top during construction
  staves.forEach((sv) => sv.userData.rings.forEach((m, r) => (m.visible = r < f * RINGS)));
  roof.visible = f >= 1;
}
function setShove(e) {
  // the firehouse and a shed slide off their foundations toward the south-west
  firehouse.position.set(-150 - 9 * e, 0, -80 + 4 * e);
  firehouse.rotation.y = -0.07 * e;
  firehouse.rotation.z = 0.02 * e;
  const s = harbourSide[3];
  s.position.set(170 + 6 * e, 0, -120 + 3 * e);
  s.rotation.y = 0.05 * e;
}
function setBuckle(e) {
  // the girders nearest the tank bow and drop
  buckleG.position.set(0, -7 * e, -3 * e);
  buckleG.rotation.x = -0.09 * e;
  buckleG.rotation.z = 0.04 * e;
}
function buildDebris() {
  // after the flood: wreckage in the settled molasses
  debris = new T.Group();
  const mat = std({ color: ncol("#4a3121"), roughness: 0.5, metalness: 0.3 });
  for (let i = 0; i < 26; i++) {
    const b = mesh(new T.BoxGeometry(6 + hash2(i, 1, 5) * 18, 0.8, 3 + hash2(i, 2, 5) * 6), mat, debris);
    const a = hash2(i, 3, 5) * PI * 2,
      r = 70 + hash2(i, 4, 5) * 220;
    b.position.set(TANK.x + cos(a) * r, 2.6, TANK.z + sin(a) * r * 0.8);
    b.rotation.set(hash2(i, 5, 5) * 0.4 - 0.2, a, hash2(i, 6, 5) * 0.5 - 0.25);
    b.castShadow = true;
  }
  debris.visible = false;
  scene.add(debris);
}
function buildToday() {
  field = mesh(new T.PlaneGeometry(300, 150), std({ map: ctex(fieldCanvas(), 1), roughness: 0.95 }));
  field.rotation.x = -PI / 2;
  field.position.set(0, 0.12, -115);
  field.receiveShadow = true;
  fence = new T.Group();
  const fm = std({ color: ncol("#7f8890"), roughness: 0.5, metalness: 0.6 });
  for (let x = -150; x <= 150; x += 12) {
    const p = mesh(new T.CylinderGeometry(0.15, 0.15, 6, 6), fm, fence);
    p.position.set(x, 3, -40);
  }
  const rail = mesh(new T.BoxGeometry(300, 0.2, 0.2), fm, fence);
  rail.position.set(0, 6, -40);
  const mesh2 = mesh(new T.PlaneGeometry(300, 6), basic({ color: 0x9aa3aa, transparent: true, opacity: 0.18, side: T.DoubleSide }), fence);
  mesh2.position.set(0, 3, -40);
  scene.add(fence);
  plaque = new T.Group();
  const post = mesh(new T.BoxGeometry(2.4, 3.2, 1.2), std({ color: ncol("#8b8780"), roughness: 0.95 }), plaque);
  post.position.y = 1.6;
  post.castShadow = true;
  const plate = mesh(new T.PlaneGeometry(2.0, 1.33), std({ map: ctex(plaqueCanvas(), 1), roughness: 0.4, metalness: 0.6 }), plaque);
  plate.position.set(0, 2.6, 0.62);
  plate.rotation.x = -0.35;
  plaque.position.set(-60, 0.6, -35);
  plaque.rotation.y = 0.25;
  scene.add(plaque);
  // a strip of grass along the park edge for the close view
  grassField({
    count: 9000,
    canvas: bladeCanvas(256, { colors: ["#5d7f36", "#6d8f40", "#4a6a2a", "#86a050"], blades: 50, seedN: 64, base: "#4d6a32" }),
    size: [1.2, 0.8],
    sway: 0.06,
    fade: [120, 260],
    place: (i) => [lerp(-110, -10, hash2(i, 1, 23)), lerp(-48, -40.5, hash2(i, 2, 23)), 0.8 + 0.4 * hash2(i, 3, 23)],
  }).userData.today = true;
}

// ---------- states ----------
function era(name) {
  const today = name == "today";
  tankG.visible = !today;
  pipe.visible = name == "1919" || name == "build";
  elevG.visible = buckleG.visible = !today;
  ship.visible = name == "1919";
  field.visible = fence.visible = plaque.visible = today;
  for (const o of scene.children) if (o.userData && o.userData.today) o.visible = today;
  for (const b of harbourSide) b.visible = !today;
  lot.visible = !today;
}
async function prepare() {
  filmic({ exposure: 0.85 });
  fog = scene.fog = new T.Fog(ncol("#c9cfd2"), 900, 4200);
  skies.day = skyDome({ stops: [[0, "#6d8fb0"], [0.6, "#a9bccb"], [1, "#d9dcd8"], [1.2, "#c8c9c4"]], clouds: 0.55, cloudColor: "#f4f1ea", cloudShade: "#9aa3ab", sunAz: 0.4, sunEl: 0.22, seedN: 131 });
  skies.dusk = skyDome({ stops: [[0, "#1c2534"], [0.55, "#3d4a5e"], [0.9, "#8c7a74"], [1, "#c48e6a"], [1.2, "#4a4040"]], clouds: 0.5, cloudColor: "#a98b80", cloudShade: "#3a3d4a", sunAz: 0.3, sunEl: 0.04, sunGlow: "#e3a47a", seedN: 137 });
  light = daylight({ sun: [0.35, 0.42, 0.6], sunI: 1.6, shadows: true, shadowBox: 520, mapSize: 2048 });
  buildGround();
  buildSea();
  buildTown();
  buildElevated();
  buildTank();
  buildShip();
  buildFlood();
  buildDebris();
  buildToday();
  camera.near = 0.5;
  camera.far = 9000;
}

const MOODS = {
  day: { sky: "day", fog: "#cdd2d4", near: 900, sun: [0.35, 0.42, 0.6], sunC: "#fff0d6", sunI: 1.55, hemiS: "#c3d0da", hemiG: "#6a625a", hemiI: 0.75, deep: "#1f3c48", shallow: "#36575c", wsky: "#c8d2d6", wtop: "#7d95a8" },
  late: { sky: "day", fog: "#c9c3bb", near: 700, sun: [-0.75, 0.38, -0.1], sunC: "#ffd2a0", sunI: 1.35, hemiS: "#a9b4c0", hemiG: "#5e554c", hemiI: 0.7, deep: "#1d3440", shallow: "#30494f", wsky: "#c9c0b4", wtop: "#6f7f90" },
  dusk: { sky: "dusk", fog: "#4a4f5a", near: 500, sun: [-0.85, 0.2, -0.15], sunC: "#e9a172", sunI: 0.95, hemiS: "#5d6a80", hemiG: "#3a3230", hemiI: 0.75, deep: "#141e28", shallow: "#202c34", wsky: "#6b6670", wtop: "#2c3646" },
};
function mood(name, t, blend) {
  const m = MOODS[name];
  for (const k in skies) skies[k].visible = k == m.sky;
  skyFollow(skies[m.sky]);
  fog.color.copy(ncol(m.fog));
  fog.near = m.near;
  fog.far = m.near + 3400;
  light.sun.color.copy(ncol(m.sunC));
  light.sun.intensity = m.sunI;
  light.hemi.color.copy(ncol(m.hemiS));
  light.hemi.groundColor.copy(ncol(m.hemiG));
  light.hemi.intensity = m.hemiI;
  const s = V(...m.sun).normalize(),
    tp = blend || V(0, 0, -40);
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
  u.uGlint.value = name == "dusk" ? 0.2 : 0.7;
  windTime(t);
}
// blend two moods for the afternoon cooling
function moodMix(a, b, f, t) {
  const A = MOODS[a],
    B = MOODS[b];
  const m = {};
  for (const k in A) {
    if (typeof A[k] == "string" && A[k][0] == "#") m[k] = "#" + new T.Color(A[k]).lerp(new T.Color(B[k]), f).getHexString();
    else if (Array.isArray(A[k])) m[k] = A[k].map((v, i) => lerp(v, B[k][i], f));
    else if (typeof A[k] == "number") m[k] = lerp(A[k], B[k], f);
    else m[k] = f < 0.5 ? A[k] : B[k];
  }
  MOODS._mix = m;
  mood("_mix", t);
}

// ---------- 2D helpers ----------
const P = (x, y, z) => worldToScreen(V(x, y, z));
const fadeIn = (t, at, d = 0.6) => lin(t, at, at + d);
const fadeOut = (t, at, d = 0.6) => 1 - lin(t, at, at + d);
function tween(t, keys) {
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
function note(s) {
  // small reconstruction note, bottom right
  _soft(() => tracked(s, W * 0.93, H * 0.93, 17, PAL.soft, "right", 0.2));
}
function tankIcon(fill, a, warmth) {
  if (a <= 0) return;
  const x = W * 0.8,
    y = H * 0.3,
    w = 190,
    h = 230;
  opacity(a, () => {
    dScrim(x - 150, y - 90, 300 + w, h + 220, 1, 0.5);
    _soft(() => {
      c.save();
      c.beginPath();
      c.rect(x, y, w, h);
      c.clip();
      const lvl = y + h * (1 - fill);
      const g = c.createLinearGradient(0, lvl, 0, y + h);
      g.addColorStop(0, warmth > 0.5 ? "#8a4a1c" : "#5a2c10");
      g.addColorStop(1, "#2a1206");
      rect(x, lvl, w, y + h - lvl, g);
      c.restore();
      c.strokeStyle = PAL.ink;
      c.lineWidth = 2.4;
      c.strokeRect(x, y, w, h);
      line(x - 12, y + h * 0.03, x + w + 12, y + h * 0.03, PAL.danger, 1.6);
      tracked("Tank level", x + w / 2, y - 30, 20, PAL.soft, "center");
      opacity(sat((fill - 0.85) / 0.08), () => label("Nearly full", x + w / 2, y + h + 46, 40, "Serif", PAL.ink, "center"));
    });
  });
}
function viscosityPanel(t, h, a) {
  if (a <= 0) return;
  const x = W * 0.6,
    y = H * 0.17,
    w = W * 0.33,
    hh = H * 0.5;
  opacity(a, () => {
    rect(x - 30, y - 70, w + 60, hh + 170, PAL.panel);
    _soft(() => {
      tracked("How thick molasses gets as it cools", x, y - 30, 20, PAL.accent);
      const base = y + hh,
        bw = w * 0.28,
        unit = hh / 11;
      // warm bar
      const a1 = fadeIn(t, h.eighteen - 0.4, 0.6);
      rect(x + w * 0.1, base - unit * a1, bw, unit * a1, "#b0703a");
      label("Warm", x + w * 0.1 + bw / 2, base + 34, 30, "Serif", PAL.ink, "center");
      label("\u00d71", x + w * 0.1 + bw / 2, base - unit - 26, 30, "Serif", PAL.soft, "center");
      // cooled bar grows to ten times
      const g = out(lin(t, h.ten - 1.1, h.thicker + 0.2));
      rect(x + w * 0.58, base - unit * (1 + 9 * g) * a1, bw, unit * (1 + 9 * g) * a1, "#4a2410");
      c.strokeStyle = "#c08a5a";
      c.lineWidth = 1.5;
      c.strokeRect(x + w * 0.58, base - unit * (1 + 9 * g) * a1, bw, unit * (1 + 9 * g) * a1);
      label("18 \u00b0F cooler", x + w * 0.58 + bw / 2, base + 34, 30, "Serif", PAL.ink, "center");
      opacity(fadeIn(t, h.ten, 0.5), () => label("\u00d710+", x + w * 0.58 + bw / 2, base - unit * (1 + 9 * g) - 30, 44, "Serif", PAL.accent, "center"));
      line(x, base, x + w, base, PAL.rule, 1.4);
      tracked("Sharp, Kennedy and Rubinstein, 2016", x, base + 86, 16, PAL.soft, "left", 0.16);
    });
  });
}
function blueprint(t, sh) {
  const h = sh.hits;
  const g = c.createRadialGradient(W * 0.5, H * 0.45, 0, W * 0.5, H * 0.45, W * 0.7);
  g.addColorStop(0, "#1c3a5c");
  g.addColorStop(1, "#0b1a2c");
  rect(0, 0, W, H, g);
  for (let x = 0; x < W; x += 48) line(x, 0, x, H, "#9fc3e61a", 1);
  for (let y = 0; y < H; y += 48) line(0, y, W, y, "#9fc3e61a", 1);
  const ink = "#d9e8f5",
    a = fadeIn(t, sh.at + 0.2, 1.4),
    cx = W * 0.7,
    cy = H * 0.5,
    sc = 7.2; // px per ft
  opacity(a, () => {
    c.strokeStyle = ink;
    c.lineWidth = 2;
    // elevation
    const left = cx - TR * sc,
      top = cy - TH * sc * 0.5,
      bottom = cy + TH * sc * 0.5;
    c.strokeRect(left, top, TR * 2 * sc, TH * sc);
    for (let r = 1; r < RINGS; r++) line(left, top + (r * TH * sc) / RINGS, left + TR * 2 * sc, top + (r * TH * sc) / RINGS, "#d9e8f566", 1);
    c.beginPath();
    c.moveTo(left, top);
    c.lineTo(cx, top - 7 * sc);
    c.lineTo(left + TR * 2 * sc, top);
    c.stroke();
    line(left - 40, top, left - 40, bottom, ink, 1.4);
    line(left - 50, top, left - 30, top, ink, 1.4);
    line(left - 50, bottom, left - 30, bottom, ink, 1.4);
    label("50 ft", left - 60, cy, 26, "Serif", ink, "right");
    line(left, bottom + 40, left + TR * 2 * sc, bottom + 40, ink, 1.4);
    line(left, bottom + 30, left, bottom + 50, ink, 1.4);
    line(left + TR * 2 * sc, bottom + 30, left + TR * 2 * sc, bottom + 50, ink, 1.4);
    label("about 90 ft", cx, bottom + 72, 26, "Serif", ink, "center");
    tracked("Molasses tank, Commercial Street, 1915", left, top - 7 * sc - 34, 18, "#9fc3e6", "left", 0.2);
    tracked("Reconstructed outline", left, bottom + 112, 16, "#9fc3e6aa", "left", 0.2);
  });
  // the seal lands on the drawing
  const sa = fadeIn(t, h.seal, 0.35);
  if (sa > 0) {
    const sx = W * 0.86,
      sy = H * 0.8,
      sr = 70 * (1.25 - 0.25 * out(sa));
    opacity(sa, () => {
      circle(sx, sy, sr, "#c8553d", 4);
      circle(sx, sy, sr * 0.8, "#c8553d", 2);
      tracked("Engineer", sx, sy - 8, 18, "#e0735a", "center", 0.2);
      tracked("Sealed", sx, sy + 18, 18, "#e0735a", "center", 0.2);
    });
  }
}

// ---------- shots ----------
async function draw(shot, p, t, local) {
  const h = shot.hits || {},
    dur = (FILM.shots[FILM.shots.indexOf(shot) + 1]?.at ?? FILM.duration) - shot.at,
    k = shot.kind,
    BURST = FILM.shots.find((s) => s.kind == "burst").hits.split;
  let overlay = () => {},
    flat = false;
  const preFlood = () => {
    era("1919");
    setBuilt(1);
    setBurst(0);
    setFlood(0);
    setShove(0);
    setBuckle(0);
    debris.visible = false;
  };
  if (k == "open") {
    preFlood();
    tankMat.map = tankTexture(1, 1);
    cam(tween(p, [[0, [-420, 260, 300]], [1, [-330, 200, 220]]]), tween(p, [[0, [-30, 10, -70]], [1, [-10, 12, -85]]]), 40);
    mood("day", t);
    overlay = () => {
      dDate("15 January 1919", "Boston \u00b7 North End", fadeIn(t, shot.at + 0.6, 1.0) * fadeOut(t, h.forty - 0.6));
      dFigure(W * 0.86, H * 0.2, "40 \u00b0F", "after days of frost", fadeIn(t, h.forty, 0.7), { size: 110, align: "right" });
      dPlace(P(-120, 2, 0), "Commercial Street", "", fadeIn(t, h.north, 1.0), { rise: 70, side: -1 });
      note("Illustrative reconstruction");
    };
  } else if (k == "tank") {
    preFlood();
    tankMat.map = tankTexture(1, 1);
    cam(tween(p, [[0, [-170, 8, -30]], [1, [-128, 7, -36]]]), [TANK.x, 28, TANK.z], 46);
    mood("day", t);
    overlay = () => {
      const a = fadeIn(t, h.tall, 0.8) * fadeOut(t, h.alcohol - 0.6);
      dSpan(P(TANK.x - TR - 3, 2, TANK.z + 6), P(TANK.x - TR - 3, 2 + TH, TANK.z + 6), "50 ft", a, { offset: [-80, 0], size: 36 });
      dPlace(P(TANK.x - 10, TH + 9, TANK.z), "Molasses tank", "shipped in from the Caribbean", fadeIn(t, h.caribbean - 0.4, 1.0) * fadeOut(t, h.alcohol - 0.6), { rise: 60, side: 1 });
      dTitle("United States Industrial Alcohol", "Alcohol for drinks and munitions", fadeIn(t, h.alcohol, 1.0), { size: 64 });
      note("Illustrative reconstruction");
    };
  } else if (k == "build") {
    era("build");
    setBurst(0);
    setFlood(0);
    setShove(0);
    setBuckle(0);
    debris.visible = false;
    setBuilt(sat(lin(t, shot.at + 0.25, h.y1915 + 0.4) + 0.001));
    const leak = smooth(lin(t, h.leaked, h.leaked + 1.8)),
      paint = smooth(lin(t, h.painted, h.painted + 0.9));
    tankMat.map = tankTexture(leak, paint);
    const a = -2.5 + 0.22 * p;
    cam([TANK.x + 190 * cos(a), 62 - 10 * p, TANK.z + 190 * sin(a)], [TANK.x, 22, TANK.z], 42);
    mood("day", t);
    overlay = () => {
      dScrim(-W * 0.06, H * 0.06, W * 0.6, H * 0.58, fadeIn(t, h.treasurer - 0.4, 0.6), 0.75);
      dDate("1915", "Built in a hurry", fadeIn(t, shot.at + 0.4, 0.8) * fadeOut(t, h.treasurer - 0.8));
      dLedger(
        [
          { text: "In charge: the company treasurer", at: h.treasurer },
          { text: "Not properly tested with water", at: h.tested },
          { text: "Leaked from the start", at: h.leaked },
          { text: "Kids caught the drips in pails", at: h.pails },
          { text: "Painted brown", at: h.painted },
        ],
        W * 0.07,
        H * 0.2,
        t,
        { size: 46 },
      );
      note("Illustrative reconstruction");
    };
  } else if (k == "topup") {
    preFlood();
    tankMat.map = tankTexture(1, 1);
    cam(tween(p, [[0, [-150, 46, -380]], [1, [-118, 40, -340]]]), [40, 20, -120], 40);
    mood("day", t);
    overlay = () => {
      const fill = lerp(0.58, 0.97, smooth(lin(t, shot.at + 0.4, h.warm + 0.6)));
      tankIcon(fill, fadeIn(t, shot.at + 0.2, 0.6) * fadeOut(t, h.noon - 0.5), lin(t, h.warm - 0.5, h.warm + 0.5));
      dDate("January 1919", "A fresh shipment", fadeIn(t, shot.at + 0.3, 0.7) * fadeOut(t, h.noon - 0.5));
      dDate("15 January", "Just after noon", fadeIn(t, h.noon - 0.2, 0.6));
      note("Illustrative reconstruction");
    };
  } else if (k == "burst") {
    era("1919");
    setBuilt(1);
    debris.visible = false;
    tankMat.map = tankTexture(1, 1);
    const tau = t - h.split;
    setBurst(tau);
    setFlood(tau);
    // each part moves when the front reaches it (front about 51 ft/s at first)
    setShove(smooth(lin(tau, 2.1, 3.6)));
    setBuckle(smooth(lin(tau, 0.7, 1.7)));
    const shake = tau > 0 ? 1.4 * exp(-tau * 1.6) : 0;
    const cp = tween(t, [
      [shot.at, [-330, 150, -360, 0, 16, -80]],
      [h.split + 3, [-315, 140, -345, 0, 12, -70]],
      [h.shoved - 1.0, [-300, 130, -330, -40, 10, -60]],
      [h.shoved + 0.6, [-260, 90, -300, -150, 14, -80]],
      [h.buckled - 1.0, [-252, 86, -292, -140, 14, -78]],
      [h.buckled + 0.6, [-150, 60, -150, 0, 24, 0]],
      [shot.at + dur, [-138, 56, -140, 4, 24, 0]],
    ]);
    cam([cp[0] + shake * sin(t * 41), cp[1] + shake * sin(t * 37), cp[2]], [cp[3], cp[4], cp[5]], 42);
    mood("day", t);
    overlay = () => {
      dFigure(W * 0.88, H * 0.18, "2.3 million", "gallons", fadeIn(t, h.gallons - 0.6, 0.7) * fadeOut(t, h.mph - 0.5), { size: 100, align: "right" });
      dFigure(W * 0.88, H * 0.18, "\u2248 35 mph", "about 56 km/h", fadeIn(t, h.mph, 0.7) * fadeOut(t, h.shoved - 0.6), { size: 100, align: "right" });
      dPlace(P(-150, 36, -80), "Firehouse", "pushed off its foundation", fadeIn(t, h.shoved + 0.3, 0.9) * fadeOut(t, h.buckled - 0.5), { rise: 70, side: -1 });
      dPlace(P(0, ELEV_Y + 4, 0), "Elevated railway", "girders bent", fadeIn(t, h.buckled + 0.3, 0.9), { rise: 80, side: 1 });
      note("Illustrative reconstruction \u00b7 wave shape simplified");
    };
  } else if (k == "cold") {
    era("1919");
    setBuilt(1);
    setBurst(60);
    setShove(1);
    setBuckle(1);
    debris.visible = true;
    tankMat.map = tankTexture(1, 1);
    const cool = smooth(lin(t, h.afternoon - 0.5, h.held + 0.8));
    setFlood(40 + local * 0.2, cool);
    flood.material.color.copy(ncol("#4a2410").lerp(ncol("#2e1608"), cool));
    flood.material.roughness = lerp(0.2, 0.38, cool);
    cam(tween(p, [[0, [-215, 52, -205]], [1, [-190, 44, -190]]]), [20, 2, -70], 44);
    moodMix("late", "dusk", smooth(lin(t, h.afternoon - 1.5, h.held + 1.0)), t);
    overlay = () => {
      viscosityPanel(t, h, fadeIn(t, h.harvard - 0.2, 0.7) * fadeOut(t, h.afternoon - 0.2));
      note("Illustrative reconstruction");
    };
  } else if (k == "toll") {
    era("1919");
    setBuilt(1);
    setBurst(60);
    setShove(1);
    setBuckle(1);
    debris.visible = true;
    setFlood(60, 1);
    flood.material.color.copy(ncol("#2e1608"));
    flood.material.roughness = 0.38;
    cam(tween(p, [[0, [-290, 140, -340]], [1, [-270, 130, -320]]]), [-40, 0, -100], 40);
    mood("dusk", t);
    overlay = () => {
      dFigure(W * 0.24, H * 0.42, "21", "people died", fadeIn(t, h.died - 0.3, 1.0), { size: 170 });
      dFigure(W * 0.24, H * 0.72, "about 150", "injured", fadeIn(t, h.hurt - 0.3, 1.0), { size: 70 });
    };
  } else if (k == "court") {
    flat = true;
    blueprint(t, shot);
    dLedger(
      [
        { text: "Company: anarchists did it", at: h.anarchists - 0.2, strike: h.blamed },
        { text: "Auditor, 1925: the company is to blame", at: h.y1925 },
      ],
      W * 0.07,
      H * 0.3,
      t,
      { size: 44, fadeAt: h.puleo - 0.8 },
    );
    dTitle("According to historian Stephen Puleo", "Engineers now sign and seal their plans", fadeIn(t, h.puleo, 1.0), { size: 60 });
  } else if (k == "today" || k == "end") {
    era("today");
    setBurst(0);
    setFlood(0);
    debris.visible = false;
    if (k == "today") {
      const q = smooth(lin(t, h.fields + 0.6, h.plaque - 0.1));
      const far = [-150, 70, -330],
        farT = [0, 0, -110],
        near = [-52.5, 3.6, -29.5],
        nearT = [-60.5, 2.5, -35.5];
      cam(far.map((v, i) => lerp(v, near[i], q)), farT.map((v, i) => lerp(v, nearT[i], q)), lerp(40, 34, q));
      mood("day", t);
      overlay = () => {
        dPlace(P(10, 1, -115), "Where the tank stood", "ball fields by the harbour", fadeIn(t, h.fields - 0.3, 0.8) * fadeOut(t, h.fields + 1.4), { rise: 80, side: 1 });
        opacity(fadeIn(t, h.plaque - 0.2, 0.6), () => _soft(() => tracked("A small plaque marks the site", W * 0.07, H * 0.86, 24, PAL.ink, "left", 0.18)));
        note("Illustration \u00b7 plaque text not reproduced");
      };
    } else {
      cam([-52.5, 3.6, -29.5], [-60.5, 2.5, -35.5], 34);
      mood("day", t);
    }
  }
  if (!flat) {
    paint();
    shade(0.12, 0.42);
    overlay();
    finish(t, { grain: 0.045, vignette: 0.34 });
  } else finish(t, { grain: 0.035, vignette: 0.3, grade: "" });
  if (k == "end") {
    rect(0, 0, W, H, `rgba(5,6,8,${0.86 * fadeIn(t, shot.at, 0.9)})`);
    opacity(fadeIn(t, shot.at + 0.4, 1.0), () =>
      _soft(() => {
        textFit(FILM.title, W / 2, H * 0.44, 76, W * 0.8, PAL.ink, "Serif", "center");
        dRule(W / 2 - 60, H * 0.5, W / 2 + 60, H * 0.5, 1, PAL.accent, 1.6);
        tracked("Boston \u00b7 15 January 1919", W / 2, H * 0.55, 22, PAL.soft, "center");
        label("In memory of the twenty-one people who died", W / 2, H * 0.62, 30, "SerifItalic", PAL.soft, "center");
        tracked(FILM.channel, W / 2, H * 0.9, 16, PAL.soft + "aa", "center", 0.3);
      }, 18),
    );
  }
  // cuts: a short dip at each shot edge, and to black at the very start and end
  const edge = 1 - lin(local, 0, 0.35);
  if (edge > 0 && shot.at > 0) rect(0, 0, W, H, `rgba(5,7,9,${edge * 0.85})`);
  const open = 1 - lin(t, 0, 0.8),
    close = lin(t, FILM.duration - 1.0, FILM.duration - 0.1);
  if (open > 0) rect(0, 0, W, H, `rgba(5,7,9,${open})`);
  if (close > 0) rect(0, 0, W, H, `rgba(5,7,9,${close})`);
}
