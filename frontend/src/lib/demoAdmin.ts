import type { User } from "@supabase/supabase-js";

// Demo login that works without Supabase. These values ship in the public
// JavaScript bundle, so they protect nothing private.
const USERNAME = "Admin";
const PASSWORD = "admin123";
const STORAGE_KEY = "agroware-demo-admin";

export const ADMIN_USER: User = {
  id: "demo-admin",
  email: USERNAME,
  app_metadata: {},
  user_metadata: {},
  aud: "demo",
  created_at: "",
};

export const isAdminUsername = (value: string) => value.trim().toLowerCase() === USERNAME.toLowerCase();
export const isAdminPassword = (value: string) => value === PASSWORD;

/** The admin's display name, or null when the admin is not signed in. */
export const readAdminName = () => localStorage.getItem(STORAGE_KEY);
export const saveAdminName = (name: string) => {
  const saved = name.trim() || USERNAME;
  localStorage.setItem(STORAGE_KEY, saved);
  return saved;
};
export const clearAdmin = () => localStorage.removeItem(STORAGE_KEY);
