import {
  lineChartWidget,
  pieChartWidget,
  rankedLabelWidget,
} from "../factories";
import { fetchPieChartData } from "../../../api/piechart.api";
import { fetchTrendingKeywordData } from "../../../api/trendingKeyword.api";
import { fetchParticipationTrendsData } from "../../../api/participationTrends.api";

export const participationLineChartWidget = lineChartWidget(
  "participation-line-chart",
  "Participation Trends",
  ["participationTrends"],
  fetchParticipationTrendsData,
  { subtitle: "Anonymised engagement activity" },
);

export const communityTrendsLineChartWidget = lineChartWidget(
  "community-trends-line-chart",
  "Community Trends",
  ["participationTrends"],
  fetchParticipationTrendsData,
);

export const totalPostingLineChartWidget = lineChartWidget(
  "total-posting-line-chart",
  "Total Posting Distribution",
  ["participationTrends"],
  fetchParticipationTrendsData,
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
