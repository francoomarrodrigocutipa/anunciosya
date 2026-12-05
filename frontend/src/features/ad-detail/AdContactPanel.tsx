import { ChatIcon, MailIcon, PhoneIcon, UserIcon } from "../../components/ui/Icons";
import type { PublicAdDetail } from "./types";

type Contact = Pick<
  PublicAdDetail,
  "contact_name" | "contact_phone" | "contact_email"
>;

function whatsAppNumber(phone: string | null | undefined): string | null {
  const number = phone?.replace(/[\s()-]/g, "") ?? "";
  if (number.startsWith("+51")) {
    const peruvianNumber = number.slice(3);
    return /^(?:9[0-9]{8}|[1-8][0-9]{7})$/.test(peruvianNumber) ? number.slice(1) : null;
  }
  if (/^\+[1-9][0-9]{7,14}$/.test(number)) {
    return number.slice(1);
  }
  return /^9[0-9]{8}$/.test(number) ? `51${number}` : null;
}

export function AdContactPanel({ contact }: { contact: Contact }) {
  const chatNumber = whatsAppNumber(contact.contact_phone);
  return (
    <aside
      aria-labelledby="contact-title"
      className="ay-panel overflow-hidden md:sticky md:top-24"
    >
      <div className="ay-map-surface flex items-center gap-3 p-5">
        <span className="grid size-10 shrink-0 place-items-center rounded-xl bg-citrus text-brand-950">
          <ChatIcon className="size-5" />
        </span>
        <div>
          <p className="text-xs font-bold text-brand-200">Información pública</p>
          <h2 className="text-xl font-extrabold text-white" id="contact-title">
            Contacto
          </h2>
        </div>
      </div>
      <div className="p-5">
        <div className="flex items-center gap-3">
          <span className="grid size-10 shrink-0 place-items-center rounded-full bg-brand-50 text-brand-800">
            <UserIcon className="size-5" />
          </span>
          <p className="min-w-0 break-words font-bold text-slate-900">
            {contact.contact_name}
          </p>
        </div>
        <div className="mt-5 flex min-w-0 flex-col gap-3">
          {contact.contact_phone && (
            chatNumber ? (
              <a
                className="ay-button-primary max-w-full justify-start! text-left"
                href={`https://wa.me/${chatNumber}`}
              >
                <ChatIcon className="size-5 shrink-0" />
                <span className="min-w-0">
                  <span className="block wrap-anywhere">{contact.contact_phone}</span>
                  <span className="block text-xs font-medium text-brand-100">Abrir WhatsApp</span>
                </span>
              </a>
            ) : (
              <p className="flex items-center gap-2 rounded-xl border border-brand-950/20 bg-brand-50 px-5 py-2.5 text-sm font-bold text-brand-950">
                <PhoneIcon className="size-5 shrink-0" />
                <span className="min-w-0 wrap-anywhere">{contact.contact_phone}</span>
              </p>
            )
          )}
          {contact.contact_email && (
            <a
              className="ay-button-secondary max-w-full justify-start! text-left"
              href={`mailto:${contact.contact_email}`}
            >
              <MailIcon className="size-5 shrink-0" />
              Enviar correo
            </a>
          )}
        </div>
        <p className="mt-5 border-t border-brand-950/12 pt-3 text-xs leading-5 text-slate-600">
          Comunícate directamente usando los datos publicados en el anuncio.
        </p>
      </div>
    </aside>
  );
}
