// Common Three.js stage. Units on the compositing canvas are output pixels.
const vertical = FILM.layout === "vertical",
  W = vertical ? 1080 : 1920,
  H = vertical ? 1920 : 1080;
const C = document.querySelector("#C");
C.width = W;
C.height = H;
const T = THREE,
  c = C.getContext("2d", { alpha: false });
const { min, max, floor, abs, sin, cos, exp, pow, round, sqrt, PI, hypot } =
    Math,
  sat = (x) => min(1, max(0, x)),
  smooth = (x) => sat(x) ** 2 * (3 - 2 * sat(x)),
  S = (t, a, b) => smooth((t - a) / (b - a)),
  lin = (t, a, b) => sat((t - a) / (b - a)),
  lerp = (x, y, f) => x + (y - x) * f,
  out = (x) => 1 - (1 - sat(x)) ** 3;
let seed = 1033;
function rnd() {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
  return seed / 4294967296;
}
const V = (x, y, z) => new T.Vector3(x, y, z),
  col = (x) => new T.Color(x);
// Palettes. A film picks one with FILM.palette = "name" or
// { preset: "name", accent: "#...", ... } to override single roles.
// Roles: accent (lines, marks, eyebrows), warm (second highlight), danger
// (loss, warning), ink (main text), soft (secondary text), panel (label
// backing, with alpha), rule (hairlines), shadow (text shadow), grade
// (CSS colour laid over the frame at low alpha by finish()).
const PALETTES = {
  hud: { accent: "#7df5d3", warm: "#ffd19e", danger: "#ff8259", ink: "#f1f0e9", soft: "#b9c6c9", panel: "#061019ee", rule: "#f1f0e9", shadow: "#000", grade: "" },
  archive: { accent: "#e0b872", warm: "#f3dcae", danger: "#c8553d", ink: "#f4ecdc", soft: "#cdbfa6", panel: "#1b1610d9", rule: "#f4ecdc", shadow: "#0008", grade: "#3a2a1410" },
  coast: { accent: "#e8c27a", warm: "#f5e3bf", danger: "#d0613f", ink: "#f7f1e3", soft: "#c9d3d2", panel: "#14202acc", rule: "#f7f1e3", shadow: "#0007", grade: "#20303c0c" },
  slate: { accent: "#9cc6d9", warm: "#e9d6a7", danger: "#e07a5f", ink: "#eef2f3", soft: "#aab8bf", panel: "#101820d9", rule: "#eef2f3", shadow: "#0008", grade: "" },
  ember: { accent: "#f0a35e", warm: "#f6d7a7", danger: "#e4573d", ink: "#fbf1e4", soft: "#d6c3ad", panel: "#1d120cdd", rule: "#fbf1e4", shadow: "#0009", grade: "#40200810" },
  campaign: { accent: "#d9c27a", warm: "#e9dcb4", danger: "#b8483a", ink: "#f2ead6", soft: "#c4b89a", panel: "#1a1712dd", rule: "#f2ead6", shadow: "#0009", grade: "#30241008", sideA: "#4f7cac", sideB: "#b8483a" },
};
const PAL = (() => {
  const f = FILM.palette || "hud",
    o = typeof f == "string" ? { preset: f } : f;
  return { ...PALETTES.hud, ...(PALETTES[o.preset] || {}), ...o };
})();
// Old names stay as aliases so older scenes keep working.
const mint = PAL.accent,
  warm = PAL.warm,
  red = PAL.danger,
  paper = PAL.ink;
const imgs = {};
const loaded = Promise.all([
  ...Object.entries({
    Display: "NotoSans-Bold",
    Book: "NotoSerif-Regular",
    Mono: "DejaVuSansMono",
    Serif: "Caladea-Regular",
    SerifItalic: "Caladea-Italic",
    SerifBold: "Caladea-Bold",
  }).map(async ([name, file]) => {
    const font = new FontFace(name, "url(/system/" + file + ".ttf)");
    document.fonts.add(await font.load());
  }),
  ...Object.entries(FILM.images || {}).map(async ([id, file]) => {
    const im = new Image();
    im.src = "/assets/" + file;
    try {
      await im.decode();
    } catch {
      throw Error("Missing or invalid image " + file);
    }
    imgs[id] = im;
  }),
  ...Object.entries(FILM.fonts || {}).map(async ([name, file]) => {
    const font = new FontFace(name, "url(/assets/" + file + ")");
    document.fonts.add(await font.load());
  }),
]);
const renderer = FILM.canvasOnly
  ? null
  : new T.WebGLRenderer({
      antialias: true,
      preserveDrawingBuffer: true,
      alpha: false,
      powerPreference: "high-performance",
    });
const RS = FILM.renderScale || 1;
renderer?.setPixelRatio(1);
renderer?.setSize(Math.round(W * RS), Math.round(H * RS), false);
let camera = new T.PerspectiveCamera(45, W / H, 0.18, 6700),
  scene = new T.Scene(),
  mapScene = new T.Scene();
function cam(pos, tar, fov, roll = 0) {
  camera.position.set(...pos);
  camera.fov = fov;
  camera.lookAt(...tar);
  camera.rotateZ(roll);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
}
function worldToScreen(v3) {
  const p = v3.clone().project(camera);
  return [(p.x * 0.5 + 0.5) * W, (-p.y * 0.5 + 0.5) * H];
}
function paint(s = scene) {
  renderer.render(s, camera);
  c.drawImage(renderer.domElement, 0, 0, W, H);
}
function canv(w, h, fn) {
  let a = document.createElement("canvas");
  a.width = w;
  a.height = h;
  fn(a.getContext("2d"), w, h);
  return a;
}
function tex(x, m = 1, n = 1) {
  let a = new T.Texture(typeof x == "string" ? imgs[x] : x);
  a.wrapS = a.wrapT = T.RepeatWrapping;
  a.repeat.set(m, n);
  a.needsUpdate = true;
  return a;
}
function add(mesh, par = scene) {
  par.add(mesh);
  return mesh;
}
function mesh(g, m, p = scene) {
  return add(new T.Mesh(g, m), p);
}
const basic = (props) => new T.MeshBasicMaterial(props),
  std = (props) => new T.MeshStandardMaterial(props),
  lambert = (props) => new T.MeshLambertMaterial(props);
function grid(nx, ny, vertex) {
  let pos = [],
    uv = [],
    cl = [],
    face = [];
  for (let j = 0; j <= ny; j++)
    for (let i = 0; i <= nx; i++) {
      let [x, y, z, u, v, r, g, b] = vertex(i / nx, j / ny, i, j);
      pos.push(x, y, z);
      uv.push(u, v);
      if (r != null) cl.push(r, g, b);
      let l = j * (nx + 1) + i;
      if (i < nx && j < ny)
        face.push(l, l + nx + 1, l + 1, l + 1, l + nx + 1, l + nx + 2);
    }
  let a = new T.BufferGeometry();
  a.setIndex(face);
  a.setAttribute("position", new T.Float32BufferAttribute(pos, 3));
  a.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  if (cl.length) a.setAttribute("color", new T.Float32BufferAttribute(cl, 3));
  a.computeVertexNormals();
  return a;
}
function box(x, y, z, w, h, d, m, p = scene, ry = 0) {
  let o = mesh(new T.BoxGeometry(w, h, d), m, p);
  o.position.set(x, y, z);
  o.rotation.y = ry;
  return o;
}
function line(x, y, x2, y2, co, w = 2) {
  c.beginPath();
  c.moveTo(x, y);
  c.lineTo(x2, y2);
  c.strokeStyle = co;
  c.lineWidth = w;
  c.stroke();
}
function label(
  s,
  x,
  y,
  size = 30,
  font = "Mono",
  color = paper,
  align = "left",
  spacing = 0,
) {
  c.font = size + "px " + font;
  c.textAlign = align;
  c.textBaseline = "middle";
  c.fillStyle = color;
  c.letterSpacing = spacing + "px";
  c.fillText(s, x, y);
  c.letterSpacing = "0px";
}
function circle(x, y, r, co, w = 0) {
  c.beginPath();
  c.arc(x, y, r, 0, PI * 2);
  if (w) {
    c.strokeStyle = co;
    c.lineWidth = w;
    c.stroke();
  } else {
    c.fillStyle = co;
    c.fill();
  }
}
function rect(x, y, w, h, co) {
  c.fillStyle = co;
  c.fillRect(x, y, w, h);
}
function shade(top = 0, bot = 0.65) {
  let g = c.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, "rgba(2,5,9," + top + ")");
  g.addColorStop(0.34, "rgba(2,5,9,0)");
  g.addColorStop(0.58, "rgba(2,5,9,0)");
  g.addColorStop(1, "rgba(2,5,9," + bot + ")");
  rect(0, 0, W, H, g);
}
function opacity(a, fn) {
  if (a <= 0) return;
  c.save();
  c.globalAlpha *= sat(a);
  fn();
  c.restore();
}
