import type { PublicAdCategory } from "../search/types";

export interface PublicAdDetail {
  id: string;
  title: string;
  description: string;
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
  contact_name: string;
  contact_phone?: string | null;
  contact_email?: string | null;
  created_at: string;
  updated_at: string;
}
