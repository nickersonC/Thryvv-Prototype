import {
  useTopicInterestQuery,
  useTrendingKeywordQuery,
} from "../queries";

export const useCourseDashboard = () => ({
  topicInterest:   useTopicInterestQuery(),
  trendingKeywords: useTrendingKeywordQuery(),
});