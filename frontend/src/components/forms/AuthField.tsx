import { useState, type ReactNode } from "react";

import { LockIcon, MailIcon } from "../ui/Icons";

interface AuthFieldProps {
  id: string;
  label: string;
  type: "email" | "password";
  autoComplete: string;
  value: string;
  error?: string;
  description?: ReactNode;
  canShowPassword?: boolean;
  onChange: (value: string) => void;
}

export function AuthField({
  id,
  label,
  type,
  autoComplete,
  value,
  error,
  description,
  canShowPassword = false,
  onChange,
}: AuthFieldProps) {
  const [showPassword, setShowPassword] = useState(false);
  const descriptionId = description ? `${id}-description` : undefined;
  const errorId = error ? `${id}-error` : undefined;
  const describedBy = [descriptionId, errorId].filter(Boolean).join(" ") || undefined;

  return (
    <div>
      <label className="ay-label" htmlFor={id}>
        {label}
      </label>
      <div className="relative">
        {type === "email" ? (
          <MailIcon className="pointer-events-none absolute top-1/2 left-3.5 size-5 -translate-y-1/2 text-slate-400" />
        ) : (
          <LockIcon className="pointer-events-none absolute top-1/2 left-3.5 size-5 -translate-y-1/2 text-slate-400" />
        )}
        <input
          aria-describedby={describedBy}
          aria-invalid={Boolean(error)}
          autoComplete={autoComplete}
          className={`ay-input pl-11 ${canShowPassword ? "pr-24" : ""} ${error ? "ay-input-error" : ""}`}
          id={id}
          name={id}
          onChange={(event) => onChange(event.target.value)}
          required
          type={showPassword ? "text" : type}
          value={value}
        />
        {canShowPassword && (
          <button
            aria-controls={id}
            aria-label={showPassword ? "Ocultar contraseña" : "Mostrar contraseña"}
            className="ay-text-link absolute inset-y-0 right-3 px-1 text-sm"
            onClick={() => setShowPassword(!showPassword)}
            type="button"
          >
            {showPassword ? "Ocultar" : "Mostrar"}
          </button>
        )}
      </div>
      {description && (
        <div className="mt-2 text-sm text-slate-600" id={descriptionId}>
          {description}
        </div>
      )}
      {error && (
        <p className="mt-1.5 text-sm font-semibold text-red-700" id={errorId}>
          {error}
        </p>
      )}
    </div>
  );
}
