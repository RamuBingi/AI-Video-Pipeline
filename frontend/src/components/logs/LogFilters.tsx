import { useState } from 'react'
import Button from '../common/Button'
import { PIPELINE_STAGES, LOG_STATUSES } from '../../utils/constants'
import type { LogFilters, LogStatus, PipelineStage } from '../../types'
import type { Pipeline } from '../../types'

interface Props {
  pipelines: Pipeline[]
  filters: LogFilters
  onChange: (filters: LogFilters) => void
}

export default function LogFiltersPanel({ pipelines, filters, onChange }: Props) {
  const [dateFrom, setDateFrom] = useState(filters.date_from ?? '')
  const [dateTo, setDateTo] = useState(filters.date_to ?? '')

  const toggleItem = <T extends string>(arr: T[] | undefined, item: T): T[] => {
    const current = arr ?? []
    return current.includes(item) ? current.filter((v) => v !== item) : [...current, item]
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4 space-y-4">
      <h3 className="font-semibold text-sm">Filters</h3>

      {/* Pipeline filter */}
      <div>
        <p className="text-xs font-medium text-gray-500 mb-2">Pipeline</p>
        <div className="space-y-1">
          {pipelines.map((p) => (
            <label key={p.id} className="flex items-center gap-2 cursor-pointer text-sm">
              <input
                type="checkbox"
                checked={filters.pipeline_ids?.includes(p.id) ?? false}
                onChange={() =>
                  onChange({ ...filters, pipeline_ids: toggleItem(filters.pipeline_ids, p.id), page: 1 })
                }
              />
              {p.name}
            </label>
          ))}
        </div>
      </div>

      {/* Status filter */}
      <div>
        <p className="text-xs font-medium text-gray-500 mb-2">Status</p>
        <div className="flex flex-wrap gap-2">
          {LOG_STATUSES.map((s) => (
            <button
              key={s}
              onClick={() =>
                onChange({ ...filters, status: toggleItem(filters.status as LogStatus[], s as LogStatus), page: 1 })
              }
              className={`px-2.5 py-1 rounded-full text-xs font-medium transition-colors ${
                filters.status?.includes(s as LogStatus)
                  ? 'bg-blue-100 text-blue-700'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      {/* Stage filter */}
      <div>
        <p className="text-xs font-medium text-gray-500 mb-2">Stage</p>
        <div className="flex flex-wrap gap-1.5">
          {PIPELINE_STAGES.map((s) => (
            <button
              key={s}
              onClick={() =>
                onChange({ ...filters, stage: toggleItem(filters.stage as PipelineStage[], s as PipelineStage), page: 1 })
              }
              className={`px-2 py-0.5 rounded text-xs font-medium transition-colors ${
                filters.stage?.includes(s as PipelineStage)
                  ? 'bg-blue-100 text-blue-700'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      {/* Date range */}
      <div>
        <p className="text-xs font-medium text-gray-500 mb-2">Date Range</p>
        <div className="space-y-2">
          <input
            type="date"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
            className="w-full border rounded px-2 py-1 text-xs"
          />
          <input
            type="date"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
            className="w-full border rounded px-2 py-1 text-xs"
          />
          <Button
            size="sm"
            variant="secondary"
            className="w-full"
            onClick={() => onChange({ ...filters, date_from: dateFrom, date_to: dateTo, page: 1 })}
          >
            Apply Dates
          </Button>
        </div>
      </div>

      <Button
        size="sm"
        variant="ghost"
        className="w-full"
        onClick={() => {
          setDateFrom('')
          setDateTo('')
          onChange({ page: 1, page_size: 50 })
        }}
      >
        Clear All Filters
      </Button>
    </div>
  )
}
