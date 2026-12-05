interface ContactFieldsProps {
  contactName: string;
  contactPhone: string;
  contactEmail: string;
  errors: Record<string, string | undefined>;
  onContactNameChange: (value: string) => void;
  onContactPhoneChange: (value: string) => void;
  onContactEmailChange: (value: string) => void;
}

function inputClass(error?: string) {
  return `ay-input ${error ? "ay-input-error" : ""}`;
}

function FieldError({ id, error }: { id: string; error?: string }) {
  return error ? (
    <p className="mt-1.5 text-sm font-semibold text-red-700" id={`${id}-error`}>
      {error}
    </p>
  ) : null;
}

export function ContactFields({
  contactName,
  contactPhone,
  contactEmail,
  errors,
  onContactNameChange,
  onContactPhoneChange,
  onContactEmailChange,
}: ContactFieldsProps) {
  return (
    <fieldset className="ay-panel space-y-5 p-5 sm:p-7">
      <legend className="sr-only">Contacto</legend>
      <div className="ay-section-heading">
        <span className="ay-icon-tile"><ChatIcon className="size-5" /></span>
        <div>
          <h2 className="text-xl font-extrabold tracking-tight text-ink-950">Contacto</h2>
          <p className="mt-1 text-sm text-slate-600">Indica al menos un teléfono o correo electrónico.</p>
        </div>
      </div>
      <div>
        <label className="ay-label" htmlFor="contact_name">
          Nombre de contacto
        </label>
        <input
          aria-describedby={
            errors.contact_name ? "contact_name-error" : undefined
          }
          aria-invalid={Boolean(errors.contact_name)}
          className={inputClass(errors.contact_name)}
          id="contact_name"
          maxLength={120}
          onChange={(event) => onContactNameChange(event.target.value)}
          required
          value={contactName}
        />
        <FieldError error={errors.contact_name} id="contact_name" />
      </div>
      <div className="grid gap-5 sm:grid-cols-2">
        <div>
          <label className="ay-label" htmlFor="contact_phone">
            Teléfono
          </label>
          <input
            aria-describedby={
              errors.contact_phone ? "contact_phone-error" : undefined
            }
            aria-invalid={Boolean(errors.contact_phone)}
            className={inputClass(errors.contact_phone)}
            id="contact_phone"
            inputMode="tel"
            onChange={(event) => onContactPhoneChange(event.target.value)}
            type="tel"
            value={contactPhone}
          />
          <FieldError error={errors.contact_phone} id="contact_phone" />
        </div>
        <div>
          <label className="ay-label" htmlFor="contact_email">
            Correo de contacto
          </label>
          <input
            aria-describedby={
              errors.contact_email ? "contact_email-error" : undefined
            }
            aria-invalid={Boolean(errors.contact_email)}
            className={inputClass(errors.contact_email)}
            id="contact_email"
            maxLength={320}
            onChange={(event) => onContactEmailChange(event.target.value)}
            type="email"
            value={contactEmail}
          />
          <FieldError error={errors.contact_email} id="contact_email" />
        </div>
      </div>
    </fieldset>
  );
}
import { ChatIcon } from "../../components/ui/Icons";
