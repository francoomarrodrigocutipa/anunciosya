import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { AuthPageShell } from "../../components/auth/AuthPageShell";
import { AuthField } from "../../components/forms/AuthField";
import { ArrowRightIcon, CheckCircleIcon } from "../../components/ui/Icons";
import { getAuthErrorMessage } from "./auth-error";
import { GoogleAccess } from "./GoogleAccess";
import { useSession } from "./SessionContext";

interface LoginLocationState {
  from?: string;
  registered?: boolean;
}

export function LoginPage() {
  const { login } = useSession();
  const location = useLocation();
  const navigate = useNavigate();
  const state = (location.state ?? {}) as LoginLocationState;
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<unknown>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      const account = await login({ email, password });
      const home = account.can_review_payments ? "/revision/pagos" : "/anunciante/panel";
      navigate(state.from ?? home, { replace: true });
    } catch (submissionError) {
      setError(submissionError);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AuthPageShell
      description="Accede a tu panel para publicar y revisar tus anuncios."
      eyebrow="Bienvenido de nuevo"
      title="Iniciar sesión"
      titleId="login-title"
    >
      <GoogleAccess action="login" />
      {state.registered && (
        <div className="ay-alert-success mt-6 flex gap-3" role="status">
          <CheckCircleIcon className="mt-0.5 size-5 shrink-0 text-emerald-700" />
          <span>Tu cuenta fue creada. Ahora puedes iniciar sesión.</span>
        </div>
      )}
      {error !== null && (
        <div
          className="ay-alert-error mt-6"
          role="alert"
        >
          {getAuthErrorMessage(error)}
        </div>
      )}
      <form className="mt-7 space-y-5" onSubmit={handleSubmit}>
        <AuthField
          autoComplete="email"
          id="email"
          label="Correo electrónico"
          onChange={setEmail}
          type="email"
          value={email}
        />
        <AuthField
          autoComplete="current-password"
          id="password"
          label="Contraseña"
          onChange={setPassword}
          type="password"
          value={password}
        />
        <button
          className="ay-button-primary w-full"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? (
            "Ingresando…"
          ) : (
            <>
              Iniciar sesión
              <ArrowRightIcon className="size-4" />
            </>
          )}
        </button>
      </form>
      <p className="mt-7 border-t border-slate-200 pt-6 text-center text-sm text-slate-600">
        ¿Necesitas una cuenta?{" "}
        <Link className="ay-text-link" to="/registro">
          Regístrate
        </Link>
      </p>
    </AuthPageShell>
  );
}
