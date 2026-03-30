import { TimeInterval } from "../../types/timeInterval";
import {
  ProportionData,
  ProportionSummaryResponse,
} from "../../types/proportionChart";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

export const fetchBurnoutRiskData = async (
  range: TimeInterval,
): Promise<ProportionData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const payload = await requestJson<ProportionSummaryResponse>(
    "/burnout-risk-summary/",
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

export const fetchMoodProportionData = async (
  range: TimeInterval,
): Promise<ProportionData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const payload = await requestJson<ProportionSummaryResponse>(
    "/mood-proportion-data/",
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

export const fetchCourseCompletionProportionData = async (
  range: TimeInterval,
): Promise<ProportionData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const payload = await requestJson<ProportionSummaryResponse>(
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