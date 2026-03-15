import { useNavigate } from 'react-router-dom'
import { usePipelines } from '../hooks/usePipelines'
import { useAnalyticsSummary } from '../hooks/useAnalytics'
import StatCard from '../components/common/StatCard'
import Button from '../components/common/Button'
import { formatDuration, formatPercent } from '../utils/formatters'

export default function DashboardPage() {
  const navigate = useNavigate()
  const { data: pipelines } = usePipelines()
  const { data: summary } = useAnalyticsSummary(30)

  const activePipelines = pipelines?.filter((p) => p.is_active).length ?? 0

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-gray-500 text-sm mt-1">AI Video Pipeline — Overview</p>
        </div>
        <Button onClick={() => navigate('/pipelines')}>Manage Pipelines</Button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          label="Active Pipelines"
          value={activePipelines}
          sub={`${pipelines?.length ?? 0} total`}
        />
        <StatCard
          label="Videos Generated (30d)"
          value={summary?.total_videos_last_30d ?? '—'}
          sub={`${summary?.total_videos_all_time ?? 0} all time`}
        />
        <StatCard
          label="Success Rate"
          value={summary ? formatPercent(summary.success_rate) : '—'}
          sub="last 30 days"
        />
        <StatCard
          label="Posts Published"
          value={summary?.total_posts_published ?? '—'}
          sub="all time"
        />
      </div>

      {summary && (
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h2 className="font-semibold mb-4">Quick Stats</h2>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-gray-500">Average Runtime: </span>
              <span className="font-medium">{formatDuration(summary.avg_runtime_ms)}</span>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        <div
          className="bg-white rounded-xl border border-gray-200 p-5 cursor-pointer hover:border-blue-300 transition-colors"
          onClick={() => navigate('/logs')}
        >
          <h3 className="font-semibold mb-2">Recent Logs</h3>
          <p className="text-sm text-gray-500">View pipeline execution logs, errors, and retry history.</p>
          <p className="text-blue-600 text-sm mt-3 font-medium">View Logs →</p>
        </div>
        <div
          className="bg-white rounded-xl border border-gray-200 p-5 cursor-pointer hover:border-blue-300 transition-colors"
          onClick={() => navigate('/analytics')}
        >
          <h3 className="font-semibold mb-2">Analytics</h3>
          <p className="text-sm text-gray-500">View charts, trends, and performance metrics.</p>
          <p className="text-blue-600 text-sm mt-3 font-medium">View Analytics →</p>
        </div>
      </div>
    </div>
  )
}
