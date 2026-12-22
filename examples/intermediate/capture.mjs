// Seek each entrance preset to fixed times in headless Chrome and save a contact sheet.
// Also reports how SplitText splits difficult strings and the font's x-height ratio.
import {chromium} from 'playwright-core';
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const templates = resolve(here, '..', '..', 'templates');
const presets = JSON.parse(readFileSync(join(templates, 'remotion', 'src', 'kinetic', 'presets.json'), 'utf8'));
const out = resolve(process.argv[2] ?? join(here, 'out'));
mkdirSync(out, {recursive: true});

const gsapDir = dirname(require.resolve('gsap/package.json'));
const fontDir = dirname(require.resolve('@fontsource-variable/inter/package.json'));
const font = readFileSync(join(fontDir, 'files', 'inter-latin-wght-normal.woff2')).toString('base64');

const names = Object.keys(presets.entrances);
const times = [0.1, 0.25, 0.45, 1.2];

const html = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:'Inter Variable';font-weight:100 900;src:url(data:font/woff2;base64,${font}) format('woff2')}
body{margin:0;width:960px;background:#f4efe6;color:#14213d;font-family:'Inter Variable';font-synthesis:none}
.row{display:grid;grid-template-columns:96px repeat(4,216px);align-items:center;height:96px;border-bottom:1px solid #c9c2b4}
.label{font-size:15px;font-weight:600;padding-left:12px}
.cell{font-size:25px;font-weight:700;line-height:1.15;text-align:center;font-variant-ligatures:none}
.head{height:30px;font-size:13px}
</style><body></body>`;

const browser = await chromium.launch({channel: process.env.BROWSER_CHANNEL ?? 'chrome', headless: true});
try {
  const page = await browser.newPage({viewport: {width: 960, height: 30 + 97 * names.length}});
  await page.setContent(html);
  for (const file of ['gsap.min.js', 'SplitText.min.js', 'CustomEase.min.js']) {
    await page.addScriptTag({path: join(gsapDir, 'dist', file)});
  }
  await page.addScriptTag({path: join(templates, 'gsap', 'kinetic-gsap.js')});

  await page.evaluate(async ({presets, names, times}) => {
    await document.fonts.load("700 25px 'Inter Variable'");
    const add = (parent, cls, text) => {
      const el = parent.appendChild(document.createElement('div'));
      el.className = cls;
      el.textContent = text;
      return el;
    };
    const head = add(document.body, 'row head', '');
    for (const label of ['preset', ...times.map((t) => t + ' s')]) add(head, 'cell head', label);
    for (const name of names) {
      const row = add(document.body, 'row', '');
      add(row, 'label', name);
      for (const t of times) {
        const cell = add(row, 'cell', 'Cold water, slow morning');
        const {timeline} = await buildKinetic(cell, name, presets);
        timeline.seek(t, false);
      }
    }
  }, {presets, names, times});
  await page.screenshot({path: join(out, 'entrances.png')});

  const report = await page.evaluate(async () => {
    const samples = {
      combining: 'e\u0301a\u030a', family: '\u{1F468}\u200d\u{1F469}\u200d\u{1F467}', flags: '\u{1F1EC}\u{1F1E7}\u{1F1EB}\u{1F1F7}',
      skinTone: '\u{1F44D}\u{1F3FD}', devanagari: '\u0928\u092e\u0938\u094d\u0924\u0947', ligature: 'office',
    };
    const splitText = {};
    const segmenter = {};
    for (const [key, text] of Object.entries(samples)) {
      const el = document.body.appendChild(document.createElement('div'));
      el.textContent = text;
      splitText[key] = SplitText.create(el, {type: 'chars', aria: 'none'}).chars.map((c) => c.textContent);
      segmenter[key] = Array.from(new Intl.Segmenter(undefined, {granularity: 'grapheme'}).segment(text), (s) => s.segment);
      el.remove();
    }
    const context = document.createElement('canvas').getContext('2d');
    context.font = "700 1000px 'Inter Variable'";
    const xHeight = context.measureText('x').actualBoundingBoxAscent / 1000;
    const width = (ligatures) => {
      const el = document.body.appendChild(document.createElement('span'));
      el.style.cssText = `font-size:200px;font-variant-ligatures:${ligatures}`;
      el.textContent = 'fi ffi';
      const value = el.getBoundingClientRect().width;
      el.remove();
      return value;
    };
    const ease = CustomEase.create('check', '0.16,1,0.3,1');
    return {splitText, segmenter, xHeight, ligatureWidth: {normal: width('normal'), none: width('none')},
      enterEaseAt: [0.1, 0.25, 0.5, 0.75].map((t) => +ease(t).toFixed(4)), userAgent: navigator.userAgent};
  });
  writeFileSync(join(out, 'report.json'), JSON.stringify(report, null, 2) + '\n');
  console.log(JSON.stringify(report));
} finally {
  await browser.close();
}
