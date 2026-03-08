import { useQuery } from "@tanstack/react-query";
import { useTimeInterval } from "../../context/TimeInterval.context";
import {
  fetchBPSScore,
  fetchCourseCompletionScore,
  fetchEngagementScore,
  fetchMoodScore,
  fetchStepsScore,
  fetchActiveUsers,
} from "../api/aggregate.api";

export const useBPSQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["bpsScore", timeInterval],
    queryFn: () => fetchBPSScore(timeInterval),
  });
};

export const useStepsQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["stepsScore", timeInterval],
    queryFn: () => fetchStepsScore(timeInterval),
  });
};

export const useCourseCompletionQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["courseCompletionScore", timeInterval],
    queryFn: () => fetchCourseCompletionScore(timeInterval),
  });
};


export const useEngagementQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["engagementScore", timeInterval],
    queryFn: () => fetchEngagementScore(timeInterval),
  });
};

export const useMoodQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["moodScore", timeInterval],
    queryFn: () => fetchMoodScore(timeInterval),
  });
};

export const useActiveUsersQuery = () => {
  const { timeInterval } = useTimeInterval();
  return useQuery({
    queryKey: ["activeUsers", timeInterval],
    queryFn: () => fetchActiveUsers(timeInterval),
  });
};