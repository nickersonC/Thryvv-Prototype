import { fetchParticipationTrendsData } from "../api/participationTrends.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useParticipationTrendsQuery = () =>
  useIntervalQuery(["participationTrends"], fetchParticipationTrendsData);
