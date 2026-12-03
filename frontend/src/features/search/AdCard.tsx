import { Link, useLocation } from "react-router-dom";

import {
  ArrowRightIcon,
  BriefcaseIcon,
  BuildingIcon,
  CalendarIcon,
  ClipboardIcon,
  GlobeIcon,
  HomeIcon,
  LocationIcon,
  SlidersIcon,
} from "../../components/ui/Icons";
import {
  AD_CATEGORY_LABELS,
  type AdCategory,
} from "../ads/categories";
import type { PublicAdCategory, PublicAdSummary } from "./types";

const categoryStyles: Record<PublicAdCategory, string> = {
  LABORAL: "bg-indigo-50 text-indigo-700 ring-indigo-200",
  INMUEBLES: "bg-sky-50 text-sky-700 ring-sky-200",
  VEHICULOS: "bg-cyan-50 text-cyan-800 ring-cyan-200",
  COMERCIAL: "bg-amber-50 text-amber-800 ring-amber-200",
  SERVICIOS: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  NEGOCIOS: "bg-violet-50 text-violet-700 ring-violet-200",
  OTROS: "bg-slate-100 text-slate-700 ring-slate-200",
};

const categoryIcons: Record<AdCategory, typeof BriefcaseIcon> = {
  LABORAL: BriefcaseIcon,
  INMUEBLES: HomeIcon,
  VEHICULOS: GlobeIcon,
  COMERCIAL: ClipboardIcon,
  SERVICIOS: SlidersIcon,
  NEGOCIOS: BuildingIcon,
  OTROS: GlobeIcon,
};

export function AdCard({ ad }: { ad: PublicAdSummary }) {
  const location = useLocation();
  const CategoryIcon = categoryIcons[ad.category];
  const publishedDate = new Intl.DateTimeFormat("es-PE", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(ad.created_at));

  return (
    <article className="group flex h-full min-w-0 flex-col rounded-2xl border border-slate-200/90 bg-white p-5 shadow-sm hover:-translate-y-0.5 hover:border-brand-200 hover:shadow-lg hover:shadow-slate-900/7 sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-bold ring-1 ring-inset ${categoryStyles[ad.category]}`}
        >
          <CategoryIcon className="size-3.5" />
          {AD_CATEGORY_LABELS[ad.category]}
        </span>
        <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500">
          <CalendarIcon className="size-3.5" />
          {publishedDate}
        </span>
      </div>
      <h2 className="mt-5 break-words text-xl leading-snug font-bold tracking-[-0.02em] text-slate-950">
        {ad.title}
      </h2>
      <div className="mt-3 flex items-start gap-2 text-sm leading-6 text-slate-600">
        <LocationIcon className="mt-0.5 size-4 shrink-0 text-brand-600" />
        <span>
          {ad.department.name}, {ad.province.name}
        </span>
      </div>
      <Link
        className="ay-text-link mt-6 w-fit text-sm group-hover:gap-2.5"
        state={{ search: location.search }}
        to={`/anuncios/${ad.id}`}
      >
        Ver detalle de {ad.title}
        <ArrowRightIcon className="size-4 shrink-0" />
      </Link>
    </article>
  );
}
