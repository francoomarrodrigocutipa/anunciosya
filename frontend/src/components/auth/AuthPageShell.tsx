import type { ReactNode } from "react";

import { CheckCircleIcon, LockIcon } from "../ui/Icons";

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
      className="mx-auto grid min-w-0 max-w-5xl overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-xl shadow-slate-900/5 lg:grid-cols-[0.9fr_1.1fr]"
    >
      <div className="hidden bg-slate-950 p-10 text-white lg:flex lg:flex-col lg:justify-between">
        <div>
          <span className="inline-flex size-11 items-center justify-center rounded-2xl bg-brand-500/20 text-brand-200 ring-1 ring-brand-300/20">
            <LockIcon className="size-5" />
          </span>
          <p className="mt-8 text-sm font-bold tracking-[0.14em] text-brand-200 uppercase">
            Espacio para anunciantes
          </p>
          <h2 className="mt-3 text-3xl font-bold tracking-[-0.035em]">
            Gestiona tus anuncios con claridad.
          </h2>
          <p className="mt-4 leading-7 text-slate-300">
            Crea borradores, publícalos cuando estén listos y consulta toda su
            información desde un espacio organizado.
          </p>
        </div>
        <ul className="mt-10 space-y-4 text-sm font-semibold text-slate-200">
          <li className="flex items-center gap-3">
            <CheckCircleIcon className="size-5 text-brand-300" />
            Cuenta protegida
          </li>
          <li className="flex items-center gap-3">
            <CheckCircleIcon className="size-5 text-brand-300" />
            Publicación bajo tu control
          </li>
        </ul>
      </div>
      <div className="min-w-0 p-6 sm:p-10 lg:p-12">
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
