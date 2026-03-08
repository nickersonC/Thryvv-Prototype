import { TimeInterval } from "../../types/timeInterval";
import { PieChartData } from "../../types/piechart";

const MOCK_PIE_DATA: PieChartData = [
  { name: "Sleep", value: 24 },
  { name: "Stress", value: 18 },
  { name: "Motivation", value: 15 },
  { name: "Workload", value: 14 },
  { name: "Community", value: 12 },
  { name: "Fitness", value: 10 },
  { name: "Nutrition", value: 7 },
];

export const fetchPieChartData = async (
  _range: TimeInterval,
): Promise<PieChartData> => {
  //TODO
  //Actual fetch goes here
  const data = MOCK_PIE_DATA;
  return data;
};
