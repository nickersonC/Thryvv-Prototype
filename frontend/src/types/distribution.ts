export type DistributionBin = {
  bin: string;
  count: number;
  rangeStart: number;
};

export type DistributionMetric = {
  key: string;
  label: string;
  unit: string;
  data: DistributionBin[];
  mean: number;
  median: number;
  goalThreshold?: number;
  goalLabel?: string;
  alertText?: string;
  color?: string;
};
