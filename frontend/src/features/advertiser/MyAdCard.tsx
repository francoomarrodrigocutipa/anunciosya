import { Link } from "react-router-dom";

import {
  CalendarIcon,
  LocationIcon,
} from "../../components/ui/Icons";
import { AdPrice } from "../ads/AdPrice";
import { AD_CATEGORY_LABELS } from "../ads/categories";
import { CATEGORY_APPEARANCE } from "../ads/category-appearance";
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

  const isRejected = ad.status === "DRAFT" && ad.payment_status === "REJECTED";
  const statusLabel = {
    DRAFT: ad.payment_in_review ? "En revisión" : isRejected ? "Pago rechazado" : "Borrador",
    PUBLIC: "Público",
    WITHDRAWN: "Retirado",
  }[ad.status];
  const statusClass =
    ad.payment_in_review
      ? "bg-sky-100 text-sky-900 ring-sky-200"
      : isRejected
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
  const canEdit = ad.status === "PUBLIC" || (ad.status === "DRAFT" && !ad.payment_in_review);
  const { icon: CategoryIcon, tone } = CATEGORY_APPEARANCE[ad.category];

  return (
    <article className="ay-panel h-full p-4 transition-shadow hover:shadow-md sm:p-5">
      <div className="flex h-full flex-col">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="flex flex-wrap gap-2">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-bold ring-1 ring-inset before:size-1.5 before:rounded-full before:bg-current ${statusClass}`}
            >
              {statusLabel}
            </span>
            {statusLabel === "Borrador" && (
              <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-700">
                Pendiente de pago
              </span>
            )}
            {expirationLabel && (
              <span
                className={`rounded-full px-3 py-1 text-xs font-bold ring-1 ring-inset ${expirationClass}`}
              >
                {expirationLabel}
              </span>
            )}
          </div>
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600">
            <CalendarIcon className="size-3.5" />
            Actualizado {updatedDate}
          </span>
        </div>
        {isRejected && ad.payment_rejection_reason && (
          <p className="mt-4 rounded-xl bg-red-50 p-3 text-sm wrap-anywhere text-red-800">
            <strong>Motivo:</strong> {ad.payment_rejection_reason}
          </p>
        )}
        <div className="mt-4 flex min-w-0 items-start gap-3">
          <span className={`grid size-10 shrink-0 place-items-center rounded-xl ${tone}`}>
            <CategoryIcon className="size-5" />
          </span>
          <div className="min-w-0">
            <p className="text-xs font-bold text-brand-800">{AD_CATEGORY_LABELS[ad.category]}</p>
            <h2 className="mt-1 [overflow-wrap:anywhere] text-xl leading-tight font-extrabold text-ink-950">
              {ad.title}
            </h2>
            {(ad.price != null || canEdit) && (
              <div className="mt-2 flex flex-wrap items-baseline gap-x-3">
                <AdPrice price={ad.price} />
                {canEdit && (
                  <Link
                    className="ay-text-link min-h-8 text-xs"
                    to={`/anunciante/anuncios/${ad.id}/editar#price`}
                  >
                    {ad.price == null ? "Añadir importe" : "Cambiar importe"}
                  </Link>
                )}
              </div>
            )}
            <p className="mt-2 flex items-start gap-2 text-sm text-slate-600">
              <LocationIcon className="mt-0.5 size-4 shrink-0 text-brand-700" />
              <span>{ad.department.name}, {ad.province.name}</span>
            </p>
          </div>
        </div>
        {expirationDate && ad.expiry_status !== "NOT_APPLICABLE" && (
          <div className="mt-4 rounded-xl bg-brand-50 px-3.5 py-3 text-sm text-slate-700">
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
        {ad.status === "WITHDRAWN" && withdrawalDate && (
          <div className="mt-5 rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-800">
            <p className="font-bold">
              Retirado el {withdrawalDate}
              <span className="font-medium"> (hora de Perú)</span>
            </p>
            <p className="mt-1">
              Permanece en tu historial y no se muestra públicamente.
            </p>
          </div>
        )}
        {ad.status !== "WITHDRAWN" && (
          <div className="mt-auto pt-4">
            <div className="flex flex-wrap gap-2 border-t border-brand-950/12 pt-3">
              {ad.status === "DRAFT" && (
                <Link
                  className="ay-button-primary w-full sm:w-auto"
                  to={`/anunciante/anuncios/${ad.id}/activar`}
                >
                  {ad.payment_in_review ? "Ver comprobante" : isRejected ? "Corregir comprobante" : "Enviar comprobante"}
                </Link>
              )}
              {ad.status === "PUBLIC" && ad.payment_status === "APPROVED" && (
                <Link className="ay-button-secondary" to={`/anunciante/anuncios/${ad.id}/activar`}>
                  Ver comprobante
                </Link>
              )}
              {canEdit && (
                <Link
                  className="ay-button-secondary"
                  to={`/anunciante/anuncios/${ad.id}/editar`}
                >
                  Editar
                </Link>
              )}
              {ad.status === "DRAFT" && !ad.payment_in_review && (
                <button
                  className="min-h-11 rounded-xl px-3 py-2.5 text-sm font-bold text-red-800 hover:bg-red-50"
                  onClick={() => onDelete(ad)}
                  type="button"
                >
                  Eliminar
                </button>
              )}
              {canWithdraw && (
                <button
                  className="min-h-11 rounded-xl px-3 py-2.5 text-sm font-bold text-red-800 hover:bg-red-50"
                  onClick={() => onWithdraw(ad)}
                  type="button"
                >
                  Retirar publicación
                </button>
              )}
            </div>
          </div>
        )}
      </div>
    </article>
  );
}
