export type KeywordTrend = "up" | "down";

export type TrendingKeyword = {
  rank: number;
  keyword: string;
  trend: KeywordTrend;
};

export type TopicRow = {
  name: string;
  value: number;
};
