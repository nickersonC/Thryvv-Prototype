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
  { insightMetricKey: "engagement_score",icon:'pie', iconBgColour: "#8A86E1" },
);

export const moodStatWidget = statWidget(
  "mood-stat",
  "Overall Mood",
  ["moodScore"],
  fetchMoodScore,
  { unit: "/10", insightMetricKey: "overall_mood"},
);

export const activeUsersStatWidget = statWidget(
  "active-users-stat",
  "Active Users",
  ["activeUsers"],
  fetchActiveUsers,
  { unit: "%", insightMetricKey: "active_users", icon:'pie'},
);

export const courseCompletionStatWidget = statWidget(
  "course-completion-stat",
  "Course Completion",
  ["courseCompletionScore"],
  fetchCourseCompletionScore,
  { insightMetricKey: "course_completion", icon:'book', iconBgColour: "#a78ac9" },
);

export const trackerLogRateStatWidget = statWidget(
  "tracker-log-rate-stat",
  "Log Rate",
  ["trackerLogRate"],
  fetchTrackerLogRate,
  { insightMetricKey: "tracker_log_rate", icon:'book', iconBgColour: "#a78ac9"},
);

export const totalStepsStatWidget = statWidget(
  "total-steps-stat",
  "Total Steps",
  ["stepsScore"],
  fetchTotalSteps,
  { unit: "", insightMetricKey: "total_steps", icon:'pie', iconBgColour: "#E65889" },
);

export const avgWellnessStatWidget = statWidget(
  "avg-wellness-stat",
  "Average Wellness Level",
  ["avgWellness"],
  fetchAvgWellness,
  { unit: "/100", insightMetricKey: "avg_wellness", icon:'heart', iconBgColour: "#E65889"},
);

export const avgEnergyStatWidget = statWidget(
  "avg-energy-stat",
  "Average Energy Level",
  ["avgEnergy"],
  fetchAvgEnergy,
  { unit: "/10", insightMetricKey: "avg_energy", icon:'pie', iconBgColour: "#8A86E1" },
);

export const avgSleepStatWidget = statWidget(
  "avg-sleep-stat",
  "Average Sleep Quality",
  ["avgSleep"],
  fetchAvgSleep,
  { unit: " hrs", insightMetricKey: "avg_sleep", icon:'pie', iconBgColour: "#79E0C8"},
);

export const communityVisitorsStatWidget = statWidget(
  "community-visitors-stat",
  "Visit Rate",
  ["communityVisitors"],
  fetchCommunityVisitors,
  { insightMetricKey: "community_visitors", icon:'pie', iconBgColour: "#f3a161" },
);

export const communityEngagementStatWidget = statWidget(
  "community-engagement-stat",
  "Like/Comment Rate",
  ["communityEngagement"],
  fetchCommunityEngagement,
  { insightMetricKey: "community_engagement" ,icon:'heart', iconBgColour: "#E65889"},
);

export const communityPostersStatWidget = statWidget(
  "community-posters-stat",
  "Post Rate",
  ["communityPosters"],
  fetchCommunityPosters,
  { insightMetricKey: "community_posters", icon:'book', iconBgColour: "#a78ac9" },
);

export const communityTotalPostsStatWidget = statWidget(
  "community-total-posts-stat",
  "Total Posts",
  ["communityTotalPosts"],
  fetchCommunityTotalPosts,
  { unit: "", insightMetricKey: "community_total_posts" },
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
  { unit: " days", insightMetricKey: "avg_course_completion_days", icon:'pie', iconBgColour: "#E65889" },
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
  { unit: "", insightMetricKey: "avg_steps", icon:'pie', iconBgColour: "#f3a161" },
);

export const stepsLogRateStatWidget = statWidget(
  "steps-log-rate-stat",
  "Steps Log Rate",
  ["steps_log_rate"],
  fetchStepsLogRate,
  { unit: "", insightMetricKey: "steps_log_rate" },
);

export const avgCaloriesStatWidget = statWidget(
  "avg-calories-stat",
  "Average Calories Burned",
  ["avg_calories"],
  fetchAvgCalories,
  { unit: " kCal", insightMetricKey: "avg_calories" },
);

export const avgWaterIntakeStatWidget = statWidget(
  "avg-water-intake-stat",
  "Average Water Intake",
  ["avg_water_intake"],
  fetchAvgWaterIntake,
  { unit: "mL", insightMetricKey: "avg_water_intake" },
);

export const courseEnrollmentRateStatWidget = statWidget(
  "course-enrollment-rate-stat",
  "Course Enrollment Rate",
  ["course_enrollment_rate"],
  fetchCourseEnrollmentRate,
  { unit: "%", insightMetricKey: "course_enrollment_rate", icon:'pie', iconBgColour: "#f3a161" },
);

export const avgCourseProgressStatWidget = statWidget(
  "avg-course-progress-stat",
  "Average Course Progress",
  ["avg_course_progress"],
  fetchAvgCourseProgress,
  { unit: "%", insightMetricKey: "avg_course_progress"},
);

export const avgCourseCompletionDaysStatWidget = statWidget(
  "avg-course-completion-days-stat",
  "Average Course Completion Days",
  ["avg_course_completion_days"],
  fetchAvgCourseCompletionDays,
  { unit: " days", insightMetricKey: "avg_course_completion_days" },
);

export const bpsScoreStatWidget = statWidget(
  "bps-score-stat",
  "Burnout Prevention Score",
  ["bpsScore"],
  fetchBPSScore,
  { unit: "/100", insightMetricKey: "engagement_score" },
);
