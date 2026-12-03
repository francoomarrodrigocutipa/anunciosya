import { useCallback, useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { CheckCircleIcon, UserIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError, type ApiFieldErrors } from "../../lib/api/types";
import { FieldErrorSummary } from "./FieldErrorSummary";
import { profileApi } from "./profile-api";
import type { AdvertiserProfile } from "./profile-types";

interface ProfileValues {
  profile_name: string;
  profile_phone: string;
  profile_contact_email: string;
}

const EMPTY_VALUES: ProfileValues = {
  profile_name: "",
  profile_phone: "",
  profile_contact_email: "",
};

const PHONE_ALLOWED = /^\+?[\d\s()-]+$/;
const EMAIL_FORMAT = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function valuesFromProfile(profile: AdvertiserProfile): ProfileValues {
  return {
    profile_name: profile.profile_name ?? "",
    profile_phone: profile.profile_phone ?? "",
    profile_contact_email: profile.profile_contact_email ?? "",
  };
}

function validateProfile(values: ProfileValues): ApiFieldErrors {
  const errors: ApiFieldErrors = {};
  const name = values.profile_name.trim();
  const phone = values.profile_phone.trim();
  const email = values.profile_contact_email.trim();

  if (!name) {
    errors.profile_name = ["Indica tu nombre personal o comercial."];
  } else if (name.length > 120) {
    errors.profile_name = ["El nombre no puede superar 120 caracteres."];
  }

  if (phone) {
    const digits = phone.replace(/\D/g, "");
    if (!PHONE_ALLOWED.test(phone)) {
      errors.profile_phone = [
        "El teléfono solo admite dígitos, espacios, paréntesis, guiones y un prefijo internacional.",
      ];
    } else if (digits.length < 7 || digits.length > 20) {
      errors.profile_phone = ["El teléfono debe contener entre 7 y 20 dígitos."];
    }
  }

  if (email && !EMAIL_FORMAT.test(email)) {
    errors.profile_contact_email = ["Indica un correo electrónico válido."];
  } else if (!phone && !email) {
    errors.profile_contact_email = ["Indica un teléfono o correo electrónico."];
  }

  return errors;
}

function inputClass(error?: string[]) {
  return `ay-input ${error ? "ay-input-error" : ""}`;
}

function FieldError({
  field,
  errors,
}: {
  field: keyof ProfileValues;
  errors: ApiFieldErrors;
}) {
  const error = errors[field]?.[0];
  return error ? (
    <p className="mt-1.5 text-sm font-semibold text-red-700" id={`${field}-error`}>
      {error}
    </p>
  ) : null;
}

export function AdvertiserProfilePage() {
  const navigate = useNavigate();
  const [profile, setProfile] = useState<AdvertiserProfile | null>(null);
  const [values, setValues] = useState<ProfileValues>(EMPTY_VALUES);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [generalError, setGeneralError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<ApiFieldErrors>({});
  const [success, setSuccess] = useState<string | null>(null);
  const [hasConflict, setHasConflict] = useState(false);

  const loadProfile = useCallback(async () => {
    setIsLoading(true);
    setLoadError(null);
    setGeneralError(null);
    setHasConflict(false);
    try {
      const current = await profileApi.get();
      setProfile(current);
      setValues(valuesFromProfile(current));
      setFieldErrors({});
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        navigate("/iniciar-sesion", { replace: true });
        return;
      }
      setLoadError("No fue posible cargar tu perfil. Inténtalo nuevamente.");
    } finally {
      setIsLoading(false);
    }
  }, [navigate]);

  useEffect(() => {
    void loadProfile();
  }, [loadProfile]);

  const changeValue = (field: keyof ProfileValues, value: string) => {
    setValues((current) => ({ ...current, [field]: value }));
    setFieldErrors((current) => {
      if (!current[field]) {
        return current;
      }
      const next = { ...current };
      delete next[field];
      return next;
    });
    setGeneralError(null);
    setSuccess(null);
  };

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!profile || isSubmitting) {
      return;
    }

    const validationErrors = validateProfile(values);
    if (Object.keys(validationErrors).length > 0) {
      setFieldErrors(validationErrors);
      setGeneralError("Revisa los datos antes de guardar.");
      setSuccess(null);
      return;
    }

    setIsSubmitting(true);
    setFieldErrors({});
    setGeneralError(null);
    setSuccess(null);
    setHasConflict(false);
    try {
      const updated = await profileApi.update({
        profile_name: values.profile_name.trim(),
        profile_phone: values.profile_phone.trim() || null,
        profile_contact_email:
          values.profile_contact_email.trim().toLowerCase() || null,
        expected_updated_at: profile.updated_at,
      });
      setProfile(updated);
      setValues(valuesFromProfile(updated));
      setSuccess("Tu perfil se actualizó correctamente.");
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        navigate("/iniciar-sesion", { replace: true });
      } else if (error instanceof ApiError && error.status === 422) {
        setFieldErrors(error.fields ?? {});
        setGeneralError(error.message);
      } else if (
        error instanceof ApiError &&
        error.code === "profile_conflict"
      ) {
        setGeneralError(error.message);
        setHasConflict(true);
      } else {
        setGeneralError(
          error instanceof ApiError
            ? error.message
            : "No fue posible guardar tu perfil. Inténtalo nuevamente.",
        );
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading) {
    return <LoadingState message="Cargando tu perfil…" />;
  }

  if (loadError || !profile) {
    return (
      <section aria-labelledby="profile-title" className="mx-auto max-w-3xl">
        <h1 className="ay-heading" id="profile-title">
          Mi perfil
        </h1>
        <p className="ay-alert-error mt-6" role="alert">
          {loadError ?? "Tu perfil no está disponible."}
        </p>
        <button
          className="ay-button-secondary mt-5"
          onClick={() => void loadProfile()}
          type="button"
        >
          Reintentar
        </button>
      </section>
    );
  }

  return (
    <section
      aria-labelledby="profile-title"
      className="mx-auto min-w-0 max-w-3xl"
    >
      <p className="ay-eyebrow">Área privada</p>
      <h1 className="ay-heading mt-2" id="profile-title">
        Mi perfil
      </h1>
      <p className="mt-3 max-w-2xl text-slate-600">
        Mantén vigentes tus datos generales. Los contactos de cada anuncio se
        administran por separado.
      </p>

      {success && (
        <div
          className="ay-alert-success mt-6 flex items-center gap-3"
          role="status"
        >
          <CheckCircleIcon className="size-5 shrink-0 text-emerald-700" />
          <span>{success}</span>
        </div>
      )}
      {generalError && (
        <div className="mt-6 space-y-3">
          <p className="ay-alert-error" role="alert">
            {generalError}
          </p>
          {hasConflict && (
            <button
              className="ay-button-secondary"
              onClick={() => void loadProfile()}
              type="button"
            >
              Recargar perfil
            </button>
          )}
        </div>
      )}

      <form className="mt-8 space-y-6" noValidate onSubmit={submit}>
        <FieldErrorSummary fields={fieldErrors} />

        <div className="ay-panel p-5 sm:p-7">
          <div className="flex items-start gap-4 border-b border-slate-200 pb-5">
            <span className="grid size-11 shrink-0 place-items-center rounded-xl bg-brand-50 text-brand-700">
              <UserIcon className="size-5" />
            </span>
            <div>
              <h2 className="text-lg font-bold text-slate-950">
                Identidad de la cuenta
              </h2>
              <p className="mt-1 text-sm text-slate-600">
                El correo para iniciar sesión no se puede cambiar desde este
                formulario.
              </p>
            </div>
          </div>
          <dl className="mt-5">
            <dt className="ay-label">Correo de inicio de sesión</dt>
            <dd className="mt-2 break-all rounded-xl bg-slate-100 px-4 py-3 text-slate-800">
              {profile.login_email}
            </dd>
          </dl>
        </div>

        <fieldset className="ay-panel space-y-5 p-5 sm:p-7">
          <legend className="sr-only">Datos generales del perfil</legend>
          <div>
            <h2 className="text-lg font-bold text-slate-950">
              Datos generales
            </h2>
            <p className="mt-1 text-sm text-slate-600">
              Indica tu nombre y al menos un teléfono o correo de contacto.
            </p>
          </div>

          <div>
            <label className="ay-label" htmlFor="profile_name">
              Nombre personal o comercial
            </label>
            <input
              aria-describedby={
                fieldErrors.profile_name ? "profile_name-error" : undefined
              }
              aria-invalid={Boolean(fieldErrors.profile_name)}
              className={inputClass(fieldErrors.profile_name)}
              id="profile_name"
              maxLength={120}
              onChange={(event) =>
                changeValue("profile_name", event.target.value)
              }
              required
              value={values.profile_name}
            />
            <FieldError errors={fieldErrors} field="profile_name" />
          </div>

          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label className="ay-label" htmlFor="profile_phone">
                Teléfono general
              </label>
              <input
                aria-describedby={
                  fieldErrors.profile_phone ? "profile_phone-error" : undefined
                }
                aria-invalid={Boolean(fieldErrors.profile_phone)}
                className={inputClass(fieldErrors.profile_phone)}
                id="profile_phone"
                inputMode="tel"
                onChange={(event) =>
                  changeValue("profile_phone", event.target.value)
                }
                type="tel"
                value={values.profile_phone}
              />
              <FieldError errors={fieldErrors} field="profile_phone" />
            </div>
            <div>
              <label className="ay-label" htmlFor="profile_contact_email">
                Correo general de contacto
              </label>
              <input
                aria-describedby={
                  fieldErrors.profile_contact_email
                    ? "profile_contact_email-error"
                    : undefined
                }
                aria-invalid={Boolean(fieldErrors.profile_contact_email)}
                className={inputClass(fieldErrors.profile_contact_email)}
                id="profile_contact_email"
                maxLength={320}
                onChange={(event) =>
                  changeValue("profile_contact_email", event.target.value)
                }
                type="email"
                value={values.profile_contact_email}
              />
              <FieldError errors={fieldErrors} field="profile_contact_email" />
            </div>
          </div>
        </fieldset>

        <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            className="ay-button-secondary"
            disabled={isSubmitting}
            onClick={() => navigate("/anunciante/panel")}
            type="button"
          >
            Cancelar
          </button>
          <button
            className="ay-button-primary"
            disabled={isSubmitting}
            type="submit"
          >
            {isSubmitting ? "Guardando…" : "Guardar cambios"}
          </button>
        </div>
      </form>
    </section>
  );
}
