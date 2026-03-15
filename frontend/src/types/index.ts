// ─── Pipeline ──────────────────────────────────────────────────────────────────

export type Platform = 'instagram_reels' | 'youtube_shorts' | 'tiktok'
export type VideoTool = 'ffmpeg_stock' | 'runway' | 'pika' | 'did'
export type AudioTool = 'elevenlabs' | 'openai_tts' | 'google_tts'
export type Language = 'en' | 'es' | 'fr' | 'de' | 'pt' | 'hi' | 'ar' | 'zh' | 'ja' | 'ko'
export type Frequency = '1h' | '6h' | '12h' | '24h' | 'weekly'
export type PipelineStatus = 'active' | 'paused'

export interface Pipeline {
  id: string
  name: string
  scraping_url: string
  frequency: Frequency
  platforms: Platform[]
  account_ids: Record<Platform, string>
  video_tool: VideoTool
  audio_tool: AudioTool
  language: Language
  is_active: boolean
  created_at: string
  updated_at: string
  last_run_at?: string
}

export interface PipelineFormData {
  name: string
  scraping_url: string
  frequency: Frequency
  platforms: Platform[]
  account_ids: Partial<Record<Platform, string>>
  video_tool: VideoTool
  audio_tool: AudioTool
  language: Language
}

// ─── Logs ──────────────────────────────────────────────────────────────────────

export type LogStatus = 'success' | 'failed' | 'retrying'
export type PipelineStage =
  | 'scrape'
  | 'extract'
  | 'embed'
  | 'script'
  | 'video'
  | 'audio'
  | 'sync'
  | 'render'
  | 'validate'
  | 'publish'

export interface PipelineLog {
  id: string
  run_id: string
  pipeline_id: string
  pipeline_name: string
  stage: PipelineStage
  status: LogStatus
  message: string
  retry_count: number
  duration_ms: number
  created_at: string
}

export interface LogFilters {
  pipeline_ids?: string[]
  status?: LogStatus[]
  stage?: PipelineStage[]
  date_from?: string
  date_to?: string
  page: number
  page_size: number
}

export interface PaginatedLogs {
  items: PipelineLog[]
  total: number
  page: number
  page_size: number
}

// ─── Analytics ─────────────────────────────────────────────────────────────────

export interface AnalyticsSummary {
  total_videos_all_time: number
  total_videos_last_30d: number
  success_rate: number
  avg_runtime_ms: number
  total_posts_published: number
}

export interface DailyCount {
  date: string
  count: number
}

export interface DailySuccessFailure {
  date: string
  success: number
  failure: number
}

export interface PlatformCount {
  platform: string
  count: number
}

export interface SourceCount {
  domain: string
  count: number
}

export interface RuntimeTrend {
  date: string
  avg_runtime_ms: number
}
