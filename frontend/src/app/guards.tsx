import { Link, Navigate, Outlet, useLocation } from "react-router-dom";

import { Brand } from "../components/ui/Brand";
import { useSession } from "../features/auth/SessionContext";

function SessionLoading() {
  return (
    <main className="grid min-h-screen place-items-center bg-slate-100 p-4">
      <div className="ay-panel w-full max-w-sm p-8 text-center">
        <div className="flex justify-center">
          <Brand compact />
        </div>
        <span
          aria-hidden="true"
          className="mx-auto mt-7 block size-7 animate-spin rounded-full border-2 border-brand-200 border-t-brand-600"
        />
        <p className="mt-4 text-sm font-semibold text-slate-600" role="status">
          Comprobando sesión…
        </p>
      </div>
    </main>
  );
}

export function RequireSession() {
  const { advertiser, initializationError, isLoading } = useSession();
  const location = useLocation();

  if (isLoading) {
    return <SessionLoading />;
  }
  if (initializationError) {
    return (
      <main className="grid min-h-screen place-items-center bg-slate-100 p-4">
        <div className="ay-panel w-full max-w-lg p-6">
          <p className="ay-alert-error" role="alert">
            {initializationError}
          </p>
        </div>
      </main>
    );
  }
  if (!advertiser) {
    return (
      <Navigate
        replace
        state={{ from: `${location.pathname}${location.search}` }}
        to="/iniciar-sesion"
      />
    );
  }
  return <Outlet />;
}

export function RequireAdvertiser() {
  const { advertiser } = useSession();
  return advertiser?.can_review_payments ? <Navigate replace to="/revision/pagos" /> : <Outlet />;
}

export function PublicOnlyRoute() {
  const { advertiser, isLoading } = useSession();
  if (isLoading) {
    return <SessionLoading />;
  }
  return advertiser ? (
    <Navigate replace to={advertiser.can_review_payments ? "/revision/pagos" : "/anunciante/panel"} />
  ) : (
    <Outlet />
  );
}

export function RequirePaymentReviewer() {
  const { advertiser } = useSession();
  if (!advertiser?.can_review_payments) {
    return (
      <main className="ay-container py-8">
        <div className="ay-panel mx-auto max-w-xl p-5">
          <p className="ay-alert-error" role="alert">No tienes permiso para revisar pagos.</p>
          <Link className="ay-text-link mt-4 min-h-10" to="/anunciante/panel">Volver a mi panel</Link>
        </div>
      </main>
    );
  }
  return <Outlet />;
}
