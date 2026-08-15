import React from 'react';
import type { NormalizedDocument } from '../types';
import { ArrowLeft, History, Sparkles } from 'lucide-react';

interface HeaderProps {
  document: NormalizedDocument | null;
  onNewExtraction: () => void;
  serverHealthy: boolean;
  onToggleHistory: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  document,
  onNewExtraction,
  serverHealthy,
  onToggleHistory,
}) => {
  return (
    <header className="bg-white border-b border-slate-200/80 px-8 py-3.5 sticky top-0 z-40 shadow-xs">
      <div className="max-w-6xl mx-auto flex items-center justify-between">
        
        {/* Brand Logo & Name */}
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-sky-500 to-indigo-600 flex items-center justify-center shadow-md shadow-sky-500/20 text-white">
            <Sparkles className="w-4 h-4" />
          </div>
          <span className="text-base font-extrabold tracking-tight text-slate-900">
            Web Extractor Studio
          </span>
        </div>

        {/* Right Actions */}
        <div className="flex items-center gap-4">
          
          {/* Status Dot */}
          <div className="flex items-center gap-2 text-xs px-3 py-1.5 rounded-full bg-slate-50 border border-slate-200 text-slate-700 font-medium">
            {serverHealthy ? (
              <>
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse shadow-sm shadow-emerald-500/50" />
                <span>Ready</span>
              </>
            ) : (
              <>
                <span className="w-2 h-2 rounded-full bg-amber-500 animate-pulse shadow-sm shadow-amber-500/50" />
                <span className="text-amber-600">Connecting</span>
              </>
            )}
          </div>

          <button
            onClick={onToggleHistory}
            className="btn-ghost-light text-xs"
            title="Extraction History"
          >
            <History className="w-4 h-4" />
          </button>

          {document && (
            <button
              onClick={onNewExtraction}
              className="btn-secondary-light text-xs"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>New Extraction</span>
            </button>
          )}

        </div>

      </div>
    </header>
  );
};
