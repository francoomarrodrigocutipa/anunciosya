import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../src/app/App";

const department = {
  id: "13862bd9-dcc8-4f11-9710-4302488ea245",
  code: "DEP",
  name: "Departamento Norte",
};
const province = {
  id: "b52c1b3c-9cc7-4f19-99f8-54775cbe06d5",
  department_id: department.id,
  code: "PROV",
  name: "Provincia Central",
};
const adId = "0fd716ad-dc51-4857-a3f0-53255576378b";
const summary = {
  id: adId,
  title: "Oportunidad laboral regional",
  category: "LABORAL",
  department: { id: department.id, name: department.name },
  province: { id: province.id, name: province.name },
  created_at: "2026-11-17T12:00:00Z",
};
const detail = {
  ...summary,
  description:
    "Descripción completa de una oportunidad laboral publicada en el catálogo.",
  contact_name: "Contacto del anuncio",
  contact_phone: "+51999123456",
  contact_email: "contacto@example.com",
  updated_at: "2026-11-17T12:00:00Z",
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function anonymousResponse(): Response {
  return jsonResponse(
    { error: { code: "http_error", message: "Autenticación requerida." } },
    401,
  );
}

function detailFetch(detailResponse: unknown = detail, detailStatus = 200) {
  return vi.fn(async (input: RequestInfo | URL) => {
    const url = new URL(String(input));
    if (url.pathname.endsWith("/auth/me")) {
      return anonymousResponse();
    }
    if (url.pathname.endsWith("/locations/departments")) {
      return jsonResponse([department]);
    }
    if (
      url.pathname.endsWith(
        `/locations/departments/${department.id}/provinces`,
      )
    ) {
      return jsonResponse([province]);
    }
    if (url.pathname.endsWith("/ads")) {
      return jsonResponse({
        items: [summary],
        page: Number(url.searchParams.get("page") ?? "1"),
        page_size: 20,
        total_items: 21,
        total_pages: 2,
      });
    }
    if (url.pathname.endsWith(`/ads/${adId}`)) {
      return jsonResponse(detailResponse, detailStatus);
    }
    if (url.pathname.includes("/ads/")) {
      return jsonResponse(detailResponse, detailStatus);
    }
    throw new Error(`Solicitud no simulada: ${url.toString()}`);
  });
}

describe("detalle público de anuncio", () => {
  beforeEach(() => {
    window.history.replaceState({}, "", `/anuncios/${adId}`);
  });

  it("abre desde resultados y vuelve conservando filtros y página", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", detailFetch());
    const search = `q=empleo&department_id=${department.id}&category=LABORAL&page=2`;
    window.history.replaceState({}, "", `/anuncios?${search}`);

    render(<App />);

    await user.click(
      await screen.findByRole("link", {
        name: `Ver detalle de ${summary.title}`,
      }),
    );
    expect(
      await screen.findByRole("heading", { name: summary.title }),
    ).toBeInTheDocument();
    expect(screen.getByText(detail.description)).toBeInTheDocument();
    expect(screen.getByText("Empleo")).toBeInTheDocument();
    expect(
      screen.getByText(`${department.name}, ${province.name}`),
    ).toBeInTheDocument();
    expect(screen.getByText(detail.contact_name)).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: `${detail.contact_phone} Abrir WhatsApp` }),
    ).toHaveAttribute(
      "href",
      "https://wa.me/51999123456",
    );
    expect(screen.queryByRole("link", { name: /Llamar/ })).not.toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Enviar correo" }),
    ).toHaveAttribute("href", `mailto:${detail.contact_email}`);
    expect(screen.queryByText(detail.contact_email)).not.toBeInTheDocument();

    await user.click(
      screen.getByRole("link", { name: "Volver a resultados" }),
    );

    await waitFor(() => {
      expect(window.location.pathname).toBe("/anuncios");
      expect(window.location.search).toBe(`?${search}`);
    });
    expect(
      await screen.findByRole("heading", { name: "Explorar anuncios" }),
    ).toBeInTheDocument();
  });

  it("muestra solo los medios de contacto disponibles en una visita directa", async () => {
    const user = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      detailFetch({ ...detail, contact_phone: undefined }),
    );

    const { container } = render(<App />);

    expect(
      await screen.findByRole("heading", { name: summary.title }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Enviar correo" }),
    ).toHaveAttribute("href", "mailto:contacto@example.com");
    expect(
      screen.queryByRole("link", { name: /Llamar/ }),
    ).not.toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /WhatsApp/ })).not.toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Volver a resultados" }),
    ).toHaveAttribute("href", "/anuncios");
    expect(screen.queryByRole("textbox")).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /enviar/i }),
    ).not.toBeInTheDocument();
    expect(container.querySelector(".min-w-0")).toBeInTheDocument();

    await user.click(screen.getByRole("link", { name: "Volver a resultados" }));
    expect(window.location.pathname).toBe("/anuncios");
  });

  it.each([
    ["999-123-456", "https://wa.me/51999123456"],
    ["+51 000 00 0025", null],
    ["1234567", null],
  ])("solo ofrece WhatsApp si se puede interpretar el número %s", async (phone, href) => {
    vi.stubGlobal("fetch", detailFetch({ ...detail, contact_phone: phone }));
    render(<App />);

    const number = await screen.findByText(phone);
    const link = screen.queryByRole("link", { name: /Abrir WhatsApp/ });
    if (href) {
      expect(link).toHaveAttribute("href", href);
      expect(link).toContainElement(number);
    } else {
      expect(link).toBeNull();
      expect(number.closest("a")).toBeNull();
    }
  });

  it.each([
    "11111111-1111-1111-1111-111111111111",
    "22222222-2222-2222-2222-222222222222",
  ])(
    "presenta el mismo estado seguro para un recurso no disponible (%s)",
    async (unavailableId) => {
      vi.stubGlobal(
        "fetch",
        detailFetch(
          {
            error: {
              code: "http_error",
              message: "Anuncio no disponible.",
            },
          },
          404,
        ),
      );
      window.history.replaceState({}, "", `/anuncios/${unavailableId}`);

      render(<App />);

      expect(
        await screen.findByRole("heading", {
          name: "Anuncio no disponible",
        }),
      ).toBeInTheDocument();
      expect(screen.queryByText(detail.description)).not.toBeInTheDocument();
      expect(screen.queryByText(detail.contact_name)).not.toBeInTheDocument();
      expect(
        screen.getByRole("link", { name: "Volver a anuncios" }),
      ).toHaveAttribute("href", "/anuncios");
    },
  );

  it("no muestra información parcial ante un error de carga", async () => {
    vi.stubGlobal(
      "fetch",
      detailFetch(
        {
          error: {
            code: "internal_error",
            message: "Ocurrió un error interno.",
          },
        },
        500,
      ),
    );

    render(<App />);

    expect(
      await screen.findByRole("alert"),
    ).toHaveTextContent("No fue posible cargar el anuncio.");
    expect(screen.queryByText(detail.description)).not.toBeInTheDocument();
    expect(screen.queryByText(detail.contact_name)).not.toBeInTheDocument();
  });
});
