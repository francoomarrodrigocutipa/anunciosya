import { LogoMark } from "../../components/ui/LogoMark";

export function LocalMarketArt() {
  return (
    <div aria-hidden="true" className="relative hidden h-60 w-full max-w-120 select-none md:grid md:place-items-center">
      <svg
        className="pointer-events-none absolute inset-0 size-full"
        fill="none"
        viewBox="0 0 460 256"
      >
        <path
          d="M4 213 78 181l62 15 63-35 39-68 70-18 48-41 96 26M13 138l95-25 31 14 73-21 46-74 67-17M124 250l16-54-1-69 25-64 54-40M221 247l53-31 48-64 33-6 87-54M295 249l26-51 65-12 74 16M361 34l-6 112 31 40-12 67M78 181l-16-59 37-76 73-23"
          stroke="#7dd8b5"
          strokeOpacity=".25"
          strokeWidth="2"
        />
        <circle cx="78" cy="181" r="5" fill="#def28d" opacity=".65" />
        <circle cx="360" cy="34" r="5" fill="#def28d" opacity=".65" />
      </svg>
      <LogoMark
        className="relative max-h-56 w-[72%] drop-shadow-xl drop-shadow-brand-950/55"
        height={540}
        src="/anunciosya-logo-hero.svg"
        width={640}
      />
    </div>
  );
}
