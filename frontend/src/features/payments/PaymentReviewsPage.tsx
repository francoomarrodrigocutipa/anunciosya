import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { ArrowRightIcon, ClipboardIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { Pagination } from "../search/Pagination";
import { paymentReviewsApi } from "./api";
import type { PaymentReviewPage, ReceiptStatus } from "./types";

const FILTERS: { status: ReceiptStatus; label: string }[] = [
  { status: "PENDING", label: "Pendientes" },
  { status: "APPROVED", label: "Aprobados" },
  { status: "REJECTED", label: "Rechazados" },
];

const sentAt = new Intl.DateTimeFormat("es-PE", {
  dateStyle: "medium",
  timeStyle: "short",
  timeZone: "America/Lima",
});

export function PaymentReviewsPage() {
  const [status, setStatus] = useState<ReceiptStatus>("PENDING");
  const [page, setPage] = useState(1);
  const [reloadKey, setReloadKey] = useState(0);
  const [result, setResult] = useState<PaymentReviewPage | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setResult(null);
    setError(null);
    void paymentReviewsApi.list(status, page).then(
      (list) => {
        if (!active) return;
        if (page > Math.max(1, list.total_pages)) {
          setPage(Math.max(1, list.total_pages));
        } else {
          setResult(list);
        }
      },
      (failure: unknown) => {
        if (active) {
          setError(failure instanceof ApiError ? failure.message : "No se pudieron cargar los pagos.");
        }
      },
    );
    return () => { active = false; };
  }, [status, page, reloadKey]);

  return (
    <section aria-labelledby="payment-reviews-title">
      <header className="ay-page-header flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="ay-eyebrow">Administración de pagos</p>
          <h1 className="ay-heading mt-2" id="payment-reviews-title">Revisión de pagos</h1>
          <p className="mt-3 text-slate-600">
            Coteja los comprobantes con los abonos de la cuenta receptora antes de publicar.
          </p>
        </div>
        <button className="ay-button-secondary" onClick={() => setReloadKey((value) => value + 1)} type="button">
          Actualizar bandeja
        </button>
      </header>
      <div aria-label="Estado de los pagos" className="my-5 flex flex-wrap gap-2" role="group">
        {FILTERS.map((filter) => (
          <button
            aria-pressed={filter.status === status}
            className={filter.status === status ? "ay-button-primary" : "ay-button-secondary"}
            key={filter.status}
            onClick={() => {
              setStatus(filter.status);
              setPage(1);
            }}
            type="button"
          >
            {filter.label}
          </button>
        ))}
      </div>
      {error && <p className="ay-alert-error" role="alert">{error}</p>}
      {!result && !error && <LoadingState message="Cargando comprobantes…" />}
      {result && result.items.length === 0 && (
        <div className="ay-panel px-5 py-12 text-center">
          <span className="ay-icon-tile mx-auto"><ClipboardIcon className="size-5" /></span>
          <h2 className="mt-4 text-xl font-bold text-ink-950">
            {status === "PENDING" ? "No hay comprobantes pendientes." : "Todavía no hay pagos en este estado."}
          </h2>
        </div>
      )}
      {result && result.items.length > 0 && (
        <>
          <p className="mb-3 text-sm font-semibold text-slate-600" role="status">
            {result.total_items} {result.total_items === 1 ? "comprobante" : "comprobantes"}
          </p>
          <ul className="grid gap-3">
            {result.items.map((receipt) => (
              <li className="ay-panel flex flex-wrap items-center justify-between gap-4 p-4 sm:p-5" key={receipt.id}>
                <div className="min-w-0">
                  <h2 className="text-lg font-extrabold wrap-anywhere text-ink-950">{receipt.ad_title}</h2>
                  <p className="mt-1 text-sm wrap-anywhere text-slate-600">{receipt.advertiser_email}</p>
                  <p className="mt-2 text-sm wrap-anywhere text-slate-700">
                    <strong>Operación:</strong> {receipt.operation_reference}
                    {" · "}S/ {receipt.amount.toFixed(2)}
                  </p>
                  <p className="mt-1 text-xs text-slate-600">Enviado el {sentAt.format(new Date(receipt.created_at))}</p>
                </div>
                <Link className="ay-button-secondary" to={`/revision/pagos/${receipt.id}`}>
                  {status === "PENDING" ? "Revisar comprobante" : "Ver revisión"}
                  <ArrowRightIcon className="size-4" />
                </Link>
              </li>
            ))}
          </ul>
          <Pagination
            label="Paginación de comprobantes"
            onPageChange={setPage}
            page={result.page}
            totalPages={result.total_pages}
          />
        </>
      )}
    </section>
  );
}
