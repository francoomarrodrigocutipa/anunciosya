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
  const keywords = page.getByRole("combobox", { name: "¿Qué buscas?" });
  const location = page.getByRole("button", { name: /^Ubicación/ });
  await keywords.click();
  await expect(page.getByRole("listbox", { name: "Sugerencias de búsqueda" })).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);
  await page.getByRole("option", { name: "Bicicleta", exact: true }).click();
  await expect(keywords).toHaveValue("Bicicleta");
  await keywords.fill("BICICLETA aluminio");
  await location.click();
  await page.getByLabel("Departamento").selectOption({ label: "Ayacucho" });
  await page.getByLabel("Provincia").selectOption({ label: "Huamanga (Ayacucho)" });
  await page.getByRole("button", { name: "Listo" }).click();
  await expect(location).toHaveAccessibleName("Ubicación Huamanga, Ayacucho");
  await page.getByLabel("Categoría").selectOption("VEHICULOS");
  await page.getByRole("button", { name: "Buscar", exact: true }).click();

  await expect(page).toHaveURL(/department_id=/);
  await expect(page).toHaveURL(/province_id=/);
  await expect(page).toHaveURL(/category=VEHICULOS/);
  await expect(page).toHaveURL(/q=BICICLETA\+aluminio/);
  await expect(page.getByText("1 anuncio encontrado")).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Bicicleta montañera aro 29" }),
  ).toBeVisible();
  await expect(page.getByText(/S\/\s*550\.00/)).toBeVisible();
  const filteredUrl = page.url();
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page
    .getByRole("link", { name: "Ver detalle de Bicicleta montañera aro 29" })
    .click();
  await expect(
    page.getByRole("heading", { name: "Bicicleta montañera aro 29" }),
  ).toBeVisible();
  const description = page.getByRole("region", { name: "Descripción" });
  await expect(description).toContainText("Cuadro de aluminio, talla M");
  await expect(description).toContainText("Alameda Valdelirios");
  await expect(description).toContainText("Anuncio de demostración");
  await expect(page.getByText("Contacto del anuncio")).toBeVisible();
  await expect(page.getByText(/S\/\s*550\.00/)).toBeVisible();
  await expect(page.getByText("+51 000 00 0025", { exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: /Llamar|WhatsApp/ })).toHaveCount(0);
  await expectNoHorizontalOverflow(page);
  await expectNoAccessibilityViolations(page);

  await page.getByRole("link", { name: "Volver a resultados" }).click();
  await expect(page).toHaveURL(filteredUrl);
  await expect(page.getByText("1 anuncio encontrado")).toBeVisible();

  await page.getByRole("button", { name: "Limpiar filtros" }).click();
  await location.click();
  await page.getByLabel("Departamento").selectOption({ label: "Ucayali" });
  await page.getByLabel("Provincia").selectOption({ label: "Coronel Portillo (Pucallpa)" });
  await page.getByRole("button", { name: "Listo" }).click();
  await page.getByRole("button", { name: "Buscar", exact: true }).click();
  await expect(page.getByText("No encontramos anuncios con esos filtros.")).toBeVisible();
});
