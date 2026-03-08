import axios from 'axios';
const API_URL = 'http://127.0.0.1:8000/api';

const getAuthHeaders = () => {
    const token = localStorage.getItem('token');
    return token ? { Authorization: `Token ${token}` } : {};
};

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
            headers: getAuthHeaders(),
        });
        return response.data
    } catch (error) { throw error; }
};

export const getCompanyOptions = async () => {
    const response = await axios.get(`${API_URL}/companies/`);
    const payload = response.data;
    const rows = Array.isArray(payload) ? payload : (payload.results || []);
    return rows.map((row) => ({ id: row.id, name: row.name }));
};

export const generateTokenForCompany = async (companyId) => {
    const response = await axios.post(`${API_URL}/companies/${companyId}/generate_token/`);
    return response.data;
};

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