// Documentary layer: quiet on-screen text in the style of a narrated history
// film. Serif titles, tracked small eyebrows, hairlines instead of boxes,
// colours from the film's palette (PAL). Every function takes an "a" from 0 to
// 1 that draws it on; pass the same a backwards (1 - x) to draw it off.
//
//   dTitle(eyebrow, title, a)             lower-left chapter title
//   dPlace(p, name, sub, a, side)         place name pinned to a screen point
//   dSpan(p1, p2, text, a, opts)          measured distance with end ticks
//   dFigure(x, y, value, unit, a, opts)   a large serif figure with its unit
//   dLedger(items, x, y, t, opts)         a list that writes itself, items can
//                                         be struck through ("didn't work")
//   dQuote(text, who, a)                  a quoted line, centred
//   dArrow(points, a, opts)               tapered movement arrow along a path
//   dDate(text, sub, a)                   top-left date and place stamp
//   dRule(x1, y1, x2, y2, a, color, w)    hairline that draws on
const SHADOW_BLUR = 14;

function _soft(fn, blur = SHADOW_BLUR) {
  c.save();
  c.shadowColor = PAL.shadow;
  c.shadowBlur = blur;
  fn();
  c.restore();
}
// Soft darkening behind text so it reads on bright sky or sand. No box edge.
function dScrim(x, y, w, h, a, strength = 0.42) {
  if (a <= 0) return;
  c.save();
  c.translate(x + w / 2, y + h / 2);
  c.scale(w / 2, h / 2);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
  g.addColorStop(0, "rgba(4,8,12," + strength * sat(a) + ")");
  g.addColorStop(0.55, "rgba(4,8,12," + strength * 0.6 * sat(a) + ")");
  g.addColorStop(1, "rgba(4,8,12,0)");
  c.fillStyle = g;
  c.fillRect(-1, -1, 2, 2);
  c.restore();
}
function _rise(a) {
  return (1 - out(a)) * 14;
}
function dRule(x1, y1, x2, y2, a, color = PAL.rule, w = 1.6) {
  if (a <= 0) return;
  const e = out(a);
  line(x1, y1, lerp(x1, x2, e), lerp(y1, y2, e), color, w);
}
function tracked(s, x, y, size, color, align = "left", spacing = 0.22, font = "Display") {
  label(s.toUpperCase(), x, y, size, font, color, align, size * spacing);
}
function dTitle(eyebrow, title, a, { x = W * 0.07, y = vertical ? H * 0.74 : H * 0.8, size = vertical ? 70 : 82 } = {}) {
  if (a <= 0) return;
  dScrim(x - W * 0.08, y - size * 1.9, W * 0.62, size * 3.4, a);
  opacity(a * 1.6, () =>
    _soft(() => {
      const r = _rise(a);
      dRule(x, y - size * 0.95, x + 90, y - size * 0.95, a * 1.3, PAL.accent, 2.2);
      tracked(eyebrow, x, y - size * 0.6 + r, vertical ? 26 : 23, PAL.accent);
      opacity((a - 0.15) * 1.6, () => textFit(title, x - 2, y + size * 0.15 + r, size, W * 0.82, PAL.ink, "Serif"));
    }),
  );
}
function dDate(text, sub, a, { x = W * 0.07, y = vertical ? H * 0.1 : H * 0.11 } = {}) {
  if (a <= 0) return;
  dScrim(x - W * 0.08, y - 120, W * 0.5, 240, a);
  opacity(a * 1.6, () =>
    _soft(() => {
      tracked(sub || "", x, y - 32, vertical ? 24 : 21, PAL.soft);
      label(text, x - 2, y + 12, vertical ? 64 : 58, "Serif", PAL.ink);
    }),
  );
}
// A ringed dot at p with a short vertical hairline up to the name.
function dPlace(p, name, sub, a, { side = 1, rise = 90, color = PAL.accent, size = 36 } = {}) {
  if (a <= 0) return;
  const [x, y] = p,
    e = out(a * 1.4),
    ty = y - rise * e;
  _soft(() => {
    opacity(a * 3, () => {
      circle(x, y, 5, color);
      circle(x, y, 11, color, 1.4);
    });
    line(x, y - 12, x, lerp(y - 12, ty + 10, e), PAL.rule, 1.4);
    opacity((a - 0.35) * 2.2, () => {
      const r = _rise(a);
      line(x, ty + 10, x + side * 26, ty + 10, PAL.rule, 1.4);
      label(name, x + side * 34, ty - 6 + r * 0.5, size, "Serif", PAL.ink, side > 0 ? "left" : "right");
      if (sub) tracked(sub, x + side * 35, ty + 26 + r * 0.5, size * 0.52, PAL.soft, side > 0 ? "left" : "right");
    });
  }, 10);
}
// p1, p2 screen points. text sits at the middle, nudged by offset [dx, dy].
function dSpan(p1, p2, text, a, { color = PAL.accent, offset = [0, -34], size = 40, tick = 14, w = 2 } = {}) {
  if (a <= 0) return;
  const [x1, y1] = p1,
    [x2, y2] = p2,
    L = hypot(x2 - x1, y2 - y1) || 1,
    nx = -(y2 - y1) / L,
    ny = (x2 - x1) / L,
    e = out(a * 1.3),
    mx = (x1 + x2) / 2,
    my = (y1 + y2) / 2;
  _soft(() => {
    opacity(a * 4, () => line(x1 - nx * tick, y1 - ny * tick, x1 + nx * tick, y1 + ny * tick, color, w));
    // draw outward from the middle so both ends land together
    line(lerp(mx, x1, e), lerp(my, y1, e), lerp(mx, x2, e), lerp(my, y2, e), color, w);
    opacity((a - 0.6) * 4, () => line(x2 - nx * tick, y2 - ny * tick, x2 + nx * tick, y2 + ny * tick, color, w));
  }, 8);
  opacity((a - 0.45) * 2.2, () => {
    c.font = size + "px Serif";
    const tw = c.measureText(text).width + 34,
      tx = mx + offset[0],
      ty = my + offset[1];
    rect(tx - tw / 2, ty - size * 0.72, tw, size * 1.44, PAL.panel);
    label(text, tx, ty + 2, size, "Serif", PAL.ink, "center");
  });
}
function dFigure(x, y, value, unit, a, { size = 150, align = "center", color = PAL.ink, unitColor = PAL.accent, scrim = 0.32 } = {}) {
  if (a <= 0) return;
  if (scrim) dScrim(x - size * (align == "center" ? 2.6 : align == "right" ? 4.6 : 0.6), y - size * 1.1, size * 5.2, size * 2.6, a, scrim);
  opacity(a * 1.8, () =>
    _soft(() => {
      const r = _rise(a);
      label(value, x, y + r, size, "Serif", color, align);
      if (unit) tracked(unit, x, y + size * 0.64 + r, max(20, size * 0.2), unitColor, align, 0.28);
    }, 20),
  );
}
// items: [{ text, at, strike }] with times on the shot clock t (seconds).
// strike: time at which a line is drawn through the item.
function dLedger(items, x, y, t, { size = 44, gap = 1.45, color = PAL.ink, strikeColor = PAL.danger, ruleColor = PAL.rule, fadeAt = 1e9 } = {}) {
  const f = 1 - lin(t, fadeAt, fadeAt + 0.6);
  if (f <= 0) return;
  dScrim(x - W * 0.09, y - size * 2.2, W * 0.5, size * gap * items.length + size * 4, f * lin(t, items[0].at - 0.3, items[0].at + 0.4), 0.5);
  opacity(f, () =>
    _soft(() => {
      items.forEach((it, i) => {
        const a = lin(t, it.at, it.at + 0.55),
          yy = y + i * size * gap;
        if (a <= 0) return;
        opacity(a * 1.6, () => {
          circle(x, yy, 4, PAL.accent);
          label(it.text, x + 24 + (1 - out(a)) * 18, yy, size, "Serif", color);
          if (it.strike != null && t > it.strike) {
            c.font = size + "px Serif";
            const tw = c.measureText(it.text).width,
              s = out(lin(t, it.strike, it.strike + 0.45));
            line(x + 18, yy + 2, x + 24 + (tw + 12) * s, yy - 1, strikeColor, 3);
          }
        });
        if (i < items.length - 1) dRule(x, yy + size * gap * 0.5, x + 380, yy + size * gap * 0.5, a * 0.6, ruleColor + "55", 1);
      });
    }),
  );
}
function dQuote(text, who, a, { y = H * 0.46, size = vertical ? 64 : 76, width = W * 0.74 } = {}) {
  if (a <= 0) return;
  opacity(a * 1.6, () =>
    _soft(() => {
      const r = _rise(a);
      label("\u201C", W / 2, y - size * 1.25 + r, size * 1.6, "Serif", PAL.accent, "center");
      textFit(text, W / 2, y + r, size, width, PAL.ink, "SerifItalic", "center");
      opacity((a - 0.4) * 2, () => {
        dRule(W / 2 - 40, y + size * 0.95, W / 2 + 40, y + size * 0.95, a, PAL.accent, 1.6);
        tracked(who, W / 2, y + size * 1.45, vertical ? 24 : 22, PAL.soft, "center");
      });
    }, 22),
  );
}
// Kings-and-Generals style movement arrow. points: screen [[x,y],...].
function dArrow(points, a, { color = PAL.accent, width = 18, head = 2.4, outline = "#0006" } = {}) {
  if (a <= 0 || points.length < 2) return;
  const seg = [];
  let L = 0;
  for (let i = 1; i < points.length; i++) {
    const l = hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]);
    seg.push(l);
    L += l;
  }
  const want = L * out(a);
  const pts = [points[0]];
  let acc = 0;
  for (let i = 1; i < points.length; i++) {
    if (acc + seg[i - 1] >= want) {
      const f = (want - acc) / seg[i - 1];
      pts.push([lerp(points[i - 1][0], points[i][0], f), lerp(points[i - 1][1], points[i][1], f)]);
      break;
    }
    pts.push(points[i]);
    acc += seg[i - 1];
  }
  if (pts.length < 2) return;
  const [ax, ay] = pts[pts.length - 2],
    [bx, by] = pts[pts.length - 1],
    ang = Math.atan2(by - ay, bx - ax),
    hw = width * head;
  const body = (w, co) => {
    c.beginPath();
    pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
    c.strokeStyle = co;
    c.lineWidth = w;
    c.lineCap = "round";
    c.lineJoin = "round";
    c.stroke();
  };
  const tip = (grow, co) => {
    c.beginPath();
    c.moveTo(bx + cos(ang) * (hw + grow), by + sin(ang) * (hw + grow));
    c.lineTo(bx + cos(ang + 2.4) * (hw + grow), by + sin(ang + 2.4) * (hw + grow));
    c.lineTo(bx + cos(ang - 2.4) * (hw + grow), by + sin(ang - 2.4) * (hw + grow));
    c.closePath();
    c.fillStyle = co;
    c.fill();
  };
  c.save();
  body(width + 6, outline);
  tip(4, outline);
  c.globalAlpha *= 0.92;
  body(width, color);
  tip(0, color);
  c.restore();
}
