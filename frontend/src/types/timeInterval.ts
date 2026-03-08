export type Granularity = "week" | "month" | "year";

export type TimeInterval = {
  granularity: Granularity;
  start: Date;
  end: Date;
  label: string;
  anchorDate: Date;
};
