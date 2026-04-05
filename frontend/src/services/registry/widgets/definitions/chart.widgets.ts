import {
  coursesRankWidget,
  lineChartWidget,
  pieChartWidget,
  rankedLabelWidget,
} from "../factories";
import { fetchPieChartData } from "../../../api/piechart.api";
import { fetchTrendingKeywordData } from "../../../api/trendingKeyword.api";
import { fetchParticipationTrendsData } from "../../../api/participationTrends.api";
import { fetchSentimentTrendsData } from "../../../api/sentimentTrends.api";
import { fetchCommunityTrendsData, fetchCommunityPostTrendsData } from "../../../api/communityTrends.api";
import { fetchCourseCompletionPercentageData } from "../../../api/coursecompletion.api";

export const participationLineChartWidget = lineChartWidget(
  "participation-line-chart",
  "Participation Trends",
  ["participationTrends"],
  fetchParticipationTrendsData,
  {
    subtitle: "Anonymised engagement activity",
    dataKeyX: "month",
    series: [
      { key: "habitCheckins", label: "Habit Checkins", color: "#79E0C8" },
      { key: "communityPosts", label: "Community Posts", color: "#8A86E1" },
      { key: "moodCheckins", label: "Mood Checkins", color: "#E65889" },
    ],
  },
);

export const sentimentTrendsLineChartWidget = lineChartWidget(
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

export const communityTrendsLineChartWidget = lineChartWidget(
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

export const totalPostingLineChartWidget = lineChartWidget(
  "total-posting-line-chart",
  "Total Posts",
  ["communityPostTrends"],
  fetchCommunityPostTrendsData,
  {
    subtitle: "Post volume trends over time",
    series: [
      { key: "posts", label: "Total Posts", color: "#E65889" },
    ],
    yAxisFormatter: (value: number) => `${value}`,
    yAxisDomain: "auto",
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

export const courseRankingsWidget = coursesRankWidget(
  "course-rankings",
  "Course Rankings",
  ["courseCompletionPercentages"],
  fetchCourseCompletionPercentageData,
);
