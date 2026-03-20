import { TimeInterval } from "../../types/timeInterval";
import {
  BurnoutRiskData,
  BurnoutRiskSummaryResponse,
} from "../../types/burnoutRisk";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

export const fetchCourseCompletionProportionData = async (
  range: TimeInterval,
): Promise<BurnoutRiskData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const payload = await requestJson<BurnoutRiskSummaryResponse>(
    "/course-completion-proportion-data/",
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
    chartData: payload.chart_data || [],
    segments: payload.segments || [],
    alertText: payload.alert_text,
  };
};