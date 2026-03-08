import { TimeInterval } from "../../types/timeInterval";
import { PieChartData, PieSlice } from "../../types/piechart";
import { requestJson } from "./client.api";

export const fetchPieChartData = async (
  range: TimeInterval,
): Promise<PieChartData> => {
  const data = await requestJson<PieSlice[]>("/topics", {
    authRequired: false,
    params: {
      start: range.start.toISOString(),
      end: range.end.toISOString(),
    },
  });

  return (Array.isArray(data) ? data : []).map((item) => ({
    name: item.name,
    value: Number(item.value) || 0,
  }));
};
