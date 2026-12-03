import { expect, test } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

const email = "hu09-e2e@example.com";
const password = "ClaveE2E2026";

test("eliminación confirmada y accesible de un borrador propio", async ({
  page,
}, testInfo) => {
  const draftTitle = `Borrador eliminable HU-09 ${testInfo.project.name}`;

  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill(email);
  await page.getByLabel("Contraseña").fill(password);
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(/\/anunciante\/panel$/);
  await page.getByRole("link", { name: "Mis anuncios" }).first().click();

  const draftCard = page
    .getByRole("heading", { name: draftTitle })
    .locator("xpath=ancestor::article");
  const publicCard = page
    .getByRole("heading", { name: "Anuncio público HU-09 protegido" })
    .locator("xpath=ancestor::article");
  const deleteButton = draftCard.getByRole("button", { name: "Eliminar" });

  await expect(deleteButton).toBeVisible();
  await expect(publicCard.getByRole("button", { name: "Eliminar" })).toHaveCount(0);

  await deleteButton.focus();
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("alertdialog", { name: "Eliminar anuncio" });
  await expect(dialog).toBeVisible();
  await expect(dialog).toContainText(draftTitle);
  await expect(dialog).toContainText("Esta acción es permanente");
  await expect(dialog.getByRole("button", { name: "Cancelar" })).toBeFocused();
  await expectNoAccessibilityViolations(page);

  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
  await expect(deleteButton).toBeFocused();
  await expect(draftCard).toBeVisible();

  await page.keyboard.press("Enter");
  await expect(dialog).toBeVisible();
  const confirmButton = dialog.getByRole("button", { name: "Eliminar" });
  await confirmButton.focus();
  await page.keyboard.press("Enter");

  await expect(page.getByText("El anuncio se eliminó correctamente.")).toBeVisible();
  await expect(
    page.getByRole("heading", { name: draftTitle }),
  ).toHaveCount(0);
  await expect(publicCard).toBeVisible();

  await page.reload();
  await expect(
    page.getByRole("heading", { name: draftTitle }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Anuncio público HU-09 protegido" }),
  ).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);
});
