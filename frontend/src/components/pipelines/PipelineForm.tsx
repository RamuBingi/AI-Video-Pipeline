import { useEffect } from 'react'
import { useForm, Controller } from 'react-hook-form'
import Modal from '../common/Modal'
import Button from '../common/Button'
import { useCreatePipeline, useUpdatePipeline } from '../../hooks/usePipelines'
import {
  FREQUENCY_OPTIONS,
  PLATFORM_OPTIONS,
  VIDEO_TOOL_OPTIONS,
  AUDIO_TOOL_OPTIONS,
  LANGUAGE_OPTIONS,
} from '../../utils/constants'
import type { Pipeline, PipelineFormData, Platform } from '../../types'

interface Props {
  open: boolean
  onClose: () => void
  pipeline?: Pipeline | null
}

export default function PipelineForm({ open, onClose, pipeline }: Props) {
  const isEdit = !!pipeline
  const createPipeline = useCreatePipeline()
  const updatePipeline = useUpdatePipeline(pipeline?.id ?? '')

  const {
    register,
    handleSubmit,
    control,
    reset,
    watch,
    formState: { errors },
  } = useForm<PipelineFormData>({
    defaultValues: {
      name: '',
      scraping_url: '',
      frequency: '24h',
      platforms: [],
      account_ids: {},
      video_tool: 'ffmpeg_stock',
      audio_tool: 'elevenlabs',
      language: 'en',
    },
  })

  useEffect(() => {
    if (pipeline) {
      reset({
        name: pipeline.name,
        scraping_url: pipeline.scraping_url,
        frequency: pipeline.frequency,
        platforms: pipeline.platforms,
        account_ids: pipeline.account_ids,
        video_tool: pipeline.video_tool,
        audio_tool: pipeline.audio_tool,
        language: pipeline.language,
      })
    } else {
      reset({
        name: '',
        scraping_url: '',
        frequency: '24h',
        platforms: [],
        account_ids: {},
        video_tool: 'ffmpeg_stock',
        audio_tool: 'elevenlabs',
        language: 'en',
      })
    }
  }, [pipeline, reset])

  const selectedPlatforms = watch('platforms')

  const onSubmit = async (data: PipelineFormData) => {
    if (isEdit) {
      await updatePipeline.mutateAsync(data)
    } else {
      await createPipeline.mutateAsync(data)
    }
    onClose()
  }

  const isPending = createPipeline.isPending || updatePipeline.isPending

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={isEdit ? 'Edit Pipeline' : 'Create Pipeline'}
      size="lg"
    >
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
        {/* Name */}
        <div>
          <label className="block text-sm font-medium mb-1">Pipeline Name *</label>
          <input
            {...register('name', {
              required: 'Name is required',
              minLength: { value: 3, message: 'Min 3 characters' },
              maxLength: { value: 100, message: 'Max 100 characters' },
            })}
            className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="My Tech News Pipeline"
          />
          {errors.name && <p className="text-red-500 text-xs mt-1">{errors.name.message}</p>}
        </div>

        {/* Scraping URL */}
        <div>
          <label className="block text-sm font-medium mb-1">Scraping URL *</label>
          <input
            {...register('scraping_url', {
              required: 'URL is required',
              pattern: { value: /^https?:\/\/.+/, message: 'Must be a valid URL' },
            })}
            type="url"
            className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="https://example.com/trending"
          />
          {errors.scraping_url && (
            <p className="text-red-500 text-xs mt-1">{errors.scraping_url.message}</p>
          )}
        </div>

        {/* Frequency */}
        <div>
          <label className="block text-sm font-medium mb-1">Frequency *</label>
          <select
            {...register('frequency')}
            className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {FREQUENCY_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </div>

        {/* Platforms */}
        <div>
          <label className="block text-sm font-medium mb-2">Social Platforms *</label>
          <Controller
            name="platforms"
            control={control}
            rules={{ required: 'Select at least one platform' }}
            render={({ field }) => (
              <div className="flex gap-3 flex-wrap">
                {PLATFORM_OPTIONS.map((p) => (
                  <label key={p.value} className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={field.value.includes(p.value)}
                      onChange={(e) => {
                        const next = e.target.checked
                          ? [...field.value, p.value]
                          : field.value.filter((v: Platform) => v !== p.value)
                        field.onChange(next)
                      }}
                      className="rounded"
                    />
                    <span className="text-sm">{p.label}</span>
                  </label>
                ))}
              </div>
            )}
          />
          {errors.platforms && (
            <p className="text-red-500 text-xs mt-1">{errors.platforms.message}</p>
          )}
        </div>

        {/* Account IDs */}
        {selectedPlatforms.length > 0 && (
          <div>
            <label className="block text-sm font-medium mb-2">Account IDs</label>
            <div className="space-y-2">
              {selectedPlatforms.map((platform) => (
                <div key={platform} className="flex items-center gap-3">
                  <span className="text-sm text-gray-500 w-36 shrink-0">
                    {PLATFORM_OPTIONS.find((p) => p.value === platform)?.label}
                  </span>
                  <input
                    {...register(`account_ids.${platform}`)}
                    className="flex-1 border rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="Account ID"
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Video / Audio tools + Language */}
        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium mb-1">Video Tool</label>
            <select
              {...register('video_tool')}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {VIDEO_TOOL_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Audio Tool</label>
            <select
              {...register('audio_tool')}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {AUDIO_TOOL_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Language</label>
            <select
              {...register('language')}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {LANGUAGE_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex justify-end gap-3 pt-2">
          <Button variant="secondary" type="button" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" loading={isPending}>
            {isEdit ? 'Save Changes' : 'Create Pipeline'}
          </Button>
        </div>
      </form>
    </Modal>
  )
}
