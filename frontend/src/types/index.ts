export interface PageMetadata {
  url: string;
  title: string;
  description?: string;
  domain: string;
  language?: string;
  status_code: number;
  content_type?: string;
  page_size_bytes: number;
  fetch_method: 'http' | 'browser';
  fetch_time_seconds: number;
  og_image?: string;
}

export interface HeadingItem {
  id: string;
  type: 'heading';
  level: number;
  text: string;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface ParagraphItem {
  id: string;
  type: 'paragraph';
  text: string;
  word_count: number;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface ListItem {
  id: string;
  type: 'list';
  list_type: 'ordered' | 'unordered' | 'definition';
  items: string[];
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface TableItem {
  id: string;
  type: 'table';
  title?: string;
  rows: number;
  columns: number;
  headers: string[];
  data: string[][];
  caption?: string;
  has_headers: boolean;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface ImageItem {
  id: string;
  type: 'image';
  src: string;
  alt?: string;
  title?: string;
  caption?: string;
  width?: number;
  height?: number;
  file_type?: string;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface VideoItem {
  id: string;
  type: 'video';
  provider: 'youtube' | 'vimeo' | 'html5' | 'embed' | 'unknown';
  url: string;
  title?: string;
  thumbnail_url?: string;
  duration?: string;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface AudioItem {
  id: string;
  type: 'audio';
  src: string;
  title?: string;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface LinkItem {
  id: string;
  type: 'link';
  href: string;
  text: string;
  title?: string;
  is_external: boolean;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface FileItem {
  id: string;
  type: 'file';
  url: string;
  filename: string;
  file_type: string;
  extension: string;
  size_bytes?: number;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface CodeBlockItem {
  id: string;
  type: 'code_block';
  code: string;
  language?: string;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface QuoteItem {
  id: string;
  type: 'quote';
  text: string;
  author?: string;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface EmbedItem {
  id: string;
  type: 'embed';
  embed_type: string;
  url: string;
  html?: string;
  section_id?: string;
  is_noise: boolean;
  noise_reason?: string;
}

export interface SectionNode {
  id: string;
  title: string;
  level: number;
  content_ids: string[];
  children: SectionNode[];
}

export interface DocumentContent {
  headings: HeadingItem[];
  paragraphs: ParagraphItem[];
  lists: ListItem[];
  tables: TableItem[];
  images: ImageItem[];
  videos: VideoItem[];
  audio: AudioItem[];
  links: LinkItem[];
  files: FileItem[];
  code_blocks: CodeBlockItem[];
  quotes: QuoteItem[];
  embeds: EmbedItem[];
}

export interface DocumentStatistics {
  total_elements: number;
  headings_count: number;
  paragraphs_count: number;
  lists_count: number;
  tables_count: number;
  images_count: number;
  videos_count: number;
  audio_count: number;
  links_count: number;
  files_count: number;
  code_blocks_count: number;
  quotes_count: number;
  embeds_count: number;
  noise_count: number;
}

export interface NormalizedDocument {
  session_id: string;
  page: PageMetadata;
  content: DocumentContent;
  structure: SectionNode[];
  statistics: DocumentStatistics;
}

export interface ExportOptions {
  page_size: 'A4' | 'Letter';
  orientation: 'portrait' | 'landscape';
  margins: 'normal' | 'narrow' | 'wide';
  include_page_numbers: boolean;
  include_source_url: boolean;
  include_extraction_date: boolean;
  include_toc: boolean;
  repeat_table_headers: boolean;
  preserve_headings: boolean;
  clean_whitespace: boolean;
  remove_empty_rows: boolean;
  remove_empty_columns: boolean;
  preserve_headers: boolean;
  tables_in_separate_sheets: boolean;
  filename?: string;
}

export interface ExportJob {
  job_id: string;
  session_id: string;
  status: 'QUEUED' | 'PROCESSING' | 'COMPLETED' | 'FAILED';
  export_format: string;
  filename: string;
  download_url?: string;
  file_size_bytes?: number;
  error_message?: string;
  created_at: string;
  completed_at?: string;
}

export interface HistoryItem {
  job_id: string;
  session_id: string;
  url: string;
  title: string;
  format: string;
  item_count: number;
  filename: string;
  created_at: string;
}
