import { useSyncExternalStore } from "react";
import axios from "axios";
import api from "../api";

const storageKey = "mim-pengurus-token";
const adminApi = axios.create({ baseURL: import.meta.env.VITE_API_URL, timeout: 15000 });
const listeners = new Set();
let token = sessionStorage.getItem(storageKey);

function setToken(value) {
  token = value;
  if (value) sessionStorage.setItem(storageKey, value);
  else sessionStorage.removeItem(storageKey);
  listeners.forEach((notify) => notify());
}

function subscribe(notify) {
  listeners.add(notify);
  return () => listeners.delete(notify);
}

adminApi.interceptors.request.use((config) => {
  if (token) config.headers.Authorization = `Token ${token}`;
  return config;
});

adminApi.interceptors.response.use(undefined, (error) => {
  if (token && error.config?.headers?.get("Authorization") === `Token ${token}`
    && (error.response?.status === 401 || (error.response?.status === 403 && error.config.url === "/auth/me/"))) {
    setToken(null);
  }
  return Promise.reject(error);
});

export function useAdminToken() {
  return useSyncExternalStore(subscribe, () => token);
}

export function clearAdminSession() {
  setToken(null);
}

export async function loginAdmin(username, password) {
  const { data } = await api.post("/auth/token/", { username, password }, { timeout: 15000 });
  setToken(data.token);
}

export async function logoutAdmin() {
  const current = token;
  try {
    if (current) await adminApi.post("/auth/logout/");
  } finally {
    if (token === current) setToken(null);
  }
}

export { adminApi };
