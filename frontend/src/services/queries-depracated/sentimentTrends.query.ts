import { fetchSentimentTrendsData } from "../api/sentimentTrends.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useSentimentTrendsQuery = () =>
  useIntervalQuery(["sentimentTrends"], fetchSentimentTrendsData);
