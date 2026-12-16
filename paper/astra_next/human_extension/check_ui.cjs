"use strict";
// Optional local browser smoke test. Export only a blank, unconfirmed draft.
const {chromium} = require("playwright-core");
const {pathToFileURL} = require("node:url");
const {join} = require("node:path");
const assert = require("node:assert/strict");
const {readFile} = require("node:fs/promises");

async function test(browser) {
  const page = await browser.newPage({offline:true});
  page.setDefaultTimeout(5000);
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  const form = reader => pathToFileURL(join(process.argv[3] || join(__dirname,"packets"), reader + ".html")).href;
  await page.goto(form("r1"));
  const first = await page.innerText("#item");
  assert.ok(first);
  assert.ok(await page.isDisabled("#finishButton"));
  await page.click("#next");
  assert.notEqual(first, await page.innerText("#item"));
  await page.click("#find");
  assert.equal(first, await page.innerText("#item"));
  const [draft] = await Promise.all([page.waitForEvent("download"), page.click("#save")]);
  const path = await draft.path();
  const data = JSON.parse(await readFile(path,"utf8"));
  assert.equal(data.status, "draft");
  assert.equal(data.independent, false);
  assert.ok(data.rows.every(({code, ...fields}) => code && Object.values(fields).every(x => !x)));
  await page.setInputFiles("#file", path);
  await page.getByText(/^Draft loaded/).waitFor();
  for (const width of [375, 1240]) {
    await page.setViewportSize({width, height:840});
    for (let i=0; i<data.rows.length; i++) {
      await page.selectOption("#jump", String(i));
      assert.equal(await page.innerText("#item"), data.rows[i].code);
      assert.ok(await page.evaluate(() => document.body.scrollWidth <= window.innerWidth));
    }
  }
  await page.goto(form("r2"));
  await page.setInputFiles("#file", path);
  await page.getByText(/^Cannot load/).waitFor();
  assert.ok(await page.isDisabled("#finishButton"));
  assert.deepEqual(errors, []);
  console.log("Offline browser check passed for", data.rows.length, "blank items.");
}
(async () => {
  const browser = await chromium.launch({executablePath:process.argv[2], headless:true});
  try { await test(browser); } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
