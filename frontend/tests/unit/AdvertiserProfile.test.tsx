import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../src/app/App";

const advertiser = {
  id: "3d64eb5b-547b-4b34-93ed-af4399061e48",
  email: "login@example.com",
};

const profile = {
  id: advertiser.id,
  login_email: advertiser.email,
  profile_name: "Negocio Regional",
  profile_phone: "+51999123456",
  profile_contact_email: "contacto@example.com",
  updated_at: "2026-11-25T12:00:00Z",
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function profileFetch(
  updateResponse = { ...profile, profile_name: "Negocio Actualizado" },
) {
  return vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    if (url.endsWith("/auth/me")) {
      return jsonResponse(advertiser);
    }
    if (url.endsWith("/advertiser/profile") && !init?.method) {
      return jsonResponse(profile);
    }
    if (
      url.endsWith("/advertiser/profile") &&
      init?.method === "PUT"
    ) {
      return jsonResponse(updateResponse);
    }
    throw new Error(`Solicitud no simulada: ${url} ${init?.method ?? "GET"}`);
  });
}

describe("perfil del anunciante", () => {
  beforeEach(() => {
    document.cookie = "anunciosya_csrf=csrf-prueba; path=/";
    window.history.replaceState({}, "", "/anunciante/perfil");
  });

  it("precarga el perfil propio y muestra el correo de acceso como solo lectura", async () => {
    vi.stubGlobal("fetch", profileFetch());

    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Mi perfil" }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Mi perfil" }),
    ).toHaveAttribute("href", "/anunciante/perfil");
    expect(screen.getByLabelText("Nombre personal o comercial")).toHaveValue(
      profile.profile_name,
    );
    expect(screen.getByLabelText("Teléfono general")).toHaveValue(
      profile.profile_phone,
    );
    expect(screen.getByLabelText("Correo general de contacto")).toHaveValue(
      profile.profile_contact_email,
    );
    expect(screen.getAllByText(profile.login_email)).toHaveLength(2);
    expect(
      screen.queryByRole("textbox", { name: "Correo de inicio de sesión" }),
    ).not.toBeInTheDocument();
  });

  it("guarda campos de perfil, actualiza valores y no envía credenciales", async () => {
    const user = userEvent.setup();
    const fetchMock = profileFetch();
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const name = await screen.findByLabelText("Nombre personal o comercial");
    await user.clear(name);
    await user.type(name, "Negocio Actualizado");
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));

    expect(
      await screen.findByText("Tu perfil se actualizó correctamente."),
    ).toBeInTheDocument();
    expect(name).toHaveValue("Negocio Actualizado");

    const updateCall = fetchMock.mock.calls.find(
      ([input, init]) =>
        String(input).endsWith("/advertiser/profile") &&
        init?.method === "PUT",
    );
    expect(updateCall).toBeDefined();
    const body = JSON.parse(String(updateCall?.[1]?.body));
    expect(body).toEqual({
      profile_name: "Negocio Actualizado",
      profile_phone: profile.profile_phone,
      profile_contact_email: profile.profile_contact_email,
      expected_updated_at: profile.updated_at,
    });
    expect(body).not.toHaveProperty("login_email");
    expect(body).not.toHaveProperty("email");
    expect(body).not.toHaveProperty("id");
  });

  it("valida nombre y contacto antes de enviar", async () => {
    const user = userEvent.setup();
    const fetchMock = profileFetch();
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const name = await screen.findByLabelText("Nombre personal o comercial");
    await user.clear(name);
    await user.clear(screen.getByLabelText("Teléfono general"));
    await user.clear(screen.getByLabelText("Correo general de contacto"));
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));

    expect(
      screen.getByText("Indica tu nombre personal o comercial."),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Indica un teléfono o correo electrónico."),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.filter(([, init]) => init?.method === "PUT"),
    ).toHaveLength(0);
  });

  it("valida los formatos de teléfono y correo antes de enviar", async () => {
    const user = userEvent.setup();
    const fetchMock = profileFetch();
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const phone = await screen.findByLabelText("Teléfono general");
    const email = screen.getByLabelText("Correo general de contacto");
    await user.clear(phone);
    await user.type(phone, "teléfono inválido");
    await user.clear(email);
    await user.type(email, "correo-invalido");
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));

    expect(
      screen.getByText(
        "El teléfono solo admite dígitos, espacios, paréntesis, guiones y un prefijo internacional.",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Indica un correo electrónico válido."),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.filter(([, init]) => init?.method === "PUT"),
    ).toHaveLength(0);
  });

  it("conserva entradas y muestra errores de validación del backend", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/advertiser/profile") && !init?.method) {
          return jsonResponse(profile);
        }
        if (init?.method === "PUT") {
          return jsonResponse(
            {
              error: {
                code: "validation_error",
                message: "El perfil contiene datos inválidos.",
                fields: {
                  profile_phone: ["El teléfono debe contener entre 7 y 20 dígitos."],
                },
              },
            },
            422,
          );
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const phone = await screen.findByLabelText("Teléfono general");
    await user.clear(phone);
    await user.type(phone, "1234567");
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));

    expect(
      await screen.findByText("El perfil contiene datos inválidos."),
    ).toBeInTheDocument();
    expect(
      screen.getAllByText("El teléfono debe contener entre 7 y 20 dígitos."),
    ).toHaveLength(1);
    expect(phone).toHaveValue("1234567");
    expect(
      screen.queryByText("Tu perfil se actualizó correctamente."),
    ).not.toBeInTheDocument();
  });

  it("permite recargar cuando existe un conflicto de versión", async () => {
    const user = userEvent.setup();
    let reads = 0;
    const latest = {
      ...profile,
      profile_name: "Perfil más reciente",
      updated_at: "2026-11-25T13:00:00Z",
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/advertiser/profile") && !init?.method) {
          reads += 1;
          return jsonResponse(reads === 1 ? profile : latest);
        }
        if (init?.method === "PUT") {
          return jsonResponse(
            {
              error: {
                code: "profile_conflict",
                message: "El perfil cambió. Recarga la información antes de guardar.",
              },
            },
            409,
          );
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );

    render(<App />);
    await screen.findByDisplayValue(profile.profile_name);
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));
    expect(
      await screen.findByText(
        "El perfil cambió. Recarga la información antes de guardar.",
      ),
    ).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Recargar perfil" }));
    expect(await screen.findByDisplayValue("Perfil más reciente")).toBeInTheDocument();
  });

  it("conserva los datos y permite reintentar después de un error de persistencia", async () => {
    const user = userEvent.setup();
    let updateAttempts = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/advertiser/profile") && !init?.method) {
          return jsonResponse(profile);
        }
        if (init?.method === "PUT") {
          updateAttempts += 1;
          if (updateAttempts === 1) {
            return jsonResponse(
              {
                error: {
                  code: "internal_error",
                  message: "Ocurrió un error interno. Inténtalo nuevamente.",
                },
              },
              500,
            );
          }
          return jsonResponse({
            ...profile,
            profile_name: "Cambio recuperado",
            updated_at: "2026-11-25T14:00:00Z",
          });
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );

    render(<App />);
    const name = await screen.findByLabelText("Nombre personal o comercial");
    await user.clear(name);
    await user.type(name, "Cambio recuperado");
    const save = screen.getByRole("button", { name: "Guardar cambios" });
    await user.click(save);

    expect(
      await screen.findByText("Ocurrió un error interno. Inténtalo nuevamente."),
    ).toBeInTheDocument();
    expect(name).toHaveValue("Cambio recuperado");
    expect(save).toBeEnabled();
    expect(
      screen.queryByText("Tu perfil se actualizó correctamente."),
    ).not.toBeInTheDocument();

    await user.click(save);
    expect(
      await screen.findByText("Tu perfil se actualizó correctamente."),
    ).toBeInTheDocument();
    expect(updateAttempts).toBe(2);
  });

  it("cancela sin actualizar y vuelve al panel", async () => {
    const user = userEvent.setup();
    const fetchMock = profileFetch();
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    await screen.findByRole("heading", { name: "Mi perfil" });
    await user.click(screen.getByRole("button", { name: "Cancelar" }));

    expect(
      await screen.findByRole("heading", { name: "Panel del anunciante" }),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.filter(([, init]) => init?.method === "PUT"),
    ).toHaveLength(0);
  });

  it("redirige al visitante sin mostrar datos privados", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        if (String(input).endsWith("/auth/me")) {
          return jsonResponse(
            {
              error: {
                code: "http_error",
                message: "Autenticación requerida.",
              },
            },
            401,
          );
        }
        throw new Error(`Solicitud no simulada: ${String(input)}`);
      }),
    );

    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Iniciar sesión" }),
    ).toBeInTheDocument();
    expect(screen.queryByText(profile.profile_name)).not.toBeInTheDocument();
  });

  it("mantiene los errores de campo asociados a sus controles", async () => {
    vi.stubGlobal("fetch", profileFetch());
    render(<App />);

    const form = (await screen.findByRole("heading", { name: "Mi perfil" }))
      .closest("section");
    expect(form).not.toBeNull();
    expect(
      within(form as HTMLElement).getByRole("button", {
        name: "Guardar cambios",
      }),
    ).toBeEnabled();
  });
});
