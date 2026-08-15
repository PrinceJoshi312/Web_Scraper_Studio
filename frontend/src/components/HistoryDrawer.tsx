import React from 'react';
import type { HistoryItem } from '../types';
import { getDownloadUrl, deleteHistoryItem } from '../services/api';
import { History, Download, Trash2, X, Globe, Calendar } from 'lucide-react';

interface HistoryDrawerProps {
  history: HistoryItem[];
  onClose: () => void;
  onRefresh: () => void;
}

export const HistoryDrawer: React.FC<HistoryDrawerProps> = ({
  history,
  onClose,
  onRefresh,
}) => {
  const handleDelete = async (jobId: string) => {
    await deleteHistoryItem(jobId);
    onRefresh();
  };

  return (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex justify-end">
      <div className="bg-slate-900 border-l border-slate-800 w-full max-w-md h-full flex flex-col shadow-2xl animate-fade-in">
        
        {/* Drawer Header */}
        <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-950/60">
          <div className="flex items-center gap-2">
            <History className="w-5 h-5 text-blue-400" />
            <h2 className="text-sm font-bold text-slate-100 uppercase tracking-wider">
              Extraction History
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg bg-slate-800 text-slate-400 hover:text-white"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* History List */}
        <div className="p-4 overflow-y-auto flex-1 space-y-3">
          {history.length === 0 ? (
            <div className="text-center py-16 text-slate-500 text-xs">
              <History className="w-10 h-10 mx-auto mb-2 opacity-30" />
              <p>No recent extractions yet.</p>
            </div>
          ) : (
            history.map((item) => (
              <div
                key={item.job_id}
                className="p-3.5 rounded-2xl bg-slate-955 border border-slate-800 hover:border-slate-700 transition flex flex-col justify-between text-xs space-y-2"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h4 className="font-bold text-slate-200 line-clamp-1">{item.title || item.url}</h4>
                    <p className="text-[11px] text-slate-400 flex items-center gap-1 mt-0.5">
                      <Globe className="w-3 h-3 text-blue-400" />
                      <span className="truncate max-w-[200px]">{item.url}</span>
                    </p>
                  </div>
                  <span className="badge badge-blue text-[9px] uppercase font-bold">
                    {item.format}
                  </span>
                </div>

                <div className="flex items-center justify-between text-[11px] text-slate-400 pt-2 border-t border-slate-800/80">
                  <span className="flex items-center gap-1">
                    <Calendar className="w-3 h-3 text-slate-500" />
                    {new Date(item.created_at).toLocaleDateString()}
                  </span>
                  <span>{item.item_count} items</span>
                </div>

                <div className="flex items-center justify-end gap-2 pt-1">
                  <a
                    href={getDownloadUrl(item.job_id)}
                    download={item.filename}
                    className="px-3 py-1.5 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 text-blue-300 font-semibold flex items-center gap-1 transition"
                  >
                    <Download className="w-3.5 h-3.5" />
                    <span>Download</span>
                  </a>
                  <button
                    onClick={() => handleDelete(item.job_id)}
                    className="p-1.5 rounded-lg bg-slate-800 text-slate-400 hover:text-rose-400 transition"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>

      </div>
    </div>
  );
};
