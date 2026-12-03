import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";

import {
  CheckCircleIcon,
  ClipboardIcon,
  PlusIcon,
} from "../../components/ui/Icons";
import { LoadingState } from "../../components/ui/LoadingState";
import { ApiError } from "../../lib/api/types";
import { advertiserAdsApi } from "./api";
import { DeleteAdDialog } from "./DeleteAdDialog";
import { MyAdList } from "./MyAdList";
import type { PrivateAd, PrivateAdList } from "./types";
import { WithdrawAdDialog } from "./WithdrawAdDialog";

interface MyAdsLocationState {
  createdDraft?: boolean;
  published?: boolean;
  paymentCancelled?: boolean;
  updated?: boolean;
}

export function MyAdsPage() {
  const location = useLocation();
  const state = (location.state ?? {}) as MyAdsLocationState;
  const [result, setResult] = useState<PrivateAdList | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedAd, setSelectedAd] = useState<PrivateAd | null>(null);
  const [withdrawalAd, setWithdrawalAd] = useState<PrivateAd | null>(null);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [withdrawalError, setWithdrawalError] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isWithdrawing, setIsWithdrawing] = useState(false);
  const [deleteNotice, setDeleteNotice] = useState<{
    kind: "success" | "error";
    message: string;
  } | null>(null);

  useEffect(() => {
    let active = true;
    advertiserAdsApi
      .list()
      .then((response) => {
        if (active) {
          setResult(response);
        }
      })
      .catch(() => {
        if (active) {
          setError("No fue posible cargar tus anuncios. Inténtalo nuevamente.");
        }
      });
    return () => {
      active = false;
    };
  }, []);

  const removeFromList = (adId: string) => {
    setResult((current) => {
      if (!current || !current.items.some((ad) => ad.id === adId)) {
        return current;
      }
      const totalItems = Math.max(0, current.total_items - 1);
      return {
        ...current,
        items: current.items.filter((ad) => ad.id !== adId),
        total_items: totalItems,
        total_pages: totalItems
          ? Math.ceil(totalItems / current.page_size)
          : 0,
      };
    });
  };

  const openDeleteDialog = (ad: PrivateAd) => {
    if (ad.status !== "DRAFT") {
      return;
    }
    setDeleteNotice(null);
    setDeleteError(null);
    setSelectedAd(ad);
  };

  const openWithdrawalDialog = (ad: PrivateAd) => {
    if (ad.status !== "PUBLIC" || ad.expiry_status === "EXPIRED") {
      return;
    }
    setDeleteNotice(null);
    setWithdrawalError(null);
    setWithdrawalAd(ad);
  };

  const closeDeleteDialog = () => {
    if (!isDeleting) {
      setSelectedAd(null);
      setDeleteError(null);
    }
  };

  const confirmDelete = async () => {
    if (!selectedAd || selectedAd.status !== "DRAFT" || isDeleting) {
      return;
    }

    const adId = selectedAd.id;
    setIsDeleting(true);
    setDeleteError(null);
    setDeleteNotice(null);
    try {
      await advertiserAdsApi.delete(adId);
      removeFromList(adId);
      setSelectedAd(null);
      setDeleteNotice({
        kind: "success",
        message: "El anuncio se eliminó correctamente.",
      });
    } catch (requestError) {
      if (requestError instanceof ApiError && requestError.status === 404) {
        removeFromList(adId);
        setSelectedAd(null);
        setDeleteNotice({ kind: "error", message: requestError.message });
      } else if (
        requestError instanceof ApiError &&
        requestError.status === 409
      ) {
        setSelectedAd(null);
        setDeleteNotice({ kind: "error", message: requestError.message });
        try {
          setResult(await advertiserAdsApi.list(result?.page ?? 1));
        } catch {
          setDeleteNotice({
            kind: "error",
            message:
              "El anuncio cambió y no fue posible actualizar la lista. Inténtalo nuevamente.",
          });
        }
      } else {
        setDeleteError(
          requestError instanceof ApiError
            ? requestError.message
            : "No fue posible eliminar el anuncio. Inténtalo nuevamente.",
        );
      }
    } finally {
      setIsDeleting(false);
    }
  };

  const closeWithdrawalDialog = () => {
    if (!isWithdrawing) {
      setWithdrawalAd(null);
      setWithdrawalError(null);
    }
  };

  const confirmWithdrawal = async () => {
    if (
      !withdrawalAd ||
      withdrawalAd.status !== "PUBLIC" ||
      withdrawalAd.expiry_status === "EXPIRED" ||
      isWithdrawing
    ) {
      return;
    }

    setIsWithdrawing(true);
    setWithdrawalError(null);
    setDeleteNotice(null);
    try {
      const withdrawn = await advertiserAdsApi.withdraw(withdrawalAd.id);
      setResult((current) =>
        current
          ? {
              ...current,
              items: current.items.map((ad) =>
                ad.id === withdrawn.id ? withdrawn : ad,
              ),
            }
          : current,
      );
      setWithdrawalAd(null);
      setDeleteNotice({
        kind: "success",
        message: "La publicación se retiró y permanece en tu historial.",
      });
    } catch (requestError) {
      if (
        requestError instanceof ApiError &&
        [404, 409].includes(requestError.status)
      ) {
        setWithdrawalAd(null);
        setDeleteNotice({ kind: "error", message: requestError.message });
        try {
          setResult(await advertiserAdsApi.list(result?.page ?? 1));
        } catch {
          setDeleteNotice({
            kind: "error",
            message:
              "El anuncio cambió y no fue posible actualizar la lista. Inténtalo nuevamente.",
          });
        }
      } else {
        setWithdrawalError(
          requestError instanceof ApiError
            ? requestError.message
            : "No fue posible retirar la publicación. Inténtalo nuevamente.",
        );
      }
    } finally {
      setIsWithdrawing(false);
    }
  };

  return (
    <section aria-labelledby="my-ads-title" className="min-w-0">
      <div className="flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="ay-eyebrow">
            Área privada
          </p>
          <h1 className="ay-heading mt-2" id="my-ads-title">
            Mis anuncios
          </h1>
          <p className="mt-3 max-w-xl text-slate-600">
            Revisa tus borradores, días de vigencia, anuncios vencidos y retiros
            administrativos.
          </p>
        </div>
        <Link
          className="ay-button-primary w-full sm:w-auto"
          to="/anunciante/anuncios/nuevo"
        >
          <PlusIcon className="size-4" />
          Crear anuncio
        </Link>
      </div>

      {state.createdDraft && (
        <div className="ay-alert-success mt-6 flex items-center gap-3" role="status">
          <CheckCircleIcon className="size-5 shrink-0 text-emerald-700" />
          <span>El anuncio se guardó como borrador.</span>
        </div>
      )}
      {state.published && (
        <div className="ay-alert-success mt-6 flex items-center gap-3" role="status">
          <CheckCircleIcon className="size-5 shrink-0 text-emerald-700" />
          <span>El anuncio se publicó correctamente.</span>
        </div>
      )}
      {state.paymentCancelled && (
        <div className="ay-alert-success mt-6 flex items-center gap-3" role="status">
          <CheckCircleIcon className="size-5 shrink-0 text-emerald-700" />
          <span>La simulación se canceló. El anuncio continúa como borrador.</span>
        </div>
      )}
      {state.updated && (
        <div className="ay-alert-success mt-6 flex items-center gap-3" role="status">
          <CheckCircleIcon className="size-5 shrink-0 text-emerald-700" />
          <span>El anuncio se actualizó correctamente.</span>
        </div>
      )}
      {deleteNotice && (
        <div
          className={
            deleteNotice.kind === "success"
              ? "ay-alert-success mt-6 flex items-center gap-3"
              : "ay-alert-error mt-6"
          }
          role={deleteNotice.kind === "success" ? "status" : "alert"}
        >
          {deleteNotice.kind === "success" && (
            <CheckCircleIcon className="size-5 shrink-0 text-emerald-700" />
          )}
          <span>{deleteNotice.message}</span>
        </div>
      )}
      {error && (
        <p className="ay-alert-error mt-6" role="alert">
          {error}
        </p>
      )}
      {!result && !error && (
        <div className="mt-8">
          <LoadingState message="Cargando tus anuncios…" />
        </div>
      )}
      {result?.items.length ? (
        <div className="mt-8">
          <MyAdList
            ads={result.items}
            onDelete={openDeleteDialog}
            onWithdraw={openWithdrawalDialog}
          />
        </div>
      ) : null}
      {result && result.items.length === 0 && (
        <div className="ay-panel mt-8 px-6 py-12 text-center">
          <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-slate-100 text-slate-500">
            <ClipboardIcon className="size-6" />
          </span>
          <h2 className="mt-5 text-xl font-bold">Todavía no has creado anuncios.</h2>
          <p className="mt-2 text-slate-600">
            Crea tu primer borrador y publícalo cuando esté listo.
          </p>
          <Link
            className="ay-button-primary mt-6"
            to="/anunciante/anuncios/nuevo"
          >
            <PlusIcon className="size-4" />
            Crear mi primer anuncio
          </Link>
        </div>
      )}
      {selectedAd && (
        <DeleteAdDialog
          ad={selectedAd}
          error={deleteError}
          isSubmitting={isDeleting}
          onCancel={closeDeleteDialog}
          onConfirm={confirmDelete}
        />
      )}
      {withdrawalAd && (
        <WithdrawAdDialog
          ad={withdrawalAd}
          error={withdrawalError}
          isSubmitting={isWithdrawing}
          onCancel={closeWithdrawalDialog}
          onConfirm={confirmWithdrawal}
        />
      )}
    </section>
  );
}
