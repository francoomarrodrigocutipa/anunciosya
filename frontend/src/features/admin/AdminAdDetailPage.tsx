import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { ArrowLeftIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { AD_CATEGORY_LABELS } from "../ads/categories";
import { adminAdsApi } from "./api";
import { RetireAdDialog } from "./RetireAdDialog";
import type { AdminAd } from "./types";

export function AdminAdDetailPage() {
  const { id } = useParams();
  const [ad, setAd] = useState<AdminAd | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [showDialog, setShowDialog] = useState(false);
  const [reason, setReason] = useState("");
  const [actionError, setActionError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    if (!id) {
      setLoadError("Anuncio no disponible.");
      setIsLoading(false);
      return;
    }
    let active = true;
    adminAdsApi
      .get(id)
      .then((response) => {
        if (active) {
          setAd(response);
        }
      })
      .catch((error: unknown) => {
        if (active) {
          setLoadError(
            error instanceof ApiError
              ? error.message
              : "No fue posible cargar el anuncio.",
          );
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

  async function confirmRetirement() {
    if (!id || !ad || !reason.trim() || isSubmitting) {
      return;
    }
    setIsSubmitting(true);
    setActionError(null);
    try {
      const updated = await adminAdsApi.retire(id, reason);
      setAd(updated);
      setShowDialog(false);
      setReason("");
      setNotice("El anuncio fue retirado y dejó de estar disponible públicamente.");
    } catch (error) {
      setActionError(
        error instanceof ApiError
          ? error.message
          : "No fue posible retirar el anuncio.",
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return <LoadingState message="Cargando anuncio…" />;
  }
  if (loadError || !ad) {
    return (
      <section className="ay-panel px-6 py-12 text-center">
        <h1 className="text-2xl font-bold">Anuncio no disponible</h1>
        <p className="mt-3 text-slate-700" role="alert">
          {loadError ?? "Anuncio no disponible."}
        </p>
        <Link className="ay-button-secondary mt-6" to="/admin/anuncios">
          Volver al listado
        </Link>
      </section>
    );
  }

  return (
    <section className="mx-auto min-w-0 max-w-4xl">
      <Link className="ay-text-link text-sm" to="/admin/anuncios">
        <ArrowLeftIcon className="size-4" />
        Volver a anuncios
      </Link>
      <div className="ay-panel mt-6 p-6 sm:p-8">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p className="ay-eyebrow">
              {ad.source === "DEMO" ? "Demostración" : "Anuncio de anunciante"}
            </p>
            <h1 className="mt-2 break-words text-3xl font-bold">{ad.title}</h1>
          </div>
          <span className="rounded-full bg-slate-100 px-3 py-1 text-sm font-bold">
            {ad.status === "DRAFT"
              ? "Borrador"
              : ad.status === "PUBLIC"
                ? "Público"
                : ad.status === "WITHDRAWN"
                  ? "Retirado por anunciante"
                  : "Retirado por administración"}
          </span>
        </div>
        <p className="mt-5 whitespace-pre-wrap break-words leading-7 text-slate-700">
          {ad.description}
        </p>
        <dl className="mt-7 grid gap-5 border-t border-slate-200 pt-6 sm:grid-cols-2">
          <div>
            <dt className="text-sm font-bold text-slate-500">Categoría</dt>
            <dd className="mt-1">{AD_CATEGORY_LABELS[ad.category]}</dd>
          </div>
          <div>
            <dt className="text-sm font-bold text-slate-500">Ubicación</dt>
            <dd className="mt-1">
              {ad.department.name}, {ad.province.name}
            </dd>
          </div>
          <div>
            <dt className="text-sm font-bold text-slate-500">Propietario</dt>
            <dd className="mt-1 break-all">
              {ad.owner?.email ?? "Sin propietario anunciante"}
            </dd>
          </div>
          <div>
            <dt className="text-sm font-bold text-slate-500">Contacto</dt>
            <dd className="mt-1 break-words">
              {ad.contact_name}
              {ad.contact_email ? ` · ${ad.contact_email}` : ""}
              {ad.contact_phone ? ` · ${ad.contact_phone}` : ""}
            </dd>
          </div>
        </dl>

        {ad.retirement && (
          <div className="mt-7 rounded-2xl border border-red-200 bg-red-50 p-5 text-red-950">
            <h2 className="font-bold">Historial de retiro</h2>
            <p className="mt-2 whitespace-pre-wrap break-words">
              {ad.retirement.reason}
            </p>
            <p className="mt-2 text-sm">
              Retirado el{" "}
              {new Intl.DateTimeFormat("es-PE", {
                dateStyle: "medium",
                timeStyle: "short",
              }).format(new Date(ad.retirement.retired_at))}
            </p>
          </div>
        )}
        {ad.status === "WITHDRAWN" && ad.withdrawn_at && (
          <div className="mt-7 rounded-2xl border border-slate-200 bg-slate-50 p-5 text-slate-900">
            <h2 className="font-bold">Retiro voluntario del anunciante</h2>
            <p className="mt-2 text-sm">
              Retirado el{" "}
              {new Intl.DateTimeFormat("es-PE", {
                dateStyle: "medium",
                timeStyle: "short",
              }).format(new Date(ad.withdrawn_at))}
            </p>
          </div>
        )}
        {notice && (
          <p className="ay-alert-success mt-6" role="status">
            {notice}
          </p>
        )}
        {!["WITHDRAWN", "RETIRED"].includes(ad.status) && (
          <button
            className="mt-7 inline-flex min-h-11 items-center justify-center rounded-xl bg-red-700 px-5 py-2.5 text-sm font-bold text-white hover:bg-red-800"
            onClick={() => {
              setActionError(null);
              setShowDialog(true);
            }}
            type="button"
          >
            Retirar anuncio
          </button>
        )}
      </div>
      {showDialog && (
        <RetireAdDialog
          ad={ad}
          error={actionError}
          isSubmitting={isSubmitting}
          onCancel={() => {
            if (!isSubmitting) {
              setShowDialog(false);
              setActionError(null);
              setReason("");
            }
          }}
          onConfirm={confirmRetirement}
          onReasonChange={setReason}
          reason={reason}
        />
      )}
    </section>
  );
}
