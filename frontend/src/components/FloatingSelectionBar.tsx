import React, { useState } from 'react';
import type { NormalizedDocument } from '../types';
import { ArrowRight, Check, X, Layers } from 'lucide-react';

interface FloatingSelectionBarProps {
  document: NormalizedDocument;
  selectedIds: Set<string>;
  onRemoveItem: (id: string) => void;
  onClearAll: () => void;
  onOpenExportModal: () => void;
}

export const FloatingSelectionBar: React.FC<FloatingSelectionBarProps> = ({
  document,
  selectedIds,
  onRemoveItem,
  onClearAll,
  onOpenExportModal,
}) => {
  const [showDrawer, setShowDrawer] = useState(false);
  const selectedCount = selectedIds.size;

  if (selectedCount === 0) return null;

  const selectedItemsList: { id: string; title: string; type: string }[] = [];
  const allCategories = [
    document.content.headings,
    document.content.paragraphs,
    document.content.lists,
    document.content.tables,
    document.content.images,
    document.content.videos,
    document.content.audio,
    document.content.links,
    document.content.files,
    document.content.code_blocks,
    document.content.quotes,
    document.content.embeds,
  ];

  for (const cat of allCategories) {
    for (const item of cat) {
      if (selectedIds.has(item.id)) {
        let label = (item as any).title || (item as any).text || (item as any).filename || item.id;
        if (typeof label === 'string' && label.length > 40) {
          label = label.slice(0, 40) + '...';
        }
        selectedItemsList.push({ id: item.id, title: label, type: item.type });
      }
    }
  }

  return (
    <>
      {/* Sticky Pill Selection Bar (.selection-bar) */}
      <div className="selection-bar">
        <div className="sb-left">
          <div className="sb-icon">
            <Layers size={13} />
          </div>
          <span className="sb-count">
            {selectedCount} item{selectedCount === 1 ? '' : 's'} selected
          </span>
          <button
            onClick={() => setShowDrawer(!showDrawer)}
            className="sb-details"
          >
            View details
          </button>
        </div>

        <div className="sb-right">
          <button
            onClick={onClearAll}
            className="sb-clear"
          >
            Clear
          </button>

          <button
            onClick={onOpenExportModal}
            className="sb-export"
          >
            <span>Export</span>
            <ArrowRight size={13} />
          </button>
        </div>
      </div>

      {/* Drawer */}
      {showDrawer && (
        <div className="fixed inset-0 bg-[#12131a]/60 z-50 flex justify-end animate-fade backdrop-blur-xs">
          <div className="bg-[#12131a] text-[#f6f5f0] border-l border-white/10 w-full max-w-sm h-full flex flex-col justify-between p-6 shadow-2xl">
            <div className="space-y-4 overflow-y-auto flex-1">
              <div className="flex items-center justify-between pb-4 border-b border-white/10">
                <div>
                  <h3 className="font-display text-base font-bold text-white">Selected Content</h3>
                  <p className="font-mono text-xs text-slate-400">{selectedCount} items marked for export</p>
                </div>
                <button onClick={() => setShowDrawer(false)} className="text-slate-400 hover:text-white p-1">
                  <X size={16} />
                </button>
              </div>

              <div className="space-y-2">
                {selectedItemsList.map((item) => (
                  <div
                    key={item.id}
                    className="p-3 rounded-xl bg-[#1a1b24] border border-white/10 text-xs flex items-center justify-between gap-2"
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      <Check size={14} className="text-[#0f8b8d] shrink-0" />
                      <span className="text-slate-200 truncate font-sans font-medium">{item.title}</span>
                    </div>
                    <button
                      onClick={() => onRemoveItem(item.id)}
                      className="text-slate-500 hover:text-rose-400 p-0.5 transition"
                    >
                      <X size={14} />
                    </button>
                  </div>
                ))}
              </div>
            </div>

            <div className="pt-4 border-t border-white/10 flex items-center justify-between">
              <button onClick={onClearAll} className="text-xs text-slate-400 hover:text-white font-sans">
                Clear selection
              </button>
              <button
                onClick={() => {
                  setShowDrawer(false);
                  onOpenExportModal();
                }}
                className="sb-export"
              >
                <span>Export</span>
                <ArrowRight size={13} />
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};
