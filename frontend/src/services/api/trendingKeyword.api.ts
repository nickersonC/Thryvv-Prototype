import { TimeInterval } from "../../types/timeInterval";
import { TopicRow, TrendingKeyword } from "../../types/trendingKeyword";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

const getPreviousRange = (range: TimeInterval): TimeInterval => {
  const duration = range.end.getTime() - range.start.getTime();
  return {
    ...range,
    start: new Date(range.start.getTime() - duration),
    end: new Date(range.start.getTime()),
  };
};

const fetchTopicSnapshot = async (range: TimeInterval): Promise<TopicRow[]> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const rows = await requestJson<TopicRow[]>("/topics", {
    authRequired: false,
    includeAuthHeader: true,
    params: {
      start: toISODate(range.start),
      end: toISODate(inclusiveEnd)
    },
  });

  return Array.isArray(rows) ? rows : [];
};

export const fetchTrendingKeywordData = async (
  range: TimeInterval,
): Promise<TrendingKeyword[]> => {
  const [currentRows, previousRows] = await Promise.all([
    fetchTopicSnapshot(range),
    fetchTopicSnapshot(getPreviousRange(range)),
  ]);

  const previousByName = new Map<string, number>();
  for (const row of previousRows) {
    previousByName.set(row.name, Number(row.value) || 0);
  }

  const topRows = [...currentRows]
    .sort((a, b) => (Number(b.value) || 0) - (Number(a.value) || 0))
    .slice(0, 5);

  return topRows.map((row, index) => {
    const currentValue = Number(row.value) || 0;
    const previousValue = previousByName.get(row.name) || 0;

    return {
      rank: index + 1,
      keyword: row.name,
      trend: currentValue >= previousValue ? "up" : "down",
    };
  });
};
