import {
  useBurnoutRiskQuery,
  useSentimentTrendsQuery,
  useDistributionQuery,
} from "../queries";

export const useSentimentDashboard = () => ({
  burnoutRisk: useBurnoutRiskQuery(),
  sentimentTrends: useSentimentTrendsQuery(),
  distribution: useDistributionQuery(),
});