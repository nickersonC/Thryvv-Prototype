import { fetchMoodProportionData } from "../api/moodProportions.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useMoodProportionQuery = () =>
  useIntervalQuery(["moodProportions"], fetchMoodProportionData);