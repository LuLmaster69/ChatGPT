// Optional helpers. Everything is addressed by frame time, including imported footage.
const Workshop = (() => {
  function local(x, y, scale, radians, fn) {
    c.save();
    try {
      c.translate(x, y);
      c.rotate(radians);
      c.scale(scale, scale);
      fn();
    } finally {
      c.restore();
    }
  }
  function gradient(x, y, X, Y, colors) {
    const g = c.createLinearGradient(x, y, X, Y);
    colors.forEach((item, i) =>
      Array.isArray(item)
        ? g.addColorStop(...item)
        : g.addColorStop(i / (colors.length - 1), item),
    );
    return g;
  }
  function shape(points, fill, stroke, width = 2) {
    const p = typeof points === "string" ? new Path2D(points) : new Path2D();
    if (Array.isArray(points)) {
      for (const [i, xy] of points.entries())
        i ? p.lineTo(...xy) : p.moveTo(...xy);
      if (fill) p.closePath();
    }
    if (fill) {
      c.fillStyle = fill;
      c.fill(p);
    }
    if (stroke) {
      c.lineWidth = width;
      c.strokeStyle = stroke;
      c.stroke(p);
    }
    return p;
  }
  function fit(im, x, y, w, h, how = "cover", ax = 0.5, ay = 0.5) {
    const scale = (how === "contain" ? min : max)(w / im.width, h / im.height);
    c.save();
    c.beginPath();
    c.rect(x, y, w, h);
    c.clip();
    c.drawImage(
      im,
      x + (w - im.width * scale) * sat(ax),
      y + (h - im.height * scale) * sat(ay),
      im.width * scale,
      im.height * scale,
    );
    c.restore();
  }
  function paragraph(
    str,
    {
      x = W * 0.5,
      y = H * 0.5,
      maxWidth = W * 0.82,
      size = 64,
      floorSize = 42,
      leading = 1.28,
      font = "Book",
      color = paper,
      align = "center",
    } = {},
  ) {
    // The author chooses line breaks. Refuse silent shrinkage into illegibility.
    const lines = str.split("\n");
    c.save();
    c.font = size + "px " + font;
    const widest = max(1, ...lines.map((l) => c.measureText(l).width));
    const actual = min(size, (maxWidth * size) / widest);
    if (actual < floorSize) {
      c.restore();
      throw Error("Shorten or break this line: " + str);
    }
    lines.forEach((l, i) =>
      label(
        l,
        x,
        y + (i - (lines.length - 1) / 2) * actual * leading,
        actual,
        font,
        color,
        align,
      ),
    );
    c.restore();
    return actual;
  }
  function reveal(t, start, arrival, holdEnd, end) {
    if (!(start < arrival && arrival <= holdEnd && holdEnd < end))
      throw Error("Check the four reveal times");
    return S(t, start, arrival) * (1 - S(t, holdEnd, end));
  }
  function random(i, seed = 1) {
    const n = sin((i + seed * 92.77) * 76.883) * 9741.349;
    return n - floor(n);
  }
  const manifests = new Map(),
    frames = new Map();
  async function plate(
    id,
    seconds,
    {
      x = 0,
      y = 0,
      width = W,
      height = H,
      mode = "cover",
      fx = 0.5,
      fy = 0.5,
      hold = false,
    } = {},
  ) {
    if (!/^[a-z0-9-]+$/.test(id) || !(seconds >= 0))
      throw Error("Bad plate name or clock");
    const dir = "/assets/" + id + "/";
    if (!manifests.has(id)) {
      const response = await fetch(dir + "plate.json");
      if (!response.ok) throw Error("Missing plate " + id);
      manifests.set(id, await response.json());
    }
    const meta = manifests.get(id);
    let index = floor(seconds * meta.fps + 1e-6);
    if (index >= meta.count && !hold)
      throw Error("Footage ends before this cut: " + id);
    index = min(index, meta.count - 1);
    const src = dir + String(index).padStart(6, "0") + ".jpg";
    if (!frames.has(src)) {
      let im = new Image();
      im.src = src;
      await im.decode();
      if (frames.size >= 5) frames.delete(frames.keys().next().value);
      frames.set(src, im);
    }
    fit(frames.get(src), x, y, width, height, mode, fx, fy);
  }
  return { local, gradient, shape, fit, paragraph, reveal, random, plate };
})();
