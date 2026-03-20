import {  fetchMoodProportionData, 
          fetchCourseCompletionProportionData, 
          fetchBurnoutRiskData } from "../api/proportionChart.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useBurnoutRiskQuery = () =>
  useIntervalQuery(["burnoutRisk"], fetchBurnoutRiskData);

export const useMoodProportionQuery = () =>
  useIntervalQuery(["moodProportions"], fetchMoodProportionData);

export const useCourseProportionQuery = () =>
  useIntervalQuery(["courseCompletionProportions"], fetchCourseCompletionProportionData);