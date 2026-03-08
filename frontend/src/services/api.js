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