import { Link } from "react-router-dom";

import { LogoMark } from "./LogoMark";

export function Brand({
  compact = false,
  inverse = false,
  to = "/anuncios",
}: {
  compact?: boolean;
  inverse?: boolean;
  to?: string;
}) {
  return (
    <Link
      className="inline-flex min-w-0 items-center gap-2.5 rounded-lg focus-visible:outline-none"
      to={to}
    >
      <LogoMark
        aria-hidden="true"
        className={`${compact ? "h-10" : "h-12"} w-auto shrink-0`}
      />
      <span className="min-w-0">
        <span
          className={`block text-lg leading-none font-extrabold tracking-[-0.04em] ${
            inverse ? "text-white" : "text-slate-950"
          }`}
        >
          Anuncios<span className={inverse ? "text-brand-200" : "text-brand-600"}>Ya</span>
        </span>
        {!compact && (
          <span
            className={`mt-1 hidden text-[10px] leading-none font-semibold tracking-[0.12em] uppercase sm:block ${
              inverse ? "text-slate-300" : "text-slate-500"
            }`}
          >
            Conexiones regionales
          </span>
        )}
      </span>
    </Link>
  );
}
