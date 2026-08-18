import axios from "axios";

// Read base URL from environment or default to local FastAPI dev server
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const client = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    "Content-Type": "application/json",
  },
});

export const analyzeUrl = async (url) => {
  const response = await client.post("/v1/analyze/url", { url });
  return response.data;
};

export const getScanHistory = async () => {
  const response = await client.get("/v1/scans");
  return response.data;
};

export const getScan = async (scanId) => {
  const response = await client.get(`/v1/scans/${scanId}`);
  return response.data;
};

export const getSystemStatus = async () => {
  // Queries FastAPI health check
  const response = await axios.get(`${API_BASE_URL}/api/health`);
  return response.data;
};

export const getScreenshotUrl = (scanId) => {
  // Returns the safe endpoint URL for direct browser image src bindings
  return `${API_BASE_URL}/api/v1/scans/${scanId}/screenshot`;
};

export const getReferenceScreenshotUrl = (scanId) => {
  return `${API_BASE_URL}/api/v1/scans/${scanId}/reference_screenshot`;
};

export const analyzeDemo = async (fixture) => {
  const response = await client.post("/v1/demo/analyze", { fixture });
  return response.data;
};


