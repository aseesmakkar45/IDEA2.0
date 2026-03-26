import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_URL,
});

export const generateData = async (params) => {
  const response = await api.post('/generate-data', params);
  return response.data;
};

export const buildGraph = async () => {
  const response = await api.post('/build-graph');
  return response.data;
};

export const extractFeatures = async () => {
  const response = await api.post('/extract-features');
  return response.data;
};

export const trainModel = async () => {
  const response = await api.post('/train-model');
  return response.data;
};

export const getGraphData = async (limit = 200) => {
  const response = await api.get('/get-graph-data', { params: { limit } });
  return response.data;
};

export const getExplainability = async (nodeId) => {
  const response = await api.get(`/explain/${nodeId}`);
  return response.data;
};
