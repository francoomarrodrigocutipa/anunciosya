import { apiRequest } from "../../lib/api/client";
import type {
  ActivationResult,
  CreateAdInput,
  ExpirationSummary,
  LocationOption,
  PaymentSimulation,
  PrivateAd,
  PrivateAdList,
  ProvinceOption,
  UpdateAdInput,
} from "./types";

export const advertiserAdsApi = {
  expirationSummary(): Promise<ExpirationSummary> {
    return apiRequest<ExpirationSummary>("/advertiser/ads/expiration-summary");
  },

  list(page = 1): Promise<PrivateAdList> {
    const query = page === 1 ? "" : `?page=${page}`;
    return apiRequest<PrivateAdList>(`/advertiser/ads${query}`);
  },

  create(payload: CreateAdInput): Promise<PrivateAd> {
    return apiRequest<PrivateAd>("/advertiser/ads", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  get(adId: string): Promise<PrivateAd> {
    return apiRequest<PrivateAd>(`/advertiser/ads/${adId}`);
  },

  update(adId: string, payload: UpdateAdInput): Promise<PrivateAd> {
    return apiRequest<PrivateAd>(`/advertiser/ads/${adId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  delete(adId: string): Promise<void> {
    return apiRequest<void>(`/advertiser/ads/${adId}`, {
      method: "DELETE",
    });
  },

  withdraw(adId: string): Promise<PrivateAd> {
    return apiRequest<PrivateAd>(`/advertiser/ads/${adId}/withdraw`, {
      method: "POST",
    });
  },

  beginPaymentSimulation(adId: string): Promise<PaymentSimulation> {
    return apiRequest<PaymentSimulation>(
      `/advertiser/ads/${adId}/payment-simulations`,
      { method: "POST" },
    );
  },

  confirmPaymentSimulation(
    adId: string,
    paymentId: string,
  ): Promise<ActivationResult> {
    return apiRequest<ActivationResult>(
      `/advertiser/ads/${adId}/payment-simulations/${paymentId}/confirm`,
      { method: "POST" },
    );
  },

  cancelPaymentSimulation(
    adId: string,
    paymentId: string,
  ): Promise<PaymentSimulation> {
    return apiRequest<PaymentSimulation>(
      `/advertiser/ads/${adId}/payment-simulations/${paymentId}/cancel`,
      { method: "POST" },
    );
  },
};

export const locationsApi = {
  departments(): Promise<LocationOption[]> {
    return apiRequest<LocationOption[]>("/locations/departments");
  },

  provinces(departmentId: string): Promise<ProvinceOption[]> {
    return apiRequest<ProvinceOption[]>(
      `/locations/departments/${departmentId}/provinces`,
    );
  },
};
