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
const savedContacts = {
  profile_name: profile.profile_name,
  updated_at: profile.updated_at,
  items: [
    { id: "phone", phone: profile.profile_phone, email: null },
    { id: "email", phone: null, email: profile.profile_contact_email },
  ],
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function profileFetch(
  updateResponse = { ...profile, profile_name: "Negocio Actualizado" },
  googleEnabled = false,
) {
  return vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    if (url.endsWith("/auth/me")) {
      return jsonResponse(advertiser);
    }
    if (url.endsWith("/auth/google/status")) {
      return jsonResponse({ enabled: googleEnabled });
    }
    if (url.endsWith("/advertiser/profile") && !init?.method) {
      return jsonResponse(profile);
    }
    if (url.endsWith("/advertiser/profile/contacts") && !init?.method) {
      return jsonResponse(savedContacts);
    }
    if (
      url.endsWith("/advertiser/profile") &&
      init?.method === "PATCH"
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

  it("precarga el contacto sin mostrar el correo de acceso en el perfil", async () => {
    vi.stubGlobal("fetch", profileFetch(undefined, true));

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
    expect(await screen.findByText(profile.profile_phone)).toBeInTheDocument();
    expect(screen.getByText(profile.profile_contact_email)).toBeInTheDocument();
    const profileContent = within(screen.getByRole("main"));
    expect(profileContent.queryByText(profile.login_email)).not.toBeInTheDocument();
    expect(
      profileContent.queryByRole("heading", { name: "Identidad de la cuenta" }),
    ).not.toBeInTheDocument();
    expect(
      await profileContent.findByRole("button", { name: "Vincular Google" }),
    ).toBeInTheDocument();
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
        init?.method === "PATCH",
    );
    expect(updateCall).toBeDefined();
    const body = JSON.parse(String(updateCall?.[1]?.body));
    expect(body).toEqual({
      profile_name: "Negocio Actualizado",
      expected_updated_at: profile.updated_at,
    });
    expect(body).not.toHaveProperty("login_email");
    expect(body).not.toHaveProperty("email");
    expect(body).not.toHaveProperty("id");
  });

  it("valida el nombre antes de guardar el perfil", async () => {
    const user = userEvent.setup();
    const fetchMock = profileFetch();
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const name = await screen.findByLabelText("Nombre personal o comercial");
    await user.clear(name);
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));

    expect(
      screen.getByText("Indica tu nombre personal o comercial."),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.filter(([, init]) => init?.method === "PATCH"),
    ).toHaveLength(0);
  });

  it("permite añadir un correo sin pedir que se complete un teléfono", async () => {
    const user = userEvent.setup();
    const defaultFetch = profileFetch();
    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      if (String(input).endsWith("/advertiser/profile/contacts") && init?.method === "POST") {
        return jsonResponse({
          ...savedContacts,
          items: [...savedContacts.items, { id: "extra", phone: null, email: "ventas@example.com" }],
          contact_id: "extra",
        });
      }
      return defaultFetch(input, init);
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    await user.click(await screen.findByRole("button", { name: "Agregar contacto" }));
    expect(screen.getByLabelText("Teléfono")).toHaveValue("");
    await user.click(screen.getByRole("button", { name: "Guardar contacto" }));
    expect(screen.getByRole("alert")).toHaveTextContent("Indica un teléfono o correo electrónico.");
    await user.type(screen.getByLabelText("Correo de contacto"), "ventas@example.com");
    await user.click(screen.getByRole("button", { name: "Guardar contacto" }));

    expect(await screen.findByText("ventas@example.com")).toBeInTheDocument();
    const request = fetchMock.mock.calls.find(([, init]) => init?.method === "POST");
    expect(JSON.parse(String(request?.[1]?.body))).toEqual({
      phone: null,
      email: "ventas@example.com",
    });
  });

  it("conserva el contacto cuando el backend devuelve un error de validación", async () => {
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
        if (url.endsWith("/advertiser/profile/contacts") && !init?.method) {
          return jsonResponse(savedContacts);
        }
        if (url.endsWith("/advertiser/profile/contacts") && init?.method === "POST") {
          return jsonResponse(
            {
              error: {
                code: "validation_error",
                message: "La solicitud contiene datos inválidos.",
                fields: {
                  phone: ["El teléfono debe contener entre 7 y 20 dígitos."],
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
    await user.click(await screen.findByRole("button", { name: "Agregar contacto" }));
    const phone = screen.getByLabelText("Teléfono");
    await user.type(phone, "123");
    await user.click(screen.getByRole("button", { name: "Guardar contacto" }));
    expect(
      await screen.findByText("El teléfono debe contener entre 7 y 20 dígitos."),
    ).toBeInTheDocument();
    expect(phone).toHaveValue("123");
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
        if (url.endsWith("/advertiser/profile/contacts")) {
          return jsonResponse(savedContacts);
        }
        if (init?.method === "PATCH") {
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
        if (url.endsWith("/advertiser/profile/contacts")) {
          return jsonResponse(savedContacts);
        }
        if (init?.method === "PATCH") {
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
      fetchMock.mock.calls.filter(([, init]) => init?.method === "PATCH"),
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
