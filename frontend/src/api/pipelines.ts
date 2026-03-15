import apiClient from './client'
import type { Pipeline, PipelineFormData } from '../types'

export const pipelinesApi = {
  list: () => apiClient.get<Pipeline[]>('/pipelines').then((r) => r.data),
  get: (id: string) => apiClient.get<Pipeline>(`/pipelines/${id}`).then((r) => r.data),
  create: (data: PipelineFormData) =>
    apiClient.post<Pipeline>('/pipelines', data).then((r) => r.data),
  update: (id: string, data: Partial<PipelineFormData>) =>
    apiClient.put<Pipeline>(`/pipelines/${id}`, data).then((r) => r.data),
  delete: (id: string) => apiClient.delete(`/pipelines/${id}`),
  toggle: (id: string) =>
    apiClient.post<Pipeline>(`/pipelines/${id}/toggle`).then((r) => r.data),
  run: (id: string) => apiClient.post(`/pipelines/${id}/run`),
}
