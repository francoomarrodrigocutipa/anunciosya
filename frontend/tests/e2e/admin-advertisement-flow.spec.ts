import { expect, test, type Page } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

const PASSWORD = "ClaveE2E2026";
const ADMIN_EMAIL = "hu05-admin@example.com";
const OWNER_EMAIL = "hu05-owner@example.com";
const IDS: Record<string, string> = {
  "chromium-desktop": "ca054475-6c04-4dc0-9560-926d9dfa0511",
  "chromium-mobile": "ca054475-6c04-4dc0-9560-926d9dfa0512",
  "chromium-tablet": "ca054475-6c04-4dc0-9560-926d9dfa0513",
};

async function login(page: Page, email: string) {
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill(email);
  await page.getByLabel("Contraseña").fill(PASSWORD);
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(/\/(anunciante\/panel|admin\/anuncios)$/);
}

async function logout(page: Page) {
  await page.getByRole("link", { name: "Cerrar sesión" }).click();
  await expect(page).toHaveURL(/\/anuncios$/);
}

test("acceso, filtros, retiro y visibilidad para el propietario", async ({
  page,
}, testInfo) => {
  const adId = IDS[testInfo.project.name];
  const title = `Anuncio moderable HU-05 ${testInfo.project.name}`;
  const reason = `Contenido engañoso confirmado en ${testInfo.project.name}.`;

  await page.goto("/admin/anuncios");
  await expect(
    page.getByRole("heading", { name: "Iniciar sesión" }),
  ).toBeVisible();

  await login(page, OWNER_EMAIL);
  await page.goto("/admin/anuncios");
  await expect(page).toHaveURL(/\/anunciante\/panel$/);
  await expect(
    page.getByRole("heading", { name: "Panel del anunciante" }),
  ).toBeVisible();
  await logout(page);

  await login(page, ADMIN_EMAIL);
  await expect(page).toHaveURL(/\/admin\/anuncios$/);
  await expect(
    page.getByRole("heading", { name: "Gestión administrativa de anuncios" }),
  ).toBeVisible();

  await page.getByLabel("Título o descripción").fill(title);
  await page.getByLabel("Estado").selectOption("PUBLIC");
  await page.getByLabel("Fuente").selectOption("ADVERTISER");
  await page.getByLabel("Categoría").selectOption("SERVICIOS");
  await page.getByLabel("Departamento").selectOption({ label: "Lima" });
  await page.getByLabel("Provincia").selectOption({ label: "Huaral" });
  await page.getByRole("button", { name: "Buscar anuncios" }).click();
  const card = page
    .getByRole("heading", { name: title })
    .locator("xpath=ancestor::article");
  await expect(page.getByRole("heading", { name: title })).toBeVisible();
  await card.getByRole("link", { name: "Revisar anuncio" }).click();

  await expect(page).toHaveURL(new RegExp(`/admin/anuncios/${adId}$`));
  await page.getByRole("button", { name: "Retirar anuncio" }).click();
  const dialog = page.getByRole("alertdialog", { name: "Retirar anuncio" });
  await expect(
    dialog.getByRole("button", { name: "Confirmar retiro" }),
  ).toBeDisabled();
  await dialog.getByLabel("Motivo del retiro").fill(reason);
  await dialog.getByRole("button", { name: "Confirmar retiro" }).click();
  await expect(
    page.getByText(
      "El anuncio fue retirado y dejó de estar disponible públicamente.",
    ),
  ).toBeVisible();
  await expect(page.getByText(reason)).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.goto(`/anuncios/${adId}`);
  await expect(
    page.getByRole("heading", { name: "Anuncio no disponible" }),
  ).toBeVisible();

  await page.goto("/cerrar-sesion");
  await expect(page).toHaveURL(/\/anuncios$/);
  await login(page, OWNER_EMAIL);
  await page.goto("/anunciante/anuncios");
  const ownerCard = page
    .getByRole("heading", { name: title })
    .locator("xpath=ancestor::article");
  await expect(ownerCard.getByText("Retirado")).toBeVisible();
  await expect(ownerCard.getByText(reason)).toBeVisible();
  await expect(ownerCard.getByRole("link", { name: "Publicar" })).toHaveCount(0);
  await expect(ownerCard.getByRole("link", { name: "Editar" })).toHaveCount(0);
  await expect(ownerCard.getByRole("button", { name: "Eliminar" })).toHaveCount(0);
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);
});
