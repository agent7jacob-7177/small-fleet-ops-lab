// Single browser skills an agent needs, on public practice pages.
// The checks were tuned on Chrome only and committed before Lightpanda ran.
// node features.js --chrome BIN --lightpanda BIN --out features.json [--repeats 3 --setups chrome,lightpanda,lightpanda-all]
const fs = require('fs');
const os = require('os');
const path = require('path');
const { start, sleep, args } = require('./lib');

const T = 'https://the-internet.herokuapp.com';
const text = (p) => p.evaluate(() => document.body.innerText);
const has = async (p, re, ms = 8000) => {
  for (const end = performance.now() + ms; performance.now() < end; await sleep(100)) if (re.test(await text(p).catch(() => ''))) return true;
  return false;
};
// The picture is saved and judged by eye.
const shot = async (p, name, dir) => {
  const f = path.join(dir, name);
  await p.screenshot({ path: f });
  return fs.statSync(f).size;
};

const FEATURES = {
  'login form': async (p) => {
    await p.goto(`${T}/login`); await p.type('#username', 'tomsmith'); await p.type('#password', 'SuperSecretPassword!');
    await p.click('button[type=submit]'); return has(p, /secure area/i);
  },
  'dropdown': async (p) => {
    await p.goto(`${T}/dropdown`); await p.select('#dropdown', '2');
    return await p.$eval('#dropdown', (e) => e.selectedOptions[0].textContent) === 'Option 2';
  },
  'hover menu': async (p) => {
    await p.goto(`${T}/hovers`); await p.hover('.figure img');
    return p.$eval('.figcaption', (e) => getComputedStyle(e).display !== 'none');
  },
  'alert box': async (p) => {
    let msg = ''; p.on('dialog', async (d) => { msg = d.message(); await d.accept(); });
    await p.goto(`${T}/javascript_alerts`); await p.click('button[onclick="jsConfirm()"]');
    return await has(p, /You clicked: Ok/) && /JS Confirm/.test(msg);
  },
  'page in a frame': async (p) => {
    await p.goto(`${T}/nested_frames`); await sleep(1500);
    for (const f of p.frames()) if (/MIDDLE/.test(await f.evaluate(() => document.body?.innerText || '').catch(() => ''))) return true;
    return false;
  },
  'new tab': async (p, { ctx }) => {
    await p.goto(`${T}/windows`); await p.click('a[href="/windows/new"]');
    for (let i = 0; i < 50; i++) {
      for (const q of await ctx.pages()) if (/windows\/new/.test(q.url()) && /New Window/.test(await text(q).catch(() => ''))) return true;
      await sleep(100);
    }
    return false;
  },
  'file upload': async (p, { dir }) => {
    const f = path.join(dir, 'hello.txt'); fs.writeFileSync(f, 'hello');
    await p.goto(`${T}/upload`); const i = await p.$('#file-upload'); await i.uploadFile(f);
    await p.click('#file-submit'); return await has(p, /File Uploaded!/) && has(p, /hello\.txt/);
  },
  'endless scroll': async (p) => {
    await p.goto(`${T}/infinite_scroll`); await sleep(1000);
    const n = () => p.$$eval('.jscroll-added', (e) => e.length);
    const a = await n();
    for (let i = 0; i < 6; i++) { await p.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight)); await sleep(700); }
    return await n() > a;
  },
  'shadow DOM': async (p) => {
    await p.goto(`${T}/shadowdom`);
    return p.$eval('my-paragraph', (e) => !!e.shadowRoot && /My default text/.test(e.shadowRoot.textContent));
  },
  'drag and drop': async (p) => {
    await p.goto(`${T}/drag_and_drop`);
    const c = async (s) => { const b = await (await p.$(s)).boundingBox(); return [b.x + b.width / 2, b.y + b.height / 2]; };
    const [ax, ay] = await c('#column-a'); const [bx, by] = await c('#column-b');
    await p.mouse.move(ax, ay); await p.mouse.down(); await p.mouse.move(bx, by, { steps: 10 }); await p.mouse.up(); await sleep(500);
    return await p.$eval('#column-a header', (e) => e.textContent) === 'B';
  },
  'draw on a canvas': async (p) => {
    await p.goto('data:text/html,<canvas id=c width=50 height=50></canvas>');
    return p.evaluate(() => { const x = document.querySelector('#c').getContext('2d'); x.fillStyle = 'rgb(200,30,30)'; x.fillRect(0, 0, 50, 50);
      return x.getImageData(10, 10, 1, 1).data[0] === 200; });
  },
  'screenshot': async (p, { dir, setup }) => { // pass = a real picture; decided by eye on the saved file, see README
    await p.goto('https://en.wikipedia.org/wiki/Raspberry_Pi'); await sleep(1500);
    return `${await shot(p, `${setup}.png`, dir)} bytes`;
  },
};

(async () => {
  const a = args();
  const out = [];
  const keep = path.resolve(path.dirname(a.out), 'shots'); fs.mkdirSync(keep, { recursive: true });
  for (let rep = 1; rep <= Number(a.repeats || 3); rep++) {
    for (const [name, f] of Object.entries(FEATURES)) {
      for (const setup of (a.setups || 'chrome,lightpanda,lightpanda-all').split(',')) {
        const b = await start(setup, a);
        const r = { rep, setup, name };
        let br;
        try {
          br = await b.connect(); const ctx = await br.createBrowserContext(); const p = await ctx.newPage();
          const dir = name === 'screenshot' ? keep : fs.mkdtempSync(path.join(a.tmp || os.tmpdir(), 'lpfeat-'));
          r.result = await Promise.race([f(p, { ctx, dir, setup }), sleep(45000).then(() => { throw new Error('45 s limit'); })]);
        } catch (e) { r.result = false; r.error = String(e.message).slice(0, 200); }
        if (!b.alive()) r.crash = true;
        if (br) await Promise.race([Promise.resolve(br.disconnect()).catch(() => {}), sleep(2000)]);
        await b.stop();
        out.push(r); console.log(rep, setup.padEnd(15), name.padEnd(18), r.result, r.error || '');
        fs.writeFileSync(a.out, JSON.stringify(out, null, 1));
      }
    }
  }
  process.exit(0);
})();
process.on('unhandledRejection', () => {});
