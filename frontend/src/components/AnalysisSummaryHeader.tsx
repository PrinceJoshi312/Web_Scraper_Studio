import React, { useState } from 'react';
import type { NormalizedDocument } from '../types';
import { ChevronDown, ChevronUp, History, Sparkles } from 'lucide-react';

interface AnalysisSummaryHeaderProps {
  document: NormalizedDocument;
  onOpenHistory: () => void;
  onApplyPreset: (preset: string) => void;
}

export const AnalysisSummaryHeader: React.FC<AnalysisSummaryHeaderProps> = ({
  document,
  onOpenHistory,
  onApplyPreset,
}) => {
  const [showDetails, setShowDetails] = useState(false);
  const [showSmartSelect, setShowSmartSelect] = useState(false);
  const { page, statistics } = document;

  return (
    <div>
      {/* Header Section (.header-section) */}
      <div className="header-section">
        <div>
          <h1 className="page-title">
            {page.title || page.url}
          </h1>
          <p className="page-subtitle">
            Extracted from <span className="page-subtitle-domain">{page.domain}</span>
          </p>
        </div>

        {/* Header Actions (.header-actions) */}
        <div className="header-actions">
          {/* Smart Select Dropdown */}
          <div className="relative">
            <button
              onClick={() => setShowSmartSelect(!showSmartSelect)}
              className="btn-action-light"
            >
              <Sparkles size={14} className="text-[#0f8b8d]" />
              <span>Smart select</span>
              <ChevronDown size={14} className="text-[#62646d]" />
            </button>

            {showSmartSelect && (
              <div className="absolute right-0 mt-1.5 w-48 bg-white border border-[#e4e2d8] rounded-xl shadow-xl z-50 py-1.5 animate-fade">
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
                    className="w-full text-left px-3.5 py-2 text-xs text-[#12131a] hover:bg-[#f6f5f0] hover:text-[#0f8b8d] font-sans font-medium transition"
                  >
                    {p.label}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* History Button */}
          <button
            onClick={onOpenHistory}
            className="btn-action-light"
            title="Extraction History"
          >
            <History size={14} />
            <span>History</span>
          </button>
        </div>
      </div>

      {/* Collapsible View Analysis Details */}
      <div className="mb-4">
        <button
          onClick={() => setShowDetails(!showDetails)}
          className="text-xs text-[#62646d] hover:text-[#12131a] font-sans font-medium flex items-center gap-1.5 transition"
        >
          <span>View analysis details</span>
          {showDetails ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </button>

        {showDetails && (
          <div className="mt-3 p-4 bg-white border border-[#e4e2d8] rounded-xl text-xs space-y-2 text-[#62646d] animate-fade max-w-lg shadow-sm">
            <div className="flex justify-between">
              <span>HTTP Status:</span>
              <span className="font-mono text-emerald-600 font-bold">{page.status_code} OK</span>
            </div>
            <div className="flex justify-between">
              <span>Fetch Time / Engine:</span>
              <span className="font-mono text-[#12131a] font-medium">{page.fetch_time_seconds}s ({page.fetch_method})</span>
            </div>
            <div className="flex justify-between">
              <span>Page HTML Size:</span>
              <span className="font-mono text-[#12131a] font-medium">{(page.page_size_bytes / 1024).toFixed(1)} KB</span>
            </div>
            <div className="flex justify-between border-t border-[#e4e2d8] pt-2">
              <span>Headings:</span>
              <span className="font-mono text-[#12131a] font-medium">{statistics.headings_count}</span>
            </div>
            <div className="flex justify-between">
              <span>Paragraphs:</span>
              <span className="font-mono text-[#12131a] font-medium">{statistics.paragraphs_count}</span>
            </div>
            <div className="flex justify-between">
              <span>Lists:</span>
              <span className="font-mono text-[#12131a] font-medium">{statistics.lists_count}</span>
            </div>
            {statistics.noise_count > 0 && (
              <div className="flex justify-between">
                <span>Noise elements:</span>
                <span className="font-mono text-[#c97a1f] font-bold">{statistics.noise_count}</span>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
