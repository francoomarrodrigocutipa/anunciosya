import { useEffect, useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { ArrowLeftIcon, CheckCircleIcon, LockIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { RECEIPT_STATUS_LABELS } from "../payments/types";
import { advertiserAdsApi } from "./api";
import paymentQr from "./payment-qr.svg";
import type { ReceiptPayment } from "./types";

const MAX_FILE_SIZE = 2 * 1024 * 1024;

function readImage(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(",", 2)[1]);
    reader.onerror = () => reject(new Error("No se pudo leer el archivo."));
    reader.readAsDataURL(file);
  });
}

function errorMessage(error: unknown): string {
  return error instanceof ApiError ? error.message : "No se pudo completar la solicitud. Reintenta.";
}

export function PaymentReceiptPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [payment, setPayment] = useState<ReceiptPayment | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    if (!id) return;
    let active = true;
    setPayment(null);
    setLoadError(null);
    setSubmitError(null);
    advertiserAdsApi.receiptPayment(id).then(
      (result) => {
        if (active) setPayment(result);
      },
      (error: unknown) => {
        if (!active) return;
        if (error instanceof ApiError && error.status === 401) {
          navigate("/iniciar-sesion", { replace: true });
          return;
        }
        setLoadError(errorMessage(error));
      },
    );
    return () => {
      active = false;
    };
  }, [id, navigate, reloadKey]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!payment || isSubmitting) return;
    const fields = new FormData(event.currentTarget);
    const operationReference = String(fields.get("operation_reference") ?? "").trim();
    const imageInput = event.currentTarget.querySelector<HTMLInputElement>('input[name="receipt"]');
    const image = imageInput?.files?.[0];
    if (!operationReference || !image?.size) {
      setSubmitError("Indica el número de operación y adjunta una imagen.");
      return;
    }
    if (image.size > MAX_FILE_SIZE) {
      setSubmitError("La imagen debe pesar como máximo 2 MB.");
      return;
    }
    setIsSubmitting(true);
    setSubmitError(null);
    try {
      const saved = await advertiserAdsApi.submitReceipt(payment.ad.id, {
        expected_updated_at: payment.ad.updated_at,
        operation_reference: operationReference,
        image_base64: await readImage(image),
      });
      setPayment(saved);
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        navigate("/iniciar-sesion", { replace: true });
      } else {
        setSubmitError(errorMessage(error));
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  if (id && !payment && !loadError) {
    return <LoadingState message="Cargando información de pago…" />;
  }
  if (!payment) {
    return (
      <section className="ay-panel mx-auto max-w-2xl p-6">
        <h1 className="ay-heading">Publicación no disponible</h1>
        <p className="mt-3 text-slate-700" role="alert">
          {loadError ?? "Anuncio no disponible."}
        </p>
        <Link className="ay-text-link mt-5" to="/anunciante/anuncios">
          Volver a mis anuncios
        </Link>
      </section>
    );
  }

  const receipt = payment.receipt;
  const isRejected = receipt?.status === "REJECTED";
  const isPending = receipt?.status === "PENDING";

  return (
    <section className="mx-auto min-w-0 max-w-4xl" aria-labelledby="receipt-title">
      <Link className="ay-text-link min-h-11 text-sm" to="/anunciante/anuncios">
        <ArrowLeftIcon className="size-4" />
        Volver a mis anuncios
      </Link>
      <header className="ay-page-header mt-3">
        <p className="ay-eyebrow">Publicación del anuncio</p>
        <h1 className="ay-heading mt-2" id="receipt-title">
          Comprobante de pago
        </h1>
        <p className="mt-2 break-words text-slate-700">{payment.ad.title}</p>
      </header>
      {receipt && (
        <div className={`ay-panel mt-5 max-w-2xl border-t-4 p-5 sm:p-7 ${isRejected ? "border-t-red-600" : "border-t-brand-600"}`}>
          <div className="flex items-start gap-3 sm:gap-4" role="status">
            {!isRejected && (
              <span className="grid size-11 shrink-0 place-items-center rounded-xl bg-emerald-100 text-emerald-800">
                <CheckCircleIcon className="size-6" />
              </span>
            )}
            <div className="min-w-0">
              {isPending && <p className="text-sm font-semibold text-emerald-800">Comprobante recibido</p>}
              <h2 className="mt-1 text-2xl font-bold text-slate-950">
                {RECEIPT_STATUS_LABELS[receipt.status]}
              </h2>
              <p className="mt-1 text-sm leading-relaxed text-slate-600">
                {isPending
                  ? "Guardamos tu comprobante. Tu anuncio sigue privado hasta que se verifique el pago."
                  : isRejected
                    ? "Tu anuncio sigue privado. Puedes corregir el envío desde esta página."
                    : "El administrador verificó el abono de este anuncio."}
              </p>
              {isRejected && (
                <p className="mt-3 whitespace-pre-wrap text-sm wrap-anywhere text-red-800">
                  <strong>Motivo:</strong> {receipt.rejection_reason}
                </p>
              )}
            </div>
          </div>
          <div className="mt-5 flex flex-col gap-4 rounded-xl bg-brand-50 p-4 sm:flex-row sm:items-center sm:justify-between">
            <dl className="min-w-0">
              <dt className="text-sm text-slate-600">Número de operación</dt>
              <dd className="mt-1 break-words font-semibold text-slate-950">
                {receipt.operation_reference}
              </dd>
            </dl>
            <a
              className="ay-button-secondary shrink-0"
              href={advertiserAdsApi.receiptImageUrl(payment.ad.id, receipt.id)}
            >
              Abrir mi comprobante
            </a>
          </div>
          {isPending && (
            <button className="ay-text-link mt-3 min-h-10 text-sm" onClick={() => setReloadKey((value) => value + 1)} type="button">
              Actualizar estado
            </button>
          )}
        </div>
      )}
      {(!receipt || isRejected) && (
        <div className="mt-5 grid gap-4 sm:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] sm:items-start lg:gap-5">
          <div className="ay-panel overflow-hidden">
            <div className="ay-map-surface p-5 text-white">
              <h2 className="text-xl font-extrabold">Resumen del pago</h2>
              <dl className="mt-3">
                <dt className="text-sm font-bold text-brand-100">Importe de referencia</dt>
                <dd className="mt-1 text-3xl font-extrabold tracking-tight text-citrus tabular-nums">
                  S/ {payment.amount.toFixed(2)}
                </dd>
              </dl>
            </div>
            <div className="flex flex-col items-center gap-2 p-4">
              <img alt="Código QR" className="size-40 max-w-full bg-white" src={paymentQr} />
              <a
                className="ay-button-secondary text-sm"
                href={paymentQr}
                download="anunciosya-qr.svg"
              >
                Descargar QR
              </a>
            </div>
          </div>
          <form className="ay-panel min-w-0 space-y-5 p-5 sm:p-6" onSubmit={submit}>
            <div className="border-b border-brand-950/12 pb-4">
              <h2 className="text-xl font-extrabold text-ink-950">
                {isRejected ? "Corrige tu comprobante" : "Adjunta tu comprobante"}
              </h2>
              <p className="mt-2 text-sm leading-relaxed text-slate-600">
                Ingresa el número de operación que figura en tu comprobante.
              </p>
            </div>
            <div>
              <label className="ay-label" htmlFor="operation-reference">Número de operación</label>
              <input
                className="ay-input"
                defaultValue={receipt?.operation_reference}
                id="operation-reference"
                maxLength={64}
                name="operation_reference"
                required
              />
            </div>
            <div>
              <label className="ay-label" htmlFor="receipt-image">Imagen del comprobante</label>
              <input
                accept="image/jpeg,image/png"
                aria-describedby="receipt-format"
                className="ay-input max-w-full border-dashed text-sm file:mr-3 file:cursor-pointer file:rounded-lg file:border-0 file:bg-brand-50 file:px-3 file:py-1.5 file:font-bold file:text-brand-800"
                id="receipt-image"
                name="receipt"
                required
                type="file"
              />
              <p className="mt-1 text-sm text-slate-600" id="receipt-format">JPG o PNG, hasta 2 MB.</p>
            </div>
            {submitError && (
              <div className="ay-alert-error" role="alert">
                <p>{submitError}</p>
                <button
                  className="ay-text-link mt-2"
                  onClick={() => setReloadKey((value) => value + 1)}
                  type="button"
                >
                  Actualizar estado
                </button>
              </div>
            )}
            <div className="space-y-3 border-t border-slate-200 pt-4">
              <button className="ay-button-primary w-full" disabled={isSubmitting} type="submit">
                 {isSubmitting ? "Enviando…" : isRejected ? "Reenviar comprobante" : "Enviar comprobante"}
              </button>
              <p className="flex items-center justify-center gap-2 text-sm text-slate-600">
                <LockIcon className="size-4 shrink-0" />
                Tu comprobante se guarda en privado.
              </p>
            </div>
          </form>
        </div>
      )}
    </section>
  );
}
