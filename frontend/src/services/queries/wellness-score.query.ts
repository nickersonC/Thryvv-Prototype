import { fetchWellnessScoreData } from "../api/wellnessProportions.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useWellnessScoreQuery = () =>
  useIntervalQuery(["wellnessProportions"], fetchWellnessScoreData);