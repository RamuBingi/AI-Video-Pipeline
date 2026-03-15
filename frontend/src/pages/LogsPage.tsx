import { useState } from 'react'
import LogTable from '../components/logs/LogTable'
import LogFiltersPanel from '../components/logs/LogFilters'
import { useLogs } from '../hooks/useLogs'
import { usePipelines } from '../hooks/usePipelines'
import Button from '../components/common/Button'
import type { LogFilters } from '../types'

const DEFAULT_FILTERS: LogFilters = { page: 1, page_size: 50 }

export default function LogsPage() {
  const [filters, setFilters] = useState<LogFilters>(DEFAULT_FILTERS)
  const { data: logsData, isLoading } = useLogs(filters)
  const { data: pipelines } = usePipelines()
  const totalPages = logsData ? Math.ceil(logsData.total / logsData.page_size) : 1

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Pipeline Logs</h1>
        <span className="text-sm text-gray-500">
          {logsData?.total ?? 0} log entries
        </span>
      </div>

      <div className="flex gap-4">
        <div className="w-56 shrink-0">
          <LogFiltersPanel
            pipelines={pipelines ?? []}
            filters={filters}
            onChange={setFilters}
          />
        </div>

        <div className="flex-1 space-y-3">
          <LogTable logs={logsData?.items ?? []} isLoading={isLoading} />

          {/* Pagination */}
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">
              Page {filters.page} of {totalPages}
            </span>
            <div className="flex gap-2">
              <Button
                size="sm"
                variant="secondary"
                disabled={filters.page <= 1}
                onClick={() => setFilters((f) => ({ ...f, page: f.page - 1 }))}
              >
                Previous
              </Button>
              <Button
                size="sm"
                variant="secondary"
                disabled={filters.page >= totalPages}
                onClick={() => setFilters((f) => ({ ...f, page: f.page + 1 }))}
              >
                Next
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
