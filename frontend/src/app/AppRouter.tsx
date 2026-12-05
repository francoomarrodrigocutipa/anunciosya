import { Link, Navigate, Route, Routes } from "react-router-dom";

import { SearchIcon } from "../components/ui/Icons";
import { AdvertiserDashboardPage } from "../features/advertiser/AdvertiserDashboardPage";
import { AdvertiserProfilePage } from "../features/advertiser/AdvertiserProfilePage";
import { CreateAdPage } from "../features/advertiser/CreateAdPage";
import { EditAdPage } from "../features/advertiser/EditAdPage";
import { MyAdsPage } from "../features/advertiser/MyAdsPage";
import { PaymentReceiptPage } from "../features/advertiser/PaymentReceiptPage";
import { AdDetailPage } from "../features/ad-detail/AdDetailPage";
import { LoginPage } from "../features/auth/LoginPage";
import { LogoutPage } from "../features/auth/LogoutPage";
import { RegisterPage } from "../features/auth/RegisterPage";
import { PaymentReviewDetailPage } from "../features/payments/PaymentReviewDetailPage";
import { PaymentReviewsPage } from "../features/payments/PaymentReviewsPage";
import { SearchPage } from "../features/search/SearchPage";
import { PublicOnlyRoute, RequireAdvertiser, RequirePaymentReviewer, RequireSession } from "./guards";
import { AdvertiserLayout, PaymentReviewerLayout, PublicLayout } from "./layouts";

function NotFoundPage() {
  return (
    <section className="ay-page-header mx-auto max-w-2xl px-6 py-12 text-center sm:py-14">
      <span className="ay-icon-tile mx-auto size-14">
        <SearchIcon className="size-6" />
      </span>
      <h1 className="mt-5 text-3xl font-bold">Página no encontrada</h1>
      <p className="mt-3 text-slate-700">
        La dirección solicitada no está disponible.
      </p>
      <Link className="ay-button-primary mt-5" to="/anuncios">Explorar anuncios</Link>
    </section>
  );
}

export function AppRouter() {
  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route element={<Navigate replace to="/anuncios" />} index />
        <Route element={<SearchPage />} path="anuncios" />
        <Route element={<AdDetailPage />} path="anuncios/:id" />
        <Route element={<PublicOnlyRoute />}>
          <Route element={<RegisterPage />} path="registro" />
          <Route element={<LoginPage />} path="iniciar-sesion" />
        </Route>
        <Route element={<NotFoundPage />} path="*" />
      </Route>
      <Route element={<LogoutPage />} path="cerrar-sesion" />
      <Route element={<RequireSession />}>
        <Route element={<RequireAdvertiser />}>
          <Route element={<AdvertiserLayout />}>
            <Route element={<AdvertiserDashboardPage />} path="anunciante/panel" />
            <Route element={<AdvertiserProfilePage />} path="anunciante/perfil" />
            <Route element={<MyAdsPage />} path="anunciante/anuncios" />
            <Route element={<CreateAdPage />} path="anunciante/anuncios/nuevo" />
            <Route element={<EditAdPage />} path="anunciante/anuncios/:id/editar" />
            <Route element={<PaymentReceiptPage />} path="anunciante/anuncios/:id/activar" />
          </Route>
        </Route>
        <Route element={<RequirePaymentReviewer />}>
          <Route element={<PaymentReviewerLayout />}>
            <Route element={<PaymentReviewsPage />} path="revision/pagos" />
            <Route element={<PaymentReviewDetailPage />} path="revision/pagos/:id" />
          </Route>
        </Route>
      </Route>
    </Routes>
  );
}
