import { Link } from "react-router-dom";

import { AD_CATEGORY_LABELS } from "../ads/categories";
import type { AdminAd } from "./types";

const STATUS_LABELS = {
  DRAFT: "Borrador",
  PUBLIC: "Público",
  WITHDRAWN: "Retirado por anunciante",
  RETIRED: "Retirado por administración",
} as const;

export function AdminAdCard({ ad }: { ad: AdminAd }) {
  return (
    <article className="ay-panel flex h-full min-w-0 flex-col p-5 sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-700">
          {STATUS_LABELS[ad.status]}
        </span>
        <span className="text-xs font-bold text-slate-500">
          {ad.source === "DEMO" ? "Demostración" : "Anunciante"}
        </span>
      </div>
      <h2 className="mt-4 break-words text-xl font-bold">{ad.title}</h2>
      <p className="mt-2 text-sm font-bold text-brand-700">
        {AD_CATEGORY_LABELS[ad.category]}
      </p>
      <p className="mt-2 text-sm text-slate-600">
        {ad.department.name}, {ad.province.name}
      </p>
      <p className="mt-3 line-clamp-3 text-sm leading-6 text-slate-700">
        {ad.description}
      </p>
      <p className="mt-4 break-all text-xs text-slate-500">
        {ad.owner?.email ?? "Sin propietario anunciante"}
      </p>
      <Link
        className="ay-button-secondary mt-5 w-full sm:w-auto sm:self-start"
        to={`/admin/anuncios/${ad.id}`}
      >
        Revisar anuncio
      </Link>
    </article>
  );
}
