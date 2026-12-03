import { apiRequest } from "../../lib/api/client";
import type { PublicAdDetail } from "./types";

export const publicAdDetailApi = {
  get(adId: string): Promise<PublicAdDetail> {
    return apiRequest<PublicAdDetail>(`/ads/${adId}`);
  },
};
