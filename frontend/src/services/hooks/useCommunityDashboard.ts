import {

  useTopicInterestQuery,
  useTrendingKeywordQuery,

} from "../queries";

export const useCommunityDashboard = () => ({

  topicInterest:   useTopicInterestQuery(),
  trendingKeywords: useTrendingKeywordQuery(),

});