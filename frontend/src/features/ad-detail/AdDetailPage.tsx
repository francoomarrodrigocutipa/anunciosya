import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";

import {
  ArrowLeftIcon,
  CalendarIcon,
  LocationIcon,
} from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { AdPrice } from "../ads/AdPrice";
import { AD_CATEGORY_LABELS } from "../ads/categories";
import { CATEGORY_APPEARANCE } from "../ads/category-appearance";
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
  const { icon: CategoryIcon, tone } = CATEGORY_APPEARANCE[ad.category];

  return (
    <article className="mx-auto min-w-0 max-w-6xl">
      <Link className="ay-button-secondary text-sm" to={returnTo}>
        <ArrowLeftIcon className="size-4" />
        Volver a resultados
      </Link>
      <div className="mt-5 grid min-w-0 gap-5 md:grid-cols-[minmax(0,1fr)_minmax(16rem,0.56fr)] md:items-start lg:gap-7">
        <div className="ay-panel overflow-hidden">
          <div className={`relative overflow-hidden p-5 sm:p-8 ${tone}`}>
            <CategoryIcon className="pointer-events-none absolute -right-4 -bottom-12 size-56 rotate-[-12deg] opacity-10" />
            <span className="relative inline-flex items-center gap-2 rounded-full bg-white/85 px-3 py-1.5 text-xs font-extrabold">
              <CategoryIcon className="size-4" />
              {AD_CATEGORY_LABELS[ad.category]}
            </span>
            <h1 className="ay-heading relative mt-4 [overflow-wrap:anywhere]">
              {ad.title}
            </h1>
            {ad.price != null && (
              <div className="relative mt-3">
                <AdPrice price={ad.price} />
              </div>
            )}
            <div className="relative mt-5 flex flex-wrap gap-x-5 gap-y-2 text-sm font-bold text-ink-950">
              <span className="inline-flex items-center gap-2">
                <LocationIcon className="size-4 shrink-0" />
                {ad.department.name}, {ad.province.name}
              </span>
              <span className="inline-flex items-center gap-2">
                <CalendarIcon className="size-4 shrink-0" />
                Publicado el {publishedDate}
              </span>
            </div>
          </div>
          <section
            aria-labelledby="description-title"
             className="p-5 sm:p-8"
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
