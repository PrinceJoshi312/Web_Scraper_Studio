import React from 'react';
import type { VideoItem } from '../../types';
import { Video, Play } from 'lucide-react';
import { CustomCheckbox } from '../CustomCheckbox';

interface VideoCardProps {
  video: VideoItem;
  isSelected: boolean;
  onToggleSelect: (id: string) => void;
}

export const VideoCard: React.FC<VideoCardProps> = ({
  video,
  isSelected,
  onToggleSelect,
}) => {
  return (
    <div className={`light-card p-3 space-y-2.5 ${isSelected ? 'selected' : ''}`}>
      <div className="relative aspect-video w-full bg-slate-100 rounded-xl overflow-hidden border border-slate-200 flex items-center justify-center">
        {video.thumbnail_url ? (
          <img src={video.thumbnail_url} alt={video.title || 'Video'} className="w-full h-full object-cover" />
        ) : (
          <Video className="w-6 h-6 text-slate-300" />
        )}
        <div className="absolute inset-0 bg-slate-900/30 flex items-center justify-center">
          <div className="w-8 h-8 rounded-full bg-sky-600 text-white flex items-center justify-center shadow-md">
            <Play className="w-3.5 h-3.5 fill-current ml-0.5" />
          </div>
        </div>
      </div>

      <CustomCheckbox
        checked={isSelected}
        onChange={() => onToggleSelect(video.id)}
        label={video.title || video.url}
        sublabel={video.provider.toUpperCase()}
      />
    </div>
  );
};
