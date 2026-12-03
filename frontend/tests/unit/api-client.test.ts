import { beforeEach, describe, expect, it, vi } from "vitest";

import { apiRequest } from "../../src/lib/api/client";

describe("cliente REST", () => {
  beforeEach(() => {
    document.cookie = "anunciosya_csrf=csrf-prueba; path=/";
  });

  it("envía credenciales y protección CSRF en escrituras", async () => {
    const fetchMock = vi.fn(
      async (_input: RequestInfo | URL, _init?: RequestInit) => {
      return new Response(null, { status: 204 });
      },
    );
    vi.stubGlobal("fetch", fetchMock);

    await apiRequest<void>("/auth/logout", { method: "POST" });

    const [, init] = fetchMock.mock.calls[0];
    expect(init).toBeDefined();
    if (!init) {
      throw new Error("La solicitud no incluyó opciones.");
    }
    const headers = init.headers as Headers;
    expect(init.credentials).toBe("include");
    expect(headers.get("X-CSRF-Token")).toBe("csrf-prueba");
  });
});
