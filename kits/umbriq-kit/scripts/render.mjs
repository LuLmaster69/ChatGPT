// Capture one frame per timeline tick. Never run the movie on the browser's wall clock.
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const [project, mode, folder, range] = process.argv.slice(2);
const env = { ...process.env };
const onlyCanvas =
  project === "--doctor"
    ? mode === "canvas"
    : /^[a-z0-9][a-z0-9-]*$/.test(project) &&
      !!JSON.parse(
        fs.readFileSync(
          path.join(root, "projects", project, "film.json"),
          "utf8",
        ),
      ).canvasOnly;

delete env.OPENROUTER_API_KEY;
async function launch() {
  const software = process.env.OTM_BROWSER === "software";
  if (!software) {
    for (const p of [
      process.env.CHROME_PATH,
      "/usr/bin/chromium",
      "/usr/bin/google-chrome",
      "/usr/bin/chromium-browser",
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
      "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
      "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
      "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    ]) {
      if (!p || !fs.existsSync(p)) continue;
      let b;
      try {
        b = await puppeteer.launch({
          executablePath: p,
          env,
          headless: true,
          protocolTimeout: 150000,
          // OTM_GPU=1 asks Chrome for the graphics card (ANGLE on Direct3D 11 on Windows) instead of SwiftShader.
          args: process.env.OTM_GPU
            ? ["--enable-webgl", "--ignore-gpu-blocklist", "--enable-gpu", "--enable-gpu-rasterization",
               process.platform === "win32" ? "--use-angle=d3d11" : "--use-angle=default",
               "--disable-background-timer-throttling"]
            : ["--enable-webgl", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"],
        });
        const pg = await b.newPage();
        if (
          !onlyCanvas &&
          !(await pg.evaluate(
            () => !!document.createElement("canvas").getContext("webgl"),
          ))
        )
          throw Error("No WebGL");
        await pg.close();
        console.log("Browser:", p);
        return b;
      } catch (e) {
        if (b) await b.close();
        console.warn("Browser unusable:", p, e.message.split("\n")[0]);
      }
    }
  }
  if (process.platform !== "linux" || process.arch !== "x64")
    throw Error("Set CHROME_PATH to a working Chrome or Chromium with WebGL.");
  const { default: chrome } = await import("@sparticuz/chromium");
  console.log("Browser: Linux x64 headless shell + SwiftShader");
  return puppeteer.launch({
    executablePath: await chrome.executablePath(),
    env,
    headless: "shell",
    protocolTimeout: 180000,
    args: [
      ...chrome.args,
      "--disable-accelerated-2d-canvas",
      "--disable-gpu-compositing",
      "--disable-background-timer-throttling",
    ],
  });
}
const browser = await launch();
const mime = {
  ".js": "text/javascript",
  ".html": "text/html",
  ".css": "text/css",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".png": "image/png",
  ".ttf": "font/ttf",
  ".woff2": "font/woff2",
  ".json": "application/json",
  ".bin": "application/octet-stream",
  ".glb": "model/gltf-binary",
  ".svg": "image/svg+xml",
};
let server;
try {
  const pg = await browser.newPage();
  if (project === "--doctor") {
    const gpu = await pg.evaluate((skip) => {
      if (skip) {
        if (!document.createElement("canvas").getContext("2d"))
          throw Error("Canvas unavailable");
        return ["Canvas 2D"];
      }
      const g = document.createElement("canvas").getContext("webgl");
      if (!g) throw Error("WebGL unavailable");
      const info = g.getExtension("WEBGL_debug_renderer_info");
      return [g.getParameter(g.VERSION), g.getParameter(g.MAX_TEXTURE_SIZE),
        info ? g.getParameter(info.UNMASKED_RENDERER_WEBGL) : "renderer hidden"];
    }, onlyCanvas);
    console.log(await browser.version(), gpu.slice(0, 2).join(" / texture limit "));
    if (gpu[2]) console.log("Renderer:", gpu[2],
      /swiftshader|llvmpipe|software/i.test(gpu[2]) ? "(SOFTWARE: the graphics card is not in use)" : "(graphics card)");
  } else {
    if (!/^[a-z0-9][a-z0-9-]*$/.test(project)) throw Error("Invalid project");
    const src = path.join(root, "projects", project),
      lib = path.join(root, "system");
    const cfg = JSON.parse(
      fs.readFileSync(path.join(src, "film.json"), "utf8"),
    );
    // The 3D pass can render smaller than the 1920x1080 design space; text stays sharp.
    // Test stills default to 40% (OTM_AUDIT_SCALE=1 for full size). OTM_RENDER_SCALE sets it for every frame,
    // which suits small draft deliveries (0.5 is plenty at 480p; keep 1 for the 1080p default).
    if (process.env.OTM_RENDER_SCALE) cfg.renderScale = parseFloat(process.env.OTM_RENDER_SCALE) || 1;
    if (mode === "audit") cfg.renderScale = parseFloat(process.env.OTM_AUDIT_SCALE || "0.4") || 0.4;
    const dest = path.resolve(folder);
    fs.mkdirSync(dest, { recursive: true });
    const full = cfg.html === true;
    const [w, h] = cfg.layout === "vertical" ? [1080, 1920] : [1920, 1080];
    // Allow only local engine files, this project's visuals and artwork.
    server = http.createServer((req, res) => {
      try {
        const url = decodeURIComponent(req.url.split("?")[0]);
        if (url === "/favicon.ico") {
          res.writeHead(204);
          res.end();
          return;
        }
        const engine = url.startsWith("/system/");
        if (!engine && !/^\/(scene\.js|scene\.html|assets\/[^/].*)$/.test(url))
          throw Error();
        const base = engine ? lib : src;
        const fp = fs.realpathSync(path.join(base, url.slice(engine ? 8 : 1)));
        const type = mime[path.extname(fp).toLowerCase()];
        if (
          req.method !== "GET" ||
          !fp.startsWith(fs.realpathSync(base) + path.sep) ||
          !type ||
          !fs.statSync(fp).isFile()
        )
          throw Error();
        res.writeHead(200, {
          "Content-Type": type,
          "Cache-Control": "no-store",
          "Content-Security-Policy":
            "default-src 'self'; script-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; frame-src 'none'",
        });
        fs.createReadStream(fp).pipe(res);
      } catch {
        res.writeHead(404);
        res.end();
      }
    });
    await new Promise((resolve, reject) =>
      server.once("error", reject).listen(0, "127.0.0.1", resolve),
    );
    const host = "http://127.0.0.1:" + server.address().port;
    const errors = [];
    pg.on("requestfailed", (r) =>
      errors.push(r.url() + " " + r.failure()?.errorText),
    );
    pg.on("pageerror", (e) => errors.push(e.message));
    pg.on("response", (r) => {
      if (r.status() >= 400) errors.push(r.status() + " " + r.url());
    });
    pg.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text().slice(0, 500));
    });
    await pg.setViewport({ width: w, height: h, deviceScaleFactor: 1 });
    await pg.evaluateOnNewDocument((f) => {
      window.FILM = f;
    }, cfg);
    await pg.goto(host + (full ? "/scene.html" : "/system/scene.html"));
    const check = () => {
      if (errors.length) throw Error(errors.join("\n"));
    };
    check();
    await pg.evaluate(async () => {
      await (window.ready || window.__ASSETS_READY);
      await document.fonts.ready;
      if (typeof window.renderAtTime !== "function")
        throw Error("Missing window.renderAtTime(t)");
    });
    check();
    const total = Math.round(cfg.duration * cfg.fps);
    const [lo, hi] = range.includes(":")
      ? range.split(":").map(Number)
      : [0, total];
    const numbers =
      mode === "audit"
        ? JSON.parse(range)
        : Array.from({ length: hi - lo }, (_, k) => k + lo);
    const start = Date.now();
    let count = 0;
    for (const i of numbers) {
      const target = path.join(dest, String(i).padStart(6, "0") + ".jpg");
      if (
        mode !== "audit" &&
        fs.existsSync(target) &&
        fs.statSync(target).size > 256
      )
        continue;
      const data = await pg.evaluate(
        async (t, dom) => {
          await window.renderAtTime(t);
          if (dom) return null;
          const frame = document.getElementById("C");
          if (frame.width !== innerWidth || frame.height !== innerHeight)
            throw Error("Canvas size mismatch");
          return frame.toDataURL("image/jpeg", 0.956).split(",")[1];
        },
        i / cfg.fps,
        full,
      );
      check();
      const buffer = full
        ? await pg.screenshot({ type: "jpeg", quality: 96 })
        : Buffer.from(data, "base64");
      fs.writeFileSync(target + ".part", buffer);
      fs.renameSync(target + ".part", target);
      if (++count % 60 === 0)
        console.log(
          "Frame",
          i + 1,
          "/",
          total,
          Math.round((Date.now() - start) / 1000) + "s",
        );
    }
    console.log(count, "new frames,", numbers.length - count, "reused.");
  }
} finally {
  if (server) {
    server.close();
    server.closeAllConnections();
  }
  await browser.close();
}
