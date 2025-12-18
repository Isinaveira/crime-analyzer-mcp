import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000', // FastAPI default port
});

export const getCrimes = async (filters = {}) => {
  const response = await api.get('/crimes/', { params: filters });
  return response.data;
};

export const getCrimesGeo = async (lat, lng, radius) => {
  const response = await api.get('/crimes/geo', { params: { lat, lng, radius } });
  return response.data;
};

export const getStats = async (borough) => {
  const response = await api.get('/crimes/stats', { params: { borough } });
  return response.data;
};

export const sendChatMessage = async (message, history) => {
  const response = await api.post('/chat/', { message, history });
  return response.data.response;
};

export default api;
