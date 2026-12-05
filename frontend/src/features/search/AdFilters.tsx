import { useEffect, useRef, useState, type FormEvent } from "react";

import { ChevronDownIcon, LocationIcon, SearchIcon, SlidersIcon } from "../../components/ui/Icons";
import { AD_CATEGORY_OPTIONS } from "../ads/categories";
import { provinceLabel } from "../locations/provinceLabel";
import { publicLocationsApi } from "./api";
import { KeywordSearch } from "./KeywordSearch";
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

export function AdFilters({ filters, onApply }: AdFiltersProps) {
  const [keywords, setKeywords] = useState(filters.q);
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
  const [isLocationOpen, setIsLocationOpen] = useState(false);
  const locationControl = useRef<HTMLDivElement>(null);
  const locationButton = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    setKeywords(filters.q);
    setDepartmentId(filters.department_id);
    setProvinceId(filters.province_id);
    setCategory(filters.category);
  }, [filters.q, filters.category, filters.department_id, filters.province_id]);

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
      setIsLoadingProvinces(false);
      return;
    }
    let active = true;
    setProvinces([]);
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

  useEffect(() => {
    if (!isLocationOpen) return;

    function closeOnOutsideClick(event: PointerEvent) {
      if (event.target instanceof Node && !locationControl.current?.contains(event.target)) {
        setIsLocationOpen(false);
      }
    }

    document.addEventListener("pointerdown", closeOnOutsideClick);
    return () => document.removeEventListener("pointerdown", closeOnOutsideClick);
  }, [isLocationOpen]);

  function closeLocation() {
    setIsLocationOpen(false);
    locationButton.current?.focus();
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsLocationOpen(false);
    onApply({
      q: keywords.trim(),
      department_id: departmentId,
      province_id: provinceId,
      category,
    });
  }

  function clearFilters() {
    setKeywords("");
    setDepartmentId("");
    setProvinceId("");
    setCategory("");
    setIsLocationOpen(false);
    onApply({ q: "", department_id: "", province_id: "", category: "" });
  }

  const activeFilterCount = Object.values(filters).filter(Boolean).length;
  const hasFilters = Boolean(activeFilterCount || keywords.trim() || departmentId || category);
  const selectedDepartment = departments.find((department) => department.id === departmentId);
  const selectedProvince = provinces.find((province) => province.id === provinceId);
  const locationLabel = [selectedProvince?.name, selectedDepartment?.name].filter(Boolean).join(", ");
  const categoryLabel = AD_CATEGORY_OPTIONS.find((option) => option.value === category)?.label ?? "Todas";

  return (
    <form
      aria-label="Buscar anuncios"
      className="relative"
      onSubmit={handleSubmit}
      role="search"
    >
      <div className="ay-panel relative grid gap-1 rounded-3xl p-1.5 shadow-lg shadow-brand-950/12 min-[360px]:grid-cols-2 md:grid-cols-[minmax(0,1.55fr)_minmax(0,1fr)_minmax(0,0.9fr)_auto] md:items-center md:gap-2">
        <KeywordSearch value={keywords} onChange={setKeywords} />

        <div
          className="min-w-0 border-t border-brand-950/12 pt-1 md:relative md:border-t-0 md:border-l md:pt-0 md:pl-2"
          onBlur={(event) => {
            if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) {
              setIsLocationOpen(false);
            }
          }}
          onKeyDown={(event) => {
            if (event.key === "Escape" && isLocationOpen) {
              event.preventDefault();
              closeLocation();
            }
          }}
          ref={locationControl}
        >
          <button
            aria-controls={isLocationOpen ? "search-location-panel" : undefined}
            aria-expanded={isLocationOpen}
            className="flex min-h-[3.75rem] w-full items-center gap-2 rounded-[1.15rem] px-2.5 text-left hover:bg-brand-50 aria-expanded:bg-brand-50 sm:gap-3 sm:px-4"
            onClick={() => setIsLocationOpen(!isLocationOpen)}
            ref={locationButton}
            type="button"
          >
            <LocationIcon className="size-5 shrink-0 text-brand-700" />
            <span className="min-w-0 flex-1">
              <span className="block text-xs font-extrabold text-brand-950">Ubicación</span>
              <span className="block truncate text-sm text-slate-600 sm:text-base">
                {locationLabel || (isLoadingDepartments && departmentId ? "Cargando ubicación…" : "Todo el Perú")}
              </span>
            </span>
            <ChevronDownIcon className={`size-4 shrink-0 text-brand-700 ${isLocationOpen ? "rotate-180" : ""}`} />
          </button>
          {isLocationOpen && (
            <fieldset
              className="ay-panel absolute inset-x-0 top-full z-20 mt-2 space-y-3 p-4 shadow-xl shadow-brand-950/15 md:left-auto md:w-80"
              id="search-location-panel"
            >
              <legend className="sr-only">Ubicación del anuncio</legend>
              <p className="text-sm font-extrabold text-brand-950">Elige dónde buscar</p>
              {catalogError && <p className="ay-alert-error" role="alert">{catalogError}</p>}
              <div>
                <label className="ay-label" htmlFor="department">Departamento</label>
                <select
                  className="ay-input mt-1"
                  disabled={isLoadingDepartments}
                  id="department"
                  onChange={(event) => {
                    setDepartmentId(event.target.value);
                    setProvinceId("");
                  }}
                  value={departmentId}
                >
                  <option value="">{isLoadingDepartments ? "Cargando…" : "Todos los departamentos"}</option>
                  {departments.map((department) => (
                    <option key={department.id} value={department.id}>{department.name}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="ay-label" htmlFor="province">Provincia</label>
                <select
                  className="ay-input mt-1"
                  disabled={!departmentId || isLoadingProvinces}
                  id="province"
                  onChange={(event) => setProvinceId(event.target.value)}
                  value={provinceId}
                >
                  <option value="">{isLoadingProvinces ? "Cargando…" : "Todas las provincias"}</option>
                  {provinces.map((province) => (
                    <option key={province.id} value={province.id}>{provinceLabel(province)}</option>
                  ))}
                </select>
              </div>
              <button className="ay-button-secondary w-full" onClick={closeLocation} type="button">
                Listo
              </button>
            </fieldset>
          )}
        </div>

        <div className="min-w-0 border-t border-brand-950/12 pt-1 min-[360px]:border-l min-[360px]:pl-1 md:border-t-0 md:pt-0 md:pl-2">
          <div className="relative flex min-h-[3.75rem] min-w-0 items-center gap-2 rounded-[1.15rem] px-2.5 hover:bg-brand-50 focus-within:bg-brand-50 focus-within:ring-2 focus-within:ring-brand-500 focus-within:ring-inset sm:gap-3 sm:px-4">
            <SlidersIcon className="size-5 shrink-0 text-brand-700" />
            <div className="min-w-0 flex-1">
              <label className="block text-xs font-extrabold text-brand-950" htmlFor="category">
                Categoría
              </label>
              <span aria-hidden="true" className="block truncate text-sm text-slate-600 sm:text-base">
                {categoryLabel}
              </span>
            </div>
            <ChevronDownIcon className="size-4 shrink-0 text-brand-700" />
            <select
              className="absolute inset-0 size-full opacity-0"
              id="category"
              onChange={(event) => setCategory(event.target.value as PublicAdCategory | "")}
              value={category}
            >
              <option value="">Todas</option>
              {AD_CATEGORY_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </div>
        </div>

        <button className="ay-button-primary min-h-12 rounded-[1.15rem] px-6 min-[360px]:col-span-2 md:col-span-1 md:px-8" type="submit">
          <SearchIcon className="size-5" />
          Buscar
        </button>
      </div>

      {hasFilters && (
        <div className="mt-3 flex flex-wrap items-center justify-end gap-x-4 gap-y-2 px-1">
          {activeFilterCount > 0 && (
            <span className="mr-auto rounded-full bg-brand-100 px-3 py-1 text-xs font-bold text-brand-900">
              {activeFilterCount} {activeFilterCount === 1 ? "filtro activo" : "filtros activos"}
            </span>
          )}
          <button className="ay-text-link min-h-10 px-2 text-sm" onClick={clearFilters} type="button">
            Limpiar filtros
          </button>
        </div>
      )}
    </form>
  );
}
