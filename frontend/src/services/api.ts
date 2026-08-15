import type { NormalizedDocument, ExportOptions, ExportJob, HistoryItem } from '../types';

const API_BASE = 'http://127.0.0.1:8000/api';

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
  } catch {
    return false;
  }
}

export async function analyzeUrl(url: string, forceBrowser = false): Promise<NormalizedDocument> {
  const res = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, force_browser: forceBrowser }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Analysis failed' }));
    throw new Error(err.detail || `Server returned ${res.status}`);
  }

  return res.json();
}

export async function selectPreset(sessionId: string, preset: string): Promise<string[]> {
  const res = await fetch(`${API_BASE}/analyze/preset`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, preset }),
  });

  if (!res.ok) {
    throw new Error('Failed to apply preset');
  }

  const data = await res.json();
  return data.selected_ids;
}

export async function createExport(
  sessionId: string,
  selectedIds: string[],
  exportFormat: string,
  options: Partial<ExportOptions> = {}
): Promise<ExportJob> {
  const res = await fetch(`${API_BASE}/export`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      selected_ids: selectedIds,
      export_format: exportFormat,
      options,
    }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Export generation failed' }));
    throw new Error(err.detail || `Export failed with status ${res.status}`);
  }

  return res.json();
}

export async function getHistory(): Promise<HistoryItem[]> {
  try {
    const res = await fetch(`${API_BASE}/history`);
    if (!res.ok) return [];
    return res.json();
  } catch {
    return [];
  }
}

export async function deleteHistoryItem(jobId: string): Promise<void> {
  await fetch(`${API_BASE}/history/${jobId}`, { method: 'DELETE' });
}

export function getDownloadUrl(jobId: string): string {
  return `${API_BASE}/download/${jobId}`;
}
