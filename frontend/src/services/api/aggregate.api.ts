import { TimeInterval } from "../../types/timeInterval";
import { AggregateData } from "../../types/aggregate";

export const fetchMoodScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //TODO
  //Actual fetch goes here
  const randomValue = Math.floor(Math.random() * 101);
  return { title: "Mood Score", value: randomValue };
};

export const fetchBPSScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //TODO
  //Actual fetch goes here
  const randomValue = Math.floor(Math.random() * 101);
  return { title: "BPS Score", value: randomValue };
};

export const fetchStepsScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //TODO
  //Actual fetch goes here
  const randomValue = Math.floor(Math.random() * 101);
  return { title: "Steps Score", value: randomValue };
};

export const fetchEngagementScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //TODO
  //Actual fetch goes here
  const randomValue = Math.floor(Math.random() * 101);
  return { title: "Engagement Score", value: randomValue };
};

export const fetchCourseCompletionScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //TODO
  //Actual fetch goes here
  const randomValue = Math.floor(Math.random() * 101);
  return { title: "Course Completion Score", value: randomValue };
};
