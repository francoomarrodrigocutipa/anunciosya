import { expect, test, type Page } from "@playwright/test";

import { expectNoAccessibilityViolations, expectNoHorizontalOverflow } from "./helpers";

async function login(page: Page, email: string, destination = "/anunciante/panel") {
  await page.goto("/iniciar-sesion");
  await page.getByLabel("Correo electrónico").fill(email);
  await page.getByLabel("Contraseña").fill("ClaveE2E2026");
  await page.getByRole("button", { name: "Iniciar sesión" }).click();
  await expect(page).toHaveURL(destination);
}

test("el revisor rechaza un comprobante, valida la corrección y publica el anuncio", async ({
  page,
  browser,
  baseURL,
  request,
}, testInfo) => {
  test.setTimeout(60_000);
  const title = `Validación de pagos HU-11 ${testInfo.project.name}`;
  const reference = `HU11-${testInfo.project.name}-${Date.now()}`;
  const reason = "Adjunta una imagen donde se pueda leer la operación.";

  await login(page, "hu04-owner@example.com");
  await expect(page.getByRole("link", { name: "Revisar pagos" })).toHaveCount(0);
  await page.goto("/revision/pagos");
  await expect(page.getByRole("alert")).toHaveText("No tienes permiso para revisar pagos.");

  await page.goto("/anunciante/anuncios/nuevo");
  await page.getByLabel("Título").fill(title);
  await page.getByLabel("Descripción").fill("Borrador preparado para revisar un comprobante y validar su publicación.");
  await page.getByLabel("Categoría").selectOption("LABORAL");
  await page.getByLabel("Precio (opcional)").fill("1500");
  await page.getByRole("button", { name: "Continuar" }).click();
  await page.getByLabel("Departamento").selectOption({ label: "Lima" });
  await page.getByLabel("Provincia").selectOption({ label: "Huaral" });
  await page.getByRole("button", { name: "Continuar" }).click();
  const newContactPhone = page.getByLabel("Teléfono", { exact: true });
  const addContact = page.getByRole("button", { name: "Agregar contacto" });
  await expect(newContactPhone.or(addContact)).toBeVisible();
  if (await addContact.isVisible()) await addContact.click();
  await newContactPhone.fill("+51999999111");
  await page.getByRole("button", { name: "Guardar contacto" }).click();
  await page.getByRole("button", { name: "Guardar borrador" }).click();
  const card = page.getByRole("article").filter({ has: page.getByRole("heading", { name: title }) });
  await expect(card).toContainText(/S\/\s*1,500\.00/);
  await card.getByRole("link", { name: "Enviar comprobante" }).click();
  const adId = page.url().match(/\/anuncios\/([^/]+)\/activar$/)?.[1];
  expect(adId).toBeDefined();
  const publicPath = `http://127.0.0.1:8001/api/v1/ads/${adId}`;
  const voucher = await page.getByRole("heading", { name: "Resumen del pago" }).screenshot();
  await page.getByLabel("Número de operación").fill(reference);
  await page.getByLabel("Imagen del comprobante").setInputFiles({
    name: "prueba.png", mimeType: "image/png", buffer: voucher,
  });
  await page.getByRole("button", { name: "Enviar comprobante" }).click();
  await expect(page.getByRole("heading", { name: "En revisión" })).toBeVisible();
  expect((await request.get(publicPath)).status()).toBe(404);

  const reviewerContext = await browser.newContext({ baseURL, viewport: page.viewportSize() });
  try {
    const reviewer = await reviewerContext.newPage();
    await login(reviewer, "hu11-reviewer@example.com", "/revision/pagos");
    await expect(reviewer.getByRole("link", { name: /Crear anuncio|Mis anuncios|Mi perfil|Vista pública/ })).toHaveCount(0);
    for (const path of ["/anunciante/anuncios/nuevo", "/anunciante/perfil", "/anunciante/anuncios", "/anuncios"]) {
      await reviewer.goto(path);
      await expect(reviewer).toHaveURL("/revision/pagos");
    }
    await expect(reviewer.getByRole("heading", { name: "Revisión de pagos" })).toBeVisible();
    await expectNoHorizontalOverflow(reviewer);
    await expectNoAccessibilityViolations(reviewer);

    const pendingReceipt = reviewer.getByRole("listitem").filter({ hasText: title });
    await expect(pendingReceipt).toContainText(reference);
    await pendingReceipt.getByRole("link", { name: "Revisar comprobante" }).click();
    await expect(reviewer.getByRole("img", { name: /Abrir imagen/ })).toBeVisible();
    await expectNoHorizontalOverflow(reviewer);
    await expectNoAccessibilityViolations(reviewer);
    await reviewer.getByRole("button", { name: "Rechazar", exact: true }).click();
    await reviewer.getByLabel("Motivo del rechazo").fill(reason);
    await reviewer.getByRole("button", { name: "Rechazar comprobante" }).click();
    await expect(reviewer.getByRole("status")).toContainText("Pago rechazado");
    expect((await request.get(publicPath)).status()).toBe(404);

    await page.getByRole("button", { name: "Actualizar estado" }).click();
    await expect(page.getByRole("heading", { name: "Pago rechazado" })).toBeVisible();
    await expect(page.getByRole("status")).toContainText(reason);
    await page.getByLabel("Imagen del comprobante").setInputFiles({
      name: "corregido.png", mimeType: "image/png", buffer: voucher,
    });
    await page.getByRole("button", { name: "Reenviar comprobante" }).click();
    await expect(page.getByRole("heading", { name: "En revisión" })).toBeVisible();

    await reviewer.getByRole("link", { name: "Volver a la bandeja" }).click();
    await pendingReceipt.getByRole("link", { name: "Revisar comprobante" }).click();
    await reviewer.getByLabel("Número de operación del abono").fill(reference);
    await reviewer.getByLabel("Fecha del abono").fill("2026-01-01");
    await reviewer.getByRole("checkbox", { name: /Confirmo que verifiqué/ }).check();
    await reviewer.getByRole("button", { name: "Aprobar y publicar" }).click();
    await expect(reviewer.getByRole("status")).toContainText("Pago aprobado");
    await reviewer.getByRole("link", { name: "Volver a la bandeja" }).click();
    await reviewer.getByRole("button", { name: "Aprobados" }).click();
    await expect(pendingReceipt).toContainText(reference);

    const published = await request.get(publicPath);
    expect(published.status()).toBe(200);
    expect((await published.json()).price).toBe("1500.00");
    await page.getByRole("button", { name: "Actualizar estado" }).click();
    await expect(page.getByRole("heading", { name: "Pago aprobado" })).toBeVisible();
    await page.getByRole("link", { name: "Volver a mis anuncios" }).click();
    await expect(card).toContainText("Público");
    await expect(card).toContainText("15 días restantes");
    await reviewer.getByRole("link", { name: "Cerrar sesión" }).click();
    await expect(reviewer).toHaveURL("/anuncios");
  } finally {
    await reviewerContext.close();
  }
});
