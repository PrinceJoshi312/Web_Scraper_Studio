import React from 'react';
import type { FileItem } from '../../types';
import { FileDown, ExternalLink } from 'lucide-react';
import { CustomCheckbox } from '../CustomCheckbox';

interface FileCardProps {
  fileItem: FileItem;
  isSelected: boolean;
  onToggleSelect: (id: string) => void;
}

export const FileCard: React.FC<FileCardProps> = ({
  fileItem,
  isSelected,
  onToggleSelect,
}) => {
  return (
    <div className={`light-card p-3.5 flex items-center justify-between gap-3 ${isSelected ? 'selected' : ''}`}>
      <div className="flex items-center gap-3 min-w-0">
        <div className="p-2 rounded-xl bg-sky-50 border border-sky-200 text-sky-600">
          <FileDown className="w-4 h-4" />
        </div>

        <CustomCheckbox
          checked={isSelected}
          onChange={() => onToggleSelect(fileItem.id)}
          label={fileItem.filename}
          sublabel={`${fileItem.extension.toUpperCase()} file`}
        />
      </div>

      <a
        href={fileItem.url}
        target="_blank"
        rel="noreferrer"
        className="btn-ghost-light text-xs p-1.5"
        title="Direct link"
      >
        <ExternalLink className="w-3.5 h-3.5" />
      </a>
    </div>
  );
};
