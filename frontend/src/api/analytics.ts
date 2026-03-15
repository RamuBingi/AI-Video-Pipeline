import apiClient from './client'
import type {
  AnalyticsSummary,
  DailyCount,
  DailySuccessFailure,
  PlatformCount,
  SourceCount,
  RuntimeTrend,
} from '../types'

export const analyticsApi = {
  summary: (days?: number) =>
    apiClient.get<AnalyticsSummary>('/analytics/summary', { params: { days } }).then((r) => r.data),
  videosOverTime: (days?: number) =>
    apiClient
      .get<DailyCount[]>('/analytics/videos-over-time', { params: { days } })
      .then((r) => r.data),
  successFailure: (days?: number) =>
    apiClient
      .get<DailySuccessFailure[]>('/analytics/success-failure', { params: { days } })
      .then((r) => r.data),
  postsPerPlatform: (days?: number) =>
    apiClient
      .get<PlatformCount[]>('/analytics/posts-per-platform', { params: { days } })
      .then((r) => r.data),
  topSources: (days?: number) =>
    apiClient
      .get<SourceCount[]>('/analytics/top-sources', { params: { days } })
      .then((r) => r.data),
  runtimeTrend: (days?: number) =>
    apiClient
      .get<RuntimeTrend[]>('/analytics/runtime-trend', { params: { days } })
      .then((r) => r.data),
}
