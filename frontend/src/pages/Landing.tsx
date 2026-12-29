import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Cloud, Brain, TrendingUp, ShoppingBag, Microscope, Languages, Sprout, ArrowRight, AlertTriangle, Sun, Facebook, Twitter, Instagram, Linkedin, Sparkles } from "lucide-react";
import logoFull from "@/assets/logo-full.png";
import heroBg from "@/assets/hero-bg.jpg";

const features = [
  { icon: Brain, title: "Smart Crop Recommendation", desc: "AI analyzes your soil, climate, and market trends to suggest the most profitable crops for your land.", color: "bg-primary/10 text-primary" },
  { icon: Cloud, title: "Weather-based Alerts", desc: "Get timely notifications about weather changes, optimal planting times, and harvest windows.", color: "bg-blue-100 text-blue-600" },
  { icon: Microscope, title: "Disease Detection", desc: "Upload crop images and get instant AI-powered disease diagnosis with treatment recommendations.", color: "bg-red-100 text-red-500" },
  { icon: ShoppingBag, title: "Farmer Marketplace", desc: "Connect directly with buyers and sellers. Get fair prices for your produce without middlemen.", color: "bg-amber-100 text-amber-700" },
  { icon: Languages, title: "Local Language Support", desc: "Use AgroWare in Hindi, Bengali, Tamil, Telugu, and 8+ regional languages.", color: "bg-blue-50 text-blue-500" },
  { icon: Sprout, title: "Growth Tracking", desc: "Monitor your crop growth stages and get personalized care tips throughout the season.", color: "bg-emerald-100 text-emerald-600" },
];

const stats = [
  { value: "50K+", label: "Active Farmers" },
  { value: "98%", label: "Accuracy Rate" },
  { value: "12+", label: "Languages" },
];

const sectionVariants = {
  hidden: { opacity: 0, y: 40 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.6, ease: "easeOut" as const } },
};

const Landing = () => {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="fixed top-0 left-0 right-0 z-40 bg-background/80 backdrop-blur-md border-b border-border/50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex items-center justify-between h-14 sm:h-16">
          <img src={logoFull} alt="AgroWare" className="h-8 sm:h-10" />
          <Link
            to="/login"
            className="px-4 sm:px-6 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors"
          >
            Sign In
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="relative pt-20 sm:pt-24 pb-12 sm:pb-16 overflow-hidden min-h-[70vh] sm:min-h-[90vh] flex items-center">
        <div
          className="absolute inset-0"
          style={{ backgroundImage: `url(${heroBg})`, backgroundSize: "cover", backgroundPosition: "center" }}
        />
        <div className="absolute inset-0 bg-gradient-to-b sm:bg-gradient-to-r from-background/98 via-background/85 to-background/40" />

        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 w-full">
          <div className="grid lg:grid-cols-2 gap-8 lg:gap-12 items-center">
            {/* Left */}
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.7 }}
            >
              <div className="inline-flex items-center gap-2 px-3 sm:px-4 py-1.5 sm:py-2 rounded-full border border-primary/30 bg-primary/5 text-primary text-xs sm:text-sm font-medium mb-6 sm:mb-8">
                <Sparkles className="w-3.5 h-3.5 sm:w-4 sm:h-4" />
                AI-Powered Smart Agriculture
              </div>

              <h1 className="text-3xl sm:text-5xl md:text-6xl font-heading font-bold text-foreground leading-tight mb-4 sm:mb-6">
                Grow Smarter with
                <span className="block text-primary">AgroWare</span>
              </h1>

              <p className="text-base sm:text-lg text-muted-foreground mb-8 sm:mb-10 max-w-lg leading-relaxed">
                Get crop recommendations, weather alerts, disease detection, and fair market access — all in one intelligent platform built for modern farmers.
              </p>

              <div className="flex flex-col sm:flex-row gap-3 sm:gap-4 mb-10 sm:mb-12">
                <Link
                  to="/login"
                  className="inline-flex items-center justify-center gap-2 px-6 sm:px-7 py-3 sm:py-3.5 rounded-xl bg-primary text-primary-foreground font-semibold text-sm sm:text-base shadow-lg hover:bg-primary/90 transition-all hover:shadow-xl"
                >
                  Get Started Free
                  <ArrowRight className="w-4 h-4" />
                </Link>
                <Link
                  to="/login"
                  className="inline-flex items-center justify-center gap-2 px-6 sm:px-7 py-3 sm:py-3.5 rounded-xl border-2 border-border bg-background text-foreground font-semibold text-sm sm:text-base hover:bg-muted transition-colors"
                >
                  Login to Dashboard
                </Link>
              </div>

              {/* Stats */}
              <div className="flex items-center gap-6 sm:gap-10 pt-6 sm:pt-8 border-t border-border/60">
                {stats.map((s, i) => (
                  <div key={i}>
                    <p className="text-2xl sm:text-3xl font-heading font-bold text-foreground">{s.value}</p>
                    <p className="text-xs sm:text-sm text-muted-foreground">{s.label}</p>
                  </div>
                ))}
              </div>
            </motion.div>

            {/* Right - Floating cards (visible on md+) */}
            <motion.div
              initial={{ opacity: 0, x: 40 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.8, delay: 0.3 }}
              className="hidden md:block relative h-[350px] lg:h-[500px]"
            >
              {/* Weather card */}
              <motion.div
                animate={{ y: [0, -8, 0] }}
                transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
                className="absolute top-2 lg:top-4 right-2 lg:right-4 bg-card rounded-2xl shadow-xl border border-border/50 p-4 lg:p-5 w-44 lg:w-56"
              >
                <p className="text-xs text-muted-foreground mb-1">Today</p>
                <div className="flex items-center gap-2 lg:gap-3">
                  <Sun className="w-8 h-8 lg:w-10 lg:h-10 text-amber-400" />
                  <span className="text-2xl lg:text-3xl font-heading font-bold text-foreground">28°C</span>
                </div>
                <p className="text-xs lg:text-sm text-muted-foreground mt-2">Perfect for irrigation</p>
              </motion.div>

              {/* Crop suitability card */}
              <motion.div
                animate={{ y: [0, -6, 0] }}
                transition={{ duration: 3.5, repeat: Infinity, ease: "easeInOut", delay: 0.5 }}
                className="absolute top-28 lg:top-40 left-0 bg-card rounded-2xl shadow-xl border border-border/50 p-4 lg:p-5 w-52 lg:w-64"
              >
                <div className="flex items-center gap-3 mb-3">
                  <div className="w-8 h-8 lg:w-10 lg:h-10 rounded-xl bg-primary/10 flex items-center justify-center">
                    <Sprout className="w-4 h-4 lg:w-5 lg:h-5 text-primary" />
                  </div>
                  <div>
                    <p className="font-semibold text-foreground text-xs lg:text-sm">Rice Cultivation</p>
                    <p className="text-xs text-primary font-medium">92% Suitable</p>
                  </div>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div className="bg-primary rounded-full h-2" style={{ width: "92%" }} />
                </div>
              </motion.div>

              {/* Weather alert card */}
              <motion.div
                animate={{ y: [0, -10, 0] }}
                transition={{ duration: 5, repeat: Infinity, ease: "easeInOut", delay: 1 }}
                className="absolute bottom-4 lg:bottom-8 right-0 bg-card rounded-2xl shadow-xl border border-border/50 p-4 lg:p-5 w-48 lg:w-60"
              >
                <div className="flex items-center gap-2 mb-2">
                  <AlertTriangle className="w-4 h-4 lg:w-5 lg:h-5 text-accent" />
                  <p className="font-semibold text-foreground text-xs lg:text-sm">Weather Alert</p>
                </div>
                <p className="text-xs lg:text-sm text-muted-foreground">Rain expected in 2 days. Plan harvesting accordingly.</p>
              </motion.div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Features */}
      <motion.section
        className="py-16 sm:py-24 bg-card/50"
        initial="hidden"
        whileInView="visible"
        viewport={{ once: true, margin: "-100px" }}
        variants={sectionVariants}
      >
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center mb-10 sm:mb-16">
            <p className="text-sm font-semibold text-primary tracking-widest uppercase mb-3">Features</p>
            <h2 className="text-2xl sm:text-3xl md:text-4xl font-heading font-bold text-foreground mb-4">
              Everything You Need to Farm Smarter
            </h2>
            <p className="text-muted-foreground max-w-lg mx-auto text-sm sm:text-base">
              Powered by AI and designed for farmers, AgroWare brings technology to your fingertips.
            </p>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
            {features.map((f, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.08 }}
                className="bg-card rounded-2xl border border-border/60 p-5 sm:p-7 hover:shadow-lg transition-shadow"
              >
                <div className={`w-10 h-10 sm:w-12 sm:h-12 rounded-xl ${f.color} flex items-center justify-center mb-4 sm:mb-5`}>
                  <f.icon className="w-5 h-5 sm:w-6 sm:h-6" />
                </div>
                <h3 className="font-heading font-semibold text-foreground mb-2 text-base sm:text-lg">{f.title}</h3>
                <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">{f.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </motion.section>

      {/* Footer */}
      <motion.footer
        className="bg-foreground text-primary-foreground py-12 sm:py-16"
        initial="hidden"
        whileInView="visible"
        viewport={{ once: true, margin: "-50px" }}
        variants={sectionVariants}
      >
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="grid sm:grid-cols-2 md:grid-cols-3 gap-8 sm:gap-12">
            <div>
              <img src={logoFull} alt="AgroWare" className="h-8 brightness-0 invert mb-4" />
              <p className="text-sm opacity-70 mb-6 max-w-xs">
                Empowering farmers with AI-powered insights for smarter, more sustainable agriculture.
              </p>
              <div className="flex gap-3">
                {[Facebook, Twitter, Instagram, Linkedin].map((Icon, i) => (
                  <a key={i} href="#" className="w-9 h-9 rounded-full border border-primary-foreground/20 flex items-center justify-center hover:bg-primary-foreground/10 transition-colors">
                    <Icon className="w-4 h-4" />
                  </a>
                ))}
              </div>
            </div>
            <div>
              <h4 className="font-heading font-semibold mb-4">Quick Links</h4>
              <ul className="space-y-2.5 text-sm opacity-70">
                <li><a href="#" className="hover:opacity-100 transition-opacity">Features</a></li>
                <li><a href="#" className="hover:opacity-100 transition-opacity">About Us</a></li>
                <li><a href="#" className="hover:opacity-100 transition-opacity">Pricing</a></li>
                <li><a href="#" className="hover:opacity-100 transition-opacity">Blog</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-heading font-semibold mb-4">Support</h4>
              <ul className="space-y-2.5 text-sm opacity-70">
                <li><a href="#" className="hover:opacity-100 transition-opacity">Help Center</a></li>
                <li><a href="#" className="hover:opacity-100 transition-opacity">Contact Us</a></li>
                <li><a href="#" className="hover:opacity-100 transition-opacity">Privacy Policy</a></li>
                <li><a href="#" className="hover:opacity-100 transition-opacity">Terms of Service</a></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-primary-foreground/10 mt-10 sm:mt-12 pt-6 sm:pt-8 text-center text-xs opacity-50">
            © 2026 AgroWare. Smart Agriculture Intelligence. All rights reserved.
          </div>
        </div>
      </motion.footer>
    </div>
  );
};

export default Landing;
