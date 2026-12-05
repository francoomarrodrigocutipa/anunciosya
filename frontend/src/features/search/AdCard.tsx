import { Link, useLocation } from "react-router-dom";

import { ArrowRightIcon, CalendarIcon, LocationIcon } from "../../components/ui/Icons";
import { AdPrice } from "../ads/AdPrice";
import { AD_CATEGORY_LABELS } from "../ads/categories";
import { CATEGORY_APPEARANCE } from "../ads/category-appearance";
import type { PublicAdSummary } from "./types";

export function AdCard({ ad }: { ad: PublicAdSummary }) {
  const location = useLocation();
  const { icon: CategoryIcon, tone } = CATEGORY_APPEARANCE[ad.category];
  const publishedDate = new Intl.DateTimeFormat("es-PE", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(ad.created_at));

  return (
    <article className="ay-panel group flex h-full flex-col p-2.5 transition-shadow hover:shadow-md">
      <div className={`relative flex min-h-15 items-center overflow-hidden rounded-xl px-3.5 ${tone}`}>
        <CategoryIcon className="absolute -right-1 -bottom-6 size-24 rotate-[-12deg] opacity-15" />
        <span className="relative inline-flex items-center gap-2 rounded-full bg-white/85 px-3 py-1.5 text-xs font-extrabold">
          <CategoryIcon className="size-4" />
          {AD_CATEGORY_LABELS[ad.category]}
        </span>
      </div>
      <div className="flex flex-1 flex-col px-2.5 pt-4 pb-2.5 sm:px-3.5">
        <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600">
          <CalendarIcon className="size-3.5" />
          {publishedDate}
        </span>
        <h2 className="mt-2 [overflow-wrap:anywhere] text-xl leading-snug font-extrabold tracking-[-0.025em] text-ink-950">
          {ad.title}
        </h2>
        {ad.price != null && (
          <div className="mt-2">
            <AdPrice price={ad.price} />
          </div>
        )}
        <p className="mt-2 flex items-start gap-2 text-sm leading-6 text-slate-600">
          <LocationIcon className="mt-0.5 size-4 shrink-0 text-brand-700" />
          <span>{ad.department.name}, {ad.province.name}</span>
        </p>
        <div className="mt-auto pt-4">
          <Link
            className="ay-text-link flex min-h-10 justify-between border-t border-brand-950/12 pt-2 text-sm"
            state={{ search: location.search }}
            to={`/anuncios/${ad.id}`}
          >
            <span>Ver detalle<span className="sr-only"> de {ad.title}</span></span>
            <span className="grid size-8 place-items-center rounded-full bg-brand-50 group-hover:bg-brand-100">
              <ArrowRightIcon className="size-4" />
            </span>
          </Link>
        </div>
      </div>
    </article>
  );
}
