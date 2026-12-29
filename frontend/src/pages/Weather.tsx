import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Cloud, Droplets, Wind, Thermometer, AlertTriangle, MapPin, Plus, X, ChevronRight, Leaf, Loader2 } from "lucide-react";
import { fetchAndProcessCropData, ProcessedResponse, CropSuggestion } from "../lib/crop-api";

interface Location {
  id: string;
  name: string;
  temp: number;
  humidity: number;
  wind: number;
  rainfall: number;
  alerts: { text: string; severity: "low" | "medium" | "high" }[];
}

const mockLocations: Location[] = [
  {
    id: "1", name: "Nashik, Maharashtra", temp: 32, humidity: 65, wind: 12, rainfall: 0,
    alerts: [
      { text: "Heavy rainfall expected in 3 days — delay irrigation for cotton crops", severity: "high" },
      { text: "Temperature spike may affect flowering stage of tomato", severity: "medium" },
    ],
  },
  {
    id: "2", name: "Pune, Maharashtra", temp: 29, humidity: 72, wind: 8, rainfall: 2,
    alerts: [{ text: "Moderate humidity rise — watch for fungal risk on grape vines", severity: "low" }],
  },
];

const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];



const Weather = () => {
  const [locations, setLocations] = useState<Location[]>(mockLocations);
  const [showAddLocation, setShowAddLocation] = useState(false);
  const [newLocation, setNewLocation] = useState("");
  const [showPlanning, setShowPlanning] = useState(false);
  const [selectedMonth, setSelectedMonth] = useState<string | null>(null);
  const [planningLocation, setPlanningLocation] = useState("");
  const [budget, setBudget] = useState("");
  const [area, setArea] = useState("");
  const [showResults, setShowResults] = useState(false);
  const [showBudgetPopup, setShowBudgetPopup] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [apiResults, setApiResults] = useState<ProcessedResponse | null>(null);
  const [planningContext, setPlanningContext] = useState<any>(null);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const handleAddLocation = () => {
    if (!newLocation.trim()) return;
    const loc: Location = {
      id: Date.now().toString(), name: newLocation, temp: 28 + Math.round(Math.random() * 8),
      humidity: 50 + Math.round(Math.random() * 30), wind: 5 + Math.round(Math.random() * 15),
      rainfall: Math.round(Math.random() * 10), alerts: [],
    };
    setLocations([...locations, loc]);
    setNewLocation("");
    setShowAddLocation(false);
  };

  const handleMonthSelect = (month: string) => {
    setSelectedMonth(month);
    setShowBudgetPopup(true);
  };

  const handleAnalyze = async () => {
    setShowBudgetPopup(false);
    setShowResults(true);
    setApiResults(null);

    if (!planningLocation.trim()) {
      setApiError("Please enter a location before analyzing.");
      return;
    }
    if (!selectedMonth) {
      setApiError("Please select a month before analyzing.");
      return;
    }
    
    setIsLoading(true);
    setApiError(null);

    const monthNum = months.indexOf(selectedMonth) + 1;
    const req = {
      location: planningLocation,
      month: monthNum,
      budget: parseFloat(budget) || 50000,
      area: parseFloat(area) || 1
    };
    
    setPlanningContext(req);

    try {
      const data = await fetchAndProcessCropData(req);
      setApiResults(data);
    } catch (err: any) {
      setApiError(err.message || "Failed to analyze data. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const handlePredictAnother = () => {
    setApiResults(null);
    setPlanningLocation("");
    setShowResults(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleAddToCommandCenter = (crop: CropSuggestion) => {
    if (!planningContext) return;
    
    const newEntry = {
      id: Date.now().toString(),
      crop: crop.name,
      confidence: crop.score,
      location: planningContext.location,
      area: planningContext.area,
      budget: planningContext.budget,
      date: new Date().toISOString().split('T')[0],
      stage: "Planned"
    };

    const existingData = JSON.parse(localStorage.getItem("commandCenter") || "[]");
    
    const isDuplicate = existingData.some((entry: any) => 
      entry.crop === newEntry.crop && 
      entry.location === newEntry.location &&
      entry.date === newEntry.date
    );

    if (!isDuplicate) {
      console.log("ADDING:", newEntry);
      existingData.push(newEntry);
      localStorage.setItem("commandCenter", JSON.stringify(existingData));
    }

    setToastMessage("Crop added successfully 🌱");
    setTimeout(() => setToastMessage(null), 3000);
  };

  const severityColor = (s: string) =>
    s === "high" ? "bg-destructive/10 text-destructive border-destructive/20" :
    s === "medium" ? "bg-accent/10 text-accent-foreground border-accent/30" :
    "bg-secondary text-secondary-foreground border-border";

  const riskColor = (r: string) =>
    r === "high" ? "text-destructive" : r === "medium" ? "text-agro-amber" : "text-primary";

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-heading font-bold text-foreground">Weather Intelligence</h1>
          <p className="text-sm text-muted-foreground mt-1">Monitor conditions & plan crops based on weather data</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={() => setShowPlanning(!showPlanning)}
            className="flex items-center gap-2 px-4 py-2 rounded-lg gold-gradient text-accent-foreground text-sm font-medium"
          >
            <Leaf className="w-4 h-4" /> Crop Planning
          </button>
          <button
            onClick={() => setShowAddLocation(true)}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium"
          >
            <Plus className="w-4 h-4" /> Add Location
          </button>
        </div>
      </div>

      {/* Add Location Modal */}
      <AnimatePresence>
        {showAddLocation && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-foreground/20 flex items-center justify-center p-4">
            <motion.div initial={{ scale: 0.95 }} animate={{ scale: 1 }} exit={{ scale: 0.95 }} className="glass-panel rounded-2xl p-6 w-full max-w-sm">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-heading font-semibold text-foreground">Add Location</h3>
                <button onClick={() => setShowAddLocation(false)}><X className="w-5 h-5 text-muted-foreground" /></button>
              </div>
              <input value={newLocation} onChange={(e) => setNewLocation(e.target.value)} placeholder="e.g. Nagpur, Maharashtra"
                className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 mb-4 text-foreground" />
              <button onClick={handleAddLocation} className="w-full py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium">Add Monitoring Zone</button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Monitoring Cards */}
      <div className="grid md:grid-cols-2 gap-5">
        {locations.map((loc) => (
          <motion.div key={loc.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-panel rounded-xl p-5">
            <div className="flex items-center gap-2 mb-4">
              <MapPin className="w-4 h-4 text-primary" />
              <h3 className="font-heading font-semibold text-foreground text-sm">{loc.name}</h3>
            </div>
            <div className="grid grid-cols-4 gap-3 mb-4">
              {[
                { icon: Thermometer, label: "Temp", value: `${loc.temp}°C` },
                { icon: Droplets, label: "Humidity", value: `${loc.humidity}%` },
                { icon: Wind, label: "Wind", value: `${loc.wind} km/h` },
                { icon: Cloud, label: "Rain", value: `${loc.rainfall} mm` },
              ].map((m, i) => (
                <div key={i} className="text-center p-2 rounded-lg bg-muted/50">
                  <m.icon className="w-4 h-4 mx-auto text-muted-foreground mb-1" />
                  <p className="text-xs text-muted-foreground">{m.label}</p>
                  <p className="text-sm font-bold text-foreground">{m.value}</p>
                </div>
              ))}
            </div>
            {loc.alerts.length > 0 && (
              <div className="space-y-2">
                {loc.alerts.map((alert, i) => (
                  <div key={i} className={`flex items-start gap-2 p-3 rounded-lg border text-xs ${severityColor(alert.severity)}`}>
                    <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0 mt-0.5" />
                    <span>{alert.text}</span>
                  </div>
                ))}
              </div>
            )}
          </motion.div>
        ))}
      </div>

      {/* Crop Planning Section */}
      <AnimatePresence>
        {showPlanning && (
          <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }} className="overflow-hidden">
            <div className="glass-panel rounded-xl p-6">
              <h3 className="font-heading font-semibold text-foreground mb-4">Weather-Based Crop Planning</h3>

              {/* Step 1: Location */}
              <div className="mb-4">
                <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Step 1: Location</label>
                <input value={planningLocation} onChange={(e) => setPlanningLocation(e.target.value)}
                  placeholder="Enter city or state (e.g. Punjab, Pune)"
                  className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground" />
              </div>

              {/* Step 2: Month */}
              <div>
                <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Step 2: Planting Month</label>
                <div className="grid grid-cols-6 md:grid-cols-12 gap-2">
                  {months.map((m) => (
                    <button key={m} onClick={() => handleMonthSelect(m)}
                      className={`py-2 rounded-lg text-xs font-medium transition-colors ${selectedMonth === m ? "bg-primary text-primary-foreground" : "bg-muted text-muted-foreground hover:bg-secondary"}`}>
                      {m}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Budget Popup */}
      <AnimatePresence>
        {showBudgetPopup && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-foreground/20 flex items-center justify-center p-4">
            <motion.div initial={{ scale: 0.95 }} animate={{ scale: 1 }} exit={{ scale: 0.95 }} className="glass-panel rounded-2xl p-6 w-full max-w-sm">
              <h3 className="font-heading font-semibold text-foreground mb-4">Planning Details</h3>
              <div className="space-y-4">
                <div>
                  <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Available Budget (₹)</label>
                  <input value={budget} onChange={(e) => setBudget(e.target.value)} placeholder="e.g. 50000"
                    className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground" />
                </div>
                <div>
                  <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Area Size (hectares)</label>
                  <input value={area} onChange={(e) => setArea(e.target.value)} placeholder="e.g. 5"
                    className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground" />
                </div>
                <div className="flex gap-3">
                  <button onClick={() => setShowBudgetPopup(false)} className="flex-1 py-2.5 rounded-lg bg-muted text-muted-foreground text-sm font-medium">Cancel</button>
                  <button onClick={handleAnalyze} className="flex-1 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium">Analyze</button>
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Crop Results */}
      <AnimatePresence>
        {showResults && (
          <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-panel rounded-xl p-6 mt-4">
            <h3 className="font-heading font-semibold text-foreground mb-4">
              Recommended Crops for {selectedMonth} · {planningLocation || "Your Region"}
            </h3>
            
            {isLoading && (
              <div className="flex flex-col items-center justify-center py-10">
                <Loader2 className="w-8 h-8 text-primary animate-spin mb-3" />
                <p className="text-sm text-muted-foreground">Analyzing soil, weather, and budget data...</p>
              </div>
            )}

            {apiError && !isLoading && (
              <div className="p-4 rounded-lg bg-destructive/10 border border-destructive/20 text-destructive text-sm flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 flex-shrink-0" /> {apiError}
              </div>
            )}

            {apiResults && !isLoading && (
              <>
                <div className="grid md:grid-cols-2 gap-4 mb-6">
                  {apiResults.recommended.length === 0 && (
                     <p className="text-sm text-muted-foreground col-span-2">Low confidence recommendations available</p>
                  )}
                  {apiResults.recommended.map((crop, i) => (
                    <motion.div key={i} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }}
                      className={`glass-panel rounded-xl p-5 hover:shadow-md transition-all border ${crop.isTop ? 'border-primary/50 bg-primary/5' : 'border-border/50'}`}>
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center gap-2">
                          <h4 className="font-heading font-bold text-foreground text-lg">{crop.name}</h4>
                          {crop.isTop && <span className="px-2 py-0.5 rounded-full bg-primary text-primary-foreground text-[10px] font-bold uppercase">Top Pick</span>}
                        </div>
                        <span className="text-xs font-bold text-gradient-gold">{crop.score}% match</span>
                      </div>
                      
                      {/* Progress Bar */}
                      <div className="w-full h-1.5 bg-muted rounded-full mb-4 overflow-hidden">
                         <div className="h-full bg-gradient-to-r from-primary to-emerald-400 rounded-full transition-all duration-1000" style={{ width: `${crop.score}%` }} />
                      </div>
                      
                      <div className="grid grid-cols-3 gap-3 mb-3 text-xs">
                        <div><span className="text-muted-foreground">Window</span><p className="font-medium text-foreground">{crop.window}</p></div>
                        <div><span className="text-muted-foreground">Est. Yield</span><p className="font-medium text-foreground">{crop.yield}</p></div>
                        <div><span className="text-muted-foreground">Risk</span><p className={`font-medium capitalize ${riskColor(crop.risk)}`}>{crop.risk}</p></div>
                      </div>
                      
                      <p className="text-xs text-muted-foreground mb-4 bg-secondary/30 p-2.5 rounded-lg leading-relaxed">{crop.reason}</p>
                      
                      <button onClick={() => handleAddToCommandCenter(crop)} className="w-full py-2 rounded-lg bg-primary/10 text-primary hover:bg-primary hover:text-primary-foreground text-xs font-medium flex items-center justify-center gap-1 transition-colors">
                        Add to Command Center <ChevronRight className="w-3 h-3" />
                      </button>
                    </motion.div>
                  ))}
                </div>

                {apiResults.avoid.length > 0 && (
                   <div className="mt-8 pt-6 border-t border-border/50">
                     <h4 className="font-heading font-semibold text-foreground mb-3 flex items-center gap-2">
                       <AlertTriangle className="w-4 h-4 text-destructive" /> Crops to Avoid
                     </h4>
                     <div className="grid md:grid-cols-2 gap-4">
                       {apiResults.avoid.map((crop, i) => (
                         <div key={i} className="p-4 rounded-xl border border-destructive/20 bg-destructive/5 opacity-80">
                           <div className="flex items-center justify-between mb-2">
                              <h5 className="font-bold text-foreground text-sm">{crop.name}</h5>
                              <span className="text-xs font-bold text-destructive">{crop.score}% match</span>
                           </div>
                           <p className="text-[11px] text-muted-foreground leading-relaxed">{crop.reason}</p>
                         </div>
                       ))}
                     </div>
                   </div>
                )}
                
                <div className="mt-8 flex justify-center">
                  <button onClick={handlePredictAnother} className="px-6 py-2.5 rounded-lg border border-border hover:bg-muted text-foreground text-sm font-medium transition-colors flex items-center gap-2">
                    🔁 Predict Another Location
                  </button>
                </div>
              </>
            )}
          </motion.div>
        )}
      </AnimatePresence>
      
      <AnimatePresence>
        {toastMessage && (
          <motion.div initial={{ opacity: 0, y: 50 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 50 }}
            className="fixed bottom-6 right-6 z-50 bg-primary text-primary-foreground px-6 py-3 rounded-lg shadow-xl font-medium flex items-center gap-2">
            {toastMessage}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default Weather;
