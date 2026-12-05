import { apiRequest } from "../../lib/api/client";
import type {
  AdvertiserProfile,
  AdvertiserProfileNameUpdate,
  ContactList,
  SavedContact,
} from "./profile-types";

const PROFILE = "/advertiser/profile";
const CONTACTS = `${PROFILE}/contacts`;

export const profileApi = {
  get(): Promise<AdvertiserProfile> {
    return apiRequest<AdvertiserProfile>(PROFILE);
  },

  updateName(payload: AdvertiserProfileNameUpdate): Promise<AdvertiserProfile> {
    return apiRequest<AdvertiserProfile>(PROFILE, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  contacts(): Promise<ContactList> {
    return apiRequest<ContactList>(CONTACTS);
  },

  addContact(
    contact: Pick<SavedContact, "phone" | "email">,
  ): Promise<ContactList & { contact_id: string }> {
    return apiRequest<ContactList & { contact_id: string }>(CONTACTS, {
      method: "POST",
      body: JSON.stringify(contact),
    });
  },

  removeContact(id: string): Promise<ContactList> {
    return apiRequest<ContactList>(`${CONTACTS}/${id}`, { method: "DELETE" });
  },
};
