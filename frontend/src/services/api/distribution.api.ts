import { TimeInterval } from "../../types/timeInterval";
import { DistributionMetric } from "../../types/distribution";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

const fetchDistributionFromEndpoint = async (
  range: TimeInterval,
  endpoint: "/sentiment-distribution/" | "/physical-distribution/",
): Promise<DistributionMetric[]> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  return requestJson<DistributionMetric[]>(endpoint, {
    authRequired: false,
    includeAuthHeader: true,
    params: {
      start_date: toISODate(range.start),
      end_date: toISODate(inclusiveEnd),
      granularity: range.granularity,
    },
  });
};

export const fetchSentimentDistributionData = (
  range: TimeInterval,
): Promise<DistributionMetric[]> =>
  fetchDistributionFromEndpoint(range, "/sentiment-distribution/");

export const fetchPhysicalDistributionData = (
  range: TimeInterval,
): Promise<DistributionMetric[]> =>
  fetchDistributionFromEndpoint(range, "/physical-distribution/");

// Backward-compatible alias for legacy query hooks.
export const fetchDistributionData = fetchPhysicalDistributionData;
