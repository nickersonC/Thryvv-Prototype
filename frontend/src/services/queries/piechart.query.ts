import { fetchPieChartData } from "../api/piechart.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useTopicInterestQuery = () =>
  useIntervalQuery(["topicInterest"], fetchPieChartData);
