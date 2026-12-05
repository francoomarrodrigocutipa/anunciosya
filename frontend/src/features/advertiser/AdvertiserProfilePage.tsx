import { useCallback, useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { CheckCircleIcon, UserIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError, type ApiFieldErrors } from "../../lib/api/types";
import { GoogleAccess } from "../auth/GoogleAccess";
import { FieldErrorSummary } from "./FieldErrorSummary";
import { profileApi } from "./profile-api";
import type { AdvertiserProfile, ContactList } from "./profile-types";
import { SavedContacts } from "./SavedContacts";

export function AdvertiserProfilePage() {
  const navigate = useNavigate();
  const [profile, setProfile] = useState<AdvertiserProfile | null>(null);
  const [name, setName] = useState("");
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
      setName(current.profile_name ?? "");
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

  const changeName = (value: string) => {
    setName(value);
    setFieldErrors({});
    setGeneralError(null);
    setSuccess(null);
  };

  const updateProfileVersion = (contacts: ContactList) => {
    setProfile((current) =>
      current && current.profile_name === contacts.profile_name
        ? { ...current, updated_at: contacts.updated_at }
        : current,
    );
  };

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!profile || isSubmitting) {
      return;
    }

    const profileName = name.trim();
    if (!profileName) {
      setFieldErrors({ profile_name: ["Indica tu nombre personal o comercial."] });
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
      const updated = await profileApi.updateName({
        profile_name: profileName,
        expected_updated_at: profile.updated_at,
      });
      setProfile(updated);
      setName(updated.profile_name ?? "");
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
      className="mx-auto min-w-0 max-w-5xl"
    >
      <header className="ay-page-header">
        <p className="ay-eyebrow">Configuración de la cuenta</p>
        <h1 className="ay-heading mt-2" id="profile-title">
          Mi perfil
        </h1>
        <p className="mt-3 max-w-2xl text-slate-600">
          Guarda tu nombre y los medios de contacto que quieras reutilizar en tus anuncios.
        </p>
      </header>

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

      <div className="mt-5 grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,1.12fr)]">
        <form className="ay-panel space-y-4 p-5 sm:p-7" noValidate onSubmit={submit}>
          <FieldErrorSummary fields={fieldErrors} />
          <fieldset className="min-w-0 space-y-5">
            <legend className="sr-only">Datos generales del perfil</legend>
            <div className="ay-section-heading">
              <span className="ay-icon-tile"><UserIcon className="size-5" /></span>
              <div>
                <h2 className="text-xl font-extrabold tracking-tight text-ink-950">Nombre del perfil</h2>
                <p className="mt-1 text-sm text-slate-600">
                  Es el nombre que se usa al guardar un anuncio con uno de tus contactos.
                </p>
              </div>
            </div>
            <div>
              <label className="ay-label" htmlFor="profile_name">
                Nombre personal o comercial
              </label>
              <input
                aria-describedby={fieldErrors.profile_name ? "profile_name-error" : undefined}
                aria-invalid={Boolean(fieldErrors.profile_name)}
                className={`ay-input ${fieldErrors.profile_name ? "ay-input-error" : ""}`}
                id="profile_name"
                maxLength={120}
                onChange={(event) => changeName(event.target.value)}
                required
                value={name}
              />
              {fieldErrors.profile_name && (
                <p className="mt-1.5 text-sm font-semibold text-red-700" id="profile_name-error">
                  {fieldErrors.profile_name[0]}
                </p>
              )}
            </div>
          </fieldset>
          <div className="flex flex-wrap gap-2 sm:justify-end">
            <button
              className="ay-button-secondary flex-1 sm:flex-none"
              disabled={isSubmitting}
              onClick={() => navigate("/anunciante/panel")}
              type="button"
            >
              Cancelar
            </button>
            <button className="ay-button-primary flex-1 sm:flex-none" disabled={isSubmitting} type="submit">
              {isSubmitting ? "Guardando…" : "Guardar cambios"}
            </button>
          </div>
        </form>
        <SavedContacts onContactsChange={updateProfileVersion} />
      </div>
      <GoogleAccess action="link" linked={profile.google_linked} />
    </section>
  );
}
