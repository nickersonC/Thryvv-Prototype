import { histogramWidget } from "../factories";
import {
  fetchPhysicalDistributionData,
  fetchSentimentDistributionData,
} from "../../../api/distribution.api";

export const physicalDistributionWidget = histogramWidget(
  "physical-distribution",
  "Activity Distribution",
  ["physicalDistribution"],
  fetchPhysicalDistributionData,
  { subtitle: "Frequency distribution of health metrics across all employees" },
);

export const sentimentDistributionWidget = histogramWidget(
  "sentiment-distribution",
  "Sentiment Distribution",
  ["sentimentDistribution"],
  fetchSentimentDistributionData,
  { subtitle: "Distribution of sleep quality, mood, and energy" },
);
