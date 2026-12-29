import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Upload, Camera, Search, Microscope, ShieldCheck, Bug, ChevronRight, AlertTriangle } from "lucide-react";
import { diagnoseLeaf, type Diagnosis, type RemedyLanguage } from "@/services/diseaseService";

const diseases = [
  { name: "Late Blight", crops: ["Tomato", "Potato"], symptoms: "Dark water-soaked lesions on leaves", emoji: "🍂" },
  { name: "Powdery Mildew", crops: ["Wheat", "Grapes"], symptoms: "White powdery coating on leaf surface", emoji: "🌫️" },
  { name: "Bacterial Wilt", crops: ["Tomato", "Pepper"], symptoms: "Sudden wilting of entire plant without yellowing", emoji: "🥀" },
  { name: "Leaf Rust", crops: ["Wheat", "Barley"], symptoms: "Orange-brown pustules on leaf surfaces", emoji: "🍁" },
  { name: "Downy Mildew", crops: ["Cucumber", "Grapes"], symptoms: "Yellow spots on upper leaf, fuzzy growth below", emoji: "💧" },
  { name: "Fusarium Wilt", crops: ["Banana", "Tomato"], symptoms: "Yellowing and wilting starting from lower leaves", emoji: "🌿" },
];

const LANGUAGES: { value: RemedyLanguage; label: string }[] = [
  { value: "en", label: "English" },
  { value: "hi", label: "हिन्दी" },
  { value: "pa", label: "ਪੰਜਾਬੀ" },
];

const percent = (value: number) => `${Math.round(value * 100)}%`;

const RemedyList = ({ title, items }: { title: string; items: string[] }) =>
  items.length > 0 && (
    <div>
      <p className="text-xs text-muted-foreground mb-1">{title}</p>
      <ul className="list-disc pl-4 space-y-1 text-sm text-foreground">
        {items.map((item) => <li key={item}>{item}</li>)}
      </ul>
    </div>
  );

interface DiagnosisResultProps {
  diagnosis: Diagnosis;
  language: RemedyLanguage;
  isLoading: boolean;
  onLanguageChange: (language: RemedyLanguage) => void;
}

const DiagnosisResult = ({ diagnosis, language, isLoading, onLanguageChange }: DiagnosisResultProps) => {
  const { prediction, alternatives, remedy } = diagnosis;
  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mt-6 p-5 rounded-xl bg-secondary/50 border border-border space-y-4">
      <h3 className="font-heading font-semibold text-foreground">Diagnosis Result</h3>
      {diagnosis.is_uncertain && (
        <p className="flex items-start gap-2 text-sm text-foreground">
          <AlertTriangle className="w-4 h-4 mt-0.5 flex-shrink-0 text-agro-amber" />
          The model is not sure about this photo. Try a clear, close photo of a single leaf.
        </p>
      )}
      <div className="grid md:grid-cols-3 gap-4">
        {[["Crop", prediction.crop], ["Condition", prediction.condition], ["Model confidence", percent(prediction.confidence)]].map(([label, value]) => (
          <div key={label}>
            <p className="text-xs text-muted-foreground mb-1">{label}</p>
            <p className="text-sm font-bold text-foreground">{value}</p>
          </div>
        ))}
      </div>
      <p className="text-xs text-muted-foreground">
        Other possibilities: {alternatives.map((a) => `${a.crop} ${a.condition} (${percent(a.confidence)})`).join(", ")}
      </p>
      {remedy ? (
        <div className="space-y-4">
          <label className="flex items-center gap-2 text-xs text-muted-foreground">
            Treatment language
            <select value={language} disabled={isLoading} onChange={(e) => onLanguageChange(e.target.value as RemedyLanguage)}
              className="bg-card border rounded-md px-2 py-1 text-sm text-foreground">
              {LANGUAGES.map((l) => <option key={l.value} value={l.value}>{l.label}</option>)}
            </select>
          </label>
          <RemedyList title="Symptoms" items={remedy.symptoms} />
          <RemedyList title="Chemical control" items={remedy.chemical_control} />
          <RemedyList title="Organic remedies" items={remedy.organic_remedies} />
          <RemedyList title="Prevention" items={remedy.prevention} />
          <p className="text-xs text-muted-foreground">{remedy.helpline}</p>
        </div>
      ) : (
        <p className="text-sm text-foreground">
          {diagnosis.is_healthy
            ? "No disease was detected, so no treatment is suggested."
            : "Treatment advice for this disease is not available yet. Call the Kisan Call Centre on 1800-180-1551."}
        </p>
      )}
      <p className="text-xs text-muted-foreground">This is an automated estimate. Confirm with an agriculture officer before spraying.</p>
    </motion.div>
  );
};

const Clinic = () => {
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [diagnosis, setDiagnosis] = useState<Diagnosis | null>(null);
  const [language, setLanguage] = useState<RemedyLanguage>("en");
  const [error, setError] = useState<string | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    if (!uploadedFile) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(uploadedFile);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [uploadedFile]);

  const selectFile = (file: File | null) => {
    setUploadedFile(file);
    setDiagnosis(null);
    setError(null);
  };

  const analyze = async (remedyLanguage: RemedyLanguage) => {
    if (!uploadedFile) return;
    setIsAnalyzing(true);
    setError(null);
    try {
      setDiagnosis(await diagnoseLeaf(uploadedFile, remedyLanguage));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Diagnosis failed. Please try again.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleLanguageChange = (next: RemedyLanguage) => {
    setLanguage(next);
    if (diagnosis) void analyze(next);
  };

  const filteredDiseases = diseases.filter((d) =>
    d.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    d.crops.some((c) => c.toLowerCase().includes(searchQuery.toLowerCase()))
  );

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-heading font-bold text-foreground">Agro-Clinic Pathologist</h1>
        <p className="text-sm text-muted-foreground mt-1">AI-powered disease diagnosis and treatment recommendations</p>
      </div>

      {/* Patient Guide */}
      <div className="grid md:grid-cols-3 gap-4">
        {[
          { step: 1, icon: Camera, title: "Capture", desc: "Take a clear photo of the affected leaf" },
          { step: 2, icon: Upload, title: "Upload", desc: "Upload the specimen for analysis" },
          { step: 3, icon: Microscope, title: "Diagnose", desc: "Get AI-powered instant diagnosis" },
        ].map((s) => (
          <div key={s.step} className="glass-panel rounded-xl p-5 flex items-start gap-3">
            <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
              <span className="text-xs font-bold text-primary">{s.step}</span>
            </div>
            <div>
              <h3 className="text-sm font-medium text-foreground">{s.title}</h3>
              <p className="text-xs text-muted-foreground">{s.desc}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Upload Area */}
      <div className="glass-panel rounded-xl p-8">
        <div className="border-2 border-dashed border-border rounded-xl p-8 text-center">
          {uploadedFile ? (
            <div className="space-y-4">
              {previewUrl && (
                <img src={previewUrl} alt="Uploaded leaf" className="w-40 h-40 mx-auto rounded-xl object-cover" />
              )}
              <p className="text-sm font-medium text-foreground">{uploadedFile.name}</p>
              <div className="flex items-center justify-center gap-1 text-xs text-muted-foreground">
                <ShieldCheck className="w-3.5 h-3.5 text-primary" /> Used only for this diagnosis, not stored
              </div>
              <div className="flex items-center justify-center gap-3">
                {!diagnosis && (
                  <button onClick={() => analyze(language)} disabled={isAnalyzing}
                    className="px-6 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors disabled:opacity-60">
                    {isAnalyzing ? "Analyzing..." : "Analyze Specimen"}
                  </button>
                )}
                <button onClick={() => selectFile(null)} disabled={isAnalyzing}
                  className="px-4 py-2.5 rounded-lg border border-border text-foreground text-sm font-medium hover:bg-muted transition-colors disabled:opacity-60">
                  Choose another photo
                </button>
              </div>
            </div>
          ) : (
            <label className="cursor-pointer block space-y-3">
              <Upload className="w-10 h-10 mx-auto text-muted-foreground/40" />
              <p className="text-sm text-muted-foreground">Click to upload a leaf photo (corn, paddy, potato, tomato or wheat)</p>
              <input type="file" accept="image/*" onChange={(e) => selectFile(e.target.files?.[0] ?? null)} className="sr-only" />
              <span className="inline-block px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium">
                Upload Image
              </span>
            </label>
          )}
        </div>

        {error && <p role="alert" className="mt-4 text-sm text-destructive text-center">{error}</p>}

        {diagnosis && (
          <DiagnosisResult diagnosis={diagnosis} language={language} isLoading={isAnalyzing} onLanguageChange={handleLanguageChange} />
        )}
      </div>

      {/* Encyclopedia */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-heading font-semibold text-foreground text-lg">Encyclopedia of Pathologies</h3>
          <div className="relative w-64">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
            <input value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} placeholder="Search diseases or crops..."
              className="w-full bg-card rounded-lg pl-10 pr-4 py-2 text-sm outline-none focus:ring-2 focus:ring-primary/30 border text-foreground" />
          </div>
        </div>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredDiseases.map((d, i) => (
            <motion.div key={i} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}
              className="glass-panel rounded-xl p-5 hover:shadow-md transition-shadow cursor-pointer group">
              <div className="flex items-center gap-3 mb-3">
                <span className="text-2xl">{d.emoji}</span>
                <div>
                  <h4 className="font-heading font-semibold text-foreground text-sm">{d.name}</h4>
                  <p className="text-[10px] text-muted-foreground">{d.crops.join(" · ")}</p>
                </div>
              </div>
              <p className="text-xs text-muted-foreground mb-3">{d.symptoms}</p>
              <div className="flex items-center gap-1 text-xs text-primary font-medium group-hover:gap-2 transition-all">
                <Bug className="w-3 h-3" /> Quick cure <ChevronRight className="w-3 h-3" />
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Clinic;
