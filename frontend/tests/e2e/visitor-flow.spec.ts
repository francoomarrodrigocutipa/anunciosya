import { expect, test } from "@playwright/test";

import {
  expectNoAccessibilityViolations,
  expectNoHorizontalOverflow,
} from "./helpers";

test("búsqueda, filtros, detalle, contacto y retorno sin registro", async ({
  page,
}) => {
  await page.goto("/anuncios");

  await expect(
    page.getByRole("heading", { name: "Explorar anuncios" }),
  ).toBeVisible();
  await expect(page.getByText(/\d+ anuncios encontrados/)).toBeVisible();
  await page.getByLabel("Departamento").selectOption({ label: "Ayacucho" });
  await page.getByLabel("Provincia").selectOption({ label: "Huamanga" });
  await page.getByLabel("Categoría").selectOption("VEHICULOS");
  await page.getByRole("button", { name: "Aplicar filtros" }).click();

  await expect(page).toHaveURL(/department_id=/);
  await expect(page).toHaveURL(/province_id=/);
  await expect(page).toHaveURL(/category=VEHICULOS/);
  await expect(page.getByText("1 anuncio encontrado")).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Bicicleta montañera aro 29" }),
  ).toBeVisible();
  const filteredUrl = page.url();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page
    .getByRole("link", { name: "Ver detalle de Bicicleta montañera aro 29" })
    .click();
  await expect(
    page.getByRole("heading", { name: "Bicicleta montañera aro 29" }),
  ).toBeVisible();
  await expect(
    page.getByText(
      "Bicicleta aro 29 con marco de aluminio, frenos de disco y 21 velocidades. Poco uso y lista para recorrido.",
    ),
  ).toBeVisible();
  await expect(page.getByText("Contacto de demostración")).toBeVisible();
  await expect(page.getByRole("link", { name: /Llamar al/ })).toHaveAttribute(
    "href",
    "tel:+51 000 00 0025",
  );
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.getByRole("link", { name: "Volver a resultados" }).click();
  await expect(page).toHaveURL(filteredUrl);
  await expect(page.getByText("1 anuncio encontrado")).toBeVisible();
});
