import { Link } from "react-router-dom";

import {
  CalendarIcon,
  LocationIcon,
} from "../../components/ui/Icons";
import { AD_CATEGORY_LABELS } from "../ads/categories";
import type { PrivateAd } from "./types";

interface MyAdCardProps {
  ad: PrivateAd;
  onDelete: (ad: PrivateAd) => void;
  onWithdraw: (ad: PrivateAd) => void;
}

export function MyAdCard({ ad, onDelete, onWithdraw }: MyAdCardProps) {
  const updatedDate = new Intl.DateTimeFormat("es-PE", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(ad.updated_at));

  const statusLabel = {
    DRAFT: "Borrador",
    PUBLIC: "Público",
    WITHDRAWN: "Retirado por ti",
    RETIRED: "Retirado por administración",
  }[ad.status];
  const statusClass =
    ad.status === "RETIRED"
      ? "bg-red-50 text-red-800 ring-red-200"
      : ad.status === "WITHDRAWN"
        ? "bg-slate-200 text-slate-800 ring-slate-300"
      : ad.status === "PUBLIC"
        ? "bg-emerald-50 text-emerald-800 ring-emerald-200"
        : "bg-amber-50 text-amber-800 ring-amber-200";
  const expirationLabel =
    ad.expiry_status === "ACTIVE"
      ? "Activo"
      : ad.expiry_status === "EXPIRING_SOON"
        ? "Próximo a vencer"
        : ad.expiry_status === "EXPIRED"
          ? "Vencido"
          : null;
  const expirationClass =
    ad.expiry_status === "EXPIRED"
      ? "bg-slate-200 text-slate-800 ring-slate-300"
      : ad.expiry_status === "EXPIRING_SOON"
        ? "bg-amber-50 text-amber-900 ring-amber-300"
        : "bg-emerald-50 text-emerald-800 ring-emerald-200";
  const expirationDate =
    ad.expires_at &&
    new Intl.DateTimeFormat("es-PE", {
      dateStyle: "long",
      timeStyle: "short",
      timeZone: "America/Lima",
    }).format(new Date(ad.expires_at));
  const withdrawalDate =
    ad.withdrawn_at &&
    new Intl.DateTimeFormat("es-PE", {
      dateStyle: "long",
      timeStyle: "short",
      timeZone: "America/Lima",
    }).format(new Date(ad.withdrawn_at));
  const canWithdraw =
    ad.status === "PUBLIC" && ad.expiry_status !== "EXPIRED";

  return (
    <article className="ay-panel h-full min-w-0 p-5 hover:border-brand-200 hover:shadow-md sm:p-6">
      <div className="flex h-full flex-col">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="flex flex-wrap gap-2">
            <span
              className={`rounded-full px-3 py-1 text-xs font-bold ring-1 ring-inset ${statusClass}`}
            >
              {statusLabel}
            </span>
            {expirationLabel && (
              <span
                className={`rounded-full px-3 py-1 text-xs font-bold ring-1 ring-inset ${expirationClass}`}
              >
                {expirationLabel}
              </span>
            )}
          </div>
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500">
            <CalendarIcon className="size-3.5" />
            Actualizado {updatedDate}
          </span>
        </div>
        {expirationDate && ad.expiry_status !== "NOT_APPLICABLE" && (
          <div className="mt-5 rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
            <p className="font-bold text-slate-950">
              {ad.expiry_status === "EXPIRED"
                ? `Venció el ${expirationDate}`
                : `Vence el ${expirationDate}`}
              <span className="font-medium"> (hora de Perú)</span>
            </p>
            {ad.remaining_days !== null && ad.expiry_status !== "EXPIRED" && (
              <p className="mt-1">
                {ad.remaining_days}{" "}
                {ad.remaining_days === 1 ? "día restante" : "días restantes"}
              </p>
            )}
          </div>
        )}
        <div className="min-w-0">
          <h2 className="mt-5 break-words text-xl font-bold text-slate-950">
            {ad.title}
          </h2>
          <p className="mt-2 text-sm font-bold text-brand-700">
            {AD_CATEGORY_LABELS[ad.category]}
          </p>
          <div className="mt-3 flex items-start gap-2 text-sm text-slate-600">
            <LocationIcon className="mt-0.5 size-4 shrink-0 text-brand-600" />
            <span>
              {ad.department.name}, {ad.province.name}
            </span>
          </div>
        </div>
        {ad.status === "RETIRED" && ad.removal_reason && (
          <div className="mt-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-950">
            <p className="font-bold">Motivo del retiro</p>
            <p className="mt-1 whitespace-pre-wrap break-words">
              {ad.removal_reason}
            </p>
          </div>
        )}
        {ad.status === "WITHDRAWN" && withdrawalDate && (
          <div className="mt-5 rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-800">
            <p className="font-bold">
              Retiraste esta publicación el {withdrawalDate}
              <span className="font-medium"> (hora de Perú)</span>
            </p>
            <p className="mt-1">
              Permanece en tu historial y no se muestra públicamente.
            </p>
          </div>
        )}
        {ad.status === "DRAFT" && (
          <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:self-start">
            <Link
              className="ay-button-primary w-full sm:w-auto"
              to={`/anunciante/anuncios/${ad.id}/activar`}
            >
              Publicar
            </Link>
            <Link
              className="ay-button-secondary w-full sm:w-auto"
              to={`/anunciante/anuncios/${ad.id}/editar`}
            >
              Editar
            </Link>
            <button
              className="inline-flex min-h-11 items-center justify-center rounded-xl border border-red-300 bg-white px-5 py-2.5 text-sm font-bold text-red-700 hover:border-red-400 hover:bg-red-50"
              onClick={() => onDelete(ad)}
              type="button"
            >
              Eliminar
            </button>
          </div>
        )}
        {ad.status === "PUBLIC" && (
          <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:self-start">
            <Link
              className="ay-button-secondary w-full sm:w-auto"
              to={`/anunciante/anuncios/${ad.id}/editar`}
            >
              Editar
            </Link>
            {canWithdraw && (
              <button
                className="inline-flex min-h-11 items-center justify-center rounded-xl border border-red-300 bg-white px-5 py-2.5 text-sm font-bold text-red-700 hover:border-red-400 hover:bg-red-50"
                onClick={() => onWithdraw(ad)}
                type="button"
              >
                Retirar publicación
              </button>
            )}
          </div>
        )}
      </div>
    </article>
  );
}
