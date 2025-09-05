import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000", // FastAPI backend URL
});

// Token ko har request ke header me lagane ke liye interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  console.log("Sending token:", token); // Debug check
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
