import { requestJson } from "./client.api";

export type InsightSection = {
  title: string;
  status: "good" | "caution" | "concern";
  insights: string[];
  recommendations: string[];
};

export type AIInsightsResponse = {
  text: string;
  summary: string;
  sections: InsightSection[];
};

export type AIChatRequest = {
  promptType?: string;
  userMessage?: string;
  startDate?: string;
  endDate?: string;
};

export const fetchAIInsights = async (
  req: AIChatRequest = {},
): Promise<AIInsightsResponse> => {
  const response = await requestJson<AIInsightsResponse>("/ai-insights/", {
    method: "POST",
    authRequired: false,
    includeAuthHeader: true,
    body: {
      prompt_type: req.promptType ?? "overview",
      user_message: req.userMessage,
      start_date: req.startDate,
      end_date: req.endDate,
    },
  });

  return response;
};
