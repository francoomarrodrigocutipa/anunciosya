import { useEffect, useMemo, useState, type FormEvent } from "react";

import { ApiError, type ApiFieldErrors } from "../../lib/api/types";
import { AD_CATEGORY_OPTIONS } from "../ads/categories";
import { locationsApi } from "./api";
import { ContactFields } from "./ContactFields";
import { FieldErrorSummary } from "./FieldErrorSummary";
import { LocationSelect } from "./LocationSelect";
import type {
  AdCategory,
  AdFormValues,
  LocationOption,
  ProvinceOption,
} from "./types";

interface AdFormProps {
  error: unknown;
  initialValues?: AdFormValues;
  isSubmitting: boolean;
  onCancel?: () => void;
  onSubmit: (payload: AdFormValues) => Promise<void>;
  submitLabel?: string;
  submittingLabel?: string;
}

const inputClass = "ay-input";

export function AdForm({
  error,
  initialValues,
  isSubmitting,
  onCancel,
  onSubmit,
  submitLabel = "Guardar borrador",
  submittingLabel = "Guardando…",
}: AdFormProps) {
  const [title, setTitle] = useState(initialValues?.title ?? "");
  const [description, setDescription] = useState(initialValues?.description ?? "");
  const [category, setCategory] = useState<AdCategory | "">(
    initialValues?.category ?? "",
  );
  const [departmentId, setDepartmentId] = useState(
    initialValues?.department_id ?? "",
  );
  const [provinceId, setProvinceId] = useState(
    initialValues?.province_id ?? "",
  );
  const [contactName, setContactName] = useState(
    initialValues?.contact_name ?? "",
  );
  const [contactPhone, setContactPhone] = useState(
    initialValues?.contact_phone ?? "",
  );
  const [contactEmail, setContactEmail] = useState(
    initialValues?.contact_email ?? "",
  );
  const [departments, setDepartments] = useState<LocationOption[]>([]);
  const [provinces, setProvinces] = useState<ProvinceOption[]>([]);
  const [isLoadingDepartments, setIsLoadingDepartments] = useState(true);
  const [isLoadingProvinces, setIsLoadingProvinces] = useState(false);
  const [locationLoadError, setLocationLoadError] = useState<string | null>(null);
  const [localFields, setLocalFields] = useState<ApiFieldErrors>({});

  const serverFields =
    error instanceof ApiError ? (error.fields ?? {}) : ({} as ApiFieldErrors);
  const fields = useMemo(
    () => ({ ...serverFields, ...localFields }),
    [localFields, serverFields],
  );
  const fieldError = (field: string) => fields[field]?.[0];

  useEffect(() => {
    let active = true;
    locationsApi
      .departments()
      .then((items) => {
        if (active) {
          setDepartments(items);
        }
      })
      .catch(() => {
        if (active) {
          setLocationLoadError("No fue posible cargar los departamentos.");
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
    setLocationLoadError(null);
    locationsApi
      .provinces(departmentId)
      .then((items) => {
        if (active) {
          setProvinces(items);
        }
      })
      .catch(() => {
        if (active) {
          setProvinces([]);
          setLocationLoadError("No fue posible cargar las provincias.");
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

  function handleDepartmentChange(value: string) {
    setDepartmentId(value);
    setProvinceId("");
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLocalFields({});
    if (!contactPhone.trim() && !contactEmail.trim()) {
      setLocalFields({
        contact_email: ["Indica un teléfono o correo electrónico."],
      });
      return;
    }
    if (!category) {
      return;
    }
    await onSubmit({
      title,
      description,
      category,
      department_id: departmentId,
      province_id: provinceId,
      contact_name: contactName,
      contact_phone: contactPhone,
      contact_email: contactEmail,
    });
  }

  return (
    <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
      <FieldErrorSummary fields={Object.keys(fields).length ? fields : undefined} />
      {locationLoadError && (
        <p className="ay-alert-error" role="alert">
          {locationLoadError}
        </p>
      )}
      <fieldset className="ay-panel space-y-5 p-5 sm:p-7">
        <legend className="sr-only">Información principal</legend>
        <div className="border-b border-slate-200 pb-5">
          <p className="text-xs font-bold tracking-[0.14em] text-brand-700 uppercase">
            Paso 1
          </p>
          <h2 className="mt-1 text-lg font-bold text-slate-950">
            Información principal
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            Explica de forma clara qué estás ofreciendo.
          </p>
        </div>
        <div>
          <label className="ay-label" htmlFor="title">
            Título
          </label>
          <input
            aria-describedby={fieldError("title") ? "title-error" : undefined}
            aria-invalid={Boolean(fieldError("title"))}
            className={`${inputClass} ${fieldError("title") ? "ay-input-error" : ""}`}
            id="title"
            maxLength={120}
            minLength={5}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Ej. Departamento de dos dormitorios en alquiler"
            required
            value={title}
          />
          {fieldError("title") && (
            <p className="mt-1.5 text-sm font-semibold text-red-700" id="title-error">
              {fieldError("title")}
            </p>
          )}
        </div>
        <div>
          <label className="ay-label" htmlFor="description">
            Descripción
          </label>
          <textarea
            aria-describedby={
              fieldError("description") ? "description-error" : undefined
            }
            aria-invalid={Boolean(fieldError("description"))}
            className={`${inputClass} min-h-40 resize-y ${fieldError("description") ? "ay-input-error" : ""}`}
            id="description"
            maxLength={5000}
            minLength={20}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Describe los detalles más importantes del anuncio..."
            required
            value={description}
          />
          {fieldError("description") && (
            <p
              className="mt-1.5 text-sm font-semibold text-red-700"
              id="description-error"
            >
              {fieldError("description")}
            </p>
          )}
        </div>
        <div>
          <label className="ay-label" htmlFor="category">
            Categoría
          </label>
          <select
            aria-describedby={
              fieldError("category") ? "category-error" : undefined
            }
            aria-invalid={Boolean(fieldError("category"))}
            className={`${inputClass} ${fieldError("category") ? "ay-input-error" : ""}`}
            id="category"
            onChange={(event) =>
              setCategory(event.target.value as AdCategory | "")
            }
            required
            value={category}
          >
            <option value="">Selecciona una categoría</option>
            {AD_CATEGORY_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
          {fieldError("category") && (
            <p
              className="mt-1.5 text-sm font-semibold text-red-700"
              id="category-error"
            >
              {fieldError("category")}
            </p>
          )}
        </div>
      </fieldset>
      <LocationSelect
        departmentError={fieldError("department_id")}
        departmentId={departmentId}
        departments={departments}
        isLoadingDepartments={isLoadingDepartments}
        isLoadingProvinces={isLoadingProvinces}
        onDepartmentChange={handleDepartmentChange}
        onProvinceChange={setProvinceId}
        provinceError={fieldError("province_id")}
        provinceId={provinceId}
        provinces={provinces}
      />
      <ContactFields
        contactEmail={contactEmail}
        contactName={contactName}
        contactPhone={contactPhone}
        errors={{
          contact_name: fieldError("contact_name"),
          contact_phone: fieldError("contact_phone"),
          contact_email: fieldError("contact_email"),
        }}
        onContactEmailChange={setContactEmail}
        onContactNameChange={setContactName}
        onContactPhoneChange={setContactPhone}
      />
      <div className="ay-panel flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-slate-600">
          Revisa la información antes de guardar.
        </p>
        <div className="flex w-full flex-col-reverse gap-3 sm:w-auto sm:flex-row">
          {onCancel && (
            <button
              className="ay-button-secondary w-full sm:w-auto"
              disabled={isSubmitting}
              onClick={onCancel}
              type="button"
            >
              Cancelar
            </button>
          )}
          <button
            className="ay-button-primary w-full sm:w-auto"
            disabled={isSubmitting || Boolean(locationLoadError)}
            type="submit"
          >
            {isSubmitting ? submittingLabel : submitLabel}
          </button>
        </div>
      </div>
    </form>
  );
}
