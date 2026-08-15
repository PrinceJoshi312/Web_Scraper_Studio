import React from 'react';
import type { DocumentStatistics, PageMetadata } from '../types';
import {
  Table as TableIcon, Image as ImageIcon, Video, FileDown, AlignLeft,
  Heading, List, Quote, Code, Link as LinkIcon, Globe, ArrowLeft, Sparkles
} from 'lucide-react';

export type CategoryKey =
  | 'overview'
  | 'headings'
  | 'paragraphs'
  | 'tables'
  | 'images'
  | 'videos'
  | 'audio'
  | 'links'
  | 'files'
  | 'lists'
  | 'code'
  | 'quotes'
  | 'embeds';

interface SidebarProps {
  stats: DocumentStatistics;
  page?: PageMetadata | null;
  activeCategory: CategoryKey;
  onSelectCategory: (cat: CategoryKey) => void;
  hideNoise: boolean;
  onToggleHideNoise: (val: boolean) => void;
  onNewExtraction: () => void;
  serverHealthy: boolean;
}

export const Sidebar: React.FC<SidebarProps> = ({
  stats,
  page,
  activeCategory,
  onSelectCategory,
  hideNoise,
  onToggleHideNoise,
  onNewExtraction,
  serverHealthy,
}) => {
  const navItems = [
    { key: 'tables' as CategoryKey, label: 'Tables', icon: TableIcon, count: stats.tables_count },
    { key: 'images' as CategoryKey, label: 'Images', icon: ImageIcon, count: stats.images_count },
    { key: 'videos' as CategoryKey, label: 'Videos', icon: Video, count: stats.videos_count },
    { key: 'files' as CategoryKey, label: 'Files', icon: FileDown, count: stats.files_count },
    { key: 'paragraphs' as CategoryKey, label: 'Text', icon: AlignLeft, count: stats.paragraphs_count },
    { key: 'headings' as CategoryKey, label: 'Headings', icon: Heading, count: stats.headings_count },
    { key: 'lists' as CategoryKey, label: 'Lists', icon: List, count: stats.lists_count },
    { key: 'quotes' as CategoryKey, label: 'Quotes', icon: Quote, count: stats.quotes_count },
    { key: 'code' as CategoryKey, label: 'Code', icon: Code, count: stats.code_blocks_count },
    { key: 'links' as CategoryKey, label: 'Links', icon: LinkIcon, count: stats.links_count },
  ];

  return (
    <aside className="sidebar">
      <div>
        {/* Brand */}
        <div className="brand">
          <div className="brand-icon">
            <Sparkles size={16} />
          </div>
          <span className="brand-name">Web Extractor Studio</span>
        </div>

        {/* Status Pill */}
        <div className="status-pill">
          <span className={`status-dot ${serverHealthy ? 'active' : ''}`} />
          <span>{serverHealthy ? 'Extraction ready' : 'Connecting'}</span>
        </div>

        {/* Navigation List */}
        <div className="nav-section-title">CONTENT TYPES</div>
        <nav className="nav-list">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = activeCategory === item.key;
            return (
              <button
                key={item.key}
                onClick={() => onSelectCategory(item.key)}
                className={`nav-item ${active ? 'active' : ''}`}
              >
                <div className="nav-item-left">
                  <Icon className="nav-icon" />
                  <span className="nav-label">{item.label}</span>
                </div>
                <span className="nav-count">{item.count}</span>
              </button>
            );
          })}
        </nav>

        {/* Filter Noise Toggle */}
        <div className="filter-noise-box">
          <label className="filter-label">
            <input
              type="checkbox"
              checked={hideNoise}
              onChange={(e) => onToggleHideNoise(e.target.checked)}
              className="accent-[#0f8b8d] rounded"
            />
            <span>Filter noise elements</span>
          </label>
        </div>
      </div>

      {/* Sidebar Footer */}
      {page && (
        <div className="sidebar-footer">
          <div className="source-card">
            <div className="source-title">EXTRACTED SOURCE</div>
            <div className="source-url">
              <Globe size={13} className="text-[#0f8b8d] shrink-0" />
              <span title={page.url}>{page.domain}</span>
            </div>
          </div>

          <button
            onClick={onNewExtraction}
            className="btn-new-extraction"
          >
            <ArrowLeft size={14} />
            <span>New extraction</span>
          </button>
        </div>
      )}
    </aside>
  );
};
