import { apiFetch } from "@/lib/api";

export interface ChatResult {
  reply: string;
  detected_language: string;
  confidence: number | null;
}

/** The chatbot detects English, Hindi, Punjabi and Hinglish by itself. */
export const sendMessage = (message: string) =>
  apiFetch<ChatResult>("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
