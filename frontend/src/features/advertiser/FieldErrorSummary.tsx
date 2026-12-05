import type { ApiFieldErrors } from "../../lib/api/types";

const fieldLabels: Record<string, string> = {
  title: "Título",
  description: "Descripción",
  category: "Categoría",
  department_id: "Departamento",
  province_id: "Provincia",
  contact_name: "Nombre de contacto",
  contact_phone: "Teléfono",
  contact_email: "Correo de contacto",
  price: "Importe en soles",
  profile_name: "Nombre personal o comercial",
  profile_phone: "Teléfono general",
  profile_contact_email: "Correo general de contacto",
};

export function FieldErrorSummary({
  fields,
  fieldAnchor,
}: {
  fields: ApiFieldErrors | undefined;
  fieldAnchor?: string;
}) {
  if (!fields || Object.keys(fields).length === 0) {
    return null;
  }
  return (
    <div
      className="ay-alert-error"
      role="alert"
    >
      <p className="font-bold">Revisa los campos indicados:</p>
      <ul className="mt-2 list-disc space-y-1 pl-5">
        {Object.entries(fields).flatMap(([field, messages]) =>
          messages.map((message) => (
            <li key={`${field}-${message}`}>
              <a className="font-semibold underline" href={`#${fieldAnchor ?? field}`}>
                {fieldLabels[field] ?? field}: {message}
              </a>
            </li>
          )),
        )}
      </ul>
    </div>
  );
}
