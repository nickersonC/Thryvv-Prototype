import {
    useBurnoutRiskQuery,
    useSentimentTrendsQuery,
} from "../queries";

export const useSentimentDashboard = () => ({
    burnoutRisk:      useBurnoutRiskQuery(),
    sentimentTrends:  useSentimentTrendsQuery(),
});