# Lightpanda 1.0.11 against Chromium 159: the test from the video

The scripts and results behind the Agent 7 video "12x Faster Than Chrome? I Tested Lightpanda on Real Websites".

Run on 2026-12-31 on one PC: Ryzen 5 3600, 32 GB, Ubuntu. Chromium is the snap with `--headless=new`, Puppeteer drives both. Memory is the peak PSS of the whole process tree. `python3 summary.py results` prints every table.

## Speed on local pages

300 small pages that build their text with JavaScript (Lightpanda's own demo site, served from the same PC). Median of five rounds, all pages right in every round.

| At once | Setup | Time | Peak memory | CPU time |
|---|---|---|---|---|
| 1 | Chrome | 10.3 s | 527 MB | 20.7 s |
| 1 | Chrome without images | 10.0 s | 514 MB | 19.0 s |
| 1 | Lightpanda | 2.3 s | 26 MB | 3.0 s |
| 8 | Chrome | 8.6 s | 884 MB | 16.6 s |
| 8 | Chrome without images | 7.9 s | 831 MB | 14.5 s |
| 8 | Lightpanda | 0.73 s | 51 MB | 3.6 s |

4.4 times faster one at a time, 11.7 times with eight; 17 to 20 times less memory.

## Real websites

27 pages on 25 sites (GitHub and Wikipedia appear twice, three are practice pages), three visits each with a fresh browser. A visit counts when the expected text is there. Browser start is not part of the times.

- **Chrome:** 27 of 27 pages. This is by design: pages that failed in Chrome during the pilot were replaced.
- **Lightpanda:** 26 of 27. arXiv answers 403 to the name "Lightpanda"; `curl` gets the page, and gets 403 when it uses that name.
- **Time until the text is there** (`sites-text.json`, a second run): on the 21 pages without clicking or typing that worked in both, the median speed-up is 1.8 times, and 15 of the 21 were clearly faster. Added up it is 28 s for Chrome against 30 s, because of YouTube.
- **YouTube** was three times slower (10.5 s against 3.3 s). The page title is there after about a second, the channel name and subscriber count after ten. The reason is unknown.
- **The first run** (`sites.json`) looked for the text only after the load event. It gives 1.5 times on 26 pages. Both methods stay under two.
- **Memory:** median 529 MB against 69 MB.

## Single skills

Practice pages, three tries each; all results were the same three times.

| Skill | Chrome | Lightpanda |
|---|---|---|
| Login form, dropdown, hover menu, new tab, file upload, endless scroll, shadow DOM | yes | yes |
| Confirm pop-up | yes | no: answered with Cancel before the script can press OK |
| Page in a frame | yes | off by default; `--load-resources iframe` loads normal iframes, old framesets stay empty |
| Drag and drop | yes | no |
| Drawing on a canvas | yes | no: the picture stays blank, without an error |
| Screenshot | yes | text only, no images or colours |

The iframe detail comes from a check after the main run. The page in the table is an old frameset.

## The same tasks for an AI agent

Hermes Agent with a local Qwen3.6-35B-A3B, five browser tasks, three tries per engine, in a sandbox. Every run used only the browser tool.

| Task | Chromium | Lightpanda |
|---|---|---|
| Version of a crate on crates.io | 3 of 3 | 3 of 3 |
| Newest release on GitHub | 3 of 3 | 3 of 3 |
| Most expensive travel book in a shop | 3 of 3 | 3 of 3 |
| Sum of a table column | 3 of 3 | 3 of 3 |
| Log in, fill a cart, check out up to the total | 1 of 3 | 2 of 3 |
| **All** | **13 of 15** | **14 of 15** |
| Median time | 17 s | 17 s |

No difference that this small test can show. All three failed shop runs hit the limit of 40 steps without an answer, so the model was the limit there. Most of the time probably goes into the model; that was not measured on its own. This Hermes version has no automatic switch from Lightpanda to Chrome when a page fails.

The shared local model was stopped a few times by other jobs. A run it left halfway was repeated and not counted. Before the main run both engines got the same extra hint (print what the page returns), because the model forgot it on both.

## What to keep in mind

- **Small pages flatter Lightpanda.** On real sites the network is most of the wait, so use "less than twice as fast" for a claim about daily use and the 4.4 to 11.7 only for pages close by.
- **Corrections to the speed test before the final run:** the first versions made Chrome look far worse (101.5 s with eight tabs, against 0.78 s). The test program opened one connection per tab, Chrome slowed down tabs in the background, and each tab had its own profile. The final version uses Puppeteer's flags and ordinary tabs in one profile, the fastest setup found.
- **Checks were fixed first:** the site list and the skill list were tuned on Chrome only and committed before Lightpanda ran them.
- **The PC was not idle** during the site test: other jobs used about two of its twelve threads. The order of the browsers changed every round.
- One PC, one day, one version. Lightpanda gets a release about every week.

## Run it

You need Linux, Node.js 22 or newer, Chrome or Chromium, and the `lightpanda` program from its [releases page](https://github.com/lightpanda-io/browser/releases) in this folder. The scripts turn its usage data off. Your results go to `my-results/`.

```console
mkdir -p my-results
npm install puppeteer-core
git clone --depth 1 https://github.com/lightpanda-io/demo
B="--chrome /usr/bin/google-chrome --lightpanda ./lightpanda"
# Chromium from the snap store can only write in its own folder:
# B="--chrome /snap/bin/chromium --tmp $HOME/snap/chromium/common/lpbench --lightpanda ./lightpanda"
node speed.js --site demo/public/amiibo $B --out my-results/speed.json
node sites.js $B --out my-results/sites.json
node sites.js $B --out my-results/sites-text.json --until text --only wikipedia,mdn,hackernews,youtube,spotify
node features.js $B --out my-results/features.json
python3 summary.py my-results
```

The agent part needs [Hermes Agent](https://github.com/NousResearch/hermes-agent), `bwrap` and a local model server:

```console
python3 agent.py --hermes ./sandbox.sh --model-url http://127.0.0.1:8080/v1 --model NAME --bin-dir . --homes homes --out my-results/agent.json
```

`sandbox.sh` keeps the agent away from the real home folder and keys. It is needed: the browser tool of Hermes runs any Python the model writes.
