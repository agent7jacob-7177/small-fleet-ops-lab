// Real websites: does the content a reader came for arrive?
// The checks in SITES were tuned on Chrome only and committed before Lightpanda ran.
// node sites.js --chrome BIN --lightpanda BIN --out sites.json [--repeats 3 --setups a,b --only id,id --until text]
const fs = require('fs');
const { start, sleep, args } = require('./lib');

const visible = (sel) => `!!document.querySelector(${JSON.stringify(sel)})`;
const type = async (page, sel, text) => { await page.waitForSelector(sel, { timeout: 15000 }); await sleep(500); await page.type(sel, text); };
const click = async (page, sel) => { await page.waitForSelector(sel, { timeout: 15000 }); await sleep(500); await page.click(sel); };

// want: every pattern must be in the visible text (innerText). act: steps after the page has loaded.
const SITES = [
  // mostly server-made pages
  { id: 'wikipedia', kind: 'plain', url: 'https://en.wikipedia.org/wiki/PostgreSQL', want: [/relational database management system/i] },
  { id: 'mdn', kind: 'plain', url: 'https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/map', want: [/creates a new array populated with the results/i] },
  { id: 'hackernews', kind: 'plain', url: 'https://news.ycombinator.com/', want: [/\d+ points? by/i, /\n?\s*30\./] },
  { id: 'arxiv', kind: 'plain', url: 'https://arxiv.org/abs/1706.03762', want: [/Attention Is All You Need/, /dispensing with recurrence/i] },
  { id: 'python-docs', kind: 'plain', url: 'https://docs.python.org/3/library/asyncio.html', want: [/write concurrent code/i] },
  { id: 'bbc', kind: 'plain', url: 'https://www.bbc.com/news', want: [/(hrs?|mins?|days?) ago/i] },
  { id: 'lobsters', kind: 'plain', url: 'https://lobste.rs/', want: [/\d+ comments?/i, /\d+ (hours?|minutes?|days?) ago/i] },
  // the content needs JavaScript
  { id: 'github-repo', kind: 'app', url: 'https://github.com/lightpanda-io/browser', want: [/Not a Chromium fork/i] },
  { id: 'github-file', kind: 'app', url: 'https://github.com/postgres/postgres/blob/master/COPYRIGHT', want: [/Permission to use, copy, modify/i] },
  { id: 'crates-io', kind: 'app', url: 'https://crates.io/crates/serde', want: [/generic serialization\/deserialization framework/i, /An overview of Serde/] },
  { id: 'youtube', kind: 'app', url: 'https://www.youtube.com/watch?v=jNQXAC9IVRw', want: [/Me at the zoo/, /jawed/i, /subscribers/i] },
  { id: 'mastodon', kind: 'app', url: 'https://mastodon.social/@Mastodon', want: [/@Mastodon@mastodon\.social/, /Followers/i] },
  { id: 'bluesky', kind: 'app', url: 'https://bsky.app/profile/bsky.app', want: [/@bsky\.app/, /followers/i, /posts/i] },
  { id: 'airbnb', kind: 'app', url: 'https://www.airbnb.com/s/Tokyo--Japan/homes', want: [/Tokyo/, /[$€£¥]\s?[\d,]+/] },
  { id: 'amazon', kind: 'app', url: 'https://www.amazon.com/s?k=raspberry+pi+5', want: [/results for/i, /Raspberry Pi 5/i, /\$\d+/] },
  { id: 'spotify', kind: 'app', url: 'https://open.spotify.com/artist/4Z8W4fKeB5YxbusRsdQVPb', want: [/Radiohead/, /monthly listeners/i] },
  { id: 'yahoo-finance', kind: 'app', url: 'https://finance.yahoo.com/quote/AAPL/', want: [/Apple Inc/, /Market Cap/i] },
  { id: 'stackoverflow', kind: 'app', url: 'https://stackoverflow.com/questions/11227809', want: [/branch predict/i] },
  { id: 'react-dev', kind: 'app', url: 'https://react.dev/learn', want: [/Quick Start/, /80% of the React concepts/i] },
  { id: 'angular-dev', kind: 'app', url: 'https://angular.dev/overview', want: [/What is Angular\?/i] },
  { id: 'huggingface', kind: 'app', url: 'https://huggingface.co/models?pipeline_tag=text-generation', want: [/Text Generation/, /Updated/] },
  { id: 'grafana-play', kind: 'app', url: 'https://play.grafana.org/dashboards', want: [/Dashboards/, /Name/] },
  // clicking and typing
  { id: 'todomvc', kind: 'action', url: 'https://todomvc.com/examples/react/dist/', want: [/buy milk/, /1 item left/i],
    act: async (p) => { await type(p, '.new-todo', 'buy milk'); await p.keyboard.press('Enter'); } },
  { id: 'saucedemo', kind: 'action', url: 'https://www.saucedemo.com/', want: [/Sauce Labs Bike Light/, /\$9\.99/],
    act: async (p) => { await type(p, '#user-name', 'standard_user'); await type(p, '#password', 'secret_sauce'); await click(p, '#login-button'); } },
  { id: 'dynamic-loading', kind: 'action', url: 'https://the-internet.herokuapp.com/dynamic_loading/2', want: [/Hello World!/],
    act: async (p) => { await click(p, '#start button'); } },
  { id: 'wikipedia-search', kind: 'action', url: 'https://en.wikipedia.org/wiki/Main_Page', want: [/Andrew Kelley/],
    act: async (p) => { await type(p, 'input[name=search]', 'Zig (programming language)'); await p.keyboard.press('Enter'); } },
  { id: 'hn-search', kind: 'action', url: 'https://hn.algolia.com/', want: [/postgresql/i, /\d+ points/i, /[\d,]+ results/i],
    act: async (p) => { await type(p, 'input[type=search]', 'postgresql'); } },
];

const BLOCK = /prove your humanity|verify (that )?you('re| are) (not a|a) (human|robot|bot)|are you a robot|unusual traffic|just a moment|captcha|access denied|blocked by network security|enable javascript and cookies to continue|security verification|request blocked|robot check|continue shopping/i;

async function text(page) {
  return page.evaluate(() => (document.title || '') + '\n' + (document.body ? document.body.innerText : ''));
}

// until 'load': look for the text after the load event. until 'text': look from the start, note load on the side.
async function one(b, site, until) {
  const r = { id: site.id, kind: site.kind };
  const t0 = performance.now();
  let browser;
  let body = '';
  try {
    browser = await b.connect();
    const ctx = await browser.createBrowserContext();
    const page = await ctx.newPage();
    const went = page.goto(site.url, { waitUntil: 'load', timeout: 30000 }).then((resp) => {
      r.http = resp ? resp.status() : null;
      r.load_s = +((performance.now() - t0) / 1000).toFixed(2);
    }, (e) => { r.load_error = String(e.message).slice(0, 200); }); // a slow "load" is no failure if the text is there
    if (until === 'load' || site.act) await went;
    if (site.act) await site.act(page);
    const end = performance.now() + (until === 'load' ? 15000 : 30000);
    for (;;) {
      try { body = await Promise.race([text(page), sleep(5000).then(() => { throw new Error('page busy'); })]); } catch (e) { r.read_error = String(e.message).slice(0, 200); }
      if (site.want.every((w) => w.test(body))) { r.result = 'pass'; break; }
      if (performance.now() > end) break;
      await sleep(100);
    }
    r.seconds = +((performance.now() - t0) / 1000).toFixed(2);
    if (until === 'text') await Promise.race([went, sleep(15000)]);
    await Promise.race([ctx.close().catch(() => {}), sleep(3000)]);
  } catch (e) { r.error = String(e.message).slice(0, 300); }
  if (browser) await Promise.race([Promise.resolve(browser.disconnect()).catch(() => {}), sleep(2000)]);
  if (!r.result) {
    r.result = !b.alive() ? 'crash' : BLOCK.test(body) || [403, 429, 503].includes(r.http) ? 'blocked' : 'fail';
    r.missing = site.want.filter((w) => !w.test(body)).map(String);
    r.text = body.slice(0, 500);
  }
  r.chars = body.length;
  r.seconds ??= +((performance.now() - t0) / 1000).toFixed(2);
  return r;
}

async function main() {
  const a = args();
  const setups = (a.setups || 'chrome,lightpanda').split(',');
  const list = a.only ? SITES.filter((s) => a.only.split(',').includes(s.id)) : SITES;
  const out = [];
  for (let rep = 1; rep <= Number(a.repeats || 3); rep++) {
    for (const site of list) {
      for (let i = 0; i < setups.length; i++) {
        const b = await start(setups[(i + rep) % setups.length], a); // a fresh browser for every visit
        const r = { rep, setup: b.setup, ...await one(b, site, a.until || 'load'), peak_mb: Math.round(b.usage.peakMb) };
        await b.stop();
        out.push(r);
        console.log(`${rep} ${r.setup.padEnd(14)} ${r.id.padEnd(17)} ${r.result.padEnd(8)} ${String(r.seconds).padStart(6)}s ${String(r.peak_mb).padStart(5)}MB ${r.error || r.load_error || (r.missing || []).join(' ')}`);
        fs.writeFileSync(a.out, JSON.stringify(out, null, 1));
      }
    }
  }
  process.exit(0);
}
main();
