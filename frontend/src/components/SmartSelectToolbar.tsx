import React, { useState } from 'react';
import { Sparkles, ChevronDown } from 'lucide-react';

interface SmartSelectToolbarProps {
  onApplyPreset: (preset: string) => void;
  onSelectAllVisible: () => void;
  onClearAll: () => void;
  selectedCount: number;
}

export const SmartSelectToolbar: React.FC<SmartSelectToolbarProps> = ({
  onApplyPreset,
  onSelectAllVisible,
  onClearAll,
  selectedCount,
}) => {
  const [openDropdown, setOpenDropdown] = useState(false);

  const presets = [
    { id: 'main_content', label: 'Main content only' },
    { id: 'tables_only', label: 'All tables' },
    { id: 'media_only', label: 'All media (images & videos)' },
    { id: 'files_only', label: 'Downloadable files' },
    { id: 'everything', label: 'Everything' },
  ];

  return (
    <div className="bg-[#090a0f] border-b border-[#1e2230] px-6 py-2 flex items-center justify-between gap-4 text-xs">
      
      {/* Compact Smart Select Dropdown */}
      <div className="relative">
        <button
          onClick={() => setOpenDropdown(!openDropdown)}
          className="btn-secondary text-xs px-3 py-1.5"
        >
          <Sparkles className="w-3.5 h-3.5 text-blue-400" />
          <span>Smart Select</span>
          <ChevronDown className="w-3.5 h-3.5 text-gray-400" />
        </button>

        {openDropdown && (
          <div className="absolute left-0 mt-1.5 w-52 bg-[#141722] border border-[#1e2230] rounded-xl shadow-xl z-50 py-1 animate-fade">
            {presets.map((p) => (
              <button
                key={p.id}
                onClick={() => {
                  onApplyPreset(p.id);
                  setOpenDropdown(false);
                }}
                className="w-full text-left px-3 py-2 text-xs text-gray-300 hover:text-white hover:bg-blue-600/20 transition flex items-center justify-between"
              >
                <span>{p.label}</span>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Select Category / Clear Selection */}
      <div className="flex items-center gap-3">
        <button
          onClick={onSelectAllVisible}
          className="btn-ghost text-xs"
        >
          Select category
        </button>

        {selectedCount > 0 && (
          <button
            onClick={onClearAll}
            className="btn-ghost text-xs text-gray-400 hover:text-rose-400"
          >
            Clear selection ({selectedCount})
          </button>
        )}
      </div>

    </div>
  );
};
