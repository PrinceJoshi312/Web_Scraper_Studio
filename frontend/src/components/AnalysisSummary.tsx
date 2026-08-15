import React from 'react';
import type { NormalizedDocument } from '../types';
import { CheckCircle2, Globe, Clock, HardDrive, ShieldAlert, Cpu } from 'lucide-react';

interface AnalysisSummaryProps {
  document: NormalizedDocument;
}

export const AnalysisSummary: React.FC<AnalysisSummaryProps> = ({ document }) => {
  const { page, statistics } = document;
  const sizeMb = (page.page_size_bytes / (1024 * 1024)).toFixed(2);

  return (
    <div className="bg-slate-900/90 border-b border-slate-800 px-6 py-3.5 backdrop-blur">
      <div className="max-w-[1600px] mx-auto flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        
        {/* Left: Title & Domain */}
        <div className="flex items-start gap-3">
          <div className="p-2 bg-emerald-500/10 border border-emerald-500/20 rounded-xl text-emerald-400 mt-0.5">
            <CheckCircle2 className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h2 className="text-sm font-bold text-slate-100 line-clamp-1">
                {page.title || page.url}
              </h2>
              <span className="badge badge-emerald">✓ Analysis Complete</span>
            </div>
            <div className="flex items-center gap-4 text-xs text-slate-400 mt-1 flex-wrap">
              <span className="flex items-center gap-1 text-slate-300 font-medium">
                <Globe className="w-3.5 h-3.5 text-blue-400" />
                {page.domain}
              </span>
              <span className="flex items-center gap-1">
                <HardDrive className="w-3.5 h-3.5 text-slate-400" />
                {sizeMb} MB
              </span>
              <span className="flex items-center gap-1">
                <Clock className="w-3.5 h-3.5 text-slate-400" />
                {page.fetch_time_seconds}s
              </span>
              <span className="flex items-center gap-1 text-purple-400">
                <Cpu className="w-3.5 h-3.5" />
                {page.fetch_method.toUpperCase()}
              </span>
              {statistics.noise_count > 0 && (
                <span className="flex items-center gap-1 text-amber-400">
                  <ShieldAlert className="w-3.5 h-3.5" />
                  {statistics.noise_count} noise elements flagged
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Right: Quick Counts Pill Bar */}
        <div className="flex items-center gap-2 flex-wrap bg-slate-950/60 p-1.5 rounded-xl border border-slate-800 text-xs">
          <div className="px-2.5 py-1 rounded-lg bg-blue-500/10 text-blue-400 font-semibold border border-blue-500/20">
            {statistics.tables_count} Tables
          </div>
          <div className="px-2.5 py-1 rounded-lg bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/20">
            {statistics.images_count} Images
          </div>
          <div className="px-2.5 py-1 rounded-lg bg-purple-500/10 text-purple-400 font-semibold border border-purple-500/20">
            {statistics.videos_count} Videos
          </div>
          <div className="px-2.5 py-1 rounded-lg bg-amber-500/10 text-amber-400 font-semibold border border-amber-500/20">
            {statistics.files_count} Files
          </div>
          <div className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 font-semibold border border-slate-700">
            {statistics.links_count} Links
          </div>
        </div>

      </div>
    </div>
  );
};
