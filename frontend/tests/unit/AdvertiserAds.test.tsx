import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../src/app/App";

const advertiser = {
  id: "3d64eb5b-547b-4b34-93ed-af4399061e48",
  email: "anunciante@example.com",
};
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
const secondDepartment = {
  id: "b761bc50-fd5f-482b-9787-a99feeffa997",
  code: "DEP2",
  name: "Departamento Sur",
};
const publishedAd = {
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
  contact_email: null,
  created_at: "2026-11-17T12:00:00Z",
  updated_at: "2026-11-17T12:00:00Z",
  published_at: "2026-11-17T12:00:00Z",
  expires_at: "2026-12-02T12:00:00Z",
  remaining_days: 4,
  expiry_status: "ACTIVE",
  withdrawn_at: null,
  removal_reason: null,
  retired_at: null,
};
const draftAd = {
  ...publishedAd,
  id: "b13bd01a-ce84-405e-9ee9-a621fa30db45",
  status: "DRAFT",
  title: "Borrador de servicio regional",
  published_at: null,
  expires_at: null,
  remaining_days: null,
  expiry_status: "NOT_APPLICABLE",
};
const retiredAd = {
  ...publishedAd,
  id: "c13bd01a-ce84-405e-9ee9-a621fa30db46",
  status: "RETIRED",
  title: "Anuncio retirado por administración",
  removal_reason: "El contenido incumple las normas de publicación.",
  retired_at: "2026-11-27T12:00:00Z",
  expiry_status: "NOT_APPLICABLE",
};
const expiringSoonAd = {
  ...publishedAd,
  id: "d13bd01a-ce84-405e-9ee9-a621fa30db47",
  title: "Anuncio próximo a vencer",
  remaining_days: 3,
  expiry_status: "EXPIRING_SOON",
};
const expiredAd = {
  ...publishedAd,
  id: "e13bd01a-ce84-405e-9ee9-a621fa30db48",
  title: "Anuncio vencido",
  expires_at: "2026-11-20T15:30:00Z",
  remaining_days: 0,
  expiry_status: "EXPIRED",
};
const withdrawnAd = {
  ...publishedAd,
  status: "WITHDRAWN",
  title: "Anuncio retirado voluntariamente",
  expiry_status: "NOT_APPLICABLE",
  remaining_days: null,
  withdrawn_at: "2026-11-28T15:30:00Z",
};
const pendingPayment = {
  id: "e83554c9-68e4-48db-9f36-4fa0cab08888",
  ad_id: draftAd.id,
  amount: 5,
  currency: "PEN",
  status: "PENDING",
  created_at: "2026-11-27T12:00:00Z",
  decided_at: null,
  demonstration_notice: "Demostración: no se realizará ningún cobro real.",
  ad: {
    id: draftAd.id,
    title: draftAd.title,
    updated_at: draftAd.updated_at,
  },
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function privateFetch(
  items: Array<Record<string, unknown>> = [],
) {
  return vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    if (url.endsWith("/auth/me")) {
      return jsonResponse(advertiser);
    }
    if (url.endsWith("/advertiser/ads") && !init?.method) {
      return jsonResponse({
        items,
        page: 1,
        page_size: 20,
        total_items: items.length,
        total_pages: items.length ? 1 : 0,
      });
    }
    throw new Error(`Solicitud no simulada: ${url}`);
  });
}

describe("gestión privada de anuncios", () => {
  beforeEach(() => {
    document.cookie = "anunciosya_csrf=csrf-prueba; path=/";
    window.history.replaceState({}, "", "/anunciante/anuncios");
  });

  it("muestra únicamente los anuncios devueltos para la sesión", async () => {
    vi.stubGlobal("fetch", privateFetch([publishedAd]));

    const { container } = render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Mis anuncios" }),
    ).toBeInTheDocument();
    const article = await screen.findByRole("article");
    expect(within(article).getByText(publishedAd.title)).toBeInTheDocument();
    expect(within(article).getByText("Servicios")).toBeInTheDocument();
    expect(
      within(article).getByText(`${department.name}, ${province.name}`),
    ).toBeInTheDocument();
    expect(within(article).getByText("Público")).toBeInTheDocument();
    expect(container.querySelector(".min-w-0")).toBeInTheDocument();
  });

  it("presenta un estado vacío con acceso a crear", async () => {
    vi.stubGlobal("fetch", privateFetch());

    render(<App />);

    expect(
      await screen.findByText("Todavía no has creado anuncios."),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Crear mi primer anuncio" }),
    ).toHaveAttribute("href", "/anunciante/anuncios/nuevo");
  });

  it("muestra acciones según borrador, publicación activa y vencimiento", async () => {
    vi.stubGlobal("fetch", privateFetch([draftAd, publishedAd]));

    render(<App />);

    const draftArticle = (await screen.findByText(draftAd.title)).closest("article");
    const publicArticle = screen.getByText(publishedAd.title).closest("article");
    expect(draftArticle).not.toBeNull();
    expect(publicArticle).not.toBeNull();
    expect(
      within(draftArticle as HTMLElement).getByRole("link", { name: "Publicar" }),
    ).toHaveAttribute("href", `/anunciante/anuncios/${draftAd.id}/activar`);
    expect(
      within(draftArticle as HTMLElement).getByRole("link", { name: "Editar" }),
    ).toHaveAttribute("href", `/anunciante/anuncios/${draftAd.id}/editar`);
    expect(
      within(draftArticle as HTMLElement).getByRole("button", {
        name: "Eliminar",
      }),
    ).toBeInTheDocument();
    expect(
      within(publicArticle as HTMLElement).queryByRole("link", {
        name: "Publicar",
      }),
    ).not.toBeInTheDocument();
    expect(
      within(publicArticle as HTMLElement).getByRole("link", { name: "Editar" }),
    ).toHaveAttribute("href", `/anunciante/anuncios/${publishedAd.id}/editar`);
    expect(
      within(publicArticle as HTMLElement).getByRole("button", {
        name: "Retirar publicación",
      }),
    ).toBeInTheDocument();
    expect(
      within(publicArticle as HTMLElement).queryByRole("button", {
        name: "Eliminar",
      }),
    ).not.toBeInTheDocument();
  });

  it("muestra estado y motivo de retiro sin acciones incompatibles", async () => {
    vi.stubGlobal("fetch", privateFetch([retiredAd]));

    render(<App />);

    const article = (await screen.findByText(retiredAd.title)).closest("article");
    expect(article).not.toBeNull();
    expect(
      within(article as HTMLElement).getByText("Retirado por administración"),
    ).toBeInTheDocument();
    expect(
      within(article as HTMLElement).getByText(retiredAd.removal_reason),
    ).toBeInTheDocument();
    expect(
      within(article as HTMLElement).queryByRole("link", { name: "Publicar" }),
    ).not.toBeInTheDocument();
    expect(
      within(article as HTMLElement).queryByRole("link", { name: "Editar" }),
    ).not.toBeInTheDocument();
    expect(
      within(article as HTMLElement).queryByRole("button", { name: "Eliminar" }),
    ).not.toBeInTheDocument();
  });

  it("muestra estado, días y fecha de vigencia en hora de Perú", async () => {
    vi.stubGlobal(
      "fetch",
      privateFetch([publishedAd, expiringSoonAd, expiredAd]),
    );

    render(<App />);

    const active = (await screen.findByText(publishedAd.title)).closest("article");
    const soon = screen.getByText(expiringSoonAd.title).closest("article");
    const expired = screen.getByText(expiredAd.title).closest("article");

    expect(within(active as HTMLElement).getByText("Activo")).toBeInTheDocument();
    expect(
      within(active as HTMLElement).getByText("4 días restantes"),
    ).toBeInTheDocument();
    expect(
      within(active as HTMLElement).getByText(/hora de Perú/),
    ).toBeInTheDocument();
    expect(
      within(soon as HTMLElement).getByText("Próximo a vencer"),
    ).toBeInTheDocument();
    expect(
      within(soon as HTMLElement).getByText("3 días restantes"),
    ).toBeInTheDocument();
    expect(
      within(expired as HTMLElement).getByText("Vencido"),
    ).toBeInTheDocument();
    expect(
      within(expired as HTMLElement).getByText(/Venció el/),
    ).toBeInTheDocument();
    expect(within(expired as HTMLElement).queryByText(/días restantes/)).toBeNull();
    expect(
      within(expired as HTMLElement).getByRole("link", { name: "Editar" }),
    ).toBeInTheDocument();
    expect(
      within(expired as HTMLElement).queryByRole("button", {
        name: "Retirar publicación",
      }),
    ).not.toBeInTheDocument();
  });

  it("confirma el retiro voluntario y conserva el anuncio en el historial", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) return jsonResponse(advertiser);
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          return jsonResponse({
            items: [publishedAd],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        if (
          url.endsWith(`/advertiser/ads/${publishedAd.id}/withdraw`) &&
          init?.method === "POST"
        ) {
          return jsonResponse(withdrawnAd);
        }
        throw new Error(`Solicitud no simulada: ${url} ${init?.method ?? "GET"}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const article = (await screen.findByText(publishedAd.title)).closest("article");
    await user.click(
      within(article as HTMLElement).getByRole("button", {
        name: "Retirar publicación",
      }),
    );

    const dialog = screen.getByRole("alertdialog", {
      name: "Retirar publicación",
    });
    expect(within(dialog).getByText(/no volverá a publicarse/)).toBeInTheDocument();
    await user.click(
      within(dialog).getByRole("button", { name: "Retirar publicación" }),
    );

    expect(
      await screen.findByText(
        "La publicación se retiró y permanece en tu historial.",
      ),
    ).toBeInTheDocument();
    const withdrawnArticle = screen
      .getByText(withdrawnAd.title)
      .closest("article");
    expect(
      within(withdrawnArticle as HTMLElement).getByText("Retirado por ti"),
    ).toBeInTheDocument();
    expect(
      within(withdrawnArticle as HTMLElement).getByText(
        /Permanece en tu historial/,
      ),
    ).toBeInTheDocument();
    expect(
      within(withdrawnArticle as HTMLElement).queryByRole("link", {
        name: "Editar",
      }),
    ).not.toBeInTheDocument();
  });

  it("solicita confirmación y permite cancelar sin eliminar", async () => {
    const user = userEvent.setup();
    const fetchMock = privateFetch([draftAd, publishedAd]);
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    const draftArticle = (await screen.findByText(draftAd.title)).closest("article");
    expect(draftArticle).not.toBeNull();
    const deleteTrigger = within(draftArticle as HTMLElement).getByRole("button", {
      name: "Eliminar",
    });
    await user.click(deleteTrigger);

    const dialog = screen.getByRole("alertdialog", {
      name: "Eliminar anuncio",
    });
    expect(within(dialog).getByText(draftAd.title)).toBeInTheDocument();
    expect(
      within(dialog).getByText(/Esta acción es permanente/),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.some(([, init]) => init?.method === "DELETE"),
    ).toBe(false);

    await user.keyboard("{Escape}");
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
    expect(deleteTrigger).toHaveFocus();

    await user.click(deleteTrigger);
    await user.click(
      within(screen.getByRole("alertdialog")).getByRole("button", {
        name: "Cancelar",
      }),
    );
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
    expect(
      fetchMock.mock.calls.some(([, init]) => init?.method === "DELETE"),
    ).toBe(false);
  });

  it("elimina tras confirmar y actualiza la lista sin recargarla", async () => {
    const user = userEvent.setup();
    let listRequests = 0;
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          listRequests += 1;
          return jsonResponse({
            items: [draftAd],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "DELETE"
        ) {
          return new Response(null, { status: 204 });
        }
        throw new Error(`Solicitud no simulada: ${url} ${init?.method ?? "GET"}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const article = (await screen.findByText(draftAd.title)).closest("article");
    await user.click(
      within(article as HTMLElement).getByRole("button", { name: "Eliminar" }),
    );
    await user.click(
      within(screen.getByRole("alertdialog")).getByRole("button", {
        name: "Eliminar",
      }),
    );

    expect(
      await screen.findByText("El anuncio se eliminó correctamente."),
    ).toBeInTheDocument();
    expect(screen.queryByText(draftAd.title)).not.toBeInTheDocument();
    expect(
      screen.getByText("Todavía no has creado anuncios."),
    ).toBeInTheDocument();
    expect(listRequests).toBe(1);
    expect(
      fetchMock.mock.calls.filter(([, init]) => init?.method === "DELETE"),
    ).toHaveLength(1);
  });

  it("bloquea confirmaciones repetidas mientras elimina", async () => {
    const user = userEvent.setup();
    let finishDelete: (response: Response) => void = () => undefined;
    const pendingDelete = new Promise<Response>((resolve) => {
      finishDelete = resolve;
    });
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          return jsonResponse({
            items: [draftAd],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "DELETE"
        ) {
          return pendingDelete;
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const article = (await screen.findByText(draftAd.title)).closest("article");
    await user.click(
      within(article as HTMLElement).getByRole("button", { name: "Eliminar" }),
    );
    const confirm = within(screen.getByRole("alertdialog")).getByRole("button", {
      name: "Eliminar",
    });
    await user.click(confirm);

    const pendingButton = screen.getByRole("button", { name: "Eliminando…" });
    expect(pendingButton).toBeDisabled();
    pendingButton.click();
    expect(
      fetchMock.mock.calls.filter(([, init]) => init?.method === "DELETE"),
    ).toHaveLength(1);

    finishDelete(new Response(null, { status: 204 }));
    expect(
      await screen.findByText("El anuncio se eliminó correctamente."),
    ).toBeInTheDocument();
  });

  it("conserva anuncio y diálogo cuando la eliminación falla", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          return jsonResponse({
            items: [draftAd],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "DELETE"
        ) {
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
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const article = (await screen.findByText(draftAd.title)).closest("article");
    await user.click(
      within(article as HTMLElement).getByRole("button", { name: "Eliminar" }),
    );
    await user.click(
      within(screen.getByRole("alertdialog")).getByRole("button", {
        name: "Eliminar",
      }),
    );

    const dialog = await screen.findByRole("alertdialog");
    expect(
      within(dialog).getByText("Ocurrió un error interno. Inténtalo nuevamente."),
    ).toBeInTheDocument();
    expect(
      within(article as HTMLElement).getByText(draftAd.title),
    ).toBeInTheDocument();
    expect(
      screen.queryByText("El anuncio se eliminó correctamente."),
    ).not.toBeInTheDocument();
    expect(
      within(dialog).getByRole("button", { name: "Eliminar" }),
    ).toBeEnabled();
  });

  it("retira de la lista un borrador que ya no está disponible sin mostrar éxito", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          return jsonResponse({
            items: [draftAd],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "DELETE"
        ) {
          return jsonResponse(
            {
              error: {
                code: "ad_not_available",
                message: "Anuncio no disponible.",
              },
            },
            404,
          );
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const article = (await screen.findByText(draftAd.title)).closest("article");
    await user.click(
      within(article as HTMLElement).getByRole("button", { name: "Eliminar" }),
    );
    await user.click(
      within(screen.getByRole("alertdialog")).getByRole("button", {
        name: "Eliminar",
      }),
    );

    expect(await screen.findByText("Anuncio no disponible.")).toBeInTheDocument();
    expect(screen.queryByText(draftAd.title)).not.toBeInTheDocument();
    expect(
      screen.queryByText("El anuncio se eliminó correctamente."),
    ).not.toBeInTheDocument();
  });

  it("refresca el anuncio cuando deja de ser borrador antes de confirmar", async () => {
    const user = userEvent.setup();
    let listRequests = 0;
    const nowPublic = { ...draftAd, status: "PUBLIC" };
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          listRequests += 1;
          const items = listRequests === 1 ? [draftAd] : [nowPublic];
          return jsonResponse({
            items,
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "DELETE"
        ) {
          return jsonResponse(
            {
              error: {
                code: "ad_not_deletable",
                message: "El anuncio ya no está disponible para eliminación.",
              },
            },
            409,
          );
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);
    const article = (await screen.findByText(draftAd.title)).closest("article");
    await user.click(
      within(article as HTMLElement).getByRole("button", { name: "Eliminar" }),
    );
    await user.click(
      within(screen.getByRole("alertdialog")).getByRole("button", {
        name: "Eliminar",
      }),
    );

    expect(
      await screen.findByText(
        "El anuncio ya no está disponible para eliminación.",
      ),
    ).toBeInTheDocument();
    await waitFor(() => expect(listRequests).toBe(2));
    const refreshedArticle = screen.getByText(draftAd.title).closest("article");
    expect(
      within(refreshedArticle as HTMLElement).getByText("Público"),
    ).toBeInTheDocument();
    expect(
      within(refreshedArticle as HTMLElement).queryByRole("button", {
        name: "Eliminar",
      }),
    ).not.toBeInTheDocument();
  });

  it("precarga y actualiza un borrador conservando campos inmutables fuera del cuerpo", async () => {
    const user = userEvent.setup();
    let submittedBody: Record<string, unknown> | undefined;
    const updatedAd = {
      ...draftAd,
      title: "Borrador regional actualizado",
      updated_at: "2026-11-24T14:30:00Z",
    };
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith(`/advertiser/ads/${draftAd.id}`) && !init?.method) {
          return jsonResponse(draftAd);
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([department]);
        }
        if (
          url.endsWith(`/locations/departments/${department.id}/provinces`)
        ) {
          return jsonResponse([province]);
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "PUT"
        ) {
          submittedBody = JSON.parse(String(init.body)) as Record<string, unknown>;
          return jsonResponse(updatedAd);
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          return jsonResponse({
            items: [updatedAd],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/editar`,
    );

    render(<App />);

    const title = await screen.findByLabelText("Título");
    expect(title).toHaveValue(draftAd.title);
    expect(screen.getByLabelText("Descripción")).toHaveValue(draftAd.description);
    await screen.findByRole("option", { name: department.name });
    expect(screen.getByLabelText("Departamento")).toHaveValue(department.id);
    expect(await screen.findByLabelText("Provincia")).toHaveValue(province.id);
    await user.clear(title);
    await user.type(title, updatedAd.title);
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));

    expect(
      await screen.findByText("El anuncio se actualizó correctamente."),
    ).toBeInTheDocument();
    expect(await screen.findByText(updatedAd.title)).toBeInTheDocument();
    expect(submittedBody).toMatchObject({
      title: updatedAd.title,
      expected_updated_at: draftAd.updated_at,
    });
    expect(submittedBody).not.toHaveProperty("id");
    expect(submittedBody).not.toHaveProperty("status");
    expect(submittedBody).not.toHaveProperty("source");
    expect(submittedBody).not.toHaveProperty("owner_advertiser_id");
    expect(submittedBody).not.toHaveProperty("created_at");
  });

  it("cancela la edición sin enviar una actualización", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith(`/advertiser/ads/${draftAd.id}`) && !init?.method) {
          return jsonResponse(draftAd);
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([department]);
        }
        if (
          url.endsWith(`/locations/departments/${department.id}/provinces`)
        ) {
          return jsonResponse([province]);
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          return jsonResponse({
            items: [draftAd],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        throw new Error(`Solicitud no simulada: ${url} ${init?.method ?? "GET"}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/editar`,
    );

    render(<App />);
    await user.click(await screen.findByRole("button", { name: "Cancelar" }));

    expect(
      await screen.findByRole("heading", { name: "Mis anuncios" }),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.some(([, init]) => init?.method === "PUT"),
    ).toBe(false);
  });

  it("permite editar un anuncio público sin reiniciar su vigencia", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith(`/advertiser/ads/${publishedAd.id}`)) {
          return jsonResponse(publishedAd);
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([department]);
        }
        if (
          url.endsWith(`/locations/departments/${department.id}/provinces`)
        ) {
          return jsonResponse([province]);
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${publishedAd.id}/editar`,
    );

    render(<App />);

    expect(
      await screen.findByText(
        "Actualiza la información sin generar otro pago ni reiniciar la vigencia actual.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("Título")).toHaveValue(publishedAd.title);
  });

  it("muestra un anuncio ajeno o inexistente como no disponible", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith(`/advertiser/ads/${draftAd.id}`)) {
          return jsonResponse(
            {
              error: {
                code: "ad_not_available",
                message: "Anuncio no disponible.",
              },
            },
            404,
          );
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/editar`,
    );

    render(<App />);

    expect(
      await screen.findByRole("heading", {
        name: "Anuncio no disponible para edición",
      }),
    ).toBeInTheDocument();
    expect(screen.getByText("Anuncio no disponible.")).toBeInTheDocument();
    expect(screen.queryByLabelText("Título")).not.toBeInTheDocument();
  });

  it("redirige a iniciar sesión desde una URL de edición sin sesión", async () => {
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
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/editar`,
    );

    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Iniciar sesión" }),
    ).toBeInTheDocument();
    expect(screen.queryByLabelText("Título")).not.toBeInTheDocument();
  });

  it("conserva los valores y limpia la provincia al corregir errores", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith(`/advertiser/ads/${draftAd.id}`) && !init?.method) {
          return jsonResponse(draftAd);
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([department, secondDepartment]);
        }
        if (
          url.endsWith(`/locations/departments/${department.id}/provinces`)
        ) {
          return jsonResponse([province]);
        }
        if (
          url.endsWith(
            `/locations/departments/${secondDepartment.id}/provinces`,
          )
        ) {
          return jsonResponse([]);
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "PUT"
        ) {
          return jsonResponse(
            {
              error: {
                code: "validation_error",
                message: "El anuncio contiene datos inválidos.",
                fields: { title: ["Corrige el título ingresado."] },
              },
            },
            422,
          );
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/editar`,
    );

    render(<App />);
    const title = await screen.findByLabelText("Título");
    await user.clear(title);
    await user.type(title, "Título que debe conservarse");
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));

    expect(await screen.findByText("Corrige el título ingresado.")).toBeInTheDocument();
    expect(title).toHaveValue("Título que debe conservarse");
    await user.selectOptions(
      screen.getByLabelText("Departamento"),
      secondDepartment.id,
    );
    expect(screen.getByLabelText("Provincia")).toHaveValue("");
  });

  it("informa un conflicto y permite recargar la información", async () => {
    const user = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith(`/advertiser/ads/${draftAd.id}`) && !init?.method) {
          return jsonResponse(draftAd);
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([department]);
        }
        if (
          url.endsWith(`/locations/departments/${department.id}/provinces`)
        ) {
          return jsonResponse([province]);
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "PUT"
        ) {
          return jsonResponse(
            {
              error: {
                code: "edit_conflict",
                message:
                  "El anuncio cambió. Recarga la información antes de guardar.",
              },
            },
            409,
          );
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/editar`,
    );

    render(<App />);
    await user.click(
      await screen.findByRole("button", { name: "Guardar cambios" }),
    );

    expect(
      await screen.findByText(
        "El anuncio cambió. Recarga la información antes de guardar.",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Recargar información" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByText("El anuncio se actualizó correctamente."),
    ).not.toBeInTheDocument();
  });

  it("no confirma una edición cuando el guardado falla", async () => {
    const user = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith(`/advertiser/ads/${draftAd.id}`) && !init?.method) {
          return jsonResponse(draftAd);
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([department]);
        }
        if (
          url.endsWith(`/locations/departments/${department.id}/provinces`)
        ) {
          return jsonResponse([province]);
        }
        if (
          url.endsWith(`/advertiser/ads/${draftAd.id}`) &&
          init?.method === "PUT"
        ) {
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
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/editar`,
    );

    render(<App />);
    const title = await screen.findByLabelText("Título");
    await user.clear(title);
    await user.type(title, "Cambio conservado tras el error");
    await user.click(screen.getByRole("button", { name: "Guardar cambios" }));

    expect(
      await screen.findByText("Ocurrió un error interno. Inténtalo nuevamente."),
    ).toBeInTheDocument();
    expect(title).toHaveValue("Cambio conservado tras el error");
    expect(
      screen.queryByText("El anuncio se actualizó correctamente."),
    ).not.toBeInTheDocument();
  });

  it("muestra la simulación y publica al confirmar sin enviar datos financieros", async () => {
    const user = userEvent.setup();
    const nowPublic = {
      ...draftAd,
      status: "PUBLIC",
      published_at: "2026-11-27T12:01:00Z",
      updated_at: "2026-11-27T12:01:00Z",
    };
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (
          url.endsWith(
            `/advertiser/ads/${draftAd.id}/payment-simulations`,
          ) &&
          init?.method === "POST"
        ) {
          return jsonResponse(pendingPayment, 201);
        }
        if (
          url.endsWith(
            `/advertiser/ads/${draftAd.id}/payment-simulations/` +
              `${pendingPayment.id}/confirm`,
          ) &&
          init?.method === "POST"
        ) {
          return jsonResponse({
            payment: {
              ...pendingPayment,
              status: "CONFIRMED",
              decided_at: nowPublic.published_at,
            },
            ad: nowPublic,
          });
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          return jsonResponse({
            items: [nowPublic],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/activar`,
    );

    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Pago simulado" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Simulación sin cobro real")).toBeInTheDocument();
    expect(
      screen.getByText("Demostración: no se realizará ningún cobro real."),
    ).toBeInTheDocument();
    expect(screen.getByText("S/ 5.00")).toBeInTheDocument();
    expect(screen.getByText(draftAd.title)).toBeInTheDocument();

    await user.click(
      screen.getByRole("button", {
        name: "Confirmar simulación y publicar",
      }),
    );

    expect(
      await screen.findByText("El anuncio se publicó correctamente."),
    ).toBeInTheDocument();
    const article = (await screen.findByText(draftAd.title)).closest("article");
    expect(within(article as HTMLElement).getByText("Público")).toBeInTheDocument();
    const paymentCalls = fetchMock.mock.calls.filter(([, init]) => {
      return init?.method === "POST";
    });
    expect(paymentCalls).toHaveLength(2);
    expect(paymentCalls.every(([, init]) => init?.body === undefined)).toBe(true);
  });

  it("cancela la simulación y conserva el anuncio como borrador", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (
          url.endsWith(
            `/advertiser/ads/${draftAd.id}/payment-simulations`,
          ) &&
          init?.method === "POST"
        ) {
          return jsonResponse(pendingPayment, 201);
        }
        if (
          url.endsWith(
            `/advertiser/ads/${draftAd.id}/payment-simulations/` +
              `${pendingPayment.id}/cancel`,
          ) &&
          init?.method === "POST"
        ) {
          return jsonResponse({
            ...pendingPayment,
            status: "CANCELLED",
            decided_at: "2026-11-27T12:02:00Z",
          });
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          return jsonResponse({
            items: [draftAd],
            page: 1,
            page_size: 20,
            total_items: 1,
            total_pages: 1,
          });
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/activar`,
    );

    render(<App />);
    await user.click(await screen.findByRole("button", { name: "Cancelar" }));

    expect(
      await screen.findByText(
        "La simulación se canceló. El anuncio continúa como borrador.",
      ),
    ).toBeInTheDocument();
    const article = (await screen.findByText(draftAd.title)).closest("article");
    expect(within(article as HTMLElement).getByText("Borrador")).toBeInTheDocument();
    expect(
      within(article as HTMLElement).getByRole("link", { name: "Publicar" }),
    ).toBeInTheDocument();
  });

  it("no muestra éxito cuando la confirmación simulada falla", async () => {
    const user = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (
          url.endsWith(
            `/advertiser/ads/${draftAd.id}/payment-simulations`,
          ) &&
          init?.method === "POST"
        ) {
          return jsonResponse(pendingPayment, 201);
        }
        if (url.endsWith("/confirm") && init?.method === "POST") {
          return jsonResponse(
            {
              error: {
                code: "payment_conflict",
                message:
                  "El anuncio cambió. Revisa su versión actual antes de publicarlo.",
              },
            },
            409,
          );
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      }),
    );
    window.history.replaceState(
      {},
      "",
      `/anunciante/anuncios/${draftAd.id}/activar`,
    );

    render(<App />);
    await user.click(
      await screen.findByRole("button", {
        name: "Confirmar simulación y publicar",
      }),
    );

    expect(
      await screen.findByText(
        "El anuncio cambió. Revisa su versión actual antes de publicarlo.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByText(/El anuncio no fue publicado/)).toBeInTheDocument();
    expect(
      screen.queryByText("El anuncio se publicó correctamente."),
    ).not.toBeInTheDocument();
    expect(window.location.pathname).toContain("/activar");
  });

  it("guarda un borrador sin enviar estado o propietario", async () => {
    const user = userEvent.setup();
    let saved = false;
    let submittedBody: Record<string, unknown> | undefined;
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([department]);
        }
        if (
          url.endsWith(`/locations/departments/${department.id}/provinces`)
        ) {
          return jsonResponse([province]);
        }
        if (url.endsWith("/advertiser/ads") && init?.method === "POST") {
          submittedBody = JSON.parse(String(init.body)) as Record<string, unknown>;
          saved = true;
          return jsonResponse(draftAd, 201);
        }
        if (url.endsWith("/advertiser/ads") && !init?.method) {
          const items = saved ? [draftAd] : [];
          return jsonResponse({
            items,
            page: 1,
            page_size: 20,
            total_items: items.length,
            total_pages: items.length ? 1 : 0,
          });
        }
        throw new Error(`Solicitud no simulada: ${url}`);
      },
    );
    vi.stubGlobal("fetch", fetchMock);
    window.history.replaceState({}, "", "/anunciante/anuncios/nuevo");

    render(<App />);

    await user.type(
      await screen.findByLabelText("Título"),
      "Servicio técnico regional",
    );
    await user.type(
      screen.getByLabelText("Descripción"),
      "Brindamos asistencia técnica profesional en toda la provincia.",
    );
    await user.selectOptions(screen.getByLabelText("Categoría"), "SERVICIOS");
    await user.selectOptions(
      screen.getByLabelText("Departamento"),
      department.id,
    );
    await user.selectOptions(
      await screen.findByLabelText("Provincia"),
      province.id,
    );
    await user.type(screen.getByLabelText("Nombre de contacto"), "Equipo técnico");
    await user.type(screen.getByLabelText("Teléfono"), "+51 999-123-456");
    expect(screen.getByText(/Se guardará como/)).toBeInTheDocument();
    expect(screen.getByText(/simulación de S\/ 5.00/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Guardar borrador" }));

    expect(
      await screen.findByText("El anuncio se guardó como borrador."),
    ).toBeInTheDocument();
    expect(await screen.findByText(draftAd.title)).toBeInTheDocument();
    expect(submittedBody).not.toHaveProperty("status");
    expect(submittedBody).not.toHaveProperty("owner_advertiser_id");
  });

  it("asocia errores del backend a campos y no confirma un guardado fallido", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/auth/me")) {
          return jsonResponse(advertiser);
        }
        if (url.endsWith("/locations/departments")) {
          return jsonResponse([department]);
        }
        if (
          url.endsWith(`/locations/departments/${department.id}/provinces`)
        ) {
          return jsonResponse([province]);
        }
        if (url.endsWith("/advertiser/ads") && init?.method === "POST") {
          return jsonResponse(
            {
              error: {
                code: "validation_error",
                message: "El anuncio contiene datos inválidos.",
                fields: {
                  title: ["El título ya no está disponible."],
                  province_id: ["La provincia no corresponde al departamento."],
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
    window.history.replaceState({}, "", "/anunciante/anuncios/nuevo");

    render(<App />);
    await user.type(await screen.findByLabelText("Título"), "Título válido");
    await user.type(
      screen.getByLabelText("Descripción"),
      "Descripción suficientemente extensa para guardar un anuncio.",
    );
    await user.selectOptions(screen.getByLabelText("Categoría"), "LABORAL");
    await user.selectOptions(
      screen.getByLabelText("Departamento"),
      department.id,
    );
    await user.selectOptions(
      await screen.findByLabelText("Provincia"),
      province.id,
    );
    await user.type(screen.getByLabelText("Nombre de contacto"), "Contacto");
    await user.type(screen.getByLabelText("Correo de contacto"), "a@example.com");
    await user.click(screen.getByRole("button", { name: "Guardar borrador" }));

    expect(await screen.findByText("El título ya no está disponible.")).toBeInTheDocument();
    expect(
      screen.getByText("La provincia no corresponde al departamento."),
    ).toBeInTheDocument();
    expect(
      screen.queryByText("El anuncio se publicó correctamente."),
    ).not.toBeInTheDocument();
    expect(window.location.pathname).toBe("/anunciante/anuncios/nuevo");
  });

  it("redirige a un visitante desde creación y listado privados", async () => {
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
    window.history.replaceState({}, "", "/anunciante/anuncios/nuevo");

    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Iniciar sesión" }),
    ).toBeInTheDocument();
  });
});
