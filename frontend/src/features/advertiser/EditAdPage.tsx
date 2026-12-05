import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";

import { ArrowLeftIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { AdForm } from "./AdForm";
import { advertiserAdsApi } from "./api";
import type { AdFormValues, PrivateAd } from "./types";

function formValues(ad: PrivateAd): AdFormValues {
  return {
    title: ad.title,
    description: ad.description,
    category: ad.category,
    price: ad.price ?? null,
    department_id: ad.department.id,
    province_id: ad.province.id,
    contact_name: ad.contact_name,
    contact_phone: ad.contact_phone ?? "",
    contact_email: ad.contact_email ?? "",
  };
}

export function EditAdPage() {
  const { id } = useParams();
  const { hash } = useLocation();
  const navigate = useNavigate();
  const [ad, setAd] = useState<PrivateAd | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    if (!id) {
      setLoadError("Anuncio no disponible.");
      setIsLoading(false);
      return;
    }
    let active = true;
    setIsLoading(true);
    setLoadError(null);
    advertiserAdsApi
      .get(id)
      .then((response) => {
        if (!active) {
          return;
        }
        if (response.payment_in_review) {
          setLoadError("El anuncio está en revisión y no se puede editar.");
          return;
        }
        if (!["DRAFT", "PUBLIC"].includes(response.status)) {
          setLoadError("El anuncio ya no está disponible para edición.");
          return;
        }
        setAd(response);
      })
      .catch((requestError: unknown) => {
        if (!active) {
          return;
        }
        setLoadError(
          requestError instanceof ApiError
            ? requestError.message
            : "No fue posible cargar el anuncio. Inténtalo nuevamente.",
        );
      })
      .finally(() => {
        if (active) {
          setIsLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [id, reloadKey]);

  async function handleSubmit(payload: AdFormValues) {
    if (!id || !ad) {
      return;
    }
    setError(null);
    setIsSubmitting(true);
    try {
      await advertiserAdsApi.update(id, {
        ...payload,
        expected_updated_at: ad.updated_at,
      });
      navigate("/anunciante/anuncios", {
        replace: true,
        state: { updated: true },
      });
    } catch (submissionError) {
      setError(submissionError);
    } finally {
      setIsSubmitting(false);
    }
  }

  const generalError =
    error instanceof ApiError
      ? error.message
      : error
        ? "No fue posible guardar los cambios. Inténtalo nuevamente."
        : null;
  const hasConflict = error instanceof ApiError && error.code === "edit_conflict";

  if (isLoading) {
    return <LoadingState message="Cargando anuncio…" />;
  }

  if (loadError || !ad) {
    return (
      <section className="ay-panel mx-auto max-w-2xl px-6 py-12 text-center">
        <h1 className="text-2xl font-bold">Anuncio no disponible para edición</h1>
        <p className="mt-3 text-slate-700">{loadError ?? "Anuncio no disponible."}</p>
        <Link className="ay-button-primary mt-6" to="/anunciante/anuncios">
          Volver a mis anuncios
        </Link>
      </section>
    );
  }

  return (
    <section aria-labelledby="edit-ad-title" className="mx-auto min-w-0 max-w-4xl">
      <Link className="ay-text-link min-h-10 text-sm" to="/anunciante/anuncios">
        <ArrowLeftIcon className="size-4" />
        Volver a mis anuncios
      </Link>
      <header className="ay-page-header mt-3">
        <p className="ay-eyebrow">
          {ad.status === "DRAFT"
            ? "Borrador"
            : ad.expiry_status === "EXPIRED"
              ? "Anuncio vencido"
              : "Anuncio publicado"}
        </p>
        <h1 className="ay-heading mt-2" id="edit-ad-title">
          Editar anuncio
        </h1>
        <p className="mt-3 max-w-2xl text-slate-600">
          {ad.status === "DRAFT"
            ? "Actualiza la información. El anuncio permanecerá como borrador."
            : ad.expiry_status === "EXPIRED"
              ? "Actualiza la información del historial. El anuncio seguirá vencido y no volverá a publicarse."
              : "Actualiza la información sin generar otro pago ni reiniciar la vigencia actual."}
        </p>
      </header>
      {generalError && (
        <div className="ay-alert-error mt-6" role="alert">
          <p>{generalError}</p>
          {hasConflict && (
            <button
              className="ay-text-link mt-3"
              onClick={() => {
                setError(null);
                setAd(null);
                setReloadKey((value) => value + 1);
              }}
              type="button"
            >
              Recargar información
            </button>
          )}
        </div>
      )}
      <AdForm
        error={error}
        focusPrice={hash === "#price"}
        initialValues={formValues(ad)}
        isSubmitting={isSubmitting}
        onCancel={() => navigate("/anunciante/anuncios")}
        onSubmit={handleSubmit}
        submitLabel="Guardar cambios"
        submittingLabel="Guardando…"
      />
    </section>
  );
}
