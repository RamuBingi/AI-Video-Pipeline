import { useQuery } from '@tanstack/react-query'
import { analyticsApi } from '../api/analytics'

export function useAnalyticsSummary(days?: number) {
  return useQuery({
    queryKey: ['analytics', 'summary', days],
    queryFn: () => analyticsApi.summary(days),
  })
}

export function useVideosOverTime(days?: number) {
  return useQuery({
    queryKey: ['analytics', 'videos-over-time', days],
    queryFn: () => analyticsApi.videosOverTime(days),
  })
}

export function useSuccessFailure(days?: number) {
  return useQuery({
    queryKey: ['analytics', 'success-failure', days],
    queryFn: () => analyticsApi.successFailure(days),
  })
}

export function usePostsPerPlatform(days?: number) {
  return useQuery({
    queryKey: ['analytics', 'posts-per-platform', days],
    queryFn: () => analyticsApi.postsPerPlatform(days),
  })
}

export function useTopSources(days?: number) {
  return useQuery({
    queryKey: ['analytics', 'top-sources', days],
    queryFn: () => analyticsApi.topSources(days),
  })
}

export function useRuntimeTrend(days?: number) {
  return useQuery({
    queryKey: ['analytics', 'runtime-trend', days],
    queryFn: () => analyticsApi.runtimeTrend(days),
  })
}
