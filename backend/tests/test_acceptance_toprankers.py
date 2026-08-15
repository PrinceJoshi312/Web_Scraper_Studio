import sys
import requests
import json

# Force UTF-8 stdout
sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = "http://127.0.0.1:8000/api"

def test_toprankers_acceptance_workflow():
    target_url = "https://www.toprankers.com/cbse-class-11-commerce-syllabus"
    print(f"\n1. Requesting analysis for {target_url}...", flush=True)
    
    res = requests.post(f"{BASE_URL}/analyze", json={"url": target_url, "force_browser": False}, timeout=30)
    assert res.status_code == 200, f"Analysis failed with status {res.status_code}: {res.text}"
    
    doc = res.json()
    print(f"[SUCCESS] Analysis succeeded! Session ID: {doc['session_id']}", flush=True)
    print(f"Title: {doc['page']['title']}", flush=True)
    print(f"Detected Tables: {doc['statistics']['tables_count']}", flush=True)
    
    tables = doc["content"]["tables"]
    assert len(tables) > 0, "No tables detected on target page!"
    
    print("\nDetected Syllabus Tables:", flush=True)
    selected_ids = []
    for idx, t in enumerate(tables):
        title = t.get("title") or f"Table {t['id']}"
        print(f"  [{t['id']}] {title} ({t['rows']} rows x {t['columns']} cols)", flush=True)
        selected_ids.append(t['id'])
    
    # 2. Export to PDF
    print(f"\n2. Exporting {len(selected_ids)} tables to PDF...", flush=True)
    pdf_req = {
        "session_id": doc["session_id"],
        "selected_ids": selected_ids,
        "export_format": "pdf",
        "options": {
            "page_size": "A4",
            "orientation": "portrait",
            "include_page_numbers": True,
            "filename": "CBSE_Commerce_Syllabus.pdf"
        }
    }
    
    pdf_res = requests.post(f"{BASE_URL}/export", json=pdf_req)
    assert pdf_res.status_code == 200, f"PDF export failed: {pdf_res.text}"
    job_pdf = pdf_res.json()
    assert job_pdf["status"] == "COMPLETED", f"Job failed: {job_pdf.get('error_message')}"
    print(f"[SUCCESS] PDF export completed! Download URL: {job_pdf['download_url']}", flush=True)
    
    # 3. Export to XLSX
    print(f"\n3. Exporting the same tables to XLSX...", flush=True)
    xlsx_req = {
        "session_id": doc["session_id"],
        "selected_ids": selected_ids,
        "export_format": "xlsx",
        "options": {
            "tables_in_separate_sheets": True,
            "filename": "CBSE_Commerce_Syllabus.xlsx"
        }
    }
    xlsx_res = requests.post(f"{BASE_URL}/export", json=xlsx_req)
    assert xlsx_res.status_code == 200, f"XLSX export failed: {xlsx_res.text}"
    job_xlsx = xlsx_res.json()
    assert job_xlsx["status"] == "COMPLETED", f"Job failed: {job_xlsx.get('error_message')}"
    print(f"[SUCCESS] XLSX export completed! Download URL: {job_xlsx['download_url']}", flush=True)

if __name__ == "__main__":
    test_toprankers_acceptance_workflow()
