import React, { useState } from 'react';
import type { NormalizedDocument } from '../types';
import { ArrowRight, Check, X } from 'lucide-react';

interface SelectionBasketPanelProps {
  document: NormalizedDocument;
  selectedIds: Set<string>;
  onRemoveItem: (id: string) => void;
  onClearAll: () => void;
  onOpenExportModal: () => void;
}

export const SelectionBasketPanel: React.FC<SelectionBasketPanelProps> = ({
  document,
  selectedIds,
  onRemoveItem,
  onClearAll,
  onOpenExportModal,
}) => {
  const [showAllItems, setShowAllItems] = useState(false);
  const selectedCount = selectedIds.size;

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
        if (typeof label === 'string' && label.length > 30) {
          label = label.slice(0, 30) + '...';
        }
        selectedItemsList.push({ id: item.id, title: label, type: item.type });
      }
    }
  }

  const visibleList = showAllItems ? selectedItemsList : selectedItemsList.slice(0, 4);
  const hiddenCount = selectedItemsList.length - visibleList.length;

  return (
    <aside className="bg-[#0e1017] border-l border-[#1e2230] p-4 flex flex-col justify-between overflow-hidden">
      <div>
        <div className="flex items-center justify-between pb-3 border-b border-[#1e2230] mb-3">
          <div>
            <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider">
              SELECTION
            </h3>
            <p className="text-xs font-semibold text-gray-200 mt-0.5">
              {selectedCount} item{selectedCount === 1 ? '' : 's'} selected
            </p>
          </div>

          {selectedCount > 0 && (
            <button
              onClick={onClearAll}
              className="text-xs text-gray-500 hover:text-gray-300 font-medium"
            >
              Clear
            </button>
          )}
        </div>

        {/* Selected items list */}
        <div className="space-y-1.5 overflow-y-auto max-h-[calc(100vh-220px)]">
          {selectedItemsList.length === 0 ? (
            <div className="text-center py-12 text-gray-500 text-xs">
              <p>No items selected yet.</p>
              <p className="text-[11px] text-gray-600 mt-1">Select cards or use Smart Select.</p>
            </div>
          ) : (
            <>
              {visibleList.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between p-2 rounded-lg bg-[#141722] border border-[#1e2230] text-xs group"
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <Check className="w-3.5 h-3.5 text-blue-400 shrink-0" />
                    <span className="text-gray-300 truncate font-medium">{item.title}</span>
                  </div>
                  <button
                    onClick={() => onRemoveItem(item.id)}
                    className="text-gray-600 hover:text-rose-400 p-0.5 transition opacity-0 group-hover:opacity-100"
                    title="Remove item"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))}

              {hiddenCount > 0 && !showAllItems && (
                <button
                  onClick={() => setShowAllItems(true)}
                  className="text-xs text-blue-400 hover:text-blue-300 font-medium pt-1"
                >
                  + {hiddenCount} more items
                </button>
              )}

              {showAllItems && selectedItemsList.length > 4 && (
                <button
                  onClick={() => setShowAllItems(false)}
                  className="text-xs text-gray-500 hover:text-gray-300 font-medium pt-1"
                >
                  Show less
                </button>
              )}
            </>
          )}
        </div>
      </div>

      {/* Prominent Export Button */}
      <div className="pt-3 border-t border-[#1e2230] mt-3">
        <button
          onClick={onOpenExportModal}
          disabled={selectedCount === 0}
          className="btn-primary w-full py-2.5 text-xs font-bold uppercase tracking-wider"
        >
          <span>Export</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>
    </aside>
  );
};
