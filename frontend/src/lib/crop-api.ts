import { apiFetch } from "@/lib/api";

export interface CropRecommendationRequest {
  location: string;
  month: number;
  budget: number;
  area: number;
}

export interface CropSuggestion {
  name: string;
  score: number;
  window: string;
  yield: string;
  risk: "low" | "medium" | "high";
  reason: string;
  isTop: boolean;
}

export interface ProcessedResponse {
  recommended: CropSuggestion[];
  avoid: CropSuggestion[];
}

const MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

const YIELD_MAP: Record<string, number> = {
  wheat: 4.2,
  chickpea: 2.1,
  mustard: 1.8,
  tomato: 25,
  pomegranate: 10,
  barley: 3.5,
  lentil: 1.5,
  cotton: 2.0,
  mango: 8.0,
  rice: 4.0,
  maize: 3.0,
  sugarcane: 70.0
};
const DEFAULT_YIELD = 5.0;

const COST_MAP: Record<string, number> = {
  wheat: 15000,
  chickpea: 12000,
  mustard: 10000,
  tomato: 30000,
  pomegranate: 50000,
  barley: 14000,
  lentil: 11000,
  cotton: 25000,
  mango: 40000,
  rice: 22000,
  maize: 16000,
  sugarcane: 45000
};
const DEFAULT_COST = 20000;

export function getSeason(month: number): string {
  // Kharif: June–September (6-9)
  if (month >= 6 && month <= 9) return "Kharif";
  // Zaid: April–May (4-5)
  if (month >= 4 && month <= 5) return "Zaid";
  // Rabi: October–March (10, 11, 12, 1, 2, 3)
  return "Rabi";
}

export async function fetchAndProcessCropData(req: CropRecommendationRequest): Promise<ProcessedResponse> {
  const data = await apiFetch<any>("/api/crops/recommend", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ location: req.location, month: req.month }),
  });

  if (!data.success) {
    throw new Error(data.message || "API returned an error");
  }

  const features = data.features || {};
  const correctSeason = getSeason(req.month);
  
  const suggestions: any[] = data.top_suggestions || [];
  const results: CropSuggestion[] = [];
  
  suggestions.forEach((sug) => {
    const cropName = sug.crop.toLowerCase();
    const confidence = sug.confidence;
    
    // Risk Logic
    let risk: "low" | "medium" | "high" = "high";
    if (confidence > 70) risk = "low";
    else if (confidence >= 40) risk = "medium";
    
    // Yield Estimation
    const yieldPerHa = YIELD_MAP[cropName] || DEFAULT_YIELD;
    const totalYield = (yieldPerHa * req.area).toFixed(1);
    
    // Explanation
    let reason = `Ideal for the ${correctSeason} season. `;
    if (features.temperature) reason += `Temperature (${features.temperature.toFixed(1)}°C) is suitable. `;
    if (features.rainfall !== undefined) {
      if (features.rainfall < 50) reason += `Low rainfall favors this crop. `;
      else reason += `Current rainfall patterns are acceptable. `;
    }
    if (features.ph) reason += `Soil pH (${features.ph}) matches requirements.`;
    
    results.push({
      name: sug.crop.charAt(0).toUpperCase() + sug.crop.slice(1),
      score: Number(confidence.toFixed(1)),
      window: `${MONTH_NAMES[req.month - 1]} - ${MONTH_NAMES[(req.month + 3) % 12]}`,
      yield: `${totalYield} tons`,
      risk,
      reason,
      isTop: false
    });
  });
  
  if (results.length > 0) {
    results.sort((a, b) => b.score - a.score);
  }
  
  let recommended = results.filter(r => r.risk !== "high");
  let avoid = results.filter(r => r.risk === "high");

  // If no crops have confidence > 40, show top 4 anyway
  if (recommended.length === 0 && avoid.length > 0) {
    recommended = avoid.slice(0, 4);
    avoid = avoid.slice(4);
  }

  if (recommended.length > 0) {
    recommended[0].isTop = true;
  }
  
  return {
    recommended,
    avoid
  };
}
