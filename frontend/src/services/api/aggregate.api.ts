import { TimeInterval } from "../../types/timeInterval";
import { AggregateData } from "../../types/aggregate";

const API_URL = "http://127.0.0.1:8000/api";

const getAuthHeaders = () => {
  const token = localStorage.getItem("token");
  if (!token) {
    throw new Error("No authentication token found");
  }

  return {
    Authorization: `Token ${token}`,
    "Content-Type": "application/json",
  };
};

const toISODate = (date: Date) => date.toISOString().split("T")[0];

const fetchAggregateMetric = async (
  range: TimeInterval,
  metric: string,
  title: string,
): Promise<AggregateData> => {
  const inclusiveEnd = new Date(range.end);
  inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

  const query = new URLSearchParams({
    start_date: toISODate(range.start),
    end_date: toISODate(inclusiveEnd),
    granularity: range.granularity,
    metric,
  });

  const response = await fetch(`${API_URL}/aggregate-stats/?${query.toString()}`, {
    method: "GET",
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    const message =
      errorData?.error || errorData?.detail || `Failed to fetch ${metric}`;

    const authError =
      response.status === 401 ||
      response.status === 403 ||
      /token|auth|company/i.test(String(message));

    if (authError) {
      localStorage.removeItem("token");
      localStorage.removeItem("companyId");
      localStorage.removeItem("companyName");
      window.location.replace("/login");
    }

    throw new Error(message);
  }

  const data = await response.json();
  return {
    title,
    value: data?.value ?? null,
    change: data?.change ?? null,
  };
};

export const fetchEngagementScore = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "engagement_score", "Engagement Score");

export const fetchMoodScore = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "overall_mood", "Mood Score");

export const fetchActiveUsers = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "active_users", "Active Users");

export const fetchCourseCompletionScore = (range: TimeInterval): Promise<AggregateData> =>
  fetchAggregateMetric(range, "course_completion", "Course Completion Score");

export const fetchBPSScore = async (
  range: TimeInterval,
): Promise<AggregateData> => {
  return fetchAggregateMetric(range, "response_count", "BPS Score");
};

export const fetchStepsScore = async (
  range: TimeInterval,
): Promise<AggregateData> => {
  return fetchAggregateMetric(range, "steps_count", "Steps Score");
};

