import { ApiError } from "../../lib/api/types";

export function getAuthErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  return "No fue posible completar la solicitud. Inténtalo nuevamente.";
}

export function getFieldError(
  error: unknown,
  field: string,
): string | undefined {
  if (!(error instanceof ApiError)) {
    return undefined;
  }
  return error.fields?.[field]?.[0];
}
