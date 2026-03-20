import { fetchDistributionData } from "../api/distribution.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useDistributionQuery = () =>
  useIntervalQuery(["distribution"], fetchDistributionData);
