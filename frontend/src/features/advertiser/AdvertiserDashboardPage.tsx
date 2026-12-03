import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  ArrowRightIcon,
  ClipboardIcon,
  GlobeIcon,
  PlusIcon,
} from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { advertiserAdsApi } from "./api";
import type { ExpirationSummary } from "./types";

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
      <div className="relative overflow-hidden rounded-3xl bg-brand-700 px-6 py-8 text-white shadow-xl shadow-brand-950/15 sm:px-10 sm:py-10">
        <div
          aria-hidden="true"
          className="absolute -top-20 -right-12 size-56 rounded-full bg-white/10 blur-2xl"
        />
        <div className="relative">
          <p className="text-xs font-bold tracking-[0.16em] text-brand-100 uppercase">
            Área privada
          </p>
          <h1
            className="mt-3 text-3xl font-bold tracking-[-0.04em] sm:text-4xl"
            id="dashboard-title"
          >
            Panel del anunciante
          </h1>
          <p className="mt-4 max-w-2xl leading-7 text-brand-100">
            Prepara tus anuncios, publícalos para toda la comunidad y mantenlos
            organizados desde tu cuenta.
          </p>
          <Link
            className="mt-7 inline-flex min-h-11 items-center gap-2 rounded-xl bg-white px-5 py-2.5 text-sm font-bold text-brand-700 shadow-sm hover:bg-brand-50 focus-visible:outline-none"
            to="/anunciante/anuncios/nuevo"
          >
            <PlusIcon className="size-4" />
            Crear anuncio
          </Link>
        </div>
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
          <dl className="mt-4 grid gap-4 sm:grid-cols-3">
            <div className="ay-panel border-emerald-200 p-5">
              <dt className="text-sm font-bold text-emerald-800">Activos</dt>
              <dd className="mt-2 text-3xl font-extrabold text-slate-950">
                {summary.active}
              </dd>
              <p className="mt-1 text-sm text-slate-600">
                Más de 3 días de vigencia
              </p>
            </div>
            <div className="ay-panel border-amber-200 p-5">
              <dt className="text-sm font-bold text-amber-800">
                Próximos a vencer
              </dt>
              <dd className="mt-2 text-3xl font-extrabold text-slate-950">
                {summary.expiring_soon}
              </dd>
              <p className="mt-1 text-sm text-slate-600">3 días o menos</p>
            </div>
            <div className="ay-panel border-slate-300 p-5">
              <dt className="text-sm font-bold text-slate-700">Vencidos</dt>
              <dd className="mt-2 text-3xl font-extrabold text-slate-950">
                {summary.expired}
              </dd>
              <p className="mt-1 text-sm text-slate-600">
                Conservados en tu cuenta
              </p>
            </div>
          </dl>
        )}
      </section>

      <div className="mt-6 grid gap-5 md:grid-cols-2">
        <Link
          className="ay-panel group flex min-w-0 items-start gap-4 p-6 hover:border-brand-200 hover:shadow-md focus-visible:outline-none"
          to="/anunciante/anuncios"
        >
          <span className="grid size-11 shrink-0 place-items-center rounded-xl bg-brand-50 text-brand-700">
            <ClipboardIcon className="size-5" />
          </span>
          <span className="min-w-0">
            <span className="block text-lg font-bold text-slate-950">
              Ver mis anuncios
            </span>
            <span className="mt-1 block text-sm leading-6 text-slate-600">
              Consulta todos tus anuncios y su información principal.
            </span>
            <span className="mt-4 inline-flex items-center gap-1.5 text-sm font-bold text-brand-700 group-hover:gap-2.5">
              Abrir listado
              <ArrowRightIcon className="size-4" />
            </span>
          </span>
        </Link>
        <div className="ay-panel flex min-w-0 items-start gap-4 p-6">
          <span className="grid size-11 shrink-0 place-items-center rounded-xl bg-emerald-50 text-emerald-700">
            <GlobeIcon className="size-5" />
          </span>
          <div>
            <h2 className="text-lg font-bold text-slate-950">
              Publicación bajo tu control
            </h2>
            <p className="mt-1 text-sm leading-6 text-slate-600">
              Guardar crea un borrador. Tú decides cuándo publicarlo mediante la
              simulación claramente identificada.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
