import { fetchBurnoutRiskData } from "../api/burnoutRisk.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useBurnoutRiskQuery = () =>
  useIntervalQuery(["burnoutRisk"], fetchBurnoutRiskData);
