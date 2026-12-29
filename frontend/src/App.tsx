import { useState, useEffect, useRef } from "react";
import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from "react-router-dom";
import { AuthProvider, useAuth } from "@/context/AuthContext";
import { readAdminName } from "@/lib/demoAdmin";
import LoadingScreen from "./components/LoadingScreen";
import ProtectedRoute from "./components/ProtectedRoute";
import AppLayout from "./components/AppLayout";
import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Weather from "./pages/Weather";
import CommandCenter from "./pages/CommandCenter";
import Market from "./pages/Market";
import Clinic from "./pages/Clinic";
import Profile from "./pages/Profile";
import Signup from "./pages/Signup";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const SUPABASE_PROJECT_REF = import.meta.env.VITE_SUPABASE_URL
  ?.replace("https://", "")
  .split(".")[0] ?? "";
const SUPABASE_STORAGE_KEY = `sb-${SUPABASE_PROJECT_REF}-auth-token`;

/**
 * Returns true synchronously if Supabase has a stored session in localStorage.
 * This is the same key Supabase uses internally, so it's available before any
 * async getSession() call resolves.
 */
function hasSyncSession(): boolean {
  try {
    const raw = localStorage.getItem(SUPABASE_STORAGE_KEY);
    if (!raw) return false;
    const parsed = JSON.parse(raw);
    return !!parsed?.access_token;
  } catch {
    return false;
  }
}

// ── Root inner component (needs to be inside BrowserRouter) ──────────
const AppRoutes = () => {
  const { user, loading } = useAuth();
  const navigate = useNavigate();

  // Synchronous session check — true before any async call.
  const isLoggedIn = useRef(readAdminName() !== null || hasSyncSession());

  // Show loader only on first-ever visit AND only if NOT logged in.
  const hasVisited = useRef(sessionStorage.getItem("hasVisited") === "true");
  const shouldShowLoader = !isLoggedIn.current && !hasVisited.current;
  const [showLoader, setShowLoader] = useState(shouldShowLoader);

  // On mount: if user is logged in, redirect immediately to dashboard.
  useEffect(() => {
    if (isLoggedIn.current) {
      navigate("/dashboard", { replace: true });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleLoadingFinished = () => {
    setShowLoader(false);
    sessionStorage.setItem("hasVisited", "true");
    // Loader finished → go to landing. Don't touch auth routes.
    navigate("/", { replace: true });
  };

  // Block rendering until Supabase session is resolved, UNLESS the loader
  // is active (it covers the screen anyway).
  if (loading && !showLoader) return null;

  return (
    <>
      {showLoader && <LoadingScreen onFinished={handleLoadingFinished} />}
      <Routes>
        <Route
          path="/"
          element={
            // If logged in, landing page should never be seen — send to dashboard.
            user ? <Navigate to="/dashboard" replace /> : <Landing />
          }
        />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route element={<ProtectedRoute />}>
          <Route element={<AppLayout />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/weather" element={<Weather />} />
            <Route path="/command-center" element={<CommandCenter />} />
            <Route path="/market" element={<Market />} />
            <Route path="/clinic" element={<Clinic />} />
            <Route path="/profile" element={<Profile />} />
          </Route>
        </Route>
        <Route path="*" element={<NotFound />} />
      </Routes>
    </>
  );
};

// ── App ──────────────────────────────────────────────────────────────
const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <AuthProvider>
        <BrowserRouter>
          <AppRoutes />
        </BrowserRouter>
      </AuthProvider>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
