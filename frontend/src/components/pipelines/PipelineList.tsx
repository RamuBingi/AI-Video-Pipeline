import { useState } from 'react'
import { usePipelines, useDeletePipeline, useTogglePipeline, useRunPipeline } from '../../hooks/usePipelines'
import Button from '../common/Button'
import Badge from '../common/Badge'
import Loader from '../common/Loader'
import PipelineForm from './PipelineForm'
import { formatRelativeDate } from '../../utils/formatters'
import type { Pipeline } from '../../types'

export default function PipelineList() {
  const { data: pipelines, isLoading } = usePipelines()
  const deletePipeline = useDeletePipeline()
  const togglePipeline = useTogglePipeline()
  const runPipeline = useRunPipeline()
  const [formOpen, setFormOpen] = useState(false)
  const [editTarget, setEditTarget] = useState<Pipeline | null>(null)

  if (isLoading) return <Loader className="mt-20" />

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Pipelines</h1>
          <p className="text-sm text-gray-500 mt-1">
            {pipelines?.filter((p) => p.is_active).length ?? 0} active pipeline(s)
          </p>
        </div>
        <Button onClick={() => { setEditTarget(null); setFormOpen(true) }}>
          + Create Pipeline
        </Button>
      </div>

      {pipelines?.length === 0 ? (
        <div className="text-center py-20 text-gray-400">
          No pipelines yet. Create your first pipeline to get started.
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                {['Name', 'Status', 'Frequency', 'Platforms', 'Last Run', 'Actions'].map((h) => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {pipelines?.map((pipeline) => (
                <tr key={pipeline.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 font-medium">{pipeline.name}</td>
                  <td className="px-4 py-3">
                    <Badge color={pipeline.is_active ? 'green' : 'gray'}>
                      {pipeline.is_active ? 'Active' : 'Paused'}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-gray-600">{pipeline.frequency}</td>
                  <td className="px-4 py-3">
                    <div className="flex gap-1 flex-wrap">
                      {pipeline.platforms.map((p) => (
                        <Badge key={p} color="blue">{p.replace('_', ' ')}</Badge>
                      ))}
                    </div>
                  </td>
                  <td className="px-4 py-3 text-gray-500">
                    {pipeline.last_run_at ? formatRelativeDate(pipeline.last_run_at) : '—'}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => { setEditTarget(pipeline); setFormOpen(true) }}
                      >
                        Edit
                      </Button>
                      <Button
                        size="sm"
                        variant="secondary"
                        onClick={() => togglePipeline.mutate(pipeline.id)}
                        loading={togglePipeline.isPending}
                      >
                        {pipeline.is_active ? 'Pause' : 'Activate'}
                      </Button>
                      <Button
                        size="sm"
                        variant="primary"
                        onClick={() => runPipeline.mutate(pipeline.id)}
                        loading={runPipeline.isPending}
                      >
                        Run
                      </Button>
                      <Button
                        size="sm"
                        variant="danger"
                        onClick={() => {
                          if (confirm(`Delete pipeline "${pipeline.name}"?`)) {
                            deletePipeline.mutate(pipeline.id)
                          }
                        }}
                      >
                        Delete
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <PipelineForm
        open={formOpen}
        onClose={() => { setFormOpen(false); setEditTarget(null) }}
        pipeline={editTarget}
      />
    </div>
  )
}
