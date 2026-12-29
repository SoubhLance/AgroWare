import { Link, useLocation } from "react-router-dom";
import { Home, Radar, Cloud, ShoppingBag, Microscope, User, LogOut } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import logoIcon from "@/assets/logo-icon.png";

const navItems = [
  { path: "/dashboard", label: "Home", icon: Home },
  { path: "/command-center", label: "Command", icon: Radar },
  { path: "/weather", label: "Weather", icon: Cloud },
  { path: "/market", label: "Market", icon: ShoppingBag },
  { path: "/clinic", label: "Clinic", icon: Microscope },
];

const Navbar = () => {
  const location = useLocation();
  const { signOut, profile } = useAuth();

  return (
    <>
      {/* Top bar */}
      <nav className="fixed top-0 left-0 right-0 z-40 glass-panel border-b">
        <div className="max-w-7xl mx-auto px-6 flex items-center justify-between h-14 md:h-16">
          <Link to="/dashboard" className="flex items-center gap-2">
            <img src={logoIcon} alt="AgroWare" className="h-8 w-8" />
            <span className="font-heading text-xl font-bold text-foreground">
              Agro<span className="text-gradient-gold">Ware</span>
            </span>
          </Link>

          <div className="hidden md:flex items-center gap-1">
            {navItems.map(({ path, label, icon: Icon }) => {
              const isActive = location.pathname === path;
              return (
                <Link
                  key={path}
                  to={path}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-primary text-primary-foreground"
                      : "text-muted-foreground hover:text-foreground hover:bg-muted"
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {label}
                </Link>
              );
            })}
          </div>

          <div className="flex items-center gap-3">
            <Link
              to="/profile"
              className="p-2 rounded-lg text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
            >
              {profile?.avatar_url ? (
                <img
                  src={profile.avatar_url}
                  alt=""
                  className="w-5 h-5 rounded-full object-cover"
                  referrerPolicy="no-referrer"
                />
              ) : (
                <User className="w-5 h-5" />
              )}
            </Link>
            <button
              onClick={signOut}
              aria-label="Sign out"
              className="p-2 rounded-lg text-muted-foreground hover:text-destructive hover:bg-muted transition-colors"
            >
              <LogOut className="w-5 h-5" />
            </button>
          </div>
        </div>
      </nav>

      {/* Mobile bottom nav */}
      <div className="md:hidden fixed bottom-0 left-0 right-0 z-40 bg-card border-t border-border shadow-[0_-2px_10px_rgba(0,0,0,0.08)] flex items-center justify-around px-2 py-2 safe-bottom">
        {navItems.map(({ path, label, icon: Icon }) => {
          const isActive = location.pathname === path;
          return (
            <Link
              key={path}
              to={path}
              className={`flex flex-col items-center gap-0.5 px-3 py-1.5 rounded-lg text-xs transition-colors ${
                isActive ? "text-primary font-semibold" : "text-muted-foreground"
              }`}
            >
              <Icon className="w-5 h-5" />
              {label}
            </Link>
          );
        })}
      </div>
    </>
  );
};

export default Navbar;
