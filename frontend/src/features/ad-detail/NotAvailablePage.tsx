import { Link } from "react-router-dom";

import { ArrowLeftIcon, SearchIcon } from "../../components/ui/Icons";

export function NotAvailablePage({
  returnTo = "/anuncios",
}: {
  returnTo?: string;
}) {
  return (
    <section
      aria-labelledby="not-available-title"
      className="ay-panel mx-auto max-w-2xl px-6 py-12 text-center"
    >
      <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-slate-100 text-slate-500">
        <SearchIcon className="size-6" />
      </span>
      <h1 className="mt-5 text-3xl font-bold" id="not-available-title">
        Anuncio no disponible
      </h1>
      <p className="mt-4 text-slate-600">
        El anuncio solicitado no existe o no está disponible públicamente.
      </p>
      <Link
        className="ay-button-primary mt-7"
        to={returnTo}
      >
        <ArrowLeftIcon className="size-4" />
        Volver a anuncios
      </Link>
    </section>
  );
}
