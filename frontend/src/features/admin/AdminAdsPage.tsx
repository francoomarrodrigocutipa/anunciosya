import { useEffect, useState, type FormEvent } from "react";

import { ClipboardIcon, SearchIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { locationsApi } from "../advertiser/api";
import type {
  LocationOption,
  ProvinceOption,
} from "../advertiser/types";
import { AD_CATEGORY_OPTIONS } from "../ads/categories";
import { adminAdsApi } from "./api";
import { AdminAdCard } from "./AdminAdCard";
import type { AdminAdFilters, AdminAdList } from "./types";

const EMPTY_FILTERS: AdminAdFilters = {
  q: "",
  status: "",
  source: "",
  category: "",
  department_id: "",
  province_id: "",
};

export function AdminAdsPage() {
  const [draftFilters, setDraftFilters] =
    useState<AdminAdFilters>(EMPTY_FILTERS);
  const [filters, setFilters] = useState<AdminAdFilters>(EMPTY_FILTERS);
  const [page, setPage] = useState(1);
  const [result, setResult] = useState<AdminAdList | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [departments, setDepartments] = useState<LocationOption[]>([]);
  const [provinces, setProvinces] = useState<ProvinceOption[]>([]);

  useEffect(() => {
    locationsApi.departments().then(setDepartments).catch(() => setDepartments([]));
  }, []);

  useEffect(() => {
    if (!draftFilters.department_id) {
      setProvinces([]);
      return;
    }
    locationsApi
      .provinces(draftFilters.department_id)
      .then(setProvinces)
      .catch(() => setProvinces([]));
  }, [draftFilters.department_id]);

  useEffect(() => {
    let active = true;
    setIsLoading(true);
    setError(null);
    adminAdsApi
      .list(filters, page)
      .then((response) => {
        if (active) {
          setResult(response);
        }
      })
      .catch(() => {
        if (active) {
          setResult(null);
          setError("No fue posible cargar los anuncios administrativos.");
        }
      })
      .finally(() => {
        if (active) {
          setIsLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [filters, page]);

  function updateFilter<K extends keyof AdminAdFilters>(
    key: K,
    value: AdminAdFilters[K],
  ) {
    setDraftFilters((current) => ({ ...current, [key]: value }));
  }

  function applyFilters(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPage(1);
    setFilters({ ...draftFilters, q: draftFilters.q.trim() });
  }

  function clearFilters() {
    setDraftFilters(EMPTY_FILTERS);
    setFilters(EMPTY_FILTERS);
    setPage(1);
  }

  return (
    <section aria-labelledby="admin-ads-title" className="min-w-0">
      <p className="ay-eyebrow">Moderación posterior</p>
      <h1 className="ay-heading mt-2" id="admin-ads-title">
        Gestión administrativa de anuncios
      </h1>
      <p className="mt-3 max-w-3xl text-slate-600">
        Consulta anuncios registrados y retira contenido inapropiado. La
        publicación continúa siendo automática y no requiere aprobación previa.
      </p>

      <form className="ay-panel mt-7 p-5 sm:p-6" onSubmit={applyFilters}>
        <fieldset>
          <legend className="text-lg font-bold">Buscar y filtrar</legend>
          <div className="mt-5 grid min-w-0 gap-4 md:grid-cols-2 lg:grid-cols-3">
            <div className="min-w-0 md:col-span-2 lg:col-span-3">
              <label className="ay-label" htmlFor="admin-query">
                Título o descripción
              </label>
              <input
                className="ay-input"
                id="admin-query"
                maxLength={120}
                onChange={(event) => updateFilter("q", event.target.value)}
                type="search"
                value={draftFilters.q}
              />
            </div>
            <div>
              <label className="ay-label" htmlFor="admin-status">
                Estado
              </label>
              <select
                className="ay-input"
                id="admin-status"
                onChange={(event) =>
                  updateFilter(
                    "status",
                    event.target.value as AdminAdFilters["status"],
                  )
                }
                value={draftFilters.status}
              >
                <option value="">Todos</option>
                <option value="DRAFT">Borrador</option>
                <option value="PUBLIC">Público</option>
                <option value="WITHDRAWN">Retirado por anunciante</option>
                <option value="RETIRED">Retirado por administración</option>
              </select>
            </div>
            <div>
              <label className="ay-label" htmlFor="admin-source">
                Fuente
              </label>
              <select
                className="ay-input"
                id="admin-source"
                onChange={(event) =>
                  updateFilter(
                    "source",
                    event.target.value as AdminAdFilters["source"],
                  )
                }
                value={draftFilters.source}
              >
                <option value="">Todas</option>
                <option value="ADVERTISER">Anunciante</option>
                <option value="DEMO">Demostración</option>
              </select>
            </div>
            <div>
              <label className="ay-label" htmlFor="admin-category">
                Categoría
              </label>
              <select
                className="ay-input"
                id="admin-category"
                onChange={(event) =>
                  updateFilter(
                    "category",
                    event.target.value as AdminAdFilters["category"],
                  )
                }
                value={draftFilters.category}
              >
                <option value="">Todas</option>
                {AD_CATEGORY_OPTIONS.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="ay-label" htmlFor="admin-department">
                Departamento
              </label>
              <select
                className="ay-input"
                id="admin-department"
                onChange={(event) => {
                  updateFilter("department_id", event.target.value);
                  updateFilter("province_id", "");
                }}
                value={draftFilters.department_id}
              >
                <option value="">Todos</option>
                {departments.map((department) => (
                  <option key={department.id} value={department.id}>
                    {department.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="ay-label" htmlFor="admin-province">
                Provincia
              </label>
              <select
                className="ay-input"
                disabled={!draftFilters.department_id}
                id="admin-province"
                onChange={(event) =>
                  updateFilter("province_id", event.target.value)
                }
                value={draftFilters.province_id}
              >
                <option value="">Todas</option>
                {provinces.map((province) => (
                  <option key={province.id} value={province.id}>
                    {province.name}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </fieldset>
        <div className="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            className="ay-button-secondary"
            onClick={clearFilters}
            type="button"
          >
            Limpiar filtros
          </button>
          <button className="ay-button-primary" type="submit">
            <SearchIcon className="size-4" />
            Buscar anuncios
          </button>
        </div>
      </form>

      <div className="mt-8">
        {isLoading && <LoadingState message="Cargando anuncios…" />}
        {error && (
          <p className="ay-alert-error" role="alert">
            {error}
          </p>
        )}
        {!isLoading && !error && result && (
          <>
            <p className="mb-5 text-sm font-bold text-slate-600" role="status">
              {result.total_items}{" "}
              {result.total_items === 1 ? "anuncio encontrado" : "anuncios encontrados"}
            </p>
            {result.items.length ? (
              <div className="grid min-w-0 gap-5 md:grid-cols-2">
                {result.items.map((ad) => (
                  <AdminAdCard ad={ad} key={ad.id} />
                ))}
              </div>
            ) : (
              <div className="ay-panel px-6 py-12 text-center">
                <ClipboardIcon className="mx-auto size-10 text-slate-400" />
                <h2 className="mt-4 text-xl font-bold">No hay coincidencias</h2>
                <p className="mt-2 text-slate-600">
                  Ajusta la búsqueda o limpia los filtros.
                </p>
              </div>
            )}
            {result.total_pages > 1 && (
              <nav
                aria-label="Paginación administrativa"
                className="mt-7 flex items-center justify-center gap-3"
              >
                <button
                  className="ay-button-secondary"
                  disabled={page <= 1}
                  onClick={() => setPage((current) => current - 1)}
                  type="button"
                >
                  Anterior
                </button>
                <span className="text-sm font-bold">
                  Página {page} de {result.total_pages}
                </span>
                <button
                  className="ay-button-secondary"
                  disabled={page >= result.total_pages}
                  onClick={() => setPage((current) => current + 1)}
                  type="button"
                >
                  Siguiente
                </button>
              </nav>
            )}
          </>
        )}
      </div>
    </section>
  );
}
