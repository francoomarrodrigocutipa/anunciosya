import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";

import {
  ArrowLeftIcon,
  CalendarIcon,
  LocationIcon,
} from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { AD_CATEGORY_LABELS } from "../ads/categories";
import { AdContactPanel } from "./AdContactPanel";
import { publicAdDetailApi } from "./api";
import { NotAvailablePage } from "./NotAvailablePage";
import type { PublicAdDetail } from "./types";

interface DetailLocationState {
  search?: unknown;
}

export function AdDetailPage() {
  const { id } = useParams();
  const location = useLocation();
  const [ad, setAd] = useState<PublicAdDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isUnavailable, setIsUnavailable] = useState(false);
  const [hasError, setHasError] = useState(false);

  const state = (location.state ?? {}) as DetailLocationState;
  const search =
    typeof state.search === "string" && state.search.startsWith("?")
      ? state.search
      : "";
  const returnTo = `/anuncios${search}`;

  useEffect(() => {
    let active = true;
    setAd(null);
    setIsLoading(true);
    setIsUnavailable(false);
    setHasError(false);
    if (!id) {
      setIsUnavailable(true);
      setIsLoading(false);
      return;
    }
    publicAdDetailApi
      .get(id)
      .then((response) => {
        if (active) {
          setAd(response);
        }
      })
      .catch((error: unknown) => {
        if (!active) {
          return;
        }
        if (error instanceof ApiError && error.status === 404) {
          setIsUnavailable(true);
        } else {
          setHasError(true);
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
  }, [id]);

  if (isLoading) {
    return <LoadingState message="Cargando anuncio…" />;
  }
  if (isUnavailable) {
    return <NotAvailablePage returnTo={returnTo} />;
  }
  if (hasError || !ad) {
    return (
      <section className="ay-panel mx-auto max-w-2xl p-6">
        <p className="ay-alert-error" role="alert">
          No fue posible cargar el anuncio. Inténtalo nuevamente.
        </p>
        <Link className="ay-text-link mt-5 text-sm" to={returnTo}>
          <ArrowLeftIcon className="size-4" />
          Volver a resultados
        </Link>
      </section>
    );
  }

  const publishedDate = new Intl.DateTimeFormat("es-PE", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(new Date(ad.created_at));

  return (
    <article className="mx-auto min-w-0 max-w-6xl">
      <Link className="ay-text-link text-sm" to={returnTo}>
        <ArrowLeftIcon className="size-4" />
        Volver a resultados
      </Link>
      <div className="mt-6 grid min-w-0 gap-6 lg:grid-cols-[minmax(0,1fr)_22rem] lg:items-start">
        <div className="ay-panel min-w-0 overflow-hidden">
          <div className="border-b border-slate-200 bg-slate-50/70 p-6 sm:p-8">
            <span className="inline-flex rounded-full bg-brand-50 px-3 py-1 text-xs font-bold text-brand-700 ring-1 ring-brand-200 ring-inset">
              {AD_CATEGORY_LABELS[ad.category]}
            </span>
            <h1 className="mt-4 break-words text-3xl leading-tight font-bold tracking-[-0.04em] text-slate-950 sm:text-4xl">
              {ad.title}
            </h1>
            <div className="mt-5 flex flex-wrap gap-x-5 gap-y-2 text-sm font-semibold text-slate-600">
              <span className="inline-flex items-center gap-2">
                <LocationIcon className="size-4 text-brand-600" />
                {ad.department.name}, {ad.province.name}
              </span>
              <span className="inline-flex items-center gap-2">
                <CalendarIcon className="size-4 text-brand-600" />
                Publicado el {publishedDate}
              </span>
            </div>
          </div>
          <section
            aria-labelledby="description-title"
            className="p-6 sm:p-8"
          >
            <h2
              className="text-xl font-bold text-slate-950"
              id="description-title"
            >
              Descripción
            </h2>
            <p className="mt-4 whitespace-pre-wrap break-words leading-8 text-slate-700">
              {ad.description}
            </p>
          </section>
        </div>
        <AdContactPanel contact={ad} />
      </div>
    </article>
  );
}
