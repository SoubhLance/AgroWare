import { createClient } from "@supabase/supabase-js";

// createClient throws on an empty URL, which would also block the demo admin login.
const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || "http://localhost:54321";
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY || "not-configured";

export const supabase = createClient(supabaseUrl, supabaseAnonKey);
