import type { ReactNode } from "react";

import { ClipboardIcon, GlobeIcon, LockIcon } from "../ui/Icons";

export function AuthPageShell({
  children,
  description,
  eyebrow,
  title,
  titleId,
}: {
  children: ReactNode;
  description: string;
  eyebrow: string;
  title: string;
  titleId: string;
}) {
  return (
    <section
      aria-labelledby={titleId}
      className="ay-panel mx-auto grid max-w-5xl overflow-hidden rounded-3xl md:grid-cols-[0.9fr_1.1fr]"
    >
      <div className="ay-map-surface hidden flex-col justify-between p-7 text-white md:flex lg:p-10">
        <div>
          <span className="inline-grid size-12 place-items-center rounded-xl bg-citrus text-brand-950">
            <LockIcon className="size-5" />
          </span>
          <p className="mt-7 text-xs font-bold tracking-[0.14em] text-citrus uppercase">
            Tu espacio de anunciante
          </p>
          <h2 className="mt-3 max-w-xs text-3xl leading-tight font-extrabold tracking-[-0.04em] lg:text-4xl">
            Tus anuncios, en un solo lugar.
          </h2>
          <p className="mt-4 max-w-xs leading-relaxed text-brand-100">
            Prepara tus borradores y consulta el estado de tus publicaciones desde tu cuenta.
          </p>
        </div>
        <ul className="mt-8 space-y-2 text-sm font-bold">
          <li className="flex items-center gap-3 rounded-xl border border-white/20 bg-brand-950/80 p-3">
            <ClipboardIcon className="size-5 text-brand-200" />
            Gestiona tus borradores
          </li>
          <li className="flex items-center gap-3 rounded-xl border border-white/20 bg-brand-950/80 p-3">
            <GlobeIcon className="size-5 text-brand-200" />
            Consulta tus publicaciones
          </li>
        </ul>
      </div>
      <div className="min-w-0 border-t-4 border-brand-600 p-5 sm:p-9 md:border-t-0 lg:p-12">
        <span className="ay-icon-tile mb-4 md:hidden">
          <LockIcon className="size-5" />
        </span>
        <p className="ay-eyebrow">{eyebrow}</p>
        <h1 className="ay-heading mt-3" id={titleId}>
          {title}
        </h1>
        <p className="mt-3 max-w-md leading-6 text-slate-600">{description}</p>
        {children}
      </div>
    </section>
  );
}
