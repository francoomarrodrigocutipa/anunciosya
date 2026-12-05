export type ReceiptStatus = "PENDING" | "APPROVED" | "REJECTED";

export interface ReceiptSummary {
  id: string;
  operation_reference: string;
  created_at: string;
  status: ReceiptStatus;
  decided_at: string | null;
  rejection_reason: string | null;
}

export interface PaymentReview extends ReceiptSummary {
  ad_id: string;
  ad_title: string;
  advertiser_email: string;
  amount: number;
  currency: "PEN";
  reviewer_id: string | null;
  verified_payment_date: string | null;
  verified_reference: string | null;
}

export interface PaymentReviewPage {
  items: PaymentReview[];
  page: number;
  total_pages: number;
  total_items: number;
}

export type PaymentDecision =
  | { status: "APPROVED"; verified_reference: string; verified_payment_date: string }
  | { status: "REJECTED"; reason: string };

export const RECEIPT_STATUS_LABELS: Record<ReceiptStatus, string> = {
  PENDING: "En revisión",
  APPROVED: "Pago aprobado",
  REJECTED: "Pago rechazado",
};
