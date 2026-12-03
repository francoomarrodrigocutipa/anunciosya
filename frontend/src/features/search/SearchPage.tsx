import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { SearchIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { LogoMark } from "../../components/ui/LogoMark";
import { AD_CATEGORIES } from "../ads/categories";
import { AdFilters } from "./AdFilters";
import { AdResultsList } from "./AdResultsList";
import { publicAdsApi } from "./api";
import { Pagination } from "./Pagination";
import { SearchEmptyState } from "./SearchEmptyState";
import type {
  PublicAdCategory,
  PublicAdSearchResult,
  SearchFilters,
} from "./types";

const categories = new Set<PublicAdCategory>(AD_CATEGORIES);

function parsePage(value: string | null): number {
  const page = Number(value ?? "1");
  return Number.isInteger(page) && page > 0 ? page : 1;
}

function parseCategory(value: string | null): PublicAdCategory | "" {
  return value && categories.has(value as PublicAdCategory)
    ? (value as PublicAdCategory)
    : "";
}

export function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const query = searchParams.toString();
  const filters = useMemo<SearchFilters>(
    () => ({
      department_id: searchParams.get("department_id") ?? "",
      province_id: searchParams.get("province_id") ?? "",
      category: parseCategory(searchParams.get("category")),
    }),
    [query],
  );
  const page = useMemo(() => parsePage(searchParams.get("page")), [query]);
  const [result, setResult] = useState<PublicAdSearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setIsLoading(true);
    setError(null);
    publicAdsApi
      .search(filters, page)
      .then((response) => {
        if (active) {
          setResult(response);
        }
      })
      .catch(() => {
        if (active) {
          setResult(null);
          setError("No fue posible cargar los anuncios. Inténtalo nuevamente.");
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

  function applyFilters(nextFilters: SearchFilters) {
    const next = new URLSearchParams();
    if (nextFilters.department_id) {
      next.set("department_id", nextFilters.department_id);
    }
    if (nextFilters.province_id) {
      next.set("province_id", nextFilters.province_id);
    }
    if (nextFilters.category) {
      next.set("category", nextFilters.category);
    }
    setSearchParams(next);
  }

  function changePage(nextPage: number) {
    const next = new URLSearchParams(searchParams);
    if (nextPage <= 1) {
      next.delete("page");
    } else {
      next.set("page", String(nextPage));
    }
    setSearchParams(next);
  }

  const hasFilters = Boolean(
    filters.department_id || filters.province_id || filters.category,
  );

  return (
    <section aria-labelledby="public-ads-title" className="min-w-0">
      <div className="relative overflow-hidden rounded-3xl bg-slate-950 px-6 py-9 text-white shadow-xl shadow-slate-950/10 sm:px-10 sm:py-12 lg:px-14">
        <div
          aria-hidden="true"
          className="absolute -top-24 -right-20 size-64 rounded-full bg-brand-500/20 blur-3xl"
        />
        <div className="relative grid items-center gap-7 md:grid-cols-[minmax(0,1fr)_15rem] lg:grid-cols-[minmax(0,1fr)_18rem]">
          <div className="max-w-3xl">
            <span className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs font-bold tracking-[0.12em] text-brand-200 uppercase">
              Acceso público y gratuito
            </span>
            <h1
              className="mt-5 text-4xl leading-tight font-bold tracking-[-0.045em] text-white sm:text-5xl"
              id="public-ads-title"
            >
              Explorar anuncios
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-7 text-slate-300 sm:text-lg">
              Encuentra empleo, inmuebles, vehículos, artículos y servicios cerca
              de ti, sin crear una cuenta.
            </p>
          </div>
          <div className="hidden justify-center md:flex">
            <LogoMark
              aria-hidden="true"
              className="w-full max-w-72 drop-shadow-2xl"
            />
          </div>
        </div>
      </div>

      <div className="relative z-10 mx-auto -mt-4 max-w-6xl sm:-mt-6">
        <AdFilters filters={filters} onApply={applyFilters} />
      </div>

      <div className="mt-10 min-w-0">
        {isLoading && (
          <LoadingState message="Buscando anuncios…" />
        )}
        {error && (
          <div className="ay-alert-error flex items-start gap-3" role="alert">
            <SearchIcon className="mt-0.5 size-5 shrink-0" />
            <div>
              <p className="font-bold">No pudimos completar la búsqueda</p>
              <p className="mt-1">{error}</p>
            </div>
          </div>
        )}
        {!isLoading && !error && result?.items.length ? (
          <>
            <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
              <div>
                <p className="ay-eyebrow">Resultados disponibles</p>
                <h2 className="mt-1 text-2xl font-bold tracking-tight text-slate-950">
                  Oportunidades para ti
                </h2>
              </div>
              <p
                className="rounded-full bg-white px-3 py-1.5 text-sm font-bold text-slate-600 shadow-sm ring-1 ring-slate-200"
                role="status"
              >
                {result.total_items}{" "}
                {result.total_items === 1
                  ? "anuncio encontrado"
                  : "anuncios encontrados"}
              </p>
            </div>
            <AdResultsList ads={result.items} />
            <Pagination
              onPageChange={changePage}
              page={result.page}
              totalPages={result.total_pages}
            />
          </>
        ) : null}
        {!isLoading && !error && result && result.items.length === 0 && (
          <SearchEmptyState
            hasFilters={hasFilters}
            onClear={() =>
              applyFilters({
                department_id: "",
                province_id: "",
                category: "",
              })
            }
          />
        )}
      </div>
    </section>
  );
}
