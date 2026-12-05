import { Link, Navigate, NavLink, Outlet, useMatch } from "react-router-dom";

import { Brand } from "../components/ui/Brand";
import {
  ClipboardIcon,
  GlobeIcon,
  HomeIcon,
  LockIcon,
  LogoutIcon,
  PlusIcon,
  SearchIcon,
  UserIcon,
} from "../components/ui/Icons";
import { useSession } from "../features/auth/SessionContext";

const publicNavLink = ({ isActive }: { isActive: boolean }) =>
  `inline-flex min-h-10 items-center gap-2 rounded-xl px-2 py-2 text-xs font-bold sm:px-3 sm:text-sm ${
    isActive
      ? "bg-brand-50 text-brand-700"
      : "text-slate-600 hover:bg-slate-100 hover:text-slate-950"
  }`;

const advertiserNavLink = ({ isActive }: { isActive: boolean }) =>
  `flex min-h-12 min-w-0 flex-col items-center justify-center gap-1 rounded-xl px-1 py-2 text-center text-[11px] leading-tight font-bold sm:px-3 sm:text-xs lg:flex-row lg:justify-start lg:gap-3 lg:text-left lg:text-sm ${
    isActive
      ? "bg-brand-100 text-brand-900"
      : "text-slate-700 hover:bg-brand-50 hover:text-brand-900"
  }`;

const advertiserLinks = [
  { to: "/anunciante/panel", label: "Panel", icon: HomeIcon, end: true },
  { to: "/anunciante/anuncios", label: "Mis anuncios", icon: ClipboardIcon, end: false },
  { to: "/anunciante/anuncios/nuevo", label: "Crear anuncio", icon: PlusIcon, end: true },
  { to: "/anunciante/perfil", label: "Mi perfil", icon: UserIcon, end: true },
  { to: "/anuncios", label: "Vista pública", icon: GlobeIcon, end: true },
  { to: "/cerrar-sesion", label: "Cerrar sesión", icon: LogoutIcon, end: true },
];

export function PublicLayout() {
  const { advertiser } = useSession();
  if (advertiser?.can_review_payments) {
    return <Navigate replace to="/revision/pagos" />;
  }

  return (
    <div className="flex min-h-screen min-w-0 flex-col bg-canvas text-ink-950">
      <a className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-white focus:p-3" href="#contenido">
        Saltar al contenido
      </a>
      <header className="sticky top-0 z-40 border-b border-brand-950/12 bg-white/95 backdrop-blur">
        <nav
          aria-label="Navegación principal"
          className="ay-container flex min-h-16 items-center justify-between gap-2 py-2 sm:min-h-18"
        >
          <Brand />
          <div className="flex min-w-0 items-center gap-1 sm:gap-2">
            <div className="hidden sm:block">
              <NavLink className={publicNavLink} to="/anuncios">
                <SearchIcon className="size-4" />
                Explorar
              </NavLink>
            </div>
            {advertiser ? (
              <NavLink
                className="ay-button-primary !min-h-10 !px-3 sm:!px-4"
                to="/anunciante/panel"
              >
                <UserIcon className="size-4" />
                Mi panel
              </NavLink>
            ) : (
              <>
                <NavLink className={publicNavLink} to="/iniciar-sesion">
                  Iniciar sesión
                </NavLink>
                <NavLink
                  className="ay-button-primary min-h-10! px-2.5! text-xs! sm:px-4! sm:text-sm!"
                  to="/registro"
                >
                  <span className="hidden sm:inline">Crear cuenta</span>
                  <span className="sm:hidden">Registro</span>
                </NavLink>
              </>
            )}
          </div>
        </nav>
      </header>
      <main className="ay-container min-w-0 flex-1 py-5 sm:py-8" id="contenido" tabIndex={-1}>
        <Outlet />
      </main>
      <footer className="mt-auto border-t border-brand-950/12 bg-white">
        <div className="ay-container flex flex-col gap-3 py-7 text-sm text-slate-600 sm:flex-row sm:items-center sm:justify-between">
          <Brand compact />
          <p>El portal de anuncios locales en Perú.</p>
        </div>
      </footer>
    </div>
  );
}

export function AdvertiserLayout() {
  const { advertiser } = useSession();
  const isCreatingAd = useMatch("/anunciante/anuncios/nuevo") !== null;

  return (
    <div className="flex min-h-screen min-w-0 flex-col bg-canvas text-ink-950">
      <a className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-white focus:p-3" href="#contenido">
        Saltar al contenido
      </a>
      <header className="border-b border-brand-950/12 bg-white">
        <div className="ay-container flex min-h-16 items-center justify-between gap-3 py-2 sm:min-h-18">
          <Brand to="/anunciante/panel" />
          <div className="flex min-w-0 items-center gap-2.5">
            <p className="text-right text-xs font-bold text-brand-900 sm:text-sm">
              Área del anunciante
            </p>
            <span
              aria-hidden="true"
              className="grid size-8 shrink-0 place-items-center rounded-full bg-brand-100 text-sm font-extrabold text-brand-900 sm:size-9"
            >
              {advertiser?.email.charAt(0).toUpperCase()}
            </span>
          </div>
        </div>
      </header>
      <div className="ay-container grid flex-1 content-start items-start gap-5 py-4 sm:gap-6 sm:py-7 lg:grid-cols-[12.5rem_minmax(0,1fr)] lg:gap-8">
        <div className="ay-panel p-2 sm:p-3 lg:sticky lg:top-6">
          <p className="ay-eyebrow hidden px-3 pt-2 pb-3 lg:block">Área de trabajo</p>
          <nav
            aria-label="Navegación del anunciante"
            className="grid grid-cols-3 gap-1 sm:grid-cols-6 lg:grid-cols-1"
          >
            {advertiserLinks.map(({ to, label, icon: NavIcon, end }) => (
              <NavLink
                className={advertiserNavLink}
                end={end || isCreatingAd}
                key={to}
                to={to}
              >
                <NavIcon className="size-[18px] shrink-0" />
                {label}
              </NavLink>
            ))}
          </nav>
        </div>
        <main className="min-w-0" id="contenido" tabIndex={-1}>
          <Outlet />
        </main>
      </div>
      <footer className="border-t border-brand-950/12 bg-white">
        <div className="ay-container flex flex-wrap items-center justify-between gap-3 py-5 text-sm text-slate-600">
          <p>Área privada del anunciante</p>
          <Link className="ay-text-link text-sm" to="/anuncios">
            Ver portal público
          </Link>
        </div>
      </footer>
    </div>
  );
}

export function PaymentReviewerLayout() {
  return (
    <div className="flex min-h-screen min-w-0 flex-col bg-canvas text-ink-950">
      <a className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-white focus:p-3" href="#contenido">
        Saltar al contenido
      </a>
      <header className="border-b border-brand-950/12 bg-white">
        <div className="ay-container flex min-h-16 flex-wrap items-center justify-between gap-3 py-2 sm:min-h-18">
          <div className="flex items-center gap-4">
            <Brand to="/revision/pagos" />
            <span className="hidden items-center gap-1.5 rounded-full bg-brand-100 px-3 py-1.5 text-xs font-bold text-brand-900 sm:inline-flex">
              <LockIcon className="size-4" />
              Área de revisión
            </span>
          </div>
          <Link className="ay-button-secondary min-h-10 px-3 text-xs sm:text-sm" to="/cerrar-sesion">
            <LogoutIcon className="size-4" />
            Cerrar sesión
          </Link>
        </div>
      </header>
      <main className="ay-container min-w-0 flex-1 py-5 sm:py-8" id="contenido" tabIndex={-1}>
        <Outlet />
      </main>
    </div>
  );
}
