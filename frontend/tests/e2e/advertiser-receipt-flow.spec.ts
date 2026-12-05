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

test("el envío del comprobante conserva el anuncio privado", async ({
  page, request,
}, testInfo) => {
  const draftId = DRAFTS[testInfo.project.name];
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill("hu04-owner@example.com");
  await page.getByLabel("Contraseña").fill("ClaveE2E2026");
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(/\/anunciante\/panel$/);

  await page.goto(`/anunciante/anuncios/${draftId}/activar`);
  await expect(page.getByRole("heading", { name: "Comprobante de pago" })).toBeVisible();
  await expect(page.getByText("S/ 5.00")).toBeVisible();
  await expect(page.getByRole("img", { name: "Código QR" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Descargar QR" })).toHaveAttribute(
    "download",
    "anunciosya-qr.svg",
  );
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  const image = await page.getByRole("heading", { name: "Resumen del pago" }).screenshot();
  await page.getByLabel("Número de operación").fill("00001234");
  await page.getByLabel("Imagen del comprobante").setInputFiles({
    name: "comprobante-prueba.png",
    mimeType: "image/png",
    buffer: image,
  });
  await page.getByRole("button", { name: "Enviar comprobante" }).click();
  await expect(page.getByRole("heading", { name: "En revisión" })).toBeVisible();
  await expect(page.getByText("00001234")).toBeVisible();
  const receiptLink = await page.getByRole("link", { name: "Abrir mi comprobante" }).getAttribute("href");
  expect(receiptLink).not.toBeNull();
  const ownerImage = await page.request.get(receiptLink!);
  expect(ownerImage.ok()).toBe(true);
  expect(ownerImage.headers()["content-type"]).toBe("image/jpeg");
  expect((await request.get(receiptLink!)).status()).toBe(401);
  expect((await request.get(`http://127.0.0.1:8001/api/v1/ads/${draftId}`)).status()).toBe(404);
  await page.getByRole("link", { name: "Volver a mis anuncios" }).click();
  await expect(page).toHaveURL(/\/anunciante\/anuncios$/);
  await page.reload();
  const card = page
    .getByRole("heading", {
      name: `Borrador publicable HU-04 ${testInfo.project.name}`,
    })
    .locator("xpath=ancestor::article");
  await expect(card).toContainText("En revisión");
  await expect(card.getByRole("link", { name: "Ver comprobante" })).toBeVisible();
  await expect(card.getByRole("link", { name: "Editar" })).toHaveCount(0);
  await expect(card.getByRole("button", { name: "Eliminar" })).toHaveCount(0);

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
