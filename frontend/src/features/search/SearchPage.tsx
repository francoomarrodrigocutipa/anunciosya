import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { LocationIcon, SearchIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { AD_CATEGORIES } from "../ads/categories";
import { AdFilters } from "./AdFilters";
import { AdResultsList } from "./AdResultsList";
import { publicAdsApi } from "./api";
import { LocalMarketArt } from "./LocalMarketArt";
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
      q: searchParams.get("q")?.trim() ?? "",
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
    if (nextFilters.q) {
      next.set("q", nextFilters.q);
    }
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
    filters.q || filters.department_id || filters.province_id || filters.category,
  );

  return (
    <section aria-labelledby="public-ads-title" className="min-w-0">
      <div className="ay-map-surface overflow-hidden rounded-3xl px-6 pt-7 pb-11 text-white sm:px-10 sm:pt-8 sm:pb-13 lg:px-14">
        <div className="grid items-center gap-6 md:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)]">
          <div className="max-w-xl">
            <p className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-brand-950 px-3 py-1.5 text-xs font-bold text-citrus">
              <LocationIcon className="size-4" />
              Acceso público y gratuito
            </p>
            <h1
              className="mt-4 text-4xl leading-[1.02] font-extrabold tracking-[-0.058em] text-white sm:text-5xl lg:text-6xl"
              id="public-ads-title"
            >
              Explorar anuncios
            </h1>
            <p className="mt-4 max-w-md text-base leading-relaxed text-brand-100 sm:text-lg">
              Encuentra empleo, inmuebles, artículos y servicios en tu región. Puedes buscar
              y contactar sin crear una cuenta.
            </p>
          </div>
          <LocalMarketArt />
        </div>
      </div>

      <div className="relative z-10 mx-2 -mt-6 sm:mx-5 lg:mx-8">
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
            <div className="mb-5 flex flex-wrap items-end justify-between gap-3 border-b border-brand-950/12 pb-4">
              <div>
                <p className="ay-eyebrow">Catálogo público</p>
                <h2 className="mt-1 text-2xl font-extrabold tracking-tight text-ink-950">
                  Resultados de búsqueda
                </h2>
              </div>
              <p
                className="rounded-full bg-brand-100 px-3 py-1.5 text-sm font-bold text-brand-900"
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
                q: "",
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
