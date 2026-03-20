import {
  fetchBPSScore,
  fetchCourseCompletionScore,
  fetchEngagementScore,
  fetchMoodScore,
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

export const useActiveUsersQuery = () =>
  useIntervalQuery(["activeUsers"], fetchActiveUsers);

export const useTrackerLogRateQuery = () =>
  useIntervalQuery(["trackerLogRate"], fetchTrackerLogRate);

export const useAvgWellnessQuery = () =>
  useIntervalQuery(["avgWellness"], fetchAvgWellness);

export const useAvgEnergyQuery = () =>
  useIntervalQuery(["avgEnergy"], fetchAvgEnergy);

export const useAvgSleepQuery = () =>
  useIntervalQuery(["avgSleep"], fetchAvgSleep);

export const useCommunityVisitorsQuery = () =>
  useIntervalQuery(["communityVisitors"], fetchCommunityVisitors);

export const useCommunityEngagementQuery = () =>
  useIntervalQuery(["communityEngagement"], fetchCommunityEngagement);

export const useCommunityPostersQuery = () =>
  useIntervalQuery(["communityPosters"], fetchCommunityPosters);

export const useCommunityTotalPostsQuery = () =>
  useIntervalQuery(["communityTotalPosts"], fetchCommunityTotalPosts);
