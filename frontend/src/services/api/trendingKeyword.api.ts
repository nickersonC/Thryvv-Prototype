import { TimeInterval } from "../../types/timeInterval";
import { TrendingKeyword } from "../../types/trendingKeyword";

const MOCK_TRENDING_KEYWORDS: TrendingKeyword[] = [
  { rank: 1, keyword: "Sleep", trend: "up" },
  { rank: 2, keyword: "Connect", trend: "down" },
  { rank: 3, keyword: "Balance", trend: "down" },
  { rank: 4, keyword: "Burnout", trend: "up" },
  { rank: 5, keyword: "Dinner", trend: "up" },
];

export const fetchTrendingKeywordData = async (
  _range: TimeInterval,
): Promise<TrendingKeyword[]> => {
  //TODO
  //Actual fetch goes here
  const data = MOCK_TRENDING_KEYWORDS;
  return data;
};
