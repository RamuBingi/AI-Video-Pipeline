import type { Frequency, Platform, VideoTool, AudioTool, Language } from '../types'

export const FREQUENCY_OPTIONS: { value: Frequency; label: string }[] = [
  { value: '1h', label: 'Every 1 hour' },
  { value: '6h', label: 'Every 6 hours' },
  { value: '12h', label: 'Every 12 hours' },
  { value: '24h', label: 'Every 24 hours' },
  { value: 'weekly', label: 'Weekly' },
]

export const PLATFORM_OPTIONS: { value: Platform; label: string }[] = [
  { value: 'instagram_reels', label: 'Instagram Reels' },
  { value: 'youtube_shorts', label: 'YouTube Shorts' },
  { value: 'tiktok', label: 'TikTok' },
]

export const VIDEO_TOOL_OPTIONS: { value: VideoTool; label: string }[] = [
  { value: 'ffmpeg_stock', label: 'FFmpeg + Stock Footage' },
  { value: 'runway', label: 'Runway' },
  { value: 'pika', label: 'Pika' },
  { value: 'did', label: 'D-ID' },
]

export const AUDIO_TOOL_OPTIONS: { value: AudioTool; label: string }[] = [
  { value: 'elevenlabs', label: 'ElevenLabs' },
  { value: 'openai_tts', label: 'OpenAI TTS' },
  { value: 'google_tts', label: 'Google Cloud TTS' },
]

export const LANGUAGE_OPTIONS: { value: Language; label: string }[] = [
  { value: 'en', label: 'English' },
  { value: 'es', label: 'Spanish' },
  { value: 'fr', label: 'French' },
  { value: 'de', label: 'German' },
  { value: 'pt', label: 'Portuguese' },
  { value: 'hi', label: 'Hindi' },
  { value: 'ar', label: 'Arabic' },
  { value: 'zh', label: 'Chinese' },
  { value: 'ja', label: 'Japanese' },
  { value: 'ko', label: 'Korean' },
]

export const PIPELINE_STAGES = [
  'scrape', 'extract', 'embed', 'script', 'video', 'audio', 'sync', 'render', 'validate', 'publish',
] as const

export const LOG_STATUSES = ['success', 'failed', 'retrying'] as const
