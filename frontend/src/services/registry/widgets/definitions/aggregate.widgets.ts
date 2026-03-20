import { statWidget } from "../factories";
import {
  fetchActiveUsers,
  fetchAvgEnergy,
  fetchAvgSleep,
  fetchAvgWellness,
  fetchCommunityEngagement,
  fetchCommunityPosters,
  fetchCommunityTotalPosts,
  fetchCommunityVisitors,
  fetchCourseCompletionScore,
  fetchEngagementScore,
  fetchEnrollmentRate,
  fetchAverageCompletionTime,
  fetchBestPerformingCourse,
  fetchMoodScore,
  fetchStepsScore,
  fetchTrackerLogRate,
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
  fetchStepsScore,
  { unit: "" },
);

export const avgWellnessStatWidget = statWidget(
  "avg-wellness-stat",
  "Average Wellness Level",
  ["avgWellness"],
  fetchAvgWellness,
  { unit: "" },
);

export const avgEnergyStatWidget = statWidget(
  "avg-energy-stat",
  "Average Energy Level",
  ["avgEnergy"],
  fetchAvgEnergy,
  { unit: "" },
);

export const avgSleepStatWidget = statWidget(
  "avg-sleep-stat",
  "Average Sleep Quality",
  ["avgSleep"],
  fetchAvgSleep,
  { unit: "" },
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
  { unit: "" },
);

export const bestCourseStatWidget = statWidget(
  "best-course-stat",
  "Best Performing Course",
  ["bestPerformingCourse"],
  fetchBestPerformingCourse,
  { unit: "" },
);
