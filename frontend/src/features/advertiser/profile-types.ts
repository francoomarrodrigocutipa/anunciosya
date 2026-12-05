export interface AdvertiserProfile {
  id: string;
  login_email: string;
  google_linked: boolean;
  profile_name: string | null;
  profile_phone: string | null;
  profile_contact_email: string | null;
  updated_at: string;
}

export interface AdvertiserProfileNameUpdate {
  profile_name: string;
  expected_updated_at: string;
}

export interface SavedContact {
  id: string;
  phone: string | null;
  email: string | null;
}

export interface ContactList {
  items: SavedContact[];
  profile_name: string | null;
  updated_at: string;
}
