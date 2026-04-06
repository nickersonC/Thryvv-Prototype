import type { InsightSection } from "../services/api/aiInsights.api";

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
  summary?: string;
  sections?: InsightSection[];
  timestamp: number;
};

export type ChatState = {
  messages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
  activeInsightMessageId: string | null;
};

export type GuidedPrompt = {
  key: string;
  label: string;
  promptType: string;
};

export const GUIDED_PROMPTS: GuidedPrompt[] = [
  { key: "overview", label: "Wellbeing overview", promptType: "overview" },
  { key: "burnout", label: "What's driving burnout?", promptType: "burnout" },
  { key: "risk", label: "Which areas are most at risk?", promptType: "risk" },
  { key: "priority", label: "What should we prioritise?", promptType: "priority" },
];
