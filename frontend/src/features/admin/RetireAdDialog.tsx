import { useEffect, useRef } from "react";

import type { AdminAd } from "./types";

interface RetireAdDialogProps {
  ad: AdminAd;
  error: string | null;
  isSubmitting: boolean;
  reason: string;
  onCancel: () => void;
  onConfirm: () => void;
  onReasonChange: (value: string) => void;
}

export function RetireAdDialog({
  ad,
  error,
  isSubmitting,
  reason,
  onCancel,
  onConfirm,
  onReasonChange,
}: RetireAdDialogProps) {
  const dialogRef = useRef<HTMLDivElement>(null);
  const reasonRef = useRef<HTMLTextAreaElement>(null);
  const onCancelRef = useRef(onCancel);
  const isSubmittingRef = useRef(isSubmitting);

  onCancelRef.current = onCancel;
  isSubmittingRef.current = isSubmitting;

  useEffect(() => {
    const trigger = document.activeElement;
    reasonRef.current?.focus();
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape" && !isSubmittingRef.current) {
        event.preventDefault();
        onCancelRef.current();
        return;
      }
      if (event.key !== "Tab") {
        return;
      }
      const focusable = Array.from(
        dialogRef.current?.querySelectorAll<HTMLElement>(
          'button:not([disabled]), textarea:not([disabled]), [href], [tabindex]:not([tabindex="-1"])',
        ) ?? [],
      );
      if (!focusable.length) {
        return;
      }
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    };
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      if (trigger instanceof HTMLElement) {
        trigger.focus();
      }
    };
  }, []);

  return (
    <div
      className="fixed inset-0 z-50 grid place-items-center overflow-y-auto bg-slate-950/60 p-4"
      role="presentation"
    >
      <div
        aria-describedby="retire-ad-description"
        aria-labelledby="retire-ad-title"
        aria-modal="true"
        className="ay-panel w-full max-w-xl p-6 shadow-xl sm:p-8"
        ref={dialogRef}
        role="alertdialog"
      >
        <h2 className="text-2xl font-bold" id="retire-ad-title">
          Retirar anuncio
        </h2>
        <p className="mt-3 break-words text-slate-700" id="retire-ad-description">
          Retirarás <strong>{ad.title}</strong>. Dejará de aparecer públicamente y
          el propietario conocerá el motivo.
        </p>
        <label className="ay-label mt-5" htmlFor="removal-reason">
          Motivo del retiro
        </label>
        <textarea
          className="ay-input min-h-32"
          id="removal-reason"
          maxLength={1000}
          onChange={(event) => onReasonChange(event.target.value)}
          ref={reasonRef}
          required
          value={reason}
        />
        <p className="mt-1 text-xs text-slate-500">{reason.length}/1000</p>
        {error && (
          <p className="ay-alert-error mt-4" role="alert">
            {error}
          </p>
        )}
        <div className="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            className="ay-button-secondary"
            disabled={isSubmitting}
            onClick={onCancel}
            type="button"
          >
            Cancelar
          </button>
          <button
            className="inline-flex min-h-11 items-center justify-center rounded-xl bg-red-700 px-5 py-2.5 text-sm font-bold text-white hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-55"
            disabled={isSubmitting || !reason.trim()}
            onClick={onConfirm}
            type="button"
          >
            {isSubmitting ? "Retirando…" : "Confirmar retiro"}
          </button>
        </div>
      </div>
    </div>
  );
}
