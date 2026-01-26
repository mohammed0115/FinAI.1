import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${BACKEND_URL}/api`;

// Create axios instance
const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('erp_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('erp_token');
      localStorage.removeItem('erp_user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  me: () => api.get('/auth/me'),
  changePassword: (data) => api.post('/auth/change-password', data),
};

// Company API
export const companyAPI = {
  getCurrent: () => api.get('/companies/current'),
  updateCurrent: (data) => api.put('/companies/current', data),
};

// Branch API
export const branchAPI = {
  list: () => api.get('/branches/'),
  create: (data) => api.post('/branches/', data),
  update: (id, data) => api.put(`/branches/${id}`, data),
  delete: (id) => api.delete(`/branches/${id}`),
};

// Role API
export const roleAPI = {
  list: () => api.get('/roles/'),
  create: (data) => api.post('/roles/', data),
  update: (id, data) => api.put(`/roles/${id}`, data),
};

// User API
export const userAPI = {
  list: () => api.get('/users/'),
  create: (data) => api.post('/users/', data),
  update: (id, data) => api.put(`/users/${id}`, data),
  delete: (id) => api.delete(`/users/${id}`),
};

// Fiscal Year API
export const fiscalYearAPI = {
  list: () => api.get('/fiscal-years/'),
  create: (data) => api.post('/fiscal-years/', data),
};

// Chart of Accounts API
export const accountAPI = {
  list: (params) => api.get('/accounts/', { params }),
  create: (data) => api.post('/accounts/', data),
  get: (id) => api.get(`/accounts/${id}`),
  update: (id, data) => api.put(`/accounts/${id}`, data),
};

// Journal Entry API
export const journalAPI = {
  list: (params) => api.get('/journals/', { params }),
  create: (data) => api.post('/journals/', data),
  get: (id) => api.get(`/journals/${id}`),
  post: (id) => api.post(`/journals/${id}/post`),
};

// Customer API
export const customerAPI = {
  list: (params) => api.get('/customers/', { params }),
  create: (data) => api.post('/customers/', data),
  get: (id) => api.get(`/customers/${id}`),
  update: (id, data) => api.put(`/customers/${id}`, data),
  delete: (id) => api.delete(`/customers/${id}`),
};

// Sales Order API
export const salesOrderAPI = {
  list: (params) => api.get('/sales-orders/', { params }),
  create: (data) => api.post('/sales-orders/', data),
  get: (id) => api.get(`/sales-orders/${id}`),
  updateStatus: (id, status) => api.put(`/sales-orders/${id}/status?status=${status}`),
};

// Invoice API
export const invoiceAPI = {
  list: (params) => api.get('/invoices/', { params }),
  create: (data) => api.post('/invoices/', data),
  get: (id) => api.get(`/invoices/${id}`),
  send: (id) => api.post(`/invoices/${id}/send`),
};

// Payment API
export const paymentAPI = {
  list: (params) => api.get('/payments/', { params }),
  create: (data) => api.post('/payments/', data),
};

// Dashboard API
export const dashboardAPI = {
  summary: () => api.get('/dashboard/summary'),
  recentActivity: (limit = 10) => api.get('/dashboard/recent-activity', { params: { limit } }),
  monthlyTrends: (months = 6) => api.get('/dashboard/monthly-trends', { params: { months } }),
};

// AI API
export const aiAPI = {
  analyze: (query) => api.post('/ai/analyze', null, { params: { query } }),
  suggestions: () => api.get('/ai/suggestions'),
};

// Reports API
export const reportsAPI = {
  balanceSheet: (params) => api.get('/reports/balance-sheet', { params }),
  incomeStatement: (params) => api.get('/reports/income-statement', { params }),
  generalLedger: (params) => api.get('/reports/general-ledger', { params }),
  arAging: () => api.get('/reports/ar-aging'),
};

// Audit API
export const auditAPI = {
  list: (params) => api.get('/audit/', { params }),
};

export default api;
