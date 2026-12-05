import { useEffect, useRef, useState, type FormEvent } from "react";

import { ArrowLeftIcon, ArrowRightIcon, ClipboardIcon } from "../../components/ui/Icons";
import { ApiError, type ApiFieldErrors } from "../../lib/api/types";
import { AD_CATEGORY_OPTIONS } from "../ads/categories";
import { locationsApi } from "./api";
import { ContactFields } from "./ContactFields";
import { FieldErrorSummary } from "./FieldErrorSummary";
import { LocationSelect } from "./LocationSelect";
import { SavedContacts } from "./SavedContacts";
import type {
  AdCategory,
  AdContact,
  AdFormValues,
  LocationOption,
  ProvinceOption,
} from "./types";

interface AdFormProps {
  error: unknown;
  focusPrice?: boolean;
  initialValues?: AdFormValues;
  isSubmitting: boolean;
  onCancel?: () => void;
  onSubmit: (payload: AdFormValues) => Promise<void>;
  wizard?: boolean;
  submitLabel?: string;
  submittingLabel?: string;
}

const inputClass = "ay-input";

type Screen = "information" | "location" | "contact";

const FIELD_SCREENS: Partial<Record<string, Screen>> = {
  title: "information",
  description: "information",
  category: "information",
  price: "information",
  department_id: "location",
  province_id: "location",
  contact_name: "contact",
  contact_phone: "contact",
  contact_email: "contact",
};

const SCREEN_LABELS: Record<Screen, string> = {
  information: "Información principal",
  location: "Ubicación",
  contact: "Datos de contacto",
};

export function AdForm({
  error,
  focusPrice = false,
  initialValues,
  isSubmitting,
  onCancel,
  onSubmit,
  wizard = false,
  submitLabel = "Guardar borrador",
  submittingLabel = "Guardando…",
}: AdFormProps) {
  const [title, setTitle] = useState(initialValues?.title ?? "");
  const [description, setDescription] = useState(initialValues?.description ?? "");
  const [category, setCategory] = useState<AdCategory | "">(
    initialValues?.category ?? "",
  );
  const [price, setPrice] = useState(initialValues?.price ?? "");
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
  const [screen, setScreen] = useState<Screen>("information");
  const [hasReachedContact, setHasReachedContact] = useState(false);
  const [savedContact, setSavedContact] = useState<AdContact | null>(null);
  const screenContainer = useRef<HTMLDivElement>(null);
  const previousScreen = useRef(screen);

  const serverFields = error instanceof ApiError ? error.fields : undefined;
  const allFields = { ...serverFields, ...localFields };
  const fields = wizard
    ? Object.fromEntries(
        Object.entries(allFields).filter(([field]) => (FIELD_SCREENS[field] ?? "contact") === screen),
      )
    : allFields;
  const fieldError = (field: string) => fields[field]?.[0];
  const showInformation = !wizard || screen === "information";
  const isFinalScreen = !wizard || screen === "contact";
  const showLocation = !wizard || screen === "location";

  useEffect(() => {
    if (wizard && serverFields) {
      const invalidScreen = Object.keys(serverFields)
        .map((field) => FIELD_SCREENS[field])
        .find(Boolean);
      if (invalidScreen) setScreen(invalidScreen);
    }
  }, [wizard, serverFields]);

  useEffect(() => {
    if (previousScreen.current !== screen) {
      previousScreen.current = screen;
      screenContainer.current?.focus();
    }
  }, [screen]);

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
    if (isSubmitting) return;
    setLocalFields({});
    const normalizedPrice = price.trim().replace(",", ".");
    if (showInformation && normalizedPrice && !/^\d{1,8}(?:\.\d{1,2})?$/.test(normalizedPrice)) {
      setLocalFields({ price: ["Escribe un importe de hasta 8 dígitos y 2 decimales."] });
      return;
    }
    if (wizard && screen === "information") {
      const invalidFields: ApiFieldErrors = {};
      if (title.trim().length < 5) {
        invalidFields.title = ["Escribe un título de al menos 5 caracteres."];
      }
      if (description.trim().length < 20) {
        invalidFields.description = ["Escribe una descripción de al menos 20 caracteres."];
      }
      if (Object.keys(invalidFields).length) {
        setLocalFields(invalidFields);
        return;
      }
      if (!category) return;
      setScreen("location");
      return;
    }
    if (wizard && screen === "location") {
      if (isLoadingProvinces || locationLoadError || !departmentId || !provinceId) return;
      setHasReachedContact(true);
      setScreen("contact");
      return;
    }
    const contact = wizard
      ? savedContact
      : {
          contact_name: contactName,
          contact_phone: contactPhone,
          contact_email: contactEmail,
        };
    if (!contact) return;
    if (!contact.contact_phone.trim() && !contact.contact_email.trim()) {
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
      price: normalizedPrice || null,
      department_id: departmentId,
      province_id: provinceId,
      ...contact,
    });
  }

  const information = (
    <fieldset className="ay-panel space-y-5 p-5 sm:p-7">
      <legend className="sr-only">Información principal</legend>
      <div className="ay-section-heading">
        <span className="ay-icon-tile"><ClipboardIcon className="size-5" /></span>
        <div>
          <h2 className="text-xl font-extrabold tracking-tight text-ink-950">
            Información principal
          </h2>
          <p className="mt-1 text-sm text-slate-600">Explica de forma clara qué estás ofreciendo.</p>
        </div>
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
          className={`${inputClass} min-h-28 resize-y sm:min-h-36 ${fieldError("description") ? "ay-input-error" : ""}`}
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
      <div className="max-w-sm">
        <label className="ay-label" htmlFor="price">
          Precio (opcional)
        </label>
        <div className="relative">
          <span aria-hidden="true" className="pointer-events-none absolute inset-y-0 left-3 flex items-center font-semibold text-slate-600">
            S/
          </span>
          <input
            aria-describedby={fieldError("price") ? "price-error" : undefined}
            aria-invalid={Boolean(fieldError("price"))}
            autoFocus={focusPrice}
            className={`${inputClass} pl-10! ${fieldError("price") ? "ay-input-error" : ""}`}
            id="price"
            inputMode="decimal"
            maxLength={11}
            onChange={(event) => setPrice(event.target.value)}
            placeholder="Ej. 500"
            value={price}
          />
        </div>
        {fieldError("price") && (
          <p className="mt-1.5 text-sm font-semibold text-red-700" id="price-error">
            {fieldError("price")}
          </p>
        )}
      </div>
    </fieldset>
  );

  return (
    <div
      className="mt-5 space-y-4"
      ref={screenContainer}
      tabIndex={wizard ? -1 : undefined}
      role={wizard ? "group" : undefined}
      aria-label={wizard ? SCREEN_LABELS[screen] : undefined}
    >
      <FieldErrorSummary
        fields={fields}
        fieldAnchor={wizard && screen === "contact" ? "saved-contacts-title" : undefined}
      />
      {hasReachedContact && (
        <div hidden={screen !== "contact"}>
          <SavedContacts onSelect={setSavedContact} />
        </div>
      )}
      <form className="space-y-4" onSubmit={handleSubmit}>
        {showLocation && locationLoadError && (
          <p className="ay-alert-error" role="alert">
            {locationLoadError}
          </p>
        )}
        {showInformation && information}
        {showLocation && (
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
        )}
        {!wizard && (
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
        )}
        <div className="ay-panel flex flex-col gap-3 bg-brand-50 p-3 sm:flex-row sm:items-center sm:px-5">
          {isFinalScreen && (
            <p className="text-sm text-slate-600">
              {wizard && !savedContact
                ? "Guarda o elige un contacto para continuar."
                : "Revisa la información antes de guardar."}
            </p>
          )}
          <div className="flex w-full flex-wrap gap-2 sm:ml-auto sm:w-auto">
            {onCancel && (
              <button
                className="ay-button-secondary flex-1 sm:flex-none"
                disabled={isSubmitting}
                onClick={onCancel}
                type="button"
              >
                Cancelar
              </button>
            )}
            {wizard && screen !== "information" && (
              <button
                className="ay-button-secondary flex-1 sm:flex-none"
                disabled={isSubmitting}
                onClick={() => {
                  setLocalFields({});
                  setScreen(screen === "contact" ? "location" : "information");
                }}
                type="button"
              >
                <ArrowLeftIcon className="size-4" />
                Atrás
              </button>
            )}
            <button
              className="ay-button-primary flex-1 sm:flex-none"
              disabled={
                isSubmitting ||
                (showLocation && Boolean(locationLoadError)) ||
                (wizard && screen === "location" && (isLoadingDepartments || isLoadingProvinces)) ||
                (wizard && screen === "contact" && !savedContact)
              }
              type="submit"
            >
              {isSubmitting ? submittingLabel : isFinalScreen ? submitLabel : "Continuar"}
              {!isFinalScreen && <ArrowRightIcon className="size-4" />}
            </button>
          </div>
        </div>
      </form>
    </div>
  );
}
