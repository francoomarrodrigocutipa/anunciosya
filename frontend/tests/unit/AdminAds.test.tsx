import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../src/app/App";

const admin = {
  id: "85b4b4a3-486e-4ed0-aad2-e70a241d5706",
  email: "admin@example.com",
  role: "ADMIN",
};
const department = {
  id: "13862bd9-dcc8-4f11-9710-4302488ea245",
  code: "LIM",
  name: "Lima",
};
const province = {
  id: "b52c1b3c-9cc7-4f19-99f8-54775cbe06d5",
  department_id: department.id,
  code: "HUA",
  name: "Huaral",
};
const ad = {
  id: "0fd716ad-dc51-4857-a3f0-53255576378b",
  source: "ADVERTISER",
  status: "PUBLIC",
  title: "Servicio técnico regional",
  description: "Brindamos asistencia técnica profesional en toda la provincia.",
  category: "SERVICIOS",
  department: { id: department.id, name: department.name },
  province: { id: province.id, name: province.name },
  contact_name: "Equipo técnico",
  contact_phone: "+51999123456",
  contact_email: "contacto@example.com",
  created_at: "2026-11-17T12:00:00Z",
  updated_at: "2026-11-17T12:00:00Z",
  published_at: "2026-11-17T12:00:00Z",
  owner: {
    id: "3d64eb5b-547b-4b34-93ed-af4399061e48",
    email: "advertiser@example.com",
  },
  retirement: null,
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("gestión administrativa de anuncios", () => {
  beforeEach(() => {
    document.cookie = "anunciosya_csrf=csrf-prueba; path=/";
    window.history.replaceState({}, "", "/admin/anuncios");
  });

  it("lista, busca y combina filtros", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith("/auth/me")) return jsonResponse(admin);
      if (url.endsWith("/locations/departments")) {
        return jsonResponse([department]);
      }
      if (
        url.endsWith(`/locations/departments/${department.id}/provinces`)
      ) {
        return jsonResponse([province]);
      }
      if (url.includes("/admin/ads")) {
        return jsonResponse({
          items: [ad],
          page: 1,
          page_size: 20,
          total_items: 1,
          total_pages: 1,
        });
      }
      throw new Error(`Solicitud no simulada: ${url}`);
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    expect(await screen.findByText(ad.title)).toBeInTheDocument();
    await user.type(screen.getByLabelText("Título o descripción"), "técnico");
    await user.selectOptions(screen.getByLabelText("Estado"), "PUBLIC");
    await user.selectOptions(screen.getByLabelText("Fuente"), "ADVERTISER");
    await user.selectOptions(screen.getByLabelText("Categoría"), "SERVICIOS");
    await user.selectOptions(screen.getByLabelText("Departamento"), department.id);
    await user.selectOptions(await screen.findByLabelText("Provincia"), province.id);
    await user.click(screen.getByRole("button", { name: "Buscar anuncios" }));

    await waitFor(() => {
      const urls = fetchMock.mock.calls.map(([input]) => String(input));
      expect(
        urls.some(
          (url) =>
            url.includes("q=t%C3%A9cnico") &&
            url.includes("status=PUBLIC") &&
            url.includes("source=ADVERTISER") &&
            url.includes("category=SERVICIOS") &&
            url.includes(`department_id=${department.id}`) &&
            url.includes(`province_id=${province.id}`),
        ),
      ).toBe(true);
    });
  });

  it("muestra estado vacío y errores de carga", async () => {
    let fail = false;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) return jsonResponse(admin);
        if (url.endsWith("/locations/departments")) return jsonResponse([]);
        if (url.includes("/admin/ads")) {
          if (fail) {
            return jsonResponse(
              { error: { code: "internal_error", message: "Error interno." } },
              500,
            );
          }
          return jsonResponse({
            items: [],
            page: 1,
            page_size: 20,
            total_items: 0,
            total_pages: 0,
          });
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    const { unmount } = render(<App />);
    expect(await screen.findByText("No hay coincidencias")).toBeInTheDocument();
    unmount();

    fail = true;
    render(<App />);
    expect(
      await screen.findByText(
        "No fue posible cargar los anuncios administrativos.",
      ),
    ).toBeInTheDocument();
  });

  it("navega por páginas administrativas", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith("/auth/me")) return jsonResponse(admin);
      if (url.endsWith("/locations/departments")) return jsonResponse([]);
      if (url.includes("/admin/ads")) {
        const secondPage = url.includes("page=2");
        return jsonResponse({
          items: [{ ...ad, title: secondPage ? "Anuncio segunda página" : ad.title }],
          page: secondPage ? 2 : 1,
          page_size: 20,
          total_items: 21,
          total_pages: 2,
        });
      }
      throw new Error(`Solicitud no simulada: ${url}`);
    });
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);

    expect(await screen.findByText(ad.title)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Siguiente" }));

    expect(await screen.findByText("Anuncio segunda página")).toBeInTheDocument();
    expect(screen.getByText("Página 2 de 2")).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.some(([input]) => String(input).includes("page=2")),
    ).toBe(true);
  });

  it("exige motivo, permite cancelar y retira con un solo envío", async () => {
    const user = userEvent.setup();
    let retireRequests = 0;
    const retiredAd = {
      ...ad,
      status: "RETIRED",
      updated_at: "2026-11-27T12:00:00Z",
      retirement: {
        reason: "Contenido fraudulento confirmado.",
        retired_at: "2026-11-27T12:00:00Z",
        administrator_id: admin.id,
      },
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) return jsonResponse(admin);
        if (url.endsWith(`/admin/ads/${ad.id}/retire`)) {
          retireRequests += 1;
          return jsonResponse(retiredAd);
        }
        if (url.endsWith(`/admin/ads/${ad.id}`) && !init?.method) {
          return jsonResponse(ad);
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    window.history.replaceState({}, "", `/admin/anuncios/${ad.id}`);
    render(<App />);

    await user.click(
      await screen.findByRole("button", { name: "Retirar anuncio" }),
    );
    let dialog = screen.getByRole("alertdialog", { name: "Retirar anuncio" });
    expect(
      within(dialog).getByRole("button", { name: "Confirmar retiro" }),
    ).toBeDisabled();
    await user.click(within(dialog).getByRole("button", { name: "Cancelar" }));
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
    expect(retireRequests).toBe(0);

    await user.click(screen.getByRole("button", { name: "Retirar anuncio" }));
    dialog = screen.getByRole("alertdialog", { name: "Retirar anuncio" });
    await user.type(
      within(dialog).getByLabelText("Motivo del retiro"),
      "Contenido fraudulento confirmado.",
    );
    await user.click(
      within(dialog).getByRole("button", { name: "Confirmar retiro" }),
    );

    expect(
      await screen.findByText(
        "El anuncio fue retirado y dejó de estar disponible públicamente.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByText("Historial de retiro")).toBeInTheDocument();
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
    expect(retireRequests).toBe(1);
  });

  it("mantiene el diálogo y no muestra éxito cuando el retiro falla", async () => {
    const user = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) return jsonResponse(admin);
        if (url.endsWith(`/admin/ads/${ad.id}/retire`)) {
          return jsonResponse(
            {
              error: {
                code: "ad_already_retired",
                message: "El anuncio ya fue retirado.",
              },
            },
            409,
          );
        }
        if (url.endsWith(`/admin/ads/${ad.id}`) && !init?.method) {
          return jsonResponse(ad);
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    window.history.replaceState({}, "", `/admin/anuncios/${ad.id}`);
    render(<App />);
    await user.click(
      await screen.findByRole("button", { name: "Retirar anuncio" }),
    );
    const dialog = screen.getByRole("alertdialog");
    await user.type(
      within(dialog).getByLabelText("Motivo del retiro"),
      "Motivo administrativo.",
    );
    await user.click(
      within(dialog).getByRole("button", { name: "Confirmar retiro" }),
    );
    expect(
      await within(dialog).findByText("El anuncio ya fue retirado."),
    ).toBeInTheDocument();
    expect(
      screen.queryByText(
        "El anuncio fue retirado y dejó de estar disponible públicamente.",
      ),
    ).not.toBeInTheDocument();
  });
});
