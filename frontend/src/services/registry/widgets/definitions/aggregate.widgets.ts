import { statWidget } from "../factories";
import {
  fetchActiveUsers,
  fetchAvgCourseCompletionDays,
  fetchAvgCourseProgress,
  fetchAvgCalories,
  fetchAvgEnergy,
  fetchAvgSleep,
  fetchAvgSteps,
  fetchAvgWellness,
  fetchBPSScore,
  fetchBestPerformingCourse,
  fetchAverageCompletionTime,
  fetchCommunityEngagement,
  fetchCommunityPosters,
  fetchCommunityTotalPosts,
  fetchCommunityVisitors,
  fetchCourseCompletionScore,
  fetchCourseEnrollmentRate,
  fetchEngagementScore,
  fetchEnrollmentRate,
  fetchMoodScore,
  fetchStepsLogRate,
  fetchTrackerLogRate,
  fetchTotalSteps,
  fetchAvgWaterIntake,
} from "../../../api/aggregate.api";

export const engagementStatWidget = statWidget(
  "engagement-stat",
  "Engagement Rate",
  ["engagementScore"],
  fetchEngagementScore,
);

export const moodStatWidget = statWidget(
  "mood-stat",
  "Overall Mood",
  ["moodScore"],
  fetchMoodScore,
  { unit: "/10" },
);

export const activeUsersStatWidget = statWidget(
  "active-users-stat",
  "Active Users",
  ["activeUsers"],
  fetchActiveUsers,
  { unit: "%" },
);

export const courseCompletionStatWidget = statWidget(
  "course-completion-stat",
  "Course Completion",
  ["courseCompletionScore"],
  fetchCourseCompletionScore,
);

export const trackerLogRateStatWidget = statWidget(
  "tracker-log-rate-stat",
  "Log Rate",
  ["trackerLogRate"],
  fetchTrackerLogRate,
);

export const totalStepsStatWidget = statWidget(
  "total-steps-stat",
  "Total Steps",
  ["stepsScore"],
  fetchTotalSteps,
  { unit: "" },
);

export const avgWellnessStatWidget = statWidget(
  "avg-wellness-stat",
  "Average Wellness Level",
  ["avgWellness"],
  fetchAvgWellness,
  { unit: "/100" },
);

export const avgEnergyStatWidget = statWidget(
  "avg-energy-stat",
  "Average Energy Level",
  ["avgEnergy"],
  fetchAvgEnergy,
  { unit: "/10" },
);

export const avgSleepStatWidget = statWidget(
  "avg-sleep-stat",
  "Average Sleep Quality",
  ["avgSleep"],
  fetchAvgSleep,
  { unit: " hrs" },
);

export const communityVisitorsStatWidget = statWidget(
  "community-visitors-stat",
  "Visit Rate",
  ["communityVisitors"],
  fetchCommunityVisitors,
);

export const communityEngagementStatWidget = statWidget(
  "community-engagement-stat",
  "Like/Comment Rate",
  ["communityEngagement"],
  fetchCommunityEngagement,
);

export const communityPostersStatWidget = statWidget(
  "community-posters-stat",
  "Post Rate",
  ["communityPosters"],
  fetchCommunityPosters,
);

export const communityTotalPostsStatWidget = statWidget(
  "community-total-posts-stat",
  "Total Posts",
  ["communityTotalPosts"],
  fetchCommunityTotalPosts,
  { unit: "" },
);

export const enrollmentRateStatWidget = statWidget(
  "enrollment-rate-stat",
  "Enrollment Rate",
  ["enrollmentRate"],
  fetchEnrollmentRate,
  { unit: "" },
);

export const avgCompletionTimeStatWidget = statWidget(
  "avg-completion-time-stat",
  "Average Completion Time",
  ["averageCompletionTime"],
  fetchAverageCompletionTime,
  { unit: " days" },
);

export const bestCourseStatWidget = statWidget(
  "best-course-stat",
  "Best Performing Course",
  ["bestPerformingCourse"],
  fetchBestPerformingCourse,
  { unit: "" },
);

export const avgStepsStatWidget = statWidget(
  "avg-steps-stat",
  "Average Steps",
  ["avg_steps"],
  fetchAvgSteps,
  { unit: "" },
);

export const stepsLogRateStatWidget = statWidget(
  "steps-log-rate-stat",
  "Steps Log Rate",
  ["steps_log_rate"],
  fetchStepsLogRate,
  { unit: "" },
);

export const avgCaloriesStatWidget = statWidget(
  "avg-calories-stat",
  "Average Calories Burned",
  ["avg_calories"],
  fetchAvgCalories,
  { unit: " kCal" },
);

export const avgWaterIntakeStatWidget = statWidget(
  "avg-water-intake-stat",
  "Average Water Intake",
  ["avg_water_intake"],
  fetchAvgWaterIntake,
  { unit: "mL" }
)

export const courseEnrollmentRateStatWidget = statWidget(
  "course-enrollment-rate-stat",
  "Course Enrollment Rate",
  ["course_enrollment_rate"],
  fetchCourseEnrollmentRate,
  { unit: "%" },
);

export const avgCourseProgressStatWidget = statWidget(
  "avg-course-progress-stat",
  "Average Course Progress",
  ["avg_course_progress"],
  fetchAvgCourseProgress,
  { unit: "%" },
);

export const avgCourseCompletionDaysStatWidget = statWidget(
  "avg-course-completion-days-stat",
  "Average Course Completion Days",
  ["avg_course_completion_days"],
  fetchAvgCourseCompletionDays,
  { unit: " days" },
);

export const bpsScoreStatWidget = statWidget(
  "bps-score-stat",
  "Burnout Prevention Score",
  ["bpsScore"],
  fetchBPSScore,
  { unit: "/100" },
);
