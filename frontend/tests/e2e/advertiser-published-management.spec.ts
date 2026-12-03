import { expect, test, type Page } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

const EMAIL = "hu07-owner@example.com";
const PASSWORD = "ClaveE2E2026";
const IDS: Record<string, { active: string; expired: string }> = {
  "chromium-desktop": {
    active: "ca074475-6c04-4dc0-9560-926d9dfa0714",
    expired: "ca074475-6c04-4dc0-9560-926d9dfa0715",
  },
  "chromium-mobile": {
    active: "ca074475-6c04-4dc0-9560-926d9dfa0724",
    expired: "ca074475-6c04-4dc0-9560-926d9dfa0725",
  },
  "chromium-tablet": {
    active: "ca074475-6c04-4dc0-9560-926d9dfa0734",
    expired: "ca074475-6c04-4dc0-9560-926d9dfa0735",
  },
};

async function login(page: Page) {
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill(EMAIL);
  await page.getByLabel("Contraseña").fill(PASSWORD);
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(/\/anunciante\/panel$/);
}

test("edita publicaciones y permite retiro voluntario sin republicación", async ({
  page,
}, testInfo) => {
  const ids = IDS[testInfo.project.name];
  const activeTitle = `Anuncio gestionable publicado HU-07 ${testInfo.project.name}`;
  const editedTitle = `Publicación editada ${testInfo.project.name}`;
  const expiredTitle = `Anuncio gestionable vencido HU-07 ${testInfo.project.name}`;

  await login(page);
  await page.goto("/anunciante/anuncios");

  const activeCard = page
    .getByRole("heading", { name: activeTitle })
    .locator("xpath=ancestor::article");
  await expect(activeCard.getByRole("link", { name: "Editar" })).toBeVisible();
  await expect(
    activeCard.getByRole("button", { name: "Retirar publicación" }),
  ).toBeVisible();
  await activeCard.getByRole("link", { name: "Editar" }).click();

  await expect(
    page.getByText(/sin generar otro pago ni reiniciar la vigencia actual/),
  ).toBeVisible();
  await page.getByLabel("Título").fill(editedTitle);
  await page.getByRole("button", { name: "Guardar cambios" }).click();
  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);

  const editedCard = page
    .getByRole("heading", { name: editedTitle })
    .locator("xpath=ancestor::article");
  await expect(editedCard.getByText(/días restantes/)).toBeVisible();
  await editedCard.getByRole("button", { name: "Retirar publicación" }).click();
  const dialog = page.getByRole("alertdialog", { name: "Retirar publicación" });
  await expect(dialog.getByText(/no volverá a publicarse automáticamente/)).toBeVisible();
  await dialog.getByRole("button", { name: "Cancelar" }).click();
  await expect(dialog).toHaveCount(0);

  await editedCard.getByRole("button", { name: "Retirar publicación" }).click();
  await page
    .getByRole("alertdialog", { name: "Retirar publicación" })
    .getByRole("button", { name: "Retirar publicación" })
    .click();
  await expect(
    editedCard.getByText("Retirado por ti", { exact: true }),
  ).toBeVisible();
  await expect(
    editedCard.getByText(/Permanece en tu historial y no se muestra/i),
  ).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.goto(`/anuncios/${ids.active}`);
  await expect(
    page.getByRole("heading", { name: "Anuncio no disponible" }),
  ).toBeVisible();

  await page.goto("/anunciante/anuncios");
  const expiredCard = page
    .getByRole("heading", { name: expiredTitle })
    .locator("xpath=ancestor::article");
  await expect(expiredCard.getByText("Vencido", { exact: true })).toBeVisible();
  await expect(expiredCard.getByRole("link", { name: "Editar" })).toBeVisible();
  await expect(
    expiredCard.getByRole("button", { name: "Retirar publicación" }),
  ).toHaveCount(0);
  await expiredCard.getByRole("link", { name: "Editar" }).click();
  await expect(page.getByText(/seguirá vencido y no volverá a publicarse/)).toBeVisible();
});
