"""
Generate a project documentation DOCX for the workspace.

What this script does:
- Scans key project files (main.py, crud.py, models.py, schemas.py, database.py)
- Extracts API endpoint declarations found in `main.py`
- Generates two simple flow-diagram PNGs using Pillow
- Creates `docs/Project_Documentation.docx` containing:
  - Project overview
  - Software Requirements Specification (SRS)
  - API endpoint descriptions (based on discovered decorators and Pydantic schemas)
  - Embedded flow diagrams

Run:
    python docs/generate_project_doc.py

This file requires `python-docx` and `Pillow`.
"""
import os
import re
from pathlib import Path
from io import BytesIO

try:
    from docx import Document
    from docx.shared import Inches
except Exception:
    raise RuntimeError("This script requires python-docx. Install with `pip install python-docx`")

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception:
    raise RuntimeError("This script requires Pillow. Install with `pip install Pillow`")

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
DIAG_DIR = DOCS_DIR / "diagrams"
DOC_PATH = DOCS_DIR / "Project_Documentation.docx"

FILES_TO_SCAN = ["main.py", "crud.py", "models.py", "schemas.py", "database.py"]


def read_file(path: Path):
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return ""


def find_endpoints(main_py_text: str):
    # find lines with decorators like @app.get("/api/records") or @app.post(...)
    pattern = re.compile(r"@app\.(get|post|put|delete)\(([^)]*)\)")
    endpoints = []
    for m in pattern.finditer(main_py_text):
        method = m.group(1).upper()
        raw = m.group(2).strip()
        # crude extraction of path string
        path = raw
        if (path.startswith('"') and path.endswith('"')) or (path.startswith("'") and path.endswith("'")):
            path = path[1:-1]
        else:
            m = re.search(r'["\'](.*?)["\']', raw)
            if m:
                path = m.group(1)
        endpoints.append({"method": method, "path": path})
    return endpoints


def simple_flow_diagram(path: Path, title: str, boxes: list):
    # boxes: list of (text, x, y)
    w, h = 900, 220
    im = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(im)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None

    # draw title
    draw.text((10, 8), title, fill="black", font=font)

    # draw boxes and arrows
    for i, (text, bx, by) in enumerate(boxes):
        box_w, box_h = 180, 60
        draw.rectangle([bx, by, bx + box_w, by + box_h], outline="black", width=2)
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
        except Exception:
            try:
                tw, th = draw.textsize(text, font=font)
            except Exception:
                tw, th = (len(text) * 6, 10)
        tx = bx + (box_w - tw) / 2
        ty = by + (box_h - th) / 2
        draw.text((tx, ty), text, fill="black", font=font)
        # arrow to next box
        if i < len(boxes) - 1:
            nx, ny = boxes[i + 1][1], boxes[i + 1][2]
            start = (bx + box_w, by + box_h / 2)
            end = (nx, ny + box_h / 2)
            # simple line arrow
            draw.line([start, end], fill="black", width=2)
            # arrow head
            ah = 8
            draw.polygon([(end[0], end[1]), (end[0] - ah, end[1] - ah), (end[0] - ah, end[1] + ah)], fill="black")

    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    return path


def build_doc(endpoints, files_contents):
    doc = Document()
    doc.add_heading("Project Documentation", level=1)
    doc.add_paragraph("Generated documentation describing project purpose, SRS, APIs, and flow diagrams.")

    # Project overview
    doc.add_heading("Project Overview", level=2)
    doc.add_paragraph("This project is a small FastAPI application that provides CRUD APIs for simple numeric records. "
                      "Each record stores two input numbers and their computed total. The app also serves a simple HTML page at '/'.")

    doc.add_heading("Files Present", level=3)
    for f in FILES_TO_SCAN:
        doc.add_paragraph(f, style="List Bullet")

    # SRS
    doc.add_heading("Software Requirements Specification (SRS)", level=2)
    doc.add_heading("Purpose", level=3)
    doc.add_paragraph("Provide a REST API and a small HTML UI to create, view, update, and delete numeric records. Records persist into a local SQLite database (data.db).")

    doc.add_heading("Scope", level=3)
    doc.add_paragraph("The system enables users or clients to submit two integers and persist their sum. It exposes standard CRUD endpoints under /api/records.")

    doc.add_heading("Functional Requirements", level=3)
    frs = [
        "FR1: Create a record with two integers and store the computed total.",
        "FR2: Retrieve list of existing records.",
        "FR3: Update a record's values and recompute total.",
        "FR4: Delete a record by id.",
        "FR5: Serve an index HTML page at '/', and static assets under /static."
    ]
    for item in frs:
        doc.add_paragraph(item, style="List Number")

    doc.add_heading("Non-Functional Requirements", level=3)
    nfrs = [
        "NFR1: Persistence using SQLite (local file).",
        "NFR2: Use FastAPI for API performance and automatic docs.",
        "NFR3: Thin, maintainable code with unit tests (pytest)."
    ]
    for item in nfrs:
        doc.add_paragraph(item, style="List Bullet")

    # API
    doc.add_heading("API Endpoints", level=2)
    if endpoints:
        for ep in endpoints:
            doc.add_heading(f"{ep['method']} {ep['path']}", level=3)
            if ep['method'] == 'POST':
                doc.add_paragraph("Request body: {\n  num1: int,\n  num2: int\n}")
                doc.add_paragraph("Response: Record object (id, num1, num2, total) - 201/200")
            elif ep['method'] == 'GET' and ep['path'].endswith('records'):
                doc.add_paragraph("Response: List of record objects (id, num1, num2, total)")
            elif ep['method'] in ('PUT', 'DELETE'):
                doc.add_paragraph("Path parameter: record_id (int)")
                if ep['method'] == 'PUT':
                    doc.add_paragraph("Request body: {num1: int, num2: int} - Response: updated record or 404")
                else:
                    doc.add_paragraph("Response: {deleted: True} or 404")
    else:
        doc.add_paragraph("No endpoints discovered automatically. Inspect `main.py` for routes.")

    # Add discovered schemas summary
    doc.add_heading("Data Models (from schemas.py)", level=2)
    schemas_txt = files_contents.get("schemas.py", "")
    if schemas_txt:
        doc.add_paragraph("Pydantic models found in `schemas.py`:")
        p = doc.add_paragraph()
        run = p.add_run(schemas_txt)
        try:
            run.font.name = 'Courier New'
        except Exception:
            pass

    # Flow diagrams
    doc.add_heading("Flow Diagrams", level=2)
    doc.add_paragraph("System flow and API flow diagrams are embedded below.")

    # generate diagrams
    system_diag = DIAG_DIR / "system_flow.png"
    api_diag = DIAG_DIR / "api_flow.png"
    simple_flow_diagram(system_diag, "System Flow: User -> Frontend -> API -> DB",
                        [("User", 20, 80), ("Frontend (index.html)", 260, 80), ("API (FastAPI)", 500, 80), ("SQLite DB", 740, 80)])
    simple_flow_diagram(api_diag, "API Flow: client -> /api/records -> CRUD handlers",
                        [("Client", 40, 80), ("/api/records (POST/GET)", 280, 80), ("crud.py (DB ops)", 540, 80)])

    # embed pictures
    doc.add_picture(str(system_diag), width=Inches(6))
    doc.add_paragraph("Figure: High-level system flow.")
    doc.add_picture(str(api_diag), width=Inches(6))
    doc.add_paragraph("Figure: API and data flow.")

    # Appendix: small snippets of key files
    doc.add_heading("Appendix: Key file snippets", level=2)
    for fname, txt in files_contents.items():
        doc.add_heading(fname, level=3)
        # include first 200 lines or so
        sample = "\n".join(txt.splitlines()[:200])
        p = doc.add_paragraph()
        run = p.add_run(sample)
        try:
            run.font.name = 'Courier New'
        except Exception:
            pass

    doc.save(DOC_PATH)
    return DOC_PATH


def main():
    files_contents = {}
    for fname in FILES_TO_SCAN:
        p = ROOT / fname
        files_contents[fname] = read_file(p)

    endpoints = find_endpoints(files_contents.get("main.py", ""))
    DOCS_DIR.mkdir(exist_ok=True)
    DIAG_DIR.mkdir(parents=True, exist_ok=True)

    out = build_doc(endpoints, files_contents)
    print(f"Documentation generated at: {out}")


if __name__ == "__main__":
    main()
