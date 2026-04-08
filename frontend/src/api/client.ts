import axios from "axios";

const apiClient = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

apiClient.interceptors.request.use((config) => {
  // Pick token based on which side of the app we're on
  const isAdmin = window.location.pathname.startsWith("/admin");
  const token = isAdmin
    ? localStorage.getItem("table_order_admin_token")
    : localStorage.getItem("table_order_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => Promise.reject(error)
);

export default apiClient;
