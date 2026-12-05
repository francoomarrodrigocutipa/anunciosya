import { expect, test } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

const email = "hu10-e2e@example.com";
const password = "ClaveE2E2026";
const adTitle = "Anuncio con contacto independiente HU-10";

test("consulta y actualización segura del perfil propio", async ({
  page,
}, testInfo) => {
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill(email);
  await page.getByLabel("Contraseña").fill(password);
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(/\/anunciante\/panel$/);

  const profileLink = page.getByRole("link", { name: "Mi perfil" });
  await profileLink.focus();
  await expect(profileLink).toBeFocused();
  await page.keyboard.press("Enter");

  await expect(page).toHaveURL(/\/anunciante\/perfil$/);
  await expect(
    page.getByRole("heading", { name: "Mi perfil" }),
  ).toBeVisible();
  await expect(page.getByRole("main").getByText(email, { exact: true })).toHaveCount(0);
  await expect(page.getByLabel("Nombre personal o comercial")).toHaveValue(
    /.+/,
  );
  await expect(page.getByText("+51966123456")).toBeVisible();
  await expect(page.getByText("perfil-hu10@example.com")).toBeVisible();
  const queryAttempt = await page.request.get(
    "http://127.0.0.1:8001/api/v1/advertiser/profile" +
      "?advertiser_id=d49e81e8-f840-44a9-89bf-fd032e57610c",
  );
  expect(queryAttempt.status()).toBe(200);
  expect((await queryAttempt.json()).id).toBe(
    "4566b9ce-9db4-4328-b921-c55c0655aeab",
  );
  const foreignPathAttempt = await page.request.get(
    "http://127.0.0.1:8001/api/v1/advertiser/profile/" +
      "d49e81e8-f840-44a9-89bf-fd032e57610c",
  );
  expect(foreignPathAttempt.status()).toBe(404);

  const updatedName = `Perfil HU-10 ${testInfo.project.name}`;
  const contact = `${testInfo.project.name}@example.com`;
  await page.getByLabel("Nombre personal o comercial").fill(updatedName);
  await page.getByRole("button", { name: "Agregar contacto" }).click();
  await page.getByLabel("Correo de contacto").fill(contact);
  await page.getByRole("button", { name: "Guardar contacto" }).click();
  await expect(page.getByText(contact)).toBeVisible();
  const saveButton = page.getByRole("button", { name: "Guardar cambios" });
  await saveButton.focus();
  await expect(saveButton).toBeFocused();
  await page.keyboard.press("Enter");

  await expect(
    page.getByText("Tu perfil se actualizó correctamente."),
  ).toBeVisible();
  await expect(page.getByLabel("Nombre personal o comercial")).toHaveValue(
    updatedName,
  );
  await expect(page.getByText(contact)).toBeVisible();

  await page.reload();
  await expect(page.getByLabel("Nombre personal o comercial")).toHaveValue(
    updatedName,
  );
  await expect(page.getByText(contact)).toBeVisible();
  await page.getByRole("button", { name: `Eliminar ${contact}` }).click();
  await expect(page.getByText(contact)).toHaveCount(0);
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.getByRole("link", { name: "Vista pública" }).click();
  await page
    .getByRole("link", { name: `Ver detalle de ${adTitle}` })
    .click();
  await expect(page).toHaveURL(
    /\/anuncios\/c92ef293-c3e2-49a8-8d8a-8099cbf8ff45$/,
  );
  await expect(page.getByText("Contacto original del anuncio")).toBeVisible();
  await expect(page.getByText("+51970111222")).toBeVisible();
  await expect(page.getByText("anuncio-hu10@example.com")).toBeVisible();
  await expect(page.getByText(updatedName)).toHaveCount(0);
  await expect(page.getByText(contact)).toHaveCount(0);
});

test("una sesión anónima no muestra el perfil", async ({ page }) => {
  await page.goto("/anunciante/perfil");

  await expect(page).toHaveURL(/\/iniciar-sesion$/);
  await expect(
    page.getByRole("heading", { name: "Iniciar sesión" }),
  ).toBeVisible();
  await expect(page.getByText("Negocio E2E inicial")).toHaveCount(0);
});
