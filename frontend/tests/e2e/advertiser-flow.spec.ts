import { expect, test } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

test("registro, login y guardado privado del borrador", async ({
  page,
}, testInfo) => {
  const unique = `${testInfo.project.name}-${Date.now()}-${Math.random()
    .toString(16)
    .slice(2)}`;
  const email = `e2e-${unique}@example.com`;
  const password = "ClaveE2E2026";
  const title = `Anuncio E2E ${unique}`;

  await page.goto("/registro");
  await expect(
    page.getByRole("heading", { name: "Crear cuenta de anunciante" }),
  ).toBeVisible();
  await page.getByLabel("Correo electrónico").fill(email);
  const registerPassword = page.getByLabel("Contraseña", { exact: true });
  await registerPassword.fill(password);
  await expect(page.getByText("Cumplido:", { exact: true })).toHaveCount(3);
  await page.getByRole("button", { name: "Mostrar contraseña" }).click();
  await expect(registerPassword).toHaveAttribute("type", "text");
  await page.getByRole("button", { name: "Ocultar contraseña" }).click();
  await expect(registerPassword).toHaveAttribute("type", "password");
  await page.getByRole("button", { name: "Crear cuenta" }).click();

  await expect(page).toHaveURL(/\/iniciar-sesion$/);
  await expect(page.getByText("Tu cuenta fue creada")).toBeVisible();
  await page.getByLabel("Correo electrónico").fill(email);
  await page.getByLabel("Contraseña").fill(password);
  await page.getByRole("button", { name: "Iniciar sesión" }).click();

  await expect(page).toHaveURL(/\/anunciante\/panel$/);
  await expect(
    page.getByRole("heading", { name: "Panel del anunciante" }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Crear anuncio" }).first().click();

  const next = page.getByRole("button", { name: "Continuar" });
  const back = page.getByRole("button", { name: "Atrás" });
  const save = page.getByRole("button", { name: "Guardar borrador" });
  const selectedContact = page.getByRole("combobox", { name: "Contacto del anuncio" });
  const contactHeading = page.getByRole("heading", { name: "Datos de contacto" });
  const contactEmail = `contacto-${unique}@example.com`;

  async function enterInformation(adTitle: string) {
    await page.getByLabel("Título").fill(adTitle);
    await page
      .getByLabel("Descripción")
      .fill("Descripción E2E suficientemente extensa para publicar el anuncio.");
    await page.getByLabel("Categoría").selectOption("INMUEBLES");
    await next.click();
  }

  async function enterLocation() {
    await page.getByLabel("Departamento").selectOption({ label: "Lima" });
    await page.getByLabel("Provincia").selectOption({ label: "Huaral" });
    await next.click();
  }

  await expect(page.getByRole("heading", { name: "Información principal" })).toBeVisible();
  await expect(page.getByRole("progressbar")).toHaveCount(0);
  await expect(page.getByText(/^Paso [123]$/)).toHaveCount(0);
  await expect(page.getByLabel("Departamento")).toHaveCount(0);
  await expect(contactHeading).toHaveCount(0);
  await next.click();
  await expect(page.getByLabel("Título")).toBeFocused();
  await enterInformation(title);
  await expect(page.getByRole("heading", { name: "Ubicación" })).toBeVisible();
  await expect(page.getByLabel("Título")).toHaveCount(0);
  await expect(contactHeading).toHaveCount(0);
  await enterLocation();
  await expect(contactHeading).toBeVisible();
  await expect(page.getByText(/^Paso [123]$/)).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Guardar borrador" })).toBeDisabled();
  await page.getByLabel("Teléfono", { exact: true }).fill("+51 999 123 456");
  await page.getByLabel("Correo de contacto").fill(contactEmail);
  await page.getByRole("button", { name: "Guardar contacto" }).click();
  await expect(selectedContact.locator("option:checked")).toHaveText(
    `+51999123456 · ${contactEmail}`,
  );
  await back.click();
  await expect(contactHeading).toHaveCount(0);
  await expect(page.getByLabel("Provincia").locator("option:checked")).toHaveText("Huaral");
  await back.click();
  await expect(page.getByLabel("Título")).toHaveValue(title);
  await expect(page.getByLabel("Categoría")).toHaveValue("INMUEBLES");
  await next.click();
  await next.click();
  await expect(selectedContact.locator("option:checked")).toHaveText(
    `+51999123456 · ${contactEmail}`,
  );
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);
  await expect(save).toBeEnabled();
  await save.press("Enter");

  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);
  await expect(page.getByText("El anuncio se guardó como borrador.")).toBeVisible();
  const privateCard = page
    .getByRole("heading", { name: title })
    .locator("xpath=ancestor::article");
  await expect(privateCard).toContainText("Borrador");
  await expect(privateCard).toContainText("Inmuebles");
  await expect(privateCard).toContainText("Lima, Huaral");
  await expect(page.getByRole("link", { name: title })).toHaveCount(0);

  await expect(privateCard.getByRole("link", { name: "Enviar comprobante" })).toBeVisible();
  await page.getByRole("link", { name: "Crear anuncio" }).first().click();
  await expect(contactHeading).toHaveCount(0);
  await enterInformation("Segundo anuncio de prueba");
  await enterLocation();
  await expect(selectedContact.locator("option:checked")).toHaveText(
    `+51999123456 · ${contactEmail}`,
  );
  await expect(page.getByLabel("Teléfono", { exact: true })).toHaveCount(0);
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.getByRole("link", { name: "Vista pública" }).click();
  await expect(
    page.getByRole("heading", { name: "Explorar anuncios" }),
  ).toBeVisible();
  await expect(page.getByText(/anuncios encontrados/)).toBeVisible();
  await expect(page.getByRole("heading", { name: title })).toHaveCount(0);
});
