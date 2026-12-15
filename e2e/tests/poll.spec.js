const { expect, test } = require("@playwright/test");

test("complete poll flow shows sorted results and loads Tailwind CSS", async ({ page, request }) => {
  await page.goto("/");

  const firstQuestion = page.getByTestId("question-card");
  await expect(firstQuestion).toHaveAttribute("data-question-nr", "0");
  await expect(page.getByTestId("question-title")).toHaveText("Frage E2E 1");

  await page.getByTestId("answer-agree").click();

  const secondQuestion = page.getByTestId("question-card");
  await expect(secondQuestion).toHaveAttribute("data-question-nr", "1");
  await expect(page.getByTestId("question-title")).toHaveText("Frage E2E 2");

  await page.getByTestId("answer-agree").click();

  const results = page.getByTestId("results");
  await expect(results).toBeVisible();

  const items = page.getByTestId("result-item");
  await expect(items).toHaveCount(2);
  await expect(items.nth(0).getByTestId("result-name")).toHaveText("Alpha");
  await expect(items.nth(0).getByTestId("result-percentage")).toHaveText("100.0%");
  await expect(items.nth(1).getByTestId("result-name")).toHaveText("Beta");
  await expect(items.nth(1).getByTestId("result-percentage")).toHaveText("0.0%");

  const stylesheetHref = await page
    .locator('link[rel="stylesheet"]')
    .first()
    .getAttribute("href");
  expect(stylesheetHref).toBeTruthy();

  const cssResponse = await request.get(stylesheetHref);
  expect(cssResponse.status()).toBe(200);
  const css = await cssResponse.text();
  expect(css.length).toBeGreaterThan(0);
  expect(css).toContain("max-w-3xl");
});
