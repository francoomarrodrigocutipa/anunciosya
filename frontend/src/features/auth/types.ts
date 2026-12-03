export type AccountRole = "ADVERTISER" | "ADMIN";

export interface Advertiser {
  id: string;
  email: string;
  role: AccountRole;
}

export interface Credentials {
  email: string;
  password: string;
}
