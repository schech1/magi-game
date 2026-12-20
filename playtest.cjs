const { chromium } = require("playwright");
const assert = require("node:assert/strict");
(async () => {
  const b = await chromium.launch({
    executablePath:
      process.env.CHROME ||
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  });
  try {
    const errors = [];
    const page = async (width, height) => {
      const p = await b.newPage({ viewport: { width, height } });
      p.setDefaultTimeout(7500);
      p.on("pageerror", (e) => errors.push(String(e)));
      p.on("console", (m) => {
        if (m.type() === "error") console.error(m.text());
      });
      p.on("dialog", (d) => d.accept());
      return p;
    };
    const a = await page(1250, 800),
      c = await page(390, 844);
    const click = (p, s) =>
      p.getByRole("button", { name: s, exact: true }).first().click();
    const wait = (p, s) => p.getByText(s, { exact: false }).first().waitFor();
    const capture = (p, path) =>
      p.screenshot({ path: "/tmp/" + path + ".png" });
    await a.goto(process.env.TEST_URL || "http://127.0.0.1:8787/");
    await a.evaluate(() => document.fonts.ready);
    await capture(a, "neb-home");
    await c.goto(a.url());
    await c.evaluate(() => document.fonts.ready);
    await capture(c, "neb-title-phone");
    await click(a, "Neues Abenteuer");
    await click(a, "Abenteuer erschaffen");
    await click(a, "Regeln");
    await a.locator("#total").fill("1");
    await click(a, "Regeln speichern");
    await wait(a, "1 Runde");
    const d = await page(390, 844);
    await c.goto(a.url());
    await c.locator("#name").fill("Otto");
    await click(c, "Ans Feuer setzen");
    await d.goto(a.url());
    await d.locator("#name").fill("Nora");
    await click(d, "Ans Feuer setzen");
    await wait(a, "2 / 8");
    await click(a, "Aufbruch!");
    await wait(c, "Erkunde Llanowar");
    await capture(c, "fr-phone");
    await capture(a, "fr-map");
    await click(c, "Annehmen · 1 AP");
    await wait(c, "Belohnung!");
    await click(c, "Belohnung annehmen");
    await c.waitForFunction(() => document.getElementById("bag")?.textContent.trim() === "6");
    await c.locator('[data-action="cycle"]').last().click();
    await wait(c, "Rat der Llanowar");
    await c.locator('[data-action="cycle"]').first().click();
    await wait(c, "Elfenpfade");
    await click(c, "Spähen · 1 Hinweis");
    await wait(c, "Du spähst voraus");
    await click(c, "Annehmen · 1 AP");
    await wait(c, "Wähle bis zu 2 Karten");
    await c.locator(".choose").nth(0).click();
    await c.locator(".choose").nth(1).click();
    await click(c, "Belohnung annehmen");
    await c.waitForFunction(() => !document.querySelector(".reward"));
    await c.locator('[aria-label="Shiv"]').click();
    await click(c, "Aufbrechen · 1 AP");
    await wait(c, "Unterwegs");
    await c.locator(".walker .ring").first().waitFor();
    await wait(c, "Erkunde Shiv");
    await click(c, "Inventar");
    await wait(c, "von 30 Karten");
    assert.ok(!(await c.getByText("markiert").count()));
    await c.setViewportSize({ width: 320, height: 640 });
    assert.ok(
      await c.evaluate(() => document.documentElement.scrollWidth <= 320),
    );
    await c.setViewportSize({ width: 390, height: 844 });
    await click(a, "Menü");
    await a
      .locator(".gamemenu")
      .getByRole("button", { name: "Reise beenden · Deckbau" })
      .click();
    await click(a, "Turnier auslosen");
    await wait(c, "Ergebnis offen");
    await c.locator('[data-action="result"]').first().click();
    await wait(d, "Gegenseite");
    await d.locator('[data-action="result"]').first().click();
    await wait(a, "Ergebnis ·");
    await click(a, "Sieger ermitteln");
    await wait(c, "Sieg für");
    assert.deepEqual(errors, []);
    console.log(
      "2 players on phones, reward claim, peek, travel, inventory, match and winner OK",
    );
  } catch (err) {
    for (const [n, p] of b.contexts().flatMap((x) => x.pages()).entries())
      await p.screenshot({ path: "/tmp/fr-fail-" + n + ".png" });
    throw err;
  } finally {
    await b.close();
  }
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
