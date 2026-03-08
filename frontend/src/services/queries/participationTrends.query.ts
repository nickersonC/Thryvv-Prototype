import { useQuery } from "@tanstack/react-query";
import { useTimeInterval } from "../../context/TimeInterval.context";
import { fetchParticipationTrendsData } from "../api/participationTrends.api";

export const useParticipationTrendsQuery = () => {
  const { timeInterval } = useTimeInterval();

  return useQuery({
    queryKey: ["participationTrends", timeInterval],
    queryFn: () => fetchParticipationTrendsData(timeInterval),
  });
};
