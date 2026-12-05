import { apiRequest } from "../../lib/api/client";
import type {
  DepartmentOption,
  ProvinceOption,
  PublicAdSearchResult,
  SearchFilters,
} from "./types";

export const publicAdsApi = {
  search(filters: SearchFilters, page: number): Promise<PublicAdSearchResult> {
    const params = new URLSearchParams();
    if (filters.q) {
      params.set("q", filters.q);
    }
    if (filters.department_id) {
      params.set("department_id", filters.department_id);
    }
    if (filters.province_id) {
      params.set("province_id", filters.province_id);
    }
    if (filters.category) {
      params.set("category", filters.category);
    }
    if (page > 1) {
      params.set("page", String(page));
    }
    const query = params.toString();
    return apiRequest<PublicAdSearchResult>(`/ads${query ? `?${query}` : ""}`);
  },
};

export const publicLocationsApi = {
  departments(): Promise<DepartmentOption[]> {
    return apiRequest<DepartmentOption[]>("/locations/departments");
  },

  provinces(departmentId: string): Promise<ProvinceOption[]> {
    return apiRequest<ProvinceOption[]>(
      `/locations/departments/${departmentId}/provinces`,
    );
  },
};
