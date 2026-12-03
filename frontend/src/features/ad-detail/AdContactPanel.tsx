import { MailIcon, PhoneIcon, UserIcon } from "../../components/ui/Icons";
import type { PublicAdDetail } from "./types";

type Contact = Pick<
  PublicAdDetail,
  "contact_name" | "contact_phone" | "contact_email"
>;

export function AdContactPanel({ contact }: { contact: Contact }) {
  return (
    <aside
      aria-labelledby="contact-title"
      className="ay-panel min-w-0 overflow-hidden lg:sticky lg:top-28"
    >
      <div className="border-b border-brand-100 bg-brand-50 p-5">
        <p className="text-xs font-bold tracking-[0.14em] text-brand-700 uppercase">
          Información pública
        </p>
        <h2 className="mt-1 text-xl font-bold text-slate-950" id="contact-title">
          Contacto
        </h2>
      </div>
      <div className="p-5">
        <div className="flex items-center gap-3">
          <span className="grid size-10 shrink-0 place-items-center rounded-full bg-slate-100 text-slate-600">
            <UserIcon className="size-5" />
          </span>
          <p className="min-w-0 break-words font-bold text-slate-900">
            {contact.contact_name}
          </p>
        </div>
        <div className="mt-5 flex min-w-0 flex-col gap-3">
          {contact.contact_phone && (
            <a
              className="ay-button-primary max-w-full !justify-start break-all"
              href={`tel:${contact.contact_phone}`}
            >
              <PhoneIcon className="size-4 shrink-0" />
              Llamar al {contact.contact_phone}
            </a>
          )}
          {contact.contact_email && (
            <a
              className="ay-button-secondary max-w-full !justify-start break-all"
              href={`mailto:${contact.contact_email}`}
            >
              <MailIcon className="size-4 shrink-0" />
              Enviar correo a {contact.contact_email}
            </a>
          )}
        </div>
        <p className="mt-5 text-xs leading-5 text-slate-500">
          Comunícate directamente usando los datos publicados en el anuncio.
        </p>
      </div>
    </aside>
  );
}
