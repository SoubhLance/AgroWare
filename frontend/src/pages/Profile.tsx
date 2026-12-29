import { useState } from "react";
import { motion } from "framer-motion";
import {
  User,
  MapPin,
  Award,
  Calendar,
  Sprout,
  TrendingUp,
  DollarSign,
  Download,
  Shield,
  Pencil,
  Check,
  X,
} from "lucide-react";
import { useAuth } from "@/context/AuthContext";

const badges = [
  { name: "Early Adopter", icon: "🌱" },
  { name: "Crop Master", icon: "🏆" },
  { name: "Data Pioneer", icon: "📊" },
];

const FALLBACK_AVATAR = "";

const Profile = () => {
  const { user, profile, updateProfile } = useAuth();
  const [isEditing, setIsEditing] = useState(false);
  const [editName, setEditName] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [avatarError, setAvatarError] = useState(false);

  const displayName = profile?.full_name || user?.email || "User";
  const avatarUrl = (!avatarError && profile?.avatar_url) || "";

  const handleStartEdit = () => {
    setEditName(profile?.full_name || "");
    setIsEditing(true);
  };

  const handleSave = async () => {
    setIsSaving(true);
    await updateProfile({ full_name: editName });
    setIsSaving(false);
    setIsEditing(false);
  };

  const handleCancel = () => {
    setIsEditing(false);
  };

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-heading font-bold text-foreground">Profile & Performance</h1>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Profile Card */}
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-panel rounded-xl p-6">
          <div className="flex items-center gap-4 mb-6">
            {/* Avatar */}
            {avatarUrl ? (
              <img
                src={avatarUrl}
                alt={displayName}
                className="w-16 h-16 rounded-full object-cover"
                referrerPolicy="no-referrer"
                onError={() => setAvatarError(true)}
              />
            ) : (
              <div className="w-16 h-16 rounded-full agro-gradient flex items-center justify-center">
                <User className="w-8 h-8 text-primary-foreground" />
              </div>
            )}
            <div className="flex-1 min-w-0">
              {isEditing ? (
                <div className="flex items-center gap-2">
                  <input
                    type="text"
                    value={editName}
                    onChange={(e) => setEditName(e.target.value)}
                    className="flex-1 bg-muted rounded-lg px-3 py-1.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground"
                    autoFocus
                  />
                  <button
                    onClick={handleSave}
                    disabled={isSaving}
                    className="p-1.5 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 transition-colors disabled:opacity-60"
                  >
                    <Check className="w-3.5 h-3.5" />
                  </button>
                  <button
                    onClick={handleCancel}
                    className="p-1.5 rounded-lg bg-muted text-muted-foreground hover:bg-muted/80 transition-colors"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
              ) : (
                <div className="flex items-center gap-2">
                  <h2 className="font-heading font-bold text-foreground text-lg truncate">{displayName}</h2>
                  <button
                    onClick={handleStartEdit}
                    className="p-1 rounded-md text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
                    title="Edit name"
                  >
                    <Pencil className="w-3.5 h-3.5" />
                  </button>
                </div>
              )}
              <p className="text-xs text-muted-foreground truncate mt-0.5">
                {user?.email}
              </p>
              <div className="flex items-center gap-1 mt-1">
                <Shield className="w-3 h-3 text-accent" />
                <span className="text-xs text-accent font-medium">Member</span>
              </div>
            </div>
          </div>

          <div className="space-y-3 text-sm">
            <div className="flex justify-between py-2 border-b border-border/50">
              <span className="text-muted-foreground flex items-center gap-2"><Calendar className="w-3.5 h-3.5" /> Member since</span>
              <span className="font-medium text-foreground">
                {user?.created_at
                  ? new Date(user.created_at).toLocaleDateString("en-IN", { month: "short", year: "numeric" })
                  : "—"}
              </span>
            </div>
            <div className="flex justify-between py-2 border-b border-border/50">
              <span className="text-muted-foreground flex items-center gap-2"><Sprout className="w-3.5 h-3.5" /> Managed acres</span>
              <span className="font-medium text-foreground">45 acres</span>
            </div>
            <div className="flex justify-between py-2">
              <span className="text-muted-foreground flex items-center gap-2"><Award className="w-3.5 h-3.5" /> Badges earned</span>
              <span className="font-medium text-foreground">3</span>
            </div>
          </div>

          {/* Badges */}
          <div className="mt-6">
            <h4 className="text-xs font-medium text-muted-foreground mb-3">Digital Badges</h4>
            <div className="flex gap-3">
              {badges.map((b, i) => (
                <div key={i} className="flex flex-col items-center gap-1 p-2 rounded-lg bg-muted/50">
                  <span className="text-xl">{b.icon}</span>
                  <span className="text-[10px] text-muted-foreground">{b.name}</span>
                </div>
              ))}
            </div>
          </div>
        </motion.div>

        {/* Performance & Financial */}
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="lg:col-span-2 space-y-6">
          {/* Performance Metrics */}
          <div className="grid grid-cols-3 gap-4">
            {[
              { icon: Sprout, label: "Managed Acres", value: "45", suffix: "acres" },
              { icon: TrendingUp, label: "Platform Earnings", value: "₹8.2L", suffix: "total" },
              { icon: Award, label: "Success Rate", value: "87%", suffix: "yield accuracy" },
            ].map((m, i) => (
              <div key={i} className="glass-panel rounded-xl p-5">
                <div className="w-9 h-9 rounded-lg bg-primary/10 flex items-center justify-center mb-3">
                  <m.icon className="w-4 h-4 text-primary" />
                </div>
                <p className="text-2xl font-heading font-bold text-foreground">{m.value}</p>
                <p className="text-xs text-muted-foreground">{m.label}</p>
              </div>
            ))}
          </div>

          {/* Financial Panel */}
          <div className="glass-panel rounded-xl p-6">
            <h3 className="font-heading font-semibold text-foreground mb-4">Financial Summary</h3>
            <div className="grid md:grid-cols-3 gap-6">
              <div className="p-4 rounded-lg bg-secondary/50">
                <p className="text-xs text-muted-foreground mb-1">Yield Value</p>
                <p className="text-xl font-heading font-bold text-foreground">₹12.5L</p>
                <p className="text-xs text-primary mt-1">↑ 18% from last season</p>
              </div>
              <div className="p-4 rounded-lg bg-secondary/50">
                <p className="text-xs text-muted-foreground mb-1">Investment Cost</p>
                <p className="text-xl font-heading font-bold text-foreground">₹4.3L</p>
                <p className="text-xs text-muted-foreground mt-1">Seeds, fertilizers, labor</p>
              </div>
              <div className="p-4 rounded-lg bg-accent/10 border border-accent/20">
                <p className="text-xs text-muted-foreground mb-1">Net ROI</p>
                <p className="text-xl font-heading font-bold text-gradient-gold">191%</p>
                <p className="text-xs text-accent-foreground mt-1 font-medium">Excellent performance</p>
              </div>
            </div>

            <button className="mt-6 flex items-center gap-2 px-5 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors">
              <Download className="w-4 h-4" /> Download Statement
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default Profile;
