export interface Advertiser {
  id: string;
  email: string;
  can_review_payments?: boolean;
}

export interface Credentials {
  email: string;
  password: string;
}

export type GoogleAction = "login" | "register" | "link";
