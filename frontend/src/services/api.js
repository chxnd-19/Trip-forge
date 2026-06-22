import axios from 'axios';

const API_URL =
  import.meta.env.VITE_API_URL ||
  import.meta.env.REACT_APP_API_URL ||
  'http://localhost:8080';

console.log(`[TripForge API] Base URL: ${API_URL}`);

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 20000,
});

// ── Retry config ──────────────────────────────────────────────────────────────
const MAX_RETRIES = 5;
const RETRY_DELAY_MS = 5000; // 5 s base delay

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ── Request: attach auth token ────────────────────────────────────────────────
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// ── Response: retry + friendly messages ──────────────────────────────────────
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const config = error.config;
    const isNetworkError = !error.response;
    const isRetryable =
      isNetworkError ||
      error.response?.status === 503 ||
      error.response?.status === 504;

    if (isRetryable && (config._retryCount || 0) < MAX_RETRIES) {
      config._retryCount = (config._retryCount || 0) + 1;
      const attempt = config._retryCount;
      const backoffDelay = RETRY_DELAY_MS * Math.pow(2, attempt - 1);
      console.warn(
        `[API] Retry ${attempt}/${MAX_RETRIES} in ${backoffDelay / 1000}s for ${config.method?.toUpperCase()} ${config.url} — services may be starting…`
      );
      await sleep(backoffDelay);
      return api(config);
    }

    // ── Build user-friendly message ──────────────────────────────────────────
    if (!error.response) {
      error.userMessage =
        'Services are starting up. Please wait while TripForge initializes — retrying automatically.';
    } else {
      const status = error.response.status;
      switch (status) {
        case 401:
          error.userMessage = 'Session expired. Please re-authenticate.';
          localStorage.removeItem('token');
          break;
        case 403:
          error.userMessage = 'Access denied.';
          break;
        case 404:
          error.userMessage = 'Resource not found.';
          break;
        case 503:
        case 504:
          error.userMessage =
            'Service temporarily unavailable. The clusters are rebooting — please try again shortly.';
          break;
        default:
          error.userMessage =
            error.response.data?.message || 'An unexpected error occurred.';
      }
    }

    console.error(
      `[API ERROR] ${config?.method?.toUpperCase()} ${config?.url}`,
      { status: error.response?.status, message: error.message }
    );

    return Promise.reject(error);
  }
);

// ── API surfaces ──────────────────────────────────────────────────────────────

export const authApi = {
  login: (credentials) => api.post('/api/auth/login', credentials),
  register: (userData) => api.post('/api/auth/register', userData),
};

export const tripApi = {
  createTrip: (tripData) => api.post('/api/trips', tripData),
  getTrip: (id) => api.get(`/api/trips/${id}`),
  getAllTrips: () => api.get('/api/trips'),
  changeHotel: (pivotData) => api.post('/api/trips/change-hotel', pivotData),
  deleteTrip: (id) => api.delete(`/api/trips/${id}`),
};

export const healthApi = {
  gateway: () => api.get('/actuator/health'),
};

export default api;
