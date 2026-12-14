import { expect, test } from "@playwright/test";

test("home page lists NASA articles", async ({ page }) => {
  await page.goto("/");

  await expect(
    page.getByRole("heading", { level: 1, name: "Artykuły NASA" }),
  ).toBeVisible();
  await expect(page.getByRole("article")).toHaveCount(15);
});

test("article page shows details and opens the photo in a modal", async ({
  page,
}) => {
  await page.goto("/");
  const card = page.getByRole("article").nth(1);
  const title = await card.getByRole("heading").innerText();

  await card.getByRole("link").click();

  await expect(page.getByRole("heading", { level: 1 })).toHaveText(title);
  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeHidden();

  await page.getByRole("button", { name: "Powiększ zdjęcie" }).click();
  await expect(dialog).toBeVisible();
  await expect(dialog.getByRole("img")).toBeVisible();

  await dialog.getByRole("button", { name: "Zamknij" }).click();
  await expect(dialog).toBeHidden();

  await page.getByRole("button", { name: "Powiększ zdjęcie" }).click();
  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
});

test("navigation marks only the current page as active", async ({ page }) => {
  const navigation = page.getByRole("navigation");
  const home = navigation.getByRole("link", { name: "Strona główna" });
  const about = navigation.getByRole("link", { name: "O nas" });

  await page.goto("/");
  await expect(home).toHaveAttribute("aria-current", "page");
  await expect(about).not.toHaveAttribute("aria-current");

  await page.goto("/about");
  await expect(about).toHaveAttribute("aria-current", "page");
  await expect(home).not.toHaveAttribute("aria-current");

  await page.goto("/articles/1");
  await expect(home).not.toHaveAttribute("aria-current");
  await expect(about).not.toHaveAttribute("aria-current");
});

test("missing article shows not found page", async ({ page }) => {
  await page.goto("/articles/9999");

  await expect(
    page.getByRole("heading", { name: "Nie znaleziono artykułu" }),
  ).toBeVisible();
});
