import { apiFetch } from "@/lib/api";

export type RemedyLanguage = "en" | "hi" | "pa";

export interface ClassScore {
  class_name: string;
  crop: string;
  condition: string;
  confidence: number;
}

export interface Diagnosis {
  prediction: ClassScore;
  alternatives: ClassScore[];
  is_healthy: boolean;
  is_uncertain: boolean;
  remedy: {
    symptoms: string[];
    chemical_control: string[];
    organic_remedies: string[];
    prevention: string[];
    helpline: string;
  } | null;
}

export const diagnoseLeaf = (image: File, language: RemedyLanguage) => {
  const body = new FormData();
  body.append("image", image);
  body.append("language", language);
  return apiFetch<Diagnosis>("/api/disease/predict", { method: "POST", body });
};
