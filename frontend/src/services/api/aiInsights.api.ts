import { requestJson } from "./client.api";

export type InsightSection = {
  title: string;
  status: "good" | "caution" | "concern";
  insights: string[];
  recommendations: string[];
};

export type AIInsightsResponse = {
  summary: string;
  sections: InsightSection[];
};

export const fetchAIInsights = async (
  startDate?: string,
  endDate?: string,
): Promise<AIInsightsResponse> => {
  const response = await requestJson<AIInsightsResponse>("/ai-insights/", {
    method: "POST",
    authRequired: false,
    includeAuthHeader: true,
    body: {
      start_date: startDate,
      end_date: endDate,
    },
  });

  return response;
};
