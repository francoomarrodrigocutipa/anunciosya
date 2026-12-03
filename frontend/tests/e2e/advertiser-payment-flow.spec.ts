import { expect, test } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

const DRAFTS: Record<string, string> = {
  "chromium-desktop": "413e113d-67d0-4640-942e-f3f8c0ca0401",
  "chromium-mobile": "413e113d-67d0-4640-942e-f3f8c0ca0402",
  "chromium-tablet": "413e113d-67d0-4640-942e-f3f8c0ca0403",
};

test("cancelación simulada conserva el borrador privado", async ({
  page,
}, testInfo) => {
  const draftId = DRAFTS[testInfo.project.name];
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill("hu04-owner@example.com");
  await page.getByLabel("Contraseña").fill("ClaveE2E2026");
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(/\/anunciante\/panel$/);

  await page.goto(`/anunciante/anuncios/${draftId}/activar`);
  await expect(page.getByRole("heading", { name: "Pago simulado" })).toBeVisible();
  await expect(page.getByText("S/ 5.00")).toBeVisible();
  await expect(page.getByText("Simulación sin cobro real")).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.getByRole("button", { name: "Cancelar" }).click();
  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);
  await expect(
    page.getByText("La simulación se canceló. El anuncio continúa como borrador."),
  ).toBeVisible();
  const card = page
    .getByRole("heading", {
      name: `Borrador publicable HU-04 ${testInfo.project.name}`,
    })
    .locator("xpath=ancestor::article");
  await expect(card).toContainText("Borrador");
  await expect(card.getByRole("link", { name: "Publicar" })).toBeVisible();

  await page.goto("/cerrar-sesion");
  await expect(page).toHaveURL(/\/anuncios$/);
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill("hu04-other@example.com");
  await page.getByLabel("Contraseña").fill("ClaveE2E2026");
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(/\/anunciante\/panel$/);
  await page.goto(`/anunciante/anuncios/${draftId}/activar`);
  await expect(page.getByRole("heading", { name: "Publicación no disponible" })).toBeVisible();
  await expect(page.getByText("Anuncio no disponible.")).toBeVisible();
});
