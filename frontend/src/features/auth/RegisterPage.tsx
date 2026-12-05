import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { AuthPageShell } from "../../components/auth/AuthPageShell";
import { AuthField } from "../../components/forms/AuthField";
import { ArrowRightIcon } from "../../components/ui/Icons";
import { getAuthErrorMessage, getFieldError } from "./auth-error";
import { GoogleAccess } from "./GoogleAccess";
import { useSession } from "./SessionContext";

export function RegisterPage() {
  const { register } = useSession();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<unknown>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const passwordLength = Array.from(password).length;
  const requirements = [
    {
      description: "Entre 8 y 128 caracteres",
      met: passwordLength >= 8 && passwordLength <= 128,
    },
    { description: "Al menos una letra", met: /\p{L}/u.test(password) },
    { description: "Al menos un dígito", met: /\p{Nd}/u.test(password) },
  ];

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      await register({ email, password });
      navigate("/iniciar-sesion", {
        replace: true,
        state: { registered: true },
      });
    } catch (submissionError) {
      setError(submissionError);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AuthPageShell
      description="Crea tu acceso para publicar anuncios y mantenerlos organizados en tu panel."
      eyebrow="Empieza en pocos pasos"
      title="Crear cuenta de anunciante"
      titleId="register-title"
    >
      <GoogleAccess action="register" />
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
          error={getFieldError(error, "email")}
          id="email"
          label="Correo electrónico"
          onChange={setEmail}
          type="email"
          value={email}
        />
        <AuthField
          autoComplete="new-password"
          canShowPassword
          description={
            <ul aria-label="Requisitos de contraseña" aria-live="polite" className="space-y-1">
              {requirements.map(({ description, met }) => (
                <li className={met ? "text-emerald-700" : undefined} key={description}>
                  <span className="font-semibold">{met ? "Cumplido" : "Pendiente"}:</span>{" "}
                  {description}
                </li>
              ))}
            </ul>
          }
          error={getFieldError(error, "password")}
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
            "Creando cuenta…"
          ) : (
            <>
              Crear cuenta
              <ArrowRightIcon className="size-4" />
            </>
          )}
        </button>
      </form>
      <p className="mt-7 border-t border-slate-200 pt-6 text-center text-sm text-slate-600">
        ¿Ya tienes cuenta?{" "}
        <Link className="ay-text-link" to="/iniciar-sesion">
          Inicia sesión
        </Link>
      </p>
    </AuthPageShell>
  );
}
