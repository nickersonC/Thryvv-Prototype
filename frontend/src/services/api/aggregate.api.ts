import { TimeInterval } from "../../types/timeInterval";
import { AggregateData } from "../../types/aggregate";

const randomScore = () => Math.floor(Math.random() * 101);

export const fetchMoodScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  return {
    title: "Mood Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
};

export const fetchBPSScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  return {
    title: "BPS Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
};

export const fetchStepsScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  return {
    title: "Steps Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
};

export const fetchEngagementScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  return {
    title: "Engagement Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
};

export const fetchCourseCompletionScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  return {
    title: "Course Completion Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
};
