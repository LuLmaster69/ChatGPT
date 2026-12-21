// Soundings • One maritime print throughout. The camera changes scale.
// This project has two compositions. Layout and elapsed seconds are independent.
const {
  local: at,
  gradient: linear,
  shape: inkPath,
  paragraph: typeLine,
  random: hash,
} = Workshop;
const night = "#071927",
  blue = "#123f52",
  aqua = "#7fbcb5",
  ivory = "#f8e5bd",
  flame = "#f89557",
  dark = "#092931";
let grit;
function prepare() {
  grit = canv(960, 960, (g) => {
    const d = g.createImageData(960, 960);
    for (let j = 0; j < d.data.length; j += 4) {
      d.data[j] = d.data[j + 1] = d.data[j + 2] = rnd() > 0.53 ? 215 : 28;
      d.data[j + 3] = rnd() * 30;
    }
    g.putImageData(d, 0, 0);
  });
}
function ellipse(x, y, rx, ry, co, stroke, w = 2) {
  c.beginPath();
  c.ellipse(x, y, rx, ry, 0, 0, PI * 2);
  if (co) {
    c.fillStyle = co;
    c.fill();
  }
  if (stroke) {
    c.lineWidth = w;
    c.strokeStyle = stroke;
    c.stroke();
  }
}
function moon(x, y, r) {
  const halo = c.createRadialGradient(x, y, 0, x, y, r * 3);
  halo.addColorStop(0, "#ffce7561");
  halo.addColorStop(1, "#f8e1a000");
  rect(x - 3 * r, y - 3 * r, 6 * r, 6 * r, halo);
  circle(x, y, r, "#ffdf9d");
  for (let i = 0; i < 41; i++) {
    let v = hash(i, 3) * 1.96 - 0.98,
      d = sqrt(1 - v * v) * r;
    line(
      x - d,
      y + r * v,
      x + d,
      y + r * v,
      "#f1984b30",
      r * hash(i, 10) * 0.056,
    );
  }
}
function craft(x, y, z, t, colored = true) {
  at(x, y, z, 0.026 * sin(t * 0.87), () => {
    const body = colored ? "#0a2028" : "#0b2c3a";
    for (let [m, h, wide] of [
      [-151, 235, 87],
      [-15, 366, 127],
      [139, 285, 92],
    ]) {
      line(m, -h, m, 2, body, 8);
      for (let a of [-1, 1]) {
        line(m, -h + 14, m + wide * a * 1.13, 0, body, 2);
        for (let j = 1; j < 6; j++)
          line(m, -h * 0.71, m + a * (j * 9), -14, body, 1.2);
      }
      inkPath(
        [
          [m, -h],
          [m - 51, -h - 6],
          [m - 74, -h + 8],
          [m, -h + 13],
        ],
        flame,
      );
      for (let j = 0; j < 2; j++) {
        let b = wide * (0.67 + j * 0.28),
          start = -h * 0.88 + j * h * 0.32,
          dy = h * (j ? 0.325 : 0.25);
        at(m, start, 1, -0.084, () => {
          line(-b - 10, 0, b + 10, 0, body, 7);
          inkPath(
            "M" +
              -b +
              " 3 h" +
              b * 2 +
              " q -15 " +
              dy * 0.42 +
              " 2 " +
              dy +
              " Q0 " +
              (dy - 25) +
              " " +
              -b +
              " " +
              dy +
              " q 37 " +
              -dy * 0.35 +
              " 0 " +
              -dy,
            colored
              ? linear(-b, 0, b, dy, ["#ffeeb5", "#e3b06d", "#b66645"])
              : "#efbc80",
            body,
            3,
          );
          for (let k = -4; k < 5; k++) {
            let q = (k * b) / 5;
            line(q, 6, q + 4, dy - 14, "#5d371d5e", 1.5);
          }
        });
      }
    }
    line(182, 4, 347, -100, body, 7);
    line(139, -251, 347, -100, body, 2);
    inkPath(
      "M-260 -46 L-140 -35 L-118 -14 L171 -14 L235 -43 L291 -46 Q225 38 153 51 L-171 51 Q-228 38 -260 -46",
      body,
    );
    inkPath("M-252 -29 Q-40 19 272 -32 L258 -22 Q-40 33 -247 -19Z", flame);
    for (let i = -10; i < 11; i++)
      rect(i * 20, 10 - abs(i) * 1.41, 8, 5, ivory);
    for (let r of [-226, -204, -180]) rect(r, -36, 12, 10, ivory);
  });
}
function wave(y, amp, t, k, fill) {
  let pts = [];
  for (let i = -1; i <= 202; i++) {
    let x = (W * i) / 200;
    pts.push([
      x,
      y +
        amp *
          (sin(k + x * 0.012 - t) +
            0.25 * sin(k * 4 + x * 0.047 + t) +
            0.3 * sin(k * 1.2 + x * 0.025 - t * 0.42)),
    ]);
  }
  inkPath([...pts, [W + 30, H + 20], [-40, H + 20]], fill);
  inkPath(pts, null, "#82dbc697", 2);
}
function skyScene(p, t) {
  const y = H * (vertical ? 0.567 : 0.66),
    m = W * (vertical ? 0.628 : 0.71);
  rect(
    0,
    0,
    W,
    H,
    linear(0, 0, 0, y, [night, "#124659", "#428681", "#c28860"]),
  );
  for (let i = 0; i < 162; i++)
    circle(hash(i) * W, hash(i, 2) * y, hash(i, 3) * 2.2 + 1, "#ddd7ab93");
  moon(m, y - 256, vertical ? 191 : 224);
  for (let k = 0; k < 3; k++) {
    let pts = [[-4, y + 260]];
    for (let x = -1; x < 128; x++) {
      let n = x / 127;
      pts.push([
        W * n,
        y -
          35 -
          45 * (2 - k) -
          160 * pow(abs(2 * n - 1), 4) +
          19 * sin(n * 32 + k * 6) +
          17 * hash(x, k),
      ]);
    }
    inkPath([...pts, [W, y + 250]], ["#275660", "#1b444f", "#153240"][k]);
  }
  for (let k = 0; k < 3; k++)
    wave(
      y + 6 * k,
      9 + k * 4,
      t * 0.8,
      k,
      ["#0f414f", "#1a5461", "#19606c"][k],
    );
  for (let i = 0; i < 130; i++) {
    let v = hash(i, 9),
      a = (0.5 - hash(i, 7)) * (90 + v * 470);
    line(
      m + a,
      y + v * 195,
      m + a + hash(i, 8) * 100,
      y + v * 195,
      "#f1cb86aa",
      2 + hash(i) * 5,
    );
  }
  craft(
    W * (vertical ? 0.46 : 0.644) + p * 62,
    y + 44 + 6 * sin(t * 1.5),
    vertical ? 1.21 : 1.41,
    t,
  );
  for (let k = 0; k < 5; k++)
    wave(
      y + 60 + k * 53,
      12 + k * 3,
      t * 0.54 + 0.2 * k,
      k + 1,
      ["#134253", "#103d4a", "#0a303e", "#0c2738", night][k],
    );
  for (let i = 0; i < 164; i++) {
    let v = hash(i, 21),
      x = hash(i, 23) * W + 32 * sin(t * 0.55 + v * 7),
      Y = y + 85 + v * 370;
    line(
      x,
      Y,
      x + hash(i, 24) * 120,
      Y + 4 * sin(i),
      "#79b0ac43",
      1 + hash(i, 10) * 3,
    );
  }
  for (let j = 0; j < 4; j++) {
    let x = W * 0.56 + 56 * j + 8 * t,
      h = y - 405 - 23 * sin(j * 6.12 + t * 0.12) - 22 * j;
    at(x, h, 0.87 + j * 0.14, 0, () =>
      inkPath("M-25 -6Q-7 -8 0 0Q14 -16 25 -11", null, night, 4),
    );
  }
}
function bottom(t, start) {
  rect(
    0,
    0,
    W,
    H,
    linear(0, 0, 0, H, ["#328583", "#165569", "#123845", night]),
  );
  for (let i = -1; i < 10; i++) {
    let x = ((i + 0.36 + sin(i + t * 0.12) * 0.16) * W) / 9;
    inkPath(
      [
        [x, 0],
        [x + 31, 0],
        [x - 280, H],
        [x - 500, H],
      ],
      linear(0, 0, 0, H, ["#b4eed817", "#93d4b000"]),
    );
  }
  for (let i = 0; i < 210; i++)
    circle(
      hash(i, 11) * W + 9 * sin(i + t * 0.4),
      hash(i, 13) * H + 14 * sin(i + t * 0.29),
      hash(i, 4) * 3 + 0.25,
      "#b4f9db61",
    );
  rect(
    0,
    start,
    W,
    H - start,
    linear(0, start, 0, H, ["#cf9959", "#885638", "#362e29"]),
  );
  for (let i = 0; i < 1100; i++) {
    let d = hash(i, 12) ** 2 * (H - start);
    let x = hash(i, 22) * W,
      r = 1.2 + hash(i, 7) ** 3 * 10;
    ellipse(
      x,
      start + d,
      r,
      r * 0.57,
      ["#ffe2a3ad", "#885132ba", "#30261488"][i % 3],
    );
  }
}
function weightAt(x, y, scale, section = false) {
  at(x, y, scale, 0, () => {
    circle(0, -248, 23, null, ivory, 9);
    inkPath(
      "M-35 -221L35 -221L62 0L44 0Q0 -62 -44 0L-62 0Z",
      linear(-53, 0, 61, 0, ["#102b33", "#8aab9e", "#284555", "#142a33"]),
      ivory,
      3,
    );
    for (let j = -3; j <= 3; j++)
      line(j * 9, -214, j * 12, -37, "#ffeed755", 1.8);
    if (section) {
      inkPath("M-44 0Q0 -62 44 0Z", flame, ivory, 2);
    }
  });
}
function depth(p, t, u) {
  let h = H * (vertical ? 0.457 : 0.325),
    z = H * 0.832,
    x = W * (vertical ? 0.74 : 0.68),
    step = vertical ? 115 : 83;
  bottom(t, z);
  rect(0, 0, W, h, linear(0, 0, 0, h, [night, "#386a78", "#ffcc86"]));
  craft(x - 143, h - 18, 0.71, t, false);
  waveLine(h, t);
  let end = lerp(h + 106, z, S(u, 0.42, 4.9)),
    a = end - 100;
  line(x, h - 6, x, end - 88, ivory, 4);
  for (let y = a - 28; y >= h; y -= step) line(x - 14, y, x + 14, y, flame, 10);
  weightAt(x, end, 0.39);
  for (let j = 0; j < 4; j++) {
    const xx = x + 140 + j * 53,
      yy = h + 135 + 19 * sin(j + t * 0.62);
    at(xx, yy, 0.85 - j * 0.086, 0.1 * sin(t), () =>
      inkPath("M-40 0 Q-12 -23 21 0 L39 -13 L39 15 L20 3 Q-18 23 -40 0", night),
    );
  }
}
function waveLine(h, t) {
  const pts = Array.from({ length: 166 }, (_, j) => [
    (j * W) / 165,
    h + 6 * sin(j / 5 + t),
  ]);
  inkPath(pts, null, ivory, 4);
}
function contact(p, t, u) {
  const x = W * (vertical ? 0.53 : 0.66),
    y = H * (vertical ? 0.763 : 0.728),
    zoom = vertical ? 2.39 : 2.53;
  bottom(t, y);
  let hit = S(u, 0.3, 2.98),
    rise = S(u, 4.5, 7.69);
  let end = y - 176 * (1 - hit) - 121 * rise + 12 * hit * (1 - rise);
  line(x, 0, x, end - zoom * 265, ivory, 4);
  weightAt(x, end, zoom, true);
  for (let j = 0; j < 49; j++) {
    let dx = (hash(j, 3) - 0.5) * 213,
      r = hash(j, 8) * 7 + 4;
    ellipse(
      x + dx,
      lerp(y + r, end - 11 - hash(j, 4) * 16, hit),
      r,
      r * 0.69,
      [ivory, "#805434", "#c48743"][j % 3],
    );
  }
  let elapsed = max(u - 2.78, 0);
  opacity(S(elapsed, 0, 0.34) * (1 - S(elapsed, 1.12, 3.7)), () => {
    for (let j = 0; j < 92; j++) {
      let dir = j % 2 === 1 ? 1 : -1,
        x1 = x + dir * (125 + hash(j, 4) * 117 * sqrt(elapsed)),
        h1 = (88 + 105 * hash(j, 2)) * elapsed * exp(-elapsed * 0.82);
      circle(x1, y - h1 * hash(j, 7), 1 + hash(j, 12) * 5, ivory);
    }
  });
}
function specimen(p, t, u, show) {
  // Match the sky, markings and grain from the establishing shot.
  let x = W * (vertical ? 0.5 : 0.704),
    y = H * (vertical ? 0.665 : 0.52);
  rect(
    0,
    0,
    W,
    H,
    linear(0, 0, 0, H, [night, "#123f52", "#23636a", "#164454"]),
  );
  for (let i = 0; i < 132; i++) {
    const X = hash(i, 4) * W,
      Y = hash(i, 12) * H;
    circle(X, Y, hash(i, 14) * 2.6 + 0.5, "#98d1be60");
  }
  for (let j = 0; j < 5; j++)
    wave(
      H * 0.9 + 39 * j,
      12 + 2 * j,
      t * 0.51 + j * 0.24,
      j,
      ["#29616a", "#153f51", "#102e43", "#0d2c3d", night][j],
    );
  if (!show) {
    const z = vertical ? 3.27 : 2.87,
      rot = 0.095 + 0.078 * sin(t * 0.84);
    at(x, y, 1, rot, () => {
      let end = z * 130;
      line(0, -H, 0, end - z * 265, ivory, 5);
      weightAt(0, end, z, true);
      for (let j = 0; j < 13; j++)
        line(-12, -z * 136 - 26 * j, 12, -z * 136 - 26 * j - 10, ivory, 3);
      const k = S(u, 1.2, 4);
      opacity(k, () =>
        ellipse(0, end - 0.036 * z * 100, 56 * z, 27 * z, null, flame, 3),
      );
    });
  } else {
    // End-on view of the same orange recess, with engraved facets on the rim.
    let r = vertical ? 337 : 349;
    at(x, y, 1 + 0.058 * S(p, 0, 0.58), 0, () => {
      circle(0, 0, r, blue);
      circle(0, 0, r, ivory, 6);
      for (let j = 0; j < 84; j++) {
        let a = (2 * PI * j) / 84;
        at(0, 0, 1, a, () => {
          line(
            0,
            -r + 7,
            0,
            -r * 0.765,
            j % 3 ? "#b7ddce85" : "#f8e5bde0",
            j % 3 ? 2 : 4,
          );
          if (j % 7 === 0) circle(0, -r * 0.868, 7, blue, 2);
        });
      }
      circle(0, 0, r * 0.755, flame);
      circle(0, 0, r * 0.755, ivory, 5);
      circle(0, 0, r * 0.704, "#e09149", 2);
      for (let i = 0; i < 116; i++) {
        const a = hash(i, 16) * 2 * PI,
          b = sqrt(hash(i, 61)) * r * 0.642;
        let v = hash(i, 91) ** 2 * 19 + 4,
          co = [ivory, "#643925", "#1e3437", "#ffce84", "#9e512b"][i % 5];
        at(b * cos(a), b * sin(a), v, hash(i, 23) * 6, () => {
          inkPath(
            [
              [-0.91, 0.25],
              [-0.63, -0.73],
              [0.49, -1],
              [0.95, -0.03],
              [0.49, 0.8],
              [-0.3, 1],
            ],
            co,
            night,
            0.064,
          );
          inkPath(
            [
              [-0.63, -0.73],
              [0.49, -1],
              [0.95, -0.03],
              [-0.18, 0.08],
            ],
            "#fff4cc8a",
          );
        });
      }
    });
  }
}
function draw(s, p, t, u) {
  if (s.kind === "offshore") skyScene(p, t);
  if (s.kind === "line") depth(p, t, u);
  if (s.kind === "specimen") specimen(p, t, u, false);
  if (s.kind === "sample") contact(p, t, u);
  if (s.kind === "return") specimen(p, t, u, true);
  rect(
    0,
    0,
    W,
    H,
    vertical
      ? linear(0, 0, 0, H, [
          "#041726f5",
          [0.295, "#061625c8"],
          [0.412, "#06162500"],
          [0.8, "#06162500"],
          "#06162591",
        ])
      : linear(0, 0, W, 0, [
          "#041827f5",
          [0.46, "#081d2e35"],
          [0.71, "#081d2e00"],
        ]),
  );
  c.save();
  c.globalAlpha = 0.59;
  c.fillStyle = c.createPattern(grit, "repeat");
  c.fillRect(0, 0, W, H);
  c.restore();
  const x = vertical ? W / 2 : 137,
    y = vertical ? H * 0.21 : H * 0.465;
  const align = vertical ? "center" : "left",
    mark = vertical ? x - 48 : x;
  const span =
    (FILM.shots[FILM.shots.indexOf(s) + 1]?.at ?? FILM.duration) - s.at;
  const a = Workshop.reveal(u, 0.04, 0.72, span - 0.66, span - 0.03);
  opacity(a, () => {
    const lh = vertical ? 204 : 184;
    line(mark, y - lh, mark + 97, y - lh, flame, 7);
    label(
      s.label,
      x,
      y - lh + 60,
      vertical ? 37 : 33,
      "Display",
      flame,
      align,
      2,
    );
    typeLine(s.title, {
      x,
      y: y + 41,
      maxWidth: vertical ? 905 : 789,
      size: vertical ? 86 : 81,
      leading: 1.18,
      color: ivory,
      align,
    });
  });
  rect(
    0,
    0,
    W,
    H,
    "rgba(5,19,30," +
      max(1 - S(t, 0, 0.5), S(t, FILM.duration - 0.9, FILM.duration)) +
      ")",
  );
}
