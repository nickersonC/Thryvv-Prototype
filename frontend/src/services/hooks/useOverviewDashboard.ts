import {
  useEngagementQuery,
  useMoodQuery,
  useActiveUsersQuery,
  useCourseCompletionQuery,
  useTopicInterestQuery,
  useTrendingKeywordQuery,
  useParticipationTrendsQuery,
  useBurnoutRiskQuery,
} from "../queries";

export const useOverviewDashboard = () => ({
  engagement:      useEngagementQuery(),
  mood:            useMoodQuery(),
  activeUsers:     useActiveUsersQuery(),
  courseCompletion: useCourseCompletionQuery(),
  topicInterest:   useTopicInterestQuery(),
  trendingKeywords: useTrendingKeywordQuery(),
  participation:   useParticipationTrendsQuery(),
  burnoutRisk:     useBurnoutRiskQuery(),
});