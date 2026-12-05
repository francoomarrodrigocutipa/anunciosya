import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../src/app/App";

const advertiser = {
  id: "3d64eb5b-547b-4b34-93ed-af4399061e48",
  email: "anunciante@example.com",
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function unauthenticatedFetch(googleEnabled = false) {
  return vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    if (url.endsWith("/auth/me")) {
      return jsonResponse(
        { error: { code: "http_error", message: "Autenticación requerida." } },
        401,
      );
    }
    if (url.endsWith("/auth/register") && init?.method === "POST") {
      return jsonResponse(advertiser, 201);
    }
    if (url.endsWith("/auth/login") && init?.method === "POST") {
      return jsonResponse(advertiser);
    }
    if (url.endsWith("/auth/google/status")) {
      return jsonResponse({ enabled: googleEnabled });
    }
    if (url.endsWith("/auth/google/start") && init?.method === "POST") {
      return jsonResponse({ authorization_url: "#google-autorizacion" });
    }
    throw new Error(`Solicitud no simulada: ${url}`);
  });
}

describe("experiencias de autenticación", () => {
  beforeEach(() => {
    window.history.replaceState({}, "", "/anuncios");
  });

  it("permite explorar públicamente sin registro", async () => {
    vi.stubGlobal("fetch", unauthenticatedFetch());

    const { container } = render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Explorar anuncios" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Acceso público y gratuito")).toBeInTheDocument();
    expect(container.querySelector(".min-w-0")).toBeInTheDocument();
  });

  it("redirige una ruta privada al inicio de sesión", async () => {
    vi.stubGlobal("fetch", unauthenticatedFetch());
    window.history.replaceState({}, "", "/anunciante/panel");

    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Iniciar sesión" }),
    ).toBeInTheDocument();
  });

  it("ofrece un registro etiquetado y navegable por teclado", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", unauthenticatedFetch());
    window.history.replaceState({}, "", "/registro");

    render(<App />);

    const email = await screen.findByLabelText("Correo electrónico");
    const password = screen.getByLabelText("Contraseña");
    const submit = screen.getByRole("button", { name: "Crear cuenta" });
    expect(screen.queryByRole("button", { name: "Registrarse con Google" })).toBeNull();

    await user.click(email);
    await user.tab();
    expect(password).toHaveFocus();
    await user.tab();
    expect(screen.getByRole("button", { name: "Mostrar contraseña" })).toHaveFocus();
    await user.tab();
    expect(submit).toHaveFocus();
  });

  it("muestra los requisitos al escribir y permite revelar u ocultar la contraseña", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", unauthenticatedFetch());
    window.history.replaceState({}, "", "/registro");
    render(<App />);

    const password = await screen.findByLabelText("Contraseña");
    expect(password).toHaveAttribute("type", "password");
    expect(screen.getByText("Al menos un dígito")).toHaveTextContent("Pendiente:");
    await user.type(password, "Contraseña");
    expect(screen.getByText("Entre 8 y 128 caracteres")).toHaveTextContent("Cumplido:");
    expect(screen.getByText("Al menos una letra")).toHaveTextContent("Cumplido:");
    await user.type(password, "９");
    expect(screen.getByText("Al menos un dígito")).toHaveTextContent("Cumplido:");

    await user.click(screen.getByRole("button", { name: "Mostrar contraseña" }));
    expect(password).toHaveAttribute("type", "text");
    await user.click(screen.getByRole("button", { name: "Ocultar contraseña" }));
    expect(password).toHaveAttribute("type", "password");
    expect(password).toHaveValue("Contraseña９");
  });

  it.each([
    ["/registro", "register", "Registrarse con Google"],
    ["/iniciar-sesion", "login", "Iniciar sesión con Google"],
  ])("permite continuar con Google desde %s", async (path, action, name) => {
    const user = userEvent.setup();
    const fetchMock = unauthenticatedFetch(true);
    vi.stubGlobal("fetch", fetchMock);
    window.history.replaceState({}, "", path);

    render(<App />);
    await user.click(await screen.findByRole("button", { name }));

    await waitFor(() => expect(window.location.hash).toBe("#google-autorizacion"));
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/auth\/google\/start$/),
      expect.objectContaining({ method: "POST", body: JSON.stringify({ action }) }),
    );
  });

  it("indica cómo vincular Google si el correo ya pertenece a una cuenta", async () => {
    vi.stubGlobal("fetch", unauthenticatedFetch(true));
    window.history.replaceState({}, "", "/iniciar-sesion?google=existing_account");
    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      /entra con tu contraseña y vincula Google desde Mi perfil/i,
    );
  });

  it("registra sin iniciar sesión automáticamente", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", unauthenticatedFetch());
    window.history.replaceState({}, "", "/registro");

    render(<App />);

    await user.type(
      await screen.findByLabelText("Correo electrónico"),
      advertiser.email,
    );
    await user.type(screen.getByLabelText("Contraseña"), "ClaveSegura123");
    await user.click(screen.getByRole("button", { name: "Crear cuenta" }));

    expect(
      await screen.findByText("Tu cuenta fue creada. Ahora puedes iniciar sesión."),
    ).toBeInTheDocument();
    expect(window.localStorage?.length ?? 0).toBe(0);
  });

  it("inicia sesión y entra al panel sin guardar tokens en storage", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", unauthenticatedFetch());
    window.history.replaceState({}, "", "/iniciar-sesion");

    render(<App />);

    await user.type(
      await screen.findByLabelText("Correo electrónico"),
      advertiser.email,
    );
    await user.type(screen.getByLabelText("Contraseña"), "ClaveSegura123");
    await user.click(screen.getByRole("button", { name: "Iniciar sesión" }));

    expect(
      await screen.findByRole("heading", { name: "Panel del anunciante" }),
    ).toBeInTheDocument();
    expect(window.localStorage?.length ?? 0).toBe(0);
    expect(window.sessionStorage?.length ?? 0).toBe(0);
  });

  it("evita mostrar registro o login a una sesión activa", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        if (String(input).endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        throw new Error(`Solicitud no simulada: ${String(input)}`);
      }),
    );
    window.history.replaceState({}, "", "/registro");

    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Panel del anunciante" }),
    ).toBeInTheDocument();
  });

  it("cierra la sesión y vuelve a la experiencia pública", async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/auth/logout") && init?.method === "POST") {
          return new Response(null, { status: 204 });
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);
    document.cookie = "anunciosya_csrf=csrf-prueba; path=/";
    window.history.replaceState({}, "", "/cerrar-sesion");

    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Explorar anuncios" }),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.some(([input]) =>
        String(input).endsWith("/auth/logout"),
      ),
    ).toBe(true);
  });
});
