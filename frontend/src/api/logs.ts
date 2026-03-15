import apiClient from './client'
import type { LogFilters, PaginatedLogs } from '../types'

export const logsApi = {
  list: (filters: LogFilters) =>
    apiClient.get<PaginatedLogs>('/logs', { params: filters }).then((r) => r.data),
  byPipeline: (pipelineId: string, filters: Omit<LogFilters, 'pipeline_ids'>) =>
    apiClient
      .get<PaginatedLogs>(`/logs/${pipelineId}`, { params: filters })
      .then((r) => r.data),
}
