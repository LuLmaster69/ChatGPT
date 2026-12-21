// A working, replaceable 3D prop. This study is for testing the stage.
// Keep the shot dispatcher and build the real story's geometry in prepare().
let instrument,
  needle,
  photos = {},
  maps = {};
function metal(color) {
  return std({ color, roughness: 0.36, metalness: 0.47 });
}
function instrumentModel() {
  instrument = add(new T.Group());
  const brass = metal(0xc68a43),
    light = metal(0xefbe75),
    black = metal(0x262b31);
  function drum(radius, height, y, mat) {
    const m = mesh(new T.CylinderGeometry(radius, radius, height, 128), mat, instrument);
    m.position.y = y;
    return m;
  }
  function hoop(radius, tube, y, m) {
    let ring = mesh(new T.TorusGeometry(radius, tube, 12, 144), m, instrument);
    ring.position.y = y;
    ring.rotation.x = PI / 2;
  }
  drum(2.05, 0.38, 0, brass);
  hoop(2.01, 0.08, -0.14, black);
  hoop(2.02, 0.05, 0.17, light);
  hoop(1.94, 0.07, 0.21, brass);
  hoop(1.85, 0.019, 0.214, light);
  for (let i = 0; i < 128; i++) {
    let a = (i * PI) / 64;
    box(2.05 * cos(a), 0.01, 2.05 * sin(a), 0.035, 0.22, 0.018, brass, instrument, -a);
  }
  const dial = canv(2048, 2048, (d, w, h) => {
    d.translate(w / 2, h / 2);
    d.scale(4 / 3, 4 / 3);
    const g = d.createRadialGradient(-200, -330, 25, 0, 0, 810);
    g.addColorStop(0, "#fff2c9");
    g.addColorStop(1, "#af915c");
    d.fillStyle = g;
    d.fillRect(-768, -768, 1536, 1536);
    for (let i = 0; i < 42000; i++) {
      d.fillStyle = rnd() < 0.55 ? "#260a0117" : "#fff4c31c";
      d.fillRect(rnd() * 1536 - 768, rnd() * 1536 - 768, 3, 3);
    }
    for (let r of [294, 303, 436, 627, 635, 709, 721]) {
      d.beginPath();
      d.arc(0, 0, r, 0, 2 * PI);
      d.strokeStyle = "#634423";
      d.lineWidth = 3;
      d.stroke();
    }
    for (let i = 0; i < 360; i++) {
      d.save();
      d.rotate((i * PI) / 180);
      d.fillStyle = "#242329";
      d.fillRect(-2, -708, i % 5 ? 2 : 5, i % 10 === 0 ? 68 : i % 5 === 0 ? 49 : 22);
      if (i % 45 === 0) {
        const major = i % 90 === 0;
        for (let sign of [-1, 1]) {
          d.beginPath();
          d.moveTo(0, 0);
          d.lineTo(0, major ? -471 : -377);
          d.lineTo(59 * sign, -135);
          d.closePath();
          d.fillStyle = sign === 1 ? "#153435" : "#a48955";
          d.fill();
          d.stroke();
        }
        d.font = (major ? 114 : 54) + "px Book";
        d.textAlign = "center";
        d.fillStyle = i === 0 ? "#92281d" : "#202424";
        d.fillText(["N", "NE", "E", "SE", "S", "SW", "W", "NW"][i / 45], 0, major ? -509 : -516);
      }
      d.restore();
    }
  });
  const face = mesh(new T.CircleGeometry(1.845, 128), lambert({ map: tex(dial) }), instrument);
  face.rotation.x = -PI / 2;
  face.position.y = 0.206;
  needle = add(new T.Group(), instrument);
  for (let sign of [-1, 1]) {
    const shape = new T.Shape();
    shape.moveTo(-0.121, 0);
    shape.lineTo(0, sign * 1.55);
    shape.lineTo(0.121, 0);
    shape.closePath();
    const m = mesh(
      new T.ExtrudeGeometry(shape, {
        depth: 0.028,
        bevelSegments: 2,
        steps: 1,
        bevelSize: 0.014,
        bevelThickness: 0.012,
      }),
      metal(sign === 1 ? 0xcd3221 : 0x122837),
      needle,
    );
    m.rotation.x = -PI / 2;
    m.position.y = 0.284;
  }
  drum(0.152, 0.15, 0.3, brass);
  drum(0.078, 0.09, 0.38, black);
  const loop = mesh(new T.TorusGeometry(0.33, 0.054, 16, 56), brass, instrument);
  loop.rotation.x = PI / 2;
  loop.position.z = -2.46;
  box(0, 0, -2.11, 0.23, 0.2, 0.29, brass, instrument);
  const a = add(new T.DirectionalLight(0xffdfb1, 1.4));
  a.position.set(-3, 5, -4);
  const b = add(new T.DirectionalLight(0x8cdcff, 0.85));
  b.position.set(3, 2, 3);
  add(new T.HemisphereLight(0xdddce6, 0x6b514a, 0.84));
  scene.background = col(0x09151b);
}
async function prepare() {
  if (FILM.shots.some((s) => ["detail", "overhead"].includes(s.kind))) instrumentModel();
  for (const s of FILM.shots) {
    if (s.kind === "photo")
      photos[s.at] = card(imgs[s.image], vertical ? 830 : 1240, vertical ? 1020 : 730, s.tape || "");
    if (s.kind === "map" || s.kind === "relief") {
      const r = await fetch("/assets/" + s.meta);
      if (!r.ok) throw Error("Missing map metadata");
      maps[s.at] = await r.json();
      if (s.kind === "relief") maps[s.at] = await makeRelief(imgs[s.image], maps[s.at], s);
    }
  }
}
async function draw(s, p, t, local) {
  switch (s.kind) {
    case "detail":
    case "overhead": {
      const close = s.kind === "detail";
      const dist = vertical ? 1.93 : 1;
      if (close)
        cam(
          [(2.8 - 2.3 * p) * dist, (2.4 + 0.84 * p) * dist, 3.44 * dist],
          [vertical ? 0 : -0.66, 0.18, -0.42],
          38,
          0.12 - p * 0.13,
        );
      else cam([0.21, 6.62 * dist, 0.58], [vertical ? 0 : -1.22, 0, vertical ? 0.63 : 0.21], 47, -0.05);
      instrument.rotation.y = close ? 0.35 - 0.42 * S(p,0,.83) : -0.07 + PI * 2 * S(p, .1, .80);
      needle.rotation.y = -instrument.rotation.y + 0.39 * exp(-local * 1.6) * sin(8 * local);
      paint();
      shade(0.15, 0.84);
      const veil = c.createLinearGradient(0, H * 0.5, 0, H * 0.88);
      veil.addColorStop(0, "#01040900");
      veil.addColorStop(1, "#01050adc");
      rect(0, H * 0.5, W, H * 0.5, veil);
      stamp("ILLUSTRATION");
      caption(s.label, s.title, warm);
      break;
    }
    case "footage":
      await Workshop.plate(s.plate,local,s.frame || {});
      if (s.credit) stamp(s.credit);
      break;
    case "photo":
      photoLayer(photos[s.at], p);
      stamp(s.credit);
      break;
    case "relief":
      reliefLayer(maps[s.at], s, p, t);
      break;
    case "map":
      mapLayer(imgs[s.image], maps[s.at], s, p, t);
      break;
    case "counter":
      counter(s, p, t);
      break;
    case "end":
      closing(s, p);
      break;
    default:
      throw Error("Add a draw branch for " + s.kind);
  }
}
