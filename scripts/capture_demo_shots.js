#!/usr/bin/env node
/**
 * HyperPresenter Studio - Automated Visual Demo Shot Capture Engine
 * Uses system Chrome/Chromium via puppeteer-core to capture pixel-perfect 1920x1080
 * screenshots of all 3 acts for immediate visual review.
 */

const puppeteer = require('puppeteer-core');
const path = require('path');
const fs = require('fs');

function resolveChromeExecutable() {
  if (process.env.CHROME_EXECUTABLE_PATH && fs.existsSync(process.env.CHROME_EXECUTABLE_PATH)) {
    return process.env.CHROME_EXECUTABLE_PATH;
  }
  const candidates =
    process.platform === 'win32'
      ? [
          'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
          'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
          'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
        ]
      : process.platform === 'darwin'
      ? [
          '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
          '/Applications/Chromium.app/Contents/MacOS/Chromium',
        ]
      : [
          '/usr/bin/google-chrome',
          '/usr/bin/chromium',
          '/usr/bin/chromium-browser',
        ];

  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) return candidate;
  }
  throw new Error(
    'Chrome/Chromium executable not found. Set CHROME_EXECUTABLE_PATH environment variable.'
  );
}

async function capture() {
  const args = process.argv.slice(2);
  let htmlFile = '01_prototype_opendesign/prototype_ink-wash.html';
  let outDir = process.env.OUTPUT_DIR
    ? path.resolve(process.env.OUTPUT_DIR)
    : path.resolve(__dirname, '../output/screenshots');
  let prefix = 'demo';
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--input' && args[i + 1]) htmlFile = args[i + 1];
    if (args[i] === '--output-dir' && args[i + 1]) outDir = args[i + 1];
    if (args[i] === '--prefix' && args[i + 1]) prefix = args[i + 1];
  }

  // Ensure output directory exists
  if (!fs.existsSync(outDir)) {
    fs.mkdirSync(outDir, { recursive: true });
  }

  const projectRoot = path.resolve(__dirname, '..');
  const fullHtmlPath = path.isAbsolute(htmlFile) ? htmlFile : path.resolve(projectRoot, htmlFile);
  const fileUrl = 'file:///' + fullHtmlPath.replace(/\\/g, '/');

  // Optional mirror directory configured strictly via environment variable
  const mirrorDir = process.env.OUTPUT_MIRROR_DIR || '';
  const hasMirrorDir = Boolean(mirrorDir) && fs.existsSync(mirrorDir);

  const chromePath = resolveChromeExecutable();
  const browser = await puppeteer.launch({
    executablePath: chromePath,
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1920,1080', '--disable-web-security']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
  console.log(`📸 [Demo Capture] Loading HTML: ${fullHtmlPath}`);
  await page.goto(fileUrl, { waitUntil: 'networkidle0', timeout: 30000 });
  await new Promise(r => setTimeout(r, 2000)); // wait for fonts & images to render

  for (let act = 1; act <= 3; act++) {
    try {
      await page.evaluate((a) => {
        if (typeof switchAct === 'function') switchAct(a);
      }, act);
      await new Promise(r => setTimeout(r, 800));
    } catch (e) {
      console.warn(`Note: switchAct not found, capturing static page for act ${act}`);
    }

    const filename = `${prefix}_act${act}.jpg`;
    const localShot = path.join(outDir, filename);
    await page.screenshot({ path: localShot, quality: 92, type: 'jpeg' });
    console.log(`  ✔ Act ${act} captured: ${localShot}`);

    if (hasMirrorDir) {
      const mirrorShot = path.join(mirrorDir, `${prefix}_act${act}.jpg`);
      fs.copyFileSync(localShot, mirrorShot);
    }
  }

  await browser.close();
  console.log('🎉 [Demo Capture] All 3 acts captured successfully!');
}

capture().catch(err => {
  console.error('❌ Capture error:', err);
  process.exit(1);
});
