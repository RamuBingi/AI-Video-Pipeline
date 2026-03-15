import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { pipelinesApi } from '../api/pipelines'
import type { PipelineFormData } from '../types'

export function usePipelines() {
  return useQuery({
    queryKey: ['pipelines'],
    queryFn: pipelinesApi.list,
  })
}

export function usePipeline(id: string) {
  return useQuery({
    queryKey: ['pipelines', id],
    queryFn: () => pipelinesApi.get(id),
    enabled: !!id,
  })
}

export function useCreatePipeline() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (data: PipelineFormData) => pipelinesApi.create(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pipelines'] })
      toast.success('Pipeline created successfully')
    },
    onError: (err: Error) => toast.error(err.message),
  })
}

export function useUpdatePipeline(id: string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<PipelineFormData>) => pipelinesApi.update(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pipelines'] })
      toast.success('Pipeline updated successfully')
    },
    onError: (err: Error) => toast.error(err.message),
  })
}

export function useDeletePipeline() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => pipelinesApi.delete(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pipelines'] })
      toast.success('Pipeline deleted')
    },
    onError: (err: Error) => toast.error(err.message),
  })
}

export function useTogglePipeline() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => pipelinesApi.toggle(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pipelines'] })
    },
    onError: (err: Error) => toast.error(err.message),
  })
}

export function useRunPipeline() {
  return useMutation({
    mutationFn: (id: string) => pipelinesApi.run(id),
    onSuccess: () => toast.success('Pipeline run triggered'),
    onError: (err: Error) => toast.error(err.message),
  })
}
