import { TimeInterval } from "../../types/timeInterval";
import { BurnoutRiskData } from "../../types/burnoutRisk";

const MOCK_BURNOUT: BurnoutRiskData = {
  chartData: [
    { month: "Feb", low: 35, moderate: 38, high: 27 },
    { month: "Mar", low: 49, moderate: 27, high: 24 },
    { month: "Apr", low: 42, moderate: 33, high: 25 },
    { month: "May", low: 44, moderate: 31, high: 25 },
    { month: "Jun", low: 10, moderate: 55, high: 35 },
    { month: "Jul", low: 8, moderate: 57, high: 35 },
    { month: "Aug", low: 9, moderate: 56, high: 35 },
    { month: "Sep", low: 30, moderate: 42, high: 28 },
    { month: "Oct", low: 38, moderate: 37, high: 25 },
    { month: "Nov", low: 42, moderate: 33, high: 25 },
  ],
  segments: [
    { key: "low", label: "Low", value: 52, dir: "down", change: "+4%" },
    {
      key: "moderate",
      label: "Moderate",
      value: 33,
      dir: "flat",
      change: "-2%",
    },
    { key: "high", label: "High", value: 15, dir: "up", change: "+3%" },
  ],
  alertText: "⚠ High risk peaked Jun–Aug",
};

export const fetchBurnoutRiskData = async (
  _range: TimeInterval,
): Promise<BurnoutRiskData> => {
  //TODO
  //Actual fetch goes here
  const data = MOCK_BURNOUT;
  return data;
};
