import { expect, test } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

const email = "hu08-e2e@example.com";
const password = "ClaveE2E2026";

test("edición segura de un borrador propio", async ({ page }, testInfo) => {
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill(email);
  await page.getByLabel("Contraseña").fill(password);
  const loginButton = page.getByRole("button", { name: "Iniciar sesión" });
  await loginButton.focus();
  await expect(loginButton).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/anunciante\/panel$/);

  const myAdsLink = page.getByRole("link", { name: "Mis anuncios" }).first();
  await myAdsLink.focus();
  await expect(myAdsLink).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);
  const draftCard = page
    .getByRole("heading", { name: /Borrador E2E|Borrador actualizado E2E/ })
    .locator("xpath=ancestor::article");
  const publicCard = page
    .getByRole("heading", { name: "Anuncio E2E público no editable" })
    .locator("xpath=ancestor::article");
  await expect(draftCard.getByRole("link", { name: "Editar" })).toBeVisible();
  await expect(publicCard.getByRole("link", { name: "Editar" })).toBeVisible();
  await expect(
    publicCard.getByRole("button", { name: "Retirar publicación" }),
  ).toBeVisible();
  await expect(
    publicCard.getByRole("button", { name: "Eliminar" }),
  ).toHaveCount(0);

  const titleBeforeCancel = await draftCard.getByRole("heading").textContent();
  const firstEditLink = draftCard.getByRole("link", { name: "Editar" });
  await firstEditLink.focus();
  await expect(firstEditLink).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "Editar anuncio" })).toBeVisible();
  await expect(page.getByLabel("Título")).toHaveValue(titleBeforeCancel ?? "");
  await expect(page.getByLabel("Departamento")).toHaveValue(/.+/);
  await expect(page.getByLabel("Provincia")).toHaveValue(/.+/);
  await page.getByLabel("Título").fill("Cambio que se cancelará");
  const cancelButton = page.getByRole("button", { name: "Cancelar" });
  await cancelButton.focus();
  await expect(cancelButton).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);
  await expect(page.getByRole("heading", { name: titleBeforeCancel ?? "" })).toBeVisible();

  const secondEditLink = page
    .getByRole("heading", { name: titleBeforeCancel ?? "" })
    .locator("xpath=ancestor::article")
    .getByRole("link", { name: /(?:Añadir|Cambiar) importe/ });
  await secondEditLink.focus();
  await expect(secondEditLink).toBeFocused();
  await page.keyboard.press("Enter");
  const price = page.getByLabel("Precio (opcional)");
  await expect(price).toBeFocused();
  await price.fill("500,50");
  const updatedTitle = `Borrador actualizado E2E ${testInfo.project.name}`;
  await page.getByLabel("Título").fill(updatedTitle);
  await page
    .getByLabel("Descripción")
    .fill("Descripción E2E actualizada y suficientemente extensa para guardar.");
  const saveButton = page.getByRole("button", { name: "Guardar cambios" });
  await saveButton.focus();
  await expect(saveButton).toBeFocused();
  await page.keyboard.press("Enter");

  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);
  await expect(page.getByText("El anuncio se actualizó correctamente.")).toBeVisible();
  const updatedCard = page
    .getByRole("heading", { name: updatedTitle })
    .locator("xpath=ancestor::article");
  await expect(updatedCard).toContainText("Borrador");
  await expect(updatedCard).toContainText(/S\/\s*500\.50/);
  await expect(updatedCard.getByRole("link", { name: "Editar" })).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);
});
