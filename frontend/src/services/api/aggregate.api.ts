import { TimeInterval } from "../../types/timeInterval";
import { AggregateData } from "../../types/aggregate";

const randomScore = () => Math.floor(Math.random() * 101);

export const fetchMoodScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //TODO
  //Actual fetch goes here
  const data = {
    title: "Mood Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
  return data;
};

export const fetchBPSScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //tODO
  //Actual fetch goes here
  const data = {
    title: "BPS Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
  return data;
};

export const fetchStepsScore = async (
  //tODO
  //Actual fetch goes here
  _range: TimeInterval,
): Promise<AggregateData> => {
  //tODO
  //Actual fetch goes here
  const data = {
    title: "Steps Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
  return data;
};

export const fetchEngagementScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //tODO
  //Actual fetch goes here
  const data = {
    title: "Engagement Score",
    value: randomScore(),
    change: randomScore() - 50,
  };

  return data;
};

export const fetchCourseCompletionScore = async (
  _range: TimeInterval,
): Promise<AggregateData> => {
  //tODO
  //Actual fetch goes here
  const data = {
    title: "Course Completion Score",
    value: randomScore(),
    change: randomScore() - 50,
  };
  return data;
};
