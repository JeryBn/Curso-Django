import axios from 'axios';

const options = { baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/' };
const publicApi = axios.create(options);
export const api = axios.create(options);

let session = null;
let refreshing = null;

export function getSession() {
  return session;
}

export function setSession(value) {
  session = value;
}

export function logout() {
  const refresh = session?.refresh;
  setSession(null);
  if (refresh) publicApi.post('token/logout/', { refresh }).catch(() => {});
}

api.interceptors.request.use((config) => {
  if (session?.access) config.headers.Authorization = `Bearer ${session.access}`;
  return config;
});

api.interceptors.response.use((response) => response, async (error) => {
  const failed = error.config;
  if (error.response?.status !== 401 || !session?.refresh || !failed || failed.retried) {
    throw error;
  }
  failed.retried = true;
  if (failed.headers.Authorization !== `Bearer ${session.access}`) return api(failed);
  if (!refreshing) {
    const previous = session;
    refreshing = publicApi.post('token/refresh/', { refresh: previous.refresh })
      .then(({ data }) => {
        if (session === previous) setSession({ ...previous, ...data });
      }).catch((failure) => {
        if (session === previous) {
          setSession(null);
          window.location.hash = '/login';
        }
        throw failure;
      }).finally(() => { refreshing = null; });
  }
  await refreshing;
  return api(failed);
});

export async function login(username, password) {
  const { data } = await publicApi.post('token/', { username, password });
  setSession(data);
  return data;
}

export const orders = {
  list: async () => (await api.get('orders/')).data,
  create: async (items) => (await api.post('orders/', { items })).data,
};
