import { useQuery } from "@tanstack/react-query";
import { useTimeInterval } from "../../context/TimeInterval.context";
import {
  fetchEngagementScore,
  fetchActiveUsers,
  fetchTrackerLogRate,
  fetchAvgWellness,
  fetchAvgEnergy,
  fetchAvgSleep,
  fetchCommunityVisitors,
  fetchCommunityEngagement,
  fetchCommunityPosters,
  fetchCommunityTotalPosts,
  fetchAvgSteps,
  fetchTotalSteps,
  fetchAvgCalories,
  fetchStepsLogRate,
  fetchCourseCompletionScore,
  fetchAvgCourseCompletionDays,
  fetchAvgCourseProgress,
  fetchCourseEnrollmentRate,
} from "../api/aggregate.api";


export const useEngagementQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["engagementScore", timeInterval],
    queryFn: () => fetchEngagementScore(timeInterval),
  });
};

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

export const useStepsLogRateQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["stepsLogRate", timeInterval],
    queryFn: () => fetchStepsLogRate(timeInterval),
  });
};

export const useAvgStepsQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["avgSteps", timeInterval],
    queryFn: () => fetchAvgSteps(timeInterval),
  });
};

export const useTotalStepsQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["totalSteps", timeInterval],
    queryFn: () => fetchTotalSteps(timeInterval),
  });
};

export const useAvgCaloriesQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["avgCalories", timeInterval],
    queryFn: () => fetchAvgCalories(timeInterval),
  });
};

export const useCourseCompletionQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["courseCompletionScore", timeInterval],
    queryFn: () => fetchCourseCompletionScore(timeInterval),
  });
};

export const useCourseEnrollmentRateQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["courseEnrollmentRate", timeInterval],
    queryFn: () => fetchCourseEnrollmentRate(timeInterval),
  });
};

export const useAvgCourseProgressQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["avgCourseProgress", timeInterval],
    queryFn: () => fetchAvgCourseProgress(timeInterval),
  });
};

export const useAvgCourseCompletionDaysQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["avgCourseCompletionDays", timeInterval],
    queryFn: () => fetchAvgCourseCompletionDays(timeInterval),
  });
};

