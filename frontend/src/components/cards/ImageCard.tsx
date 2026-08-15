import React from 'react';
import type { ImageItem } from '../../types';
import { Image as ImageIcon } from 'lucide-react';
import { CustomCheckbox } from '../CustomCheckbox';

interface ImageCardProps {
  image: ImageItem;
  isSelected: boolean;
  onToggleSelect: (id: string) => void;
}

export const ImageCard: React.FC<ImageCardProps> = ({
  image,
  isSelected,
  onToggleSelect,
}) => {
  return (
    <div className={`light-card overflow-hidden flex flex-col justify-between ${isSelected ? 'selected' : ''}`}>
      {/* Thumbnail Box */}
      <div className="relative aspect-video w-full bg-slate-100 border-b border-slate-200 flex items-center justify-center overflow-hidden">
        <img
          src={image.src}
          alt={image.alt || 'Extracted image'}
          className="w-full h-full object-cover transition-transform duration-200 hover:scale-105"
          onError={(e) => {
            (e.target as HTMLElement).style.display = 'none';
          }}
        />
        <ImageIcon className="w-6 h-6 text-slate-300 absolute" />
      </div>

      {/* Info & Custom Checkbox */}
      <div className="p-3 space-y-1">
        <CustomCheckbox
          checked={isSelected}
          onChange={() => onToggleSelect(image.id)}
          label={image.alt || image.title || image.id}
          sublabel={image.width && image.height ? `${image.width} × ${image.height} px` : undefined}
        />
      </div>
    </div>
  );
};
