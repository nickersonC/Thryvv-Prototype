import { fetchBurnoutRiskData } from "../api/proportionChart.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useBurnoutRiskQuery = () =>
  useIntervalQuery(["burnoutRisk"], fetchBurnoutRiskData);
