import { TimeInterval } from "../../types/timeInterval";
import { PieChartData, PieSlice } from "../../types/piechart";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

export const fetchPieChartData = async (
  range: TimeInterval,
): Promise<PieChartData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const data = await requestJson<PieSlice[]>("/topics", {
    authRequired: false,
    includeAuthHeader: true,
    params: {
      start: toISODate(range.start),
      end: toISODate(inclusiveEnd)
    },
  });

  return (Array.isArray(data) ? data : []).map((item) => ({
    name: item.name,
    value: Number(item.value) || 0,
  }));
};
