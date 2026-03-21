import { fetchCommunityTrendsData } from "../api/communityTrends.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useCommunityTrendsQuery = () =>
  useIntervalQuery(["communityTrends"], fetchCommunityTrendsData);
