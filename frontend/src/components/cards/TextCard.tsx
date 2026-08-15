import React from 'react';
import type { HeadingItem, ParagraphItem, ListItem, CodeBlockItem, QuoteItem, LinkItem } from '../../types';
import { CustomCheckbox } from '../CustomCheckbox';

interface TextCardProps {
  item: HeadingItem | ParagraphItem | ListItem | CodeBlockItem | QuoteItem | LinkItem;
  isSelected: boolean;
  onToggleSelect: (id: string) => void;
}

export const TextCard: React.FC<TextCardProps> = ({
  item,
  isSelected,
  onToggleSelect,
}) => {
  return (
    <div className={`light-card p-3.5 flex items-start gap-3 ${isSelected ? 'selected' : ''}`}>
      <CustomCheckbox
        checked={isSelected}
        onChange={() => onToggleSelect(item.id)}
      />

      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1">
          {item.type === 'heading' && <span className="text-[10px] font-extrabold text-sky-600 uppercase">H{(item as HeadingItem).level}</span>}
          {item.type === 'paragraph' && <span className="text-[10px] text-slate-500 font-mono font-medium">{(item as ParagraphItem).word_count} words</span>}
          {item.type === 'list' && <span className="text-[10px] text-emerald-600 font-bold uppercase">{(item as ListItem).list_type} list</span>}
          {item.type === 'code_block' && <span className="text-[10px] text-amber-600 font-mono font-bold">{(item as CodeBlockItem).language || 'code'}</span>}
          {item.type === 'quote' && <span className="text-[10px] text-purple-600 font-bold">quote</span>}
          {item.type === 'link' && <span className="text-[10px] text-slate-500 font-mono font-medium">link</span>}
        </div>

        {item.type === 'heading' && (
          <h3 className="text-xs font-bold text-slate-900 font-sans">{(item as HeadingItem).text}</h3>
        )}

        {item.type === 'paragraph' && (
          <p className="text-xs text-slate-700 leading-relaxed font-sans font-normal">{(item as ParagraphItem).text}</p>
        )}

        {item.type === 'list' && (
          <ul className="list-disc list-inside text-xs text-slate-700 space-y-0.5 font-sans">
            {(item as ListItem).items.slice(0, 3).map((b, i) => (
              <li key={i} className="truncate">{b}</li>
            ))}
            {(item as ListItem).items.length > 3 && (
              <li className="text-slate-400 text-[11px]">+{(item as ListItem).items.length - 3} more items</li>
            )}
          </ul>
        )}

        {item.type === 'code_block' && (
          <pre className="bg-slate-900 p-3 rounded-xl text-[11px] font-mono text-slate-100 overflow-x-auto max-h-28">
            {(item as CodeBlockItem).code}
          </pre>
        )}

        {item.type === 'quote' && (
          <blockquote className="border-l-2 border-purple-500 pl-2.5 italic text-xs text-slate-700">
            "{(item as QuoteItem).text}"
          </blockquote>
        )}

        {item.type === 'link' && (
          <div>
            <p className="text-xs font-bold text-slate-800">{(item as LinkItem).text}</p>
            <p className="text-[11px] text-slate-500 truncate font-mono">{(item as LinkItem).href}</p>
          </div>
        )}
      </div>
    </div>
  );
};
