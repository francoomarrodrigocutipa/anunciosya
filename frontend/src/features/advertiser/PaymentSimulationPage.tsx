import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { ArrowLeftIcon, CheckCircleIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { advertiserAdsApi } from "./api";
import type { PaymentSimulation } from "./types";

function errorMessage(error: unknown): string {
  return error instanceof ApiError
    ? error.message
    : "No fue posible completar la simulación. Inténtalo nuevamente.";
}

export function PaymentSimulationPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [payment, setPayment] = useState<PaymentSimulation | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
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
      .beginPaymentSimulation(id)
      .then((response) => {
        if (active) {
          setPayment(response);
        }
      })
      .catch((error: unknown) => {
        if (!active) {
          return;
        }
        if (error instanceof ApiError && error.status === 401) {
          navigate("/iniciar-sesion", { replace: true });
          return;
        }
        setLoadError(errorMessage(error));
      })
      .finally(() => {
        if (active) {
          setIsLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [id, navigate, reloadKey]);

  async function confirm() {
    if (!id || !payment || isSubmitting) {
      return;
    }
    setIsSubmitting(true);
    setActionError(null);
    try {
      await advertiserAdsApi.confirmPaymentSimulation(id, payment.id);
      navigate("/anunciante/anuncios", {
        replace: true,
        state: { published: true },
      });
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        navigate("/iniciar-sesion", { replace: true });
        return;
      }
      setActionError(errorMessage(error));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function cancel() {
    if (!id || !payment || isSubmitting) {
      return;
    }
    setIsSubmitting(true);
    setActionError(null);
    try {
      await advertiserAdsApi.cancelPaymentSimulation(id, payment.id);
      navigate("/anunciante/anuncios", {
        replace: true,
        state: { paymentCancelled: true },
      });
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        navigate("/iniciar-sesion", { replace: true });
        return;
      }
      setActionError(errorMessage(error));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return <LoadingState message="Preparando simulación…" />;
  }

  if (loadError || !payment) {
    return (
      <section className="ay-panel mx-auto max-w-2xl px-6 py-12 text-center">
        <h1 className="text-2xl font-bold">Publicación no disponible</h1>
        <p className="mt-3 text-slate-700" role="alert">
          {loadError ?? "Anuncio no disponible."}
        </p>
        <div className="mt-6 flex flex-col justify-center gap-3 sm:flex-row">
          <Link className="ay-button-secondary" to="/anunciante/anuncios">
            Volver a mis anuncios
          </Link>
          <button
            className="ay-button-primary"
            onClick={() => setReloadKey((value) => value + 1)}
            type="button"
          >
            Reintentar
          </button>
        </div>
      </section>
    );
  }

  return (
    <section aria-labelledby="payment-title" className="mx-auto min-w-0 max-w-3xl">
      <Link className="ay-text-link text-sm" to="/anunciante/anuncios">
        <ArrowLeftIcon className="size-4" />
        Volver a mis anuncios
      </Link>

      <div className="mt-6">
        <p className="ay-eyebrow">Publicación del anuncio</p>
        <h1 className="ay-heading mt-2" id="payment-title">
          Pago simulado
        </h1>
        <p className="mt-3 text-slate-600">
          Revisa la demostración antes de confirmar la publicación.
        </p>
      </div>

      <div className="mt-6 rounded-2xl border-2 border-amber-300 bg-amber-50 p-5 text-amber-950">
        <p className="font-extrabold">Simulación sin cobro real</p>
        <p className="mt-1">{payment.demonstration_notice}</p>
        <p className="mt-2 text-sm">
          No se solicitarán tarjetas, cuentas, billeteras ni comprobantes.
        </p>
      </div>

      <div className="ay-panel mt-6 p-5 sm:p-7">
        <h2 className="text-lg font-bold text-slate-950">Resumen</h2>
        <dl className="mt-5 grid gap-5 sm:grid-cols-2">
          <div className="min-w-0">
            <dt className="text-sm font-semibold text-slate-500">Anuncio</dt>
            <dd className="mt-1 break-words font-bold text-slate-950">
              {payment.ad.title}
            </dd>
          </div>
          <div>
            <dt className="text-sm font-semibold text-slate-500">
              Importe de demostración
            </dt>
            <dd className="mt-1 text-2xl font-extrabold text-brand-800">S/ 5.00</dd>
          </div>
        </dl>
      </div>

      {actionError && (
        <div className="ay-alert-error mt-6" role="alert">
          <p>{actionError}</p>
          <p className="mt-2 text-sm">
            El anuncio no fue publicado. Revisa su estado actual o vuelve a intentarlo.
          </p>
        </div>
      )}

      <div className="ay-panel mt-6 flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-2 text-sm text-slate-600">
          <CheckCircleIcon className="mt-0.5 size-5 shrink-0 text-brand-700" />
          <p>La publicación solo se activa al confirmar explícitamente.</p>
        </div>
        <div className="flex w-full flex-col-reverse gap-3 sm:w-auto sm:flex-row">
          <button
            className="ay-button-secondary w-full sm:w-auto"
            disabled={isSubmitting}
            onClick={cancel}
            type="button"
          >
            {isSubmitting ? "Procesando…" : "Cancelar"}
          </button>
          <button
            className="ay-button-primary w-full sm:w-auto"
            disabled={isSubmitting}
            onClick={confirm}
            type="button"
          >
            {isSubmitting ? "Procesando…" : "Confirmar simulación y publicar"}
          </button>
        </div>
      </div>
    </section>
  );
}
