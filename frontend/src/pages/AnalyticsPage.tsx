import { useState } from 'react'
import StatCard from '../components/common/StatCard'
import {
  VideosOverTimeChart,
  SuccessFailureChart,
  PostsPerPlatformChart,
  TopSourcesChart,
  RuntimeTrendChart,
} from '../components/analytics/Charts'
import {
  useAnalyticsSummary,
  useVideosOverTime,
  useSuccessFailure,
  usePostsPerPlatform,
  useTopSources,
  useRuntimeTrend,
} from '../hooks/useAnalytics'
import { formatDuration, formatPercent } from '../utils/formatters'

type Range = 7 | 30 | 90

export default function AnalyticsPage() {
  const [range, setRange] = useState<Range>(30)

  const { data: summary } = useAnalyticsSummary(range)
  const { data: videosOverTime } = useVideosOverTime(range)
  const { data: successFailure } = useSuccessFailure(range)
  const { data: postsPerPlatform } = usePostsPerPlatform(range)
  const { data: topSources } = useTopSources(range)
  const { data: runtimeTrend } = useRuntimeTrend(range)

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Analytics</h1>
        <div className="flex gap-2">
          {([7, 30, 90] as Range[]).map((d) => (
            <button
              key={d}
              onClick={() => setRange(d)}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                range === d
                  ? 'bg-blue-600 text-white'
                  : 'bg-white border border-gray-200 text-gray-600 hover:bg-gray-50'
              }`}
            >
              {d}d
            </button>
          ))}
        </div>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          label="Videos Generated"
          value={summary?.total_videos_last_30d ?? '—'}
          sub={`${summary?.total_videos_all_time ?? 0} all time`}
        />
        <StatCard
          label="Success Rate"
          value={summary ? formatPercent(summary.success_rate) : '—'}
          sub={`last ${range} days`}
        />
        <StatCard
          label="Avg Runtime"
          value={summary ? formatDuration(summary.avg_runtime_ms) : '—'}
        />
        <StatCard
          label="Posts Published"
          value={summary?.total_posts_published ?? '—'}
          sub="all time"
        />
      </div>

      {/* Charts grid */}
      <div className="grid grid-cols-2 gap-4">
        {videosOverTime && <VideosOverTimeChart data={videosOverTime} />}
        {successFailure && <SuccessFailureChart data={successFailure} />}
        {postsPerPlatform && <PostsPerPlatformChart data={postsPerPlatform} />}
        {topSources && <TopSourcesChart data={topSources} />}
      </div>

      {runtimeTrend && (
        <RuntimeTrendChart data={runtimeTrend} />
      )}
    </div>
  )
}
