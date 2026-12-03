import { useEffect, useState, type FormEvent } from "react";

import { SearchIcon, SlidersIcon } from "../../components/ui/Icons";
import { AD_CATEGORY_OPTIONS } from "../ads/categories";
import { publicLocationsApi } from "./api";
import type {
  DepartmentOption,
  ProvinceOption,
  PublicAdCategory,
  SearchFilters,
} from "./types";

interface AdFiltersProps {
  filters: SearchFilters;
  onApply: (filters: SearchFilters) => void;
}

const selectClass = "ay-input";

export function AdFilters({ filters, onApply }: AdFiltersProps) {
  const [departmentId, setDepartmentId] = useState(filters.department_id);
  const [provinceId, setProvinceId] = useState(filters.province_id);
  const [category, setCategory] = useState<PublicAdCategory | "">(
    filters.category,
  );
  const [departments, setDepartments] = useState<DepartmentOption[]>([]);
  const [provinces, setProvinces] = useState<ProvinceOption[]>([]);
  const [isLoadingDepartments, setIsLoadingDepartments] = useState(true);
  const [isLoadingProvinces, setIsLoadingProvinces] = useState(false);
  const [catalogError, setCatalogError] = useState<string | null>(null);

  useEffect(() => {
    setDepartmentId(filters.department_id);
    setProvinceId(filters.province_id);
    setCategory(filters.category);
  }, [filters.category, filters.department_id, filters.province_id]);

  useEffect(() => {
    let active = true;
    publicLocationsApi
      .departments()
      .then((items) => {
        if (active) {
          setDepartments(items);
        }
      })
      .catch(() => {
        if (active) {
          setCatalogError("No fue posible cargar los departamentos.");
        }
      })
      .finally(() => {
        if (active) {
          setIsLoadingDepartments(false);
        }
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!departmentId) {
      setProvinces([]);
      setProvinceId("");
      return;
    }
    let active = true;
    setIsLoadingProvinces(true);
    setCatalogError(null);
    publicLocationsApi
      .provinces(departmentId)
      .then((items) => {
        if (active) {
          setProvinces(items);
          setProvinceId((current) =>
            items.some((province) => province.id === current) ? current : "",
          );
        }
      })
      .catch(() => {
        if (active) {
          setProvinces([]);
          setProvinceId("");
          setCatalogError("No fue posible cargar las provincias.");
        }
      })
      .finally(() => {
        if (active) {
          setIsLoadingProvinces(false);
        }
      });
    return () => {
      active = false;
    };
  }, [departmentId]);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onApply({
      department_id: departmentId,
      province_id: provinceId,
      category,
    });
  }

  function clearFilters() {
    setDepartmentId("");
    setProvinceId("");
    setCategory("");
    onApply({ department_id: "", province_id: "", category: "" });
  }

  const activeFilterCount = [departmentId, provinceId, category].filter(
    Boolean,
  ).length;

  return (
    <form
      className="min-w-0 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-lg shadow-slate-900/7 sm:p-6"
      onSubmit={handleSubmit}
    >
      <fieldset>
        <legend className="sr-only">Filtrar anuncios</legend>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <span className="grid size-10 place-items-center rounded-xl bg-brand-50 text-brand-700">
              <SlidersIcon className="size-5" />
            </span>
            <div>
              <h2 className="font-bold text-slate-950">Filtrar anuncios</h2>
              <p className="text-sm text-slate-500">
                Ajusta la ubicación y categoría
              </p>
            </div>
          </div>
          {activeFilterCount > 0 && (
            <span className="rounded-full bg-brand-50 px-3 py-1 text-xs font-bold text-brand-700">
              {activeFilterCount}{" "}
              {activeFilterCount === 1 ? "filtro activo" : "filtros activos"}
            </span>
          )}
        </div>
        {catalogError && (
          <p className="ay-alert-error mt-4" role="alert">
            {catalogError}
          </p>
        )}
        <div className="mt-6 grid min-w-0 gap-4 md:grid-cols-3">
          <div className="min-w-0">
            <label className="ay-label" htmlFor="department">
              Departamento
            </label>
            <select
              className={selectClass}
              disabled={isLoadingDepartments}
              id="department"
              onChange={(event) => {
                setDepartmentId(event.target.value);
                setProvinceId("");
              }}
              value={departmentId}
            >
              <option value="">
                {isLoadingDepartments ? "Cargando…" : "Todos"}
              </option>
              {departments.map((department) => (
                <option key={department.id} value={department.id}>
                  {department.name}
                </option>
              ))}
            </select>
          </div>
          <div className="min-w-0">
            <label className="ay-label" htmlFor="province">
              Provincia
            </label>
            <select
              className={selectClass}
              disabled={!departmentId || isLoadingProvinces}
              id="province"
              onChange={(event) => setProvinceId(event.target.value)}
              value={provinceId}
            >
              <option value="">
                {isLoadingProvinces ? "Cargando…" : "Todas"}
              </option>
              {provinces.map((province) => (
                <option key={province.id} value={province.id}>
                  {province.name}
                </option>
              ))}
            </select>
          </div>
          <div className="min-w-0">
            <label className="ay-label" htmlFor="category">
              Categoría
            </label>
            <select
              className={selectClass}
              id="category"
              onChange={(event) =>
                setCategory(event.target.value as PublicAdCategory | "")
              }
              value={category}
            >
              <option value="">Todas</option>
              {AD_CATEGORY_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>
      </fieldset>
      <div className="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          className="ay-button-secondary"
          onClick={clearFilters}
          type="button"
        >
          Limpiar filtros
        </button>
        <button className="ay-button-primary" type="submit">
          <SearchIcon className="size-4" />
          Aplicar filtros
        </button>
      </div>
    </form>
  );
}
