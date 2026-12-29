import { useState, useRef, useCallback, useMemo, memo } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, MapPin, Ruler, Droplets, Trees, X, Trash2, Map as MapIcon, FileText, LocateFixed } from "lucide-react";
import { useJsApiLoader, GoogleMap, DrawingManager, Marker } from "@react-google-maps/api";

// ── Static constants — defined at module level, never re-created ─────────────
interface Plot {
  id: string;
  name: string;
  location: string;
  area: number;
  areaUnit: "acres" | "hectares";
  soilType: string;
  irrigationType: string;
}

const soilTypes = ["Alluvial", "Black (Regur)", "Red", "Laterite", "Sandy", "Clayey", "Loamy"];
const irrigationTypes = ["Drip", "Sprinkler", "Flood", "Rain-fed", "Canal", "Borewell"];

const mockPlots: Plot[] = [
  { id: "1", name: "North Field", location: "Nashik, Maharashtra", area: 8.5, areaUnit: "acres", soilType: "Black (Regur)", irrigationType: "Drip" },
  { id: "2", name: "River Block", location: "Pune, Maharashtra", area: 3.2, areaUnit: "hectares", soilType: "Alluvial", irrigationType: "Canal" },
];

// Defined at module level — referentially stable, never triggers GoogleMap re-render.
const GMAP_LIBRARIES: ("drawing" | "geometry")[] = ["drawing", "geometry"];
const DEFAULT_CENTER = { lat: 20.5937, lng: 78.9629 };
const MAP_CONTAINER_STYLE: React.CSSProperties = {
  width: "100%",
  height: "380px",
  pointerEvents: "auto",
};

// ── Component ────────────────────────────────────────────────────────────────
const EstateMapping = memo(() => {
  // ── useJsApiLoader — replaces LoadScript ────────────────────────────────
  // useJsApiLoader is a hook-based alternative that does NOT inject a new
  // script tag on every mount/unmount. The script is loaded once globally.
  const { isLoaded: mapsLoaded } = useJsApiLoader({
    googleMapsApiKey: import.meta.env.VITE_GOOGLE_MAPS_API_KEY as string,
    libraries: GMAP_LIBRARIES,
  });

  // ── Core state ──────────────────────────────────────────────────────────
  const [plots, setPlots] = useState<Plot[]>(mockPlots);
  const [showAddModal, setShowAddModal] = useState(false);
  const [addMode, setAddMode] = useState<"select" | "manual" | "map">("select");
  const [form, setForm] = useState({
    name: "", location: "", area: "",
    areaUnit: "acres" as "acres" | "hectares",
    soilType: "", irrigationType: "",
  });
  const [errors, setErrors] = useState<Record<string, string>>({});

  // ── Map drawing state ───────────────────────────────────────────────────
  const [drawnAreaSqm, setDrawnAreaSqm] = useState<number | null>(null);
  const [drawnCoords, setDrawnCoords] = useState<{ lat: number; lng: number }[]>([]);
  const activePolygonRef = useRef<google.maps.Polygon | null>(null);

  // mapReady: useRef persists across modal close/reopen; mapsLoaded from
  // useJsApiLoader handles first-load; mapReadyRef handles GoogleMap.onLoad.
  const mapReadyRef = useRef(false);
  const [mapReady, setMapReady] = useState(false);

  // ── Locate Me state ─────────────────────────────────────────────────────
  const mapInstanceRef = useRef<google.maps.Map | null>(null);
  const [userLocation, setUserLocation] = useState<{ lat: number; lng: number } | null>(null);
  const [locating, setLocating] = useState(false);

  // ── Memoized static objects passed to GoogleMap ─────────────────────────
  // New object identity on every render causes GoogleMap to re-render the
  // entire map canvas — very expensive. useMemo makes them referentially stable.
  const mapOptions = useMemo<google.maps.MapOptions>(() => ({
    tilt: 0,
    mapTypeControl: true,
    streetViewControl: false,
    fullscreenControl: true,
    gestureHandling: "greedy",
    draggable: true,
    clickableIcons: false,       // disables expensive icon-hit-testing on tiles
  }), []);

  // DrawingManager options: memoized so the manager never re-mounts on re-render.
  const drawingManagerOptions = useMemo(() => {
    if (!mapsLoaded) return {};
    return {
      drawingMode: window.google.maps.drawing.OverlayType.POLYGON,
      drawingControl: true,
      drawingControlOptions: {
        position: window.google.maps.ControlPosition.TOP_CENTER,
        drawingModes: [window.google.maps.drawing.OverlayType.POLYGON],
      },
      polygonOptions: {
        fillColor: "#22c55e",
        fillOpacity: 0.25,
        strokeColor: "#16a34a",
        strokeWeight: 2,
        editable: true,
        draggable: false,
      },
    };
  }, [mapsLoaded]); // recalculate only when the Maps JS first loads

  // Locate Me button style — stable object, avoids creating on every render.
  const locateBtnStyle = useMemo<React.CSSProperties>(() => ({
    position: "absolute",
    top: 10,
    right: 10,
    zIndex: 10,
    display: "flex",
    alignItems: "center",
    gap: 6,
    padding: "6px 12px",
    borderRadius: 8,
    background: "white",
    border: "1px solid #e2e8f0",
    boxShadow: "0 2px 6px rgba(0,0,0,0.25)",
    fontSize: 12,
    fontWeight: 500,
    color: "#334155",
    transition: "opacity 0.2s",
    pointerEvents: "auto",
  }), []);

  // ── Callbacks ────────────────────────────────────────────────────────────
  const markMapReady = useCallback(() => {
    if (!mapReadyRef.current) {
      mapReadyRef.current = true;
      setMapReady(true);
    }
  }, []);

  const handleMapLoad = useCallback((mapInstance: google.maps.Map) => {
    mapInstanceRef.current = mapInstance;
    markMapReady();
  }, [markMapReady]);

  const handlePolygonComplete = useCallback((polygon: google.maps.Polygon) => {
    // Remove previous polygon so only one exists at a time.
    if (activePolygonRef.current) {
      activePolygonRef.current.setMap(null);
    }
    activePolygonRef.current = polygon;

    // Extract coordinates.
    const path = polygon.getPath();
    const coords: { lat: number; lng: number }[] = [];
    for (let i = 0; i < path.getLength(); i++) {
      const pt = path.getAt(i);
      coords.push({ lat: pt.lat(), lng: pt.lng() });
    }
    setDrawnCoords(coords);

    // Area calculation runs once here — never on re-render.
    const areaSqm = window.google.maps.geometry.spherical.computeArea(path);
    setDrawnAreaSqm(areaSqm);

    console.log("[EstateMapping] Polygon coordinates:", coords);
    console.log("[EstateMapping] Area (m²):", areaSqm, "| Area (acres):", (areaSqm / 4046.856).toFixed(4));
  }, []);

  const handleLocateMe = useCallback(() => {
    if (!navigator.geolocation) {
      console.warn("[EstateMapping] Geolocation is not supported by this browser.");
      return;
    }
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const pos = { lat: position.coords.latitude, lng: position.coords.longitude };
        setUserLocation(pos);
        if (mapInstanceRef.current) {
          mapInstanceRef.current.panTo(pos);
          mapInstanceRef.current.setZoom(15);
        }
        setLocating(false);
        console.log("[EstateMapping] User location:", pos);
      },
      (err) => {
        console.error("[EstateMapping] Geolocation error:", err.message);
        setLocating(false);
      },
      { enableHighAccuracy: true, timeout: 10000 }
    );
  }, []);

  const validate = useCallback(() => {
    const e: Record<string, string> = {};
    if (!form.name.trim()) e.name = "Plot name is required";
    if (!form.area || isNaN(Number(form.area)) || Number(form.area) <= 0) e.area = "Enter a valid area";
    setErrors(e);
    return Object.keys(e).length === 0;
  }, [form.name, form.area]);

  const handleSave = useCallback(() => {
    if (!validate()) return;
    const plot: Plot = {
      id: Date.now().toString(),
      name: form.name,
      location: form.location || "Not specified",
      area: Number(form.area),
      areaUnit: form.areaUnit,
      soilType: form.soilType || "Not specified",
      irrigationType: form.irrigationType || "Not specified",
    };
    setPlots((prev) => [...prev, plot]);
    resetModal();
  }, [validate, form]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleDelete = useCallback((id: string) => {
    setPlots((prev) => prev.filter((p) => p.id !== id));
  }, []);

  const handleSaveFromMap = useCallback(() => {
    if (!form.name.trim()) {
      setErrors({ name: "Plot name is required" });
      return;
    }
    const areaAcres = drawnAreaSqm !== null ? drawnAreaSqm / 4046.856 : 0;
    const plot: Plot = {
      id: Date.now().toString(),
      name: form.name,
      location:
        drawnCoords.length > 0
          ? `${drawnCoords[0].lat.toFixed(4)}, ${drawnCoords[0].lng.toFixed(4)}`
          : "Mapped via satellite",
      area: parseFloat(areaAcres.toFixed(3)),
      areaUnit: "acres",
      soilType: form.soilType || "Not specified",
      irrigationType: form.irrigationType || "Not specified",
    };
    setPlots((prev) => [...prev, plot]);
    resetModal();
  }, [form, drawnAreaSqm, drawnCoords]); // eslint-disable-line react-hooks/exhaustive-deps

  const resetModal = useCallback(() => {
    if (activePolygonRef.current) {
      activePolygonRef.current.setMap(null);
      activePolygonRef.current = null;
    }
    setDrawnAreaSqm(null);
    setDrawnCoords([]);
    setUserLocation(null);
    setShowAddModal(false);
    setAddMode("select");
    setForm({ name: "", location: "", area: "", areaUnit: "acres", soilType: "", irrigationType: "" });
    setErrors({});
  }, []);

  const openModal = useCallback(() => setShowAddModal(true), []);
  const goToSelect = useCallback(() => setAddMode("select"), []);
  const goToManual = useCallback(() => setAddMode("manual"), []);
  const goToMap = useCallback(() => setAddMode("map"), []);

  // ── Render ───────────────────────────────────────────────────────────────
  return (
    <div className="space-y-6">
      {/* Section Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-heading font-bold text-foreground flex items-center gap-2">
            <MapIcon className="w-5 h-5 text-primary" />
            Estate Mapping
          </h2>
          <p className="text-sm text-muted-foreground mt-1">Map, measure, and manage your farmland digitally.</p>
        </div>
        <button
          onClick={openModal}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors"
        >
          <Plus className="w-4 h-4" /> Add Plot
        </button>
      </div>

      {/* Plot Cards */}
      {plots.length === 0 ? (
        <div className="glass-panel rounded-xl p-10 text-center">
          <MapIcon className="w-10 h-10 text-muted-foreground/40 mx-auto mb-3" />
          <p className="text-sm text-muted-foreground">No plots added yet. Click <span className="text-primary font-medium">+ Add Plot</span> to get started.</p>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {plots.map((plot) => (
            <motion.div
              key={plot.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="glass-panel rounded-xl p-5 hover:shadow-md transition-shadow group"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-2.5">
                  <div className="w-9 h-9 rounded-lg bg-primary/10 flex items-center justify-center">
                    <MapPin className="w-4 h-4 text-primary" />
                  </div>
                  <div>
                    <h3 className="font-heading font-bold text-foreground text-sm">{plot.name}</h3>
                    <p className="text-xs text-muted-foreground">{plot.location}</p>
                  </div>
                </div>
                <button
                  onClick={() => handleDelete(plot.id)}
                  className="opacity-0 group-hover:opacity-100 transition-opacity p-1.5 rounded-md hover:bg-destructive/10 text-muted-foreground hover:text-destructive"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>

              <div className="space-y-2">
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <Ruler className="w-3 h-3" />
                  <span className="text-foreground font-medium">{plot.area} {plot.areaUnit}</span>
                </div>
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <Trees className="w-3 h-3" />
                  <span>{plot.soilType}</span>
                </div>
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <Droplets className="w-3 h-3" />
                  <span>{plot.irrigationType}</span>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Add Plot Modal */}
      <AnimatePresence>
        {showAddModal && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 bg-foreground/20 backdrop-blur-sm flex items-center justify-center p-4"
            onClick={(e) => e.target === e.currentTarget && resetModal()}
          >
            <motion.div
              initial={{ scale: 0.95, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.95, opacity: 0 }}
              className={`glass-panel rounded-2xl w-full transition-all duration-300 ${
                addMode === "map"
                  ? "max-w-3xl max-h-[90vh] overflow-y-auto"
                  : "max-w-lg max-h-[90vh] overflow-y-auto"
              }`}
            >
              {/* Modal Header */}
              <div className="flex items-center justify-between p-6 pb-0">
                <h3 className="font-heading font-semibold text-foreground text-lg">
                  {addMode === "select" ? "Add New Plot" : addMode === "manual" ? "Manual Entry" : "Map Drawing"}
                </h3>
                <button onClick={resetModal} className="p-1 rounded-md hover:bg-muted">
                  <X className="w-5 h-5 text-muted-foreground" />
                </button>
              </div>

              <div className="p-6">
                {/* Mode Selection */}
                {addMode === "select" && (
                  <div className="space-y-3">
                    <p className="text-sm text-muted-foreground mb-4">How would you like to add your plot?</p>
                    <button
                      onClick={goToManual}
                      className="w-full flex items-center gap-4 p-4 rounded-xl border border-border bg-card hover:bg-muted/50 transition-colors text-left"
                    >
                      <div className="w-11 h-11 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0">
                        <FileText className="w-5 h-5 text-primary" />
                      </div>
                      <div>
                        <p className="font-medium text-foreground text-sm">Manual Entry</p>
                        <p className="text-xs text-muted-foreground mt-0.5">Enter plot details like name, area, soil type manually.</p>
                      </div>
                    </button>
                    <button
                      onClick={goToMap}
                      className="w-full flex items-center gap-4 p-4 rounded-xl border border-border bg-card hover:bg-muted/50 transition-colors text-left"
                    >
                      <div className="w-11 h-11 rounded-xl bg-accent/15 flex items-center justify-center flex-shrink-0">
                        <MapIcon className="w-5 h-5 text-accent" />
                      </div>
                      <div>
                        <p className="font-medium text-foreground text-sm">Draw on Map</p>
                        <p className="text-xs text-muted-foreground mt-0.5">Use Google Maps to draw your plot boundary and auto-calculate area.</p>
                      </div>
                    </button>
                  </div>
                )}

                {/* Manual Entry Form */}
                {addMode === "manual" && (
                  <div className="space-y-4">
                    <button onClick={goToSelect} className="text-xs text-primary font-medium hover:underline mb-2">
                      ← Back to options
                    </button>

                    <div>
                      <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Plot Name *</label>
                      <input
                        value={form.name}
                        onChange={(e) => setForm({ ...form, name: e.target.value })}
                        placeholder="e.g. North Field"
                        className={`w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground placeholder:text-muted-foreground/50 ${errors.name ? "ring-2 ring-destructive/40" : ""}`}
                      />
                      {errors.name && <p className="text-xs text-destructive mt-1">{errors.name}</p>}
                    </div>

                    <div>
                      <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Location</label>
                      <input
                        value={form.location}
                        onChange={(e) => setForm({ ...form, location: e.target.value })}
                        placeholder="e.g. Nashik, Maharashtra"
                        className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground placeholder:text-muted-foreground/50"
                      />
                    </div>

                    <div>
                      <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Area *</label>
                      <div className="flex gap-2">
                        <input
                          value={form.area}
                          onChange={(e) => setForm({ ...form, area: e.target.value })}
                          placeholder="e.g. 5.5"
                          type="number"
                          step="0.1"
                          min="0"
                          className={`flex-1 bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground placeholder:text-muted-foreground/50 ${errors.area ? "ring-2 ring-destructive/40" : ""}`}
                        />
                        <div className="flex bg-muted rounded-lg overflow-hidden">
                          <button
                            type="button"
                            onClick={() => setForm({ ...form, areaUnit: "acres" })}
                            className={`px-3 py-2 text-xs font-medium transition-colors ${form.areaUnit === "acres" ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}
                          >
                            Acres
                          </button>
                          <button
                            type="button"
                            onClick={() => setForm({ ...form, areaUnit: "hectares" })}
                            className={`px-3 py-2 text-xs font-medium transition-colors ${form.areaUnit === "hectares" ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}
                          >
                            Hectares
                          </button>
                        </div>
                      </div>
                      {errors.area && <p className="text-xs text-destructive mt-1">{errors.area}</p>}
                    </div>

                    <div>
                      <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Soil Type</label>
                      <select
                        value={form.soilType}
                        onChange={(e) => setForm({ ...form, soilType: e.target.value })}
                        className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground"
                      >
                        <option value="">Select soil type (optional)</option>
                        {soilTypes.map((s) => <option key={s} value={s}>{s}</option>)}
                      </select>
                    </div>

                    <div>
                      <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Irrigation Type</label>
                      <select
                        value={form.irrigationType}
                        onChange={(e) => setForm({ ...form, irrigationType: e.target.value })}
                        className="w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground"
                      >
                        <option value="">Select irrigation type (optional)</option>
                        {irrigationTypes.map((t) => <option key={t} value={t}>{t}</option>)}
                      </select>
                    </div>

                    <button
                      onClick={handleSave}
                      className="w-full py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors mt-2"
                    >
                      Save Plot
                    </button>
                  </div>
                )}

                {/* Map Drawing Mode */}
                {addMode === "map" && (
                  <div className="space-y-4">
                    <button onClick={goToSelect} className="text-xs text-primary font-medium hover:underline mb-2">
                      ← Back to options
                    </button>

                    {/* Live Google Map with DrawingManager */}
                    {/* No overflow-hidden — it clips the drawing toolbar dropdown */}
                    <div className="rounded-xl border border-border" style={{ position: "relative", zIndex: 0 }}>

                      {/* Locate Me button — floats over map, top-right */}
                      <button
                        onClick={handleLocateMe}
                        disabled={locating}
                        title="Go to my location"
                        style={{
                          ...locateBtnStyle,
                          cursor: locating ? "wait" : "pointer",
                          opacity: locating ? 0.7 : 1,
                        }}
                      >
                        <LocateFixed
                          style={{
                            width: 14,
                            height: 14,
                            color: locating ? "#94a3b8" : "#2563eb",
                            animation: locating ? "spin 1s linear infinite" : "none",
                          }}
                        />
                        {locating ? "Locating…" : "Locate Me"}
                      </button>

                      {/* Map loading spinner (shown while Maps JS is fetching) */}
                      {!mapsLoaded ? (
                        <div className="bg-muted/50 h-[380px] flex items-center justify-center rounded-xl">
                          <div className="w-6 h-6 border-2 border-primary border-t-transparent rounded-full animate-spin" />
                        </div>
                      ) : (
                        <GoogleMap
                          mapContainerStyle={MAP_CONTAINER_STYLE}
                          center={DEFAULT_CENTER}
                          zoom={5}
                          mapTypeId="satellite"
                          onLoad={handleMapLoad}
                          onTilesLoaded={markMapReady}
                          options={mapOptions}
                        >
                          {/* DrawingManager — only mount after google is ready */}
                          {mapReady && (
                            <DrawingManager
                              options={drawingManagerOptions}
                              onPolygonComplete={handlePolygonComplete}
                            />
                          )}
                          {/* User location marker */}
                          {userLocation && <Marker position={userLocation} />}
                        </GoogleMap>
                      )}
                    </div>

                    {/* Area readout badge */}
                    {drawnAreaSqm !== null ? (
                      <div className="flex flex-wrap gap-2">
                        <span className="px-3 py-1.5 rounded-lg bg-primary/10 text-primary text-xs font-medium">
                          Area: {(drawnAreaSqm / 4046.856).toFixed(3)} acres
                        </span>
                        <span className="px-3 py-1.5 rounded-lg bg-primary/10 text-primary text-xs font-medium">
                          {(drawnAreaSqm / 10000).toFixed(4)} hectares
                        </span>
                        <span className="px-3 py-1.5 rounded-lg bg-muted text-muted-foreground text-xs">
                          {Math.round(drawnAreaSqm).toLocaleString()} m²
                        </span>
                      </div>
                    ) : (
                      <p className="text-xs text-muted-foreground italic flex items-center gap-1.5">
                        <MapIcon className="w-3.5 h-3.5" />
                        Draw a polygon on the map — area will be calculated automatically.
                      </p>
                    )}

                    {/* Plot details form for map mode */}
                    <div>
                      <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Plot Name *</label>
                      <input
                        value={form.name}
                        onChange={(e) => setForm({ ...form, name: e.target.value })}
                        placeholder="e.g. South Block A"
                        className={`w-full bg-muted rounded-lg px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground placeholder:text-muted-foreground/50 ${errors.name ? "ring-2 ring-destructive/40" : ""}`}
                      />
                      {errors.name && <p className="text-xs text-destructive mt-1">{errors.name}</p>}
                    </div>

                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Soil Type</label>
                        <select
                          value={form.soilType}
                          onChange={(e) => setForm({ ...form, soilType: e.target.value })}
                          className="w-full bg-muted rounded-lg px-3 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground"
                        >
                          <option value="">Optional</option>
                          {soilTypes.map((s) => <option key={s} value={s}>{s}</option>)}
                        </select>
                      </div>
                      <div>
                        <label className="text-xs font-medium text-muted-foreground mb-1.5 block">Irrigation</label>
                        <select
                          value={form.irrigationType}
                          onChange={(e) => setForm({ ...form, irrigationType: e.target.value })}
                          className="w-full bg-muted rounded-lg px-3 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30 text-foreground"
                        >
                          <option value="">Optional</option>
                          {irrigationTypes.map((t) => <option key={t} value={t}>{t}</option>)}
                        </select>
                      </div>
                    </div>

                    <button
                      onClick={handleSaveFromMap}
                      className="w-full py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors"
                    >
                      {drawnAreaSqm !== null ? "Save Plot from Map" : "Save Plot (no polygon drawn)"}
                    </button>
                  </div>
                )}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
});

EstateMapping.displayName = "EstateMapping";

export default EstateMapping;
