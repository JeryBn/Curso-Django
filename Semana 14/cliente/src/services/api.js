import axios from 'axios';

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/',
});

let session = JSON.parse(sessionStorage.getItem('store-session-v14') || 'null');

export function getSession() {
  return session;
}

export function setSession(value) {
  session = value;
  if (value) sessionStorage.setItem('store-session-v14', JSON.stringify(value));
  else sessionStorage.removeItem('store-session-v14');
}

api.interceptors.request.use((config) => {
  if (session?.token && config.url !== 'login/') {
    config.headers.Authorization = `Token ${session.token}`;
  }
  return config;
});

export async function login(username, password) {
  const response = await api.post('login/', { username, password });
  setSession(response.data);
  return response.data;
}

export const orders = {
  list: async () => (await api.get('orders/')).data,
  create: async (items) => (await api.post('orders/', { items })).data,
};
