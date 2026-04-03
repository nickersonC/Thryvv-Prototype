export type CourseEntryData = {
  rank: number;
  name: string;
  completionRate: number;
};

export type CourseCardSummaryResponse = {
  topCompleted: CourseEntryData[];
  leastCompleted: CourseEntryData[];
};
