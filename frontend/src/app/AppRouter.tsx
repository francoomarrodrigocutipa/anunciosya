import { Navigate, Route, Routes } from "react-router-dom";

import { SearchIcon } from "../components/ui/Icons";
import { AdminAdDetailPage } from "../features/admin/AdminAdDetailPage";
import { AdminAdsPage } from "../features/admin/AdminAdsPage";
import { AdvertiserDashboardPage } from "../features/advertiser/AdvertiserDashboardPage";
import { AdvertiserProfilePage } from "../features/advertiser/AdvertiserProfilePage";
import { CreateAdPage } from "../features/advertiser/CreateAdPage";
import { EditAdPage } from "../features/advertiser/EditAdPage";
import { MyAdsPage } from "../features/advertiser/MyAdsPage";
import { PaymentSimulationPage } from "../features/advertiser/PaymentSimulationPage";
import { AdDetailPage } from "../features/ad-detail/AdDetailPage";
import { LoginPage } from "../features/auth/LoginPage";
import { LogoutPage } from "../features/auth/LogoutPage";
import { RegisterPage } from "../features/auth/RegisterPage";
import { SearchPage } from "../features/search/SearchPage";
import {
  PublicOnlyRoute,
  RequireAdministrator,
  RequireAdvertiser,
} from "./guards";
import { AdminLayout, AdvertiserLayout, PublicLayout } from "./layouts";

function NotFoundPage() {
  return (
    <section className="ay-panel mx-auto max-w-2xl px-6 py-12 text-center">
      <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-slate-100 text-slate-500">
        <SearchIcon className="size-6" />
      </span>
      <h1 className="mt-5 text-3xl font-bold">Página no encontrada</h1>
      <p className="mt-3 text-slate-700">
        La dirección solicitada no está disponible.
      </p>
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
        <Route element={<LogoutPage />} path="cerrar-sesion" />
        <Route element={<PublicOnlyRoute />}>
          <Route element={<RegisterPage />} path="registro" />
          <Route element={<LoginPage />} path="iniciar-sesion" />
        </Route>
        <Route element={<NotFoundPage />} path="*" />
      </Route>
      <Route element={<RequireAdvertiser />}>
        <Route element={<AdvertiserLayout />}>
          <Route element={<AdvertiserDashboardPage />} path="anunciante/panel" />
          <Route element={<AdvertiserProfilePage />} path="anunciante/perfil" />
          <Route element={<MyAdsPage />} path="anunciante/anuncios" />
          <Route
            element={<CreateAdPage />}
            path="anunciante/anuncios/nuevo"
          />
          <Route
            element={<EditAdPage />}
            path="anunciante/anuncios/:id/editar"
          />
          <Route
            element={<PaymentSimulationPage />}
            path="anunciante/anuncios/:id/activar"
          />
        </Route>
      </Route>
      <Route element={<RequireAdministrator />}>
        <Route element={<AdminLayout />}>
          <Route element={<AdminAdsPage />} path="admin/anuncios" />
          <Route
            element={<AdminAdDetailPage />}
            path="admin/anuncios/:id"
          />
        </Route>
      </Route>
    </Routes>
  );
}
