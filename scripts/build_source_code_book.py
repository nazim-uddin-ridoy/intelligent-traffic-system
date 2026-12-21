import os
import zipfile
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

SRC_DIR = r"C:\Users\Ridoy\.gemini\antigravity\scratch\intelligent-traffic-system"
BRAIN_DIR = r"C:\Users\Ridoy\.gemini\antigravity\brain\daa98b4e-8f1d-4912-af06-7d8989774e12"
OUT_DOCX = os.path.join(BRAIN_DIR, "CSE_Project_Book_Source_Code_Appendix.docx")
OUT_ZIP = os.path.join(BRAIN_DIR, "intelligent-traffic-system-source-code.zip")

# 1. CREATE CLEAN SOURCE CODE ZIP
print("Creating clean source code zip archive...")
exclude_ext = {'.mp4', '.onnx', '.pyc', '.log'}
exclude_dirs = {'.git', '__pycache__', 'node_modules', '.venv', 'evidence', 'sample_videos', 'challans'}

count = 0
with zipfile.ZipFile(OUT_ZIP, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(SRC_DIR):
        # Filter out directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        rel_root = os.path.relpath(root, SRC_DIR)
        parts = rel_root.split(os.sep)
        if any(p in exclude_dirs for p in parts):
            continue

        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in exclude_ext:
                continue
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, SRC_DIR)
            zf.write(full_path, rel_path)
            count += 1

print(f"Archived {count} files. Zip size: {os.path.getsize(OUT_ZIP) / (1024*1024):.2f} MB")

# 2. CREATE WORD DOCUMENT (DOCX)
print("Creating CSE Project Book Source Code Appendix Word document...")
doc = docx.Document()

# Page Margins (Normal 1 inch)
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

def set_cell_background(cell, fill_hex):
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_header(doc):
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("APPENDIX A\nSYSTEM SOURCE CODE & CORE IMPLEMENTATION")
    run.font.name = "Arial"
    run.font.size = Pt(20)
    run.font.bold = True
    run.font.color.rgb = RGBColor(15, 23, 42)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_sub = sub.add_run("Automated AI-Powered Traffic Violation Detection, BRTA Electronic Driving License & MFS E-Challan System\nFinal Year Undergraduate Thesis & Project Documentation\nDepartment of Computer Science & Engineering")
    run_sub.font.name = "Calibri"
    run_sub.font.size = Pt(11)
    run_sub.font.italic = True
    run_sub.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

add_header(doc)

# Table of Contents Summary
toc_p = doc.add_paragraph()
toc_p.add_run("Organization of Source Code Modules:").font.bold = True
modules_list = [
    ("Section A.1", "Computer Vision & Deep Learning Subsystem", "core/detector.py, core/anpr_engine.py, core/violation_engine.py, core/video_processor.py"),
    ("Section A.2", "FastAPI REST API & Asynchronous Controller", "backend/main.py, run.py"),
    ("Section A.3", "Database Relational Layer & BRTA Electronic Registry", "database/db_service.py, database/models.py, services/brta_service.py"),
    ("Section A.4", "Automated Official E-Challan & Video Detection Engine", "services/challan_generator.py, services/video_detector_service.py"),
    ("Section A.5", "Authentic Bangladesh Smart Card Driving License Engine", "scripts/generate_license_pngs.py"),
    ("Section A.6", "Automated Quality Assurance & Verification Test Suite", "tests/test_api.py, tests/test_driving_license_registry.py")
]

table = doc.add_table(rows=1, cols=3)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr_cells = table.rows[0].cells
hdr_cells[0].text = "Section"
hdr_cells[1].text = "Subsystem / Module"
hdr_cells[2].text = "Source Code File(s)"
for c in hdr_cells:
    set_cell_background(c, "0F172A")
    c.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
    c.paragraphs[0].runs[0].font.bold = True
    c.paragraphs[0].runs[0].font.size = Pt(9.5)

for sec, title, files in modules_list:
    row_cells = table.add_row().cells
    row_cells[0].text = sec
    row_cells[1].text = title
    row_cells[2].text = files
    for i, c in enumerate(row_cells):
        set_cell_background(c, "F8FAFC" if len(table.rows) % 2 == 0 else "FFFFFF")
        c.paragraphs[0].runs[0].font.size = Pt(8.5)
        c.paragraphs[0].runs[0].font.name = "Calibri"

doc.add_page_break()

# Function to add a source code section
def add_source_section(doc, section_num, section_title, file_rel_path, description, key_algorithms):
    full_path = os.path.join(SRC_DIR, file_rel_path.replace("/", os.sep))
    if not os.path.exists(full_path):
        print(f"Warning: {full_path} not found!")
        return

    with open(full_path, "r", encoding="utf-8") as f:
        code_content = f.read()

    # Section Heading
    h1 = doc.add_paragraph()
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(4)
    run_h1 = h1.add_run(f"{section_num}: {section_title}")
    run_h1.font.name = "Arial"
    run_h1.font.size = Pt(13)
    run_h1.font.bold = True
    run_h1.font.color.rgb = RGBColor(14, 116, 144)

    # Metadata Paragraph
    meta = doc.add_paragraph()
    meta.paragraph_format.space_after = Pt(4)
    r_path = meta.add_run(f"Source File: {file_rel_path}\n")
    r_path.font.bold = True
    r_path.font.size = Pt(9.5)
    
    r_desc = meta.add_run(f"Description: {description}\n")
    r_desc.font.size = Pt(9)
    r_desc.font.italic = True
    
    r_algo = meta.add_run(f"Key Concepts & Algorithms: {key_algorithms}")
    r_algo.font.size = Pt(9)
    r_algo.font.bold = True
    r_algo.font.color.rgb = RGBColor(71, 85, 105)

    # Code Table Box
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.rows[0].cells[0]
    set_cell_background(c, "F8FAFC")
    set_cell_margins(c, top=80, bottom=80, left=120, right=120)

    # Format Code in Consolas
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0

    lines = code_content.splitlines()
    code_text = "\n".join(lines)
    
    run_code = p.add_run(code_text)
    run_code.font.name = "Consolas"
    run_code.font.size = Pt(7.5)
    run_code.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph().paragraph_format.space_after = Pt(10)

CODE_CATALOG = [
    (
        "A.1.1", "YOLOv5 & OpenCV Deep Learning Detector",
        "core/detector.py",
        "Implements Deep Neural Network inference using ONNX runtime and OpenCV DNN for real-time multiclass vehicle detection (car, motorcycle, bus, truck) and helmet compliance verification. Employs Non-Maximum Suppression (NMS) to eliminate duplicate bounding boxes.",
        "YOLOv5n ONNX architecture, OpenCV cv2.dnn.readNetFromONNX, Non-Maximum Suppression (NMS), IoU thresholding, bounding box spatial filtering."
    ),
    (
        "A.1.2", "Automatic Number Plate Recognition (ANPR) Engine",
        "core/anpr_engine.py",
        "Preprocesses license plate crops with adaptive thresholding, bilateral filtering, and morphological transformations. Extracts alphanumeric characters and validates against BRTA registration syntax formats.",
        "Adaptive Gaussian Thresholding, Otsu Binarization, Regular Expression pattern matching for Bangladesh metro plates (e.g. DHAKA METRO-GA 13-4567)."
    ),
    (
        "A.1.3", "Rule-Based Traffic Violation Decision Engine",
        "core/violation_engine.py",
        "Processes spatio-temporal vehicle coordinates against traffic rules, virtual stoplines, and speed boundaries to automatically detect Speeding, Signal Jumping, No Helmet, and Triple Riding.",
        "Trajectory tracking, virtual sensor induction line crossing, Euclidean speed estimation, rider-occupant aspect ratio heuristic."
    ),
    (
        "A.1.4", "Asynchronous Real-Time Video Processor",
        "core/video_processor.py",
        "Manages asynchronous multi-threaded video stream decoding, frame skipping, real-time bounding box annotation, and auto-generation of high-definition violation proof crops (Main scene, Plate crop, Driver face crop).",
        "Asyncio pipeline, OpenCV VideoCapture, multi-threaded frame queue, real-time video stream serialization."
    ),
    (
        "A.2.1", "FastAPI Core Application & REST Controllers",
        "backend/main.py",
        "Central RESTful API and WebSocket gateway providing endpoints for video upload tasks, live camera feeds, BRTA vehicle and driving license verification, and 4 Bangladeshi Mobile Financial Service (MFS) payment callbacks.",
        "FastAPI async routing, Pydantic schemas, WebSockets, CORS middleware, mTLS secure telemetry endpoints."
    ),
    (
        "A.2.2", "Application Server Bootstrapper",
        "run.py",
        "Entry point script that initializes database tables, seeds Bangladesh vehicle and driving license records, verifies static asset paths, and launches Uvicorn ASGI server on port 8000.",
        "Uvicorn server orchestration, logging configuration, environment initialization."
    ),
    (
        "A.3.1", "SQLite Relational Persistence Layer & Schema",
        "database/db_service.py",
        "Comprehensive database abstraction service handling table creation, transactional operations, and CRUD queries for vehicles, violations, challans, driving licenses, audit logs, and video tasks.",
        "SQLite3 ACID transactions, indexed foreign keys, automated Bangladesh demo dataset seeding."
    ),
    (
        "A.3.2", "Data Transfer Objects & Entity Models",
        "database/models.py",
        "Defines strongly-typed data structures for vehicle registrations, traffic violations, driving licenses, and challan payments.",
        "Python dataclasses, type hinting, schema validation."
    ),
    (
        "A.3.3", "BRTA Electronic Driving License & Telemetry Service",
        "services/brta_service.py",
        "Simulates Bangladesh Road Transport Authority (BRTA) Central Database integration, providing driver profile lookup, Section 114 demerit point accrual tracking, and simulated mTLS / AFIS biometric socket telemetry.",
        "Central registry lookup, 12-point demerit tracking, AFIS 10-print minutiae status verification."
    ),
    (
        "A.4.1", "Automated PDF E-Challan Generator",
        "services/challan_generator.py",
        "Generates formal legal Bangladesh Police E-Challan documents in PDF format using ReportLab. Incorporates official crests, violation photographic evidence, BRTA vehicle information, demerit points, and dynamic payment QR code.",
        "ReportLab Platypus canvas, dynamic 2D QR encoding, multi-image evidence embedding, statutory penalty calculations."
    ),
    (
        "A.4.2", "High-Level Video Detection Service",
        "services/video_detector_service.py",
        "Orchestrates background tasks for video file analysis, tracking frame progression, persisting violation events, and updating progress bars in the frontend UI.",
        "Thread pool execution, background task status reporting, batch database persistence."
    ),
    (
        "A.5.1", "Authentic Bangladesh Smart Driving License Generator",
        "scripts/generate_license_pngs.py",
        "Generates authentic CR80-standard Bangladesh Smart Card Driving Licenses (Front & Back) matching official BRTA cards. Renders Guilloche security patterns, National Martyrs' Memorial silhouette, holographic foil triangle, and ICAO MRZ machine-readable zones.",
        "Headless Chromium rendering, SVG vector overlay, OpenCV 2D QR matrix generation, ICAO 9303 MRZ encoding."
    ),
    (
        "A.6.1", "Automated API & End-to-End Test Suite",
        "tests/test_api.py",
        "Rigorous automated unit and regression test suite verifying vehicle lookup, video upload, violation processing, and MFS payment completion workflows.",
        "Python unittest, asyncio mock client, REST endpoint status assertions."
    ),
    (
        "A.6.2", "BRTA Driving License Integration Test Suite",
        "tests/test_driving_license_registry.py",
        "Verifies database queries, plate-to-license linking, demerit point increment logic, and BRTA server connectivity telemetry endpoints.",
        "Isolated database testing, demerit point accrual threshold assertions."
    )
]

for sec_num, sec_title, file_path, desc, algo in CODE_CATALOG:
    print(f"Adding {sec_num}: {sec_title} ({file_path})...")
    add_source_section(doc, sec_num, sec_title, file_path, desc, algo)

doc.save(OUT_DOCX)
print(f"Saved complete CSE Project Book Source Code Appendix to: {OUT_DOCX}")
