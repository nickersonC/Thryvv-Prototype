import { AggregateMetricKey } from "./aggregate";
import { DistributionMetric } from "./distribution";
import { SeriesConfig } from "../components/Cards/LineChartCard";

export type MetricTrendPoint = {
  label: string;
  value: number;
};

export type MetricTrendSegment = {
  key: string;
  label: string;
  value?: number;
  dir?: "up" | "down" | "flat";
  change?: string;
};

export type MetricTrendInsight = {
  chartData: MetricTrendPoint[];
  series: SeriesConfig[];
  segments: MetricTrendSegment[];
  alertText?: string | null;
};

export type MetricInsightConfig = {
  metric: AggregateMetricKey;
  title: string;
  unit: string;
  color: string;
  distributionLabel: string;
};

export type MetricDistributionInsight = DistributionMetric[];
