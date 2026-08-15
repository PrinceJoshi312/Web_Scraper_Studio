import React, { useState } from 'react';
import type { NormalizedDocument, ExportOptions, ExportJob } from '../types';
import { createExport, getDownloadUrl } from '../services/api';
import { Download, FileText, Table, FileSpreadsheet, Code, FileCode, Archive, Check, X, Loader2, ChevronDown, ChevronUp } from 'lucide-react';

interface ExportModalProps {
  document: NormalizedDocument;
  selectedIds: string[];
  onClose: () => void;
}

export const ExportModal: React.FC<ExportModalProps> = ({
  document,
  selectedIds,
  onClose,
}) => {
  const [exportFormat, setExportFormat] = useState<'pdf' | 'docx' | 'xlsx' | 'csv' | 'json' | 'markdown' | 'txt' | 'html' | 'zip'>('pdf');
  const [showAdvanced, setShowAdvanced] = useState(false);

  const [options, setOptions] = useState<ExportOptions>({
    page_size: 'A4',
    orientation: 'portrait',
    margins: 'normal',
    include_page_numbers: true,
    include_source_url: true,
    include_extraction_date: true,
    include_toc: false,
    repeat_table_headers: true,
    preserve_headings: true,
    clean_whitespace: true,
    remove_empty_rows: true,
    remove_empty_columns: true,
    preserve_headers: true,
    tables_in_separate_sheets: true,
    filename: `web_extract_${document.session_id.slice(0, 8)}`,
  });

  const [generating, setGenerating] = useState(false);
  const [exportJob, setExportJob] = useState<ExportJob | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const formats = [
    { id: 'pdf', label: 'PDF', desc: 'Document', icon: FileText },
    { id: 'docx', label: 'DOCX', desc: 'Document', icon: FileText },
    { id: 'xlsx', label: 'XLSX', desc: 'Spreadsheet', icon: FileSpreadsheet },
    { id: 'csv', label: 'CSV', desc: 'Data', icon: Table },
    { id: 'markdown', label: 'Markdown', desc: 'Text', icon: FileCode },
    { id: 'json', label: 'JSON', desc: 'Schema', icon: Code },
    { id: 'txt', label: 'TXT', desc: 'Plain Text', icon: FileText },
    { id: 'zip', label: 'ZIP', desc: 'Archive', icon: Archive },
  ];

  const handleGenerate = async () => {
    setGenerating(true);
    setErrorMsg(null);
    try {
      const job = await createExport(document.session_id, selectedIds, exportFormat, options);
      setExportJob(job);
    } catch (err: any) {
      setErrorMsg(err.message || 'Export generation failed');
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-slate-900/50 z-50 flex items-center justify-center p-4 backdrop-blur-xs">
      <div className="bg-white border border-slate-200 rounded-2xl w-full max-w-xl flex flex-col shadow-2xl overflow-hidden animate-fade">
        
        {/* Header */}
        <div className="p-5 border-b border-slate-200 flex items-center justify-between">
          <div>
            <h2 className="text-base font-bold text-slate-900">Export Selection</h2>
            <p className="text-xs text-slate-500">Choose output format for {selectedIds.length} items</p>
          </div>
          <button onClick={onClose} className="btn-ghost-light text-xs p-1">
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Body */}
        <div className="p-6 space-y-5 text-xs">
          
          {/* Format Grid */}
          <div className="grid grid-cols-4 gap-3">
            {formats.map((fmt) => {
              const Icon = fmt.icon;
              const active = exportFormat === fmt.id;
              return (
                <button
                  key={fmt.id}
                  onClick={() => setExportFormat(fmt.id as any)}
                  className={`p-3.5 rounded-xl border text-left flex flex-col justify-between transition-all duration-200 ${
                    active
                      ? 'bg-sky-50 border-sky-500 text-sky-900 shadow-md shadow-sky-500/10 scale-[1.02]'
                      : 'bg-slate-50 border-slate-200 text-slate-600 hover:border-slate-300'
                  }`}
                >
                  <Icon className={`w-4 h-4 mb-3 ${active ? 'text-sky-600' : 'text-slate-400'}`} />
                  <div>
                    <div className="font-bold text-xs text-slate-900">{fmt.label}</div>
                    <div className="text-[10px] text-slate-500">{fmt.desc}</div>
                  </div>
                </button>
              );
            })}
          </div>

          {/* Advanced Options */}
          <div className="pt-2">
            <button
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-900 font-semibold transition"
            >
              <span>Advanced options</span>
              {showAdvanced ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>

            {showAdvanced && (
              <div className="mt-3 p-4 bg-slate-50 border border-slate-200 rounded-xl space-y-3 animate-fade">
                {exportFormat === 'pdf' && (
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-slate-600 mb-1">Page Size</label>
                      <select
                        value={options.page_size}
                        onChange={(e) => setOptions({ ...options, page_size: e.target.value as any })}
                        className="w-full bg-white border border-slate-200 rounded-lg p-2 text-slate-800"
                      >
                        <option value="A4">A4</option>
                        <option value="Letter">Letter</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-slate-600 mb-1">Orientation</label>
                      <select
                        value={options.orientation}
                        onChange={(e) => setOptions({ ...options, orientation: e.target.value as any })}
                        className="w-full bg-white border border-slate-200 rounded-lg p-2 text-slate-800"
                      >
                        <option value="portrait">Portrait</option>
                        <option value="landscape">Landscape</option>
                      </select>
                    </div>
                  </div>
                )}

                <div>
                  <label className="block text-slate-600 mb-1">Filename</label>
                  <input
                    type="text"
                    value={options.filename || ''}
                    onChange={(e) => setOptions({ ...options, filename: e.target.value })}
                    className="w-full bg-white border border-slate-200 rounded-lg p-2 text-slate-800 outline-none"
                  />
                </div>
              </div>
            )}
          </div>

          {errorMsg && (
            <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-rose-600 text-xs">
              {errorMsg}
            </div>
          )}

          {/* Download Link */}
          {exportJob && exportJob.status === 'COMPLETED' && (
            <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-xl flex items-center justify-between">
              <div className="flex items-center gap-2 text-emerald-700 font-bold">
                <Check className="w-4 h-4" />
                <span>Export generated successfully</span>
              </div>

              <a
                href={getDownloadUrl(exportJob.job_id)}
                download={exportJob.filename}
                className="btn-primary-gradient text-xs py-1.5 px-4"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Download</span>
              </a>
            </div>
          )}

        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-200 flex items-center justify-end gap-3">
          <button onClick={onClose} className="btn-secondary-light text-xs">
            Cancel
          </button>

          <button
            onClick={handleGenerate}
            disabled={generating}
            className="btn-primary-gradient text-xs"
          >
            {generating ? (
              <>
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                <span>Generating...</span>
              </>
            ) : (
              <span>Generate</span>
            )}
          </button>
        </div>

      </div>
    </div>
  );
};
