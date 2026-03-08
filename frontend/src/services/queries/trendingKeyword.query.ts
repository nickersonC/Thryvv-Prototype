import { fetchTrendingKeywordData } from "../api/trendingKeyword.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useTrendingKeywordQuery = () =>
  useIntervalQuery(["trendingKeywords"], fetchTrendingKeywordData);
