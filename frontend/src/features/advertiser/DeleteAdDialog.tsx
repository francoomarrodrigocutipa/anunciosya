import { useEffect, useRef } from "react";

import type { PrivateAd } from "./types";

interface DeleteAdDialogProps {
  ad: PrivateAd;
  error: string | null;
  isSubmitting: boolean;
  onCancel: () => void;
  onConfirm: () => void;
}

export function DeleteAdDialog({
  ad,
  error,
  isSubmitting,
  onCancel,
  onConfirm,
}: DeleteAdDialogProps) {
  const dialogRef = useRef<HTMLDivElement>(null);
  const cancelRef = useRef<HTMLButtonElement>(null);
  const onCancelRef = useRef(onCancel);
  const isSubmittingRef = useRef(isSubmitting);

  onCancelRef.current = onCancel;
  isSubmittingRef.current = isSubmitting;

  useEffect(() => {
    const trigger = document.activeElement;
    cancelRef.current?.focus();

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
          'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])',
        ) ?? [],
      );
      if (focusable.length === 0) {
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
      if (trigger instanceof HTMLElement && trigger.isConnected) {
        trigger.focus();
      }
    };
  }, []);

  return (
    <div
      className="fixed inset-0 z-50 grid place-items-center overflow-y-auto bg-brand-950/65 p-4 backdrop-blur-sm"
      role="presentation"
    >
      <div
        aria-describedby="delete-ad-description"
        aria-labelledby="delete-ad-title"
        aria-modal="true"
        className="ay-panel w-full max-w-lg border-t-4 border-t-red-600 p-6 shadow-xl sm:p-8"
        ref={dialogRef}
        role="alertdialog"
      >
        <h2 className="text-2xl font-bold text-slate-950" id="delete-ad-title">
          Eliminar anuncio
        </h2>
        <div className="mt-4 space-y-3" id="delete-ad-description">
          <p className="break-words text-slate-700">
            ¿Deseas eliminar <strong>{ad.title}</strong>?
          </p>
          <p className="font-semibold text-red-700">
            Esta acción es permanente y no se puede deshacer.
          </p>
        </div>

        {error && (
          <p className="ay-alert-error mt-5" role="alert">
            {error}
          </p>
        )}

        <div className="mt-7 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            className="ay-button-secondary"
            disabled={isSubmitting}
            onClick={onCancel}
            ref={cancelRef}
            type="button"
          >
            Cancelar
          </button>
          <button
            className="inline-flex min-h-11 items-center justify-center rounded-xl bg-red-700 px-5 py-2.5 text-sm font-bold text-white hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-55"
            disabled={isSubmitting}
            onClick={onConfirm}
            type="button"
          >
            {isSubmitting ? "Eliminando…" : "Eliminar"}
          </button>
        </div>
      </div>
    </div>
  );
}
