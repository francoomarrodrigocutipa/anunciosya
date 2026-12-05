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
        className="ay-text-link min-h-10 text-sm"
        to="/anunciante/anuncios"
      >
        <ArrowLeftIcon className="size-4" />
        Volver a mis anuncios
      </Link>
      <header className="ay-page-header mt-3 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="ay-eyebrow">Publicación</p>
          <h1 className="ay-heading mt-2" id="create-ad-title">
            Crear anuncio
          </h1>
          <p className="mt-3 max-w-2xl text-slate-600">
            Describe lo que ofreces y elige cómo podrán contactarte.
          </p>
        </div>
        <div className="flex max-w-64 items-start gap-3 rounded-xl bg-brand-100 p-3 text-sm text-brand-900">
          <ClipboardIcon className="mt-0.5 size-5 shrink-0" />
          <p>
            Se guardará como <strong>borrador</strong>. Podrás enviar el comprobante desde
            Mis anuncios.
          </p>
        </div>
      </header>
      {generalError && (
        <p className="ay-alert-error mt-6" role="alert">
          {generalError}
        </p>
      )}
      <AdForm
        error={error}
        isSubmitting={isSubmitting}
        onSubmit={handleSubmit}
        wizard
      />
    </section>
  );
}
