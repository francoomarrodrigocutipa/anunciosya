import { render, screen, within } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../src/app/App";

const advertiser = {
  id: "3d64eb5b-547b-4b34-93ed-af4399061e48",
  email: "anunciante@example.com",
  role: "ADVERTISER",
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("dashboard de vigencia del anunciante", () => {
  beforeEach(() => {
    window.history.replaceState({}, "", "/anunciante/panel");
  });

  it("muestra conteos activos, próximos y vencidos, incluidos ceros", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) return jsonResponse(advertiser);
        if (url.endsWith("/advertiser/ads/expiration-summary")) {
          return jsonResponse({ active: 2, expiring_soon: 0, expired: 1 });
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );

    render(<App />);

    const summary = await screen.findByRole("heading", {
      name: "Resumen de tus anuncios",
    });
    const section = summary.closest("section");
    expect(section).not.toBeNull();
    expect(
      await within(section as HTMLElement).findByText("Activos"),
    ).toBeInTheDocument();
    expect(
      within(section as HTMLElement).getByText("Próximos a vencer"),
    ).toBeInTheDocument();
    expect(within(section as HTMLElement).getByText("Vencidos")).toBeInTheDocument();
    expect(within(section as HTMLElement).getByText("2")).toBeInTheDocument();
    expect(within(section as HTMLElement).getByText("0")).toBeInTheDocument();
    expect(within(section as HTMLElement).getByText("1")).toBeInTheDocument();
  });

  it("informa el error sin inventar conteos", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) return jsonResponse(advertiser);
        if (url.endsWith("/advertiser/ads/expiration-summary")) {
          return jsonResponse({ error: { message: "Error" } }, 500);
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );

    render(<App />);

    expect(
      await screen.findByText(
        "No fue posible cargar el resumen de vigencia. Inténtalo nuevamente.",
      ),
    ).toHaveAttribute("role", "alert");
    expect(screen.queryByText("Próximos a vencer")).not.toBeInTheDocument();
  });
});
