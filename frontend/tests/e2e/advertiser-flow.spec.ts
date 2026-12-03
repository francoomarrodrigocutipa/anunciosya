import { expect, test } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

test("registro, login, borrador y publicación con simulación", async ({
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
  await page.getByLabel("Contraseña").fill(password);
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

  await page.getByLabel("Título").fill(title);
  await page
    .getByLabel("Descripción")
    .fill("Descripción E2E suficientemente extensa para publicar el anuncio.");
  await page.getByLabel("Categoría").selectOption("INMUEBLES");
  await page.getByLabel("Departamento").selectOption({ label: "Lima" });
  await page.getByLabel("Provincia").selectOption({ label: "Huaral" });
  await page.getByLabel("Nombre de contacto").fill("Contacto E2E");
  await page.getByLabel("Correo de contacto").fill(email);
  await page.getByRole("button", { name: "Guardar borrador" }).click();

  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);
  await expect(page.getByText("El anuncio se guardó como borrador.")).toBeVisible();
  const privateCard = page
    .getByRole("heading", { name: title })
    .locator("xpath=ancestor::article");
  await expect(privateCard).toContainText("Borrador");
  await expect(privateCard).toContainText("Inmuebles");
  await expect(privateCard).toContainText("Lima, Huaral");
  await expect(page.getByRole("link", { name: title })).toHaveCount(0);

  const activationPath = await privateCard
    .getByRole("link", { name: "Publicar" })
    .getAttribute("href");
  await privateCard.getByRole("link", { name: "Publicar" }).click();
  await expect(page.getByRole("heading", { name: "Pago simulado" })).toBeVisible();
  await expect(page.getByText("Simulación sin cobro real")).toBeVisible();
  await expect(
    page.getByText("Demostración: no se realizará ningún cobro real."),
  ).toBeVisible();
  await expect(page.getByText("S/ 5.00")).toBeVisible();
  await page
    .getByRole("button", { name: "Confirmar simulación y publicar" })
    .click();

  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);
  await expect(page.getByText("El anuncio se publicó correctamente.")).toBeVisible();
  await expect(privateCard).toContainText("Público");
  await expect(privateCard.getByRole("link", { name: "Publicar" })).toHaveCount(0);
  await page.goto(activationPath as string);
  await expect(page.getByRole("heading", { name: "Publicación no disponible" })).toBeVisible();
  await expect(page.getByText("El anuncio ya está publicado.")).toBeVisible();
  await page.getByRole("link", { name: "Volver a mis anuncios" }).click();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.getByRole("link", { name: "Vista pública" }).click();
  await expect(
    page.getByRole("heading", { name: "Explorar anuncios" }),
  ).toBeVisible();
  await expect(page.getByRole("heading", { name: title })).toBeVisible();
});
