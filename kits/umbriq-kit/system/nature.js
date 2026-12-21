// Nature kit: painted ground, grass, trees, water, sky and a filmic look.
// Everything is procedural and seeded, so every frame renders the same way
// on every run. Build heavy things in prepare(); only move uniforms in draw().
//
//   filmic({ exposure })            ACES tone mapping + sRGB output (call first)
//   const G = groundSet()          canvases: sand, grass, wet, dirt, macro
//   splatMaterial(G, { rep })      terrain material, blends 4 grounds by a
//                                  per-vertex "splat" weight (vec4)
//   splatAttr(geometry, fn)        fills "splat" from fn(x, y, z, normal)
//   grassField({ ... })            instanced tufts that sway with windTime()
//   forest({ ... })                instanced trunks and leafy crowns
//   waterMaterial({ ... })         fresnel water with moving ripples and sun glint
//   skyDome({ ... })               gradient sky with painted clouds
//   daylight({ ... })              sun + sky light, optional soft shadows
//   windTime(t)                    advance grass and water by the film clock
//   finish(t, { grain, vignette }) 2D film grain, vignette and palette grade
const NAT = { linear: false, timed: [] };

function filmic({ exposure = 1.0 } = {}) {
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = exposure;
  renderer.outputEncoding = T.sRGBEncoding;
  NAT.linear = true;
}
// Colour helper that respects filmic(): hex is authored in sRGB.
function ncol(hex) {
  const k = new T.Color(hex);
  return NAT.linear ? k.convertSRGBToLinear() : k;
}
function ctex(canvas, rep = 1, color = true) {
  const t = tex(canvas, rep, rep);
  if (color && NAT.linear) t.encoding = T.sRGBEncoding;
  t.anisotropy = min(8, renderer.capabilities.getMaxAnisotropy());
  t.minFilter = T.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  return t;
}

// ---------- tileable noise ----------
function hash2(i, j, s) {
  let n = Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(s, 982451653);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
}
function vnoise(period, s) {
  return (x, y) => {
    const i = floor(x),
      j = floor(y),
      fx = x - i,
      fy = y - j,
      u = fx * fx * (3 - 2 * fx),
      v = fy * fy * (3 - 2 * fy),
      P = (k) => ((k % period) + period) % period,
      h = (a, b) => hash2(P(a), P(b), s);
    return lerp(lerp(h(i, j), h(i + 1, j), u), lerp(h(i, j + 1), h(i + 1, j + 1), u), v);
  };
}
// fbm over a size x size tile, values roughly 0..1, wraps seamlessly.
function fbm(size, { base = 4, octaves = 5, gain = 0.5, seedN = 1, warp = 0 } = {}) {
  const out = new Float32Array(size * size),
    fns = [];
  for (let o = 0; o < octaves; o++) fns.push(vnoise(base << o, seedN * 31 + o));
  const wx = warp ? vnoise(base, seedN * 7 + 101) : null,
    wy = warp ? vnoise(base, seedN * 7 + 202) : null;
  let lo = 1e9,
    hi = -1e9;
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      let u = x / size,
        v = y / size;
      if (warp) {
        u += (wx(u * base, v * base) - 0.5) * warp;
        v += (wy(u * base, v * base) - 0.5) * warp;
      }
      let a = 1,
        sum = 0,
        norm = 0;
      for (let o = 0; o < octaves; o++) {
        const f = base << o;
        sum += a * fns[o](u * f, v * f);
        norm += a;
        a *= gain;
      }
      const val = sum / norm;
      out[y * size + x] = val;
      lo = min(lo, val);
      hi = max(hi, val);
    }
  for (let k = 0; k < out.length; k++) out[k] = (out[k] - lo) / (hi - lo);
  return out;
}
const hexRGB = (h) => {
  const k = new T.Color(h);
  return [k.r * 255, k.g * 255, k.b * 255];
};
// Paint a canvas from a noise field through a list of colour stops.
function rampCanvas(size, field, stops, jitter = 0) {
  const cs = stops.map(([p, h]) => [p, hexRGB(h)]);
  return canv(size, size, (d) => {
    const im = d.createImageData(size, size);
    for (let k = 0; k < size * size; k++) {
      let v = sat(field[k] + (jitter ? (hash2(k, 7, 3) - 0.5) * jitter : 0)),
        i = 0;
      while (i < cs.length - 2 && v > cs[i + 1][0]) i++;
      const [p0, a] = cs[i],
        [p1, b] = cs[i + 1],
        f = sat((v - p0) / (p1 - p0));
      im.data[k * 4] = lerp(a[0], b[0], f);
      im.data[k * 4 + 1] = lerp(a[1], b[1], f);
      im.data[k * 4 + 2] = lerp(a[2], b[2], f);
      im.data[k * 4 + 3] = 255;
    }
    d.putImageData(im, 0, 0);
  });
}
// Draw something at x,y and its wrapped copies, so the tile stays seamless.
function wrapDraw(size, x, y, r, fn) {
  for (const dx of [-size, 0, size])
    for (const dy of [-size, 0, size])
      if (x + dx > -r && x + dx < size + r && y + dy > -r && y + dy < size + r) fn(x + dx, y + dy);
}

// ---------- ground textures ----------
function sandCanvas(size = 1024, { light = "#cdbb94", mid = "#b9a57c", dark = "#9c875f", seedN = 11 } = {}) {
  const f = fbm(size, { base: 4, octaves: 6, seedN, warp: 0.4 });
  const cvs = rampCanvas(size, f, [[0, dark], [0.45, mid], [1, light]], 0.18);
  const d = cvs.getContext("2d"),
    rip = vnoise(8, seedN + 5);
  // wind ripples: soft darker bands, bent by noise
  d.globalAlpha = 0.09;
  d.strokeStyle = "#7d6a46";
  d.lineWidth = 1.6;
  for (let y = 0; y < size; y += 9) {
    d.beginPath();
    for (let x = 0; x <= size; x += 8) {
      const yy = y + (rip((x / size) * 8, (y / size) * 8) - 0.5) * 22;
      x ? d.lineTo(x, yy) : d.moveTo(x, yy);
    }
    d.stroke();
  }
  // grains and shell bits
  d.globalAlpha = 1;
  for (let k = 0; k < size * size * 0.02; k++) {
    const x = hash2(k, 1, seedN) * size,
      y = hash2(k, 2, seedN) * size,
      l = hash2(k, 3, seedN);
    d.fillStyle = l > 0.55 ? "rgba(255,250,235,.35)" : "rgba(90,70,40,.22)";
    d.fillRect(x, y, 1 + (l > 0.97), 1);
  }
  return cvs;
}
function grassCanvas(size = 1024, { dry = "#8c8650", lush = "#5b7036", deep = "#36492a", seedN = 21 } = {}) {
  const f = fbm(size, { base: 3, octaves: 5, seedN, warp: 0.6 });
  const cvs = rampCanvas(size, f, [[0, deep], [0.5, lush], [1, dry]], 0.1);
  const d = cvs.getContext("2d"),
    patch = vnoise(6, seedN + 9);
  // blades: short tapered strokes, mostly upright, shade varies with patches
  const greens = ["#7f9a4a", "#6b8a3e", "#4e6b2f", "#9aa45c", "#b8b06d", "#3f5a2a", "#86a35a"];
  for (let k = 0; k < size * size * 0.028; k++) {
    const x = hash2(k, 4, seedN) * size,
      y = hash2(k, 5, seedN) * size,
      pz = patch((x / size) * 6, (y / size) * 6),
      g = greens[floor(sat(pz * 0.6 + hash2(k, 6, seedN) * 0.55) * (greens.length - 0.01))],
      len = 4 + hash2(k, 7, seedN) * 9,
      ang = -PI / 2 + (hash2(k, 8, seedN) - 0.5) * 1.1;
    wrapDraw(size, x, y, 14, (xx, yy) => {
      d.strokeStyle = g;
      d.globalAlpha = 0.55 + hash2(k, 9, seedN) * 0.4;
      d.lineWidth = 0.7 + hash2(k, 10, seedN) * 1.1;
      d.beginPath();
      d.moveTo(xx, yy);
      d.quadraticCurveTo(xx + cos(ang) * len * 0.5 + 2, yy + sin(ang) * len * 0.5, xx + cos(ang) * len, yy + sin(ang) * len);
      d.stroke();
    });
  }
  // a few light tips catching the sun
  d.globalAlpha = 0.5;
  for (let k = 0; k < size * size * 0.002; k++) {
    d.fillStyle = "#d9d79a";
    d.fillRect(hash2(k, 11, seedN) * size, hash2(k, 12, seedN) * size, 1.5, 1.5);
  }
  d.globalAlpha = 1;
  return cvs;
}
function wetSandCanvas(size = 1024, { a = "#8a7a5c", b = "#6c5f48", seedN = 31 } = {}) {
  const f = fbm(size, { base: 3, octaves: 5, seedN, warp: 0.3 });
  const cvs = rampCanvas(size, f, [[0, b], [1, a]], 0.06);
  const d = cvs.getContext("2d");
  // glassy streaks left by backwash
  d.globalAlpha = 0.12;
  for (let k = 0; k < 160; k++) {
    const y = hash2(k, 1, seedN) * size,
      x = hash2(k, 2, seedN) * size,
      w = 60 + hash2(k, 3, seedN) * 220;
    wrapDraw(size, x, y, w, (xx, yy) => {
      const g = d.createLinearGradient(xx, yy, xx + w, yy);
      g.addColorStop(0, "rgba(255,255,255,0)");
      g.addColorStop(0.5, "rgba(230,236,240,1)");
      g.addColorStop(1, "rgba(255,255,255,0)");
      d.fillStyle = g;
      d.fillRect(xx, yy, w, 1.5 + hash2(k, 4, seedN) * 2);
    });
  }
  d.globalAlpha = 1;
  return cvs;
}
function dirtCanvas(size = 1024, { a = "#8c7a5a", b = "#5e5038", seedN = 41 } = {}) {
  const f = fbm(size, { base: 5, octaves: 6, seedN, warp: 0.5 });
  const cvs = rampCanvas(size, f, [[0, b], [1, a]], 0.25);
  const d = cvs.getContext("2d");
  for (let k = 0; k < size * size * 0.0012; k++) {
    const x = hash2(k, 1, seedN) * size,
      y = hash2(k, 2, seedN) * size,
      r = 1 + hash2(k, 3, seedN) * 3.5;
    d.fillStyle = hash2(k, 4, seedN) > 0.5 ? "rgba(200,190,170,.55)" : "rgba(40,32,22,.45)";
    d.beginPath();
    d.ellipse(x, y, r, r * 0.7, hash2(k, 5, seedN) * 3, 0, PI * 2);
    d.fill();
  }
  return cvs;
}
function macroCanvas(size = 512, seedN = 51) {
  const f = fbm(size, { base: 2, octaves: 5, seedN, warp: 0.8 });
  return rampCanvas(size, f, [[0, "#606060"], [1, "#ffffff"]]);
}
// A full ground set. Pass colour overrides per texture to suit the place.
function groundSet(o = {}) {
  return {
    sand: sandCanvas(o.size || 1024, o.sand),
    grass: grassCanvas(o.size || 1024, o.grass),
    wet: wetSandCanvas(o.size || 1024, o.wet),
    dirt: dirtCanvas(o.size || 1024, o.dirt),
    macro: macroCanvas(512),
  };
}

// ---------- splat terrain ----------
// rep: world units per texture tile for [sand, grass, wet, dirt]; macro: tile for
// the large-scale variation. Vertex colours (if any) still tint the result.
function splatMaterial(G, { rep = [60, 40, 80, 50], macro = 1400, roughness = 0.95, vertexColors = false } = {}) {
  const m = std({ roughness, metalness: 0, vertexColors });
  const maps = [G.sand, G.grass, G.wet, G.dirt].map((cv) => ctex(cv));
  const mac = ctex(G.macro, 1, false);
  m.onBeforeCompile = (sh) => {
    sh.uniforms.tS0 = { value: maps[0] };
    sh.uniforms.tS1 = { value: maps[1] };
    sh.uniforms.tS2 = { value: maps[2] };
    sh.uniforms.tS3 = { value: maps[3] };
    sh.uniforms.tMac = { value: mac };
    sh.uniforms.uRep = { value: new T.Vector4(...rep.map((r) => 1 / r)) };
    sh.uniforms.uMac = { value: 1 / macro };
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nattribute vec4 splat;\nvarying vec4 vSplat;\nvarying vec2 vWxz;")
      .replace(
        "#include <begin_vertex>",
        "#include <begin_vertex>\nvSplat = splat;\nvWxz = (modelMatrix * vec4(position, 1.0)).xz;",
      );
    sh.fragmentShader = sh.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
uniform sampler2D tS0, tS1, tS2, tS3, tMac;
uniform vec4 uRep; uniform float uMac;
varying vec4 vSplat; varying vec2 vWxz;
vec3 tri(sampler2D t, vec2 p) {
  // two scales, the second rotated, hide the tiling
  vec2 q = mat2(0.8, -0.6, 0.6, 0.8) * p * 0.37 + 0.31;
  return mix(texture2D(t, p).rgb, texture2D(t, q).rgb, 0.42);
}`,
      )
      .replace(
        "#include <map_fragment>",
        `vec3 c0 = tri(tS0, vWxz * uRep.x), c1 = tri(tS1, vWxz * uRep.y),
     c2 = tri(tS2, vWxz * uRep.z), c3 = tri(tS3, vWxz * uRep.w);
vec4 h = vec4(dot(c0, vec3(.33)), dot(c1, vec3(.33)), dot(c2, vec3(.33)), dot(c3, vec3(.33)));
vec4 w = max(vSplat, 0.0) * (0.55 + h);
w = pow(w, vec4(3.0));
w /= max(1e-4, dot(w, vec4(1.0)));
vec3 g = c0 * w.x + c1 * w.y + c2 * w.z + c3 * w.w;
float mc = texture2D(tMac, vWxz * uMac).r;
g *= 0.8 + 0.36 * mc;
diffuseColor.rgb *= g;`,
      );
  };
  return m;
}
// Fill the splat attribute. fn(x, y, z, ny) returns [sand, grass, wet, dirt].
function splatAttr(geo, fn) {
  const p = geo.attributes.position,
    n = geo.attributes.normal,
    a = new Float32Array(p.count * 4);
  for (let i = 0; i < p.count; i++) {
    const w = fn(p.getX(i), p.getY(i), p.getZ(i), n ? n.getY(i) : 1);
    a.set(w, i * 4);
  }
  if (geo.attributes.splat) {
    geo.attributes.splat.array.set(a);
    geo.attributes.splat.needsUpdate = true;
  } else geo.setAttribute("splat", new T.BufferAttribute(a, 4));
  return geo;
}

// ---------- grass ----------
function bladeCanvas(size = 256, { colors = ["#6f8a3f", "#8ea050", "#55702f", "#b3ad6a", "#a3a05a"], blades = 46, seedN = 61, seed_heads = false, base = "#4a5532" } = {}) {
  return canv(size, size, (d) => {
    for (let k = 0; k < blades; k++) {
      const x0 = size * (0.12 + 0.76 * hash2(k, 1, seedN)),
        h = size * (0.45 + 0.53 * hash2(k, 2, seedN)),
        lean = (hash2(k, 3, seedN) - 0.5) * size * 0.5,
        w = 2 + hash2(k, 4, seedN) * 4;
      const g = d.createLinearGradient(0, size, 0, size - h);
      const cA = colors[floor(hash2(k, 5, seedN) * colors.length)];
      g.addColorStop(0, base);
      g.addColorStop(0.35, cA);
      g.addColorStop(1, colors[floor(hash2(k, 6, seedN) * colors.length)]);
      d.fillStyle = g;
      d.beginPath();
      d.moveTo(x0 - w, size);
      d.quadraticCurveTo(x0 + lean * 0.3, size - h * 0.6, x0 + lean, size - h);
      d.quadraticCurveTo(x0 + lean * 0.3 + w * 0.4, size - h * 0.6, x0 + w, size);
      d.fill();
      if (seed_heads && hash2(k, 7, seedN) > 0.6) {
        d.fillStyle = "#cdb98a";
        d.beginPath();
        d.ellipse(x0 + lean, size - h, 3, 9, lean / size, 0, PI * 2);
        d.fill();
      }
    }
  });
}
// count tufts; place(i) returns [x, z, scale] or null. y comes from height(x, z).
// size: [width, height] of one tuft in world units. tint: colours mixed per tuft.
// fade: [near, far] camera distance over which tufts shrink away. Far tufts
// only read as dark specks, and the painted ground already carries the colour.
function grassField({ count = 20000, place, height = () => 0, size = [3, 2.4], canvas, tint = ["#ffffff", "#e8e4c8", "#cfd9b0", "#f2e3b5"], sway = 0.18, fade = [220, 620], parent = scene, shadows = false } = {}) {
  const geo = new T.BufferGeometry(),
    P = [],
    U = [],
    N = [],
    I = [];
  for (let q = 0; q < 3; q++) {
    const a = (q * PI) / 3,
      cx = cos(a) * 0.5,
      cz = sin(a) * 0.5,
      b = P.length / 3;
    P.push(-cx, 0, -cz, cx, 0, cz, cx, 1, cz, -cx, 1, -cz);
    U.push(0, 0, 1, 0, 1, 1, 0, 1);
    N.push(0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0);
    I.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  geo.setAttribute("position", new T.Float32BufferAttribute(P, 3));
  geo.setAttribute("uv", new T.Float32BufferAttribute(U, 2));
  geo.setAttribute("normal", new T.Float32BufferAttribute(N, 3));
  geo.setIndex(I);
  const mat = std({ map: ctex(canvas || bladeCanvas()), alphaTest: 0.45, side: T.DoubleSide, roughness: 0.9 });
  const uni = { uTime: { value: 0 }, uSway: { value: sway }, uFade: { value: new T.Vector2(...fade) } };
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uni);
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nuniform float uTime, uSway;\nuniform vec2 uFade;")
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
vec3 ip = vec3(instanceMatrix[3][0], 0.0, instanceMatrix[3][2]);
float ph = ip.x * 0.043 + ip.z * 0.061;
float gust = sin(uTime * 0.7 + ip.x * 0.004) * 0.5 + 0.5;
transformed.x += sin(uTime * 2.1 + ph) * uSway * position.y * position.y * (0.6 + gust);
transformed.z += cos(uTime * 1.7 + ph * 1.3) * uSway * 0.5 * position.y * position.y;
float camD = length(cameraPosition.xz - (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xz);
transformed *= 1.0 - smoothstep(uFade.x, uFade.y, camD);`,
      );
  };
  const im = new T.InstancedMesh(geo, mat, count),
    m4 = new T.Matrix4(),
    q = new T.Quaternion(),
    up = new T.Vector3(0, 1, 0),
    tints = tint.map(ncol);
  // Call im.userData.relayout() after the ground changes shape: place() and
  // height() are asked again, so tufts follow eroding or growing land.
  function layout() {
    let n = 0;
    for (let i = 0; i < count; i++) {
      const r = place(i);
      if (!r || !(r[2] ?? 1)) continue;
      const [x, z, s = 1] = r;
      q.setFromAxisAngle(up, hash2(i, 1, 77) * PI * 2);
      const sx = size[0] * s * (0.7 + hash2(i, 2, 77) * 0.6),
        sy = size[1] * s * (0.6 + hash2(i, 3, 77) * 0.8);
      m4.compose(V(x, height(x, z) - 0.05 * sy, z), q, V(sx, sy, sx));
      im.setMatrixAt(n, m4);
      im.setColorAt(n, tints[floor(hash2(i, 4, 77) * tints.length)]);
      n++;
    }
    im.count = n;
    im.instanceMatrix.needsUpdate = true;
    if (im.instanceColor) im.instanceColor.needsUpdate = true;
  }
  layout();
  im.userData.relayout = layout;
  im.castShadow = shadows;
  im.receiveShadow = shadows;
  im.frustumCulled = false;
  parent.add(im);
  NAT.timed.push(uni.uTime);
  return im;
}

// ---------- trees ----------
function blobGeometry(detail = 2, rough = 0.22, seedN = 1) {
  const g = new T.IcosahedronGeometry(1, detail),
    p = g.attributes.position,
    nz = vnoise(64, seedN);
  for (let i = 0; i < p.count; i++) {
    const v = V(p.getX(i), p.getY(i), p.getZ(i)).normalize(),
      k = 1 + (nz(v.x * 2.3 + 9, v.z * 2.3 + v.y * 1.7 + 9) - 0.5) * 2 * rough;
    p.setXYZ(i, v.x * k, v.y * k * 0.82, v.z * k);
  }
  g.computeVertexNormals();
  return g;
}
function leafCanvas(size = 512, { a = "#46562e", b = "#28351c", c = "#68783f", seedN = 71 } = {}) {
  const f = fbm(size, { base: 6, octaves: 4, seedN });
  const cvs = rampCanvas(size, f, [[0, b], [0.55, a], [1, c]], 0.3);
  const d = cvs.getContext("2d");
  for (let k = 0; k < 2600; k++) {
    d.fillStyle = hash2(k, 1, seedN) > 0.5 ? "rgba(160,190,110,.35)" : "rgba(20,35,15,.4)";
    const x = hash2(k, 2, seedN) * size,
      y = hash2(k, 3, seedN) * size;
    d.beginPath();
    d.ellipse(x, y, 3 + hash2(k, 4, seedN) * 4, 2, hash2(k, 5, seedN) * 3, 0, PI * 2);
    d.fill();
  }
  return cvs;
}
// kind "broad" (live oak, wind-shaped) or "pine". place(i) -> [x, z, scale] | null
function forest({ count = 400, place, height = () => 0, kind = "broad", scale = 30, leaves = ["#ffffff", "#e3ecd0", "#d0dcc0", "#f0e8c8"], bark = "#5b4a3a", lean = [0, 0], leaf, parent = scene, shadows = false } = {}) {
  const leafMat = std({ map: ctex(leafCanvas(512, leaf), 1), roughness: 0.92 }),
    barkMat = std({ color: ncol(bark), roughness: 1 });
  const crownGeo = kind == "pine" ? new T.ConeGeometry(1, 2.2, 9, 3) : blobGeometry(2, 0.28, 5),
    trunkGeo = new T.CylinderGeometry(0.07, 0.12, 1, 6).translate(0, 0.5, 0);
  if (kind == "pine") {
    const p = crownGeo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const y = p.getY(i),
        r = 1 + 0.15 * sin(y * 9);
      p.setX(i, p.getX(i) * r);
      p.setZ(i, p.getZ(i) * r);
    }
    crownGeo.computeVertexNormals();
  }
  const blobs = kind == "pine" ? 1 : 3;
  const crowns = new T.InstancedMesh(crownGeo, leafMat, count * blobs),
    trunks = new T.InstancedMesh(trunkGeo, barkMat, count),
    m4 = new T.Matrix4(),
    q = new T.Quaternion(),
    up = V(0, 1, 0),
    tints = leaves.map(ncol);
  let n = 0,
    nb = 0;
  for (let i = 0; i < count; i++) {
    const r = place(i);
    if (!r) continue;
    const [x, z, s0 = 1] = r,
      s = scale * s0 * (0.75 + hash2(i, 1, 91) * 0.5),
      y = height(x, z),
      th = kind == "pine" ? s * 0.55 : s * 0.42;
    q.setFromAxisAngle(up, hash2(i, 2, 91) * PI * 2);
    m4.compose(V(x, y - 0.5, z), q, V(s * 0.9, th + 0.5, s * 0.9));
    trunks.setMatrixAt(n++, m4);
    for (let b = 0; b < blobs; b++) {
      const ang = hash2(i, 10 + b, 91) * PI * 2,
        off = b ? s * 0.32 : 0,
        bs = kind == "pine" ? s * 0.32 : s * (b ? 0.36 : 0.48) * (0.85 + hash2(i, 20 + b, 91) * 0.3),
        by = kind == "pine" ? y + th + s * 0.28 : y + th + bs * 0.5 - (b ? s * 0.1 : 0);
      m4.compose(
        V(x + cos(ang) * off + lean[0] * s, by, z + sin(ang) * off + lean[1] * s),
        q,
        V(bs * (kind == "pine" ? 1 : 1.25), bs, bs * (kind == "pine" ? 1 : 1.15)),
      );
      crowns.setMatrixAt(nb, m4);
      crowns.setColorAt(nb, tints[floor(hash2(i, 30 + b, 91) * tints.length)]);
      nb++;
    }
  }
  trunks.count = n;
  crowns.count = nb;
  for (const o of [trunks, crowns]) {
    o.instanceMatrix.needsUpdate = true;
    o.castShadow = o.receiveShadow = shadows;
    o.frustumCulled = false;
    parent.add(o);
  }
  if (crowns.instanceColor) crowns.instanceColor.needsUpdate = true;
  return { trunks, crowns };
}

// ---------- water ----------
function normalCanvas(size = 512, seedN = 81, strength = 3) {
  const f = fbm(size, { base: 6, octaves: 5, gain: 0.55, seedN, warp: 0.35 });
  return canv(size, size, (d) => {
    const im = d.createImageData(size, size),
      H = (x, y) => f[((y + size) % size) * size + ((x + size) % size)];
    for (let y = 0; y < size; y++)
      for (let x = 0; x < size; x++) {
        const dx = (H(x + 1, y) - H(x - 1, y)) * strength,
          dy = (H(x, y + 1) - H(x, y - 1)) * strength,
          l = hypot(dx, dy, 1),
          k = (y * size + x) * 4;
        im.data[k] = (-dx / l) * 127 + 128;
        im.data[k + 1] = (-dy / l) * 127 + 128;
        im.data[k + 2] = (1 / l) * 127 + 128;
        im.data[k + 3] = 255;
      }
    d.putImageData(im, 0, 0);
  });
}
// A per-vertex "shallow" attribute (0 deep .. 1 shallow) shades the shelf.
function waterMaterial({ deep = "#1f4a5a", shallow = "#4f8f8e", sky = "#c9d8dc", skyTop = "#7fa3bd", sun = [0.4, 0.35, -0.85], sunColor = "#fff1d6", glint = 1.0, rep = 90, chop = 0.55, opacity = 1 } = {}) {
  const nt = ctex(normalCanvas(), 1, false);
  const s = V(...sun).normalize();
  const m = new T.ShaderMaterial({
    fog: true,
    transparent: opacity < 1,
    uniforms: T.UniformsUtils.merge([
      T.UniformsLib.fog,
      {
        tN: { value: null },
        uTime: { value: 0 },
        uRep: { value: 1 / rep },
        uChop: { value: chop },
        uDeep: { value: ncol(deep) },
        uShallow: { value: ncol(shallow) },
        uSky: { value: ncol(sky) },
        uSkyTop: { value: ncol(skyTop) },
        uSun: { value: s },
        uSunCol: { value: ncol(sunColor) },
        uGlint: { value: glint },
        uOpacity: { value: opacity },
      },
    ]),
    vertexShader: `
attribute float shallow;
varying vec3 vW; varying float vSh;
#include <common>
#include <fog_pars_vertex>
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vW = w.xyz; vSh = shallow;
  vec4 mvPosition = viewMatrix * w;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}`,
    fragmentShader: `
uniform sampler2D tN; uniform float uTime, uRep, uChop, uGlint, uOpacity;
uniform vec3 uDeep, uShallow, uSky, uSkyTop, uSun, uSunCol;
varying vec3 vW; varying float vSh;
#include <common>
#include <fog_pars_fragment>
void main() {
  vec2 p = vW.xz * uRep;
  vec3 a = texture2D(tN, p + uTime * vec2(0.011, 0.006)).xyz * 2.0 - 1.0;
  vec3 b = texture2D(tN, p * 2.7 + uTime * vec2(-0.008, 0.013)).xyz * 2.0 - 1.0;
  vec3 c = texture2D(tN, p * 0.21 + uTime * vec2(0.002, -0.003)).xyz * 2.0 - 1.0;
  vec3 v = normalize(cameraPosition - vW);
  float far = clamp(length(cameraPosition - vW) / 3000.0, 0.0, 1.0);
  vec2 slope = (a.xy * 0.6 + b.xy * 0.4 + c.xy * 0.8) * uChop * (1.0 - 0.6 * far);
  vec3 n = normalize(vec3(slope.x, 1.0, slope.y));
  float ndv = max(dot(n, v), 0.0);
  float fr = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
  vec3 r = reflect(-v, n);
  vec3 skyc = mix(uSky, uSkyTop, clamp(r.y * 1.4, 0.0, 1.0));
  vec3 body = mix(uDeep, uShallow, clamp(vSh, 0.0, 1.0));
  body *= 0.85 + 0.3 * clamp(dot(n, uSun), 0.0, 1.0);
  vec3 col = mix(body, skyc, fr * 0.9);
  float sp = pow(max(dot(r, uSun), 0.0), 220.0) * 6.0 + pow(max(dot(r, uSun), 0.0), 24.0) * 0.18;
  col += uSunCol * sp * uGlint;
  gl_FragColor = vec4(col, uOpacity);
  #include <tonemapping_fragment>
  #include <encodings_fragment>
  #include <fog_fragment>
}`,
  });
  m.uniforms.tN.value = nt;
  NAT.timed.push(m.uniforms.uTime);
  return m;
}
// Lace foam: white noise thresholded into soft bubbles, alpha in the canvas.
function foamCanvas(w = 1024, h = 128, seedN = 91) {
  const f = fbm(w, { base: 8, octaves: 5, seedN, warp: 0.5 });
  return canv(w, h, (d) => {
    const im = d.createImageData(w, h);
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const v = f[(y % w) * w + x],
          edge = sin((y / h) * PI),
          a = sat((v - 0.42) * 4) * edge;
        const k = (y * w + x) * 4;
        im.data[k] = im.data[k + 1] = im.data[k + 2] = 250;
        im.data[k + 3] = a * 255;
      }
    d.putImageData(im, 0, 0);
  });
}

// ---------- sky ----------
// stops: [[0 (zenith) .. 1 (horizon) .. 1.2 below], colour]. clouds 0..1 cover.
function skyCanvas({ stops = [[0, "#6f95b8"], [0.7, "#b9cdd8"], [1, "#e9e3d2"], [1.2, "#d7d2c4"]], clouds = 0.45, cloudColor = "#fbf6ec", cloudShade = "#a9b3bd", sunAz = 0.15, sunEl = 0.25, sunGlow = "#fff0cf", seedN = 101, w = 2048, h = 1024 } = {}) {
  const f = fbm(512, { base: 4, octaves: 6, seedN, warp: 0.7 }),
    g2 = fbm(512, { base: 8, octaves: 4, seedN: seedN + 1 });
  return canv(w, h, (d) => {
    const g = d.createLinearGradient(0, 0, 0, h);
    for (const [p, cc] of stops) g.addColorStop(sat(p / 1.2), cc);
    d.fillStyle = g;
    d.fillRect(0, 0, w, h);
    // sun glow
    const sx = sunAz * w,
      sy = (1 - sunEl) * h * (1 / 1.2) * 1.0;
    for (const dx of [-w, 0, w]) {
      const rg = d.createRadialGradient(sx + dx, sy, 0, sx + dx, sy, h * 0.45);
      rg.addColorStop(0, sunGlow);
      rg.addColorStop(1, "rgba(255,240,210,0)");
      d.globalAlpha = 0.55;
      d.fillStyle = rg;
      d.fillRect(0, 0, w, h);
    }
    d.globalAlpha = 1;
    if (clouds > 0) {
      const im = d.getImageData(0, 0, w, h),
        cc = hexRGB(cloudColor),
        cs = hexRGB(cloudShade),
        hor = h / 1.2;
      for (let y = 0; y < hor; y++) {
        const el = 1 - y / hor,
          squash = 1 + el * 5,
          fade = smooth(el / 0.06) * (1 - smooth((el - 0.55) / 0.4));
        for (let x = 0; x < w; x++) {
          const u = floor((x / w) * 512 * 2) % 512,
            v = floor(((y / hor) * 512) / squash + 200) % 512,
            n = f[v * 512 + u],
            dt = g2[v * 512 + ((u * 3) % 512)],
            a = sat((n - (1 - clouds)) * 3.2) * fade;
          if (a <= 0) continue;
          const k = (y * w + x) * 4,
            sh = sat(0.35 + (n - 0.5) * 1.4 + dt * 0.25);
          for (let ch = 0; ch < 3; ch++) im.data[k + ch] = lerp(im.data[k + ch], lerp(cs[ch], cc[ch], sh), a * 0.92);
        }
      }
      d.putImageData(im, 0, 0);
    }
  });
}
function skyDome(opts = {}, radius = 6000) {
  const m = mesh(
    new T.SphereGeometry(radius, 48, 24, 0, PI * 2, 0, PI * 0.6),
    basic({ map: ctex(skyCanvas(opts), 1), side: T.BackSide, fog: false, depthWrite: false, toneMapped: true }),
  );
  m.material.map.wrapS = T.RepeatWrapping;
  m.material.map.repeat.set(1, 1 / 0.6 * 0.6);
  m.renderOrder = -1;
  m.userData.follow = true;
  return m;
}
// Keep the sky centred on the camera (call in draw after cam()).
function skyFollow(m) {
  m.position.set(camera.position.x, 0, camera.position.z);
}

// ---------- light ----------
function daylight({ sun = [-0.5, 0.7, -0.4], sunColor = "#fff2dc", sunI = 2.4, sky = "#cfe0ea", ground = "#7d7258", skyI = 0.9, shadows = false, shadowBox = 900, target = [0, 0, 0], mapSize = 2048 } = {}) {
  const hemi = new T.HemisphereLight(ncol(sky), ncol(ground), skyI);
  scene.add(hemi);
  const d = new T.DirectionalLight(ncol(sunColor), sunI);
  const s = V(...sun).normalize();
  d.position.set(target[0] + s.x * 3000, target[1] + s.y * 3000, target[2] + s.z * 3000);
  d.target.position.set(...target);
  scene.add(d, d.target);
  if (shadows) {
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = T.PCFSoftShadowMap;
    d.castShadow = true;
    d.shadow.mapSize.set(mapSize, mapSize);
    Object.assign(d.shadow.camera, { left: -shadowBox, right: shadowBox, top: shadowBox, bottom: -shadowBox, near: 10, far: 6500 });
    d.shadow.bias = -0.0004;
    d.shadow.normalBias = 0.6;
  }
  return { hemi, sun: d, aim(x, y, z) {
    d.position.set(x + s.x * 3000, y + s.y * 3000, z + s.z * 3000);
    d.target.position.set(x, y, z);
    d.target.updateMatrixWorld();
  } };
}

function windTime(t) {
  for (const u of NAT.timed) u.value = t;
}

// ---------- 2D finish ----------
let _grain = null;
function finish(t, { grain = 0.05, vignette = 0.32, grade = PAL.grade } = {}) {
  if (grade) rect(0, 0, W, H, grade);
  if (vignette > 0) {
    const g = c.createRadialGradient(W / 2, H * 0.52, H * 0.35, W / 2, H * 0.52, hypot(W, H) * 0.62);
    g.addColorStop(0, "rgba(0,0,0,0)");
    g.addColorStop(1, "rgba(0,0,0," + vignette + ")");
    rect(0, 0, W, H, g);
  }
  if (grain > 0) {
    if (!_grain)
      _grain = [0, 1, 2, 3, 4, 5].map((s) =>
        canv(384, 384, (d) => {
          const im = d.createImageData(384, 384);
          for (let k = 0; k < 384 * 384; k++) {
            const v = (hash2(k, s, 909) + hash2(k, s + 9, 919)) * 127.5;
            im.data[k * 4] = im.data[k * 4 + 1] = im.data[k * 4 + 2] = v;
            im.data[k * 4 + 3] = 255;
          }
          d.putImageData(im, 0, 0);
        }),
      );
    const g = _grain[floor(t * 24) % 6];
    c.save();
    c.globalCompositeOperation = "overlay";
    c.globalAlpha = grain;
    const pat = c.createPattern(g, "repeat");
    c.fillStyle = pat;
    c.translate((floor(t * 24) * 97) % 384, (floor(t * 24) * 53) % 384);
    c.fillRect(-384, -384, W + 768, H + 768);
    c.restore();
  }
}
