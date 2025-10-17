import { test, expect } from "@playwright/test";

const BASE_URL = process.env.E2E_BASE_URL || "http://localhost:3000";
const TEST_USER_EMAIL = process.env.E2E_USER_EMAIL || "test+e2e@example.com";
const TEST_USER_PASSWORD = process.env.E2E_USER_PASSWORD || "TestPassword1";

async function attemptLogin(page) {
  await page.goto(`${BASE_URL}/login`);
  await page.getByLabel("Email").fill(TEST_USER_EMAIL);
  await page.locator('input[type="password"]').fill(TEST_USER_PASSWORD);
  await page.getByRole("button", { name: "Ingresar" }).click();
  const successMessage = page.getByText(/Login exitoso/i);
  try {
    await expect(successMessage).toBeVisible({ timeout: 4000 });
    return true;
  } catch {
    return false;
  }
}

async function performRegistration(page) {
  await page.goto(`${BASE_URL}/register`);
  await page.waitForLoadState("networkidle");
  await page.getByLabel("Nombre").fill("Test");
  await page.getByLabel("Apellido").fill("E2E");
  await page.getByLabel("Email").fill(TEST_USER_EMAIL);
  await page.locator('input[name="password"]').fill(TEST_USER_PASSWORD);
  await page.getByLabel("Ciudad").fill("Udine");
  await page.locator('select[name="playing_hand"]').selectOption("right");
  await page.getByRole("button", { name: "Crear cuenta" }).click();
  await expect(page).toHaveURL(/\/questionnaire/, { timeout: 7000 });
}

test.describe("Auth flow", () => {
  test("can register or login and reach explore page", async ({ page }) => {
    let loggedIn = await attemptLogin(page);
    if (!loggedIn) {
      await performRegistration(page);
      loggedIn = await attemptLogin(page);
    }
    expect(loggedIn).toBeTruthy();
    await page.goto(`${BASE_URL}/explore`);
    await expect(page).toHaveURL(/.*explore/);
    await expect(page.getByRole("heading", { name: /Partidos/i })).toBeVisible();
  });
});
