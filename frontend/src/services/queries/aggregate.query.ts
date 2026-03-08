import {
  fetchBPSScore,
  fetchCourseCompletionScore,
  fetchEngagementScore,
  fetchMoodScore,
  fetchStepsScore,
  fetchActiveUsers,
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
