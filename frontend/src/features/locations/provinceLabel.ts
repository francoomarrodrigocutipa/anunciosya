export function provinceLabel(province: { name: string; principal_city?: string | null }): string {
  return province.principal_city
    ? `${province.name} (${province.principal_city})`
    : province.name;
}
