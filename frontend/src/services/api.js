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

export const getDataByTimeframe = async (endpoint, timeframe) => {
    try {
        const response = await axios.get(`${API_URL}/${endpoint}/${timeframe}`, {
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