import {
  lineChartWidget,
  trendLineChartWidget,
  pieChartWidget,
  rankedLabelWidget,
} from "../factories";
import { fetchPieChartData } from "../../../api/piechart.api";
import { fetchTrendingKeywordData } from "../../../api/trendingKeyword.api";
import { fetchParticipationTrendsData } from "../../../api/participationTrends.api";
import { fetchSentimentTrendsData } from "../../../api/sentimentTrends.api";
import { fetchCommunityTrendsData } from "../../../api/communityTrends.api";

export const participationLineChartWidget = lineChartWidget(
  "participation-line-chart",
  "Participation Trends",
  ["participationTrends"],
  fetchParticipationTrendsData,
  { subtitle: "Anonymised engagement activity" },
);

export const sentimentTrendsLineChartWidget = trendLineChartWidget(
  "sentiment-trends-line-chart",
  "Sentiment Trends",
  ["sentimentTrends"],
  fetchSentimentTrendsData,
  {
    subtitle: "Energy, sleep & wellness over time",
    series: [
      { key: "energy", label: "Energy Level", color: "#79E0C8" },
      { key: "sleepQuality", label: "Sleep Quality", color: "#8A86E1" },
      { key: "wellness", label: "Wellness Score", color: "#E65889" },
    ],
  },
);

export const communityTrendsLineChartWidget = trendLineChartWidget(
  "community-trends-line-chart",
  "Community Trends",
  ["communityTrends"],
  fetchCommunityTrendsData,
  {
    subtitle: "Views, engagement & posts over time",
    series: [
      { key: "views", label: "Views", color: "#79E0C8" },
      { key: "commentsLikes", label: "Comments / Likes", color: "#8A86E1" },
      { key: "posts", label: "Posts", color: "#E65889" },
    ],
  },
);

export const totalPostingLineChartWidget = trendLineChartWidget(
  "total-posting-line-chart",
  "Total Posting Distribution",
  ["communityTrends"],
  fetchCommunityTrendsData,
  {
    subtitle: "Post volume trends",
    series: [
      { key: "views", label: "Views", color: "#79E0C8" },
      { key: "commentsLikes", label: "Comments / Likes", color: "#8A86E1" },
      { key: "posts", label: "Posts", color: "#E65889" },
    ],
  },
);

export const topicInterestPieChartWidget = pieChartWidget(
  "topic-interest-pie-chart",
  "Topic Interest Snapshot",
  ["topicInterest"],
  fetchPieChartData,
  { subtitle: "Aggregated across community and courses" },
);

export const trendingKeywordsWidget = rankedLabelWidget(
  "trending-keywords",
  "Trending Keywords",
  ["trendingKeywords"],
  fetchTrendingKeywordData,
  { subtitle: "Top 5 keywords from community posts & comments" },
);

export const courseRankingsWidget = rankedLabelWidget(
  "course-rankings",
  "Course Rankings",
  ["trendingKeywords"],
  fetchTrendingKeywordData,
);
