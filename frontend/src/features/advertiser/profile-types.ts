export interface AdvertiserProfile {
  id: string;
  login_email: string;
  profile_name: string | null;
  profile_phone: string | null;
  profile_contact_email: string | null;
  updated_at: string;
}

export interface AdvertiserProfileUpdate {
  profile_name: string;
  profile_phone: string | null;
  profile_contact_email: string | null;
  expected_updated_at: string;
}
