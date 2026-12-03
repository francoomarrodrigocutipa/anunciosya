import { expect, test, type Page } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

const EMAIL = "hu07-owner@example.com";
const PASSWORD = "ClaveE2E2026";
const IDS: Record<string, Record<"active" | "soon" | "expired", string>> = {
  "chromium-desktop": {
    active: "ca074475-6c04-4dc0-9560-926d9dfa0711",
    soon: "ca074475-6c04-4dc0-9560-926d9dfa0712",
    expired: "ca074475-6c04-4dc0-9560-926d9dfa0713",
  },
  "chromium-mobile": {
    active: "ca074475-6c04-4dc0-9560-926d9dfa0721",
    soon: "ca074475-6c04-4dc0-9560-926d9dfa0722",
    expired: "ca074475-6c04-4dc0-9560-926d9dfa0723",
  },
  "chromium-tablet": {
    active: "ca074475-6c04-4dc0-9560-926d9dfa0731",
    soon: "ca074475-6c04-4dc0-9560-926d9dfa0732",
    expired: "ca074475-6c04-4dc0-9560-926d9dfa0733",
  },
};

async function login(page: Page) {
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill(EMAIL);
  await page.getByLabel("Contraseña").fill(PASSWORD);
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(/\/anunciante\/panel$/);
}

test("vigencia, resumen y exclusión pública de anuncios vencidos", async ({
  page,
}, testInfo) => {
  const ids = IDS[testInfo.project.name];
  const activeTitle = `Anuncio activo HU-07 ${testInfo.project.name}`;
  const soonTitle = `Anuncio próximo a vencer HU-07 ${testInfo.project.name}`;
  const expiredTitle = `Anuncio vencido HU-07 ${testInfo.project.name}`;

  await login(page);
  await expect(page.getByText("Activos").first()).toBeVisible();
  await expect(page.getByText("Próximos a vencer").first()).toBeVisible();
  await expect(page.getByText("Vencidos").first()).toBeVisible();

  await page.goto("/anunciante/anuncios");
  const activeCard = page
    .getByRole("heading", { name: activeTitle })
    .locator("xpath=ancestor::article");
  const soonCard = page
    .getByRole("heading", { name: soonTitle })
    .locator("xpath=ancestor::article");
  const expiredCard = page
    .getByRole("heading", { name: expiredTitle })
    .locator("xpath=ancestor::article");
  await expect(activeCard.getByText("Activo", { exact: true })).toBeVisible();
  await expect(activeCard.getByText(/días restantes/)).toBeVisible();
  await expect(activeCard.getByText(/hora de Perú/)).toBeVisible();
  await expect(
    soonCard.getByText("Próximo a vencer", { exact: true }),
  ).toBeVisible();
  await expect(soonCard.getByText("3 días restantes")).toBeVisible();
  await expect(expiredCard.getByText("Vencido", { exact: true })).toBeVisible();
  await expect(expiredCard.getByText(/Venció el/)).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.goto(`/anuncios/${ids.expired}`);
  await expect(
    page.getByRole("heading", { name: "Anuncio no disponible" }),
  ).toBeVisible();

  await page.goto(`/anuncios/${ids.active}`);
  await expect(page.getByRole("heading", { name: activeTitle })).toBeVisible();

  await page.goto("/anuncios");
  await expect(page.getByRole("heading", { name: activeTitle })).toBeVisible();
  await expect(page.getByRole("heading", { name: soonTitle })).toBeVisible();
  await expect(page.getByRole("heading", { name: expiredTitle })).toHaveCount(0);
});
