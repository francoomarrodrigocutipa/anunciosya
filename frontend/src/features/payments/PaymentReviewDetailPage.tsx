import { useEffect, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";

import { ArrowLeftIcon, LockIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { useSession } from "../auth/SessionContext";
import { paymentReviewsApi } from "./api";
import { RECEIPT_STATUS_LABELS, type PaymentDecision, type PaymentReview } from "./types";

const reviewedAt = new Intl.DateTimeFormat("es-PE", {
  dateStyle: "medium",
  timeStyle: "short",
  timeZone: "America/Lima",
});

function message(error: unknown, fallback: string): string {
  return error instanceof ApiError
    ? Object.values(error.fields ?? {})[0]?.[0] ?? error.message
    : fallback;
}

export function PaymentReviewDetailPage() {
  const { id } = useParams();
  const { advertiser } = useSession();
  const [receipt, setReceipt] = useState<PaymentReview | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [decisionError, setDecisionError] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);
  const [decision, setDecision] = useState<PaymentDecision["status"]>("APPROVED");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (!id) return;
    let active = true;
    setReceipt(null);
    setLoadError(null);
    setDecisionError(null);
    setDecision("APPROVED");
    void paymentReviewsApi.get(id).then(
      (result) => { if (active) setReceipt(result); },
      (failure: unknown) => {
        if (active) setLoadError(message(failure, "No se pudo cargar el comprobante."));
      },
    );
    return () => { active = false; };
  }, [id, reloadKey]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!receipt || isSubmitting) return;
    const fields = new FormData(event.currentTarget);
    const payload: PaymentDecision = decision === "APPROVED"
      ? {
          status: decision,
          verified_reference: String(fields.get("verified_reference") ?? "").trim(),
          verified_payment_date: String(fields.get("verified_payment_date") ?? ""),
        }
      : { status: decision, reason: String(fields.get("reason") ?? "").trim() };
    setIsSubmitting(true);
    setDecisionError(null);
    try {
      setReceipt(await paymentReviewsApi.decide(receipt.id, payload));
    } catch (failure) {
      setDecisionError(message(failure, "No se pudo guardar la decisión. Inténtalo nuevamente."));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <section aria-labelledby="review-title">
      <Link className="ay-text-link min-h-10 text-sm" to="/revision/pagos">
        <ArrowLeftIcon className="size-4" />
        Volver a la bandeja
      </Link>
      <header className="ay-page-header mt-3">
        <p className="ay-eyebrow">Revisión de pagos</p>
        <h1 className="ay-heading mt-2" id="review-title">Revisar comprobante</h1>
        {receipt && <p className="mt-3 font-semibold wrap-anywhere text-slate-700">{receipt.ad_title}</p>}
      </header>
      {loadError && <p className="ay-alert-error mt-5" role="alert">{loadError}</p>}
      {!receipt && !loadError && <div className="mt-5"><LoadingState message="Cargando comprobante…" /></div>}
      {receipt && (
        <div className="mt-5 grid items-start gap-5 xl:grid-cols-2">
          <section aria-labelledby="image-title" className="ay-panel p-5">
            <div className="ay-section-heading">
              <span className="ay-icon-tile"><LockIcon className="size-5" /></span>
              <div>
                <h2 className="text-xl font-extrabold text-ink-950" id="image-title">Imagen del comprobante</h2>
                <p className="mt-1 text-sm text-slate-600">Enviada por el anunciante.</p>
              </div>
            </div>
            <a className="mt-4 block rounded-xl bg-brand-50 p-2" href={paymentReviewsApi.imageUrl(receipt.id)}>
              <img
                alt="Abrir imagen del comprobante en tamaño completo"
                className="mx-auto max-h-112 max-w-full object-contain"
                src={paymentReviewsApi.imageUrl(receipt.id)}
              />
            </a>
          </section>
          <section aria-labelledby="decision-title" className="ay-panel space-y-5 p-5">
            <div>
              <p className="ay-eyebrow">{RECEIPT_STATUS_LABELS[receipt.status]}</p>
              <h2 className="mt-2 text-xl font-extrabold text-ink-950" id="decision-title">Datos del pago</h2>
            </div>
            <dl className="grid gap-3 rounded-xl bg-brand-50 p-4 text-sm">
              <div>
                <dt className="text-slate-600">Importe esperado</dt>
                <dd className="font-bold">S/ {receipt.amount.toFixed(2)}</dd>
              </div>
              <div>
                <dt className="text-slate-600">Número de operación enviado</dt>
                <dd className="font-bold wrap-anywhere">{receipt.operation_reference}</dd>
              </div>
              <div>
                <dt className="text-slate-600">Anunciante</dt>
                <dd className="font-bold wrap-anywhere">{receipt.advertiser_email}</dd>
              </div>
            </dl>
            {receipt.status !== "PENDING" ? (
              <div className="space-y-2 text-sm" role="status">
                <p className="font-bold">{RECEIPT_STATUS_LABELS[receipt.status]}</p>
                {receipt.decided_at && <p>Revisado el {reviewedAt.format(new Date(receipt.decided_at))}.</p>}
                {receipt.rejection_reason && (
                  <p className="whitespace-pre-wrap wrap-anywhere"><strong>Motivo:</strong> {receipt.rejection_reason}</p>
                )}
                {receipt.verified_payment_date && <p>Fecha del abono: {receipt.verified_payment_date}.</p>}
                {receipt.status === "APPROVED" && (
                  <p>La aprobación publicó el anuncio e inició sus 15 días de vigencia.</p>
                )}
              </div>
            ) : receipt.advertiser_email === advertiser?.email ? (
              <p className="ay-alert-error">Otra cuenta revisora debe verificar tu pago.</p>
            ) : (
              <>
                <div aria-label="Decisión sobre el pago" className="flex flex-wrap gap-2" role="group">
                  <button aria-pressed={decision === "APPROVED"} className="ay-button-secondary aria-pressed:bg-brand-100" disabled={isSubmitting} onClick={() => { setDecision("APPROVED"); setDecisionError(null); }} type="button">
                    Aprobar
                  </button>
                  <button aria-pressed={decision === "REJECTED"} className="ay-button-secondary aria-pressed:bg-red-50" disabled={isSubmitting} onClick={() => { setDecision("REJECTED"); setDecisionError(null); }} type="button">
                    Rechazar
                  </button>
                </div>
                <form className="space-y-4" key={decision} onSubmit={submit}>
                  {decision === "APPROVED" ? (
                    <>
                      <p className="text-sm text-slate-600">
                        Busca el abono en los movimientos de la cuenta receptora. Registra la operación y la fecha que aparecen allí.
                      </p>
                      <div>
                        <label className="ay-label" htmlFor="verified-reference">Número de operación del abono</label>
                        <input className="ay-input" id="verified-reference" maxLength={64} name="verified_reference" required />
                      </div>
                      <div>
                        <label className="ay-label" htmlFor="verified-payment-date">Fecha del abono</label>
                        <input className="ay-input" id="verified-payment-date" name="verified_payment_date" required type="date" />
                      </div>
                      <label className="flex items-start gap-2 text-sm font-semibold text-slate-700">
                        <input className="mt-0.5 size-4 shrink-0 accent-brand-700" required type="checkbox" />
                        Confirmo que verifiqué el destinatario, el importe y la operación del abono recibido.
                      </label>
                    </>
                  ) : (
                    <div>
                      <label className="ay-label" htmlFor="rejection-reason">Motivo del rechazo</label>
                      <textarea className="ay-input min-h-24 resize-y" id="rejection-reason" maxLength={500} name="reason" required />
                      <p className="mt-1 text-sm text-slate-600">El anunciante verá este motivo y podrá corregir el envío.</p>
                    </div>
                  )}
                  {decisionError && (
                    <div className="ay-alert-error" role="alert">
                      <p>{decisionError}</p>
                      <button className="ay-text-link mt-2" onClick={() => setReloadKey((value) => value + 1)} type="button">
                        Actualizar comprobante
                      </button>
                    </div>
                  )}
                  <button
                    className={`ay-button-primary w-full ${decision === "REJECTED" ? "bg-red-700 hover:bg-red-800" : ""}`}
                    disabled={isSubmitting}
                    type="submit"
                  >
                    {isSubmitting ? "Guardando…" : decision === "APPROVED" ? "Aprobar y publicar" : "Rechazar comprobante"}
                  </button>
                </form>
              </>
            )}
          </section>
        </div>
      )}
    </section>
  );
}
