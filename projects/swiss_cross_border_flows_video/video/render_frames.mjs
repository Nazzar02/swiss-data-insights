import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, "..");
const outDir = path.join(root, "exports", "frames_tmp");
const posterPath = path.join(root, "exports", "poster.png");
const fps = Number(process.env.FPS || 24);
const duration = Number(process.env.DURATION || 30);
const port = Number(process.env.PORT || 3037);
const chromePath = process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe";

const types = {
  ".html": "text/html",
  ".css": "text/css",
  ".js": "text/javascript",
  ".json": "application/json",
  ".csv": "text/csv",
  ".geojson": "application/geo+json",
};

function serveFile(req, res) {
  const urlPath = decodeURIComponent(req.url.split("?")[0]);
  if (urlPath === "/favicon.ico") {
    res.writeHead(204);
    res.end();
    return;
  }
  const filePath = path.join(root, urlPath === "/" ? "video/index.html" : urlPath.slice(1));
  if (!filePath.startsWith(root) || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
    res.writeHead(404);
    res.end("not found");
    return;
  }
  res.writeHead(200, { "Content-Type": types[path.extname(filePath).toLowerCase()] || "application/octet-stream" });
  fs.createReadStream(filePath).pipe(res);
}

fs.rmSync(outDir, { recursive: true, force: true });
fs.mkdirSync(outDir, { recursive: true });

const server = http.createServer(serveFile);
await new Promise((resolve) => server.listen(port, resolve));

const browser = await chromium.launch({ headless: true, executablePath: chromePath });
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
const diagnostics = [];
page.on("console", (message) => diagnostics.push(`${message.type()}: ${message.text()}`));
page.on("pageerror", (error) => diagnostics.push(`pageerror: ${error.message}`));
page.on("requestfailed", (request) => diagnostics.push(`requestfailed: ${request.url()} ${request.failure()?.errorText}`));
await page.goto(`http://127.0.0.1:${port}/video/index.html`, { waitUntil: "load", timeout: 30000 });
await page.waitForFunction(() => Boolean(window.__timelines && window.__timelines["swiss-cross-border-flows"]), null, {
  timeout: 45000,
}).catch(async (error) => {
  const state = await page.evaluate(() => ({
    hasGsap: !!window.gsap,
    hasTimelines: !!window.__timelines,
    timelineKeys: Object.keys(window.__timelines || {}),
    scripts: [...document.scripts].map((script) => script.src),
  }));
  throw new Error(`${error.message}\n${JSON.stringify({ state, diagnostics }, null, 2)}`);
});

async function seek(seconds) {
  await page.evaluate((time) => {
    window.__timelines["swiss-cross-border-flows"].time(time, false);
  }, seconds);
}

await seek(5.6);
await page.screenshot({ path: posterPath, clip: { x: 0, y: 0, width: 1080, height: 1350 } });

const totalFrames = Math.round(duration * fps);
for (let frame = 0; frame < totalFrames; frame += 1) {
  await seek(frame / fps);
  const name = `frame_${String(frame).padStart(5, "0")}.png`;
  await page.screenshot({ path: path.join(outDir, name), clip: { x: 0, y: 0, width: 1080, height: 1350 } });
  if (frame % fps === 0) console.log(`Captured ${frame}/${totalFrames}`);
}

await browser.close();
server.close();
console.log(`Frames: ${outDir}`);
console.log(`Poster: ${posterPath}`);
