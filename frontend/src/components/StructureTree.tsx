import React from 'react';
import type { SectionNode } from '../types';
import { FileText, ChevronRight, ChevronDown, CheckSquare, Square } from 'lucide-react';

interface StructureTreeProps {
  nodes: SectionNode[];
  selectedIds: Set<string>;
  onToggleItem: (id: string) => void;
  onToggleSection: (node: SectionNode, select: boolean) => void;
}

export const StructureTree: React.FC<StructureTreeProps> = ({
  nodes,
  selectedIds,
  onToggleItem,
  onToggleSection,
}) => {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 text-xs">
      <h3 className="font-bold text-slate-200 uppercase text-[10px] tracking-wider mb-3">
        Document Section Tree Hierarchy
      </h3>
      <div className="space-y-2">
        {nodes.map((node) => (
          <SectionTreeNode
            key={node.id}
            node={node}
            selectedIds={selectedIds}
            onToggleItem={onToggleItem}
            onToggleSection={onToggleSection}
          />
        ))}
      </div>
    </div>
  );
};

const SectionTreeNode: React.FC<{
  node: SectionNode;
  selectedIds: Set<string>;
  onToggleItem: (id: string) => void;
  onToggleSection: (node: SectionNode, select: boolean) => void;
}> = ({ node, selectedIds, onToggleItem, onToggleSection }) => {
  const [open, setOpen] = React.useState(true);

  // Check how many items in this section node are selected
  const allIds = getAllSectionItemIds(node);
  const selectedCount = allIds.filter((id) => selectedIds.has(id)).length;
  const isFullySelected = allIds.length > 0 && selectedCount === allIds.length;
  const isPartiallySelected = selectedCount > 0 && selectedCount < allIds.length;

  return (
    <div className="pl-2 border-l border-slate-800">
      <div className="flex items-center justify-between py-1.5 px-2 rounded-lg hover:bg-slate-800/60 transition group">
        <div className="flex items-center gap-2 cursor-pointer" onClick={() => setOpen(!open)}>
          {node.children.length > 0 ? (
            open ? <ChevronDown className="w-3.5 h-3.5 text-slate-400" /> : <ChevronRight className="w-3.5 h-3.5 text-slate-400" />
          ) : (
            <FileText className="w-3.5 h-3.5 text-blue-400" />
          )}

          <span className="font-bold text-slate-200 group-hover:text-blue-300 transition">
            {node.title}
          </span>
          <span className="text-[10px] text-slate-400">({allIds.length} items)</span>
        </div>

        <button
          type="button"
          onClick={() => onToggleSection(node, !isFullySelected)}
          className={`flex items-center gap-1 text-[11px] font-semibold px-2 py-0.5 rounded transition ${
            isFullySelected
              ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30'
              : isPartiallySelected
              ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30'
              : 'bg-slate-800 text-slate-400 hover:text-slate-200'
          }`}
        >
          {isFullySelected ? <CheckSquare className="w-3.5 h-3.5" /> : <Square className="w-3.5 h-3.5" />}
          <span>{isFullySelected ? 'Deselect Section' : 'Select Section'}</span>
        </button>
      </div>

      {open && node.children.length > 0 && (
        <div className="ml-3 mt-1 space-y-1">
          {node.children.map((child) => (
            <SectionTreeNode
              key={child.id}
              node={child}
              selectedIds={selectedIds}
              onToggleItem={onToggleItem}
              onToggleSection={onToggleSection}
            />
          ))}
        </div>
      )}
    </div>
  );
};

function getAllSectionItemIds(node: SectionNode): string[] {
  let ids = [...node.content_ids];
  for (const child of node.children) {
    ids = ids.concat(getAllSectionItemIds(child));
  }
  return ids;
}
