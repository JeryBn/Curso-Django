import { api } from './api';

function resource(path) {
  return {
    list: async (params) => (await api.get(path, { params })).data,
    get: async (id) => (await api.get(`${path}${id}/`)).data,
    create: async (data) => (await api.post(path, data)).data,
    update: async (id, data) => (await api.patch(`${path}${id}/`, data)).data,
    remove: async (id) => api.delete(`${path}${id}/`),
  };
}

export const productService = resource('products/');
export const categoryService = resource('categories/');
