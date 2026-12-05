import {
  BriefcaseIcon,
  BuildingIcon,
  CarIcon,
  GlobeIcon,
  HomeIcon,
  PackageIcon,
  SlidersIcon,
} from "../../components/ui/Icons";
import type { AdCategory } from "./categories";

export const CATEGORY_APPEARANCE: Record<AdCategory, { icon: typeof HomeIcon; tone: string }> = {
  LABORAL: { icon: BriefcaseIcon, tone: "bg-indigo-100 text-indigo-900" },
  INMUEBLES: { icon: HomeIcon, tone: "bg-sky-100 text-sky-900" },
  VEHICULOS: { icon: CarIcon, tone: "bg-cyan-100 text-cyan-900" },
  COMERCIAL: { icon: PackageIcon, tone: "bg-amber-100 text-amber-900" },
  SERVICIOS: { icon: SlidersIcon, tone: "bg-emerald-100 text-emerald-900" },
  NEGOCIOS: { icon: BuildingIcon, tone: "bg-violet-100 text-violet-900" },
  OTROS: { icon: GlobeIcon, tone: "bg-slate-100 text-slate-800" },
};
