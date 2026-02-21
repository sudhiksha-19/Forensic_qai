import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:5000",
});

export const createCase = (case_name) => API.post("/create_case", { case_name });

export const uploadEvidence = (case_name, formData) =>
  API.post(`/upload_evidence/${case_name}`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

export const analyzeCase = (case_name) => API.get(`/analyze/${case_name}`);

export const explainSuspect = (case_name, suspect) =>
  API.get(`/explain/${case_name}/${suspect}`);
