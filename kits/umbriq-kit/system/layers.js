function card(im, ww, hh, txt, angle = 0) {
  const w = ww + 170,
    h = hh + 180;
  return canv(w, h, (d) => {
    d.translate(w / 2, h / 2);
    const torn = (w, h, rough) => {
      d.beginPath();
      let a = -w / 2,
        b = -h / 2;
      for (let j = 0; j < 4; j++) {
        let n = floor((j % 2 ? h : w) / 6);
        for (let i = 0; i <= n; i++) {
          let q = i / n,
            r = (sin(i * 2) * 0.25 + rnd() - 0.5) * rough;
          d.lineTo(
            [a + q * w, a + w + r, a + w - w * q, a + r][j],
            [b + r, b + q * h, b + h + r, b + h - h * q][j],
          );
        }
      }
      d.closePath();
    };
    d.shadowColor = "#000e";
    d.shadowBlur = 31;
    d.shadowOffsetY = 21;
    d.fillStyle = "#e4dfd5";
    torn(ww + 32, hh + 32, 9);
    d.fill();
    d.shadowBlur = 0;
    d.shadowOffsetY = 0;
    d.shadowColor = "transparent";
    d.save();
    d.beginPath();
    d.rect(-ww / 2, -hh / 2, ww, hh);
    d.clip();
    let sc = max(ww / im.width, hh / im.height);
    d.filter = "contrast(1.04) saturate(.26)";
    d.drawImage(im, (-im.width * sc) / 2, (-im.height * sc) / 2, im.width * sc, im.height * sc);
    d.restore();
    if (txt) {
      d.translate(0, hh / 2 + 5);
      d.rotate(angle - 0.026);
      d.font = "bold 34px Mono";
      let tw = d.measureText(txt).width + 67;
      d.shadowColor = "#0009";
      d.shadowBlur = 11;
      d.shadowOffsetY = 8;
      torn(tw, 74, 4);
      d.fillStyle = "#dae475";
      d.fill();
      d.shadowColor = "transparent";
      d.fillStyle = "#131817";
      d.textBaseline = "middle";
      d.textAlign = "center";
      d.fillText(txt, 0, 1);
    }
  });
}
function mark(x, y, co, p = 1) {
  c.save();
  c.shadowColor = co;
  c.shadowBlur = 21;
  circle(x, y, 8, co);
  circle(x, y, 15, co, 1.8);
  opacity(1 - p, () => circle(x, y, 17 + 49 * p, co, 2.9));
  c.restore();
}
function leader(p, x, y, t, co = mint, a = 1, sz = 32) {
  let [x1, y1] = p,
    m = x1 + (x > x1 ? 1 : -1) * min(abs(x - x1) * 0.75, abs(y1 - y)),
    e = out(a * 1.75);
  opacity(a * 2.25, () => {
    c.save();
    c.shadowColor = "#000";
    c.shadowBlur = 9;
    mark(x1, y1, co, (a + 0.2) % 1);
    line(x1, y1, lerp(x1, m, e), lerp(y1, y, e), co, 2.6);
    if (a > 0.32) line(m, y, lerp(m, x, sat((a - 0.32) * 2)), y, co, 2.6);
    c.restore();
    opacity((a - 0.52) * 2.2, () => {
      c.font = sz + "px Mono";
      let w = c.measureText(t).width + 46,
        xx = x - (x < x1 ? w : 0);
      rect(xx, y - sz * 0.95, w, sz * 1.9, PAL.panel);
      rect(xx, y - sz * 0.95, 4, sz * 1.9, co);
      label(t, xx + w * 0.5, y, sz, "Mono", paper, "center");
    });
  });
}
function reticle(p, r, t, co = mint) {
  let [x, y] = p;
  c.save();
  c.translate(x, y);
  c.shadowColor = co;
  c.shadowBlur = 13;
  for (let i = 0; i < 4; i++) {
    let a = (i * PI) / 2 + t * 0.22;
    c.beginPath();
    c.arc(0, 0, r, a, a + 1.12);
    c.strokeStyle = co;
    c.lineWidth = 3.5;
    c.stroke();
    let j = (i * PI) / 2;
    line((r + 7) * cos(j), (r + 7) * sin(j), (r + 22) * cos(j), (r + 22) * sin(j), co, 3.3);
  }
  mark(0, 0, co, (t * 1.31) % 1);
  c.restore();
}
// Reusable compositing functions. Cache card() and large textures in prepare().
function textFit(s, x, y, size, width, ink = paper, font = "Display", align = "left") {
  c.save();
  c.font = size + "px " + font;
  const fitted = min(size, (size * width) / max(1, c.measureText(s).width));
  label(s, x, y, fitted, font, ink, align);
  c.restore();
}
function caption(eyebrow, title, tone = mint) {
  const x = W * 0.072,
    y = vertical ? H * 0.713 : H * 0.785;
  c.save();
  c.shadowColor = "#000";
  c.shadowBlur = 9;
  rect(x, y - 46, 56, 5, tone);
  textFit(eyebrow, x, y, vertical ? 33 : 30, W * 0.8, tone, "Mono");
  textFit(title, x - 3, y + (vertical ? 85 : 87), vertical ? 74 : 100, W * (vertical ? 0.78 : 0.84));
  c.restore();
}
function stamp(s) {
  c.save();
  c.shadowBlur = 10;
  c.shadowColor = "#000";
  textFit(
    s,
    W * 0.071,
    vertical ? H * 0.111 : H * 0.092,
    vertical ? 30 : 26,
    W * 0.81,
    "#e1eced",
    "Mono",
  );
  c.restore();
}
function photoLayer(image, q, angle = -0.045) {
  const a = out(q * 6),
    sc = min((0.91 * W) / image.width, (0.78 * H) / image.height) * (0.94 + 0.12 * a + 0.035 * q);
  c.save();
  c.translate(W / 2, H * 0.49 - (1 - a) * 50);
  c.rotate(angle + 0.035 * q);
  c.scale(sc, sc);
  c.drawImage(image, -image.width / 2, -image.height / 2);
  c.restore();
}
function counter(s, p, t) {
  const n = s.value,
    progress = lin(t, s.at, s.land);
  const value = progress === 1 ? n : Math.trunc(n * (1 - (1 - progress) ** 1.5));
  const g = c.createRadialGradient(W * 0.5, H * 0.5, 0, W * 0.5, H * 0.5, max(W, H) * 0.56);
  g.addColorStop(0, "#112e4e");
  g.addColorStop(1, "#040d1c");
  rect(0, 0, W, H, g);
  for (let x = 0; x < W; x += 72) line(x, 0, x, H, "#7abaeb18");
  for (let y = 0; y < H; y += 72) line(0, y, W, y, "#7abaeb18");
  const cx = W * 0.5,
    cy = H * 0.48,
    r = min(W, H) * 0.36;
  for (let i = 0; i <= 96; i++) {
    const a = (i * PI) / 60 - PI * 1.3,
      R = r + (i % 4 ? 9 : 26);
    line(
      cx + cos(a) * r,
      cy + sin(a) * r,
      cx + cos(a) * R,
      cy + sin(a) * R,
      i <= 96 * progress ? mint : "#47627d",
      i % 4 ? 2 : 4,
    );
  }
  textFit(s.title, cx, cy - r * 0.47, 34, r * 1.36, paper, "Mono", "center");
  textFit(
    value.toLocaleString(FILM.locale || "en-US"),
    cx,
    cy,
    218,
    r * 1.76,
    paper,
    "Display",
    "center",
  );
  textFit(s.unit, cx, cy + r * 0.45, 43, r * 1.4, mint, "Mono", "center");
}
function closing(s, p) {
  const a = smooth(p * 5) * (1 - smooth((p - 0.86) / 0.14));
  opacity(a, () => {
    line(W * 0.455, H * 0.425, W * 0.545, H * 0.425, warm, 4);
    textFit(
      s.title || FILM.channel,
      W / 2,
      H * 0.49,
      vertical ? 64 : 89,
      W * 0.8,
      paper,
      "Book",
      "center",
    );
    textFit(s.note || "", W / 2, H * 0.57, vertical ? 32 : 33, W * 0.78, mint, "Mono", "center");
  });
}
// Geo coordinates in degrees -> pixels on an image made by fetch_sat_map.py.
function geoPoint(meta, lat, lon) {
  const n = 256 * 2 ** meta.zoom;
  return [
    (n * (lon + 180)) / 360 - meta.x0,
    (n * (1 - Math.asinh(Math.tan((lat * PI) / 180)) / PI)) / 2 - meta.y0,
  ];
}
function mapLayer(im, m, s, p, t) {
  const [x, y] = geoPoint(m, s.lat ?? m.lat, s.lon ?? m.lon);
  const sc = max(W / im.width, H / im.height) * (1.1 + 0.52 * smooth(p));
  const left = min(0, max(W - im.width * sc, W * 0.5 - x * sc)),
    top = min(0, max(H - im.height * sc, H * 0.48 - y * sc));
  const point = (x, y) => [left + sc * x, top + sc * y];
  c.drawImage(im, left, top, im.width * sc, im.height * sc);
  rect(0, 0, W, H, "#01152957");
  shade(0.22, 0.8);
  if (s.route) {
    const path = s.route.map((pair) => point(...geoPoint(m, ...pair)));
    const k = smooth(p) * (path.length - 1);
    c.save();
    c.lineJoin = "round";
    c.lineCap = "round";
    c.strokeStyle = mint;
    c.lineWidth = 6;
    c.beginPath();
    path.forEach(([a, b], i) => {
      if (i <= k) c.lineTo(a, b);
      else if (i === Math.ceil(k)) {
        const prev = path[i - 1];
        c.lineTo(lerp(prev[0], a, k % 1), lerp(prev[1], b, k % 1));
      }
    });
    c.stroke();
    c.restore();
  }
  reticle(point(x, y), 62, t);
  caption(s.label, s.title);

}

// Tilted map in map-pixel units, using a co-registered 256 x 256 elevation grid.
async function makeRelief(im, m, s) {
  const r = await fetch("/assets/" + m.elevation);
  if (!r.ok) throw Error("No elevation file");
  const h = new Float32Array(await r.arrayBuffer());
  if (h.length !== 256 * 256) throw Error("Expected a 256² Float32 terrain file");
  const world = new T.Scene();
  world.background = col(0x06121b);
  const unit = (40075016.686 * cos((m.lat * PI) / 180)) / (256 * 2 ** m.zoom);
  const height = (i, j) => ((h[j * 256 + i] - h[128 * 256 + 128]) * (s.exaggeration ?? 1)) / unit;
  const surface = grid(255, 255, (u, v, i, j) => [
    i * 6 - 768,
    height(i, j),
    j * 6 - 768,
    (i * 6 + 0.5) / 1536,
    1 - (j * 6 + 0.5) / 1536,
  ]);
  const bitmap = canv(2048, 2048, (d, w, h) => {
    d.filter = "saturate(.65) contrast(1.15)";
    d.drawImage(im, 0, 0, w, h);
  });
  mesh(surface, basic({ map: tex(bitmap), side: T.DoubleSide }), world);
  const [x, y] = geoPoint(m, s.lat ?? m.lat, s.lon ?? m.lon);
  const i = floor(x / 6),
    j = floor(y / 6),
    u = x / 6 - i,
    v = y / 6 - j;
  if (i < 0 || j < 0 || i >= 255 || j >= 255) throw Error("Map target falls outside this tile set");
  const Y = lerp(
    lerp(height(i, j), height(i + 1, j), u),
    lerp(height(i, j + 1), height(i + 1, j + 1), u),
    v,
  );
  return { world, point: V(x - 768, Y, y - 768) };
}
function reliefLayer(model, s, p, t) {
  const { world, point } = model;
  const d = (vertical ? 1.35 : 1) * lerp(740, 340, smooth(p));
  const { x, y, z } = point;
  cam([x - d * 0.17, y + d, z + d * (0.42 + 0.19 * p)], [x, y, z], 38, 0.074 - 0.12 * p);
  paint(world);
  shade(0.24, 0.83);
  reticle(worldToScreen(point), 56, t);
  caption(s.label, s.title);

}
