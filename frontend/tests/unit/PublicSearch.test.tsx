import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../src/app/App";

const departmentA = {
  id: "13862bd9-dcc8-4f11-9710-4302488ea245",
  code: "DEP-A",
  name: "Departamento Norte",
};
const departmentB = {
  id: "cd82f960-1546-46d6-9820-a28a7c458777",
  code: "DEP-B",
  name: "Departamento Sur",
};
const provinceA = {
  id: "b52c1b3c-9cc7-4f19-99f8-54775cbe06d5",
  department_id: departmentA.id,
  code: "PROV-A",
  name: "Provincia Central",
};
const provinceB = {
  id: "238577ee-c17c-486d-aa77-42f4d5855ee3",
  department_id: departmentB.id,
  code: "PROV-B",
  name: "Provincia Austral",
};
const laborAd = {
  id: "0fd716ad-dc51-4857-a3f0-53255576378b",
  title: "Oportunidad laboral regional",
  category: "LABORAL",
  department: { id: departmentA.id, name: departmentA.name },
  province: { id: provinceA.id, name: provinceA.name },
  created_at: "2026-11-17T12:00:00Z",
};
const serviceAd = {
  id: "d96f6d90-f908-461e-b5bc-c19ef5ce6a46",
  title: "Servicio para comercios",
  category: "SERVICIOS",
  department: { id: departmentB.id, name: departmentB.name },
  province: { id: provinceB.id, name: provinceB.name },
  created_at: "2026-11-16T12:00:00Z",
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function unauthenticated(): Response {
  return jsonResponse(
    { error: { code: "http_error", message: "Autenticación requerida." } },
    401,
  );
}

interface SearchMockOptions {
  emptyWhenFiltered?: boolean;
  totalPages?: number;
}

function publicSearchFetch(options: SearchMockOptions = {}) {
  return vi.fn(async (input: RequestInfo | URL) => {
    const url = new URL(String(input));
    if (url.pathname.endsWith("/auth/me")) {
      return unauthenticated();
    }
    if (url.pathname.endsWith("/locations/departments")) {
      return jsonResponse([departmentA, departmentB]);
    }
    if (
      url.pathname.endsWith(
        `/locations/departments/${departmentA.id}/provinces`,
      )
    ) {
      return jsonResponse([provinceA]);
    }
    if (
      url.pathname.endsWith(
        `/locations/departments/${departmentB.id}/provinces`,
      )
    ) {
      return jsonResponse([provinceB]);
    }
    if (url.pathname.endsWith("/ads")) {
      const page = Number(url.searchParams.get("page") ?? "1");
      const filtered = url.searchParams.has("department_id");
      const items =
        options.emptyWhenFiltered && filtered
          ? []
          : url.searchParams.get("category") === "LABORAL"
            ? [laborAd]
            : [laborAd, serviceAd];
      return jsonResponse({
        items,
        page,
        page_size: 20,
        total_items: items.length,
        total_pages: options.totalPages ?? (items.length ? 1 : 0),
      });
    }
    throw new Error(`Solicitud no simulada: ${url.toString()}`);
  });
}

describe("búsqueda pública", () => {
  beforeEach(() => {
    window.history.replaceState({}, "", "/anuncios");
  });

  it("muestra demos resumidos sin exigir una sesión", async () => {
    vi.stubGlobal("fetch", publicSearchFetch());

    const { container } = render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Explorar anuncios" }),
    ).toBeInTheDocument();
    const articles = await screen.findAllByRole("article");
    expect(articles).toHaveLength(2);
    expect(within(articles[0]).getByText(laborAd.title)).toBeInTheDocument();
    expect(within(articles[0]).getByText("Empleo")).toBeInTheDocument();
    expect(
      within(articles[0]).getByText(
        `${departmentA.name}, ${provinceA.name}`,
      ),
    ).toBeInTheDocument();
    expect(container.querySelector(".min-w-0")).toBeInTheDocument();
  });

  it("combina filtros en la URL y reinicia la página", async () => {
    const user = userEvent.setup();
    const fetchMock = publicSearchFetch();
    vi.stubGlobal("fetch", fetchMock);
    window.history.replaceState({}, "", "/anuncios?page=3");

    render(<App />);

    await user.type(await screen.findByLabelText("¿Qué buscas?"), " oportunidad laboral ");
    await user.click(screen.getByRole("button", { name: /^Ubicación/ }));
    await user.selectOptions(
      await screen.findByLabelText("Departamento"),
      departmentA.id,
    );
    await user.selectOptions(
      await screen.findByLabelText("Provincia"),
      provinceA.id,
    );
    await user.selectOptions(screen.getByLabelText("Categoría"), "LABORAL");
    await user.click(screen.getByRole("button", { name: "Buscar" }));

    await waitFor(() => {
      const params = new URLSearchParams(window.location.search);
      expect(params.get("q")).toBe("oportunidad laboral");
      expect(params.get("department_id")).toBe(departmentA.id);
      expect(params.get("province_id")).toBe(provinceA.id);
      expect(params.get("category")).toBe("LABORAL");
      expect(params.get("page")).toBeNull();
    });
    expect(
      await screen.findByRole("heading", { name: laborAd.title }),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.some(([input]) => {
        const url = new URL(String(input));
        return (
          url.pathname.endsWith("/ads") &&
          url.searchParams.get("q") === "oportunidad laboral" &&
          url.searchParams.get("province_id") === provinceA.id &&
          url.searchParams.get("category") === "LABORAL"
        );
      }),
    ).toBe(true);
  });

  it("limpia una provincia incompatible al cambiar departamento", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", publicSearchFetch());

    render(<App />);

    await user.click(await screen.findByRole("button", { name: /^Ubicación/ }));
    const department = await screen.findByLabelText("Departamento");
    const province = screen.getByLabelText("Provincia");
    await user.selectOptions(department, departmentA.id);
    await user.selectOptions(
      await screen.findByLabelText("Provincia"),
      provinceA.id,
    );
    expect(province).toHaveValue(provinceA.id);

    await user.selectOptions(department, departmentB.id);

    await waitFor(() => expect(province).toHaveValue(""));
    expect(
      await within(province).findByRole("option", {
        name: provinceB.name,
      }),
    ).toBeInTheDocument();
    expect(
      within(province).queryByRole("option", { name: provinceA.name }),
    ).not.toBeInTheDocument();
  });

  it("pagina conservando filtros activos y permite navegación por teclado", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", publicSearchFetch({ totalPages: 3 }));
    window.history.replaceState(
      {},
      "",
      `/anuncios?q=empleo&department_id=${departmentA.id}&category=LABORAL&page=2`,
    );

    render(<App />);

    expect(await screen.findByText("Página 2 de 3")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Página siguiente" }));

    await waitFor(() => {
      const params = new URLSearchParams(window.location.search);
      expect(params.get("page")).toBe("3");
      expect(params.get("q")).toBe("empleo");
      expect(params.get("department_id")).toBe(departmentA.id);
      expect(params.get("category")).toBe("LABORAL");
    });

    const location = screen.getByRole("button", { name: /^Ubicación/ });
    location.focus();
    await user.keyboard("{Enter}");
    await user.tab();
    expect(screen.getByLabelText("Departamento")).toHaveFocus();
    await user.tab();
    expect(screen.getByLabelText("Provincia")).toHaveFocus();
    await user.keyboard("{Escape}");
    expect(location).toHaveFocus();
    expect(location).toHaveAttribute("aria-expanded", "false");
    await user.tab();
    expect(screen.getByLabelText("Categoría")).toHaveFocus();
    await user.tab();
    expect(screen.getByRole("button", { name: "Buscar" })).toHaveFocus();
  });

  it("muestra un estado vacío y permite limpiar la búsqueda", async () => {
    const user = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      publicSearchFetch({ emptyWhenFiltered: true }),
    );
    window.history.replaceState(
      {},
      "",
      `/anuncios?q=sin+resultados&department_id=${departmentA.id}&category=COMERCIAL`,
    );

    render(<App />);

    expect(
      await screen.findByText("No encontramos anuncios con esos filtros."),
    ).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Limpiar búsqueda" }));

    await waitFor(() => expect(window.location.search).toBe(""));
    expect(screen.getByLabelText("¿Qué buscas?")).toHaveValue("");
    expect(
      await screen.findByRole("heading", { name: laborAd.title }),
    ).toBeInTheDocument();
  });

  it("permite elegir una sugerencia con teclado y buscar con Enter", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", publicSearchFetch());

    render(<App />);

    const keywords = await screen.findByRole("combobox", { name: "¿Qué buscas?" });
    await user.click(keywords);
    expect(screen.getByRole("listbox")).toBeVisible();
    await user.type(keywords, "tecnico");
    const suggestion = screen.getByRole("option", { name: "Técnico electricista" });
    await user.keyboard("{ArrowDown}");
    expect(suggestion).toHaveAttribute("aria-selected", "true");
    await user.keyboard("{Enter}");
    expect(keywords).toHaveValue("Técnico electricista");
    expect(screen.queryByRole("listbox")).not.toBeInTheDocument();
    expect(window.location.search).toBe("");

    await user.keyboard("{Enter}");
    await waitFor(() => {
      expect(new URLSearchParams(window.location.search).get("q")).toBe("Técnico electricista");
    });

    await user.clear(keywords);
    await user.type(keywords, "bici");
    expect(screen.getByRole("option", { name: "Bicicleta" })).toBeVisible();
    await user.keyboard("{Enter}");
    expect(screen.queryByRole("listbox")).not.toBeInTheDocument();
    expect(new URLSearchParams(window.location.search).get("q")).toBe("bici");
  });
});
