import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { ChatIcon, MailIcon, PhoneIcon, PlusIcon } from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { profileApi } from "./profile-api";
import type { ContactList, SavedContact } from "./profile-types";
import type { AdContact } from "./types";

interface SavedContactsProps {
  onSelect?: (contact: AdContact | null) => void;
  onContactsChange?: (contacts: ContactList) => void;
}

function contactLabel(contact: SavedContact): string {
  return [contact.phone, contact.email].filter(Boolean).join(" · ");
}

export function SavedContacts({ onSelect, onContactsChange }: SavedContactsProps) {
  const navigate = useNavigate();
  const [catalog, setCatalog] = useState<ContactList | null>(null);
  const [selectedId, setSelectedId] = useState("");
  const [isAdding, setIsAdding] = useState(false);
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [removingId, setRemovingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);
  const isSelecting = Boolean(onSelect);
  const isBusy = isSaving || removingId !== null;
  const selected = catalog?.items.length === 1
    ? catalog.items[0]
    : catalog?.items.find((entry) => entry.id === selectedId);
  const showForm = Boolean(catalog && (isAdding || !catalog.items.length));

  useEffect(() => {
    let active = true;
    setError(null);
    void profileApi.contacts().then(
      (result) => {
        if (active) setCatalog(result);
      },
      (failure: unknown) => {
        if (!active) return;
        if (failure instanceof ApiError && failure.status === 401) {
          navigate("/iniciar-sesion", { replace: true });
        } else {
          setError("No fue posible cargar tus contactos.");
        }
      },
    );
    return () => {
      active = false;
    };
  }, [navigate, reloadKey]);

  useEffect(() => {
    onSelect?.(selected && !showForm ? {
      contact_name: catalog?.profile_name?.trim() || "Contacto del anuncio",
      contact_phone: selected.phone ?? "",
      contact_email: selected.email ?? "",
    } : null);
  }, [catalog?.profile_name, onSelect, selected, showForm]);

  function showError(failure: unknown, fallback: string) {
    if (failure instanceof ApiError && failure.status === 401) {
      navigate("/iniciar-sesion", { replace: true });
      return;
    }
    setError(
      failure instanceof ApiError
        ? failure.fields?.phone?.[0] ?? failure.fields?.email?.[0] ??
          failure.fields?.request?.[0] ?? failure.message
        : fallback,
    );
  }

  async function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (isBusy) return;
    const contact = { phone: phone.trim() || null, email: email.trim() || null };
    if (!contact.phone && !contact.email) {
      setError("Indica un teléfono o correo electrónico.");
      return;
    }
    setError(null);
    setNotice(null);
    setIsSaving(true);
    try {
      const result = await profileApi.addContact(contact);
      setCatalog(result);
      setSelectedId(result.contact_id);
      onContactsChange?.(result);
      setIsAdding(false);
      setPhone("");
      setEmail("");
      setNotice("Contacto guardado.");
    } catch (failure) {
      showError(failure, "No se pudo guardar el contacto.");
    } finally {
      setIsSaving(false);
    }
  }

  async function remove(id: string) {
    if (isBusy) return;
    setError(null);
    setNotice(null);
    setRemovingId(id);
    try {
      const result = await profileApi.removeContact(id);
      setCatalog(result);
      onContactsChange?.(result);
      setNotice("Contacto eliminado.");
    } catch (failure) {
      showError(failure, "No se pudo eliminar el contacto.");
    } finally {
      setRemovingId(null);
    }
  }

  return (
    <section className="ay-panel space-y-4 p-5 sm:p-7" aria-labelledby="saved-contacts-title">
      <div className="ay-section-heading">
        <span className="ay-icon-tile"><ChatIcon className="size-5" /></span>
        <div>
          <h2 className="text-xl font-extrabold tracking-tight text-ink-950" id="saved-contacts-title">
            Datos de contacto
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            {isSelecting
              ? "El contacto elegido se mostrará en este anuncio."
              : "Guarda un teléfono, un correo o ambos para usarlos en tus anuncios."}
          </p>
        </div>
      </div>
      {!catalog && !error && <LoadingState message="Cargando tus contactos…" />}
      {error && <p className="ay-alert-error" role="alert">{error}</p>}
      {!catalog && error && (
        <button className="ay-button-secondary" type="button" onClick={() => setReloadKey(reloadKey + 1)}>
          Reintentar
        </button>
      )}
      {notice && <p className="ay-alert-success" role="status">{notice}</p>}
      {catalog && catalog.items.length > 0 && (
        <>
          {isSelecting ? (
            <div>
              <label className="ay-label" htmlFor="saved-contact">Contacto del anuncio</label>
              <select
                id="saved-contact"
                className="ay-input"
                value={selected?.id ?? ""}
                onChange={(event) => setSelectedId(event.target.value)}
              >
                {catalog.items.length > 1 && <option value="">Elige un contacto</option>}
                {catalog.items.map((entry) => (
                  <option key={entry.id} value={entry.id}>{contactLabel(entry)}</option>
                ))}
              </select>
            </div>
          ) : (
            <ul className="space-y-2">
              {catalog.items.map((entry) => (
                <li className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-brand-950/12 bg-brand-50/50 p-3" key={entry.id}>
                  <div className="min-w-0 flex-1 space-y-1 text-sm font-semibold text-ink-950">
                    {entry.phone && (
                      <p className="flex items-center gap-2">
                        <PhoneIcon className="size-4 shrink-0 text-brand-700" />
                        <span className="[overflow-wrap:anywhere]">{entry.phone}</span>
                      </p>
                    )}
                    {entry.email && (
                      <p className="flex items-center gap-2">
                        <MailIcon className="size-4 shrink-0 text-brand-700" />
                        <span className="[overflow-wrap:anywhere]">{entry.email}</span>
                      </p>
                    )}
                  </div>
                  <button
                    className="min-h-9 rounded-lg px-2.5 text-xs font-bold text-red-800 hover:bg-red-50 disabled:opacity-55"
                    type="button"
                    aria-label={`Eliminar ${contactLabel(entry)}`}
                    disabled={isBusy}
                    onClick={() => void remove(entry.id)}
                  >
                    {removingId === entry.id ? "Eliminando…" : "Eliminar"}
                  </button>
                </li>
              ))}
            </ul>
          )}
          {!showForm && (
            <button className="ay-button-secondary" type="button" onClick={() => setIsAdding(true)}>
              <PlusIcon className="size-4" />
              Agregar contacto
            </button>
          )}
        </>
      )}
      {showForm && (
        <form className="space-y-4 rounded-xl border border-brand-950/12 bg-brand-50/50 p-3 sm:p-4" onSubmit={add}>
          <p className="text-sm text-slate-600" id="contact-channels-hint">
            Ingresa un teléfono, un correo de contacto o ambos.
          </p>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="ay-label" htmlFor="new-contact-phone">Teléfono</label>
              <input
                id="new-contact-phone"
                aria-describedby="contact-channels-hint"
                className="ay-input"
                type="tel"
                autoComplete="tel"
                maxLength={32}
                value={phone}
                onChange={(event) => {
                  setPhone(event.target.value);
                  setError(null);
                }}
              />
            </div>
            <div>
              <label className="ay-label" htmlFor="new-contact-email">Correo de contacto</label>
              <input
                id="new-contact-email"
                aria-describedby="contact-channels-hint"
                className="ay-input"
                type="email"
                autoComplete="off"
                maxLength={320}
                value={email}
                onChange={(event) => {
                  setEmail(event.target.value);
                  setError(null);
                }}
              />
            </div>
          </div>
          <div className="flex flex-wrap gap-2">
            <button className="ay-button-secondary" type="submit" disabled={isBusy}>
              {isSaving ? "Guardando contacto…" : "Guardar contacto"}
            </button>
            {Boolean(catalog?.items.length) && (
              <button className="ay-text-link px-3 text-sm" type="button" disabled={isBusy} onClick={() => {
                setIsAdding(false);
                setError(null);
                setPhone("");
                setEmail("");
              }}>
                Cancelar contacto
              </button>
            )}
          </div>
        </form>
      )}
    </section>
  );
}
