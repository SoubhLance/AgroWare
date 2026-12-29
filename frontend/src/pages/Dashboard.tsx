import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import { Radar, Plus, MapPin, Activity, DollarSign, Sprout, HeartPulse, CalendarDays } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";

const yieldData = [
  { season: "Kharif", yield: 85, color: "hsl(152, 45%, 20%)" },
  { season: "Rabi", yield: 72, color: "hsl(42, 85%, 55%)" },
  { season: "Zaid", yield: 45, color: "hsl(145, 25%, 72%)" },
];

const insights = [
  { icon: MapPin, title: "Regional Intelligence", desc: "3 weather alerts active in your region", link: "/weather" },
  { icon: Activity, title: "Live Monitoring", desc: "12 crops being tracked across 45 acres", link: "/command-center" },
  { icon: DollarSign, title: "Investment Analysis", desc: "Estimated ROI: ₹2.4L this season", link: "/profile" },
];

const quickGuide = [
  { icon: CalendarDays, title: "Plan Seasons", desc: "Set up crop calendar with AI recommendations" },
  { icon: Sprout, title: "Track Growth", desc: "Monitor crop stages and get timely alerts" },
  { icon: HeartPulse, title: "Heal Plants", desc: "Diagnose diseases instantly with AI analysis" },
];

const Dashboard = () => {
  return (
    <div className="space-y-6 sm:space-y-10 pb-8">
      {/* Welcome */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col gap-4 sm:gap-5"
      >
        <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-4xl lg:text-5xl font-heading font-bold text-foreground leading-tight">
              Good morning, Farmer
            </h1>
            <p className="text-sm sm:text-base text-muted-foreground mt-1.5 sm:mt-2">
              📍 Maharashtra, India · February 2026
            </p>
          </div>
          <div className="flex gap-3">
            <Link
              to="/command-center"
              className="flex items-center gap-2 px-4 sm:px-6 py-2.5 sm:py-3 rounded-xl bg-primary text-primary-foreground text-sm sm:text-base font-medium hover:bg-primary/90 transition-colors"
            >
              <Radar className="w-4 h-4 sm:w-5 sm:h-5" /> Command Center
            </Link>
            <Link
              to="/weather"
              className="flex items-center gap-2 px-4 sm:px-6 py-2.5 sm:py-3 rounded-xl gold-gradient text-accent-foreground text-sm sm:text-base font-medium shadow hover:shadow-md transition-shadow"
            >
              <Plus className="w-4 h-4 sm:w-5 sm:h-5" /> New Planning
            </Link>
          </div>
        </div>
      </motion.div>

      {/* Insight Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 sm:gap-5">
        {insights.map((item, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
          >
            <Link
              to={item.link}
              className="glass-panel rounded-2xl p-5 sm:p-6 block hover:shadow-md transition-shadow group"
            >
              <div className="w-11 h-11 sm:w-12 sm:h-12 rounded-xl bg-primary/10 flex items-center justify-center mb-4 group-hover:bg-primary/20 transition-colors">
                <item.icon className="w-5 h-5 sm:w-6 sm:h-6 text-primary" />
              </div>
              <h3 className="font-heading font-semibold text-foreground text-base sm:text-lg mb-1.5">{item.title}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">{item.desc}</p>
            </Link>
          </motion.div>
        ))}
      </div>

      {/* Yield Chart + Quick Guide */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 sm:gap-6">
        {/* Yield Potential */}
        <motion.div
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="glass-panel rounded-2xl p-5 sm:p-7"
        >
          <h3 className="font-heading font-semibold text-foreground text-lg sm:text-xl mb-1">Yield Potential by Season</h3>
          <p className="text-sm text-muted-foreground mb-6 sm:mb-8">Estimated yield performance across seasons</p>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={yieldData} barCategoryGap="30%">
              <XAxis dataKey="season" tick={{ fontSize: 13 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fontSize: 13 }} axisLine={false} tickLine={false} />
              <Tooltip
                contentStyle={{
                  background: "hsl(40, 30%, 98%)",
                  border: "1px solid hsl(140, 15%, 88%)",
                  borderRadius: "10px",
                  fontSize: "13px",
                }}
              />
              <Bar dataKey="yield" radius={[6, 6, 0, 0]}>
                {yieldData.map((entry, index) => (
                  <Cell key={index} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Quick Guide */}
        <motion.div
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="glass-panel rounded-2xl p-5 sm:p-7"
        >
          <h3 className="font-heading font-semibold text-foreground text-lg sm:text-xl mb-1">Quick Guide</h3>
          <p className="text-sm text-muted-foreground mb-6 sm:mb-8">Get started with AgroWare in 3 steps</p>
          <div className="space-y-4 sm:space-y-5">
            {quickGuide.map((item, i) => (
              <div key={i} className="flex items-start gap-4 p-4 rounded-xl bg-muted/50 hover:bg-muted transition-colors">
                <div className="w-10 h-10 sm:w-11 sm:h-11 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0">
                  <item.icon className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <p className="text-base font-semibold text-foreground">{item.title}</p>
                  <p className="text-sm text-muted-foreground mt-0.5 leading-relaxed">{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default Dashboard;
