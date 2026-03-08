import { requestJson } from './api/client.api';
import {
    fetchBPSScore,
    fetchCourseCompletionScore,
    fetchEngagementScore,
    fetchMoodScore,
    fetchStepsScore,
} from './api/aggregate.api';
import {
    generateTokenForCompany,
    getCompanyOptions,
    loginWithCredentials,
} from './api/auth.api';

export { generateTokenForCompany, getCompanyOptions };

export const login = async (username, password) => {
    const data = await loginWithCredentials(username, password);
    if (data?.token) {
        localStorage.setItem('token', data.token);
    }
    return data;
};

export const getDataByInterval = async (endpoint, interval) => {
    return requestJson(`/${endpoint}`, {
        params: {
            start: interval.start.toISOString(),
            end: interval.end.toISOString(),
        },
    });
};

export const fetchAggregateStatsByInterval = async (
    interval,
    metric = 'engagement_score',
) => {
    const byMetric = {
        engagement_score: fetchEngagementScore,
        sentiment_score: fetchMoodScore,
        response_count: fetchBPSScore,
        steps_count: fetchStepsScore,
        course_completion: fetchCourseCompletionScore,
    };

    const fetcher = byMetric[metric] || fetchEngagementScore;
    const result = await fetcher(interval);
    return { value: result.value, change: result.change, metric };
};