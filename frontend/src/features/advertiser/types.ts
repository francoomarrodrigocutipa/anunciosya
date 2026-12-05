import type { AdCategory as SharedAdCategory } from "../ads/categories";
import type { ReceiptStatus, ReceiptSummary } from "../payments/types";

export type AdCategory = SharedAdCategory;
export type AdStatus = "DRAFT" | "PUBLIC" | "WITHDRAWN";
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
  principal_city?: string | null;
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
  price: string | null;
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
  payment_in_review?: boolean;
  payment_status?: ReceiptStatus | null;
  payment_rejection_reason?: string | null;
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
  price: string | null;
  department_id: string;
  province_id: string;
  contact_name: string;
  contact_phone: string;
  contact_email: string;
}

export type CreateAdInput = AdFormValues;

export type AdContact = Pick<AdFormValues, "contact_name" | "contact_phone" | "contact_email">;

export interface UpdateAdInput extends AdFormValues {
  expected_updated_at: string;
}

export interface ReceiptPayment {
  ad: {
    id: string;
    title: string;
    updated_at: string;
  };
  amount: number;
  currency: "PEN";
  receipt: ReceiptSummary | null;
}
