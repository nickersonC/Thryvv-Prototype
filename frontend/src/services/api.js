import axios from 'axios';
const API_URL = 'http://127.0.0.1:8000/api';

export const login = async (username, password) => {
    try {
        const response = await axios.post(`${API_URL}/login/`, { username, password });
        if (response.data.token) localStorage.setItem('token', response.data.token);
        return response.data;
    } catch (error) { throw error; }
};

export const getDataByInterval = async (endpoint, interval) => {
    try {
        const response = await axios.get(`${API_URL}/${endpoint}`, {
            params: {
                start: interval.start.toISOString(),
                end: interval.end.toISOString(),
            },
        });
        return response.data
    } catch (error) { throw error; }
};

/**
 * Fetches an aggregate metric for a given TimeInterval emitted by TimeSelectorNav.
 *
 * The backend receives:
 *   - start_date:  ISO date string (inclusive), derived from interval.start
 *   - end_date:    ISO date string (inclusive after derived), derived from interval.end - 1 day
 *                  (interval.end is exclusive per TimeSelectorNav contract)
 *   - granularity: 'week' | 'month' | 'year' — drives the comparison period
 *   - metric:      the metric column to aggregate, e.g. 'engagement_score',
 *                  'sentiment_score'. The backend queries Avg(metric) so the
 *                  returned value/change correspond to whichever metric is passed.
 *
 * @returns {Promise<{ value: number|null, change: number|null, granularity: string, start_date: string, end_date: string }>}
 */
export const fetchAggregateStatsByInterval = async (interval, metric = 'engagement_score') => {
    const exclusiveEnd = new Date(interval.end);
    const inclusiveEnd = new Date(exclusiveEnd);
    inclusiveEnd.setDate(inclusiveEnd.getDate() - 1);

    const toISODate = (date) => date.toISOString().split('T')[0];

    try {
        const response = await axios.get(`${API_URL}/aggregate-stats/`, {
            params: {
                start_date: toISODate(interval.start),
                end_date: toISODate(inclusiveEnd),
                granularity: interval.granularity,
                metric,
            },
        });
        return response.data;
    } catch (error) {
        throw new Error(error.response?.data?.error || `Failed to fetch ${metric}`);
    }
};