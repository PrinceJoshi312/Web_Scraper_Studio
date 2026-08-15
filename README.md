# Web Extractor Studio 🌐⚡

> **A visual web content extraction studio and normalization engine.**  
> Convert unstructured webpages into structured, export-ready datasets (Tables, Text, Media, Files) in seconds.

---

## ✨ Features

- **Multi-Category Extraction Engine**:
  - 📊 **Tables**: Auto-detection, cell matrix extraction, header row inference, and structure preservation.
  - 🖼️ **Media**: High-resolution image scraping, embedded video detection (YouTube, Vimeo, HTML5), and audio players.
  - 📁 **Files**: Downloadable assets detection (`.pdf`, `.docx`, `.xlsx`, `.csv`, `.zip`, etc.).
  - 📝 **Structured Text**: Headings hierarchy (`h1`-`h6`), paragraphs, numbered/bulleted lists, blockquotes, and code snippets.
- **Smart Noise Filtering**: Auto-detects and isolates header navigations, footer boilerplate, cookie banners, and sidebar noise.
- **Dual-Engine Pipeline**: Fast HTTP scraping via `httpx` & `BeautifulSoup` with automatic fallback to headless browser rendering via `playwright` for dynamic JavaScript/SPA sites.
- **Normalized Document Model**: Content-addressed identifiers and clean hierarchical section trees.
- **Multi-Format Export**:
  - `JSON` (Full normalized document)
  - `CSV` (Table data)
  - `XLSX` (Excel workbook with multiple sheets)
  - `Markdown` (Clean document structure)
  - `DOCX` (Word document)
  - `PDF` (Formatted document export)
  - `ZIP` (Media and bundle archives)
- **Modern Desktop-Grade UI**:
  - Two-panel workspace with fixed sidebar navigation (`#12131a` ink theme) and paper canvas (`#f6f5f0`).
  - Signature **Scanner Reticle** active selection indicator.
  - Sticky bottom selection bar for bulk actions.
  - Full extraction history drawer.

---

## 🛠️ Architecture

```text
Web Extractor Studio
├── backend/                  # FastAPI Application
│   ├── app/
│   │   ├── api/routes.py     # API endpoints (/api/analyze, /api/export, etc.)
│   │   ├── core/             # Extractor, normalizer, noise filter, exporter
│   │   ├── models/           # Pydantic schemas & document models
│   │   └── main.py           # FastAPI entrypoint
│   └── requirements.txt
└── frontend/                 # Vite + React + TypeScript Application
    ├── src/
    │   ├── components/       # UI components, cards, modals, sidebar
    │   ├── services/         # Axios API client
    │   ├── types/            # TypeScript data contracts
    │   ├── App.tsx           # Main application view
    │   └── index.css         # Design system & tokens
    └── package.json
```

---

## 🚀 Quick Start

### 1. Backend Setup (FastAPI)

```bash
cd backend
python -m venv venv

# Windows:
.\venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
playwright install chromium

uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Backend API will be running at `http://127.0.0.1:8000`.

### 2. Frontend Setup (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Frontend application will be accessible at `http://localhost:5173`.

---

## 📄 License
MIT
