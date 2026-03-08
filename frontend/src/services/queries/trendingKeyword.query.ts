import { useQuery } from "@tanstack/react-query";
import { useTimeInterval } from "../../context/TimeInterval.context";
import { fetchTrendingKeywordData } from "../api/trendingKeyword.api";

export const useTrendingKeywordQuery = () => {
  const { timeInterval } = useTimeInterval();

  return useQuery({
    queryKey: ["trendingKeywords", timeInterval],
    queryFn: () => fetchTrendingKeywordData(timeInterval),
  });
};
