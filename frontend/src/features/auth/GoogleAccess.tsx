import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { ApiError } from "../../lib/api/types";
import { authApi } from "./api";
import type { GoogleAction } from "./types";

const RESULT_MESSAGES = new Map([
  ["cancelled", "Cancelaste el acceso con Google. Puedes intentarlo de nuevo."],
  ["invalid", "La solicitud de Google venció o dejó de ser válida. Vuelve a intentarlo."],
  ["failed", "No pudimos verificar tu cuenta de Google. Vuelve a intentarlo."],
  [
    "existing_account",
    "Ese correo ya tiene una cuenta en AnunciosYa. Entra con tu contraseña y vincula Google desde Mi perfil.",
  ],
  ["link_conflict", "No se pudo vincular esa cuenta de Google. Usa el mismo correo de inicio de sesión."],
  ["session_changed", "Tu sesión cambió durante la vinculación. Vuelve a iniciarla e inténtalo otra vez."],
]);

const ACTION_LABELS: Record<GoogleAction, string> = {
  login: "Iniciar sesión con Google",
  register: "Registrarse con Google",
  link: "Vincular Google",
};

function GoogleIcon() {
  return (
    <svg aria-hidden="true" className="size-5" viewBox="0 0 48 48">
      <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5Z" />
      <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.22 5.48-4.74 7.18l7.73 6C44.44 38.03 46.98 31.86 46.98 24.55Z" />
      <path fill="#FBBC05" d="M10.53 28.59C10.05 27.14 9.78 25.6 9.78 24s.27-3.14.76-4.59l-7.98-6.19a24 24 0 0 0 0 21.56l7.97-6.19Z" />
      <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.9-5.79l-7.73-6C30.02 37.66 27.25 38.5 24 38.5c-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.5 42.62 14.62 48 24 48Z" />
    </svg>
  );
}

export function GoogleAccess({
  action,
  linked = false,
}: {
  action: GoogleAction;
  linked?: boolean;
}) {
  const [searchParams] = useSearchParams();
  const result = searchParams.get("google");
  const [enabled, setEnabled] = useState(false);
  const [isOpening, setIsOpening] = useState(false);
  const [error, setError] = useState<string>();

  useEffect(() => {
    if (linked) return;
    const controller = new AbortController();
    function resetOnReturn(event: PageTransitionEvent) {
      if (event.persisted) setIsOpening(false);
    }
    window.addEventListener("pageshow", resetOnReturn);
    void authApi.googleStatus(controller.signal).then(
      (status) => {
        if (!controller.signal.aborted) setEnabled(status.enabled);
      },
      () => {
        if (!controller.signal.aborted) setEnabled(false);
      },
    );
    return () => {
      controller.abort();
      window.removeEventListener("pageshow", resetOnReturn);
    };
  }, [linked]);

  async function openGoogle() {
    setError(undefined);
    setIsOpening(true);
    try {
      const { authorization_url } = await authApi.startGoogle(action);
      window.location.assign(authorization_url);
    } catch (failure) {
      setError(
        failure instanceof ApiError
          ? failure.message
          : "No se pudo abrir Google. Inténtalo nuevamente.",
      );
      setIsOpening(false);
    }
  }

  const message = error ?? RESULT_MESSAGES.get(result ?? "");
  if (!enabled && !linked && !message) return null;

  return (
    <div className="mt-6 space-y-3">
      {message && <p className="ay-alert-error" role="alert">{message}</p>}
      {linked && (
        <p className="text-sm font-semibold text-slate-700" role="status">
          {result === "linked" ? "Google se vinculó correctamente." : "Google vinculado a tu cuenta."}
        </p>
      )}
      {enabled && !linked && (
        <button
          className={`ay-button-secondary ${action === "link" ? "" : "w-full"}`}
          disabled={isOpening}
          onClick={() => void openGoogle()}
          type="button"
        >
          <GoogleIcon />
          {isOpening ? "Abriendo Google…" : ACTION_LABELS[action]}
        </button>
      )}
    </div>
  );
}
