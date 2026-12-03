import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
  ArrowLeftIcon,
  ClipboardIcon,
} from "../../components/ui/Icons";
import { ApiError } from "../../lib/api/types";
import { AdForm } from "./AdForm";
import { advertiserAdsApi } from "./api";
import type { CreateAdInput } from "./types";

export function CreateAdPage() {
  const navigate = useNavigate();
  const [error, setError] = useState<unknown>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(payload: CreateAdInput) {
    setError(null);
    setIsSubmitting(true);
    try {
      await advertiserAdsApi.create(payload);
      navigate("/anunciante/anuncios", {
        replace: true,
        state: { createdDraft: true },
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
        ? "No fue posible guardar el anuncio. Inténtalo nuevamente."
        : null;

  return (
    <section aria-labelledby="create-ad-title" className="mx-auto min-w-0 max-w-4xl">
      <Link
        className="ay-text-link text-sm"
        to="/anunciante/anuncios"
      >
        <ArrowLeftIcon className="size-4" />
        Volver a mis anuncios
      </Link>
      <div className="mt-6 flex flex-col gap-5 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="ay-eyebrow">Nuevo anuncio</p>
          <h1 className="ay-heading mt-2" id="create-ad-title">
            Crear anuncio
          </h1>
          <p className="mt-3 max-w-2xl text-slate-600">
            Completa la información del anuncio. Podrás revisarla antes de publicarlo.
          </p>
        </div>
        <div className="flex max-w-xs items-start gap-3 rounded-xl border border-brand-100 bg-brand-50 p-4 text-sm text-brand-900">
          <ClipboardIcon className="mt-0.5 size-5 shrink-0 text-brand-700" />
          <p>
            Se guardará como <strong>borrador</strong>. Después podrás publicarlo mediante una
            simulación de S/ 5.00 sin cobro real.
          </p>
        </div>
      </div>
      {generalError && (
        <p className="ay-alert-error mt-6" role="alert">
          {generalError}
        </p>
      )}
      <AdForm
        error={error}
        isSubmitting={isSubmitting}
        onSubmit={handleSubmit}
      />
    </section>
  );
}
