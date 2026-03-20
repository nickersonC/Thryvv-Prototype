import {
  fetchBPSScore,
  fetchCourseCompletionScore,
  fetchEngagementScore,
  fetchStepsScore,
  fetchActiveUsers,
  fetchTrackerLogRate,
  fetchAvgWellness,
  fetchAvgEnergy,
  fetchAvgSleep,
  fetchCommunityVisitors,
  fetchCommunityEngagement,
  fetchCommunityPosters,
  fetchCommunityTotalPosts,
} from "../api/aggregate.api";
import { useIntervalQuery } from "./useIntervalQuery";

export const useBPSQuery = () => useIntervalQuery(["bpsScore"], fetchBPSScore);

export const useStepsQuery = () =>
  useIntervalQuery(["stepsScore"], fetchStepsScore);

export const useCourseCompletionQuery = () =>
  useIntervalQuery(["courseCompletionScore"], fetchCourseCompletionScore);

export const useEngagementQuery = () =>
  useIntervalQuery(["engagementScore"], fetchEngagementScore);

export const useMoodQuery = () =>
  useIntervalQuery(["moodScore"], fetchMoodScore);

export const useActiveUsersQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["activeUsers", timeInterval],
    queryFn: () => fetchActiveUsers(timeInterval),
  });
};

export const useTrackerLogRateQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["trackerLogRate", timeInterval],
    queryFn: () => fetchTrackerLogRate(timeInterval),
  });
};

export const useAvgWellnessQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["avgWellness", timeInterval],
    queryFn: () => fetchAvgWellness(timeInterval),
  });
};

export const useAvgEnergyQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["avgEnergy", timeInterval],
    queryFn: () => fetchAvgEnergy(timeInterval),
  });
};

export const useAvgSleepQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["avgSleep", timeInterval],
    queryFn: () => fetchAvgSleep(timeInterval),
  });
};

export const useCommunityVisitorsQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["communityVisitors", timeInterval],
    queryFn: () => fetchCommunityVisitors(timeInterval),
  });
};

export const useCommunityEngagementQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["communityEngagement", timeInterval],
    queryFn: () => fetchCommunityEngagement(timeInterval),
  });
};

export const useCommunityPostersQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["communityPosters", timeInterval],
    queryFn: () => fetchCommunityPosters(timeInterval),
  });
};

export const useCommunityTotalPostsQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["communityTotalPosts", timeInterval],
    queryFn: () => fetchCommunityTotalPosts(timeInterval),
  });
};
export const useActiveUsersQuery = () =>
  useIntervalQuery(["activeUsers"], fetchActiveUsers);
