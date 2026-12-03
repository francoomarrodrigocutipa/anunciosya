import type { LocationOption, ProvinceOption } from "./types";

interface LocationSelectProps {
  departments: LocationOption[];
  provinces: ProvinceOption[];
  departmentId: string;
  provinceId: string;
  departmentError?: string;
  provinceError?: string;
  isLoadingDepartments: boolean;
  isLoadingProvinces: boolean;
  onDepartmentChange: (value: string) => void;
  onProvinceChange: (value: string) => void;
}

function selectClass(error?: string) {
  return `ay-input ${error ? "ay-input-error" : ""}`;
}

export function LocationSelect({
  departments,
  provinces,
  departmentId,
  provinceId,
  departmentError,
  provinceError,
  isLoadingDepartments,
  isLoadingProvinces,
  onDepartmentChange,
  onProvinceChange,
}: LocationSelectProps) {
  return (
    <fieldset className="ay-panel grid gap-5 p-5 sm:grid-cols-2 sm:p-7">
      <legend className="sr-only">Ubicación</legend>
      <div className="border-b border-slate-200 pb-5 sm:col-span-2">
        <p className="text-xs font-bold tracking-[0.14em] text-brand-700 uppercase">
          Paso 2
        </p>
        <h2 className="mt-1 text-lg font-bold text-slate-950">Ubicación</h2>
        <p className="mt-1 text-sm text-slate-600">
          Indica dónde se encuentra la oportunidad.
        </p>
      </div>
      <div className="min-w-0">
        <label className="ay-label" htmlFor="department_id">
          Departamento
        </label>
        <select
          aria-describedby={
            departmentError ? "department_id-error" : undefined
          }
          aria-invalid={Boolean(departmentError)}
          className={selectClass(departmentError)}
          disabled={isLoadingDepartments}
          id="department_id"
          onChange={(event) => onDepartmentChange(event.target.value)}
          required
          value={departmentId}
        >
          <option value="">
            {isLoadingDepartments ? "Cargando…" : "Selecciona un departamento"}
          </option>
          {departments.map((department) => (
            <option key={department.id} value={department.id}>
              {department.name}
            </option>
          ))}
        </select>
        {departmentError && (
          <p
            className="mt-1.5 text-sm font-semibold text-red-700"
            id="department_id-error"
          >
            {departmentError}
          </p>
        )}
      </div>
      <div className="min-w-0">
        <label className="ay-label" htmlFor="province_id">
          Provincia
        </label>
        <select
          aria-describedby={provinceError ? "province_id-error" : undefined}
          aria-invalid={Boolean(provinceError)}
          className={selectClass(provinceError)}
          disabled={!departmentId || isLoadingProvinces}
          id="province_id"
          onChange={(event) => onProvinceChange(event.target.value)}
          required
          value={provinceId}
        >
          <option value="">
            {isLoadingProvinces ? "Cargando…" : "Selecciona una provincia"}
          </option>
          {provinces.map((province) => (
            <option key={province.id} value={province.id}>
              {province.name}
            </option>
          ))}
        </select>
        {provinceError && (
          <p
            className="mt-1.5 text-sm font-semibold text-red-700"
            id="province_id-error"
          >
            {provinceError}
          </p>
        )}
      </div>
    </fieldset>
  );
}
