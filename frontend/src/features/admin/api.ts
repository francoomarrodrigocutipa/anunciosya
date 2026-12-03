import { apiRequest } from "../../lib/api/client";
import type { AdminAd, AdminAdFilters, AdminAdList } from "./types";

export const adminAdsApi = {
  list(filters: AdminAdFilters, page = 1): Promise<AdminAdList> {
    const query = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value) {
        query.set(key, value);
      }
    });
    if (page > 1) {
      query.set("page", String(page));
    }
    const suffix = query.size ? `?${query.toString()}` : "";
    return apiRequest<AdminAdList>(`/admin/ads${suffix}`);
  },

  get(adId: string): Promise<AdminAd> {
    return apiRequest<AdminAd>(`/admin/ads/${adId}`);
  },

  retire(adId: string, reason: string): Promise<AdminAd> {
    return apiRequest<AdminAd>(`/admin/ads/${adId}/retire`, {
      method: "POST",
      body: JSON.stringify({ reason }),
    });
  },
};
