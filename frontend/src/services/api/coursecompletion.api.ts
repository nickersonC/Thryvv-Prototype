import { TimeInterval } from "../../types/timeInterval";
import {
  CourseCardSummaryResponse,
} from "../../types/courseCompletionCard";
import { requestJson } from "./client.api";

const toISODate = (date: Date) => date.toISOString().split("T")[0];

export const fetchCourseCompletionPercentageData = async (
  range: TimeInterval,
): Promise<CourseCardSummaryResponse> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const response = await requestJson<CourseCardSummaryResponse>(
    "/course-completion-percentage-data/",
    {
      authRequired: false,
      includeAuthHeader: true,
      params: {
        start_date: toISODate(range.start),
        end_date: toISODate(inclusiveEnd),
        granularity: range.granularity,
      },
    },
  );

  return {
    topCompleted: response.topCompleted,
    leastCompleted: response.leastCompleted
  };
};
