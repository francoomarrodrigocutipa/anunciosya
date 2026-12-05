import { apiRequest, apiUrl } from "../../lib/api/client";
import type { PaymentDecision, PaymentReview, PaymentReviewPage, ReceiptStatus } from "./types";

const basePath = "/payment-reviews";

export const paymentReviewsApi = {
  list(status: ReceiptStatus, page: number): Promise<PaymentReviewPage> {
    const query = new URLSearchParams({ status, page: String(page) });
    return apiRequest(`${basePath}?${query}`);
  },
  get(id: string): Promise<PaymentReview> {
    return apiRequest(`${basePath}/${id}`);
  },
  imageUrl(id: string): string {
    return apiUrl(`${basePath}/${id}/receipt`);
  },
  decide(id: string, decision: PaymentDecision): Promise<PaymentReview> {
    return apiRequest(`${basePath}/${id}/decision`, {
      method: "POST",
      body: JSON.stringify(decision),
    });
  },
};
