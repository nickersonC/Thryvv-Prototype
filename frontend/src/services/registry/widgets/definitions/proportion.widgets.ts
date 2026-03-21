import { proportionTrendWidget } from "../factories";
import {
  fetchBurnoutRiskData,
  fetchCourseCompletionProportionData,
  fetchMoodProportionData,
} from "../../../api/proportionChart.api";

export const burnoutRiskProportionWidget = proportionTrendWidget(
  "burnout-risk-proportion",
  "Burnout Risk",
  ["burnoutRisk"],
  fetchBurnoutRiskData,
  { subtitle: "Overall risk based on survey and behavioral indicators" },
);

export const moodProportionWidget = proportionTrendWidget(
  "mood-proportion",
  "Mood Proportion",
  ["moodProportion"],
  fetchMoodProportionData,
  { subtitle: "Overall mood composition across tracked check-ins" },
);

export const courseCompletionDistributionWidget = proportionTrendWidget(
  "course-completion-distribution",
  "Course Completion Distribution",
  ["courseCompletionDistribution"],
  fetchCourseCompletionProportionData,
  { subtitle: "Overall course completion percentages based on period course was started"},
);
