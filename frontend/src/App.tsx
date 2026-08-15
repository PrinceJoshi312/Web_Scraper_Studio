import { useState, useEffect } from 'react';
import type { NormalizedDocument, SectionNode } from './types';
import { checkHealth, analyzeUrl, selectPreset, getHistory } from './services/api';
import { AnalysisSummaryHeader } from './components/AnalysisSummaryHeader';
import { Sidebar } from './components/Sidebar';
import type { CategoryKey } from './components/Sidebar';
import { TableCard } from './components/cards/TableCard';
import { ImageCard } from './components/cards/ImageCard';
import { VideoCard } from './components/cards/VideoCard';
import { FileCard } from './components/cards/FileCard';
import { TextCard } from './components/cards/TextCard';
import { StructureTree } from './components/StructureTree';
import { FloatingSelectionBar } from './components/FloatingSelectionBar';
import { ExportModal } from './components/ExportModal';
import { HistoryDrawer } from './components/HistoryDrawer';

import {
  Link as LinkIcon, AlertTriangle, ArrowRight, Sparkles, CheckCircle2,
  Table as TableIcon, Image as ImageIcon, Video, FileDown
} from 'lucide-react';

export function App() {
  const [url, setUrl] = useState('https://www.toprankers.com/cbse-class-11-commerce-syllabus');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [serverHealthy, setServerHealthy] = useState(false);
  
  const [document, setDocument] = useState<NormalizedDocument | null>(null);
  const [activeCategory, setActiveCategory] = useState<CategoryKey>('tables');
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [hideNoise, setHideNoise] = useState(true);
  const [activeTab, setActiveTab] = useState<'content' | 'preview' | 'structure'>('content');

  const [showExportModal, setShowExportModal] = useState(false);
  const [showHistoryDrawer, setShowHistoryDrawer] = useState(false);
  const [historyItems, setHistoryItems] = useState<any[]>([]);

  // Check health on mount
  useEffect(() => {
    checkHealth().then(setServerHealthy);
    const interval = setInterval(() => {
      checkHealth().then(setServerHealthy);
    }, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleAnalyze = async (forceBrowser = false, targetUrl?: string) => {
    const finalUrl = targetUrl || url;
    if (!finalUrl.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const doc = await analyzeUrl(finalUrl, forceBrowser);
      setDocument(doc);
      
      // Auto-select the first table by default as the signature active card
      if (doc.content.tables.length > 0) {
        setSelectedIds(new Set([doc.content.tables[0].id]));
      } else {
        setSelectedIds(new Set());
      }
      setActiveCategory('tables');
    } catch (err: any) {
      setError(err.message || 'Analysis failed. Please check the URL.');
    } finally {
      setLoading(false);
    }
  };

  const handleToggleSelect = (id: string) => {
    const next = new Set(selectedIds);
    if (next.has(id)) {
      next.delete(id);
    } else {
      next.add(id);
    }
    setSelectedIds(next);
  };

  const handleApplyPreset = async (preset: string) => {
    if (!document) return;
    try {
      const ids = await selectPreset(document.session_id, preset);
      setSelectedIds(new Set(ids));
    } catch {
      let items: string[] = [];
      if (preset === 'everything') {
        items = getAllItemIds(document);
      } else if (preset === 'tables_only') {
        items = document.content.tables.map(t => t.id);
      } else if (preset === 'media_only') {
        items = [...document.content.images, ...document.content.videos].map(m => m.id);
      } else if (preset === 'files_only') {
        items = document.content.files.map(f => f.id);
      } else {
        items = getAllItemIds(document, true);
      }
      setSelectedIds(new Set(items));
    }
  };

  const handleToggleSection = (node: SectionNode, select: boolean) => {
    const secIds = getAllNodeItemIds(node);
    const next = new Set(selectedIds);
    for (const id of secIds) {
      if (select) next.add(id);
      else next.delete(id);
    }
    setSelectedIds(next);
  };

  const handleOpenHistory = async () => {
    const items = await getHistory();
    setHistoryItems(items);
    setShowHistoryDrawer(true);
  };

  return (
    <div className="min-h-screen bg-[#f6f5f0] text-[#12131a] font-sans selection:bg-[#0f8b8d]/20">
      {document ? (
        /* Workspace Two-Panel Structure */
        <div className="workspace">
          
          {/* 1. Sidebar (.sidebar) */}
          <Sidebar
            stats={document.statistics}
            page={document.page}
            activeCategory={activeCategory}
            onSelectCategory={setActiveCategory}
            hideNoise={hideNoise}
            onToggleHideNoise={setHideNoise}
            onNewExtraction={() => setDocument(null)}
            serverHealthy={serverHealthy}
          />

          {/* 2. Main Content Panel (.main-panel) */}
          <main className="main-panel">
            
            {/* Header Title & Actions */}
            <AnalysisSummaryHeader
              document={document}
              onOpenHistory={handleOpenHistory}
              onApplyPreset={handleApplyPreset}
            />

            {/* View Tabs Bar */}
            <div className="view-tabs-bar">
              <h2 className="category-heading">
                {activeCategory} (<span className="category-heading-count">{getCategoryItemCount(document, activeCategory, hideNoise)}</span>)
              </h2>

              <div className="view-tabs">
                <button
                  onClick={() => setActiveTab('content')}
                  className={`tab-btn ${activeTab === 'content' ? 'active' : ''}`}
                >
                  Content
                </button>

                <button
                  onClick={() => setActiveTab('preview')}
                  className={`tab-btn ${activeTab === 'preview' ? 'active' : ''}`}
                >
                  Preview
                </button>

                <button
                  onClick={() => setActiveTab('structure')}
                  className={`tab-btn ${activeTab === 'structure' ? 'active' : ''}`}
                >
                  Structure
                </button>
              </div>
            </div>

            {/* Tab Views */}
            {activeTab === 'structure' && (
              <div className="bg-white border border-[#e4e2d8] rounded-2xl p-5 shadow-xs mb-6">
                <StructureTree
                  nodes={document.structure}
                  selectedIds={selectedIds}
                  onToggleItem={handleToggleSelect}
                  onToggleSection={handleToggleSection}
                />
              </div>
            )}

            {activeTab === 'preview' && (
              <div className="bg-white border border-[#e4e2d8] rounded-2xl p-6 space-y-4 text-xs shadow-xs mb-6">
                <h3 className="font-display font-bold text-[#12131a] text-sm">Extraction-Oriented Page Preview</h3>
                <div className="space-y-3">
                  {document.content.headings.map(h => (
                    <div key={h.id} className="p-3.5 rounded-xl bg-[#f6f5f0] border border-[#e4e2d8]">
                      <span className="font-mono text-[10px] font-bold text-[#0f8b8d] uppercase tracking-wider">H{h.level}</span>
                      <p className="font-sans font-semibold text-[#12131a] mt-1">{h.text}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === 'content' && (
              <div className="cards-container">
                {renderCategoryContent(document, activeCategory, hideNoise, selectedIds, handleToggleSelect)}
              </div>
            )}

            {/* Continuation State Guidance */}
            <div className="continuation-state">
              <CheckCircle2 className="continuation-icon" />
              <span>Scroll to view all extracted items or select items to export</span>
            </div>

            {/* Sticky Pill Selection Bar */}
            <FloatingSelectionBar
              document={document}
              selectedIds={selectedIds}
              onRemoveItem={handleToggleSelect}
              onClearAll={() => setSelectedIds(new Set())}
              onOpenExportModal={() => setShowExportModal(true)}
            />

          </main>
        </div>
      ) : (
        /* Pre-Analysis Landing / Input Screen from web-extractor-studio-landing.html */
        <div className="landing-container">
          <div className="landing-card">
            
            {/* Brand Mark */}
            <div className="landing-brand-mark">
              <Sparkles size={22} />
            </div>

            {/* Title & Lede */}
            <h1 className="landing-title">
              Web Extractor Studio
            </h1>
            <p className="landing-lede">
              Extract structured tables, clean text, images, media, and downloadable files from any webpage in seconds.
            </p>

            {/* URL Input Field Wrapper */}
            <div className="url-field-wrapper">
              <label className="url-field-label">Target Webpage URL</label>
              <div className={`url-field ${error ? 'error' : ''}`}>
                <LinkIcon className="url-input-icon" size={16} />
                <input
                  type="url"
                  className="url-input"
                  placeholder="https://example.com/data-or-article-page..."
                  value={url}
                  onChange={(e) => {
                    setUrl(e.target.value);
                    if (error) setError(null);
                  }}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !loading && url.trim()) {
                      handleAnalyze(false);
                    }
                  }}
                  disabled={loading}
                />
                <button
                  onClick={() => handleAnalyze(false)}
                  disabled={loading || !url.trim()}
                  className="btn-analyze"
                >
                  {loading ? (
                    <>
                      <span className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                      <span>Analyzing...</span>
                    </>
                  ) : (
                    <>
                      <span>Analyze</span>
                      <ArrowRight size={14} />
                    </>
                  )}
                </button>
              </div>

              {/* Inline Error Message */}
              {error && (
                <div className="url-error-msg">
                  <AlertTriangle size={14} className="shrink-0" />
                  <span>{error}</span>
                </div>
              )}
            </div>

            {/* Capability Chips */}
            <div className="capability-chips">
              <div className="capability-chip">
                <TableIcon className="capability-chip-icon" size={13} />
                <span>Tables</span>
              </div>
              <div className="capability-chip">
                <ImageIcon className="capability-chip-icon" size={13} />
                <span>Images</span>
              </div>
              <div className="capability-chip">
                <Video className="capability-chip-icon" size={13} />
                <span>Media</span>
              </div>
              <div className="capability-chip">
                <FileDown className="capability-chip-icon" size={13} />
                <span>Files</span>
              </div>
            </div>

            {/* Footer Hint */}
            <div className="footer-hint">
              Paste any article, dataset, documentation, or syllabus page to begin extraction.
            </div>

          </div>
        </div>
      )}

      {/* Export Modal */}
      {showExportModal && document && (
        <ExportModal
          document={document}
          selectedIds={Array.from(selectedIds)}
          onClose={() => setShowExportModal(false)}
        />
      )}

      {/* History Drawer */}
      {showHistoryDrawer && (
        <HistoryDrawer
          history={historyItems}
          onClose={() => setShowHistoryDrawer(false)}
          onRefresh={async () => {
            const items = await getHistory();
            setHistoryItems(items);
          }}
        />
      )}
    </div>
  );
}

// Helpers
function getAllItemIds(doc: NormalizedDocument, excludeNoise = false): string[] {
  const ids: string[] = [];
  const cats = [
    doc.content.headings, doc.content.paragraphs, doc.content.lists,
    doc.content.tables, doc.content.images, doc.content.videos,
    doc.content.audio, doc.content.links, doc.content.files,
    doc.content.code_blocks, doc.content.quotes, doc.content.embeds
  ];
  for (const cat of cats) {
    for (const item of cat) {
      if (!excludeNoise || !item.is_noise) {
        ids.push(item.id);
      }
    }
  }
  return ids;
}

function getAllNodeItemIds(node: SectionNode): string[] {
  let ids = [...node.content_ids];
  for (const child of node.children) {
    ids = ids.concat(getAllNodeItemIds(child));
  }
  return ids;
}

function getCategoryItemCount(doc: NormalizedDocument, cat: CategoryKey, hideNoise: boolean): number {
  let items: any[] = [];
  if (cat === 'tables' || cat === 'overview') items = doc.content.tables;
  else if (cat === 'images') items = doc.content.images;
  else if (cat === 'videos') items = doc.content.videos;
  else if (cat === 'files') items = doc.content.files;
  else if (cat === 'headings') items = doc.content.headings;
  else if (cat === 'paragraphs') items = doc.content.paragraphs;
  else if (cat === 'lists') items = doc.content.lists;
  else if (cat === 'code') items = doc.content.code_blocks;
  else if (cat === 'quotes') items = doc.content.quotes;
  else if (cat === 'links') items = doc.content.links;

  return items.filter(i => !hideNoise || !i.is_noise).length;
}

function renderCategoryContent(
  doc: NormalizedDocument,
  cat: CategoryKey,
  hideNoise: boolean,
  selectedIds: Set<string>,
  onToggleSelect: (id: string) => void
) {
  if (cat === 'tables' || cat === 'overview') {
    const tables = doc.content.tables.filter(t => !hideNoise || !t.is_noise);
    if (tables.length === 0) return <p className="text-xs font-sans text-[#62646d] italic py-8 text-center font-medium">No tables found on this page.</p>;
    return (
      <>
        {tables.map(t => (
          <TableCard key={t.id} table={t} isSelected={selectedIds.has(t.id)} onToggleSelect={onToggleSelect} />
        ))}
      </>
    );
  }

  if (cat === 'images') {
    const images = doc.content.images.filter(i => !hideNoise || !i.is_noise);
    if (images.length === 0) return <p className="text-xs font-sans text-[#62646d] italic py-8 text-center font-medium">No images found on this page.</p>;
    return (
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3.5">
        {images.map(img => (
          <ImageCard key={img.id} image={img} isSelected={selectedIds.has(img.id)} onToggleSelect={onToggleSelect} />
        ))}
      </div>
    );
  }

  if (cat === 'videos') {
    const videos = doc.content.videos.filter(v => !hideNoise || !v.is_noise);
    if (videos.length === 0) return <p className="text-xs font-sans text-[#62646d] italic py-8 text-center font-medium">No videos found on this page.</p>;
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
        {videos.map(v => (
          <VideoCard key={v.id} video={v} isSelected={selectedIds.has(v.id)} onToggleSelect={onToggleSelect} />
        ))}
      </div>
    );
  }

  if (cat === 'files') {
    const files = doc.content.files.filter(f => !hideNoise || !f.is_noise);
    if (files.length === 0) return <p className="text-xs font-sans text-[#62646d] italic py-8 text-center font-medium">No downloadable files found on this page.</p>;
    return (
      <div className="space-y-2.5">
        {files.map(f => (
          <FileCard key={f.id} fileItem={f} isSelected={selectedIds.has(f.id)} onToggleSelect={onToggleSelect} />
        ))}
      </div>
    );
  }

  let textItems: any[] = [];
  if (cat === 'headings') textItems = doc.content.headings;
  else if (cat === 'paragraphs') textItems = doc.content.paragraphs;
  else if (cat === 'lists') textItems = doc.content.lists;
  else if (cat === 'code') textItems = doc.content.code_blocks;
  else if (cat === 'quotes') textItems = doc.content.quotes;
  else if (cat === 'links') textItems = doc.content.links;

  textItems = textItems.filter(i => !hideNoise || !i.is_noise);

  if (textItems.length === 0) return <p className="text-xs font-sans text-[#62646d] italic py-8 text-center font-medium">No items found in this category.</p>;

  return (
    <div className="space-y-2.5">
      {textItems.map(item => (
        <TextCard key={item.id} item={item} isSelected={selectedIds.has(item.id)} onToggleSelect={onToggleSelect} />
      ))}
    </div>
  );
}
