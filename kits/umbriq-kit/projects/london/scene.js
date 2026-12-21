// Metropolitan Railway. London, 1863. All movement is evaluated against the final mix.
const gold = "#edbc70",
  milk = "#fff1cd",
  coal = "#132428",
  ink = "#382a20",
  ox = "#a13320",
  teal = "#155957";
let page,
  station,
  wood,
  skin,
  smoke,
  wall,
  tunnel,
  windowFrame,
  journal,
  stationCard = {},
  deck,
  trainScene,
  wheels = [],
  coaches,
  engine,
  desk,
  pass,
  pointer;
function grad(x, y, X, Y, ...st) {
  let g = c.createLinearGradient(x, y, X, Y);
  st.forEach((s, i) => g.addColorStop(i / (st.length - 1), s));
  return g;
}
function pool(x, y, r, ...st) {
  let g = c.createRadialGradient(x, y, 0, x, y, r);
  st.forEach((s, i) => g.addColorStop(i / (st.length - 1), s));
  return g;
}
function path(a, fill, stroke, w = 1) {
  let p = new Path2D(a);
  if (fill) {
    c.fillStyle = fill;
    c.fill(p);
  }
  if (stroke) {
    c.lineWidth = w;
    c.strokeStyle = stroke;
    c.stroke(p);
  }
}
function local(x, y, r, scale, fn) {
  c.save();
  c.translate(x, y);
  c.rotate(r);
  c.scale(scale, scale);
  fn();
  c.restore();
}
function tile(w, h, f) {
  c.save();
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.clearRect(0, 0, W, H);
  f();
  let a = canv(w, h, (g) => g.drawImage(C, 0, 0));
  c.restore();
  return a;
}
function rich(x, y, w, h, r, fill, stroke, weight = 1) {
  c.beginPath();
  c.roundRect(x, y, w, h, r);
  if (fill) {
    c.fillStyle = fill;
    c.fill();
  }
  if (stroke) {
    c.lineWidth = weight;
    c.strokeStyle = stroke;
    c.stroke();
  }
}
function center(s, x, y, z, co = milk, font = "Book", sp = 0) {
  label(s, x, y, z, font, co, "center", sp);
}
function aim(im, x, y, w, fx = 0.5, fy = 0.5) {
  const h = (w * im.height) / im.width;
  c.drawImage(im, x - w * fx, y - h * fy, w, h);
}
function grain(w, h, q, cream = false) {
  return canv(w, h, (g) => {
    let im = g.createImageData(w, h),
      v = im.data;
    for (let i = 0; i < v.length; i += 4) {
      let n = (rnd() - 0.5) * q;
      v[i] = (cream ? 223 : 127) + n;
      v[i + 1] = (cream ? 201 : 127) + n;
      v[i + 2] = (cream ? 160 : 127) + n;
      v[i + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  });
}
function distress(a = 0.26) {
  c.save();
  c.globalCompositeOperation = "overlay";
  c.globalAlpha = a;
  c.drawImage(skin, 0, 0, W, H);
  c.restore();
}
function mist() {
  let n = 384,
    v = new Float32Array(n * n);
  for (let s = 3; s < 180; s *= 2) {
    let p = Array.from({ length: (s + 1) ** 2 }, rnd),
      h = (x, y) => p[y * (s + 1) + x];
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        let X = (x * s) / n,
          Y = (y * s) / n,
          i = floor(X),
          j = floor(Y),
          a = smooth(X - i),
          b = smooth(Y - j);
        v[y * n + x] +=
          (lerp(
            lerp(h(i, j), h(i + 1, j), a),
            lerp(h(i, j + 1), h(i + 1, j + 1), a),
            b,
          ) -
            0.5) *
          pow(s / 3, -0.54);
      }
  }
  return canv(n, n, (g) => {
    let im = g.createImageData(n, n);
    for (let i = 0; i < n * n; i++) {
      let a = (i % n) / n - 0.5,
        b = floor(i / n) / n - 0.5,
        l = v[i],
        k = (1 - S(hypot(a, b), 0.05, 0.49)) * sat(0.52 + l * 1.35);
      im.data.set(
        [210 + l * 55, 209 + l * 53, 195 + l * 45, round(246 * k)],
        4 * i,
      );
    }
    g.putImageData(im, 0, 0);
  });
}
function puff(x, y, r, a, angle = 0) {
  opacity(a, () =>
    local(x, y, angle, r / 384, () => c.drawImage(smoke, -192, -192)),
  );
}
function vignette(a = 0.77) {
  rect(
    0,
    0,
    W,
    H,
    pool(950, 485, 1240, "#160d0500", "#0e0c0a03", "rgba(4,8,12," + a + ")"),
  );
}
function rule(x, y, w, cl = gold) {
  line(x - w / 2, y, x - 24, y, cl, 2);
  line(x + w / 2, y, x + 24, y, cl, 2);
  local(x, y, PI / 4, 1, () => rect(-8, -8, 16, 16, cl));
}
function flecks(t, n = 36) {
  for (let i = 0; i < n; i++) {
    let x = (i * 131.38 + 22 * t + 32 * sin(i + t * 0.36)) % W,
      y = (i * 121 + H * 9 - t * (7 + (i % 7))) % H;
    circle(x, y, 1.3 + (i % 3), "#ffdfa92b");
  }
}
function preparedMaterial() {
  skin = grain(W, H, 80);
  smoke = mist();
  page = grain(W, H, 32, true);
  wood = tile(1440, 900, () => {
    rect(
      0,
      0,
      1440,
      900,
      grad(0, 0, 0, 900, "#61341d", "#985433", "#67301c", "#9b5832", "#552819"),
    );
    for (let i = 0; i < 2450; i++) {
      let y = rnd() * 960 - 30,
        h = rnd() * 18,
        a = rnd() * 1700 - 160,
        b = rnd() * 3;
      c.beginPath();
      c.moveTo(-10, y);
      c.bezierCurveTo(a - 240, y - h, a + 60, y + h, 1460, y + b);
      c.lineWidth = 0.4 + rnd() ** 5 * 5;
      c.strokeStyle = rnd() < 0.5 ? "#1d090614" : "#ffcc7c0b";
      c.stroke();
    }
    for (let i = 0; i < 7; i++) {
      let y = i * 151;
      line(0, y, 1440, y, "#230e09", 3);
      line(0, y + 3, 1440, y + 3, "#d5955e", 1);
    }
    distress(0.33);
  });
  station = canv(3360, 1980, (g) => {
    g.imageSmoothingQuality = "high";
    g.drawImage(imgs.station, 222, 115, 3439, 2026, 0, 0, 3360, 1980);
  });
}
function opening(p, t, u, end = false) {
  let w = end ? 2360 - 160 * p : 2180 + 140 * p;
  aim(station, 960, 530, w, 0.507, 0.545);
  rect(0, 0, W, H, grad(0, 0, 0, H, "#08121556", "#fab16b11", "#24140851"));
  for (let i = 0; i < 5; i++)
    puff(440 + i * 220 + u * 19, 626 - 25 * i - u * 9, 680, 0.22, i - 0.03 * t);
  if (end) {
    rect(0, 0, W, H, "#041719ab");
    shade(0.15, 0.52);
    opacity(S(u, 0.05, 0.8), () => {
      rule(960, 365, 534);
      center("Ordinary Time Machine", 960, 493, 109, milk);
      center("Подпишитесь, чтобы увидеть новые истории", 960, 623, 51, gold);
      rule(960, 745, 534);
    });
  } else {
    rect(
      0,
      0,
      W,
      H,
      grad(0, 0, W * 0.86, 0, "#071d21ed", "#08161a98", "#1f120500"),
    );
    opacity(S(u, 0.26, 1.28), () => {
      center("Лондон", 521, 465, 170, milk);
      rule(521, 588, 603);
      center("10 ЯНВАРЯ 1863 ГОДА", 521, 668, 48, gold, "Display", 3);
    });
  }
  vignette(0.63);
  flecks(t);
}
function collar(x, y, size, tone = 0, bag = false) {
  local(x, y, 0, size, () => {
    const f = "#111a1c",
      j = grad(
        -274,
        0,
        242,
        0,
        "#907154",
        "#303533",
        "#131e20",
        "#1c2527",
        "#112027",
        "#0b1417",
        "#253638",
        "#b68a52",
      );
    path("M-79 210L-84 330L88 333L80 213Z", "#57392a");
    path("M-90 309L-86 261Q-3 288 88 261L102 316", "#c6ae83");
    path(
      "M-242 950L-296 941L-269 525Q-264 394 -201 376L-121 339L-108 283Q-13 306 110 283L120 337L208 378Q252 398 265 483L303 940L213 956Z",
      j,
      "#453b30",
      3,
    );
    path(
      "M-111 299Q0 326 112 296L119 339Q-4 361 -121 339Z",
      "#111c20",
      "#756045",
      3,
    );
    path(
      "M-201 382L-85 425L-9 463L-2 718M211 381L114 428M-255 447Q-198 482 -207 702M238 439Q186 550 207 765",
      null,
      "#77634766",
      3,
    );
    path(
      "M-104 126Q-119 221 -81 254L-75 269Q8 285 77 265Q117 212 102 135Z",
      grad(
        -114,
        0,
        110,
        0,
        "#af7351",
        "#3d271d",
        "#181617",
        "#302217",
        "#9d643f",
      ),
    );
    for (let j = 0; j < 9; j++)
      circle(-74 + j * 18, 248 - 5 * cos(j * 3), 16, "#221b16");
    path(
      "M-125 7Q-2 -12 127 7L106 166Q1 184 -107 167Z",
      grad(
        -124,
        0,
        126,
        0,
        "#bd945d",
        "#45413a",
        "#172224",
        "#091315",
        "#0c161a",
        "#262e2d",
        "#986c3e",
      ),
      "#56432d",
      2,
    );
    path(
      "M-110 130Q11 148 110 130L108 166Q1 182 -107 168Z",
      "#0b1113",
      "#65523b",
      2,
    );
    path(
      "M-178 159Q0 182 180 157L171 169Q12 207 -166 171Z",
      "#0a1417",
      "#956e41",
      3,
    );
    if (bag) {
      path(
        "M-172 366Q-206 652 -159 933L-99 932Q-156 568 -127 346Z",
        grad(-217, 0, -108, 0, "#26150e", "#a35d32", "#4d2411"),
        "#d19a54",
        2,
      );
      rich(-198, 507, 61, 74, 8, null, "#bd884a", 8);
      line(-190, 536, -140, 536, "#d59940", 7);
    }
    if (tone) rect(-304, 0, 608, 945, "#191a1600");
  });
}
function bonnet(x, y, s, i) {
  local(x, y, 0, s, () => {
    let f = i % 2 ? "#51271e" : "#162a2c",
      silk = i % 2 ? "#a25c44" : "#344948";
    path(
      "M-225 678Q-294 349 -119 259L106 245Q297 392 222 678Z",
      grad(-234, 0, 244, 0, silk, f, "#121417", f, silk),
      "#201917",
      6,
    );
    path(
      "M-216 343Q-159 217 -25 231Q177 216 232 367Q105 363 4 579Q-88 392 -216 343Z",
      grad(-217, 0, 170, 0, "#976540", f, silk, f),
      "#8e6b43",
      6,
    );
    path(
      "M-213 330L-31 515L195 322M-161 352L-17 480L133 354",
      null,
      "#ba894d",
      3,
    );
    c.beginPath();
    c.ellipse(0, 139, 129, 158, 0.14, 0, PI * 2);
    c.fillStyle = pool(-49, 79, 214, "#aa895a", silk, f, "#211411");
    c.fill();
    c.strokeStyle = "#51301d";
    c.stroke();
    path(
      "M-141 128Q-134 -88 9 -55Q145 -26 144 142Q-26 -62 -141 128Z",
      f,
      "#a37247",
      7,
    );
    path(
      "M-79 247Q-19 196 0 259Q74 196 80 257L33 292L75 384L-5 325L-57 381L-32 283Z",
      f,
      "#9e653d",
      5,
    );
  });
}
function crowd(t, wide = false) {
  for (let i = -2; i < 11; i++) {
    let y = wide ? 693 : 813,
      s = 0.65 + ((i * 79) % 5) * 0.058;
    let X = i * 241 + 43 * sin(i * 76) + 13 * sin(t * 0.32 + i) + 82,
      Y = y + 87 * sin(57 * i) + 5 * sin(i + t);
    if ((i + 6) % 3 === 1 || i === 6) bonnet(X, Y + 29, s * 0.88, i);
    else
      local(X, Y, 0, 1, () => {
        c.scale(0.83 + 0.18 * sin(i * 3.7), 1);
        collar(0, 0, s * (1 + 0.12 * sin(i * 17)), i, i === 2);
      });
  }
}
function stationName(x, y, w, name, ss = 58) {
  local(x, y, 0, 1, () => {
    rich(-w / 2, -68, w, 136, 5, "#0c2425", "#c69756", 7);
    rich(-w / 2 + 11, -57, w - 22, 114, 2, null, "#e3bc78", 2);
    center(name, 0, 0, ss, milk, "Book", 3);
    for (let u of [-1, 1])
      for (let v of [-1, 1]) circle(u * (w / 2 - 21), v * 45, 4, gold);
  });
}
function atPlatform(p, t, u) {
  aim(station, 960, 530, 2530 + 90 * p, 0.45, 0.49);
  rect(0, 0, W, H, "#2e221a29");
  rect(
    1198,
    0,
    480,
    967,
    grad(1198, 0, 1678, 0, "#14191000", "#24160c49", "#46281833", "#00000000"),
  );
  for (let i = 0; i < 4; i++) puff(216 + i * 438 + u * 36, 630, 1000, 0.34, i);
  line(1337, 0, 1337, 286, ink, 10);
  line(1784, 0, 1784, 286, ink, 10);
  stationName(1560, 294, 548, "KING’S CROSS", 56);
  crowd(t, true);
  collar(764 + 20 * p, 189 - p * 37, 1.21 + 0.06 * p, 0, true);
  shade(0.23, 0.94);
  vignette();
  opacity(S(u, 0, 0.58) * (1 - S(u, 5.1, 5.5)), () =>
    center("Клерк — вымышленный герой", 960, 945, 46, milk),
  );
  flecks(t);
}
function printShot(k, p, t, u) {
  if (k === "trial") {
    let a = S(u, 1, 7.1);
    c.drawImage(page, 0, 0);
    const im = imgs.trial,
      w = 2280 + 980 * a;
    aim(im, 967 + 402 * a, 513 + 50 * a, w, 0.521, 0.487);
    rect(0, 0, W, H, grad(0, 0, W, H, "#b466181f", "#ffb65213", "#2a1d101e"));
    shade(0.15, 0.68);
    vignette(0.65);
    opacity(S(u, 9.15, 9.65), () => {
      center("Пробная поездка", 960, 903, 69, milk);
      center("По гравюре 1862 года", 960, 984, 40, gold);
    });
  } else {
    aim(imgs.train, 960, 580, 2410 + 260 * p, 0.482 - 0.034 * p, 0.561);
    puff(599 + u * 22, 482 - u * 15, 703, 0.31, u * 0.1);
    puff(873 + u * 22, 590 - u * 5, 1003, 0.21, u * 0.06);
    shade(0.05, 0.84);
    vignette(0.8);
    flecks(t);
    opacity(S(u, 0, 0.75), () => {
      center("Первая подземная железная дорога", 960, 889, 69, milk);
      center("Metropolitan Railway", 960, 979, 39, gold, "Book", 2);
    });
  }
}

function route(k, t, u) {
  const A = k === "route",
    B = k === "refusal",
    D = k === "back";
  c.drawImage(page, 0, 0);
  rect(
    0,
    0,
    W,
    H,
    grad(0, 0, W, H, "#6b481b42", "#fff7e754", "#ffdc9111", "#5d341048"),
  );
  for (let i = 0; i < 125; i++) {
    let y = 238 + i * 5.27;
    c.beginPath();
    c.moveTo(-10, y);
    c.bezierCurveTo(
      650,
      y + sin(i * 0.09) * 83,
      1410,
      y + cos(i * 0.1) * 65,
      1930,
      y,
    );
    c.strokeStyle = "#72491524";
    c.lineWidth = 1;
    c.stroke();
  }
  for (let d of [40, 50])
    rich(d, d, W - 2 * d, H - 2 * d, 6, null, ink, d === 40 ? 3 : 1.5);
  for (let a of [76, 1844])
    for (let b of [76, 1004]) {
      circle(a, b, 16, ink, 3);
      circle(a, b, 6, ink);
    }
  center("METROPOLITAN  RAILWAY", 960, 132, 38, ink, "Book", 8);
  rule(960, 194, 790, ink);
  let title = A
    ? "Всего одна остановка"
    : B
      ? "Продажа билетов остановлена"
      : "Обратный путь";
  opacity(B ? 1 - S(u, 5.7, 6.55) : 1, () =>
    center(title, 960, 284, B ? 65 : 75, B ? ox : ink),
  );
  if (B)
    opacity(S(u, 6.63, 7.42), () =>
      center("Билет до Паддингтона", 960, 284, 73, teal),
    );
  const x = [233, 417, 597, 785, 962, 1215, 1656],
    y = 567;
  let cross = 1215,
    to = 1656;
  line(233, y, 1656, y, "#57452f", 18);
  line(233, y, 1656, y, "#dfcc9e", 10);
  for (let j = 246; j < 1653; j += 14) line(j, y - 9, j, y + 9, ink, 3);
  let delta = A ? S(u, 3.65, 6.85) : B ? S(u, 5.29, 7.77) : S(u, 0.64, 8.71);
  let from = D ? 233 : cross,
    end = A ? to : B ? 233 : cross;
  if (B) {
    line(cross, y, to, y, ox, 15);
    circle(1437, y, 42, ox);
    line(1418, y - 19, 1456, y + 19, milk, 10);
    line(1418, y + 19, 1456, y - 19, milk, 10);
  }
  let now = lerp(from, end, delta);
  line(from, y, now, y, teal, 18);
  x.forEach((X, i) => {
    let big = [0, 5, 6].includes(i);
    circle(X, y, big ? 30 : 17, ink);
    circle(X, y, big ? 23 : 11, milk);
    if (big) circle(X, y, 14, B && i === 6 ? ox : teal);
  });
  center("Паддингтон", 255, 675, 52, ink);
  center("Кингс-Кросс", cross, 675, 52, ink);
  center("Фаррингдон-", 1656, 675, 49, ink);
  center("стрит", 1656, 735, 49, ink);
  local(now, 510, 0, 1, () => {
    path("M-23 -40L23 -40L0 -1Z", teal);
    circle(0, -56, 46, teal);
    circle(0, -56, 36, milk, 3);
    circle(0, -65, 10, milk);
    path("M-20 -39Q-17 -57 0 -55Q17 -57 20 -39Z", milk);
  });
  rule(960, 811, 732, ink);
  if (A) center("Кингс-Кросс  →  Фаррингдон-стрит", 960, 911, 51, teal);
  if (B) {
    opacity(S(u, 0.2, 1.1) * (1 - S(u, 6.62, 7.48)), () =>
      center("Полтора часа", 960, 909, 77, ox),
    );
    opacity(S(u, 6.7, 7.47), () =>
      center("Пять остановок в другую сторону", 960, 908, 55, teal),
    );
  }
  if (D) center("Паддингтон  →  Кингс-Кросс", 960, 911, 52, teal);
  vignette(0.34);
}
function ticketModel() {
  let tk = tile(1450, 758, () => {
    c.drawImage(page, 0, 0);
    for (let i = 0; i < 122; i++) {
      let x = i * 12;
      c.strokeStyle = "#b4561c24";
      c.beginPath();
      c.ellipse(x, 375, 78, 467, 0.25, 0, 2 * PI);
      c.stroke();
    }
    for (let d of [25, 37, 53])
      rich(d, d, 1450 - 2 * d, 758 - 2 * d, 12, null, ink, d === 37 ? 7 : 2);
    center("METROPOLITAN  RAILWAY", 725, 135, 65, teal, "Book", 6);
    line(65, 198, 1385, 198, ink, 4);
    line(65, 208, 1385, 208, ink, 2);
    center("Кингс-Кросс", 725, 286, 83, ink);
    rule(725, 367, 517, ox);
    center("ПАДДИНГТОН", 725, 469, 128, ink, "Display", 4);
    line(65, 561, 1385, 561, ink, 3);
    line(65, 571, 1385, 571, ink, 2);
    center("№ 02671", 340, 639, 63, ox, "Mono");
    center("10   JAN   1863", 1009, 639, 58, ink, "Book", 5);
    for (let i of [92, 1358])
      for (let j of [92, 666]) {
        circle(i, j, 22, teal, 4);
        circle(i, j, 12, teal);
      }
  });
  let face = tile(660, 660, () => {
    rect(0, 0, 660, 660, "#e4d5ad");
    for (let n = 0; n < 60; n++)
      local(330, 330, (n * PI) / 30, 1, () =>
        line(0, -302, 0, n % 5 ? -285 : -270, ink, 4),
      );
    for (let i = 1; i < 13; i++)
      center(
        "I II III IV V VI VII VIII IX X XI XII".split(" ")[i - 1],
        330 + 229 * sin((i * PI) / 6),
        330 - 229 * cos((i * PI) / 6),
        53,
        ink,
      );
    center("LONDON", 330, 218, 26, ink, "Book", 4);
    local(330, 330, -0.19, 1, () => {
      line(0, 42, 0, -170, ink, 17);
      path("M-18 -144L0 -186L18 -144Z", ink);
    });
    local(330, 330, -2, 1, () => line(0, 46, 0, -209, ink, 10));
    circle(330, 330, 23, ink);
  });
  desk = new T.Scene();
  let met = phong(0xc79549, 58),
    dk = phong(0x58301c, 26);
  let pl = box(0, -0.16, 0, 21, 0.3, 14, lambert({ map: tex(wood) }), desk);
  const obj = (g, m, x, y, z) => {
    let o = mesh(g, m, desk);
    o.position.set(x, y, z);
    return o;
  };
  function ring(x, y, z, r, d, m) {
    let o = obj(new T.TorusGeometry(r, d, 10, 64), m, x, y, z);
    o.rotation.x = -PI / 2;
    return o;
  }
  function coin(x, z, n, r = 0.535) {
    for (let j = 0; j < n; j++) {
      let y = 0.06 + j * 0.092;
      obj(new T.CylinderGeometry(r, r, 0.082, 50), met, x, y, z);
      ring(x, y + 0.04, z, r * 0.88, 0.025, met);
    }
  }
  for (let i = 0; i < 13; i++) {
    let x = i * 1.23 - 7.7;
    obj(new T.CylinderGeometry(0.086, 0.12, 5, 12), met, x, 2.1, -4.55);
    obj(new T.CylinderGeometry(0.195, 0.205, 0.35, 20), met, x, 0.44, -4.55);
  }
  box(0, 0.11, -4.57, 20, 0.26, 0.75, dk, desk);
  coin(5.8, 1.84, 8);
  coin(6.1, 0.46, 5);
  coin(4.85, 2.77, 2);
  coin(5.01, 1.04, 1);
  for (let i = 0; i < 26; i++) {
    let u = i / 25;
    let j = ring(
      -5.75 - 3.2 * u,
      0.1,
      -1.86 + 2.2 * sin(u * PI),
      0.121,
      0.032,
      met,
    );
    if (i % 2) j.rotation.x = -0.6;
  }
  let x = -5.72,
    z = -1.02;
  obj(new T.CylinderGeometry(1.79, 1.75, 0.38, 72), met, x, 0.23, z);
  obj(
    new T.CircleGeometry(1.6, 72),
    lambert({ map: tex(face) }),
    x,
    0.46,
    z,
  ).rotation.x = -PI * 0.5;
  ring(x, 0.49, z, 1.71, 0.137, met);
  ring(x, 0.49, z, 1.475, 0.042, met);
  pass = add(new T.Group(), desk);
  box(0, 0.051, 0, 7.45, 0.076, 3.9, dk, pass);
  const flat = mesh(
    new T.PlaneGeometry(7.45, 3.9),
    lambert({ map: tex(tk) }),
    pass,
  );
  flat.rotation.x = -PI / 2;
  flat.position.y = 0.094;
  box(0, 0.006, 0.042, 7.55, 0.012, 3.92, basic({ color: 0x1f0a05 }), pass);
  desk.add(new T.AmbientLight(0xfbd7b3, 0.32));
  point(desk, 0xffecd0, 1.46, -1, 6, 1, 15);
  point(desk, 0xe3e2e4, 0.45, 7, 3, -4, 11);
}
function phong(color, shininess = 26) {
  return new T.MeshPhongMaterial({ color, shininess, specular: 0xb39771 });
}
function point(p, cl, i, x, y, z, d) {
  const o = new T.PointLight(cl, i, d);
  o.position.set(x, y, z);
  p.add(o);
  return o;
}
function deskShot(p, t, u) {
  let a = S(u, 0.55, 2.2);
  pass.position.set(-0.3 + 0.3 * a, 0, -5 + 5.22 * a);
  pass.rotation.y = 0.135 - 0.054 * a;
  cam([0.54 - 0.5 * p, 8.2, 4.7 - p * 0.7], [0, 0, 0.22], 39 - p * 5);
  paint(desk);
  vignette(0.72);
  flecks(t, 18);
}

async function prepare() {
  preparedMaterial();
  ticketModel();
  if (typeof prepCoach === "function") prepCoach();
  if (typeof prepCabin === "function") prepCabin();
}
function draw(s, p, t, u) {
  c.imageSmoothingQuality = "high";
  let k = s.kind;
  if (k === "dawn" || k === "last") opening(p, t, u, k === "last");
  if (k === "clerk") atPlatform(p, t, u);
  if (k === "ticket") deskShot(p, t, u);
  if (k === "railway" || k === "trial") printShot(k, p, t, u);
  if (["route", "refusal", "back"].includes(k)) route(k, t, u);
  if (["arrival", "wheels", "coaches"].includes(k) && trainScene)
    rail(k, p, t, u);
  if (["reading", "cloud", "seated", "terminus"].includes(k) && journal)
    cabin(k, p, t, u);
  distress(0.14);
  let v = 1 - S(t, 0, 0.86) + S(t, 149.1, 150);
  for (let [at, w] of [
    [20.15, 0.33],
    [39.9, 0.21],
    [44.75, 0.22],
    [72.65, 0.32],
    [114.58, 0.41],
    [143.25, 0.66],
  ]) {
    if (abs(t - at) < w) v += 0.83 * (1 - S(abs(t - at), 0, w));
  }
  if (v > 0) opacity(v, () => rect(0, 0, W, H, "#0a0f11"));
}

function prepCoach() {
  let bright = phong(0xdcab56, 47),
    plain = phong(0x252827, 24),
    moss = phong(0x20423e, 48),
    ruby = phong(0x892f1e, 21),
    black = lambert({ color: 0x111a1c }),
    iron = phong(0x64605a, 46),
    shine = basic({ color: 0xffecbd });
  trainScene = new T.Scene();
  trainScene.background = col("#151a1c");
  trainScene.fog = new T.FogExp2(0x263337, 0.026);
  let coachTexture = tile(1776, 651, () => {
      c.drawImage(wood, 0, 0, 1776, 651);
      rect(0, 0, 1776, 651, "#53231187");
      for (let j = 0; j < 4; j++) {
        let x = 222 + j * 444;
        rich(x - 216, 11, 432, 624, 9, null, "#210f08", 11);
        rich(x - 207, 19, 414, 610, 10, null, "#d8ac61", 4);
        rich(x - 187, 53, 374, 331, 22, "#211c17", "#d9a56b", 5);
        rich(
          x - 169,
          67,
          338,
          300,
          12,
          grad(x, 56, x, 381, "#946138", "#ffdc92", "#ab8049"),
        );
        c.save();
        c.beginPath();
        c.rect(x - 168, 68, 336, 298);
        c.clip();
        if (j % 3) collar(x - 60, 108 + 14 * j, 0.44, 0);
        else bonnet(x - 97, 146, 0.48, j);
        if (j % 2) bonnet(x + 80, 208, 0.38, j);
        else collar(x + 70, 142, 0.47, 0);
        path("M" + (x - 164) + " 67 l180 0 l-160 304 h-30Z", "#fffadd20");
        c.restore();
        rich(x - 180, 414, 360, 190, 11, "#361e1666", "#caa267", 4);
        center("G. W. R.", x, 506, 50, "#f2ca8c", "Book", 5);
      }
    }),
    plate = tile(620, 240, () => {
      rect(0, 0, 620, 240, "#511d10");
      rich(7, 7, 606, 226, 15, null, gold, 10);
      center("G. W. R.", 310, 121, 110, gold);
    });
  const brass = lambert({ map: tex(plate) }),
    comp = lambert({ map: tex(coachTexture) });
  function cyl(x, y, z, rt, rb, l, ma, par, axis = 0, N = 28) {
    let b = mesh(new T.CylinderGeometry(rt, rb, l, N), ma, par);
    b.position.set(x, y, z);
    if (axis === 1) b.rotation.z = PI * 0.5;
    if (axis === 2) b.rotation.x = PI * 0.5;
    return b;
  }
  function hoop(x, y, z, r, d, ma, par, axis = 2) {
    let a = mesh(new T.TorusGeometry(r, d, 7, 48), ma, par);
    a.position.set(x, y, z);
    if (axis === 1) a.rotation.y = PI / 2;
    return a;
  }
  function tire(par, x, z, r, live) {
    let hub = add(new T.Group(), par);
    hub.position.set(x, r, z);
    wheels.push([hub, r, live]);
    hoop(0, 0, 0, r - 0.065, 0.066, iron, hub);
    hoop(0, 0, 0.045, r - 0.138, 0.039, black, hub);
    for (let i = 0; i < 8; i++) {
      let g = box(0, 0, 0, 0.06, 2 * r - 0.13, 0.093, moss, hub);
      g.rotation.z = (i * PI) / 8;
    }
    cyl(0, 0, 0.039, 0.173, 0.17, 0.18, plain, hub, 2);
    cyl(0, 0, 0.143, 0.102, 0.102, 0.063, bright, hub, 2);
    if (live) cyl(-0.38, 0, 0.147, 0.113, 0.128, 0.19, iron, hub, 2);
  }
  deck = add(new T.Group(), trainScene);
  engine = add(new T.Group(), deck);
  // driving wheels, buffers and coupling
  box(0.12, 1.14, 0, 7.7, 0.47, 2.2, black, engine);
  box(0.05, 1.63, 0, 7.94, 0.18, 2.76, plain, engine);
  box(0, 1.67, 1.412, 7.91, 0.063, 0.038, bright, engine);
  for (let i = 0; i < 20; i++)
    cyl(-3.7 + i * 0.38, 1.54, 1.392, 0.023, 0.023, 0.09, iron, engine, 2, 8);
  for (let x of [-0.89, 1.06]) tire(engine, x, 1.334, 0.91, true);
  for (let x of [-2.86, 2.99]) tire(engine, x, 1.29, 0.59, false);
  pointer = add(new T.Group(), engine);
  box(0.085, 0.91, 1.616, 2.09, 0.135, 0.08, iron, pointer);
  for (let x of [-0.89, 1.06]) {
    cyl(x, 0.91, 1.63, 0.134, 0.134, 0.15, iron, pointer, 2);
    cyl(x, 0.91, 1.72, 0.065, 0.065, 0.07, bright, pointer, 2);
  }
  box(-3.887, 1.291, 0, 0.19, 0.563, 2.89, ruby, engine);
  for (let z of [-0.99, 0.99]) {
    cyl(-4.13, 1.3, z, 0.154, 0.154, 0.38, plain, engine, 1);
    cyl(-4.35, 1.3, z, 0.255, 0.255, 0.1, iron, engine, 1);
  }
  cyl(-0.47, 2.54, 0, 0.971, 0.971, 5.88, moss, engine, 1, 52);
  for (let x of [-3.38, -2.32, -1.18, 0.02, 1.19, 2.3])
    hoop(x, 2.54, 0, 0.975, 0.038, bright, engine, 1);
  cyl(-2.947, 2.54, 0, 1, 1, 1.19, plain, engine, 1, 52);
  cyl(-3.58, 2.54, 0, 0.83, 0.87, 0.18, black, engine, 1, 52);
  hoop(-3.68, 2.54, 0, 0.864, 0.036, iron, engine, 1);
  for (let i = 0; i < 16; i++)
    cyl(
      -3.65,
      2.54 + 0.73 * cos((i * PI) / 8),
      0.73 * sin((i * PI) / 8),
      0.038,
      0.038,
      0.1,
      iron,
      engine,
      1,
      9,
    );
  cyl(-3.75, 2.54, 0, 0.115, 0.115, 0.18, bright, engine, 1);
  box(-3.85, 2.54, 0, 0.071, 0.67, 0.054, iron, engine).rotation.x = 0.6;
  cyl(-2.996, 4.05, 0, 0.297, 0.338, 1.42, plain, engine);
  cyl(-2.996, 4.73, 0, 0.428, 0.3, 0.273, bright, engine);
  cyl(-2.996, 4.91, 0, 0.438, 0.438, 0.138, plain, engine);
  cyl(-2.996, 3.52, 0, 0.325, 0.516, 0.275, iron, engine);
  cyl(-0.47, 3.697, 0, 0.38, 0.37, 0.66, bright, engine);
  let bulb = mesh(new T.SphereGeometry(0.379, 26, 14), bright, engine);
  bulb.position.set(-0.47, 4, 0);
  cyl(-0.47, 3.552, 0, 0.49, 0.49, 0.11, iron, engine);
  cyl(1.36, 3.78, 0, 0.15, 0.15, 0.78, iron, engine);
  cyl(1.36, 4.09, 0, 0.278, 0.23, 0.29, bright, engine);
  box(2.88, 2.212, 0, 1.87, 1.22, 2.43, moss, engine);
  box(2.81, 2.83, 0, 2, 0.06, 2.48, bright, engine);
  box(2.86, 2.21, 1.238, 1.112, 0.44, 0.052, brass, engine);
  box(2.13, 3.258, 0, 0.197, 1.896, 2.46, moss, engine);
  for (let z of [-1.1, 1.1]) {
    cyl(3.676, 3.53, z, 0.056, 0.056, 1.89, iron, engine);
    cyl(-0.23, 2.74, z, 0.04, 0.04, 5.8, bright, engine, 1);
    cyl(0.26, 2.12, z, 0.086, 0.086, 4.7, iron, engine, 1);
  }
  box(2.952, 4.47, 0, 2.51, 0.188, 2.72, plain, engine);
  box(2.952, 4.38, 0, 2.57, 0.075, 2.75, bright, engine);
  box(-3.956, 1.975, 0.93, 0.292, 0.47, 0.354, plain, engine);
  cyl(-4.116, 1.987, 0.93, 0.16, 0.16, 0.077, shine, engine, 1);
  coaches = add(new T.Group(), deck);
  for (let k = 0; k < 3; k++) {
    let v = add(new T.Group(), coaches);
    v.position.x = 9.43 + k * 10.58;
    box(0, 1, 0, 10, 0.37, 2.276, black, v);
    box(0, 2.76, 0, 10, 3.06, 2.725, plain, v);
    box(0, 2.75, 1.385, 9.96, 3.02, 0.079, comp, v);
    box(0, 4.35, 0, 10.29, 0.28, 2.941, plain, v);
    box(0, 1.23, 0, 10.1, 0.075, 2.84, bright, v);
    for (let x of [-3.34, 3.34]) tire(v, x, 1.13, 0.607, false);
    for (let i = 0; i < 4; i++) {
      let x = -2.71 + i * 2.49;
      box(x, 2.483, 1.511, 0.267, 0.067, 0.076, bright, v);
      box(x - 0.922, 1.006, 1.65, 1.875, 0.09, 0.43, iron, v);
    }
  }
  box(0, -0.243, 0, 240, 0.31, 140, black, trainScene);
  for (let z of [-1.17, 1.31])
    box(0, -0.05, z, 140, 0.1, 0.143, iron, trainScene);
  for (let x = -24; x < 29; x += 0.77)
    box(x, -0.18, 0, 0.269, 0.12, 4.13, plain, trainScene);
  const masonry = brickwork(1120, 780, 1);
  box(
    0,
    3.8,
    -3.83,
    100,
    8,
    0.24,
    lambert({ map: tex(masonry, 8, 1) }),
    trainScene,
  );
  for (let x = -14; x < 28; x += 6) {
    box(x, 3, -3.26, 0.82, 8, 0.765, plain, trainScene);
    box(x, 5.6, -3.11, 0.272, 0.501, 0.427, shine, trainScene);
    box(x, 5.9, -3.11, 0.6, 0.107, 0.646, bright, trainScene);
  }
  let sun = new T.DirectionalLight(0xffdab1, 1.11);
  sun.position.set(-5, 7, 4);
  trainScene.add(sun);
  trainScene.add(new T.AmbientLight(0xa1becc, 0.49));
  point(trainScene, 0xffad4c, 1.77, -5, 6, 4, 14);
  point(trainScene, 0x65b1e0, 0.83, 5, 4, 3, 12);
}
function brickwork(w, h, b) {
  return tile(w, h, () => {
    rect(0, 0, w, h, "#493a32");
    for (let j = 0; j < 20; j++)
      for (let i = -1; i < 10; i++) {
        let x = (i * w) / 10 + ((j % 2) * w) / 20,
          y = (j * h) / 20;
        let lum = rnd() * 9 + 9;
        rect(
          x,
          y,
          w / 10 - 3,
          h / 20 - 3,
          "hsl(" + (14 + 18 * rnd()) + ",19%," + lum + "%)",
        );
        line(x + 2, y, x + w / 10 - 4, y, "#92796261", 2);
      }
    distress(0.37);
  });
}
function rail(k, p, t, u) {
  const moving = k === "wheels",
    side = k === "coaches";
  let dist = side
    ? -11 - u * 1.87
    : moving
      ? -u * 4.42
      : 13.2 * (1 - u / 7.75) ** 2 - 1.04;
  deck.position.x = dist;
  for (let [hub, r] of wheels) hub.rotation.z = -dist / r;
  pointer.position.set(-0.38 * cos(-dist / 0.91), -0.38 * sin(-dist / 0.91), 0);
  if (side) cam([-4.88, 2, 10.5], [0.41, 2.67, 0], 28);
  else if (moving)
    cam([dist - 1.69 + 1.55 * p, 0.88, 4.87], [dist, 0.903, 1.246], 32);
  else cam([-7.2 + 1.2 * p, 2.295, 10.3], [0.26, 2.267, 0], 30.5);
  paint(trainScene);
  rect(0, 0, W, H, grad(0, 0, 0, H, "#8a6a4126", "#00000000", "#01141777"));
  if (!moving && !side) {
    let [x, y] = worldToScreen(V(dist - 3, 4.92, 0));
    for (let i = 0; i < 9; i++) {
      let f = (t * 0.67 + i / 9) % 1;
      puff(
        x + f * 550,
        y + 46 - f * 652,
        351 + f * 1111,
        0.87 * (1 - f),
        t * 0.37 + i,
      );
    }
    let [lx, ly] = worldToScreen(V(dist - 4.18, 1.991, 0.93));
    rect(
      lx - 172,
      ly - 172,
      344,
      344,
      pool(lx, ly, 172, "#fff9beed", "#fda03735", "#d5751500"),
    );
  }
  for (let i = 0; i < 5; i++)
    puff(
      ((2501 + ((i * 482 + t * 117) % 2501)) % 2501) - 250,
      (side ? 1034 : 931) - 144 * cos(i + t * 0.81),
      1094,
      moving ? 0.4 : 0.32,
      i + t * 0.07,
    );
  if (!moving && !side) {
    crowd(t, false);
    shade(0.12, 0.91);
    opacity(S(u, 5.54, 5.95), () => center("«Мест нет!»", 960, 875, 95, milk));
  }
  vignette(0.797);
}

function prepCabin() {
  let metal = (x, w) =>
    grad(
      x,
      0,
      x + w,
      0,
      "#392218",
      "#b27531",
      "#f7cf81",
      "#8f592c",
      "#442212",
      "#dab572",
      "#381c10",
    );
  wall = tile(W, H, () => {
    c.drawImage(wood, 0, 0, W, H);
    rect(0, 0, W, H, "#240b0761");
    for (let x of [73, 391, 1490, 1807]) {
      rect(x - 7, 0, 104, H, "#210c06");
      rect(
        x,
        0,
        87,
        H,
        grad(
          x,
          0,
          x + 87,
          0,
          "#693218",
          "#a15e34",
          "#402210",
          "#4c2518",
          "#36190e",
          "#b07040",
          "#692c14",
        ),
      );
      for (let d of [8, 68]) rect(x + d, 0, 7, H, metal(x + d, 7));
    }
    for (let x of [-67, 180, 1601, 1906]) {
      let w = x < 0 || x > 1830 ? 122 : 187;
      rich(x, 120, w, 662, 18, "#491e0f", "#2b0f06", 12);
      rich(x + 8, 128, w - 16, 646, 15, null, "#a06931", 4);
      rich(x + 22, 145, w - 44, 610, 28, "#492219", "#9e5625", 10);
      for (let n = 0; n < 5; n++)
        local(x + w / 2, 230 + n * 105, PI / 4, 1, () =>
          rich(-16, -16, 32, 32, 3, null, "#81452f", 4),
        );
    }
    for (let j = 0; j < 7; j++) {
      let colors = [
        "#1d0e0a",
        "#a66637",
        "#633015",
        "#cd9949",
        "#2e150e",
        "#c87c35",
        "#21110a",
      ];
      rich(
        430 + j * 14,
        70 + j * 14,
        1060 - j * 28,
        750 - j * 28,
        134 - j * 11,
        colors[j],
      );
    }
    rect(
      0,
      0,
      W,
      61,
      grad(
        0,
        0,
        0,
        61,
        "#0d1110",
        "#3f2417",
        "#b97735",
        "#321607",
        "#532c15",
        "#190e0b",
      ),
    );
    for (let i = 0; i < 2; i++) {
      let x = i ? 1538 : 434;
      rect(x - 16, 319, 32, 303, metal(x - 16, 32));
      for (let y of [313, 333, 603, 623])
        rich(x - 27, y - 6, 54, 17, 6, metal(x - 26, 52));
      for (let y of [304, 638])
        circle(
          x,
          y,
          17,
          pool(x - 7, y - 5, 19, "#ffffb0", "#cc9442", "#472815"),
        );
    }
    rect(
      0,
      805,
      W,
      275,
      grad(
        0,
        805,
        0,
        1080,
        "#0d0807",
        "#582b15",
        "#915730",
        "#382016",
        "#231611",
      ),
    );
    for (let j = 0; j < 19; j++) {
      let x = 116 * j - 72;
      rich(
        x,
        877,
        116,
        242,
        39,
        grad(
          x,
          0,
          x + 116,
          0,
          "#101815",
          "#24332e",
          "#31473d",
          "#223d37",
          "#102221",
          "#0e1717",
        ),
        "#130f0d",
        5,
      );
      circle(x + 58, 912, 8, "#1c2f28");
    }
    for (let y of [840, 858])
      rect(0, y, W, 12, grad(0, y, 0, y + 12, "#8f5923", "#e3ac59", "#5e2f13"));
    rect(0, 800, 1920, 280, grad(0, 790, 0, 1080, "#00000000", "#0d09055b"));
    rect(
      0,
      0,
      W,
      H,
      grad(0, 0, W, 0, "#090907c4", "#190d0400", "#190d0400", "#1109046e"),
    );
    distress(0.26);
  });
  tunnel = brickwork(1400, 780, 1);
  journal = tile(1650, 960, () => {
    c.drawImage(page, 0, 0);
    for (let d of [37, 49])
      rich(d, d, 1650 - 2 * d, 934 - 2 * d, 1, null, ink, d === 37 ? 3 : 1);
    center("The  London  Journal", 825, 142, 130, ink);
    line(62, 235, 1588, 235, ink, 5);
    line(62, 244, 1588, 244, ink, 2);
    center("СУББОТА,   10  ЯНВАРЯ  1863  ГОДА", 825, 282, 36, ink, "Book", 4);
    line(62, 316, 1588, 316, ink, 3);
    center("Под улицами Лондона", 825, 390, 90, ink);
    line(80, 469, 1570, 469, ink, 2);
    center("Утром из Паддингтона в Сити", 825, 532, 65, ink);
    center("отправился первый поезд.", 825, 606, 65, ink);
    line(80, 669, 1570, 669, ink, 2);
    for (let i = 0; i < 4; i++) {
      let x = 88 + i * 377;
      if (i) line(x - 14, 673, x - 14, 890, ink, 2);
      center(
        ["Железная дорога", "Первые поезда", "На станциях", "Билеты"][i],
        x + 169,
        712,
        35,
        ink,
      );
      for (let j = 0; j < 9; j++)
        for (let xx = 0; xx < 335; ) {
          let a = 12 + rnd() * 49;
          rect(x + xx, 749 + j * 16, min(a, 340 - xx), 8, "#54422fc4");
          xx += a + 5;
        }
    }
    rect(
      0,
      0,
      1650,
      960,
      grad(
        0,
        0,
        1650,
        0,
        "#5f360916",
        "#fff4cd15",
        "#fffcea09",
        "#e7a8581c",
        "#301c1355",
        "#fff8df08",
        "#fbe8b408",
        "#4c290e26",
        "#301a1430",
      ),
    );
    rect(
      0,
      0,
      1650,
      960,
      grad(0, 0, 0, 960, "#ffdc9e1b", "#c1985c1e", "#49291638"),
    );
  });
}
function lantern(t, brightness) {
  local(303, 0, 0.009 * sin(t * 2), 1, () => {
    let b = grad(
      -112,
      0,
      112,
      0,
      "#241307",
      "#ae6c2e",
      "#cf8e3e",
      "#f5d487",
      "#693b17",
      "#ba7c2a",
      "#211408",
    );
    rect(
      -22,
      -25,
      44,
      216,
      grad(-22, 0, 22, 0, "#a3652c", "#dfae58", "#482514"),
    );
    for (let [y, w, h] of [
      [42, 140, 29],
      [68, 81, 37],
      [97, 64, 58],
      [150, 96, 18],
      [164, 130, 30],
      [184, 160, 16],
    ])
      rich(-w / 2, y, w, h, 5, b);
    path(
      "M-82 195Q-99 264 -107 297Q-150 434 -64 493L58 493Q145 446 105 298Q94 262 81 195Z",
      grad(
        -111,
        0,
        111,
        0,
        "#9f7f5c79",
        "#f2be6b59",
        "#ffe2b240",
        "#f7b35e33",
        "#f9cb7b9e",
      ),
      "#b3854f",
      5,
    );
    opacity(0.38 + brightness * 0.56, () => {
      rect(
        -211,
        124,
        422,
        466,
        pool(0, 352, 211, "#ffe7a5", "#ffbd4d86", "#ee670800"),
      );
      let z = 1 - brightness;
      local(0, 400, 0.45 * z * sin(t * 6.5), 1, () => {
        c.scale(0.82, 0.28 + 0.72 * brightness);
        path(
          "M-29 4C-53 -49 -14 -90 0 -176Q16 -113 24 -89Q53 -18 23 4Z",
          "#ffdd62",
        );
        path("M-16 3Q-26 -22 1 -113Q31 -31 14 4Z", "#fffaca");
      });
    });
    path(
      "M-82 220Q-106 319 -104 367M63 221Q119 360 78 439",
      null,
      "#fff3b696",
      7,
    );
    for (let [y, w, h] of [
      [205, 210, 18],
      [405, 73, 39],
      [440, 102, 17],
      [460, 122, 26],
      [482, 215, 23],
      [503, 134, 34],
      [534, 85, 13],
      [546, 37, 24],
    ])
      rich(-w / 2, y, w, h, 6, b);
    for (let x of [-1, 1]) {
      path(
        "M" + x * 85 + " 210Q" + x * 160 + " 345 " + x * 88 + " 492",
        null,
        "#5d3412",
        10,
      );
    }
    c.save();
    c.globalCompositeOperation = "screen";
    opacity(0.2 + 0.39 * brightness, () =>
      rect(
        -461,
        -128,
        922,
        922,
        pool(0, 333, 459, "#ffbe42", "#e5892c5c", "#ff880000"),
      ),
    );
    c.restore();
  });
}
function outside(kind, t, u) {
  let ref = kind === "reading",
    king = kind === "seated",
    terminus = kind === "terminus";
  let dx = ref
    ? max(0, t - 82.39) ** 2 * 72
    : king
      ? min(0, u - 2.6) ** 2 * +214
      : min(0, u - 1.1) ** 2 * -390;
  if (king) dx = -dx;
  let st = kind === "cloud" ? 0 : ref ? 1 - S(dx, 464, 1406) : 1;
  const roll = (t * 626) % 1400;
  if (st < 1) {
    for (let j = -1; j < 3; j++) c.drawImage(tunnel, roll + j * 1400, 0);
    rect(0, 0, W, H, "#0c1618a1");
    for (let i = 0; i < 3; i++) {
      let x = ((t * 626 + i * 1099) % 3297) - 413;
      rect(
        x,
        80,
        119,
        726,
        grad(x, 0, x + 119, 0, "#463830", "#796349", "#2a2923", "#201b19"),
      );
      rect(x + 46, 244, 37, 99, "#ffdea2");
      rect(
        x - 165,
        65,
        492,
        495,
        pool(x + 63, 303, 235, "#fd9e2fd4", "#ca701a55", "#8c4c1500"),
      );
    }
  }
  if (st > 0)
    opacity(st, () => {
      aim(station, 1032 + dx * 0.133, 505, 1865, 0.46, 0.517);
      rect(440, 76, 1090, 704, "#0f272968");
      for (let j of [-1, 1]) {
        rect(965 + j * 296 + dx, 119, 9, 219, "#211b11");
      }
      stationName(
        966 + dx,
        378,
        735,
        terminus ? "PADDINGTON" : "KING’S CROSS",
        73,
      );
      for (let j = -2; j < 6; j++) {
        let x = 531 + j * 275 + dx * 1.2 + (terminus ? -107 : king ? 63 : 0),
          y = 523 + 42 * sin(j * 38.6);
        if (j % 3 === 2) bonnet(x, y, 0.394, 1);
        else collar(x, y - 0.5 * u, 0.42 + 0.065 * sin(j), 0);
      }
    });
  rect(
    465,
    86,
    1000,
    722,
    grad(
      701,
      100,
      1155,
      720,
      "#151b17a0",
      "#c1955917",
      "#e0c89728",
      "#5d675003",
      "#b5aa7f1b",
      "#291e1d66",
    ),
  );
  path("M590 127 L821 127 L1147 750 L919 750Z", "#fff3e716");
  path("M838 127 L870 127 L1200 750 L1167 750Z", "#fff3e70b");
}
function paperProp(amt, t, br, sway) {
  let x = 987 + 14 * sin(t * 1.4) + sway * 7 * sin(t * 3.1),
    y = lerp(1205, 326, amt) + sin(t * 1.62) * 5 + sway * 6 * sin(t * 5.55);
  local(
    x,
    y,
    -0.079 + 0.049 * amt + 0.006 * sin(t * 0.8) + 0.01 * sway * sin(t * 3.52),
    0.822,
    () => {
      c.save();
      c.shadowColor = "#000000df";
      c.shadowOffsetX = -17;
      c.shadowOffsetY = 22;
      c.shadowBlur = 45;
      rect(-833, 9, 1654, 974, "#bbaa88");
      c.restore();
      c.drawImage(journal, -825, 0);
      rect(
        -825,
        0,
        1650,
        960,
        grad(-767, 165, 773, 611, "#ffac2c2b", "#ffb64914", "#34190f65"),
      );
      opacity((1 - br) * 0.88, () => rect(-825, 0, 1650, 960, "#180d0a"));
      for (let side of [-1, 1]) {
        local(side * 839, 565, -0.24 * side, 1, () => {
          c.scale(-side, 1);
          path(
            "M-132 460L-132 115Q-136 -20 -31 -56Q12 -67 48 -122Q86 -190 128 -176Q172 -161 131 -72L99 1Q72 44 79 134L95 460Z",
            grad(
              -108,
              48,
              104,
              116,
              "#180e0b",
              "#533523",
              "#763e22",
              "#582d1a",
              "#1d1311",
            ),
            "#150e0c",
            4,
          );
          path(
            "M20 -39Q78 -93 95 -148M-131 156Q-34 133 86 164M-124 169Q-52 153 91 174",
            null,
            "#b6703957",
            6,
          );
          rich(-163, 229, 300, 347, 21, "#141a1c", "#39342b", 7);
        });
      }
    },
  );
}
function cabin(k, p, t, u) {
  let read = k === "reading",
    cloud = k === "cloud",
    king = k === "seated",
    roll = cloud ? 1 : read ? S(t, 82, 86) : 1 - S(u, 0, 2.6);
  let b = read ? S(t, 84.9, 87.3) : cloud ? 0.62 : 0;
  let light =
    1 -
    b *
      (0.16 +
        0.47 * S(t, 88.9, 91.6) +
        0.22 * sin(t * 7.56) +
        0.12 * sin(t * 13.32));
  let fog = cloud ? S(u, 2, 7) * (1 - 0.76 * S(u, 8.99, 15)) : 0;
  let sz =
    1.024 + (read ? 0.068 * S(u, 0, 13) : cloud ? 0.09 * (1 - p) : 0.028 * p);
  local(
    960,
    535 + roll * (1.4 * sin(t * 20) + 1.05 * cos(t * 12)),
    0.0018 * roll * sin(t * 4.4),
    sz,
    () => {
      c.translate(-960, -535);
      c.drawImage(wall, 0, 0);
      c.save();
      c.beginPath();
      c.roundRect(524, 164, 872, 562, 61);
      c.clip();
      outside(k, t, u);
      if (cloud)
        for (let j = 0; j < 6; j++)
          puff(
            ((u * 281 + 362 * j) % 2172) - 163,
            462 + 66 * sin(j + t),
            1206,
            0.67 * S(u, 0, 3),
            j + t * 0.23,
          );
      c.restore();
      if (cloud) rect(0, 0, W, H, "#0a120c34");
      rect(
        0,
        0,
        W,
        H,
        pool(337, 331, 1495, "#ffbf4526", "#bc66100d", "#16050566"),
      );
      opacity(0.47 * (1 - light), () => rect(0, 0, W, H, "#0a0d12"));
      if (read || king || cloud) {
        let amt = read
          ? S(t, 75.95, 78.08) * (1 - 0.68 * S(t, 92.27, 94.35))
          : king
            ? S(t, 136.83, 139.67)
            : 0.227 * (1 - S(u, 1.5, 4.5));
        paperProp(amt, t, light, roll);
      }
      lantern(t, light);
      if (cloud) {
        for (let j = 0; j < 12; j++) {
          let v = j * 93.41,
            a = (t * 0.105 + j / 12) % 1,
            x = 2248 - a * 2748,
            y = 172 + 823 * (0.5 + 0.46 * sin(v + t * 0.67));
          puff(
            x,
            y,
            1862 + 371 * sin(j),
            fog * 0.851 * sin(PI * a),
            v + t * 0.24,
          );
        }
        opacity(0.44 * fog, () => rect(0, 0, W, H, "#dbd7c9"));
      }
      if (king || k === "terminus") {
        shade(0.07, 0.71);
        opacity(S(u, 0.36, 1.04) * (king ? 1 - S(u, 6.15, 7.1) : 1), () =>
          center(king ? "Кингс-Кросс" : "Паддингтон", 960, 941, 72, milk),
        );
      }
    },
  );
  vignette(0.63);
  flecks(t, 15);
}
