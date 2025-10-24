import axios from 'axios';

const API_URL = 'http://localhost:5000/api';

// Create axios instance with base URL
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Add token to requests if it exists
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API calls
export const authAPI = {
  register: async (userData) => {
    try {
      // Ensure data is properly formatted
      const signupData = {
        name: userData.name.trim(),
        email: userData.email.trim().toLowerCase(),
        password: userData.password
      };

      console.log('Sending signup request:', {
        name: signupData.name,
        email: signupData.email,
        passwordLength: signupData.password.length
      });

      const response = await api.post('/auth/register', signupData);
      
      if (response.data && response.data.token) {
        localStorage.setItem('token', response.data.token);
      }
      
      return response;
    } catch (error) {
      console.error('Signup API Error:', {
        status: error.response?.status,
        data: error.response?.data,
        message: error.message
      });
      throw error;
    }
  },
  login: async (credentials) => {
    try {
      // Ensure data is properly formatted
      const loginData = {
        email: credentials.email.trim().toLowerCase(),
        password: credentials.password.toString() // Ensure password is a string
      };

      console.log('Sending login request:', {
        email: loginData.email,
        passwordLength: loginData.password.length
      });

      const response = await api.post('/auth/login', loginData);
      
      if (response.data && response.data.token) {
        localStorage.setItem('token', response.data.token);
      }
      
      return response;
    } catch (error) {
      console.error('Login API Error:', {
        status: error.response?.status,
        data: error.response?.data,
        message: error.message
      });
      throw error;
    }
  }
};

// User API calls
export const userAPI = {
  getProfile: () => api.get('/users/profile'),
  updateProfile: (userData) => api.put('/users/profile', userData),
};

// Poses API calls
export const posesAPI = {
  getAllPoses: () => api.get('/poses'),
  getPose: (id) => api.get(`/poses/${id}`),
  createPose: (poseData) => api.post('/poses', poseData),
  updatePose: (id, poseData) => api.put(`/poses/${id}`, poseData),
  deletePose: (id) => api.delete(`/poses/${id}`),
};

// Progress API calls
export const progressAPI = {
  getProgress: () => api.get('/progress'),
  getPoseProgress: (poseId) => api.get(`/progress/pose/${poseId}`),
  recordProgress: (progressData) => api.post('/progress', progressData),
  getStats: () => api.get('/progress/stats'),
};

// Add to your existing API services
export const statsAPI = {
  getDashboardStats: () => api.get('/stats/dashboard'),
}; 