import {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
  type ReactNode,
} from "react";
import type { Session, User } from "@supabase/supabase-js";
import { supabase } from "@/lib/supabase";
import {
  ADMIN_USER,
  clearAdmin,
  isAdminPassword,
  isAdminUsername,
  readAdminName,
  saveAdminName,
} from "@/lib/demoAdmin";

// ── Types ────────────────────────────────────────────────────────────
export interface Profile {
  id: string;
  full_name: string;
  avatar_url: string;
  updated_at: string;
}

interface AuthContextType {
  session: Session | null;
  user: User | null;
  profile: Profile | null;
  loading: boolean;
  signInWithPassword: (email: string, password: string) => Promise<{ error: string | null }>;
  signUpWithEmail: (email: string, password: string, fullName: string) => Promise<{ error: string | null }>;
  signInWithGoogle: () => Promise<{ error: string | null }>;
  signOut: () => Promise<void>;
  updateProfile: (updates: Partial<Pick<Profile, "full_name">>) => Promise<{ error: string | null }>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// ── Provider ─────────────────────────────────────────────────────────
export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [session, setSession] = useState<Session | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);
  const [adminName, setAdminName] = useState(readAdminName);

  // ── Profile helpers ──────────────────────────────────────────────
  const fetchOrCreateProfile = useCallback(async (currentUser: User) => {
    const meta = currentUser.user_metadata ?? {};

    const fullName = meta.full_name || meta.name || "";
    const avatarUrl = meta.avatar_url || meta.picture || "";

    // Try to fetch existing profile
    const { data: existing, error: fetchErr } = await supabase
      .from("profiles")
      .select("*")
      .eq("id", currentUser.id)
      .single();

    if (fetchErr && fetchErr.code !== "PGRST116") {
      // PGRST116 = row not found — anything else is a real error
      console.error("Error fetching profile:", fetchErr);
      return;
    }

    if (existing) {
      // Update missing fields if needed
      const updates: Record<string, string> = {};
      if (!existing.full_name && fullName) updates.full_name = fullName;
      if (!existing.avatar_url && avatarUrl) updates.avatar_url = avatarUrl;

      if (Object.keys(updates).length > 0) {
        const { data: updated } = await supabase
          .from("profiles")
          .update(updates)
          .eq("id", currentUser.id)
          .select()
          .single();
        setProfile(updated ?? existing);
      } else {
        setProfile(existing);
      }
    } else {
      // Insert new profile
      const { data: created, error: insertErr } = await supabase
        .from("profiles")
        .insert({
          id: currentUser.id,
          full_name: fullName,
          avatar_url: avatarUrl,
        })
        .select()
        .single();

      if (insertErr) {
        console.error("Error creating profile:", insertErr);
      } else {
        setProfile(created);
      }
    }
  }, []);

  // ── Session listener ─────────────────────────────────────────────
  useEffect(() => {
    // Get initial session
    supabase.auth.getSession().then(({ data: { session: s } }) => {
      setSession(s);
      setUser(s?.user ?? null);
      if (s?.user) {
        fetchOrCreateProfile(s.user);
        // Keep the token gate in sync — set on sign-in.
        localStorage.setItem("token", s.access_token);
      } else {
        // No active session — clear the token gate.
        localStorage.removeItem("token");
      }
      setLoading(false);
    });

    // Listen for auth changes
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, s) => {
      setSession(s);
      setUser(s?.user ?? null);

      if (s?.user) {
        fetchOrCreateProfile(s.user);
        // Keep the token gate in sync — set on sign-in.
        localStorage.setItem("token", s.access_token);
      } else {
        setProfile(null);
        // Remove the token gate on sign-out.
        localStorage.removeItem("token");
      }
    });

    return () => subscription.unsubscribe();
  }, [fetchOrCreateProfile]);

  // ── Auth actions ─────────────────────────────────────────────────
  const signInWithPassword = useCallback(
    async (email: string, password: string) => {
      if (isAdminUsername(email)) {
        if (!isAdminPassword(password)) return { error: "Incorrect username or password." };
        setAdminName(saveAdminName(""));
        return { error: null };
      }
      const { error } = await supabase.auth.signInWithPassword({ email, password });
      if (error) return { error: error.message };
      return { error: null };
    },
    []
  );

  const signUpWithEmail = useCallback(
    async (email: string, password: string, fullName: string) => {
      const { error } = await supabase.auth.signUp({
        email,
        password,
        options: { data: { full_name: fullName } },
      });
      if (error) return { error: error.message };
      return { error: null };
    },
    []
  );

  const signInWithGoogle = useCallback(async () => {
    const { error } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: { redirectTo: window.location.origin + "/dashboard" },
    });
    if (error) return { error: error.message };
    return { error: null };
  }, []);

  const handleSignOut = useCallback(async () => {
    if (adminName !== null) {
      clearAdmin();
      setAdminName(null);
      return;
    }
    await supabase.auth.signOut();
    setProfile(null);
  }, [adminName]);

  const updateProfile = useCallback(
    async (updates: Partial<Pick<Profile, "full_name">>) => {
      if (adminName !== null) {
        setAdminName(saveAdminName(updates.full_name ?? adminName));
        return { error: null };
      }
      if (!user) return { error: "Not authenticated" };

      const { data, error } = await supabase
        .from("profiles")
        .update(updates)
        .eq("id", user.id)
        .select()
        .single();

      if (error) return { error: error.message };
      setProfile(data);
      return { error: null };
    },
    [user, adminName]
  );

  return (
    <AuthContext.Provider
      value={{
        session,
        user: adminName !== null ? ADMIN_USER : user,
        profile:
          adminName !== null
            ? { id: ADMIN_USER.id, full_name: adminName, avatar_url: "", updated_at: "" }
            : profile,
        loading: adminName === null && loading,
        signInWithPassword,
        signUpWithEmail,
        signInWithGoogle,
        signOut: handleSignOut,
        updateProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

// ── Hook ─────────────────────────────────────────────────────────────
export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
};
