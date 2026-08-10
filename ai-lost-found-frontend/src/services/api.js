import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Response Interceptor for Error Handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const customError = {
      message: error.response?.data?.detail || error.message || 'An unexpected error occurred',
      status: error.response?.status,
    };
    return Promise.reject(customError);
  }
);

export const apiService = {
  // System Health
  getHealth: async () => {
    const res = await api.get('/health');
    return res.data;
  },

  // Auth
  register: async (userData) => {
    const res = await api.post('/api/auth/register', userData);
    return res.data;
  },
  login: async (credentials) => {
    const res = await api.post('/api/auth/login', credentials);
    return res.data;
  },

  // Users
  getUser: async (userId) => {
    const res = await api.get(`/api/users/${userId}`);
    return res.data;
  },
  updateUser: async (userId, data) => {
    const res = await api.put(`/api/users/${userId}`, data);
    return res.data;
  },
  deleteUser: async (userId) => {
    const res = await api.delete(`/api/users/${userId}`);
    return res.data;
  },
  getUserItems: async (userId, params = {}) => {
    const res = await api.get(`/api/users/${userId}/items`, { params });
    return res.data;
  },

  // Items
  createItem: async (itemData) => {
    const res = await api.post('/api/items', itemData);
    return res.data;
  },
  getItems: async (params = {}) => {
    const res = await api.get('/api/items', { params });
    return res.data;
  },
  getItem: async (itemId) => {
    const res = await api.get(`/api/items/${itemId}`);
    return res.data;
  },
  updateItem: async (itemId, data) => {
    const res = await api.put(`/api/items/${itemId}`, data);
    return res.data;
  },
  deleteItem: async (itemId) => {
    const res = await api.delete(`/api/items/${itemId}`);
    return res.data;
  },
  updateItemStatus: async (itemId, status) => {
    const res = await api.patch(`/api/items/${itemId}/status`, { status });
    return res.data;
  },

  // AI Services
  categorizeItemAI: async (data) => {
    const res = await api.post('/api/ai/categorize', data);
    return res.data;
  },
  improveDescriptionAI: async (data) => {
    const res = await api.post('/api/ai/improve-description', data);
    return res.data;
  },
  matchItemsAI: async (data) => {
    const res = await api.post('/api/ai/match', data);
    return res.data;
  },
  getItemMatchesAI: async (itemId) => {
    const res = await api.get(`/api/items/${itemId}/matches`);
    return res.data;
  },

  // Matches
  getMatches: async (params = {}) => {
    const res = await api.get('/api/matches', { params });
    return res.data;
  },
  getMatch: async (matchId) => {
    const res = await api.get(`/api/matches/${matchId}`);
    return res.data;
  },
  deleteMatch: async (matchId) => {
    const res = await api.delete(`/api/matches/${matchId}`);
    return res.data;
  },

  // Dashboard
  getDashboardStats: async () => {
    const res = await api.get('/api/dashboard/stats');
    return res.data;
  }
};

export default apiService;
