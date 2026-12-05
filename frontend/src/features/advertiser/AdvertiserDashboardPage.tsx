import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  ArrowRightIcon,
  CalendarIcon,
  CheckCircleIcon,
  ClipboardIcon,
  GlobeIcon,
  PlusIcon,
} from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { advertiserAdsApi } from "./api";
import type { ExpirationSummary } from "./types";

const expirationCards = [
  { field: "active", label: "Activos", hint: "Más de 3 días de vigencia", icon: CheckCircleIcon, tone: "bg-brand-100 text-brand-900" },
  { field: "expiring_soon", label: "Próximos a vencer", hint: "3 días o menos", icon: CalendarIcon, tone: "bg-amber-100 text-amber-900" },
  { field: "expired", label: "Vencidos", hint: "Conservados en tu cuenta", icon: ClipboardIcon, tone: "bg-slate-100 text-slate-800" },
] as const;

export function AdvertiserDashboardPage() {
  const [summary, setSummary] = useState<ExpirationSummary | null>(null);
  const [summaryError, setSummaryError] = useState(false);

  useEffect(() => {
    let active = true;
    advertiserAdsApi
      .expirationSummary()
      .then((result) => {
        if (active) setSummary(result);
      })
      .catch(() => {
        if (active) setSummaryError(true);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <section aria-labelledby="dashboard-title">
      <div className="ay-map-surface flex flex-wrap items-end justify-between gap-5 rounded-3xl px-5 py-7 text-white sm:px-8 sm:py-9">
        <div>
          <p className="text-xs font-bold tracking-[0.16em] text-citrus uppercase">
            Área privada
          </p>
          <h1
            className="mt-3 text-3xl leading-tight font-extrabold tracking-[-0.045em] sm:text-4xl"
            id="dashboard-title"
          >
            Panel del anunciante
          </h1>
          <p className="mt-3 max-w-lg leading-relaxed text-brand-100">
            Prepara tus borradores, consulta su revisión y controla la vigencia de tus publicaciones.
          </p>
        </div>
        <Link className="ay-button-bright" to="/anunciante/anuncios/nuevo">
          <PlusIcon className="size-4" />
          Crear anuncio
        </Link>
      </div>

      <section aria-labelledby="expiration-summary-title" className="mt-6">
        <div>
          <p className="ay-eyebrow">Vigencia</p>
          <h2
            className="mt-2 text-2xl font-bold text-slate-950"
            id="expiration-summary-title"
          >
            Resumen de tus anuncios
          </h2>
        </div>
        {!summary && !summaryError && (
          <div className="mt-4">
            <LoadingState message="Cargando resumen de vigencia…" />
          </div>
        )}
        {summaryError && (
          <p className="ay-alert-error mt-4" role="alert">
            No fue posible cargar el resumen de vigencia. Inténtalo nuevamente.
          </p>
        )}
        {summary && (
          <dl className="mt-4 grid gap-3 sm:grid-cols-3">
            {expirationCards.map(({ field, label, hint, icon: StatIcon, tone }) => (
              <div className="ay-panel relative p-4 xl:p-5" key={field}>
                <dt className="pr-11 text-sm font-bold text-ink-950">
                  {label}
                  <span className={`absolute top-4 right-4 grid size-9 place-items-center rounded-lg ${tone}`}>
                    <StatIcon className="size-5" />
                  </span>
                </dt>
                <dd className="mt-2 text-xs text-slate-600">
                  <span className="mb-1 block text-3xl leading-none font-extrabold text-ink-950 tabular-nums">
                    {summary[field]}
                  </span>
                  {hint}
                </dd>
              </div>
            ))}
          </dl>
        )}
      </section>

      <div className="mt-6 grid gap-5 md:grid-cols-2">
        <Link
          className="ay-panel group flex items-start gap-4 p-5 transition-shadow hover:border-brand-200 hover:shadow-md sm:p-6"
          to="/anunciante/anuncios"
        >
          <span className="ay-icon-tile">
            <ClipboardIcon className="size-5" />
          </span>
          <span className="min-w-0">
            <span className="block text-lg font-bold text-slate-950">
              Ver mis anuncios
            </span>
            <span className="mt-1 block text-sm leading-6 text-slate-600">
              Consulta tus anuncios y actualiza sus importes.
            </span>
            <span className="mt-4 inline-flex items-center gap-1.5 text-sm font-bold text-brand-700 group-hover:gap-2.5">
              Abrir listado
              <ArrowRightIcon className="size-4" />
            </span>
          </span>
        </Link>
        <div className="ay-page-header flex items-start gap-4 p-5 sm:p-6">
          <span className="ay-icon-tile">
            <GlobeIcon className="size-5" />
          </span>
          <div>
            <h2 className="text-lg font-bold text-slate-950">
              Revisión de publicaciones
            </h2>
            <p className="mt-1 text-sm leading-6 text-slate-600">
              Guarda tu borrador, envía el comprobante y consulta su estado en Mis anuncios.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
