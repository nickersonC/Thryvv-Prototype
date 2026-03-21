import { TimeInterval } from "../../types/timeInterval";
import {
  TrendLineChartData,
  TrendLineChartSummaryResponse,
} from "../../types/trendLineChart";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

export const fetchSentimentTrendsData = async (
  range: TimeInterval,
): Promise<TrendLineChartData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const response = await requestJson<TrendLineChartSummaryResponse>(
    "/sentiment-trends/",
    {
      authRequired: false,
      includeAuthHeader: true,
      params: {
        start_date: toISODate(range.start),
        end_date: toISODate(inclusiveEnd),
        granularity: range.granularity,
      },
    },
  );

  return {
    chartData: response.chart_data || [],
    segments: response.segments || [],
    alertText: response.alert_text,
  };
};
