import { courseCompletionWidget } from "../factories";
import { fetchCourseCompletionPercentageData } from "../../../api/coursecompletion.api";

export const courseCompletion = courseCompletionWidget(
  "course-completion",
  "Course Completion",
  ["course-completion"],
  fetchCourseCompletionPercentageData
);