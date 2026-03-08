import { TimeInterval } from "../../types/timeInterval";
import { ParticipationTrendsData } from "../../types/participationTrends";

const MOCK_PARTICIPATION: ParticipationTrendsData = {
  chartData: [
    { month: "Jan", habitCheckins: 31, communityPosts: 41, moodCheckins: 55 },
    { month: "Feb", habitCheckins: 43, communityPosts: 37, moodCheckins: 60 },
    { month: "Mar", habitCheckins: 31, communityPosts: 41, moodCheckins: 55 },
    { month: "Apr", habitCheckins: 38, communityPosts: 34, moodCheckins: 60 },
    { month: "May", habitCheckins: 24, communityPosts: 10, moodCheckins: 60 },
    { month: "Jun", habitCheckins: 30, communityPosts: 14, moodCheckins: 55 },
    { month: "Jul", habitCheckins: 48, communityPosts: 28, moodCheckins: 60 },
    { month: "Aug", habitCheckins: 62, communityPosts: 50, moodCheckins: 70 },
    { month: "Sep", habitCheckins: 70, communityPosts: 54, moodCheckins: 62 },
    { month: "Oct", habitCheckins: 52, communityPosts: 45, moodCheckins: 55 },
    { month: "Nov", habitCheckins: 44, communityPosts: 38, moodCheckins: 62 },
    { month: "Dec", habitCheckins: 41, communityPosts: 18, moodCheckins: 64 },
  ],
  segments: [
    {
      key: "habitCheckins",
      label: "Habit Check-ins",
      value: 44,
      dir: "up",
      change: "+6%",
    },
    {
      key: "communityPosts",
      label: "Community Posts",
      value: 32,
      dir: "down",
      change: "-5%",
    },
    {
      key: "moodCheckins",
      label: "Mood Check-ins",
      value: 61,
      dir: "flat",
      change: "+1%",
    },
  ],
  alertText: "⚠ Engagement dipped May–Jun",
};

export const fetchParticipationTrendsData = async (
  _range: TimeInterval,
): Promise<ParticipationTrendsData> => {
  //TODO
  //Actual fetch goes here
  const data = MOCK_PARTICIPATION;
  return data;
};
