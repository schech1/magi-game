const { chromium } = require("playwright");
const fs = require("fs");
(async () => {
  const b = await chromium.launch({
    executablePath:
      process.env.CHROME ||
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  });
  try {
    const page = await b.newPage();
    const icon = fs.readFileSync("public/icon.svg", "utf8");
    for (const size of [192, 512]) {
      await page.setContent(
        "<style>body{margin:0}svg{width:" +
          size +
          "px;height:" +
          size +
          "px}</style>" +
          icon,
      );
      await page
        .locator("svg")
        .screenshot({ path: "public/icon" + size + ".png" });
    }
  } finally {
    await b.close();
  }
})();
