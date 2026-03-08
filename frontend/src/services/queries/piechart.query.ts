import { useQuery } from "@tanstack/react-query";
import { useTimeInterval } from "../../context/TimeInterval.context";
import { fetchPieChartData } from "../api/piechart.api";

export const useTopicInterestQuery = () => {
  const { timeInterval } = useTimeInterval();

  return useQuery({
    queryKey: ["topicInterest", timeInterval],
    queryFn: () => fetchPieChartData(timeInterval),
  });
};
