import { apiRequest, apiUrl } from "../../lib/api/client";
import type {
  CreateAdInput,
  ExpirationSummary,
  LocationOption,
  PrivateAd,
  PrivateAdList,
  ProvinceOption,
  ReceiptPayment,
  UpdateAdInput,
} from "./types";

function receiptPath(adId: string): string {
  return `/advertiser/ads/${adId}/payment-receipt`;
}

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

  receiptPayment(adId: string): Promise<ReceiptPayment> {
    return apiRequest<ReceiptPayment>(receiptPath(adId));
  },

  submitReceipt(
    adId: string,
    payload: { expected_updated_at: string; operation_reference: string; image_base64: string },
  ): Promise<ReceiptPayment> {
    return apiRequest<ReceiptPayment>(receiptPath(adId), {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  receiptImageUrl(adId: string, receiptId: string): string {
    return apiUrl(`${receiptPath(adId)}/image?receipt_id=${encodeURIComponent(receiptId)}`);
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
