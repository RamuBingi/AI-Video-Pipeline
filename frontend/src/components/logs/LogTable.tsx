import { useState } from 'react'
import Badge from '../common/Badge'
import { formatDate, formatDuration } from '../../utils/formatters'
import type { PipelineLog, LogStatus } from '../../types'

interface LogTableProps {
  logs: PipelineLog[]
  isLoading?: boolean
}

function statusColor(status: LogStatus) {
  return status === 'success' ? 'green' : status === 'failed' ? 'red' : 'yellow'
}

export default function LogTable({ logs, isLoading }: LogTableProps) {
  const [expandedId, setExpandedId] = useState<string | null>(null)

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-8 text-center text-gray-400">
        Loading logs…
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <table className="w-full text-sm">
        <thead className="bg-gray-50 border-b border-gray-200">
          <tr>
            {['Timestamp', 'Pipeline', 'Stage', 'Status', 'Message', 'Duration'].map((h) => (
              <th
                key={h}
                className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide"
              >
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {logs.length === 0 ? (
            <tr>
              <td colSpan={6} className="text-center py-12 text-gray-400">
                No logs found for the selected filters.
              </td>
            </tr>
          ) : (
            logs.map((log) => (
              <>
                <tr
                  key={log.id}
                  className="hover:bg-gray-50 cursor-pointer transition-colors"
                  onClick={() => setExpandedId(expandedId === log.id ? null : log.id)}
                >
                  <td className="px-4 py-3 text-gray-500 whitespace-nowrap">
                    {formatDate(log.created_at)}
                  </td>
                  <td className="px-4 py-3 font-medium">{log.pipeline_name}</td>
                  <td className="px-4 py-3">
                    <Badge color="blue">{log.stage}</Badge>
                  </td>
                  <td className="px-4 py-3">
                    <Badge color={statusColor(log.status)}>{log.status}</Badge>
                  </td>
                  <td className="px-4 py-3 max-w-xs">
                    <span className="truncate block">{log.message}</span>
                  </td>
                  <td className="px-4 py-3 text-gray-500">{formatDuration(log.duration_ms)}</td>
                </tr>
                {expandedId === log.id && (
                  <tr key={`${log.id}-expanded`}>
                    <td colSpan={6} className="px-4 py-4 bg-gray-50 border-t border-gray-100">
                      <div className="text-xs space-y-2">
                        <p><span className="font-semibold">Run ID:</span> {log.run_id}</p>
                        <p><span className="font-semibold">Pipeline ID:</span> {log.pipeline_id}</p>
                        <p><span className="font-semibold">Retry count:</span> {log.retry_count}</p>
                        <p><span className="font-semibold">Full message:</span></p>
                        <pre className="bg-white border rounded p-3 overflow-x-auto whitespace-pre-wrap">
                          {log.message}
                        </pre>
                      </div>
                    </td>
                  </tr>
                )}
              </>
            ))
          )}
        </tbody>
      </table>
    </div>
  )
}
