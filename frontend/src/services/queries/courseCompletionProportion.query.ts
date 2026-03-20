import { fetchCourseCompletionProportionData } from "../api/courseProportions.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useCourseProportionQuery = () =>
  useIntervalQuery(["courseCompletionProportions"], fetchCourseCompletionProportionData);