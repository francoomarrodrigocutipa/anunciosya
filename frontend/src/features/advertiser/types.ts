import type { AdCategory as SharedAdCategory } from "../ads/categories";

export type AdCategory = SharedAdCategory;
export type AdStatus = "DRAFT" | "PUBLIC" | "WITHDRAWN" | "RETIRED";
export type PaymentStatus = "PENDING" | "CONFIRMED" | "CANCELLED";
export type ExpiryStatus =
  | "NOT_APPLICABLE"
  | "ACTIVE"
  | "EXPIRING_SOON"
  | "EXPIRED";

export interface LocationOption {
  id: string;
  code: string;
  name: string;
}

export interface ProvinceOption extends LocationOption {
  department_id: string;
}

export interface LocationSummary {
  id: string;
  name: string;
}

export interface PrivateAd {
  id: string;
  source: "ADVERTISER";
  status: AdStatus;
  title: string;
  description: string;
  category: AdCategory;
  department: LocationSummary;
  province: LocationSummary;
  contact_name: string;
  contact_phone: string | null;
  contact_email: string | null;
  created_at: string;
  updated_at: string;
  published_at: string | null;
  expires_at: string | null;
  remaining_days: number | null;
  expiry_status: ExpiryStatus;
  withdrawn_at: string | null;
  removal_reason: string | null;
  retired_at: string | null;
}

export interface ExpirationSummary {
  active: number;
  expiring_soon: number;
  expired: number;
}

export interface PrivateAdList {
  items: PrivateAd[];
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}

export interface AdFormValues {
  title: string;
  description: string;
  category: AdCategory;
  department_id: string;
  province_id: string;
  contact_name: string;
  contact_phone: string;
  contact_email: string;
}

export type CreateAdInput = AdFormValues;

export interface UpdateAdInput extends AdFormValues {
  expected_updated_at: string;
}

export interface PaymentSimulation {
  id: string;
  ad_id: string;
  amount: number;
  currency: "PEN";
  status: PaymentStatus;
  created_at: string;
  decided_at: string | null;
  demonstration_notice: string;
  ad: {
    id: string;
    title: string;
    updated_at: string;
  };
}

export interface ActivationResult {
  payment: PaymentSimulation;
  ad: PrivateAd;
}
