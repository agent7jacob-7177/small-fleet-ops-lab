// The same local pages in every setup. Each page builds its text with JavaScript from a JSON file.
// node speed.js --site DIR --chrome BIN --lightpanda BIN --out speed.json [--pages 300 --repeats 5]
const fs = require('fs');
const http = require('http');
const path = require('path');
const { start, args } = require('./lib');

const a = args();
const PAGES = Number(a.pages || 300);
const REPEATS = Number(a.repeats || 5);
const site = path.resolve(a.site);
const files = fs.readdirSync(site).filter((f) => /^[0-9a-f]{8}\.html$/.test(f)).sort().slice(0, PAGES);
const want = (f) => JSON.parse(fs.readFileSync(path.join(site, f.replace('.html', '.json')))).amiibo.name;

const server = http.createServer((req, res) => {
  const p = path.join(site, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!p.startsWith(site) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  const type = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' }[path.extname(p)];
  res.writeHead(200, { 'content-type': type || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

async function run(setup, workers, base) {
  const b = await start(setup, a);
  const queue = [...files];
  let ok = 0;
  const bad = [];
  const cpu0 = b.usage.cpuS();
  const t0 = performance.now();
  // Chrome gets its fastest setup: one connection and ordinary tabs in one profile. A connection per worker makes
  // the test program the slow part, and a separate profile per tab made Chrome over four times slower.
  // Lightpanda holds one context per connection, so there each worker has its own connection and profile.
  const shared = setup.startsWith('chrome') ? await b.connect() : null;
  await Promise.all(Array.from({ length: workers }, async () => {
    const browser = shared || await b.connect();
    const ctx = shared ? shared.defaultBrowserContext() : await browser.createBrowserContext();
    const page = await ctx.newPage();
    for (let f; (f = queue.shift());) {
      const name = want(f);
      try {
        await page.goto(`${base}/${f}`, { waitUntil: 'load', timeout: 30000 });
        await page.waitForFunction((n) => document.querySelector('#name').textContent === n, { timeout: 10000, polling: 10 }, name);
        ok++;
      } catch (e) { bad.push(`${f}: ${String(e.message).slice(0, 120)}`); }
    }
    if (!shared) { await ctx.close().catch(() => {}); await browser.disconnect(); }
  }));
  if (shared) await shared.disconnect();
  const s = (performance.now() - t0) / 1000;
  const r = { setup, version: b.version, workers, pages: files.length, ok, bad: bad.slice(0, 5), seconds: +s.toFixed(2),
    peak_mb: Math.round(b.usage.peakMb), cpu_s: +(b.usage.cpuS() - cpu0).toFixed(2), start_ms: Math.round(b.startMs) };
  await b.stop();
  return r;
}

server.listen(0, '127.0.0.1', async () => {
  const base = `http://127.0.0.1:${server.address().port}`;
  const setups = (a.setups || 'chrome,chrome-lean,lightpanda').split(',');
  const out = [];
  for (let rep = 0; rep <= REPEATS; rep++) { // round 0 is the warm-up and is not kept
    for (const workers of (a.workers || '1,8').split(',').map(Number)) {
      for (let i = 0; i < setups.length; i++) { // the order rotates each round
        const r = { rep, ...await run(setups[(i + rep) % setups.length], workers, base) };
        console.log(JSON.stringify(r));
        if (rep) out.push(r);
        fs.writeFileSync(a.out, JSON.stringify(out, null, 1));
      }
    }
  }
  server.close();
  process.exit(0);
});
