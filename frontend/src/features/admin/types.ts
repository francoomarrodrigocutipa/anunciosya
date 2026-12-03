import type { AdCategory } from "../ads/categories";

export type AdminAdStatus = "DRAFT" | "PUBLIC" | "WITHDRAWN" | "RETIRED";
export type AdminAdSource = "ADVERTISER" | "DEMO";

export interface AdminAdFilters {
  q: string;
  status: AdminAdStatus | "";
  source: AdminAdSource | "";
  category: AdCategory | "";
  department_id: string;
  province_id: string;
}

export interface AdminAd {
  id: string;
  source: AdminAdSource;
  status: AdminAdStatus;
  title: string;
  description: string;
  category: AdCategory;
  department: { id: string; name: string };
  province: { id: string; name: string };
  contact_name: string;
  contact_phone: string | null;
  contact_email: string | null;
  created_at: string;
  updated_at: string;
  published_at: string | null;
  withdrawn_at: string | null;
  owner: { id: string; email: string } | null;
  retirement: {
    reason: string;
    retired_at: string;
    administrator_id: string;
  } | null;
}

export interface AdminAdList {
  items: AdminAd[];
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}
