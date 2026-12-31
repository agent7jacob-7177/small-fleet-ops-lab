// Start one browser, measure it, stop it. The same Puppeteer code drives every setup.
const { spawn } = require('child_process');
const fs = require('fs');
const net = require('net');
const os = require('os');
const path = require('path');
const puppeteer = require('puppeteer-core');

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function args() {
  const out = {};
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i += 2) out[a[i].replace(/^--/, '')] = a[i + 1];
  return out;
}

function freePort() {
  return new Promise((resolve) => {
    const s = net.createServer().listen(0, '127.0.0.1', () => {
      const p = s.address().port;
      s.close(() => resolve(p));
    });
  });
}

// setups: chrome      = full Chromium, --headless=new, defaults
//         chrome-lean = the same without images
//         lightpanda  = defaults
//         lightpanda-all = also loads iframes, workers and stylesheets
async function start(setup, bins) {
  const port = await freePort();
  if (bins.tmp) fs.mkdirSync(bins.tmp, { recursive: true });
  const dir = fs.mkdtempSync(path.join(bins.tmp || os.tmpdir(), 'lpbench-'));  // the Chromium snap can only write below ~/snap/chromium/common
  const common = [`--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, '--no-first-run',
    '--no-default-browser-check', '--window-size=1280,900',
    // from Puppeteer's own defaults: without them Chrome slows down every tab that is not in front
    '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding',
    '--disable-extensions', '--disable-component-extensions-with-background-pages', '--disable-background-networking',
    '--disable-dev-shm-usage', '--disable-sync', 'about:blank'];
  const lp = ['serve', '--host', '127.0.0.1', '--port', String(port)];
  const cmd = {
    chrome: [bins.chrome, ['--headless=new', ...common]],
    'chrome-lean': [bins.chrome, ['--headless=new', '--blink-settings=imagesEnabled=false', ...common]],
    lightpanda: [bins.lightpanda, lp],
    'lightpanda-all': [bins.lightpanda, [...lp, '--load-resources', 'iframe', '--load-resources', 'worker',
      '--load-resources', 'stylesheet']],
  }[setup];
  const t0 = performance.now();
  const log = fs.openSync(path.join(dir, 'stderr.log'), 'w');
  const proc = spawn(cmd[0], cmd[1], {
    stdio: ['ignore', 'ignore', log],
    env: { ...process.env, LIGHTPANDA_DISABLE_TELEMETRY: 'true' },
  });
  let dead = false;
  proc.on('exit', () => { dead = true; });
  let version;
  for (;;) {
    if (dead) throw new Error(`${setup} exited: ${fs.readFileSync(path.join(dir, 'stderr.log'), 'utf8').slice(-400)}`);
    try {
      version = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
      break;
    } catch { await sleep(10); }
    if (performance.now() - t0 > 20000) throw new Error(`${setup} not ready`);
  }
  const startMs = performance.now() - t0;
  const usage = watch(proc.pid);
  return {
    setup, port, startMs, usage, version: version.Browser,
    alive: () => !dead,
    connect: () => puppeteer.connect({ browserWSEndpoint: version.webSocketDebuggerUrl, defaultViewport: null, protocolTimeout: 60000 }),
    stop: async () => {
      usage.stop();
      if (!dead) proc.kill('SIGTERM');
      for (let i = 0; i < 50 && !dead; i++) await sleep(100);
      if (!dead) proc.kill('SIGKILL');
      await sleep(200);
      fs.rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
    },
  };
}

function tree(root) {
  const kids = {};
  for (const d of fs.readdirSync('/proc')) {
    if (!/^\d+$/.test(d)) continue;
    try {
      const s = fs.readFileSync(`/proc/${d}/stat`, 'utf8');
      const ppid = s.slice(s.lastIndexOf(')') + 2).split(' ')[1];
      (kids[ppid] ||= []).push(d);
    } catch { /* gone */ }
  }
  const out = [String(root)];
  for (let i = 0; i < out.length; i++) out.push(...(kids[out[i]] || []));
  return out;
}

// Memory is PSS over the whole process tree: shared pages are counted once, so Chrome's
// many processes are not punished for sharing code.
function watch(pid) {
  const cpu = {};
  const u = { peakMb: 0 };
  const sample = () => {
    let kb = 0;
    for (const p of tree(pid)) {
      try {
        kb += Number(/^Pss:\s+(\d+)/m.exec(fs.readFileSync(`/proc/${p}/smaps_rollup`, 'utf8'))?.[1] || 0);
        const s = fs.readFileSync(`/proc/${p}/stat`, 'utf8');
        const f = s.slice(s.lastIndexOf(')') + 2).split(' ');
        cpu[p] = (Number(f[11]) + Number(f[12])) / 100;
      } catch { /* gone */ }
    }
    u.peakMb = Math.max(u.peakMb, kb / 1024);
  };
  sample();
  const t = setInterval(sample, 100);
  u.cpuS = () => { sample(); return Object.values(cpu).reduce((a, b) => a + b, 0); };
  u.stop = () => clearInterval(t);
  return u;
}

module.exports = { start, sleep, args };
