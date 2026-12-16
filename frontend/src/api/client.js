import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000";

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

export const fetchHealth = () => api.get("/api/health").then((r) => r.data);
export const fetchMetadata = () => api.get("/api/metadata").then((r) => r.data);
export const fetchFilters = () => api.get("/api/filters").then((r) => r.data);
export const fetchOverview = (params = {}) => api.get("/api/overview", { params }).then((r) => r.data);
export const fetchTopSkills = (params = {}) => api.get("/api/skills/top", { params }).then((r) => r.data);
export const fetchSkillTrends = (params = {}) => api.get("/api/skills/trends", { params }).then((r) => r.data);
export const fetchEmergingSkills = (params = {}) => api.get("/api/skills/emerging", { params }).then((r) => r.data);
export const fetchSkillProfile = (skill) => api.get("/api/skills/profile", { params: { skill } }).then((r) => r.data);
export const fetchGeography = (params = {}) => api.get("/api/geography/overview", { params }).then((r) => r.data);
export const fetchGeographySkills = (params = {}) => api.get("/api/geography/skills", { params }).then((r) => r.data);
export const fetchRoles = () => api.get("/api/roles").then((r) => r.data);
export const fetchRoleSkills = (params = {}) => api.get("/api/roles/skills", { params }).then((r) => r.data);
export const fetchRoleMatrix = () => api.get("/api/roles/matrix").then((r) => r.data);
export const fetchSalaries = (params = {}) => api.get("/api/salaries", { params }).then((r) => r.data);
export const fetchClusters = (params = {}) => api.get("/api/ml/skill-clusters", { params }).then((r) => r.data);

// Trained Supervised ML & Model Registry Endpoints
export const fetchModelsStatus = () => api.get("/api/ml/models/status").then((r) => r.data);
export const predictSalary = (payload) => api.post("/api/ml/predict-salary", payload).then((r) => r.data);
export const fetchSalaryModelMetrics = () => api.get("/api/ml/salary-model/metrics").then((r) => r.data);
export const predictRole = (payload) => api.post("/api/ml/predict-role", payload).then((r) => r.data);
export const fetchRoleModelMetrics = () => api.get("/api/ml/role-model/metrics").then((r) => r.data);
