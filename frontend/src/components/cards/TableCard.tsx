import React, { useState } from 'react';
import type { TableItem } from '../../types';
import { ChevronDown, ChevronUp, ArrowRight, X } from 'lucide-react';

interface TableCardProps {
  table: TableItem;
  isSelected: boolean;
  onToggleSelect: (id: string) => void;
}

export const TableCard: React.FC<TableCardProps> = ({
  table,
  isSelected,
  onToggleSelect,
}) => {
  const [isOpen, setIsOpen] = useState(true);
  const [showFullModal, setShowFullModal] = useState(false);

  // Accurate Header Detection at Data-Mapping Layer:
  // Must check if actual real headers were extracted, avoiding generic placeholder headers
  const hasRealHeaders = Boolean(
    table.has_headers &&
    table.headers &&
    table.headers.length > 0 &&
    table.headers.some(h => h && h.trim().length > 0 && !/^Column\s*\d+$/i.test(h) && !/^Field\s*\d+$/i.test(h))
  );

  const previewRows = table.data.slice(0, 4);

  return (
    <div className={`table-card ${isOpen ? 'open' : ''} ${isSelected ? 'selected' : ''}`}>
      
      {/* Signature Element: Scanner Reticle Brackets (4 corners) ONLY on currently selected card */}
      {isSelected && (
        <>
          <div className="reticle-bracket reticle-tl" />
          <div className="reticle-bracket reticle-tr" />
          <div className="reticle-bracket reticle-bl" />
          <div className="reticle-bracket reticle-br" />
        </>
      )}

      {/* Header Row (.tc-head) */}
      <div className="tc-head" onClick={() => setIsOpen(!isOpen)}>
        <div className="tc-head-left">
          {/* Checkbox for Multi-Select */}
          <input
            type="checkbox"
            checked={isSelected}
            onClick={(e) => e.stopPropagation()}
            onChange={() => onToggleSelect(table.id)}
            className="accent-[#0f8b8d] w-4 h-4 rounded cursor-pointer shrink-0"
          />

          <div className="tc-info flex items-center gap-2.5 flex-wrap">
            <span className="tc-name">
              {table.title || `Table ${table.id}`}
            </span>

            {/* Monospace Dimensions */}
            <span className="tc-dims">
              {table.rows} rows · {table.columns} cols
            </span>

            {/* Badge: Detected vs No Headers Detected */}
            {hasRealHeaders ? (
              <span className="tc-badge badge-detected">
                Headers detected
              </span>
            ) : (
              <span className="tc-badge badge-dim">
                No headers detected
              </span>
            )}
          </div>
        </div>

        {/* Chevron Toggle */}
        <div className="tc-toggle">
          {isOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </div>
      </div>

      {/* Collapsible Body (.tc-body) */}
      {isOpen && (
        <div className="tc-body">
          <div className="preview-table-wrapper">
            <table className="preview">
              {/* Only render <thead> if actual headers were detected */}
              {hasRealHeaders && table.headers && (
                <thead>
                  <tr>
                    {table.headers.map((h, i) => (
                      <th key={i}>{h}</th>
                    ))}
                  </tr>
                </thead>
              )}

              {/* Data Rows */}
              <tbody>
                {previewRows.map((row, rI) => (
                  <tr key={rI}>
                    {row.map((cell, cI) => (
                      <td key={cI}>{cell || '-'}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Table Card Footer */}
          <div className="tc-footer">
            <span className="tc-showing">
              Showing preview of {Math.min(4, table.rows)} of {table.rows} rows
            </span>

            <button
              onClick={() => setShowFullModal(true)}
              className="btn-view-full"
            >
              <span>View full table</span>
              <ArrowRight size={13} />
            </button>
          </div>
        </div>
      )}

      {/* Full Modal Preview */}
      {showFullModal && (
        <div className="fixed inset-0 bg-[#12131a]/60 z-50 flex items-center justify-center p-4 backdrop-blur-xs">
          <div className="bg-white border border-[#e4e2d8] rounded-2xl w-full max-w-4xl max-h-[85vh] flex flex-col shadow-2xl animate-fade">
            <div className="p-4 border-b border-[#e4e2d8] flex items-center justify-between">
              <div>
                <h3 className="font-display text-base font-bold text-[#12131a]">{table.title || table.id}</h3>
                <p className="font-mono text-xs text-[#62646d]">{table.rows} rows · {table.columns} columns</p>
              </div>
              <button
                onClick={() => setShowFullModal(false)}
                className="text-[#62646d] hover:text-[#12131a] p-1 rounded-lg"
              >
                <X size={18} />
              </button>
            </div>

            <div className="p-4 overflow-auto flex-1 text-xs">
              <table className="w-full text-left border-collapse border border-[#e4e2d8] font-sans">
                {hasRealHeaders && table.headers && (
                  <thead>
                    <tr className="bg-[#f6f5f0] text-[#12131a]">
                      {table.headers.map((h, i) => (
                        <th key={i} className="p-2.5 border border-[#e4e2d8] font-bold">{h}</th>
                      ))}
                    </tr>
                  </thead>
                )}
                <tbody>
                  {table.data.map((r, rI) => (
                    <tr key={rI} className="border-b border-[#e4e2d8] text-[#12131a] hover:bg-[#f6f5f0]/40">
                      {r.map((c, cI) => (
                        <td key={cI} className="p-2.5 border border-[#e4e2d8]">{c}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
