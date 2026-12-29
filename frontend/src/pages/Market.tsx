import { useState } from "react";
import { motion } from "framer-motion";
import { ShoppingBag, Package, Truck, Star, Search, Filter } from "lucide-react";

const categories = ["All", "Seeds", "Fertilizers", "Pesticides", "Tools"];

const products = [
  { id: 1, name: "Hybrid Wheat Seeds (5kg)", category: "Seeds", price: "₹850", rating: 4.5, recommended: true, image: "🌾" },
  { id: 2, name: "NPK Fertilizer 10-26-26", category: "Fertilizers", price: "₹1,200", rating: 4.7, recommended: true, image: "🧪" },
  { id: 3, name: "Neem Oil Pesticide (1L)", category: "Pesticides", price: "₹450", rating: 4.3, recommended: false, image: "🛡️" },
  { id: 4, name: "Drip Irrigation Kit", category: "Tools", price: "₹3,500", rating: 4.8, recommended: true, image: "💧" },
  { id: 5, name: "Organic Vermicompost (50kg)", category: "Fertilizers", price: "₹600", rating: 4.6, recommended: false, image: "🌱" },
  { id: 6, name: "Hand Sprayer (16L)", category: "Tools", price: "₹1,800", rating: 4.2, recommended: false, image: "🔧" },
  { id: 7, name: "Tomato Seeds - Hybrid F1", category: "Seeds", price: "₹350", rating: 4.4, recommended: true, image: "🍅" },
  { id: 8, name: "Fungicide Spray (500ml)", category: "Pesticides", price: "₹680", rating: 4.1, recommended: false, image: "🧴" },
];

const tabs = [
  { id: "shop", label: "Supply Shop", icon: ShoppingBag },
  { id: "exchange", label: "Harvest Exchange", icon: Package },
  { id: "orders", label: "My Orders", icon: Truck },
];

const Market = () => {
  const [activeTab, setActiveTab] = useState("shop");
  const [activeCategory, setActiveCategory] = useState("All");
  const [search, setSearch] = useState("");

  const filtered = products.filter(
    (p) => (activeCategory === "All" || p.category === activeCategory) &&
           p.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-heading font-bold text-foreground">Agro-Market Hub</h1>
        <p className="text-sm text-muted-foreground mt-1">Shop supplies, trade harvests, track orders</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-muted rounded-xl p-1">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 flex items-center justify-center gap-2 py-2.5 rounded-lg text-sm font-medium transition-colors ${
              activeTab === tab.id ? "bg-card text-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <tab.icon className="w-4 h-4" />
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === "shop" && (
        <>
          {/* Search & Filter */}
          <div className="flex gap-3">
            <div className="flex-1 relative">
              <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
              <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search products..."
                className="w-full bg-card rounded-lg pl-10 pr-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 border text-foreground" />
            </div>
          </div>

          {/* Categories */}
          <div className="flex gap-2">
            {categories.map((cat) => (
              <button key={cat} onClick={() => setActiveCategory(cat)}
                className={`px-4 py-1.5 rounded-full text-xs font-medium transition-colors ${
                  activeCategory === cat ? "bg-primary text-primary-foreground" : "bg-muted text-muted-foreground hover:bg-secondary"
                }`}>
                {cat}
              </button>
            ))}
          </div>

          {/* Products Grid */}
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
            {filtered.map((p, i) => (
              <motion.div key={p.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}
                className="glass-panel rounded-xl p-5 hover:shadow-md transition-shadow relative">
                {p.recommended && (
                  <span className="absolute top-3 right-3 text-[10px] font-bold px-2 py-0.5 rounded-full gold-gradient text-accent-foreground">
                    Recommended
                  </span>
                )}
                <div className="text-4xl mb-3">{p.image}</div>
                <h3 className="text-sm font-medium text-foreground mb-1">{p.name}</h3>
                <div className="flex items-center gap-1 mb-2">
                  <Star className="w-3 h-3 text-accent fill-accent" />
                  <span className="text-xs text-muted-foreground">{p.rating}</span>
                </div>
                <div className="flex items-center justify-between mt-3">
                  <span className="font-heading font-bold text-foreground">{p.price}</span>
                  <button className="px-3 py-1.5 rounded-lg bg-primary text-primary-foreground text-xs font-medium hover:bg-primary/90 transition-colors">
                    Buy Now
                  </button>
                </div>
              </motion.div>
            ))}
          </div>
        </>
      )}

      {activeTab === "exchange" && (
        <div className="glass-panel rounded-xl p-12 text-center">
          <Package className="w-12 h-12 mx-auto text-muted-foreground/30 mb-4" />
          <h3 className="font-heading font-semibold text-foreground mb-2">Harvest Exchange</h3>
          <p className="text-sm text-muted-foreground">List your harvest for sale or find buyers. Coming soon with real-time market prices.</p>
        </div>
      )}

      {activeTab === "orders" && (
        <div className="glass-panel rounded-xl p-12 text-center">
          <Truck className="w-12 h-12 mx-auto text-muted-foreground/30 mb-4" />
          <h3 className="font-heading font-semibold text-foreground mb-2">My Orders</h3>
          <p className="text-sm text-muted-foreground">Track your orders and deliveries here. No orders yet.</p>
        </div>
      )}
    </div>
  );
};

export default Market;
