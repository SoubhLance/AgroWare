import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, Sprout, Calendar, MapPin, ChevronRight, AlertTriangle, CheckCircle2, Clock, X, LayoutDashboard } from "lucide-react";
import EstateMapping from "@/components/EstateMapping";

interface Crop {
  id: string;
  name: string;
  plantDate: string;
  area: string;
  stage: string;
  stageIndex: number;
  location: string;
  recommendations: string[];
  alerts: string[];
  confidence?: number;
  budget?: number;
}

const stages = ["Planned", "Land Prep", "Sowing", "Germination", "Vegetative", "Flowering", "Harvest"];

function getStoredCrops() {
  try {
    return JSON.parse(localStorage.getItem("commandCenter") || "[]");
  } catch {
    localStorage.removeItem("commandCenter");
    return [];
  }
}

function saveCrops(data: any) {
  localStorage.setItem("commandCenter", JSON.stringify(data));
}

const CommandCenter = () => {
  const [crops, setCrops] = useState<Crop[]>([]);
  const [showAddCrop, setShowAddCrop] = useState(false);
  const [newCrop, setNewCrop] = useState({ name: "", plantDate: "", area: "", location: "" });
  const [selectedCrop, setSelectedCrop] = useState<Crop | null>(null);
  const [selectedStage, setSelectedStage] = useState<string>("");

  const handleCardClick = (crop: Crop) => {
    setSelectedCrop(crop);
    setSelectedStage(crop.stage);
  };

  const handleSaveStage = () => {
    if (!selectedCrop) return;
    const stored = getStoredCrops();
    const updatedStored = stored.map((p: any) => {
      if (p.id === selectedCrop.id) {
        p.stage = selectedStage;
        p.stageUpdatedAt = new Date().toISOString();
      }
      return p;
    });
    saveCrops(updatedStored);
    loadCropsFromStorage();
    setSelectedCrop(null);
  };

  const loadCropsFromStorage = () => {
    const parsed = getStoredCrops();
    console.log("LOADED:", parsed);
    const mappedCrops = parsed.map((p: any) => {
      let stageIndex = stages.indexOf(p.stage);
      if (stageIndex === -1) stageIndex = 0;
      return {
        id: p.id || Math.random().toString(),
        name: p.crop,
        plantDate: p.date,
        area: p.area?.toString().includes("ha") ? p.area : p.area + " ha",
        stage: p.stage || "Planned",
        stageIndex,
        location: p.location,
        budget: p.budget,
        confidence: p.confidence,
        recommendations: ["Monitor soil conditions", "Prepare for next stage"],
        alerts: [],
      };
    });
    setCrops(mappedCrops);
  };

  useEffect(() => {
    loadCropsFromStorage();
  }, []);

  const handleNextStage = (e: React.MouseEvent, crop: Crop) => {
    e.stopPropagation();
    if (crop.stageIndex >= stages.length - 1) return;

    const stored = getStoredCrops();
    const updatedStored = stored.map((p: any) => {
       if (p.id === crop.id) {
           let currentIndex = stages.indexOf(p.stage || "Planned");
           if (currentIndex < stages.length - 1) {
               p.stage = stages[currentIndex + 1];
           }
       }
       return p;
    });
    
    saveCrops(updatedStored);
    loadCropsFromStorage();
  };

  const handleAddCrop = () => {
    if (!newCrop.name || !newCrop.plantDate) return;
    const crop: Crop = {
      id: Date.now().toString(),
      name: newCrop.name,
      plantDate: newCrop.plantDate,
      area: newCrop.area || "1 ha",
      stage: "Land Prep",
      stageIndex: 0,
      location: newCrop.location || "Unknown",
      recommendations: ["Prepare soil and clear debris", "Test soil pH levels"],
      alerts: [],
    };
    setCrops([...crops, crop]);
    setNewCrop({ name: "", plantDate: "", area: "", location: "" });
    setShowAddCrop(false);
  };

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-heading font-bold text-foreground">Command Center</h1>
          <p className="text-sm text-muted-foreground mt-1">Track, manage, and optimize all your crops</p>
        </div>
        <button onClick={() => setShowAddCrop(true)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium">
          <Plus className="w-4 h-4" /> Add Crop
        </button>
      </div>

      {/* Add Crop Modal */}
      <AnimatePresence>
        {showAddCrop && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-foreground/20 flex items-center justify-center p-4">
            <motion.div initial={{ scale: 0.95 }} animate={{ scale: 1 }} exit={{ scale: 0.95 }} className="glass-panel rounded-2xl p-6 w-full max-w-sm">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-heading font-semibold text-foreground">Add New Crop</h3>
                <button onClick={() => setShowAddCrop(false)}><X className="w-5 h-5 text-muted-foreground" /></button>
              </div>
              <div className="space-y-3">
                <input value={newCrop.name} onChange={(e) => setNewCrop({ ...newCrop, name: e.target.value })} placeholder="Crop name (e.g. Rice)"
                  className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground" />
                <input type="date" value={newCrop.plantDate} onChange={(e) => setNewCrop({ ...newCrop, plantDate: e.target.value })}
                  className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground" />
                <input value={newCrop.area} onChange={(e) => setNewCrop({ ...newCrop, area: e.target.value })} placeholder="Area (e.g. 5 ha)"
                  className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground" />
                <input value={newCrop.location} onChange={(e) => setNewCrop({ ...newCrop, location: e.target.value })} placeholder="Location"
                  className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground" />
                <button onClick={handleAddCrop} className="w-full py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium">Add to Command Center</button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Crop Cards */}
      {crops.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-16 glass-panel rounded-xl border border-dashed border-border/60">
          <LayoutDashboard className="w-12 h-12 text-muted-foreground mb-4 opacity-50" />
          <h3 className="font-heading font-semibold text-foreground mb-2">No crops added yet 🌱</h3>
          <p className="text-sm text-muted-foreground max-w-sm text-center mb-6">Predict crops in Weather Intelligence and add them here to start tracking.</p>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {crops.map((crop) => (
            <motion.div
              key={crop.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="glass-panel rounded-xl p-5 hover:shadow-md transition-shadow cursor-pointer"
              onClick={() => handleCardClick(crop)}
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <div className="w-9 h-9 rounded-lg bg-primary/10 flex items-center justify-center">
                    <Sprout className="w-4 h-4 text-primary" />
                  </div>
                  <div>
                    <h3 className="font-heading font-bold text-foreground">{crop.name}</h3>
                    <p className="text-xs text-muted-foreground flex items-center gap-1"><MapPin className="w-3 h-3" />{crop.location}</p>
                  </div>
                </div>
                {crop.alerts.length > 0 && <AlertTriangle className="w-4 h-4 text-agro-amber" />}
              </div>

              <div className="flex flex-wrap items-center gap-2 mb-3 text-xs text-muted-foreground">
                <div className="flex items-center gap-1">
                  <Calendar className="w-3 h-3" />
                  <span>Planted: {crop.plantDate}</span>
                </div>
                <span className="text-foreground font-medium">· {crop.area}</span>
                {crop.budget && <span className="text-foreground font-medium">· ₹{crop.budget.toLocaleString()}</span>}
                {crop.confidence && <span className="text-gradient-gold font-bold">· {crop.confidence}% Match</span>}
              </div>

              {/* Timeline */}
              <div className="flex items-center gap-1 mb-4">
                {stages.map((s, i) => (
                  <div key={i} className="flex-1 flex flex-col items-center gap-1">
                    <div className={`w-full h-1.5 rounded-full ${i <= crop.stageIndex ? "bg-primary" : "bg-muted"}`} />
                    <span className={`text-[9px] ${i === crop.stageIndex ? "text-primary font-semibold" : "text-muted-foreground"} whitespace-nowrap overflow-hidden text-ellipsis w-full text-center`}>{s}</span>
                  </div>
                ))}
              </div>

              <div className="flex items-center justify-between text-xs font-medium">
                <div className="flex items-center gap-1 text-primary">
                  <span>Current: {crop.stage}</span>
                </div>
                <button 
                  onClick={(e) => handleNextStage(e, crop)}
                  disabled={crop.stageIndex >= stages.length - 1}
                  className="px-3 py-1.5 rounded-lg bg-primary/10 text-primary hover:bg-primary hover:text-primary-foreground disabled:opacity-50 disabled:hover:bg-primary/10 disabled:hover:text-primary transition-colors flex items-center gap-1"
                >
                  Next Stage <ChevronRight className="w-3 h-3" />
                </button>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Lifecycle Modal */}
      <AnimatePresence>
        {selectedCrop && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-foreground/20 flex items-center justify-center p-4">
            <motion.div initial={{ scale: 0.95 }} animate={{ scale: 1 }} exit={{ scale: 0.95 }} className="glass-panel rounded-2xl p-6 w-full max-w-md max-h-[90vh] overflow-y-auto">
              <div className="flex items-center justify-between mb-6">
                <h3 className="font-heading font-semibold text-foreground text-lg">Crop Lifecycle</h3>
                <button onClick={() => setSelectedCrop(null)}><X className="w-5 h-5 text-muted-foreground" /></button>
              </div>
              
              {/* Crop Info */}
              <div className="grid grid-cols-2 gap-4 mb-6 p-4 rounded-xl bg-muted/50">
                <div>
                   <p className="text-xs text-muted-foreground">Crop Name</p>
                   <p className="font-semibold text-foreground">{selectedCrop.name}</p>
                </div>
                <div>
                   <p className="text-xs text-muted-foreground">Location</p>
                   <p className="font-semibold text-foreground">{selectedCrop.location}</p>
                </div>
                <div>
                   <p className="text-xs text-muted-foreground">Area</p>
                   <p className="font-semibold text-foreground">{selectedCrop.area}</p>
                </div>
                <div>
                   <p className="text-xs text-muted-foreground">Budget</p>
                   <p className="font-semibold text-foreground">{selectedCrop.budget ? `₹${selectedCrop.budget.toLocaleString()}` : "N/A"}</p>
                </div>
              </div>

              {/* Stage Selection */}
              <div className="mb-6">
                <h4 className="text-sm font-semibold text-foreground mb-3">Update Stage</h4>
                <div className="space-y-2">
                  {stages.map((s, i) => {
                    const currentStageIndex = selectedCrop.stageIndex;
                    const isCompleted = i < currentStageIndex;
                    const isCurrent = i === currentStageIndex;
                    const isNext = i === currentStageIndex + 1;
                    const isAllowed = isCurrent || isNext;

                    return (
                      <label key={s} className={`flex items-center gap-3 p-3 rounded-xl border ${isAllowed ? "cursor-pointer hover:bg-muted/50" : "opacity-50 cursor-not-allowed"} ${selectedStage === s ? "border-primary bg-primary/5" : "border-border/50"}`}>
                        <input 
                          type="radio" 
                          name="stage" 
                          value={s} 
                          checked={selectedStage === s}
                          onChange={() => isAllowed && setSelectedStage(s)}
                          disabled={!isAllowed}
                          className="hidden"
                        />
                        <div className={`w-5 h-5 rounded-full flex items-center justify-center border ${selectedStage === s ? "border-primary" : "border-muted-foreground/50"}`}>
                           {selectedStage === s && <div className="w-2.5 h-2.5 rounded-full bg-primary" />}
                        </div>
                        <div className="flex-1 flex items-center gap-2">
                           <span className={`text-sm ${isCurrent ? "font-bold text-primary" : "font-medium text-foreground"}`}>
                             {isCompleted ? "✔ " : isCurrent ? "🔵 " : isNext ? "⭐ " : "⚪ "}
                             {s}
                           </span>
                           {isNext && <span className="text-[10px] px-2 py-0.5 rounded-full bg-primary/10 text-primary font-semibold ml-auto">Next Recommended</span>}
                        </div>
                      </label>
                    );
                  })}
                </div>
              </div>

              <div className="flex gap-3">
                 <button onClick={() => setSelectedCrop(null)} className="flex-1 py-2.5 rounded-lg bg-muted text-muted-foreground text-sm font-medium">Cancel</button>
                 <button onClick={handleSaveStage} className="flex-1 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium">Save Changes</button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Divider */}
      <div className="border-t border-border/60" />

      {/* Estate Mapping Section */}
      <EstateMapping />
    </div>
  );
};

export default CommandCenter;
