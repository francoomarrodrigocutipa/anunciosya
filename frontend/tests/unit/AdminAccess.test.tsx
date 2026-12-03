import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../src/app/App";

const admin = {
  id: "85b4b4a3-486e-4ed0-aad2-e70a241d5706",
  email: "admin@example.com",
  role: "ADMIN",
};
const advertiser = {
  id: "3d64eb5b-547b-4b34-93ed-af4399061e48",
  email: "advertiser@example.com",
  role: "ADVERTISER",
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("acceso administrativo", () => {
  beforeEach(() => {
    window.history.replaceState({}, "", "/admin/anuncios");
  });

  it("muestra carga mientras comprueba la sesión", () => {
    vi.stubGlobal("fetch", vi.fn(() => new Promise<Response>(() => undefined)));
    render(<App />);
    expect(screen.getByRole("status")).toHaveTextContent("Comprobando sesión");
  });

  it("redirige al login sin sesión", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        jsonResponse(
          { error: { code: "http_error", message: "Autenticación requerida." } },
          401,
        ),
      ),
    );
    render(<App />);
    expect(
      await screen.findByRole("heading", { name: "Iniciar sesión" }),
    ).toBeInTheDocument();
  });

  it("rechaza una sesión de anunciante", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        if (String(input).endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        throw new Error(`Solicitud no simulada: ${String(input)}`);
      }),
    );
    render(<App />);
    expect(
      await screen.findByRole("heading", { name: "Panel del anunciante" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("heading", { name: "Gestión administrativa de anuncios" }),
    ).not.toBeInTheDocument();
  });

  it("permite a ADMIN alcanzar el panel", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(admin);
        }
        if (url.endsWith("/admin/ads")) {
          return jsonResponse({
            items: [],
            page: 1,
            page_size: 20,
            total_items: 0,
            total_pages: 0,
          });
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([]);
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    render(<App />);
    expect(
      await screen.findByRole("heading", {
        name: "Gestión administrativa de anuncios",
      }),
    ).toBeInTheDocument();
  });
});
