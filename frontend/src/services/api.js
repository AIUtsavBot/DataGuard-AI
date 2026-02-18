/**
 * API Service - Axios client for backend communication
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor
api.interceptors.request.use(
    (config) => {
        // Add auth token if available
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// Response interceptor
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Handle unauthorized
            localStorage.removeItem('token');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// API methods
export const apiService = {
    // Upload dataset
    uploadDataset: async (file) => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await api.post('/upload', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    // Start validation
    startValidation: async (validationId, config = {}) => {
        const response = await api.post(`/validate/${validationId}`, { config });
        return response.data;
    },

    // Get validation results
    getValidationResults: async (validationId) => {
        const response = await api.get(`/validate/${validationId}`);
        return response.data;
    },

    // List all validations
    listValidations: async (page = 1, perPage = 20) => {
        const response = await api.get('/validate', {
            params: { page, per_page: perPage },
        });
        return response.data;
    },

    // Delete validation
    deleteValidation: async (validationId) => {
        const response = await api.delete(`/validate/${validationId}`);
        return response.data;
    },

    // Get schema results
    getSchemaResults: async (validationId) => {
        const response = await api.get(`/schema/${validationId}`);
        return response.data;
    },

    // Get drift results
    getDriftResults: async (validationId) => {
        const response = await api.get(`/drift/${validationId}`);
        return response.data;
    },

    // Get semantic results
    getSemanticResults: async (validationId) => {
        const response = await api.get(`/semantic/${validationId}`);
        return response.data;
    },

    // Get repair results
    getRepairResults: async (validationId) => {
        const response = await api.get(`/repair/${validationId}`);
        return response.data;
    },

    // Get quality results
    getQualityResults: async (validationId) => {
        const response = await api.get(`/quality/${validationId}`);
        return response.data;
    },

    // Health check
    healthCheck: async () => {
        const response = await axios.get('http://localhost:5000/health');
        return response.data;
    },
};

export default api;
