import type { AdCategory } from "../ads/categories";

export type PublicAdCategory = AdCategory;

export interface SearchFilters {
  q: string;
  department_id: string;
  province_id: string;
  category: PublicAdCategory | "";
}

export interface DepartmentOption {
  id: string;
  code: string;
  name: string;
}

export interface ProvinceOption extends DepartmentOption {
  department_id: string;
  principal_city?: string | null;
}

export interface PublicAdSummary {
  id: string;
  title: string;
  category: PublicAdCategory;
  price: string | null;
  department: {
    id: string;
    name: string;
  };
  province: {
    id: string;
    name: string;
  };
  created_at: string;
}

export interface PublicAdSearchResult {
  items: PublicAdSummary[];
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}
