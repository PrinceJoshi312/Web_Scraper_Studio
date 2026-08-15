import React, { useState } from 'react';
import type { DocumentStatistics } from '../types';
import { ChevronDown, Sparkles, Table as TableIcon, Image as ImageIcon, Video, AlignLeft, FileDown } from 'lucide-react';
import type { CategoryKey } from './Sidebar';

interface CategorySelectorProps {
  stats: DocumentStatistics;
  activeCategory: CategoryKey;
  onSelectCategory: (cat: CategoryKey) => void;
  onApplyPreset: (preset: string) => void;
  hideNoise: boolean;
  onToggleHideNoise: (val: boolean) => void;
}

export const CategorySelector: React.FC<CategorySelectorProps> = ({
  stats,
  activeCategory,
  onSelectCategory,
  onApplyPreset,
  hideNoise,
  onToggleHideNoise,
}) => {
  const [showMore, setShowMore] = useState(false);
  const [showSmartSelect, setShowSmartSelect] = useState(false);

  const primaryCategories: { key: CategoryKey; label: string; icon: any; count?: number }[] = [
    { key: 'tables', label: 'Tables', icon: TableIcon, count: stats.tables_count },
    { key: 'images', label: 'Images', icon: ImageIcon, count: stats.images_count },
    { key: 'videos', label: 'Videos', icon: Video, count: stats.videos_count },
    { key: 'paragraphs', label: 'Text', icon: AlignLeft, count: stats.paragraphs_count },
    { key: 'files', label: 'Files', icon: FileDown, count: stats.files_count },
  ];

  const moreCategories: { key: CategoryKey; label: string; count: number }[] = [
    { key: 'headings', label: 'Headings', count: stats.headings_count },
    { key: 'lists', label: 'Lists', count: stats.lists_count },
    { key: 'links', label: 'Links', count: stats.links_count },
    { key: 'quotes', label: 'Quotes', count: stats.quotes_count },
    { key: 'code', label: 'Code', count: stats.code_blocks_count },
    { key: 'audio', label: 'Audio', count: stats.audio_count },
    { key: 'embeds', label: 'Embeds', count: stats.embeds_count },
  ];

  return (
    <div className="space-y-4 py-2">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-bold text-slate-200 tracking-tight">
          What do you want to extract?
        </h2>

        {/* Smart Select Dropdown */}
        <div className="relative">
          <button
            onClick={() => setShowSmartSelect(!showSmartSelect)}
            className="btn-ghost-clean text-xs text-indigo-400 hover:text-indigo-300 font-semibold flex items-center gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Smart Select</span>
            <ChevronDown className="w-3 h-3" />
          </button>

          {showSmartSelect && (
            <div className="absolute right-0 mt-2 w-52 glass-card z-50 py-1.5 animate-fade shadow-2xl">
              {[
                { id: 'main_content', label: 'Main content' },
                { id: 'tables_only', label: 'All tables' },
                { id: 'media_only', label: 'All media' },
                { id: 'files_only', label: 'Downloadable files' },
                { id: 'everything', label: 'Everything' },
              ].map((p) => (
                <button
                  key={p.id}
                  onClick={() => {
                    onApplyPreset(p.id);
                    setShowSmartSelect(false);
                  }}
                  className="w-full text-left px-4 py-2 text-xs text-slate-300 hover:text-white hover:bg-indigo-600/20 transition font-medium"
                >
                  {p.label}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Category Chips */}
      <div className="flex items-center gap-2.5 flex-wrap text-xs">
        {primaryCategories.map((cat) => {
          const Icon = cat.icon;
          const active = activeCategory === cat.key;
          return (
            <button
              key={cat.key}
              onClick={() => onSelectCategory(cat.key)}
              className={`px-4 py-2.5 rounded-xl font-semibold transition-all duration-200 flex items-center gap-2 border ${
                active
                  ? 'bg-gradient-to-r from-blue-600 to-indigo-600 border-indigo-400 text-white shadow-lg shadow-indigo-500/25 scale-[1.02]'
                  : 'glass-card text-slate-300 hover:text-white hover:border-white/20'
              }`}
            >
              <Icon className={`w-4 h-4 ${active ? 'text-white' : 'text-slate-400'}`} />
              <span>{cat.label}</span>
              {cat.count !== undefined && (
                <span className={`text-[11px] font-bold px-2 py-0.5 rounded-md ${
                  active ? 'bg-white/20 text-white' : 'bg-white/5 text-slate-400'
                }`}>
                  {cat.count}
                </span>
              )}
            </button>
          );
        })}

        {/* More Dropdown */}
        <div className="relative">
          <button
            onClick={() => setShowMore(!showMore)}
            className={`px-4 py-2.5 rounded-xl font-semibold transition-all duration-200 flex items-center gap-1.5 border ${
              moreCategories.some(c => c.key === activeCategory)
                ? 'bg-gradient-to-r from-blue-600 to-indigo-600 border-indigo-400 text-white shadow-lg shadow-indigo-500/25'
                : 'glass-card text-slate-300 hover:text-white'
            }`}
          >
            <span>More</span>
            <ChevronDown className="w-3.5 h-3.5" />
          </button>

          {showMore && (
            <div className="absolute left-0 mt-2 w-56 glass-card z-50 p-2 space-y-1 animate-fade shadow-2xl">
              {moreCategories.map((cat) => (
                <button
                  key={cat.key}
                  onClick={() => {
                    onSelectCategory(cat.key);
                    setShowMore(false);
                  }}
                  className="w-full flex items-center justify-between px-3 py-2 rounded-lg text-xs text-slate-300 hover:text-white hover:bg-white/10 transition font-medium"
                >
                  <span>{cat.label}</span>
                  <span className="text-[11px] text-slate-400 font-mono font-semibold">{cat.count}</span>
                </button>
              ))}

              <div className="pt-2 border-t border-white/10 mt-1">
                <label className="flex items-center gap-2.5 px-3 py-1.5 text-xs text-slate-300 cursor-pointer hover:text-white">
                  <input
                    type="checkbox"
                    checked={hideNoise}
                    onChange={(e) => onToggleHideNoise(e.target.checked)}
                    className="accent-indigo-500 rounded"
                  />
                  <span>Filter noise</span>
                </label>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
