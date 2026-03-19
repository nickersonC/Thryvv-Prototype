import {
  useTopicInterestQuery,
  useTrendingKeywordQuery,
  useCommunityTrendsQuery,
} from "../queries";

export const useCommunityDashboard = () => ({
  topicInterest:    useTopicInterestQuery(),
  trendingKeywords: useTrendingKeywordQuery(),
  communityTrends:  useCommunityTrendsQuery(),
});