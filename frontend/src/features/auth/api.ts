import { apiRequest } from "../../lib/api/client";
import type { Advertiser, Credentials, GoogleAction } from "./types";

export const authApi = {
  register(credentials: Credentials): Promise<Advertiser> {
    return apiRequest<Advertiser>("/auth/register", {
      method: "POST",
      body: JSON.stringify(credentials),
    });
  },

  login(credentials: Credentials): Promise<Advertiser> {
    return apiRequest<Advertiser>("/auth/login", {
      method: "POST",
      body: JSON.stringify(credentials),
    });
  },

  me(): Promise<Advertiser> {
    return apiRequest<Advertiser>("/auth/me");
  },

  logout(): Promise<void> {
    return apiRequest<void>("/auth/logout", { method: "POST" });
  },

  googleStatus(signal: AbortSignal): Promise<{ enabled: boolean }> {
    return apiRequest("/auth/google/status", { signal, cache: "no-store" });
  },

  startGoogle(action: GoogleAction): Promise<{ authorization_url: string }> {
    return apiRequest("/auth/google/start", {
      method: "POST",
      body: JSON.stringify({ action }),
    });
  },
};
