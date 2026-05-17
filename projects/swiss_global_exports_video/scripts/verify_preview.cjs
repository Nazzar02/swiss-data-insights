const fs = require("fs");
const http = require("http");
const path = require("path");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const outDir = path.join(root, "exports", "verification");
const port = 3031;
const url = `http://127.0.0.1:${port}/`;

function contentType(filePath) {
  if (filePath.endsWith(".html")) return "text/html";
  if (filePath.endsWith(".css")) return "text/css";
  if (filePath.endsWith(".js")) return "application/javascript";
  if (filePath.endsWith(".json") || filePath.endsWith(".geojson")) return "application/json";
  if (filePath.endsWith(".csv")) return "text/csv";
  if (filePath.endsWith(".png")) return "image/png";
  return "application/octet-stream";
}

function startServer() {
  const server = http.createServer((req, res) => {
    const requestPath = decodeURIComponent(new URL(req.url, `http://127.0.0.1:${port}`).pathname);
    let filePath = path.normalize(path.join(root, requestPath === "/" ? "index.html" : requestPath));
    if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
      filePath = path.join(filePath, "index.html");
    }
    if (!filePath.startsWith(root) || !fs.existsSync(filePath)) {
      res.writeHead(404);
      res.end("Not found");
      return;
    }
    res.writeHead(200, { "Content-Type": contentType(filePath) });
    fs.createReadStream(filePath).pipe(res);
  });
  return new Promise((resolve) => server.listen(port, "127.0.0.1", () => resolve(server)));
}

async function main() {
  fs.mkdirSync(outDir, { recursive: true });
  const server = await startServer();
  const browser = await chromium.launch({
    headless: true,
    executablePath: "C:/Users/enzoc/AppData/Local/ms-playwright/chromium-1223/chrome-win64/chrome.exe",
  });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on("console", (msg) => {
    if (
      msg.type() === "error" &&
      !msg.text().includes("favicon") &&
      !msg.text().includes("Failed to load resource")
    ) {
      errors.push(msg.text());
    }
  });
  page.on("pageerror", (err) => errors.push(err.message));
  page.on("requestfailed", (req) => {
    if (!req.url().includes("favicon")) errors.push(`request failed: ${req.url()} ${req.failure()?.errorText}`);
  });
  await page.goto(url, { waitUntil: "networkidle" });
  try {
    await page.waitForFunction(() => document.querySelectorAll("#mapSvg path.country").length > 100, null, {
      timeout: 30000,
    });
  } catch (err) {
    const state = await page.evaluate(() => ({
      countries: document.querySelectorAll("#mapSvg path.country").length,
      body: document.body.innerText.slice(0, 500),
      timeline: Boolean(window.__timelines && window.__timelines["swiss-global-exports"]),
      hasGsap: Boolean(window.gsap),
    }));
    throw new Error(`${err.message}\nState: ${JSON.stringify(state)}\nErrors: ${errors.join("\n")}`);
  }
  const counts = await page.evaluate(() => ({
    countries: document.querySelectorAll(".country").length,
    flows: document.querySelectorAll(".flow").length,
    labels: document.querySelectorAll(".partner-label").length,
    timeline: Boolean(window.__timelines && window.__timelines["swiss-global-exports"]),
  }));
  const timestamps = [2, 6, 9, 12, 20, 22, 27, 33];
  for (const second of timestamps) {
    await page.evaluate((time) => {
      const tl = window.__timelines && window.__timelines["swiss-global-exports"];
      if (!tl) throw new Error("HyperFrames timeline was not registered");
      tl.time(time, false);
    }, second);
    await page.screenshot({ path: path.join(outDir, `frame-${String(second).padStart(2, "0")}s.png`), fullPage: false });
  }
  if (errors.length) {
    throw new Error(`Browser errors:\n${errors.join("\n")}`);
  }
  if (!counts.timeline || counts.countries < 100 || counts.flows !== 15) {
    throw new Error(`Unexpected render counts: ${JSON.stringify(counts)}`);
  }
  console.log(JSON.stringify(counts, null, 2));
  server.close();
  await Promise.race([
    browser.close().catch(() => undefined),
    new Promise((resolve) => setTimeout(resolve, 1500)),
  ]);
  process.exit(0);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
