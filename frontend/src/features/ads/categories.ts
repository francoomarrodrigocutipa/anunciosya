export const AD_CATEGORIES = [
  "LABORAL",
  "INMUEBLES",
  "VEHICULOS",
  "COMERCIAL",
  "SERVICIOS",
  "NEGOCIOS",
  "OTROS",
] as const;

export type AdCategory = (typeof AD_CATEGORIES)[number];

export const AD_CATEGORY_LABELS: Record<AdCategory, string> = {
  LABORAL: "Empleo",
  INMUEBLES: "Inmuebles",
  VEHICULOS: "Vehículos",
  COMERCIAL: "Artículos",
  SERVICIOS: "Servicios",
  NEGOCIOS: "Negocios",
  OTROS: "Otros",
};

export const AD_CATEGORY_OPTIONS = AD_CATEGORIES.map((value) => ({
  value,
  label: AD_CATEGORY_LABELS[value],
}));
