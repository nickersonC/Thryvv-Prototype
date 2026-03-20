import { histogramWidget } from "../factories";
import { fetchDistributionData } from "../../../api/distribution.api";

export const distributionWidget = histogramWidget(
  "distribution",
  "Activity Distribution",
  ["distribution"],
  fetchDistributionData,
  { subtitle: "Frequency distribution of health metrics across all employees" },
);
