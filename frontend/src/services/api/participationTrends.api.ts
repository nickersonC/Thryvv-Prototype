import { TimeInterval } from "../../types/timeInterval";
import { ParticipationTrendsData } from "../../types/participationTrends";
import { requestJson } from "./client.api";

type ParticipationSummaryResponse = {
  chart_data?: ParticipationTrendsData["chartData"];
  segments?: ParticipationTrendsData["segments"];
  alert_text?: string;
};

const toISODate = (date: Date) => date.toISOString().split("T")[0];

export const fetchParticipationTrendsData = async (
  range: TimeInterval,
): Promise<ParticipationTrendsData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const response = await requestJson<ParticipationSummaryResponse>(
    "/participation-trends/",
    {
      authRequired: false,
      includeAuthHeader: true,
      params: {
        start_date: toISODate(range.start),
        end_date: toISODate(inclusiveEnd),
        granularity: range.granularity,
        start: toISODate(range.start),
        end: toISODate(inclusiveEnd),
      },
    },
  );

  return {
    chartData: response.chart_data || [],
    segments: response.segments || [],
    alertText: response.alert_text,
  };
};
