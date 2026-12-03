import { Link, NavLink, Outlet } from "react-router-dom";

import { Brand } from "../components/ui/Brand";
import {
  ClipboardIcon,
  GlobeIcon,
  HomeIcon,
  LogoutIcon,
  PlusIcon,
  SearchIcon,
  UserIcon,
} from "../components/ui/Icons";
import { useSession } from "../features/auth/SessionContext";

const publicNavLink = ({ isActive }: { isActive: boolean }) =>
  `inline-flex min-h-10 items-center gap-2 rounded-xl px-3 py-2 text-sm font-bold focus-visible:outline-none ${
    isActive
      ? "bg-brand-50 text-brand-700"
      : "text-slate-600 hover:bg-slate-100 hover:text-slate-950"
  }`;

const advertiserNavLink = ({ isActive }: { isActive: boolean }) =>
  `inline-flex min-h-10 shrink-0 items-center gap-2 rounded-xl px-3 py-2 text-sm font-bold focus-visible:outline-none ${
    isActive
      ? "bg-white text-brand-700 shadow-sm"
      : "text-slate-300 hover:bg-white/10 hover:text-white"
  }`;

export function PublicLayout() {
  const { advertiser } = useSession();

  return (
    <div className="flex min-h-screen min-w-0 flex-col bg-[#f6f7fb] text-slate-950">
      <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/95 backdrop-blur">
        <nav
          aria-label="Navegación principal"
          className="ay-container flex min-h-18 items-center justify-between gap-3 py-3"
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
                to={
                  advertiser.role === "ADMIN"
                    ? "/admin/anuncios"
                    : "/anunciante/panel"
                }
              >
                <UserIcon className="size-4" />
                {advertiser.role === "ADMIN" ? "Administración" : "Mi panel"}
              </NavLink>
            ) : (
              <>
                <NavLink className={publicNavLink} to="/iniciar-sesion">
                  Iniciar sesión
                </NavLink>
                <NavLink
                  className="ay-button-primary !min-h-10 !px-3 sm:!px-4"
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
      <main className="ay-container min-w-0 flex-1 py-6 sm:py-10">
        <Outlet />
      </main>
      <footer className="mt-auto border-t border-slate-200 bg-white">
        <div className="ay-container flex flex-col gap-3 py-7 text-sm text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <Brand compact />
          <p>Oportunidades regionales, simples y accesibles.</p>
        </div>
      </footer>
    </div>
  );
}

export function AdvertiserLayout() {
  const { advertiser } = useSession();

  return (
    <div className="min-h-screen min-w-0 bg-slate-100 text-slate-950">
      <header className="bg-slate-950 text-white shadow-lg shadow-slate-950/10">
        <div className="ay-container">
          <div className="flex min-h-18 items-center justify-between gap-4 py-3">
            <Brand inverse to="/anunciante/panel" />
            <div className="flex min-w-0 items-center gap-3">
              <div className="hidden min-w-0 text-right sm:block">
                <p className="text-[10px] font-bold tracking-[0.14em] text-brand-200 uppercase">
                  Cuenta anunciante
                </p>
                <p className="max-w-52 truncate text-sm font-semibold text-white">
                  {advertiser?.email}
                </p>
              </div>
              <span
                aria-hidden="true"
                className="grid size-9 shrink-0 place-items-center rounded-full bg-brand-500 text-sm font-extrabold text-white ring-2 ring-white/15"
              >
                {advertiser?.email.charAt(0).toUpperCase()}
              </span>
            </div>
          </div>
          <nav
            aria-label="Navegación del anunciante"
            className="-mx-1 flex min-w-0 gap-1 overflow-x-auto border-t border-white/10 py-2"
          >
            <NavLink className={advertiserNavLink} end to="/anunciante/panel">
              <HomeIcon className="size-4" />
              Panel
            </NavLink>
            <NavLink className={advertiserNavLink} to="/anunciante/perfil">
              <UserIcon className="size-4" />
              Mi perfil
            </NavLink>
            <NavLink className={advertiserNavLink} to="/anunciante/anuncios">
              <ClipboardIcon className="size-4" />
              Mis anuncios
            </NavLink>
            <NavLink
              className={advertiserNavLink}
              to="/anunciante/anuncios/nuevo"
            >
              <PlusIcon className="size-4" />
              Crear anuncio
            </NavLink>
            <NavLink className={advertiserNavLink} to="/anuncios">
              <GlobeIcon className="size-4" />
              Vista pública
            </NavLink>
            <NavLink className={advertiserNavLink} to="/cerrar-sesion">
              <LogoutIcon className="size-4" />
              Cerrar sesión
            </NavLink>
          </nav>
        </div>
      </header>
      <main className="ay-container min-w-0 py-7 sm:py-10">
        <Outlet />
      </main>
      <footer className="border-t border-slate-200 bg-white">
        <div className="ay-container flex items-center justify-between gap-4 py-6 text-sm text-slate-500">
          <p>Área privada del anunciante</p>
          <Link className="ay-text-link text-sm" to="/anuncios">
            Ver portal público
          </Link>
        </div>
      </footer>
    </div>
  );
}

export function AdminLayout() {
  const { advertiser } = useSession();

  return (
    <div className="min-h-screen min-w-0 bg-slate-100 text-slate-950">
      <header className="bg-slate-950 text-white shadow-lg shadow-slate-950/10">
        <div className="ay-container">
          <div className="flex min-h-18 items-center justify-between gap-4 py-3">
            <Brand inverse to="/admin/anuncios" />
            <div className="min-w-0 text-right">
              <p className="text-[10px] font-bold tracking-[0.14em] text-brand-200 uppercase">
                Administración
              </p>
              <p className="max-w-52 truncate text-sm font-semibold">
                {advertiser?.email}
              </p>
            </div>
          </div>
          <nav
            aria-label="Navegación administrativa"
            className="-mx-1 flex min-w-0 gap-1 overflow-x-auto border-t border-white/10 py-2"
          >
            <NavLink className={advertiserNavLink} to="/admin/anuncios">
              <ClipboardIcon className="size-4" />
              Anuncios
            </NavLink>
            <NavLink className={advertiserNavLink} to="/anuncios">
              <GlobeIcon className="size-4" />
              Vista pública
            </NavLink>
            <NavLink className={advertiserNavLink} to="/cerrar-sesion">
              <LogoutIcon className="size-4" />
              Cerrar sesión
            </NavLink>
          </nav>
        </div>
      </header>
      <main className="ay-container min-w-0 py-7 sm:py-10">
        <Outlet />
      </main>
      <footer className="border-t border-slate-200 bg-white">
        <div className="ay-container py-6 text-sm text-slate-500">
          Panel exclusivo para administradores
        </div>
      </footer>
    </div>
  );
}
