import { apiRequest } from "../../lib/api/client";
import type {
  AdvertiserProfile,
  AdvertiserProfileUpdate,
} from "./profile-types";

export const profileApi = {
  get(): Promise<AdvertiserProfile> {
    return apiRequest<AdvertiserProfile>("/advertiser/profile");
  },

  update(payload: AdvertiserProfileUpdate): Promise<AdvertiserProfile> {
    return apiRequest<AdvertiserProfile>("/advertiser/profile", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },
};
