import { Link } from "react-router-dom";

import { LogoMark } from "./LogoMark";

export function Brand({
  compact = false,
  to = "/anuncios",
}: {
  compact?: boolean;
  to?: string;
}) {
  return (
    <Link
      className="inline-flex shrink-0 items-center gap-2 rounded-lg sm:gap-2.5"
      to={to}
    >
      <LogoMark
        aria-hidden="true"
        className={`${compact ? "h-8" : "h-8 sm:h-10"} w-auto shrink-0`}
      />
      <span className="min-w-0">
        <span
          className="block text-base leading-none font-extrabold tracking-[-0.045em] text-ink-950 sm:text-xl"
        >
          Anuncios<span className="text-brand-600">Ya</span>
        </span>
        {!compact && (
          <span
            className="mt-1 hidden text-[10px] leading-none font-semibold tracking-[0.12em] text-slate-600 uppercase sm:block"
          >
            Anuncios locales
          </span>
        )}
      </span>
    </Link>
  );
}
